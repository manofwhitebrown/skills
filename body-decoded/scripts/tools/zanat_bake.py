#!/usr/bin/env python3
"""Step 2 of 2 for the Z-Anatomy atlas: turn the 3D meshes into cropped 2D vector views.

    python scripts/tools/zanat_bake.py zcache.npz zmeta.json            # all regions
    python scripts/tools/zanat_bake.py zcache.npz zmeta.json shoulder knee

Needs numpy, Pillow, opencv-python-headless (dev time only; the finished skill needs none of them to DRAW the result).
Writes assets/atlas/zanat/<region>.json (outline + shadow + highlight polygons per structure per view) and
assets/anatomy-map-z.json (the registry: what can be drawn, in which crops, which names/aliases/groups, what cannot).

Art: Z-Anatomy (CC BY-SA 4.0) from BodyParts3D (CC BY-SA 2.1 Japan). Share-alike applies to these baked files.
"""
import fnmatch, json, os, re, sys, time
import numpy as np
import cv2
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zanat_names as N  # noqa: E402
ASSETS = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets")
S = 2000.0           # default pixels per metre at bake time (1 unit in the output = 1 px); a region may set "S"
EPS = 1.0            # polygon simplification, px
MIN_AREA = 90        # skip structures smaller than this many px^2 in a view

# subject's right = -X, anterior = -Y, up = +Z (metres)
VIEWS = {
    "front":   dict(right=(1, 0, 0),  up=(0, 0, 1), toward=(0, -1, 0)),
    "back":    dict(right=(-1, 0, 0), up=(0, 0, 1), toward=(0, 1, 0)),
    "lateral": dict(right=(0, -1, 0), up=(0, 0, 1), toward=(-1, 0, 0)),   # seen from the subject's right: anterior to the viewer's right
}
LIGHT = np.array([-0.45, 0.6, 0.66]); LIGHT /= np.linalg.norm(LIGHT)      # upper left, towards the viewer

# crop = (centre x, y, z in metres, width m, height m) per view; centre is projected into each view
REGIONS = {
    "shoulder": dict(sides="r", centre=(-0.175, 0.04, 1.33), views={"front": (0.34, 0.40), "back": (0.34, 0.40), "lateral": (0.32, 0.40)}),
    "knee":     dict(sides="r", centre=(-0.078, 0.03, 0.43), views={"front": (0.22, 0.34), "back": (0.22, 0.34), "lateral": (0.22, 0.34)}),
    "hip":      dict(sides="r", centre=(-0.085, 0.03, 0.88), views={"front": (0.36, 0.38), "back": (0.36, 0.38), "lateral": (0.30, 0.38)}),
    "ankle":    dict(sides="r", centre=(-0.078, 0.05, 0.10), views={"front": (0.22, 0.30), "back": (0.22, 0.30), "lateral": (0.34, 0.30)}),
    "elbow":    dict(sides="r", centre=(-0.235, 0.02, 1.08), views={"front": (0.20, 0.30), "back": (0.20, 0.30), "lateral": (0.20, 0.30)}),
    "wrist_hand": dict(sides="r", centre=(-0.285, -0.035, 0.79), views={"front": (0.22, 0.34), "back": (0.22, 0.34), "lateral": (0.14, 0.34)}),
    "foot":     dict(sides="r", centre=(-0.078, -0.03, 0.06), views={"front": (0.16, 0.16), "back": (0.16, 0.16), "lateral": (0.34, 0.16)}),
    "chest":    dict(sides="lr", S=1500.0, centre=(0.0, 0.0, 1.25), views={"front": (0.40, 0.42), "back": (0.40, 0.42), "lateral": (0.30, 0.42)}),
    "skull":    dict(sides="lr", centre=(0.0, 0.0, 1.60), views={"front": (0.22, 0.28), "back": (0.22, 0.28), "lateral": (0.28, 0.28)}),
    "spine":    dict(sides="lr", S=1300.0, centre=(0.0, 0.04, 1.19), views={"back": (0.36, 0.80), "front": (0.36, 0.80), "lateral": (0.30, 0.80)}),
}
VIEW_OFFSET = {("ankle", "lateral"): (0.0, 0.0, 0.0)}


# ------------------------------------------------------------------ classifying names
BONE_GROUPS = ("Bones of free part of lower limb", "Bones of pectoral girdle", "Bones of free part of upper limb", "Tarsal bones",
               "Metatarsal bones", "Phalanges of foot", "Bones of pelvic girdle", "Bones of foot", "True ribs", "False ribs", "Floating ribs",
               "Vertebral column", "Sternum", "Bones of hand", "Carpal bones", "Metacarpal bones", "Phalanges of hand", "Bones of head", "Skull", "Cranium", "Facial bones", "Bones of neurocranium", "Bones of viscerocranium")
MUSCLE_PARENT = re.compile(r"compartment|muscle|Deltoid|Biceps|Triceps|Trapezius|Pectoralis|Iliopsoas|Rotatores|Tensor fasciae|Adductor|Levator|"
                           r"Spinalis|Longissimus|Iliocostalis|Multifidus|Semispinalis|Interspinales|Splenius|Erector|Scapulohumeral|Gluteal|Digastric", re.I)
FASCIA_KEEP = ("Iliotibial tract", "Plantar aponeurosis", "Lateral patellar retinaculum", "Medial patellar retinaculum",
               "Anterior layer of thoracolumbar fascia", "Middle layer of thoracolumbar fascia", "Posterior layer of thoracolumbar fascia",
               "Superior extensor retinaculum", "Inferior extensor retinaculum", "Flexor retinaculum of foot", "Extensor retinaculum of wrist", "Flexor retinaculum of hand", "Palmar aponeurosis")
SKIP = re.compile(r"region|triangle|fossa|node|nerve|artery|vein|vessel|gland|skin|nail|hair|bursa|sheath|fat pad|lymph|plexus|ganglion|"
                  r"border|surface|groove|tubercle|process$|angle$|eminence|fold|sulcus|canal|foramen|septum|membrane", re.I)


def split_side(name):
    m = re.match(r"^(.*)\.(l|r)$", name)
    return (m.group(1), m.group(2)) if m else (name, "c")


def clean_name(base):
    return re.sub(r"\s+", " ", base.replace("(", "").replace(")", "").strip())


def slug(base):
    k = re.sub(r"[^a-z0-9]+", "_", clean_name(base).lower()).strip("_")
    return N.KEYMAP.get(k, k)


def classify(name, parent):
    base, side = split_side(name)
    p = (parent or "").rsplit(".", 1)[0]
    low = base.lower()
    if base in FASCIA_KEEP:
        return "fascia"
    if SKIP.search(low) and not re.search(r"ligament|tendon of|calcaneal tendon", low):
        return None
    if re.match(r"Intervertebral disc|Acetabular labrum|Glenoid labrum|.*meniscus$|Triradiate|Articular disc|Costal cartilage", base):
        return "cartilage"
    if re.search(r"articular capsule|zona orbicularis|frenula", low):
        return "capsule"
    if "ligament" in low:
        return "ligament"
    if re.search(r"^tendon of|calcaneal tendon|^common .* tendon$", low):
        return "tendon"
    if re.search(r"bone$|^(Proximal|Middle|Distal) phalanx|^Mandible$|^Vomer$|^Maxilla$", base) and not SKIP.search(low):
        return "bone"
    if p in BONE_GROUPS or re.match(r"Vertebra |Atlas \(C1\)|Axis \(C2\)|Sacrum|Coccyx|Hip bone|Sternum|Manubrium|Body of sternum", base):
        return "bone"
    if re.search(r"muscle|head of|part of .*(muscle|trapezius)|^rotatores|^erector|^psoas|^iliacus|^soleus|^gracilis|^sartorius|^pectineus", low) or MUSCLE_PARENT.search(p):
        return "muscle"
    return None


# ------------------------------------------------------------------ geometry
def basis(view):
    v = VIEWS[view]
    return np.array(v["right"], float), np.array(v["up"], float), np.array(v["toward"], float)


def project(P, view, crop):
    r, u, t = basis(view)
    x0, y1 = crop["x0"], crop["y1"]
    X = (P @ r - x0) * crop["S"]
    Y = (y1 - P @ u) * crop["S"]
    return X, Y, P @ t


def render_structure(V, T, view, crop):
    """Return (rings_base, rings_shadow, rings_light, depth) in crop pixel coordinates, or None."""
    X, Y, D = project(V, view, crop)
    tri = T
    xs, ys = X[tri], Y[tri]
    keep = (xs.max(1) >= 0) & (xs.min(1) <= crop["w"]) & (ys.max(1) >= 0) & (ys.min(1) <= crop["h"])
    if not keep.any():
        return None
    tri = tri[keep]; xs, ys = xs[keep], ys[keep]
    bx0, by0 = max(0, int(np.floor(xs.min())) - 2), max(0, int(np.floor(ys.min())) - 2)
    bx1, by1 = min(crop["w"], int(np.ceil(xs.max())) + 2), min(crop["h"], int(np.ceil(ys.max())) + 2)
    if bx1 - bx0 < 3 or by1 - by0 < 3:
        return None
    r, u, t = basis(view)
    a, b, c = V[tri[:, 0]], V[tri[:, 1]], V[tri[:, 2]]
    n = np.cross(b - a, c - a)
    ln = np.linalg.norm(n, axis=1); ln[ln == 0] = 1
    n = n / ln[:, None]
    nv = np.stack([n @ r, n @ u, n @ t], 1)
    nv[nv[:, 2] < 0] *= -1
    shade = np.clip(0.5 + 0.5 * (nv @ LIGHT), 0, 1)
    val = (30 + shade * 225).astype(np.uint8)
    order = np.argsort(D[tri].mean(1))
    img = Image.new("L", (bx1 - bx0, by1 - by0), 0)
    dr = ImageDraw.Draw(img)
    for i in order:
        dr.polygon([(xs[i, 0] - bx0, ys[i, 0] - by0), (xs[i, 1] - bx0, ys[i, 1] - by0), (xs[i, 2] - bx0, ys[i, 2] - by0)], fill=int(val[i]))
    g = np.array(img)
    mask = (g > 0).astype(np.uint8)
    k3 = np.ones((3, 3), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k3)
    if mask.sum() < MIN_AREA:
        return None

    def rings(m, eps, min_area):
        cs, hier = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
        out = []
        for ct in cs:
            if cv2.contourArea(ct) < min_area:
                continue
            ap = cv2.approxPolyDP(ct, eps, True).reshape(-1, 2)
            if len(ap) < 3:
                continue
            out.append([(int(px) + bx0, int(py) + by0) for px, py in ap])
        return out
    base = rings(mask, EPS, 4)
    gb = cv2.medianBlur(g, 5)
    sh = ((gb > 0) & (gb < 30 + 0.40 * 225)).astype(np.uint8) & mask
    li = (gb > 30 + 0.84 * 225).astype(np.uint8) & mask
    sh = cv2.morphologyEx(sh, cv2.MORPH_OPEN, k3); li = cv2.morphologyEx(li, cv2.MORPH_OPEN, k3)
    return base, rings(sh, 1.6, 40), rings(li, 1.6, 40), float(D[np.unique(tri)].mean())


def enc(rings):
    """Delta-encode rings: [x0, y0, dx, dy, dx, dy, ...] per ring."""
    out = []
    for rg in rings:
        flat = [rg[0][0], rg[0][1]]
        px, py = rg[0]
        for x, y in rg[1:]:
            flat += [x - px, y - py]; px, py = x, y
        out.append(flat)
    return out


def _glob(key, pats):
    return any(fnmatch.fnmatch(key, p) for p in pats)


def allowed(rname, e):
    """Is this structure meant to be drawable in this crop? (keeps files small and pictures readable)"""
    k, c = e["key"], e["cat"]
    if e.get("parent"):
        return allowed(rname, dict(key=e["parent"], cat=e["parent_cat"]))
    if c == "bone":
        return _glob(k, N.BONES[rname])
    if c == "cartilage":
        return _glob(k, N.CARTILAGE[rname])
    if c == "ligament":
        return _glob(k, N.LIGAMENTS[rname]) and not _glob(k, N.LIGAMENT_NEVER[rname])
    if c == "capsule":
        return k in N.CAPSULES[rname]
    if c == "fascia":
        return k in N.FASCIAE[rname]
    if c == "muscle":
        keep = set(N.CONTEXT.get(rname, []))
        for g in N.MUSCLE_GROUPS.get(rname, []):
            keep |= set(N.GROUPS[g][1])
        return k in keep or N.ctx_match(rname, k)
    return True            # tendons


# ------------------------------------------------------------------ main
def build(cache, meta, only=None):
    z = np.load(cache)
    meta = json.load(open(meta))
    cat = {}
    for m in meta:
        c = classify(m["name"], m["parent"])
        if not c:
            continue
        base, side = split_side(m["name"])
        v = z[m["name"] + "|v"]
        flags = z[m["name"] + "|k"]
        common = dict(side=side, mesh=m["name"], group=(m["parent"] or "").rsplit(".", 1)[0], col=" / ".join(m["col"]), bb=[v.min(0), v.max(0)])
        suffix = "" if side == "c" else "." + side
        n1, n2 = int((flags == 1).sum()), int((flags == 2).sum())
        drop = None
        if c == "muscle" and n1 >= 12:          # tendon faces of a muscle mesh become their own structure
            tk = slug(base) + "_tendon"
            cat[tk + suffix] = dict(common, key=tk, id=tk + suffix, name=clean_name(base) + " (tendon)", cat="tendon", keep=1, parent=slug(base), parent_cat="muscle")
            drop = 1
        if c == "bone" and n2 >= 12:            # articular cartilage faces of a bone mesh
            ck = slug(base) + "_articular_cartilage"
            cat[ck + suffix] = dict(common, key=ck, id=ck + suffix, name=clean_name(base) + " articular cartilage", cat="cartilage", keep=2, parent=slug(base), parent_cat="bone")
            drop = 2
        cat[slug(base) + suffix] = dict(common, key=slug(base), id=slug(base) + suffix, name=clean_name(base), cat=c, drop=drop)
    print(len(cat), "classified structures")
    registry_regions = {}
    for rname, R in REGIONS.items():
        if only and rname not in only:
            continue
        t0 = time.time()
        cx, cy, cz = R["centre"]
        out = {"region": rname, "scale_px_per_m": R.get("S", S), "views": {}}
        member = {}
        for view, (wm, hm) in R["views"].items():
            r, u, t = basis(view)
            c3 = np.array([cx, cy, cz])
            RS = R.get("S", S)
            crop = dict(x0=float(c3 @ r - wm / 2), y1=float(c3 @ u + hm / 2), w=int(round(wm * RS)), h=int(round(hm * RS)), S=RS)
            vo = {"w": crop["w"], "h": crop["h"], "anterior": {"front": "toward viewer", "back": "away from viewer", "lateral": "viewer's right"}[view], "s": {}}
            for sid, e in cat.items():
                if e["side"] not in ("c",) + tuple(R["sides"]):
                    continue
                if any(w.lower() in e["col"].lower() for w in N.EXCLUDE_COLLECTIONS.get(rname, ())) and e["key"] not in N.KEEP_EVEN_IF_EXCLUDED.get(rname, ()) \
                        and not (rname == "spine" and e["key"] in ("psoas_major",)):
                    continue
                if not allowed(rname, e):
                    continue
                lo, hi = e["bb"]
                corners = np.array([[x, y, zz] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for zz in (lo[2], hi[2])])
                px, py, _ = project(corners, view, crop)
                if px.max() < 0 or px.min() > crop["w"] or py.max() < 0 or py.min() > crop["h"]:
                    continue
                Vv = z[e["mesh"] + "|v"].astype(np.float64)
                vx, vy, _ = project(Vv, view, crop)
                frac = float(((vx >= 0) & (vx <= crop["w"]) & (vy >= 0) & (vy <= crop["h"])).mean())
                if frac < (0.12 if e["cat"] == "muscle" else 0.02):
                    continue          # mostly outside this crop: skip (keeps face, neck and far-away muscles out)
                Tt, Fk = z[e["mesh"] + "|t"], z[e["mesh"] + "|k"]
                if e.get("keep"):
                    Tt = Tt[Fk == e["keep"]]
                elif e.get("drop"):
                    Tt = Tt[Fk != e["drop"]]
                if len(Tt) < 4:
                    continue
                res = render_structure(Vv, Tt, view, crop)
                if not res:
                    continue
                base, sh, li, depth = res
                allp = [p for rg in base for p in rg]
                if not allp:
                    continue
                xs, ys = [p[0] for p in allp], [p[1] for p in allp]
                vo["s"][sid] = {"d": round(depth, 4), "bb": [min(xs), min(ys), max(xs), max(ys)], "o": enc(base), "sh": enc(sh), "hi": enc(li)}
                member.setdefault(sid, []).append(view)
            out["views"][view] = vo
            print(f"  {rname}/{view}: {len(vo['s'])} structures  ({time.time() - t0:.0f}s)", flush=True)
        path = os.path.join(ASSETS, "atlas", "zanat", rname + ".json")
        json.dump(out, open(path, "w"), separators=(",", ":"))
        print(rname, "->", path, round(os.path.getsize(path) / 1024), "KB")
        registry_regions[rname] = {"structures": member, "sides": R["sides"]}
    return cat, registry_regions


def write_registry(cat, regions, all_regions=True):
    structures = {}
    for sid, e in cat.items():
        b = structures.setdefault(e["key"], {"name": e["name"], "cat": e["cat"], "sides": [], "mesh": e["mesh"].rsplit(".", 1)[0] if e["side"] != "c" else e["mesh"], "group": e["group"], "regions": {}})
        if e.get("parent"):
            b["part_of"] = e["parent"]
        if e["side"] not in b["sides"]:
            b["sides"].append(e["side"])
    # only structures that were baked somewhere are drawable
    for rname, rg in regions.items():
        for sid, views in rg["structures"].items():
            k = re.sub(r"\.[lr]$", "", sid)
            structures[k]["regions"].setdefault(rname, sorted(set(structures[k]["regions"].get(rname, []) + views)))
    structures = {k: v for k, v in structures.items() if v["regions"]}
    groups = {}
    for gk, (name, ids, note) in N.GROUPS.items():
        if gk == "vertebral_column":
            ids = sorted([k for k in structures if k.startswith("vertebra_")] + [k for k in ("sacrum", "coccyx") if k in structures])
        if gk == "articular_cartilage":
            ids = sorted(k for k in structures if k.endswith("_articular_cartilage"))
        if gk == "intervertebral_discs":
            ids = sorted(k for k in structures if k.startswith("intervertebral_disc"))
        if gk == "wrist_ligaments":
            ids = sorted(k for k, v in structures.items() if v["cat"] == "ligament" and "wrist_hand" in v["regions"])
        if gk == "intercostal_muscles":
            ids = sorted(k for k in structures if "intercostal" in k and structures[k]["cat"] == "muscle")
        miss = [i for i in ids if i not in structures]
        if miss:
            print("  registry: group", gk, "skips keys that were not baked:", miss)
        groups[gk] = {"name": name, "ids": [i for i in ids if i in structures], "note": note}
    aliases = {}
    for a, t in N.ALIASES.items():
        if t in structures or t in groups or t in N.LIMITS:
            aliases[a] = t
        else:
            print("  registry: alias", a, "->", t, "has no target")
    limits = {k: {"name": v[0], "why": v[1], "context": [c for c in v[2] if c in structures or c in groups]} for k, v in N.LIMITS.items()}
    reg_regions = {}
    for rname, R in REGIONS.items():
        if rname not in regions:
            continue
        reg_regions[rname] = {"sides": R["sides"], "views": {v: {"w": int(round(w * R.get("S", S))), "h": int(round(h * R.get("S", S))), "anterior": {"front": "toward viewer", "back": "away from viewer", "lateral": "viewer's right"}[v]} for v, (w, h) in R["views"].items()},
                              "context": [c for c in structures if c in N.CONTEXT.get(rname, []) or N.ctx_match(rname, c)], "count": len(regions[rname]["structures"])}
    reg = {"source": {"name": "Z-Anatomy", "url": "https://github.com/Z-Anatomy/Models-of-human-anatomy", "commit": "44ccea2c004249e4c62f160c5d2eb88eb31d5f88",
                      "licence": "CC BY-SA 4.0 (built on BodyParts3D, CC BY-SA 2.1 Japan)", "file": "Z-Anatomy.zip -> Startup.blend"},
           "scale_px_per_m": S, "regions": reg_regions, "structures": structures, "groups": groups, "aliases": aliases, "limits": limits}
    path = os.path.join(ASSETS, "anatomy-map-z.json")
    json.dump(reg, open(path, "w"), separators=(",", ":"))
    print("registry:", len(structures), "structures,", len(groups), "groups,", len(aliases), "aliases,", len(limits), "limits ->", round(os.path.getsize(path) / 1024), "KB")


if __name__ == "__main__":
    args = sys.argv[1:]
    cache, meta, only = args[0], args[1], args[2:] or None
    cat, reg = build(cache, meta, only)
    for rn in REGIONS:                       # merge regions baked earlier (incremental bakes keep the registry whole)
        pth = os.path.join(ASSETS, "atlas", "zanat", rn + ".json")
        if rn not in reg and os.path.exists(pth):
            mem = {}
            for vn, vo in json.load(open(pth))["views"].items():
                for sid in vo["s"]:
                    mem.setdefault(sid, []).append(vn)
            reg[rn] = {"structures": mem, "sides": REGIONS[rn]["sides"]}
    json.dump({"cat": {k: {kk: vv for kk, vv in v.items() if kk != "bb"} for k, v in cat.items()}, "regions": reg}, open("/home/claude/zbake_summary.json", "w"))
    if True:
        write_registry(cat, reg)
