"""Z-Anatomy 2D renderer for Body Decoded (bones, cartilage, ligaments, tendons, muscles together).

Draws the baked crops in assets/atlas/zanat/<region>.json in the theme colours. The meshes come from Z-Anatomy
(CC BY-SA 4.0, built on BodyParts3D); see assets/atlas/CREDITS.md. Nothing is invented: a structure that is not in the
registry (assets/anatomy-map-z.json) cannot be drawn, and `resolve` says so.

Roles used when drawing a scene:
  auto   the structure's own style (bone pale, muscle tinted, ligament/tendon light, cartilage soft)
  hi     highlighted in the accent colour with a glow, drawn on top
  ghost  muscle or capsule shown as a faint outline so what lies behind it stays visible
  hide   not drawn
"""
import json, os, re
from reportlab.lib.colors import HexColor, Color
from reportlab.pdfgen.canvas import FILL_EVEN_ODD

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(HERE), "assets")
CREDIT = "Bone, ligament and muscle art adapted from Z-Anatomy (Z-Anatomy.org, CC BY-SA 4.0), built on BodyParts3D (CC BY-SA 2.1 Japan)"
_C = {}
STYLE = "2d"   # set per slide by build_carousel: "2d" or "3d"


def registry():
    if "reg" not in _C:
        _C["reg"] = json.load(open(os.path.join(ASSETS, "anatomy-map-z.json"), encoding="utf-8"))
    return _C["reg"]


def region_data(name):
    if name not in _C:
        d = json.load(open(os.path.join(ASSETS, "atlas", "zanat", name + ".json"), encoding="utf-8"))
        for v in d["views"].values():
            for s in v["s"].values():
                for k in ("o", "sh", "hi"):
                    s[k] = [_decode(r) for r in s[k]]
        _C[name] = d
    return _C[name]


def _decode(flat):
    pts = [(flat[0], flat[1])]
    x, y = flat[0], flat[1]
    for i in range(2, len(flat), 2):
        x += flat[i]; y += flat[i + 1]; pts.append((x, y))
    return pts


# ------------------------------------------------------------------ names
def norm(t):
    t = re.sub(r"[^a-z0-9]+", "_", str(t or "").lower()).strip("_")
    return t


def resolve(term, region=None):
    """-> dict(kind='structure'|'group'|'limit'|'unknown', ids=[...], key, name, ...). ids are registry keys (no side suffix)."""
    r = registry()
    t = norm(term)
    t = r["aliases"].get(t, t)
    if t in r["limits"]:
        return {"kind": "limit", "key": t, "term": term, "info": r["limits"][t]}
    if t in r["groups"]:
        g = r["groups"][t]
        ids = [i for i in g["ids"] if i in r["structures"]]
        return {"kind": "group", "key": t, "term": term, "name": g["name"], "ids": ids, "note": g.get("note", "")}
    if t in r["structures"]:
        s = r["structures"][t]
        return {"kind": "structure", "key": t, "term": term, "name": s["name"], "ids": [t], "cat": s["cat"], "note": s.get("note", "")}
    hits = [k for k in r["structures"] if t and (t in k)]
    if len(hits) == 1:
        s = r["structures"][hits[0]]
        return {"kind": "structure", "key": hits[0], "term": term, "name": s["name"], "ids": hits, "cat": s["cat"], "note": s.get("note", ""), "fuzzy": True}
    if hits:
        return {"kind": "ambiguous", "key": t, "term": term, "ids": hits[:12]}
    return {"kind": "unknown", "key": t, "term": term}


# ------------------------------------------------------------------ colours
def _mix(a, b, t):
    a = HexColor(a) if isinstance(a, str) else a
    b = HexColor(b) if isinstance(b, str) else b
    return Color(a.red + (b.red - a.red) * t, a.green + (b.green - a.green) * t, a.blue + (b.blue - a.blue) * t)


def _lum(c):
    return 0.2126 * c.red + 0.7152 * c.green + 0.0722 * c.blue


def palette(br):
    dark = _lum(HexColor(br["bg"])) < 0.5
    bg, tx, ac = br["bg"], br["text"], br["accent"]
    p = {"dark": dark}
    p["bone"] = _mix(tx, bg, 0.30) if dark else _mix("#E9DFC9", tx, 0.10)
    p["bone_shadow"] = _mix(p["bone"], bg, 0.55) if dark else _mix(p["bone"], "#5B4A33", 0.38)
    p["bone_light"] = _mix(p["bone"], "#FFFFFF", 0.55)
    p["muscle"] = _mix(br["muscle_lo"], br["muscle_hi"], 0.55)
    p["muscle_shadow"] = _mix(br["muscle_lo"], bg, 0.50)
    p["muscle_light"] = _mix(br["muscle_hi"], "#FFFFFF", 0.35)
    p["conn"] = _mix(tx, ac, 0.35) if dark else _mix(ac, "#FFFFFF", 0.25)   # ligament / tendon
    p["conn_shadow"] = _mix(p["conn"], bg, 0.45)
    p["cart"] = _mix(br["muscle_hi"], tx, 0.55) if dark else _mix(br["muscle_hi"], "#FFFFFF", 0.45)
    p["line"] = _mix(bg, "#000000", 0.35) if dark else _mix(br["muscle_lo"], tx, 0.6)
    p["ac"] = HexColor(ac)
    return p


CAT_RANK = {"bone": 0, "cartilage": 1, "capsule": 2, "ligament": 3, "muscle": 4, "fascia": 5, "tendon": 6}


# ------------------------------------------------------------------ scene
def scene(region, view, show=(), hi=(), ghost=(), hide=(), side="r", muscles="ghost", extra_bones=True):
    """Build the draw list. show/hi/ghost/hide are lists of registry terms (names, aliases or group names).
    muscles: how muscles NOT named in show/hi are treated: 'ghost' (default), 'auto' or 'hide'.
    Bones, cartilage and connective tissue in the crop are always drawn unless hidden, so a muscle never floats in space."""
    reg = registry()
    d = region_data(region)
    V = d["views"][view]["s"]
    roles = {}
    ctx = set(reg["regions"][region]["context"])

    def ids_of(terms):
        out = []
        for t in terms:
            r = resolve(t, region)
            out += r.get("ids", [])
        return out
    for i in ids_of(show):
        roles[i] = "auto"
    for i in ids_of(ghost):
        roles[i] = "ghost"
    for i in ids_of(hi):
        roles[i] = "hi"
    hidden = set(ids_of(hide))
    items = []
    parent_role = {}
    for sid, s in V.items():
        base = sid.rsplit(".", 1)[0] if re.search(r"\.[lr]$", sid) else sid
        ent = reg["structures"].get(base)
        if not ent or base in hidden:
            continue
        cat = ent["cat"]
        role = roles.get(base)
        parent = ent.get("part_of")
        if role is None and parent:
            role = parent_role.get(parent)
            if role is None:
                role = roles.get(parent)
                if role is None:
                    role = ({"ghost": "ghost", "auto": "auto", "hide": "hide"}[muscles] if parent in ctx else "hide") if ent["cat"] == "tendon" else "auto"
        elif role is None:
            if cat in ("bone", "cartilage", "ligament", "tendon"):
                role = "auto"
            elif cat == "muscle":
                role = {"ghost": "ghost", "auto": "auto", "hide": "hide"}[muscles] if base in ctx else "hide"
            else:
                role = "hide"
        parent_role[base] = role
        if role == "hide":
            continue
        items.append({"id": sid, "base": base, "cat": cat, "role": role, "s": s})
    items.sort(key=lambda it: (1 if it["role"] == "hi" else 0, CAT_RANK.get(it["cat"], 4) if it["role"] != "ghost" else 3.5, it["s"]["d"]))
    return {"region": region, "view": view, "side": side, "items": items, "w": d["views"][view]["w"], "h": d["views"][view]["h"]}


# ------------------------------------------------------------------ drawing
def _path(c, rings, ox, oy, k, flip, w):
    p = c.beginPath()
    for rg in rings:
        for i, (x, y) in enumerate(rg):
            X = ox + ((w - x) if flip else x) * k
            Y = oy - y * k
            p.moveTo(X, Y) if i == 0 else p.lineTo(X, Y)
        p.close()
    return p


def fit_box(sc, x, top, w, h):
    k = min(w / sc["w"], h / sc["h"])
    ox = x + (w - sc["w"] * k) / 2
    oy = top - (h - sc["h"] * k) / 2      # canvas y of crop top edge (top is a canvas y here)
    return k, ox, oy


def draw(c, br, sc, x, y_top, w, h, glow=True, outline=True):
    """Draw the scene in the box whose top edge is canvas y = y_top. Returns {'k','ox','oy','anchors':{base:(cx,cy)}}."""
    P = palette(br)
    k, ox, oy = fit_box(sc, x, y_top, w, h)
    flip = sc["side"] == "l" and not _both_sides(sc["region"])
    W = sc["w"]
    anchors = {}
    c.saveState()
    clip = c.beginPath(); clip.rect(x, y_top - h, w, h); c.clipPath(clip, stroke=0, fill=0)
    if STYLE == "3d":
        import zart3d
        if zart3d.available(sc["region"]):
            from reportlab.lib.utils import ImageReader
            for it in sc["items"]:
                bb = it["s"]["bb"]; mx = (bb[0] + bb[2]) / 2
                anchors[it["base"]] = (ox + ((W - mx) if flip else mx) * k, oy - (bb[1] + bb[3]) / 2 * k)
            c.drawImage(ImageReader(zart3d.render(br, sc, min(1400, int(sc["w"] * k * 1.3)))), ox, oy - sc["h"] * k, sc["w"] * k, sc["h"] * k, mask="auto")
            c.restoreState()
            return {"k": k, "ox": ox, "oy": oy, "anchors": anchors}
    c.setLineJoin(1)
    lw = max(0.5, min(1.6, k * 1.1))
    for it in sc["items"]:
        s, cat, role = it["s"], it["cat"], it["role"]
        path = _path(c, s["o"], ox, oy, k, flip, W)
        bb = s["bb"]
        cx = ox + (((W - (bb[0] + bb[2]) / 2) if flip else (bb[0] + bb[2]) / 2)) * k
        anchors[it["base"]] = (cx, oy - (bb[1] + bb[3]) / 2 * k)
        if role == "hi":
            if glow:
                c.saveState(); c.setStrokeColor(P["ac"]); c.setLineJoin(1)
                for wdt, al in ((14, .06), (8, .11), (3.5, .20)):
                    c.setStrokeAlpha(al); c.setLineWidth(max(1, wdt * k * 3)); c.drawPath(path, stroke=1, fill=0)
                c.restoreState()
            t = _hash(it["base"])
            lift = .10 + .22 * t + (.22 if cat == "tendon" else 0)
            base, shd, lit = _mix(P["ac"], "#FFFFFF", lift), _mix(P["ac"], "#000000", .38), _mix(P["ac"], "#FFFFFF", .55)
            c.saveState(); c.setFillAlpha(.86 if cat == "muscle" else 1)
            c.setFillColor(base); c.drawPath(path, stroke=0, fill=1, fillMode=FILL_EVEN_ODD); c.restoreState()
            c.saveState(); c.setFillColor(shd); c.setFillAlpha(.75); c.drawPath(_path(c, s["sh"], ox, oy, k, flip, W), stroke=0, fill=1, fillMode=FILL_EVEN_ODD)
            c.setFillColor(lit); c.setFillAlpha(.55); c.drawPath(_path(c, s["hi"], ox, oy, k, flip, W), stroke=0, fill=1, fillMode=FILL_EVEN_ODD); c.restoreState()
            c.setStrokeColor(P["ac"]); c.setLineWidth(lw * 1.5); c.drawPath(path, stroke=1, fill=0)
            continue
        if role == "ghost":
            tone = P["conn"] if cat in ("ligament", "tendon", "capsule", "fascia") else P["muscle"]
            c.saveState(); c.setFillColor(tone); c.setFillAlpha(.10); c.drawPath(path, stroke=0, fill=1, fillMode=FILL_EVEN_ODD)
            c.setStrokeColor(_mix(tone, "#FFFFFF" if P["dark"] else "#000000", .25)); c.setStrokeAlpha(.32); c.setLineWidth(lw * .8)
            c.drawPath(path, stroke=1, fill=0); c.restoreState()
            continue
        pal = {"bone": ("bone", "bone_shadow", "bone_light"), "cartilage": ("cart", "bone_shadow", "bone_light"),
               "muscle": ("muscle", "muscle_shadow", "muscle_light"), "ligament": ("conn", "conn_shadow", "bone_light"),
               "tendon": ("conn", "conn_shadow", "bone_light"), "capsule": ("conn", "conn_shadow", "bone_light"), "fascia": ("conn", "conn_shadow", "bone_light")}[cat]
        alpha = .62 if cat in ("capsule", "fascia") else (.9 if cat == "muscle" else 1.0)
        c.saveState(); c.setFillAlpha(alpha)
        c.setFillColor(P[pal[0]]); c.drawPath(path, stroke=0, fill=1, fillMode=FILL_EVEN_ODD)
        c.setFillColor(P[pal[1]]); c.setFillAlpha(.60 * alpha); c.drawPath(_path(c, s["sh"], ox, oy, k, flip, W), stroke=0, fill=1, fillMode=FILL_EVEN_ODD)
        c.setFillColor(P[pal[2]]); c.setFillAlpha(.45 * alpha); c.drawPath(_path(c, s["hi"], ox, oy, k, flip, W), stroke=0, fill=1, fillMode=FILL_EVEN_ODD)
        c.restoreState()
        if outline:
            c.setStrokeColor(P["line"]); c.setStrokeAlpha(.85); c.setLineWidth(lw); c.drawPath(path, stroke=1, fill=0); c.setStrokeAlpha(1)
    c.restoreState()
    return {"k": k, "ox": ox, "oy": oy, "anchors": anchors}


def _hash(sid):
    h = 0
    for ch in sid:
        h = (h * 131 + ord(ch)) % 1000003
    return (h % 1000) / 1000.0


def _both_sides(region):
    return registry()["regions"].get(region, {}).get("sides", "r") == "lr"
