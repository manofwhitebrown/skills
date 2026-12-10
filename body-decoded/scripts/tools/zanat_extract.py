"""Step 1 of 2 for the Z-Anatomy atlas (run once, needs Blender's python module).

    uv venv --python 3.11 bpyenv && uv pip install --python bpyenv/bin/python "bpy>=4.2,<4.6" numpy
    git clone --depth 1 https://github.com/Z-Anatomy/Models-of-human-anatomy      # Z-Anatomy.zip holds Startup.blend
    unzip Z-Anatomy.zip 'Z-Anatomy/Startup.blend' -d z
    bpyenv/bin/python scripts/tools/zanat_extract.py z/Z-Anatomy/Startup.blend zcache.npz zmeta.json

Writes world-space triangulated meshes (metres; Blender Z up, the body faces -Y, the subject's RIGHT is -X) for every
named structure in the 'Main divisions' collections. Labels, nerves, vessels and lymph nodes are not needed and are
left out later by zanat_bake.py. Source: Z-Anatomy, CC BY-SA 4.0, built on BodyParts3D (CC BY-SA 2.1 Japan).
"""
import sys, json, re
import bpy
import numpy as np

src, out_npz, out_meta = sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=src)
dg = bpy.context.evaluated_depsgraph_get()
cols = {}


def walk(c, path):
    for o in c.objects:
        cols[o.name] = path
    for ch in c.children:
        walk(ch, path + [ch.name])


walk(bpy.context.scene.collection, [])
UNSIDED = r"Atlas \(C1\)|Axis \(C2\)|Vertebra |Intervertebral|Anterior longitudinal|Posterior longitudinal|Supraspinous|Interspinous|Sternum|Manubrium|Body of sternum|Frontal bone|Occipital bone|Sphenoid bone|Ethmoid bone|Mandible|Vomer|Hyoid bone|Cranium|Skull"
out, meta = {}, []
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    path = cols.get(o.name, [])
    if not path or path[0] != "Bonus collection" or "Main divisions" not in path:
        continue
    if not re.search(r"\.(l|r)$", o.name) and o.name not in ("Sacrum", "Coccyx") and not re.match(UNSIDED, o.name):
        continue
    me = o.data
    if len(me.polygons) < 1 or len(me.vertices) < 3:
        continue
    m = o.evaluated_get(dg).to_mesh()
    m.calc_loop_triangles()
    n = len(m.vertices)
    co = np.empty(n * 3, dtype=np.float32); m.vertices.foreach_get("co", co); co = co.reshape(n, 3)
    mw = np.array(o.matrix_world)
    co = (co @ mw[:3, :3].T + mw[:3, 3]).astype(np.float32)
    t = len(m.loop_triangles)
    tr = np.empty(t * 3, dtype=np.int32); m.loop_triangles.foreach_get("vertices", tr)
    mi = np.zeros(t, dtype=np.int32); m.loop_triangles.foreach_get("material_index", mi)
    slot = np.array([{"tendon": 1, "cartilage": 2}.get((sl.material.name if sl.material else "").lower(), 0) for sl in o.material_slots] + [0], dtype=np.uint8)
    out[o.name + "|k"] = slot[np.clip(mi, 0, len(slot) - 1)] if len(o.material_slots) else np.zeros(t, np.uint8)   # 1 = tendon faces, 2 = articular cartilage faces
    out[o.name + "|v"] = co
    out[o.name + "|t"] = tr.reshape(t, 3)
    meta.append({"name": o.name, "parent": o.parent.name if o.parent else None, "col": path[2:], "v": n, "t": t})
np.savez_compressed(out_npz, **out)
json.dump(meta, open(out_meta, "w"))
print(len(meta), "meshes")
