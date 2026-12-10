#!/usr/bin/env python3
"""Pack the 3D meshes behind each crop: zanat_bake3d.py zcache.npz zmeta.json -> assets/atlas/zanat3d/<region>.npz
Same source and licence as zanat_bake.py (Z-Anatomy CC BY-SA 4.0, BodyParts3D). Run after zanat_bake.py."""
import glob, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zanat_bake as B
z = np.load(sys.argv[1]); meta = json.load(open(sys.argv[2])); cat = {}
for m in meta:
    c = B.classify(m["name"], m["parent"])
    if not c: continue
    base, side = B.split_side(m["name"]); k = z[m["name"] + "|k"]; sfx = "" if side == "c" else "." + side; drop = None
    for want, flag, tail in (("muscle", 1, "_tendon"), ("bone", 2, "_articular_cartilage")):
        if c == want and (k == flag).sum() >= 12:
            cat[B.slug(base) + tail + sfx] = (m["name"], flag, None); drop = flag
    cat[B.slug(base) + sfx] = (m["name"], None, drop)
out = os.path.join(B.ASSETS, "atlas", "zanat3d"); os.makedirs(out, exist_ok=True)
for f in sorted(glob.glob(os.path.join(B.ASSETS, "atlas", "zanat", "*.json"))):
    d = json.load(open(f)); arrs = {}; miss = []
    for sid in sorted({s for v in d["views"].values() for s in v["s"]}):
        if sid not in cat: miss.append(sid); continue
        mesh, keep, drop = cat[sid]; V = z[mesh + "|v"]; T = z[mesh + "|t"]; k = z[mesh + "|k"]
        if keep: T = T[k == keep]
        elif drop: T = T[k != drop]
        used, inv = np.unique(T, return_inverse=True)
        arrs[sid + "|v"] = np.round(V[used] * 10000).astype(np.int16)
        arrs[sid + "|t"] = inv.reshape(-1, 3).astype(np.uint16 if len(used) < 65536 else np.int32)
    np.savez_compressed(os.path.join(out, d["region"] + ".npz"), **arrs)
    print(d["region"], len(arrs) // 2, "meshes", "missing:", miss[:5])
