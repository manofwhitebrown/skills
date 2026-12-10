#!/usr/bin/env python3
"""Developer tool: writes assets/anatomy-map.json, the registry that maps muscle names to what each atlas can draw.

Edit PARTS / GROUPS / ALIASES / UNDRAWABLE below, then run:  python scripts/tools/build_registry.py
Everything the figure engine claims to draw is declared here. If it is not declared, the skill must not fake it.
"""
import json, os

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "anatomy-map.json")


def G(front=None, back=None):
    return {"front": front or [], "back": back or []}


# key: (display name, area, graves{view:[keys]}, omm{view:[keys]}, note)
PARTS = {
    # ---- arm
    "biceps_long_head": ("Biceps brachii, long head", "upper arm", G(["biceps_brachii_caput_longum"]), G(), ""),
    "biceps_short_head": ("Biceps brachii, short head", "upper arm", G(["biceps_brachii_caput_breve"]), G(), ""),
    "triceps_long_head": ("Triceps brachii, long head", "upper arm", G(["triceps_brachii_caput_longum"], ["triceps_brachii_caput_longum"]), G(), ""),
    "triceps_lateral_head": ("Triceps brachii, lateral head", "upper arm", G(["triceps_brachii_caput_laterale"], ["triceps_brachii_caput_laterale"]), G(), ""),
    "triceps_medial_head": ("Triceps brachii, medial head", "upper arm", G([], ["triceps_brachii_caput_mediale"]), G(), "Deep head; only the lower part shows near the elbow."),
    "anconeus": ("Anconeus", "elbow", G([], ["anconeus"]), G(), ""),
    "brachioradialis": ("Brachioradialis", "forearm", G(["brachioradialis"], ["brachioradialis"]), G(), ""),
    # ---- forearm
    "flexor_carpi_radialis": ("Flexor carpi radialis", "forearm", G(["flexor_carpi_radialis"]), G(), ""),
    "palmaris_longus": ("Palmaris longus", "forearm", G(["palmaris_longus"]), G(), "Absent in some people."),
    "flexor_digitorum_superficialis": ("Flexor digitorum superficialis", "forearm", G(["flexor_digitorum_superficialis"]), G(), ""),
    "flexor_carpi_ulnaris": ("Flexor carpi ulnaris", "forearm", G([], ["flexor_carpi_ulnaris"]), G(), ""),
    "pronator_teres": ("Pronator teres", "forearm", G(["pronator_teres"]), G(), ""),
    "pronator_quadratus": ("Pronator quadratus", "forearm", G(["pronator_quadratus"]), G(), ""),
    "extensor_carpi_radialis_longus": ("Extensor carpi radialis longus", "forearm", G(["extensor_carpi_radialis_longus"]), G(), ""),
    "extensor_digitorum": ("Extensor digitorum", "forearm", G([], ["extensor_digitorum"]), G(), ""),
    "extensor_carpi_ulnaris": ("Extensor carpi ulnaris", "forearm", G([], ["extensor_carpi_ulnaris"]), G(), ""),
    # ---- shoulder
    "delt_anterior": ("Deltoid, anterior part", "shoulder", G(["anterior_deltoid"]), G(["anterior_deltoid"]), ""),
    "delt_lateral": ("Deltoid, lateral (middle) part", "shoulder", G(["lateral_deltoid"], ["lateral_deltoid"]), G(["lateral_deltoid"], ["lateral_deltoid"]), ""),
    "delt_posterior": ("Deltoid, posterior part", "shoulder", G([], ["posterior_deltoid"]), G([], ["posterior_deltoid"]), ""),
    "infraspinatus": ("Infraspinatus", "shoulder", G([], ["infraspinatus"]), G(), "One of the four rotator cuff muscles."),
    "posterior_rotator_cuff": ("Infraspinatus + teres minor (drawn as one)", "shoulder", G(), G([], ["posterior_rotator_cuff"]), "This drawing cannot separate the two muscles."),
    # ---- chest / back / neck
    "pectoralis_major": ("Pectoralis major", "chest", G(["pectoralis_major"]), G(["pectoralis_major"]), "Drawn as one shape: the clavicular and sternocostal heads cannot be shown separately."),
    "serratus_anterior": ("Serratus anterior", "ribcage", G(), G(["serratus_anterior"]), ""),
    "traps_upper": ("Trapezius, upper fibres", "back", G(["trapezius_upper"], ["trapezius_upper"]), G(), ""),
    "traps_middle": ("Trapezius, middle fibres", "back", G([], ["trapezius_middle"]), G(), ""),
    "traps_lower": ("Trapezius, lower fibres", "back", G([], ["trapezius_lower"]), G(), ""),
    "latissimus_dorsi": ("Latissimus dorsi", "back", G(["latissimus_dorsi"], ["latissimus_dorsi"]), G([], ["latissimus_dorsi"]), ""),
    "erector_spinae": ("Erector spinae (group)", "back", G(), G([], ["erector_spinae"]), "Group label: iliocostalis, longissimus and spinalis are not separated."),
    "sternocleidomastoid": ("Sternocleidomastoid", "neck", G(["sternocleidomastoid"], ["sternocleidomastoid"]), G(["sternocleidomastoid"]), ""),
    "platysma": ("Platysma", "neck", G(["platysma"]), G(), ""),
    # ---- core
    "rectus_abdominis": ("Rectus abdominis", "abdomen", G(["rectus_abdominis_1", "rectus_abdominis_2", "rectus_abdominis_3", "rectus_abdominis_4"]), G(["rectus_abdominis"]), "The 'six-pack' blocks are one muscle divided by tendinous intersections."),
    "external_oblique": ("External oblique", "abdomen", G([f"external_oblique_{i}" for i in range(1, 9)], ["external_oblique_1"]), G(["external_oblique"], ["external_oblique"]), ""),
    # ---- hip
    "gluteus_maximus": ("Gluteus maximus", "hip", G([], ["gluteus_maximus"]), G([], ["gluteus_maximus"]), ""),
    "gluteus_medius": ("Gluteus medius", "hip", G(["gluteus_medius_2"], ["gluteus_medius_1", "gluteus_medius_2"]), G([], ["gluteus_medius"]), "Partly covered by gluteus maximus."),
    "tensor_fasciae_latae": ("Tensor fasciae latae", "hip", G(), G(["tensor_fasciae_latae"]), ""),
    "iliopsoas": ("Iliopsoas (iliacus + psoas major)", "hip", G(), G(["iliopsoas"]), "Drawn as one front strap; most of it lies deep in the pelvis."),
    "sartorius": ("Sartorius", "thigh", G(["sartoris"]), G(["sartorius"]), ""),
    "gracilis": ("Gracilis", "thigh", G(["gracilis"]), G(), ""),
    "adductor_longus": ("Adductor longus", "thigh", G(["adductor_longus"]), G(), ""),
    "pectineus": ("Pectineus", "thigh", G(["pectineus"]), G(), ""),
    "adductor_magnus": ("Adductor magnus", "thigh", G([], ["adductor_magnus"]), G(), ""),
    "iliotibial_tract": ("Iliotibial tract (IT band)", "thigh", G(["iliotibial_tract"], ["iliotibial_tract"]), G([], ["iliotibial_tract"]), "Fascia, not a muscle."),
    # ---- thigh
    "rectus_femoris": ("Rectus femoris", "thigh", G(["rectus_femoris"]), G(["rectus_femoris"]), "Crosses the hip and the knee."),
    "vastus_lateralis": ("Vastus lateralis", "thigh", G(["vastus_lateralis"]), G(["vastus_lateralis"]), ""),
    "vastus_medialis": ("Vastus medialis", "thigh", G(["vastus_medialis"]), G(["vastus_medialis"]), ""),
    "biceps_femoris": ("Biceps femoris", "thigh", G([], ["biceps_femoris"]), G([], ["biceps_femoris"]), "Long and short heads are not separated."),
    "semitendinosus": ("Semitendinosus", "thigh", G(["semitendinosus"], ["semitendinosus"]), G(), ""),
    "semimembranosus": ("Semimembranosus", "thigh", G([], ["semimembranosus_1", "semimembranosus_2"]), G(), "Deep to semitendinosus; drawn as two pieces."),
    "medial_hamstrings": ("Medial hamstrings (semitendinosus + semimembranosus)", "thigh", G(), G([], ["medial_hamstrings"]), ""),
    # ---- leg
    "tibialis_anterior": ("Tibialis anterior", "lower leg", G(["tibialis_anterior"]), G(["tibialis_anterior"]), ""),
    "fibularis_longus": ("Fibularis (peroneus) longus", "lower leg", G(["fibularis_longus"]), G(), ""),
    "fibularis_group": ("Fibularis (peroneal) group", "lower leg", G(), G(["fibularis_group"]), ""),
    "extensor_digitorum_longus": ("Extensor digitorum longus", "lower leg", G(["extensor_digitorum_longus"]), G(), ""),
    "extensor_hallucis_longus": ("Extensor hallucis longus", "lower leg", G(["extensor_hallucis_longus"]), G(), ""),
    "gastrocnemius": ("Gastrocnemius", "calf", G(["gastrocnemius"], ["gastrocnemius"]), G([], ["gastrocnemius"]), "Crosses the knee and the ankle."),
    "gastrocnemius_lateral_head": ("Gastrocnemius, lateral head", "calf", G(), G([], ["gastrocnemius"], ), "omm-sub:lateral_head"),
    "gastrocnemius_medial_head": ("Gastrocnemius, medial head", "calf", G(), G([], ["gastrocnemius"]), "omm-sub:medial_head"),
    "soleus": ("Soleus", "calf", G(), G([], ["soleus"]), "Lies deep to the gastrocnemius; only its sides show from behind."),
    "achilles": ("Achilles tendon", "ankle", G(), G([], ["achilles_tendon"]), "Tendon, not a muscle."),
}
# the two gastroc heads exist only as sub-regions of the OMM atlas
OMM_SUBS = {"gastrocnemius_lateral_head": "lateral_head", "gastrocnemius_medial_head": "medial_head"}
# the whole-muscle part for those sub-regions must NOT also light them
OMM_EXCLUDE_SUBS = {"gastrocnemius": ["lateral_head", "medial_head"]}

# group -> (member parts, optional OMM override used when members have no OMM mapping, display name)
GROUPS = {
    "biceps": (["biceps_long_head", "biceps_short_head"], G(["biceps_brachii"]), "Biceps brachii"),
    "triceps": (["triceps_long_head", "triceps_lateral_head", "triceps_medial_head"], G([], ["triceps_brachii"]), "Triceps brachii"),
    "shoulders": (["delt_anterior", "delt_lateral", "delt_posterior"], None, "Deltoid"),
    "chest": (["pectoralis_major"], None, "Chest"),
    "traps": (["traps_upper", "traps_middle", "traps_lower"], G(["trapezius"], ["trapezius"]), "Trapezius"),
    "lats": (["latissimus_dorsi"], None, "Lats"),
    "back": (["latissimus_dorsi", "traps_upper", "traps_middle", "traps_lower", "infraspinatus", "erector_spinae"], None, "Back"),
    "rotator_cuff": (["infraspinatus"], None, "Rotator cuff"),
    "forearm_flexors": (["flexor_carpi_radialis", "palmaris_longus", "flexor_digitorum_superficialis", "flexor_carpi_ulnaris", "pronator_teres"], G(["forearm_flexors"]), "Forearm flexors"),
    "forearm_extensors": (["extensor_carpi_radialis_longus", "extensor_digitorum", "extensor_carpi_ulnaris"], G([], ["forearm_extensors"]), "Forearm extensors"),
    "forearms": (["flexor_carpi_radialis", "palmaris_longus", "flexor_digitorum_superficialis", "flexor_carpi_ulnaris", "pronator_teres", "extensor_carpi_radialis_longus", "extensor_digitorum", "extensor_carpi_ulnaris", "brachioradialis"], G(["forearm_flexors"], ["forearm_extensors"]), "Forearm"),
    "abs": (["rectus_abdominis"], None, "Abs"),
    "obliques": (["external_oblique"], None, "Obliques"),
    "core": (["rectus_abdominis", "external_oblique", "serratus_anterior"], None, "Core"),
    "glutes": (["gluteus_maximus", "gluteus_medius"], None, "Glutes"),
    "adductors": (["adductor_longus", "gracilis", "pectineus", "adductor_magnus"], G(["hip_adductors"], ["hip_adductors"]), "Hip adductors"),
    "quads": (["rectus_femoris", "vastus_lateralis", "vastus_medialis"], None, "Quadriceps"),
    "hamstrings": (["biceps_femoris", "semitendinosus", "semimembranosus"], G([], ["biceps_femoris", "medial_hamstrings"]), "Hamstrings"),
    "calves": (["gastrocnemius", "soleus", "achilles"], None, "Calf"),
    "calf_muscles": (["gastrocnemius_lateral_head", "gastrocnemius_medial_head", "soleus"], None, "Calf muscles"),
    "shins": (["tibialis_anterior", "fibularis_longus", "extensor_digitorum_longus", "extensor_hallucis_longus"], None, "Shin"),
    "hip_flexors": (["iliopsoas", "rectus_femoris", "sartorius", "tensor_fasciae_latae"], None, "Hip flexors"),
    "neck": (["sternocleidomastoid", "platysma"], None, "Neck"),
    "serratus": (["serratus_anterior"], None, "Serratus anterior"),
}

ALIASES = {
    # old skill names (kept so earlier content files still work)
    "biceps": "biceps", "bicep": "biceps", "biceps_brachii": "biceps", "triceps": "triceps", "tricep": "triceps", "triceps_brachii": "triceps",
    "delts": "shoulders", "deltoids": "shoulders", "deltoid": "shoulders", "shoulder": "shoulders", "front_delts": "delt_anterior", "rear_delts": "delt_posterior",
    "anterior_deltoid": "delt_anterior", "lateral_deltoid": "delt_lateral", "posterior_deltoid": "delt_posterior", "middle_deltoid": "delt_lateral",
    "chest": "chest", "pecs": "chest", "pec_major": "chest", "chest_clavicular": "pectoralis_major", "chest_sternal": "pectoralis_major", "pectoralis": "pectoralis_major",
    "trapezius": "traps", "upper_traps": "traps_upper", "middle_traps": "traps_middle", "lower_traps": "traps_lower",
    "latissimus": "lats", "latissimus_dorsi": "latissimus_dorsi", "lat": "lats", "back": "back", "upper_back": "back", "lower_back": "erector_spinae", "lumbar": "erector_spinae",
    "spinal_erectors": "erector_spinae", "erectors": "erector_spinae", "rotator_cuff": "rotator_cuff", "rotator_cuff_muscles": "rotator_cuff",
    "forearm": "forearms", "wrist_flexors": "forearm_flexors", "wrist_extensors": "forearm_extensors",
    "abs": "abs", "ab": "abs", "abdominals": "abs", "six_pack": "abs", "rectus_abdominis": "rectus_abdominis", "core": "core", "oblique": "obliques", "external_obliques": "obliques",
    "serratus_anterior": "serratus", "sternocleidomastoid": "sternocleidomastoid", "scm": "sternocleidomastoid",
    "glutes": "glutes", "gluteal": "glutes", "gluteals": "glutes", "glute_max": "gluteus_maximus", "glute_med": "gluteus_medius",
    "hip_adductors": "adductors", "adductor": "adductors", "inner_thigh": "adductors", "groin": "adductors", "hip_flexor": "hip_flexors", "psoas": "iliopsoas", "iliacus": "iliopsoas", "tfl": "tensor_fasciae_latae",
    "quadriceps": "quads", "quad": "quads", "thigh": "quads", "hamstring": "hamstrings", "calf": "calves", "gastrocnemius_muscle": "gastrocnemius", "achilles_tendon": "achilles",
    "shin": "shins", "tibialis": "tibialis_anterior", "peroneals": "fibularis_group", "peroneus_longus": "fibularis_longus", "sartoris": "sartorius", "it_band": "iliotibial_tract",
    "long_head_biceps": "biceps_long_head", "short_head_biceps": "biceps_short_head", "long_head": "triceps_long_head", "lateral_head": "triceps_lateral_head", "medial_head": "triceps_medial_head",
    "gastrocnemius_lateral": "gastrocnemius_lateral_head", "gastrocnemius_medial": "gastrocnemius_medial_head", "pronator": "pronator_teres",
}

# Things neither atlas can draw. Never fake these: use an `art` slide, a supplied figure_image, or say the drawing cannot show it.
# key: (name, why, nearest drawable context to show instead)
UNDRAWABLE = {
    "brachialis": ("Brachialis", "deep to the biceps; its visible strip is not reliably identifiable in either drawing", ["biceps", "brachioradialis"]),
    "supraspinatus": ("Supraspinatus", "deep to trapezius and deltoid", ["rotator_cuff", "traps"]),
    "subscapularis": ("Subscapularis", "lies on the front of the scapula under the ribcage, not visible from outside", ["rotator_cuff"]),
    "teres_minor": ("Teres minor", "sits under the posterior deltoid and is merged with infraspinatus in these drawings", ["rotator_cuff"]),
    "teres_major": ("Teres major", "no separate shape in the atlas", ["lats", "rotator_cuff"]),
    "rhomboids": ("Rhomboid major and minor", "deep to the trapezius", ["traps", "back"]),
    "levator_scapulae": ("Levator scapulae", "deep to the trapezius", ["traps", "neck"]),
    "coracobrachialis": ("Coracobrachialis", "deep to the biceps and pectoralis major", ["biceps", "chest"]),
    "pectoralis_minor": ("Pectoralis minor", "deep to pectoralis major", ["chest"]),
    "vastus_intermedius": ("Vastus intermedius", "deep to rectus femoris", ["quads"]),
    "gluteus_minimus": ("Gluteus minimus", "deep to gluteus medius", ["glutes"]),
    "piriformis": ("Piriformis", "deep to gluteus maximus", ["glutes"]),
    "transversus_abdominis": ("Transversus abdominis", "deepest abdominal layer", ["abs", "obliques"]),
    "internal_oblique": ("Internal oblique", "deep to external oblique", ["obliques"]),
    "quadratus_lumborum": ("Quadratus lumborum", "deep in the lower back", ["erector_spinae"]),
    "multifidus": ("Multifidus", "deep spinal muscle", ["erector_spinae"]),
    "diaphragm": ("Diaphragm", "internal", ["core"]),
    "pelvic_floor": ("Pelvic floor muscles", "internal", ["core"]),
    "tibialis_posterior": ("Tibialis posterior", "deep in the calf", ["calves", "shins"]),
    "popliteus": ("Popliteus", "deep behind the knee", ["calves"]),
    "flexor_hallucis_longus": ("Flexor hallucis longus", "deep in the calf", ["calves"]),
    "spine": ("Spine / vertebrae", "skeleton, not a muscle", ["back"]),
    "bones": ("Bones", "the atlas is a muscle drawing", []),
    "acl": ("Cruciate ligaments (ACL/PCL)", "inside the knee joint", []),
    "ligaments": ("Ligaments", "not drawn in the atlas", []),
    "meniscus": ("Meniscus", "inside the knee joint", []),
    "rotator_cuff_tendons": ("Rotator cuff tendons", "deep around the shoulder joint", ["rotator_cuff"]),
    "hands": ("Hand muscles", "too small and detailed to highlight individually", ["forearms"]),
    "feet": ("Foot muscles / plantar fascia", "too small and detailed to highlight individually", ["shins"]),
    "face": ("Facial muscles", "drawn but not individually named", []),
}
UNDRAWABLE_ALIASES = {"rhomboid": "rhomboids", "rhomboid_major": "rhomboids", "rhomboid_minor": "rhomboids", "supra": "supraspinatus", "subscap": "subscapularis",
                      "teres": "teres_major", "lower_abs": "transversus_abdominis", "tva": "transversus_abdominis", "vastus_intermedius": "vastus_intermedius",
                      "glute_min": "gluteus_minimus", "spinal_column": "spine", "vertebrae": "spine", "bone": "bones", "skeleton": "bones", "acl": "acl",
                      "anterior_cruciate_ligament": "acl", "pcl": "acl", "ligament": "ligaments", "grip": "hands", "hand": "hands", "foot": "feet", "plantar_fascia": "feet",
                      "deep_core": "transversus_abdominis", "lumbar_spine": "spine", "scapula": "bones", "humerus": "bones", "femur": "bones"}

# joint markers are drawn as soft glow zones placed from muscle landmarks (see scripts/atlas.py)
JOINTS = ["shoulder_joint", "elbow", "knee", "hip", "ankle"]
for j, a in (("elbow", "elbow"), ("knee", "knee"), ("hip", "hip"), ("ankle", "ankle"), ("shoulder_joint", "glenohumeral")):
    ALIASES[a] = j
ALIASES["shoulder_joint"] = "shoulder_joint"
ALIASES["glenohumeral_joint"] = "shoulder_joint"

ALSO_UNDRAWABLE = {"rotator_cuff": ["supraspinatus", "teres_minor", "subscapularis"], "back": ["rhomboids", "teres_major"], "core": ["transversus_abdominis", "internal_oblique"],
                   "glutes": ["gluteus_minimus"], "quads": ["vastus_intermedius"], "biceps": ["brachialis"], "traps": ["rhomboids", "levator_scapulae"], "shoulders": ["rotator_cuff_tendons"]}
reg = {
    "parts": {k: {"name": v[0], "area": v[1], "graves": v[2], "omm": v[3], "note": v[4] if not v[4].startswith("omm-sub:") else ""} for k, v in PARTS.items()},
    "omm_subs": OMM_SUBS, "omm_exclude_subs": OMM_EXCLUDE_SUBS,
    "groups": {k: {"parts": v[0], "omm": v[1], "name": v[2], "also_undrawable": ALSO_UNDRAWABLE.get(k, [])} for k, v in GROUPS.items()},
    "aliases": ALIASES,
    "undrawable": {k: {"name": v[0], "why": v[1], "context": v[2]} for k, v in UNDRAWABLE.items()},
    "undrawable_aliases": UNDRAWABLE_ALIASES,
    "joints": JOINTS,
}
json.dump(reg, open(OUT, "w"), indent=1)
print("registry:", len(PARTS), "parts,", len(GROUPS), "groups,", len(ALIASES), "aliases,", len(UNDRAWABLE), "undrawable ->", os.path.getsize(OUT) // 1024, "KB")
