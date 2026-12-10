# Z-Anatomy bone / tendon / ligament / muscle art (Part 2)

Real 3D anatomy (Z-Anatomy, CC BY-SA 4.0, from BodyParts3D CC BY-SA 2.1 Japan) baked to cropped 2D vectors, drawn in theme colours by `scripts/zart.py`.

- Crops (10): shoulder, knee, hip, ankle, spine, elbow, wrist_hand, foot, chest, skull; views front / back / lateral (right side baked; `side="l"` mirrors; spine bakes both sides).
- Registry: `assets/anatomy-map-z.json` (structures, groups, aliases, limits, per-crop context muscles). `zart.resolve(term)` tells you if something is drawable, a group, or a known limit.
- Draw: `zart.scene(region, view, show=[], hi=[], ghost=[], hide=[], side="r", muscles="ghost")` then `zart.draw(c, br, scene, x, y_top, w, h)`.
- Tendons are real: tendon faces of muscle meshes are split out as `<muscle>_tendon`; bones have `<bone>_articular_cartilage`.
- Honest limits: supraspinatus / subscapularis / teres minor have no separate tendon shape; the quadriceps tendon and patellar ligament are one continuous shape (`extensor_tendon`); no ligamenta flava, bursae, nerves.
- Rebuild: `tools/zanat_extract.py` (needs bpy, python 3.11) then `tools/zanat_bake.py`. Review images: `references/review/`.
- Share-alike: slides using these renders must credit Z-Anatomy/BodyParts3D (`zart.CREDIT`) and be shared CC BY-SA 4.0.

## Part 4 regions (elbow, wrist_hand, foot, chest, skull)
- elbow: humerus, radius, ulna, collateral/annular/quadrate ligaments, capsule, arm and forearm muscles with real tendons. wrist_hand: radius, ulna, 8 carpals, 5 metacarpals, 14 phalanges, wrist ligaments, extensor retinaculum, hand muscles. foot: tarsals, metatarsals, toes, sesamoids, plantar aponeurosis, intrinsic and shank muscles. chest (both sides): ribs 1-12, costal cartilages, sternum, clavicle, scapula, T1-T12, pecs, serratus, intercostals. skull (both sides): all cranial and facial bones, hyoid, C1-C3, TMJ capsule/disc/ligament, temporalis, SCM.
- Groups: `carpal_bones`, `scaphoid_lunate`, `metacarpals`, `finger_bones`, `thumb`, `hand_bones`, `wrist_ligaments`, `elbow_ligaments`, `tarsal_bones`, `metatarsals`, `toe_bones`, `foot_bones`, `ribs`, `costal_cartilages`, `sternum`, `rib_cage`, `intercostal_muscles`, `cranial_bones`, `facial_bones`, `skull_bones`, `temporomandibular_joint`.
- Cannot draw (registry `limits`): tennis/golfer's elbow, epicondyles, TFCC (disc only), carpal tunnel and median nerve, finger pulleys, thenar/hypothenar as sets, bunion, foot arches, xiphoid process, lungs/heart/diaphragm/nerves, thoracic outlet syndrome, brain/eyes/cranial nerves, teeth, sutures, sinuses, foramen magnum, masseter, scapholunate ligament (not modelled).
- Rebuild: `zanat_extract.py` (now also keeps unsided skull bones), then `zanat_bake.py <cache> <meta> [regions]`. The registry is rebuilt from every region file on disk, so single regions can be re-baked. Review sheets: `python scripts/tools/zanat_preview.py review references/review`.
- Carousel fixes: `z_pick_view()` maps anterior/posterior/side to front/back/lateral, keeps the requested view if it shows a target, and otherwise picks the view that does (with a WARN) so a back view never sits under a "front" title; callouts whose part is not drawn, or lies outside the crop, now get no line or dot.
