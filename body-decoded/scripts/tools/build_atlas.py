#!/usr/bin/env python3
"""Developer tool: convert the two open-source anatomy atlases in assets/atlas/source into compact JSON
(assets/atlas/graves.json and assets/atlas/omm.json) that scripts/atlas.py draws natively.

Run only if the sources change:  python scripts/tools/build_atlas.py
Sources and licences are listed in assets/atlas/CREDITS.md.
"""
import json, os, re, sys
from xml.etree import ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "atlas")
SRC = os.path.join(ASSETS, "source")
NS = "{http://www.w3.org/2000/svg}"
TOK = re.compile(r"([MmLlHhVvCcSsQqZz])|(-?\d*\.?\d+(?:[eE][-+]?\d+)?)")


def parse_path(d):
    """SVG path string -> list of absolute segments: ('M',x,y) ('L',x,y) ('C',x1,y1,x2,y2,x,y) ('Z',)."""
    toks = [(m.group(1), m.group(2)) for m in TOK.finditer(d)]
    out, i, cmd, cx, cy, sx, sy, last_c = [], 0, None, 0.0, 0.0, 0.0, 0.0, None

    def num():
        nonlocal i
        v = float(toks[i][1]); i += 1
        return v
    while i < len(toks):
        if toks[i][0]:
            cmd = toks[i][0]; i += 1
            if cmd in "Zz":
                out.append(("Z",)); cx, cy = sx, sy; last_c = None
                continue
        rel = cmd.islower(); c = cmd.upper()
        if c == "M":
            x, y = num(), num()
            if rel: x += cx; y += cy
            out.append(("M", x, y)); cx, cy, sx, sy = x, y, x, y; cmd = "l" if rel else "L"; last_c = None
        elif c == "L":
            x, y = num(), num()
            if rel: x += cx; y += cy
            out.append(("L", x, y)); cx, cy = x, y; last_c = None
        elif c == "H":
            x = num(); x = x + cx if rel else x
            out.append(("L", x, cy)); cx = x; last_c = None
        elif c == "V":
            y = num(); y = y + cy if rel else y
            out.append(("L", cx, y)); cy = y; last_c = None
        elif c == "C":
            v = [num() for _ in range(6)]
            if rel: v = [v[0] + cx, v[1] + cy, v[2] + cx, v[3] + cy, v[4] + cx, v[5] + cy]
            out.append(("C", *v)); last_c = (v[2], v[3]); cx, cy = v[4], v[5]
        elif c == "S":
            v = [num() for _ in range(4)]
            if rel: v = [v[0] + cx, v[1] + cy, v[2] + cx, v[3] + cy]
            x1, y1 = (2 * cx - last_c[0], 2 * cy - last_c[1]) if last_c else (cx, cy)
            out.append(("C", x1, y1, *v)); last_c = (v[0], v[1]); cx, cy = v[2], v[3]
        elif c == "Q":
            v = [num() for _ in range(4)]
            if rel: v = [v[0] + cx, v[1] + cy, v[2] + cx, v[3] + cy]
            out.append(("C", cx + 2 / 3 * (v[0] - cx), cy + 2 / 3 * (v[1] - cy), v[2] + 2 / 3 * (v[0] - v[2]),
                        v[3] + 2 / 3 * (v[1] - v[3]), v[2], v[3])); cx, cy = v[2], v[3]; last_c = None
        else:
            raise ValueError("unsupported path command " + cmd)
    return out


def xform(segs, tf):
    """Apply (a,b,c,d,e,f) affine to segments. Returns compact path string with 2-decimal numbers."""
    a, b, c, d_, e, f = tf
    P = lambda x, y: (a * x + c * y + e, b * x + d_ * y + f)
    parts = []
    for s in segs:
        if s[0] == "Z":
            parts.append("Z")
        elif s[0] in "ML":
            x, y = P(s[1], s[2]); parts.append(f"{s[0]}{x:.2f} {y:.2f}")
        else:
            pts = [P(s[1], s[2]), P(s[3], s[4]), P(s[5], s[6])]
            parts.append("C" + " ".join(f"{x:.2f} {y:.2f}" for x, y in pts))
    return "".join(parts)


def parse_transform(t):
    m = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
    def mul(m1, m2):
        a1, b1, c1, d1, e1, f1 = m1; a2, b2, c2, d2, e2, f2 = m2
        return (a1*a2 + c1*b2, b1*a2 + d1*b2, a1*c2 + c1*d2, b1*c2 + d1*d2, a1*e2 + c1*f2 + e1, b1*e2 + d1*f2 + f1)
    for name, args in re.findall(r"(\w+)\(([^)]*)\)", t or ""):
        v = [float(x) for x in re.split(r"[ ,]+", args.strip()) if x]
        if name == "translate": m = mul(m, (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0))
        elif name == "scale": m = mul(m, (v[0], 0, 0, v[-1], 0, 0))
        else: raise ValueError(name)
    return m


def bbox_of(d):
    nums = [float(x) for x in re.findall(r"-?\d+\.?\d*", d)]
    xs, ys = nums[0::2], nums[1::2]
    return [round(min(xs), 1), round(min(ys), 1), round(max(xs), 1), round(max(ys), 1)]


def side_of(i):
    m = re.search(r"_(l|r)$", i)
    return (m.group(1), i[:-2]) if m else ("c", i)


def build_graves():
    atlas = {"name": "graves", "views": {}}
    for view in ("front", "back"):
        root = ET.parse(os.path.join(SRC, f"graves-{view}.svg")).getroot()
        vb = [float(x) for x in root.attrib["viewBox"].split()]
        v = {"w": vb[2], "h": vb[3], "under": "", "elements": [], "lines": []}
        anon = [0]
        def walk(e, group):
            for ch in e:
                tag = ch.tag.replace(NS, "")
                if tag == "g":
                    walk(ch, ch.attrib.get("id") or group)
                elif tag == "path":
                    d = ch.attrib["d"]; fill = (ch.attrib.get("fill") or "none").strip(); pid = ch.attrib.get("id")
                    pretty = " ".join(" ".join(d.split()).split())
                    compact = xform(parse_path(pretty), (1, 0, 0, 1, 0, 0))
                    if pid == "underlayer":
                        v["under"] = compact
                    elif fill == "none":
                        v["lines"].append(compact)
                    else:
                        anon[0] += 1
                        eid = pid or f"anon_{view}_{anon[0]:02d}"
                        side, key = side_of(eid)
                        v["elements"].append({"id": eid, "key": key, "side": side, "group": group or "",
                                              "role": "light" if fill.upper() == "#E0E0E0" else "muscle",
                                              "named": bool(pid), "d": compact, "bb": bbox_of(compact)})
        walk(root, "")
        atlas["views"][view] = v
    return atlas


def build_omm():
    data = json.load(open(os.path.join(SRC, "omm-male-map-data.json")))
    atlas = {"name": "omm", "views": {}}
    boxes = {"front": 0.0, "back": 627.0}
    for view, x0 in boxes.items():
        atlas["views"][view] = {"w": 627.0, "h": 1254.0, "under": "", "elements": [], "lines": []}
    unders = {"front": [], "back": []}
    for sh in data["shapes"]:
        view = "front" if sh["view"] == "front" else "back"
        x0 = boxes[view]
        outer = parse_transform(sh.get("transform"))
        reg = sh.get("region") or {}
        for p in sh["paths"]:
            inner = parse_transform(p.get("transform"))
            a1, b1, c1, d1, e1, f1 = outer; a2, b2, c2, d2, e2, f2 = inner
            tf = (a1*a2 + c1*b2, b1*a2 + d1*b2, a1*c2 + c1*d2, b1*c2 + d1*d2, a1*e2 + c1*f2 + e1 - x0, b1*e2 + d1*f2 + f1)
            d = xform(parse_path(p["d"]), tf)
            if not reg:
                unders[view].append(d); continue
            kind = reg.get("kind", "muscle")
            side = {"left": "l", "right": "r"}.get(reg.get("side"), "c")
            atlas["views"][view]["elements"].append({
                "id": sh["id"], "key": reg["muscleId"], "side": side, "group": reg.get("muscleGroup", ""),
                "role": "muscle" if kind in ("muscle", "muscle_group") else "light", "kind": kind, "named": True, "sub": reg.get("subregion"),
                "name": reg.get("muscleName"), "d": d, "bb": bbox_of(d)})
    for view in unders:
        atlas["views"][view]["under"] = "".join(unders[view])
    return atlas


if __name__ == "__main__":
    for name, fn in (("graves", build_graves), ("omm", build_omm)):
        a = fn()
        out = os.path.join(ASSETS, f"{name}.json")
        json.dump(a, open(out, "w"), separators=(",", ":"))
        n = {v: len(a["views"][v]["elements"]) for v in a["views"]}
        print(name, os.path.getsize(out) // 1024, "KB", n)
