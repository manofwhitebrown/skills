"""Anatomy atlas engine for Body Decoded.

Resolves any muscle name to drawable regions, picks the best atlas, and draws it as vector art in the theme colours.

Atlases (see assets/atlas/CREDITS.md for licences):
  graves  detailed front/back muscle chart, individual heads and parts (CC BY 4.0, needs attribution)
  omm     simpler chart that also has serratus anterior, erector spinae, soleus, iliopsoas, TFL, Achilles (MIT)

Nothing here fakes anatomy: a term that no atlas can draw is reported as undrawable with a suggested fallback.
"""
import json, os, re
from reportlab.lib.colors import HexColor, Color
from reportlab.pdfgen.canvas import FILL_EVEN_ODD

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(HERE), "assets")
_CACHE = {}

CREDITS = {
    "graves": "Muscle chart art adapted from Ryan Graves, Human Anatomy Component System (Community), CC BY 4.0",
    "omm": "Muscle chart art from Open Muscle Map by PerspicaciousGuy, MIT licence",
}


# ------------------------------------------------------------------ loading
def registry():
    if "reg" not in _CACHE:
        _CACHE["reg"] = json.load(open(os.path.join(ASSETS, "anatomy-map.json"), encoding="utf-8"))
    return _CACHE["reg"]


def atlas(name):
    key = "atlas_" + name
    if key not in _CACHE:
        a = json.load(open(os.path.join(ASSETS, "atlas", name + ".json"), encoding="utf-8"))
        for v in a["views"].values():
            v["by_key"] = {}
            for e in v["elements"]:
                v["by_key"].setdefault(e["key"], []).append(e)
        _CACHE[key] = a
    return _CACHE[key]


_PATH_RE = re.compile(r"([MLCZ])([^MLCZ]*)")


def _ops(d):
    """Compact path string -> list of (cmd, floats)."""
    out = []
    for cmd, args in _PATH_RE.findall(d):
        nums = [float(x) for x in args.replace(",", " ").split()] if args.strip() else []
        out.append((cmd, nums))
    return out


def _ops_cached(holder):
    if "_ops" not in holder:
        holder["_ops"] = _ops(holder["d"])
    return holder["_ops"]


# ------------------------------------------------------------------ resolving names
def norm(term):
    t = str(term or "").strip().lower()
    t = re.sub(r"[^a-z0-9]+", "_", t).strip("_")
    for junk in ("_muscles", "_muscle", "muscle_"):
        t = t.replace(junk, "") if t != junk.strip("_") else t
    return t.strip("_")


def resolve(term):
    """Return dict(kind=part|group|undrawable|joint|unknown, key, name, parts=[...], info=...)."""
    r = registry()
    t = norm(term)
    if not t:
        return {"kind": "unknown", "key": "", "term": term}
    if t in r["undrawable"]:
        return {"kind": "undrawable", "key": t, "term": term, "info": r["undrawable"][t]}
    if t in r["undrawable_aliases"]:
        k = r["undrawable_aliases"][t]
        return {"kind": "undrawable", "key": k, "term": term, "info": r["undrawable"][k]}
    if t in r["joints"]:
        return {"kind": "joint", "key": t, "term": term, "name": t.replace("_", " ")}
    target = r["aliases"].get(t, t)
    if target in r["joints"]:
        return {"kind": "joint", "key": target, "term": term, "name": target.replace("_", " ")}
    if target in r["groups"]:
        g = r["groups"][target]
        return {"kind": "group", "key": target, "term": term, "name": g["name"], "parts": list(g["parts"])}
    if target in r["parts"]:
        return {"kind": "part", "key": target, "term": term, "name": r["parts"][target]["name"], "parts": [target]}
    # fuzzy: unique substring match on part or group keys
    hits = [k for k in list(r["groups"]) + list(r["parts"]) if t in k or k in t]
    hits = sorted(set(hits), key=lambda k: (k not in r["groups"], len(k)))
    if hits:
        k = hits[0]
        if k in r["groups"]:
            return {"kind": "group", "key": k, "term": term, "name": r["groups"][k]["name"], "parts": list(r["groups"][k]["parts"]), "fuzzy": True}
        return {"kind": "part", "key": k, "term": term, "name": r["parts"][k]["name"], "parts": [k], "fuzzy": True}
    return {"kind": "unknown", "key": t, "term": term}


def _part_elements(atl, part, view, group=None, side="both"):
    """Elements of `part` drawable in atlas `atl` ('graves'|'omm') on `view`. Honours group-level OMM fallback."""
    r = registry()
    p = r["parts"].get(part)
    if not p:
        return []
    keys = p[atl].get(view, [])
    if not keys and atl == "omm" and group:
        g = r["groups"].get(group, {})
        gm = g.get("omm")
        if gm:
            keys = gm.get(view, [])
    A = atlas(atl)["views"][view]
    out = []
    sub = r["omm_subs"].get(part) if atl == "omm" else None
    for k in keys:
        for e in A["by_key"].get(k, []):
            if sub and e.get("sub") != sub:
                continue
            if side != "both" and e["side"] not in (side, "c"):
                continue
            out.append(e)
    return out


def selection(terms, atl=None, view=None, side="both"):
    """Resolve terms into a Selection dict:
    {atlas, parts:[{key,name,group,tone}], elements:{view:[(element,tone)]}, view, missing:[...], notes:[...], undrawable:[...], joints:[...]}"""
    r = registry()
    if isinstance(terms, str):
        terms = [terms]
    parts, undraw, joints, unknown = [], [], [], []
    seen = set()
    for term in terms or []:
        res = resolve(term)
        if res["kind"] == "undrawable":
            undraw.append(res)
        elif res["kind"] == "joint":
            joints.append(res["key"])
        elif res["kind"] == "unknown":
            unknown.append(term)
        else:
            grp = res["key"] if res["kind"] == "group" else None
            for uk in (r["groups"][grp].get("also_undrawable", []) if grp else []):
                if uk in r["undrawable"] and not any(u["key"] == uk for u in undraw):
                    undraw.append({"kind": "undrawable", "key": uk, "term": uk, "info": r["undrawable"][uk], "implied_by": res["key"]})
            for pk in res["parts"]:
                if pk not in seen:
                    seen.add(pk); parts.append({"key": pk, "group": grp})
    # choose atlas: most parts drawable wins; graves wins ties (it is the more detailed drawing)
    cover = {}
    for name in ("graves", "omm"):
        n = 0
        for p in parts:
            if any(_part_elements(name, p["key"], v, p["group"]) for v in ("front", "back")):
                n += 1
        cover[name] = n
    if atl in ("graves", "omm"):
        chosen = atl
    else:
        chosen = "graves" if cover["graves"] >= cover["omm"] else "omm"
    # tones: distinct per part when 3 or fewer parts, otherwise one tone for the whole selection
    drawable = [p for p in parts if any(_part_elements(chosen, p["key"], v, p["group"]) for v in ("front", "back"))]
    for i, p in enumerate(drawable):
        p["tone"] = i % 3 if len(drawable) <= 3 else 0
    els = {"front": [], "back": []}
    used_group_omm = set()
    for p in drawable:
        for v in ("front", "back"):
            for e in _part_elements(chosen, p["key"], v, p["group"], side):
                # group-level OMM mapping lights the whole group once, so skip duplicates
                if chosen == "omm" and not r["parts"][p["key"]]["omm"].get(v) and p["group"]:
                    sig = (p["group"], v, e["id"])
                    if sig in used_group_omm:
                        continue
                    used_group_omm.add(sig)
                els[v].append((e, p["tone"]))
    missing = [p["key"] for p in parts if p not in drawable]
    notes = []
    for p in drawable:
        n = r["parts"][p["key"]]["note"]
        if n and n not in notes:
            notes.append(f"{r['parts'][p['key']]['name']}: {n}")
    counts = {v: len(els[v]) for v in els}
    if view not in ("front", "back"):
        view = "back" if counts["back"] > counts["front"] else "front"
    return {"atlas": chosen, "coverage": cover, "parts": drawable, "missing": missing, "undrawable": undraw, "unknown": unknown,
            "joints": joints, "elements": els, "view": view, "notes": notes, "counts": counts}


# ------------------------------------------------------------------ geometry helpers
def _bbox(items):
    xs0, ys0, xs1, ys1 = [], [], [], []
    for e in items:
        b = e["bb"]
        xs0.append(b[0]); ys0.append(b[1]); xs1.append(b[2]); ys1.append(b[3])
    if not xs0:
        return None
    return min(xs0), min(ys0), max(xs1), max(ys1)


def screen_side(e, view_w):
    cx = (e["bb"][0] + e["bb"][2]) / 2
    return "L" if cx < view_w / 2 - 2 else ("R" if cx > view_w / 2 + 2 else "C")


def target_box(sel, view, zoom_side="auto"):
    """Atlas-unit bbox to zoom on and the element subset it comes from."""
    A = atlas(sel["atlas"])["views"][view]
    items = [e for e, _ in sel["elements"][view]]
    if not items:
        return None, []
    full = _bbox(items)
    if zoom_side == "both":
        return full, items
    left = [e for e in items if screen_side(e, A["w"]) == "L"]
    right = [e for e in items if screen_side(e, A["w"]) == "R"]
    centre = [e for e in items if screen_side(e, A["w"]) == "C"]
    if zoom_side in ("left", "right"):
        pick = left if zoom_side == "left" else right
        return (_bbox(pick) or full), (pick or items)
    # auto: zoom on one side when the structure is paired and wide apart
    if left and right and not centre:
        half = _bbox(left)
        if (half[2] - half[0]) < 0.6 * (full[2] - full[0]):
            return half, left
    return full, items


def part_anchor(sel, part_key, view, restrict=None):
    """Centre point (atlas units) of the elements of one part, used to aim a callout line."""
    ids = None
    for p in sel["parts"]:
        if p["key"] == part_key:
            ids = p
    if ids is None:
        return None
    pool = restrict if restrict is not None else [e for e, _ in sel["elements"][view]]
    mine = []
    for e in _part_elements(sel["atlas"], part_key, view, ids["group"]):
        if any(e is x for x in pool):
            mine.append(e)
    if not mine:
        return None
    b = _bbox(mine)
    return (b[0] + b[2]) / 2, (b[1] + b[3]) / 2


def joint_markers(atl, view):
    """Approximate joint zones (cx, cy, r) in atlas units from muscle landmarks. Returned per joint name."""
    A = atlas(atl)["views"][view]
    K = A["by_key"]

    def els(*keys):
        out = []
        for k in keys:
            out += K.get(k, [])
        return out

    def sides(es):
        return [e for e in es]
    res = {}
    if atl == "graves" and view == "front":
        bi = els("biceps_brachii_caput_longum"); vm = els("vastus_medialis"); ta = els("tibialis_anterior"); da = els("anterior_deltoid"); vl = els("vastus_lateralis")
        res["elbow"] = [((e["bb"][0] + e["bb"][2]) / 2, e["bb"][3] + 2, 15) for e in bi]
        for m, t in zip(sorted(vm, key=lambda e: e["bb"][0]), sorted(ta, key=lambda e: e["bb"][0])):
            res.setdefault("knee", []).append(((m["bb"][0] + t["bb"][2]) / 2 + 2, (m["bb"][3] + t["bb"][1]) / 2, 22))
        res["ankle"] = [((e["bb"][0] + e["bb"][2]) / 2, e["bb"][3] + 8, 14) for e in ta]
        res["shoulder_joint"] = [((e["bb"][0] + e["bb"][2]) / 2, e["bb"][1] + (e["bb"][3] - e["bb"][1]) * 0.28, 24) for e in da]
        res["hip"] = [((e["bb"][0] + e["bb"][2]) / 2 + (6 if e["bb"][0] < 290 else -6), e["bb"][1] + 6, 24) for e in vl]
    elif atl == "graves" and view == "back":
        tl = els("triceps_brachii_caput_longum"); bf = els("biceps_femoris"); ga = els("gastrocnemius"); pd = els("posterior_deltoid")
        res["elbow"] = [((e["bb"][0] + e["bb"][2]) / 2, e["bb"][3] + 2, 15) for e in tl]
        res["knee"] = [((e["bb"][0] + e["bb"][2]) / 2, (e["bb"][3] + g["bb"][1]) / 2, 20) for e, g in zip(sorted(bf, key=lambda e: e["bb"][0]), sorted(ga, key=lambda e: e["bb"][0]))]
        res["ankle"] = [((e["bb"][0] + e["bb"][2]) / 2, e["bb"][3] + 8, 14) for e in ga]
        res["shoulder_joint"] = [((e["bb"][0] + e["bb"][2]) / 2, e["bb"][1] + (e["bb"][3] - e["bb"][1]) * 0.3, 24) for e in pd]
        res["hip"] = [((e["bb"][0] + e["bb"][2]) / 2 + (-8 if e["bb"][0] < 298 else 8), e["bb"][1] + 8, 24) for e in els("gluteus_medius_1")]
    elif atl == "omm":
        bi = els("biceps_brachii"); vm = els("vastus_medialis"); ta = els("tibialis_anterior"); ld = els("lateral_deltoid"); tf = els("tensor_fasciae_latae")
        tr = els("triceps_brachii"); bf = els("biceps_femoris"); ga = els("gastrocnemius")
        if view == "front":
            res["elbow"] = [((e["bb"][0] + e["bb"][2]) / 2, e["bb"][3] + 2, 14) for e in bi]
            res["knee"] = [((m["bb"][0] + m["bb"][2]) / 2, (m["bb"][3] + t["bb"][1]) / 2, 20) for m, t in zip(sorted(vm, key=lambda e: e["bb"][0]), sorted(ta, key=lambda e: e["bb"][0]))]
            res["ankle"] = [((e["bb"][0] + e["bb"][2]) / 2, e["bb"][3] + 8, 14) for e in ta]
            res["shoulder_joint"] = [((e["bb"][0] + e["bb"][2]) / 2, e["bb"][1] + (e["bb"][3] - e["bb"][1]) * 0.3, 22) for e in ld]
            res["hip"] = [((e["bb"][0] + e["bb"][2]) / 2, e["bb"][3], 22) for e in tf]
        else:
            res["elbow"] = [((e["bb"][0] + e["bb"][2]) / 2, e["bb"][3] + 2, 14) for e in tr]
            res["knee"] = [((b["bb"][0] + b["bb"][2]) / 2, (b["bb"][3] + g["bb"][1]) / 2, 18) for b, g in zip(sorted(bf, key=lambda e: e["bb"][0]), sorted(ga, key=lambda e: e["bb"][0]))]
            res["ankle"] = [((e["bb"][0] + e["bb"][2]) / 2, e["bb"][3] + 8, 14) for e in ga]
            res["shoulder_joint"] = [((e["bb"][0] + e["bb"][2]) / 2, e["bb"][1] + (e["bb"][3] - e["bb"][1]) * 0.3, 22) for e in els("posterior_deltoid")]
            res["hip"] = [((e["bb"][0] + e["bb"][2]) / 2, e["bb"][1] + 6, 22) for e in els("gluteus_medius")]
    return {k: v for k, v in res.items() if v}


# ------------------------------------------------------------------ drawing
def _mix(h1, h2, t):
    a, b = HexColor(h1) if isinstance(h1, str) else h1, HexColor(h2) if isinstance(h2, str) else h2
    return Color(a.red + (b.red - a.red) * t, a.green + (b.green - a.green) * t, a.blue + (b.blue - a.blue) * t)


def _lum(col):
    return 0.2126 * col.red + 0.7152 * col.green + 0.0722 * col.blue


def _hash01(s):
    h = 0
    for ch in s:
        h = (h * 131 + ord(ch)) % 1000003
    return (h % 1000) / 1000.0


def _build(c, ops, ox, oy_top, k):
    p = c.beginPath()
    for cmd, n in ops:
        if cmd == "M":
            p.moveTo(ox + n[0] * k, oy_top - n[1] * k)
        elif cmd == "L":
            p.lineTo(ox + n[0] * k, oy_top - n[1] * k)
        elif cmd == "C":
            p.curveTo(ox + n[0] * k, oy_top - n[1] * k, ox + n[2] * k, oy_top - n[3] * k, ox + n[4] * k, oy_top - n[5] * k)
        else:
            p.close()
    return p


def draw(c, br, sel, view, ox, oy_top, k, clip_rect=None, detail=True, dim_context=False, lit_ids=None):
    """Draw one view. Canvas coords: x = ox + X*k, y = oy_top - Y*k (oy_top is the canvas y of atlas y=0).
    clip_rect = (x0, y0, x1, y1) in canvas coords to skip off-screen elements. Returns number of lit elements drawn."""
    atl = sel["atlas"]
    A = atlas(atl)["views"][view]
    lit = {}
    for e, tone in sel["elements"][view]:
        lit[e["id"]] = tone
    dark = _lum(HexColor(br["bg"])) < 0.5
    line_col = HexColor(br["bg"]) if dark else _mix(br["muscle_lo"], br["text"], 0.55)
    skin = HexColor(br["body"]); skin_line = HexColor(br["body_line"])
    hi, lo = HexColor(br["muscle_hi"]), HexColor(br["muscle_lo"])
    pale = _mix(br["muscle_hi"], br["text"], 0.5 if dark else 0.15)
    acc = br["accent"]

    def visible(bb):
        if not clip_rect:
            return True
        x0, y0, x1, y1 = clip_rect
        bx0, bx1 = ox + bb[0] * k, ox + bb[2] * k
        by0, by1 = oy_top - bb[3] * k, oy_top - bb[1] * k
        return not (bx1 < x0 or bx0 > x1 or by1 < y0 or by0 > y1)

    c.saveState()
    c.setLineJoin(1)
    # skin silhouette
    if A["under"]:
        if "_under_ops" not in A:
            A["_under_ops"] = _ops(A["under"])
        ops = A["_under_ops"]
        p = _build(c, ops, ox, oy_top, k)
        c.setFillColor(skin); c.setStrokeColor(skin_line); c.setLineWidth(max(0.8, k * 0.6))
        c.drawPath(p, stroke=1, fill=1, fillMode=FILL_EVEN_ODD)
    # context elements first, then lit ones on top
    order = [e for e in A["elements"] if e["id"] not in lit] + [e for e in A["elements"] if e["id"] in lit]
    for e in order:
        if not visible(e["bb"]):
            continue
        is_lit = e["id"] in lit
        if not detail and not is_lit and (e["group"] in ("face", "non_muscle") or e["id"].startswith("anon")) and e["bb"][3] - e["bb"][1] < 60:
            pass
        p = _build(c, _ops_cached(e), ox, oy_top, k)
        if is_lit:
            tone = lit[e["id"]]
            if e["role"] == "light":
                c.setFillColor(_mix(acc, "#FFFFFF", .35))
                c.drawPath(p, stroke=0, fill=1, fillMode=FILL_EVEN_ODD)
            else:
                c.saveState(); c.setStrokeColor(HexColor(acc)); c.setLineJoin(1)
                for wdt, al in ((16, .07), (9, .12), (4, .20)):
                    c.setStrokeAlpha(al); c.setLineWidth(max(1, wdt * k / 2.6)); c.drawPath(p, stroke=1, fill=0)
                c.restoreState()
                cols = [(_mix(acc, "#FFFFFF", .22), _mix(acc, "#000000", .24)),
                        (_mix(acc, "#FFFFFF", .46), _mix(acc, "#FFFFFF", .05)),
                        (_mix(acc, "#FFFFFF", .06), _mix(acc, "#000000", .42))][tone % 3]
                c.saveState(); c.clipPath(p, stroke=0, fill=0, fillMode=FILL_EVEN_ODD)
                x0, y0, x1, y1 = ox + e["bb"][0] * k, oy_top - e["bb"][3] * k, ox + e["bb"][2] * k, oy_top - e["bb"][1] * k
                c.linearGradient((x0 + x1) / 2, y1, (x0 + x1) / 2 + (x1 - x0) * .25, y0, cols)
                c.restoreState()
        else:
            if e["role"] == "light":
                c.setFillColor(pale)
                c.drawPath(p, stroke=0, fill=1, fillMode=FILL_EVEN_ODD)
            else:
                t = 0.18 + 0.64 * _hash01(e["id"])
                top_c, bot_c = _mix(lo, hi, min(1, t + .22)), _mix(lo, hi, max(0, t - .22))
                if dim_context:
                    top_c, bot_c = _mix(top_c, br["bg"], .35), _mix(bot_c, br["bg"], .35)
                c.saveState(); c.clipPath(p, stroke=0, fill=0, fillMode=FILL_EVEN_ODD)
                x0, y0, x1, y1 = ox + e["bb"][0] * k, oy_top - e["bb"][3] * k, ox + e["bb"][2] * k, oy_top - e["bb"][1] * k
                c.linearGradient((x0 + x1) / 2, y1, (x0 + x1) / 2 + (x1 - x0) * .2, y0, (top_c, bot_c))
                c.restoreState()
    # fine line art on top (muscle borders, fibre separations)
    lw = min(2.6, max(0.7, 0.85 * k))
    c.setStrokeColor(line_col); c.setLineWidth(lw)
    if clip_rect:
        x0, y0, x1, y1 = clip_rect
        c.saveState()
        cp = c.beginPath(); cp.rect(x0, y0, x1 - x0, y1 - y0); c.clipPath(cp, stroke=0, fill=0)
    for d in A["lines"]:
        holder = A.setdefault("_line_ops", {})
        ops = holder.get(d)
        if ops is None:
            ops = holder[d] = _ops(d)
        p = _build(c, ops, ox, oy_top, k)
        c.setStrokeAlpha(.9 if dark else .55)
        c.drawPath(p, stroke=1, fill=0)
    if clip_rect:
        c.restoreState()
    # crisp accent edge on lit parts
    c.setStrokeColor(HexColor(acc)); c.setStrokeAlpha(.95); c.setLineWidth(max(0.9, k * 0.7 if k < 3 else 2))
    for e in A["elements"]:
        if e["id"] in lit and e["role"] == "muscle" and visible(e["bb"]):
            c.drawPath(_build(c, _ops_cached(e), ox, oy_top, k), stroke=1, fill=0)
    # joint markers
    if sel.get("joints"):
        jm = joint_markers(atl, view)
        for j in sel["joints"]:
            for cx, cy, r in jm.get(j, []):
                px, py = ox + cx * k, oy_top - cy * k
                for g in range(4):
                    c.setFillColor(HexColor(acc)); c.setFillAlpha(.10 + g * .06)
                    c.circle(px, py, r * k * (1.5 - g * .3), stroke=0, fill=1)
                c.setFillAlpha(1); c.setFillColor(HexColor(acc)); c.circle(px, py, r * k * .32, stroke=0, fill=1)
    c.restoreState()
    return len(lit)


def figure(c, br, sel, view, ox, top, height, H_canvas):
    """Draw the whole figure of `view` with its top edge `top` px from the top of the page and `height` px tall.
    Returns (width, k). H_canvas is the page height."""
    A = atlas(sel["atlas"])["views"][view]
    k = height / A["h"]
    draw(c, br, sel, view, ox, H_canvas - top, k)
    return A["w"] * k, k
