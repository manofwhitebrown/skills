"""Names, aliases, groups, context sets and known limits for the Z-Anatomy atlas registry (used by zanat_bake.py).

Keys are the lower-case snake_case of the Z-Anatomy structure name without the .l/.r side suffix.
Every key listed here is checked against the baked structures when the registry is written; a missing key is printed.
"""

# friendly term -> structure key or group key
ALIASES = {
    # knee
    "acl": "anterior_cruciate_ligament", "anterior_cruciate": "anterior_cruciate_ligament",
    "pcl": "posterior_cruciate_ligament", "posterior_cruciate": "posterior_cruciate_ligament",
    "cruciates": "cruciate_ligaments", "cruciate": "cruciate_ligaments", "cruciate_ligament": "cruciate_ligaments",
    "mcl": "tibial_collateral_ligament", "medial_collateral_ligament": "tibial_collateral_ligament", "medial_collateral": "tibial_collateral_ligament",
    "lcl": "fibular_collateral_ligament", "lateral_collateral_ligament": "fibular_collateral_ligament", "lateral_collateral": "fibular_collateral_ligament",
    "meniscus": "menisci", "meniscus_tear": "menisci", "medial_meniscus_tear": "medial_meniscus",
    "knee_ligaments": "knee_ligaments", "knee_cap": "patella", "kneecap": "patella",
    "it_band": "iliotibial_tract", "itb": "iliotibial_tract", "iliotibial_band": "iliotibial_tract", "iliotibial": "iliotibial_tract",
    "quads": "quadriceps", "hamstring": "hamstrings", "popliteus": "popliteus_muscle",
    "rectus_femoris": "rectus_femoris_muscle", "vastus_lateralis": "vastus_lateralis_muscle", "vastus_medialis": "vastus_medialis_muscle",
    "vastus_intermedius": "vastus_intermedius_muscle", "semitendinosus": "semitendinosus_muscle", "semimembranosus": "semimembranosus_muscle",
    "biceps_femoris": "biceps_femoris", "gastrocnemius": "gastrocnemius", "gastroc": "gastrocnemius", "soleus": "soleus_muscle", "calves": "calf_muscles",
    "sartorius": "sartorius_muscle", "gracilis": "gracilis_muscle", "tibialis_anterior": "tibialis_anterior_muscle", "tibialis_posterior": "tibialis_posterior_muscle",
    "patellar_retinaculum": "patellar_retinacula", "knee_capsule": "articular_capsule_of_knee_joint",
    # ankle and foot
    "achilles": "calcaneal_tendon", "achilles_tendon": "calcaneal_tendon", "heel_cord": "calcaneal_tendon",
    "plantar_fascia": "plantar_aponeurosis", "plantar_fasciitis": "plantar_aponeurosis", "heel": "calcaneus", "heel_bone": "calcaneus",
    "atfl": "anterior_talofibular_ligament", "cfl": "calcaneofibular_ligament", "ptfl": "posterior_talofibular_ligament",
    "ankle_sprain_ligaments": "lateral_ankle_ligaments", "lateral_ankle_ligaments": "lateral_ankle_ligaments", "deltoid_ligament": "medial_ankle_ligaments",
    "medial_ankle_ligaments": "medial_ankle_ligaments", "syndesmosis": "tibiofibular_syndesmosis", "high_ankle_sprain": "tibiofibular_syndesmosis",
    "spring_ligament": "plantar_calcaneonavicular_ligament", "peroneals": "fibularis_muscles", "peroneus_longus": "fibularis_longus_muscle", "peroneus_brevis": "fibularis_brevis_muscle",
    "fibularis_longus": "fibularis_longus_muscle", "fibularis_brevis": "fibularis_brevis_muscle", "shin": "tibia", "shinbone": "tibia", "ankle_bones": "ankle_bones", "tarsals": "ankle_bones",
    # shoulder
    "supraspinatus": "supraspinatus_muscle", "infraspinatus": "infraspinatus_muscle", "teres_minor": "teres_minor_muscle", "subscapularis": "subscapularis_muscle",
    "teres_major": "teres_major_muscle", "rotator_cuff_muscles": "rotator_cuff", "rotator_cuff_tendons": "rotator_cuff_tendons", "cuff": "rotator_cuff", "quadriceps_tendon": "extensor_tendon", "patellar_tendon": "extensor_tendon", "patellar_ligament": "extensor_tendon", "patellar_tendinopathy": "extensor_tendon", "jumpers_knee": "extensor_tendon", "extensor_mechanism": "extensor_tendon", "hamstring_tendons": "hamstring_tendons", "biceps_tendon": "biceps_tendons", "cartilage": "articular_cartilage",
    "shoulder_blade": "scapula", "collarbone": "clavicle", "ac_joint": "acromioclavicular_ligaments", "ac_ligaments": "acromioclavicular_ligaments",
    "labrum": "glenoid_labrum", "shoulder_labrum": "glenoid_labrum", "slap": "glenoid_labrum", "glenohumeral_ligaments": "glenohumeral_ligaments",
    "coracoacromial_ligament": "coraco_acromial_ligament", "ca_ligament": "coraco_acromial_ligament", "deltoids": "deltoid", "delts": "deltoid",
    "biceps_long_head": "long_head_of_biceps_brachii", "biceps_short_head": "short_head_of_biceps_brachii", "pec_major": "pectoralis_major", "pecs": "pectoralis_major",
    "pec_minor": "pectoralis_minor_muscle", "pectoralis_minor": "pectoralis_minor_muscle", "serratus_anterior": "serratus_anterior_muscle", "serratus": "serratus_anterior_muscle",
    "rhomboids": "rhomboids", "levator_scapulae": "levator_scapulae", "traps": "trapezius", "lats": "latissimus_dorsi_muscle", "latissimus_dorsi": "latissimus_dorsi_muscle",
    "triceps_long_head": "long_head_of_triceps_brachii", "humerus": "humerus",
    # hip
    "hip_labrum": "acetabular_labrum", "hip_ligaments": "hip_ligaments", "iliofemoral_ligament": "iliofemoral_ligament", "y_ligament": "iliofemoral_ligament",
    "hip_capsule": "articular_capsule_of_hip_joint", "femoral_head": "femur", "pelvis": "hip_bone", "hip_bones": "hip_bone", "tfl": "tensor_fasciae_latae",
    "glutes": "glutes", "glute_max": "gluteus_maximus_muscle", "gluteus_maximus": "gluteus_maximus_muscle", "glute_med": "gluteus_medius_muscle",
    "gluteus_medius": "gluteus_medius_muscle", "glute_min": "gluteus_minimus_muscle", "gluteus_minimus": "gluteus_minimus_muscle", "piriformis": "piriformis_muscle",
    "deep_hip_rotators": "hip_external_rotators", "hip_rotators": "hip_external_rotators", "hip_flexors": "hip_flexors", "iliopsoas": "iliopsoas",
    "iliacus": "iliacus_muscle", "psoas": "psoas_major", "psoas_major": "psoas_major", "adductors": "adductors", "adductor_magnus": "adductor_magnus",
    "adductor_longus": "adductor_longus", "pectineus": "pectineus_muscle", "inguinal": "inguinal_ligament", "inguinal_ligament": "inguinal_ligament",
    "sacroiliac": "sacroiliac_ligaments", "si_joint": "sacroiliac_ligaments", "sacroiliac_ligaments": "sacroiliac_ligaments", "sacrospinous": "sacrospinous_ligament", "sacrotuberous": "sacrotuberous_ligament",
    "quadratus_femoris": "quadratus_femoris_muscle", "obturator_internus": "obturator_internus", "obturator_externus": "obturator_externus",
    "hamstring_origin": "hamstrings", "sit_bone": "hip_bone",
    # spine
    "spine": "vertebral_column", "vertebrae": "vertebral_column", "vertebral_column": "vertebral_column", "backbone": "vertebral_column",
    "lumbar_spine": "lumbar_spine", "lower_back_bones": "lumbar_spine", "thoracic_spine": "thoracic_spine", "cervical_spine": "cervical_spine", "neck_vertebrae": "cervical_spine",
    "discs": "intervertebral_discs", "disc": "intervertebral_discs", "spinal_discs": "intervertebral_discs", "intervertebral_disc": "intervertebral_discs", "herniated_disc": "intervertebral_discs",
    "spinal_ligaments": "spinal_ligaments", "longitudinal_ligaments": "longitudinal_ligaments", "all": "anterior_longitudinal_ligament", "pll": "posterior_longitudinal_ligament",
    "erector_spinae": "erector_spinae", "spinal_erectors": "erector_spinae", "multifidus": "multifidus", "deep_back_muscles": "deep_back", "transversospinalis": "deep_back",
    "ql": "quadratus_lumborum_muscle", "quadratus_lumborum": "quadratus_lumborum_muscle", "thoracolumbar_fascia": "thoracolumbar_fascia", "tlf": "thoracolumbar_fascia",
    "sacrum": "sacrum", "tailbone": "coccyx", "coccyx": "coccyx", "scapula": "scapula", "clavicle": "clavicle", "femur": "femur", "patella": "patella", "tibia": "tibia", "fibula": "fibula",
    "calcaneus": "calcaneus", "talus": "talus", "hip_bone": "hip_bone",
}

# group key -> (display name, [structure keys], note)
GROUPS = {
    "extensor_tendon": ("Quadriceps tendon continuing into the patellar ligament (rectus femoris and vasti tendon faces)", ["rectus_femoris_muscle_tendon", "vastus_lateralis_muscle_tendon", "vastus_medialis_muscle_tendon", "vastus_intermedius_muscle_tendon"],
                        "the source model draws these tendons as continuous shapes; it does not separate the quadriceps tendon, patella and patellar ligament, so say 'the quadriceps-patellar tendon' and do not point at the patellar ligament alone"),
    "hamstring_tendons": ("Hamstring tendons (tendon faces of the hamstring muscles)", ["long_head_of_biceps_femoris_tendon", "short_head_of_biceps_femoris_tendon", "semitendinosus_muscle_tendon", "semimembranosus_muscle_tendon"], ""),
    "rotator_cuff_tendons": ("Rotator cuff tendon (infraspinatus only is separated)", ["infraspinatus_muscle_tendon"], "supraspinatus, subscapularis and teres minor have no separate tendon shape in the source model"),
    "biceps_tendons": ("Biceps brachii tendons (long and short head)", ["long_head_of_biceps_brachii_tendon", "short_head_of_biceps_brachii_tendon"], ""),
    "articular_cartilage": ("Articular cartilage on the bone ends in the crop", [], "filled in automatically"),
    "gastrocnemius_soleus_tendons": ("Calf tendons joining the calcaneal tendon", ["medial_head_of_gastrocnemius_tendon", "lateral_head_of_gastrocnemius_tendon", "soleus_muscle_tendon", "calcaneal_tendon"], ""),
    "rotator_cuff": ("Rotator cuff (supraspinatus, infraspinatus, teres minor, subscapularis)", ["supraspinatus_muscle", "infraspinatus_muscle", "teres_minor_muscle", "subscapularis_muscle"],
                     "each muscle and its tendon are one mesh; the tendon end is not a separate shape, so say 'the cuff muscles and their tendons', never light a tendon alone"),
    "cruciate_ligaments": ("Cruciate ligaments (ACL and PCL)", ["anterior_cruciate_ligament", "posterior_cruciate_ligament"], ""),
    "menisci": ("Menisci (medial and lateral)", ["medial_meniscus", "lateral_meniscus"], ""),
    "tibial_collateral_ligament": ("Tibial (medial) collateral ligament, superficial and deep parts", ["superficial_part_of_tibial_collateral_ligament", "deep_part_of_tibial_collateral_ligament"], ""),
    "knee_ligaments": ("Knee ligaments (cruciates and collaterals)", ["anterior_cruciate_ligament", "posterior_cruciate_ligament", "superficial_part_of_tibial_collateral_ligament", "deep_part_of_tibial_collateral_ligament", "fibular_collateral_ligament"], ""),
    "patellar_retinacula": ("Patellar retinacula (medial and lateral)", ["medial_patellar_retinaculum", "lateral_patellar_retinaculum"], ""),
    "quadriceps": ("Quadriceps", ["rectus_femoris_muscle", "vastus_lateralis_muscle", "vastus_medialis_muscle", "vastus_intermedius_muscle"], "the quadriceps tendon and patellar ligament are NOT separate meshes in Z-Anatomy"),
    "hamstrings": ("Hamstrings", ["long_head_of_biceps_femoris", "short_head_of_biceps_femoris", "semitendinosus_muscle", "semimembranosus_muscle"], ""),
    "biceps_femoris": ("Biceps femoris (long and short head)", ["long_head_of_biceps_femoris", "short_head_of_biceps_femoris"], ""),
    "gastrocnemius": ("Gastrocnemius (medial and lateral head)", ["medial_head_of_gastrocnemius", "lateral_head_of_gastrocnemius"], ""),
    "calf_muscles": ("Calf (gastrocnemius, soleus, plantaris) with the calcaneal tendon", ["medial_head_of_gastrocnemius", "lateral_head_of_gastrocnemius", "soleus_muscle", "plantaris_muscle", "calcaneal_tendon"], ""),
    "fibularis_muscles": ("Fibularis (peroneal) muscles", ["fibularis_longus_muscle", "fibularis_brevis_muscle", "fibularis_tertius_muscle"], ""),
    "lateral_ankle_ligaments": ("Lateral ankle ligaments (ATFL, CFL, PTFL)", ["anterior_talofibular_ligament", "calcaneofibular_ligament", "posterior_talofibular_ligament"], "drawn as thin schematic strips by the source model"),
    "medial_ankle_ligaments": ("Medial (deltoid) ankle ligament complex", ["tibionavicular_ligament", "tibiocalcaneal_ligament", "posterior_tibiotalar_ligament"], "Z-Anatomy models three parts of the deltoid complex"),
    "tibiofibular_syndesmosis": ("Tibiofibular syndesmosis ligaments", ["anterior_tibiofibular_ligament", "posterior_tibiofibular_ligament", "transverse_tibiofibular_ligament"], ""),
    "ankle_bones": ("Ankle and hindfoot bones (tibia, fibula, talus, calcaneus)", ["tibia", "fibula", "talus", "calcaneus"], ""),
    "glenohumeral_ligaments": ("Glenohumeral ligaments (superior, middle, inferior)", ["superior_glenohumeral_ligament", "middle_glenohumeral_ligament", "inferior_glenohumeral_ligament"], ""),
    "acromioclavicular_ligaments": ("AC joint ligaments (acromioclavicular, conoid, trapezoid)", ["acromioclavicular_ligament", "conoid_ligament", "trapezoid_ligament"], ""),
    "deltoid": ("Deltoid (clavicular, acromial, scapular-spinal parts)", ["clavicular_part_of_deltoid_muscle", "acromial_part_of_deltoid_muscle", "scapular_spinal_part_of_deltoid_muscle"], ""),
    "pectoralis_major": ("Pectoralis major (clavicular, sternocostal, abdominal parts)", ["clavicular_head_of_pectoralis_major_muscle", "sternocostal_head_of_pectoralis_major_muscle", "abdominal_part_of_pectoralis_major_muscle"], ""),
    "trapezius": ("Trapezius (descending, transverse, ascending parts)", ["descending_part_of_trapezius_muscle", "transverse_part_of_trapezius_muscle", "ascending_part_of_trapezius_muscle"], ""),
    "rhomboids": ("Rhomboids (major and minor)", ["rhomboid_major_muscle", "rhomboid_minor_muscle"], ""),
    "triceps": ("Triceps brachii (long, lateral, medial head)", ["long_head_of_triceps_brachii", "lateral_head_of_triceps_brachii", "medial_head_of_triceps_brachii"], ""),
    "biceps": ("Biceps brachii (long and short head)", ["long_head_of_biceps_brachii", "short_head_of_biceps_brachii"], "the long head tendon runs inside the shoulder joint but is part of the muscle mesh here"),
    "hip_ligaments": ("Hip ligaments (iliofemoral, pubofemoral, ischiofemoral, ligament of head of femur)", ["descending_part_of_iliofemoral_ligament", "transverse_part_of_iliofemoral_ligament", "pubofemoral_ligament", "ischiofemoral_ligament", "ligament_of_head_of_femur"], ""),
    "iliofemoral_ligament": ("Iliofemoral ligament (descending and transverse parts)", ["descending_part_of_iliofemoral_ligament", "transverse_part_of_iliofemoral_ligament"], ""),
    "sacroiliac_ligaments": ("Sacro-iliac ligaments", ["anterior_sacro_iliac_ligament", "posterior_sacro_iliac_ligament", "interosseous_sacro_iliac_ligament"], ""),
    "glutes": ("Gluteal muscles", ["gluteus_maximus_muscle", "gluteus_medius_muscle", "gluteus_minimus_muscle"], ""),
    "hip_external_rotators": ("Deep hip external rotators", ["piriformis_muscle", "superior_gemellus_muscle", "inferior_gemellus_muscle", "obturator_internus", "obturator_externus", "quadratus_femoris_muscle"], ""),
    "iliopsoas": ("Iliopsoas (iliacus and psoas major)", ["iliacus_muscle", "psoas_major"], ""),
    "hip_flexors": ("Hip flexors (iliopsoas, rectus femoris, sartorius, TFL, pectineus)", ["iliacus_muscle", "psoas_major", "rectus_femoris_muscle", "sartorius_muscle", "tensor_fasciae_latae", "pectineus_muscle"], ""),
    "adductors": ("Adductors", ["adductor_longus", "adductor_brevis", "adductor_magnus", "adductor_minimus", "gracilis_muscle", "pectineus_muscle"], ""),
    "vertebral_column": ("Vertebral column (every vertebra in the crop, sacrum, coccyx)", [], "filled in automatically"),
    "lumbar_spine": ("Lumbar spine (L1 to L5 with their discs)", ["vertebra_l1", "vertebra_l2", "vertebra_l3", "vertebra_l4", "vertebra_l5", "intervertebral_disc_t12_l1", "intervertebral_disc_l1_l2", "intervertebral_disc_l2_l3", "intervertebral_disc_l3_l4", "intervertebral_disc_l4_l5", "intervertebral_disc_l5_s1"], ""),
    "thoracic_spine": ("Thoracic spine (T1 to T12)", [f"vertebra_t{i}" for i in range(1, 13)], ""),
    "cervical_spine": ("Cervical spine (C1 to C7)", [f"vertebra_c{i}" for i in range(1, 8)], ""),
    "intervertebral_discs": ("Intervertebral discs", [], "filled in automatically"),
    "spinal_ligaments": ("Spinal ligaments (longitudinal, supraspinous, interspinous)", ["anterior_longitudinal_ligament", "posterior_longitudinal_ligament", "supraspinous_ligament", "interspinous_ligaments"], "the ligamenta flava are not modelled in Z-Anatomy"),
    "longitudinal_ligaments": ("Anterior and posterior longitudinal ligaments", ["anterior_longitudinal_ligament", "posterior_longitudinal_ligament"], ""),
    "erector_spinae": ("Erector spinae (iliocostalis, longissimus, spinalis)", ["iliocostalis_lumborum_muscle", "iliocostalis_thoracis_muscle", "iliocostalis_colli_muscle", "longissimus_thoracis_muscle", "longissimus_capitis_muscle", "longissimus_colli_muscle", "spinalis_thoracis_muscle", "spinalis_capitis_muscle", "spinalis_colli_muscle"], "drawn as separate columns, unlike the merged shape in the body chart"),
    "multifidus": ("Multifidus (lumborum, thoracis, colli)", ["multifidus_lumborum_muscle", "multifidus_thoracis_muscle", "multifidus_colli_muscle"], ""),
    "deep_back": ("Deep back muscles (multifidus, rotatores, semispinalis, interspinales)", ["multifidus_lumborum_muscle", "multifidus_thoracis_muscle", "multifidus_colli_muscle", "rotatores", "semispinalis_thoracis_muscle", "semispinalis_colli_muscle", "interspinales_lumborum_muscles", "interspinales_thoracis_muscles", "interspinales_colli_muscles"], ""),
    "thoracolumbar_fascia": ("Thoracolumbar fascia (layers)", ["anterior_layer_of_thoracolumbar_fascia", "middle_layer_of_thoracolumbar_fascia", "posterior_layer_of_thoracolumbar_fascia"], ""),
}

# Things a reader will ask for that Z-Anatomy cannot show as their own shape. key -> (name, why, nearest context keys)
LIMITS = {
    "supraspinatus_tendon": ("Supraspinatus tendon", "the model marks no tendon faces on supraspinatus, so the tendon cannot be lit on its own", ["supraspinatus_muscle", "humerus"]),
    "subscapularis_tendon": ("Subscapularis tendon", "the model marks no tendon faces on subscapularis", ["subscapularis_muscle", "humerus"]),
    "teres_minor_tendon": ("Teres minor tendon", "the model marks no tendon faces on teres minor", ["teres_minor_muscle", "humerus"]),
    "rotator_cuff_tear": ("Rotator cuff tear", "a condition, not a structure; draw the cuff and explain the tear in text", ["rotator_cuff"]),
    "ligamentum_flavum": ("Ligamenta flava", "not modelled in Z-Anatomy", ["spinal_ligaments", "vertebral_column"]),
    "facet_joints": ("Facet (zygapophyseal) joints", "no separate joint or capsule meshes; the vertebrae show the facets only as bone surface", ["vertebral_column"]),
    "spinal_cord": ("Spinal cord and nerves", "nerves and cord are not part of this atlas", ["vertebral_column"]),
    "bursae": ("Bursae", "bursae are not baked into this atlas", []),
    "tendon_sheaths": ("Tendon sheaths", "not baked into this atlas", []),
    "interosseous_membrane": ("Interosseous membrane", "left out of this atlas", ["tibia", "fibula"]),
    "synovial_fluid": ("Synovial fluid", "cannot be drawn", []),
    "fat_pads": ("Fat pads (Hoffa's fat pad)", "left out of this atlas", ["patella", "tibia"]),
}

# muscles drawn faintly by default in each crop, so the picture reads as one limb without noise
CONTEXT = {
    "shoulder": ["clavicular_part_of_deltoid_muscle", "acromial_part_of_deltoid_muscle", "scapular_spinal_part_of_deltoid_muscle", "descending_part_of_trapezius_muscle",
                 "transverse_part_of_trapezius_muscle", "latissimus_dorsi_muscle", "teres_major_muscle", "long_head_of_triceps_brachii", "lateral_head_of_triceps_brachii",
                 "long_head_of_biceps_brachii", "short_head_of_biceps_brachii", "coracobrachialis_muscle", "clavicular_head_of_pectoralis_major_muscle", "sternocostal_head_of_pectoralis_major_muscle",
                 "pectoralis_minor_muscle", "levator_scapulae", "rhomboid_major_muscle", "rhomboid_minor_muscle", "serratus_anterior_muscle"],
    "knee": ["rectus_femoris_muscle", "vastus_lateralis_muscle", "vastus_medialis_muscle", "vastus_intermedius_muscle", "sartorius_muscle", "gracilis_muscle", "semitendinosus_muscle",
             "semimembranosus_muscle", "long_head_of_biceps_femoris", "short_head_of_biceps_femoris", "medial_head_of_gastrocnemius", "lateral_head_of_gastrocnemius", "popliteus_muscle",
             "tibialis_anterior_muscle", "soleus_muscle", "plantaris_muscle", "fibularis_longus_muscle"],
    "hip": ["gluteus_maximus_muscle", "gluteus_medius_muscle", "gluteus_minimus_muscle", "iliacus_muscle", "psoas_major", "rectus_femoris_muscle", "sartorius_muscle", "tensor_fasciae_latae",
            "pectineus_muscle", "adductor_longus", "adductor_brevis", "adductor_magnus", "piriformis_muscle", "obturator_internus", "quadratus_femoris_muscle", "vastus_lateralis_muscle", "long_head_of_biceps_femoris"],
    "ankle": ["tibialis_anterior_muscle", "tibialis_posterior_muscle", "soleus_muscle", "fibularis_longus_muscle", "fibularis_brevis_muscle", "flexor_hallucis_longus", "flexor_digitorum_longus",
              "extensor_digitorum_longus", "extensor_hallucis_longus", "medial_head_of_gastrocnemius", "lateral_head_of_gastrocnemius"],
    "spine": ["iliocostalis_lumborum_muscle", "iliocostalis_thoracis_muscle", "longissimus_thoracis_muscle", "spinalis_thoracis_muscle", "multifidus_lumborum_muscle", "quadratus_lumborum_muscle",
              "descending_part_of_trapezius_muscle", "transverse_part_of_trapezius_muscle", "ascending_part_of_trapezius_muscle", "latissimus_dorsi_muscle", "psoas_major"],
}

# new crops list muscles as glob patterns on structure keys (resolved against what was actually baked)
CONTEXT.update({
    "elbow": ["*biceps_brachii", "brachialis_muscle", "brachioradialis_muscle", "*triceps_brachii", "anconeus_muscle", "*pronator_teres", "supinator", "*flexor_carpi*", "*extensor_carpi*", "palmaris_longus_muscle", "*flexor_digitorum_superficialis", "extensor_digitorum*"],
    "wrist_hand": ["*flexor_carpi*", "*extensor_carpi*", "palmaris_longus_muscle", "*flexor_digitorum*", "*extensor_digitorum*", "*pollicis*", "*digiti_minimi*", "*interossei*", "lumbrical*", "pronator_quadratus", "brachioradialis_muscle", "extensor_indicis*"],
    "foot": ["*hallucis*", "*digitorum_brevis*", "*digitorum_longus*", "*digiti_minimi*", "quadratus_plantae*", "lumbrical*", "*interossei*", "tibialis_*", "fibularis_*", "soleus_muscle", "*of_gastrocnemius"],
    "chest": ["*pectoralis*", "serratus_anterior*", "*intercostal*", "rectus_abdominis*", "external_oblique*", "latissimus*", "*trapezius*", "transversus_thoracis*", "subclavius*", "*deltoid*", "*rhomboid*"],
    "skull": ["temporalis*", "masseter*", "sternocleidomastoid*"],
})


def ctx_match(region, key):
    import fnmatch
    return any(fnmatch.fnmatchcase(key, p) for p in CONTEXT.get(region, []))


# keep these out of each crop entirely (collection-path keywords in the Z-Anatomy file)
EXCLUDE_COLLECTIONS = {
    "elbow": ("Head", "Neck", "hand", "foot", "lower limb"),
    "wrist_hand": ("Head", "Neck", "foot", "lower limb"),
    "foot": ("Head", "Neck", "hand", "upper limb"),
    "chest": ("Head", "hand", "foot", "lower limb"),
    "skull": ("hand", "foot", "upper limb", "lower limb"),
    "shoulder": ("Head", "hand", "foot", "lower limb"),
    "knee": ("Head", "Neck", "hand", "foot", "upper limb"),
    "hip": ("Head", "Neck", "hand", "foot", "upper limb"),
    "ankle": ("Head", "Neck", "hand", "upper limb"),
    "spine": ("Head", "hand", "foot", "upper limb", "lower limb"),
}
KEEP_EVEN_IF_EXCLUDED = {"spine": ("hip_bone", "sacrum", "coccyx")}


# ---- what gets baked into each crop (glob patterns on structure keys); anything else is not drawable in that crop
BONES = {
    "elbow": ["humerus", "radius", "ulna"],
    "wrist_hand": ["radius", "ulna", "scaphoid_bone", "lunate_bone", "triquetrum_bone", "pisiform_bone", "trapezium_bone", "trapezoid_bone", "capitate_bone", "hamate_bone", "*metacarpal_bone", "*phalanx_of_*_of_hand"],
    "foot": ["tibia", "fibula", "talus", "calcaneus", "navicular_bone", "cuboid_bone", "*cuneiform_bone", "*metatarsal_bone", "sesamoid_bones_of_foot", "*phalanx_of_*_of_foot"],
    "chest": ["*_rib", "manubrium_of_sternum", "body_of_sternum", "sternum", "clavicle", "scapula", "vertebra_t*", "vertebra_c7", "vertebra_l1"],
    "skull": ["frontal_bone", "occipital_bone", "sphenoid_bone", "ethmoid_bone", "mandible", "vomer", "maxilla", "temporal_bone", "parietal_bone", "zygomatic_bone", "nasal_bone", "lacrimal_bone", "palatine_bone", "hyoid_bone", "vertebra_c1", "vertebra_c2", "vertebra_c3"],
    "shoulder": ["clavicle", "scapula", "humerus", "first_rib", "second_rib", "third_rib", "fourth_rib", "manubrium_of_sternum", "vertebra_c7", "vertebra_t1", "vertebra_t2", "vertebra_t3", "vertebra_t4"],
    "knee": ["femur", "tibia", "fibula", "patella"],
    "hip": ["hip_bone", "sacrum", "coccyx", "femur", "vertebra_l4", "vertebra_l5"],
    "ankle": ["tibia", "fibula", "talus", "calcaneus", "navicular_bone", "cuboid_bone", "*cuneiform_bone", "*metatarsal_bone", "sesamoid_bones_of_foot"],
    "spine": ["vertebra_*", "sacrum", "coccyx", "hip_bone"],
}
CARTILAGE = {
    "elbow": [], "wrist_hand": ["articular_disc_of_distal_radio_ulnar_joint"], "foot": [],
    "chest": ["costal_cartilage_*", "intervertebral_disc_t*"], "skull": ["*temporomandibular*", "intervertebral_disc_c2_c3"],
    "shoulder": ["glenoid_labrum", "articular_disc_of_acromioclavicular_joint"],
    "knee": ["medial_meniscus", "lateral_meniscus"],
    "hip": ["acetabular_labrum", "intervertebral_disc_l4_l5", "intervertebral_disc_l5_s1"],
    "ankle": [],
    "spine": ["intervertebral_disc_*"],
}
LIGAMENTS = {
    "elbow": ["annular_ligament_of_radius", "radial_collateral_ligament", "ulnar_collateral_ligament", "quadrate_ligament"],
    "wrist_hand": ["*carpal*", "*carpo*", "*pisi*", "*piso*", "*ulno*", "*radio*", "*scapho*", "*lunotri*", "*triquetro*", "*capito*", "*trapezo*", "*of_wrist_joint", "collateral_metacarpophalangeal_ligaments", "collateral_interphalangeal_ligaments_of_hand", "palmar_interphalangeal_ligaments", "deep_transverse_metacarpal_ligament"],
    "foot": ["*"],
    "chest": ["*costo*", "radiate_ligament_of_head_of_rib", "intra_articular_ligament_of_head_of_rib", "*sterno*", "*costal*", "*longitudinal*"],
    "skull": ["*temporomandibular*", "sphenomandibular*", "stylohyoid*", "stylomandibular*", "*atlanto*", "tectorial*", "alar*", "apical*", "cruciate_ligament_of_atlas", "nuchal*"],
    "shoulder": ["*glenohumeral*", "coracohumeral*", "*acromio*", "*coraco_acromial*", "conoid*", "trapezoid*", "transverse_humeral*", "*transverse_scapular*"],
    "knee": ["*"],
    "hip": ["*femoral*", "*femur*", "pubofemoral*", "transverse_acetabular*", "inguinal*", "iliolumbar*", "*sacro_iliac*", "sacrospinous*", "sacrotuberous*"],
    "ankle": ["*"],
    "spine": ["*longitudinal*", "supraspinous*", "interspinous*", "iliolumbar*", "*sacro_iliac*", "sacrospinous*", "sacrotuberous*", "intertransverse*"],
}
_OLD_NEVER = ["*phalangeal*", "*metatarsophalangeal*", "*metatarsal_ligaments", "deep_transverse_metatarsal*", "superficial_transverse_metatarsal*", "*interphalangeal*", "*metacarpal*", "*carpal*"]
LIGAMENT_NEVER = {r: _OLD_NEVER for r in ("shoulder", "knee", "hip", "ankle", "spine", "elbow", "chest", "skull")}
LIGAMENT_NEVER.update({"wrist_hand": [], "foot": ["*carpal*", "*metacarpal*", "*of_hand"]})
CAPSULES = {"elbow": ["articular_capsule_of_elbow_joint"], "wrist_hand": ["articular_capsule_of_radiocarpal_joint", "articular_capsules_of_metacarpophalangeal_joints", "articular_capsules_of_proximal_interphalangeal_joints", "articular_capsules_of_distal_interphalangeal_joints"], "foot": [], "chest": [], "skull": ["articular_capsule_of_temporomandibular_joint"], "shoulder": ["articular_capsule_of_glenohumeral_joint", "articular_capsule_of_acromioclavicular_joint"], "knee": ["articular_capsule_of_knee_joint"],
            "hip": ["articular_capsule_of_hip_joint"], "ankle": [], "spine": []}
FASCIAE = {"elbow": [], "wrist_hand": ["extensor_retinaculum_of_wrist", "flexor_retinaculum_of_hand", "palmar_aponeurosis"], "foot": ["plantar_aponeurosis", "superior_extensor_retinaculum", "inferior_extensor_retinaculum", "flexor_retinaculum_of_foot"], "chest": [], "skull": [], "shoulder": [], "knee": ["iliotibial_tract", "lateral_patellar_retinaculum", "medial_patellar_retinaculum"], "hip": ["iliotibial_tract"],
           "ankle": ["plantar_aponeurosis"], "spine": ["anterior_layer_of_thoracolumbar_fascia", "middle_layer_of_thoracolumbar_fascia", "posterior_layer_of_thoracolumbar_fascia"]}
# muscles baked = CONTEXT[region] plus every member of these groups
MUSCLE_GROUPS = {
    "shoulder": ["rotator_cuff", "deltoid", "pectoralis_major", "trapezius", "rhomboids", "triceps", "biceps"],
    "knee": ["quadriceps", "hamstrings", "gastrocnemius", "calf_muscles", "fibularis_muscles"],
    "hip": ["glutes", "hip_external_rotators", "iliopsoas", "hip_flexors", "adductors", "hamstrings"],
    "ankle": ["calf_muscles", "fibularis_muscles"],
    "spine": ["erector_spinae", "deep_back"],
}
KEYMAP = {"atlas_c1": "vertebra_c1", "axis_c2": "vertebra_c2"}

# vertebra shorthands: l5, t7, c3 ...
for _p, _n in (("c", 7), ("t", 12), ("l", 5)):
    for _i in range(1, _n + 1):
        ALIASES[f"{_p}{_i}"] = f"vertebra_{_p}{_i}"
ALIASES.update({"s1": "sacrum", "atlas": "vertebra_c1", "axis": "vertebra_c2"})


# ------------------------------------------------------------------ Part 3 regions: elbow, wrist_hand, foot, chest, skull
_ORD = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth"]
_FING = ["first", "second", "third", "fourth", "fifth"]
_carpals = ["scaphoid_bone", "lunate_bone", "triquetrum_bone", "pisiform_bone", "trapezium_bone", "trapezoid_bone", "capitate_bone", "hamate_bone"]
_metac = [f"{o}_metacarpal_bone" for o in _FING]
_phal_hand = [f"{r}_phalanx_of_{o}_finger_of_hand" for o in _FING for r in ("proximal", "middle", "distal") if not (o == "first" and r == "middle")]
_phal_foot = [f"{r}_phalanx_of_{o}_finger_of_foot" for o in _FING for r in ("proximal", "middle", "distal") if not (o == "first" and r == "middle")]
_meta_foot = [f"{o}_metatarsal_bone" for o in _FING]
_tarsal = ["talus", "calcaneus", "navicular_bone", "cuboid_bone", "medial_cuneiform_bone", "intermediate_cuneiform_bone", "lateral_cuneiform_bone"]
_skull_cranial = ["frontal_bone", "occipital_bone", "sphenoid_bone", "ethmoid_bone", "temporal_bone", "parietal_bone"]
_skull_face = ["mandible", "maxilla", "zygomatic_bone", "nasal_bone", "lacrimal_bone", "palatine_bone", "vomer"]
GROUPS.update({
    "temporomandibular_joint": ("Temporomandibular joint (capsule, disc, lateral ligament)", ["articular_capsule_of_temporomandibular_joint", "articular_disc_of_temporomandibular_joint", "lateral_temporomandibular_ligament"], ""),
    "pronator_teres": ("Pronator teres (both heads)", ["superficial_head_of_pronator_teres", "deep_head_of_pronator_teres"], ""),
    "extensor_carpi_ulnaris": ("Extensor carpi ulnaris (both heads)", ["humeral_head_of_extensor_carpi_ulnaris", "ulnar_head_of_extensor_carpi_ulnaris"], ""),
    "interossei": ("Interossei of the hand", ["dorsal_interossei_muscles_of_hand", "palmar_interossei_muscles"], ""),
    "intercostal_muscles": ("Intercostal muscles", [], "filled in automatically"),
    "forearm_bones": ("Forearm bones (radius and ulna)", ["radius", "ulna"], ""),
    "carpal_bones": ("Carpal bones (8 wrist bones)", _carpals, ""),
    "scaphoid_lunate": ("Scaphoid and lunate", ["scaphoid_bone", "lunate_bone"], ""),
    "metacarpals": ("Metacarpal bones", _metac, ""),
    "finger_bones": ("Finger bones (phalanges of the hand)", _phal_hand, ""),
    "thumb": ("Thumb (first metacarpal and its phalanges)", ["first_metacarpal_bone", "proximal_phalanx_of_first_finger_of_hand", "distal_phalanx_of_first_finger_of_hand"], ""),
    "hand_bones": ("All hand bones", _carpals + _metac + _phal_hand, ""),
    "elbow_ligaments": ("Elbow ligaments (ulnar and radial collateral, annular, quadrate)", ["ulnar_collateral_ligament", "radial_collateral_ligament", "annular_ligament_of_radius", "quadrate_ligament"], ""),
    "wrist_ligaments": ("Wrist (radiocarpal and intercarpal) ligaments", [], "filled in automatically"),
    "tarsal_bones": ("Tarsal bones (talus, calcaneus, navicular, cuboid, cuneiforms)", _tarsal, ""),
    "metatarsals": ("Metatarsal bones", _meta_foot, ""),
    "toe_bones": ("Toe bones (phalanges of the foot)", _phal_foot, ""),
    "foot_bones": ("All foot bones", _tarsal + _meta_foot + _phal_foot, ""),
    "ribs": ("Ribs 1 to 12", [f"{o}_rib" for o in _ORD], ""),
    "costal_cartilages": ("Costal cartilages", [f"costal_cartilage_of_{o}_rib" for o in _ORD[:10]], ""),
    "sternum": ("Sternum (manubrium and body)", ["manubrium_of_sternum", "body_of_sternum"], ""),
    "rib_cage": ("Rib cage (ribs, costal cartilages, sternum)", [f"{o}_rib" for o in _ORD] + [f"costal_cartilage_of_{o}_rib" for o in _ORD[:10]] + ["manubrium_of_sternum", "body_of_sternum"], ""),
    "cranial_bones": ("Cranial bones (frontal, parietal, temporal, occipital, sphenoid, ethmoid)", _skull_cranial, ""),
    "facial_bones": ("Facial bones (mandible, maxilla, zygomatic, nasal, lacrimal, palatine, vomer)", _skull_face, ""),
    "skull_bones": ("All skull bones", _skull_cranial + _skull_face, ""),
})
ALIASES.update({
    # elbow / forearm
    "radius": "radius", "ulna": "ulna", "forearm": "forearm_bones", "forearm_bone": "forearm_bones", "olecranon": "ulna", "funny_bone": "ulna",
    "ucl": "ulnar_collateral_ligament", "tommy_john": "ulnar_collateral_ligament", "ulnar_collateral": "ulnar_collateral_ligament",
    "rcl": "radial_collateral_ligament", "annular_ligament": "annular_ligament_of_radius", "elbow_capsule": "articular_capsule_of_elbow_joint",
    "biceps": "biceps", "triceps": "triceps", "brachialis": "brachialis_muscle", "brachioradialis": "brachioradialis_muscle", "anconeus": "anconeus_muscle",
    "pronator_teres": "pronator_teres", "supinator_muscle": "supinator", "elbow_ligaments": "elbow_ligaments",
    "tennis_elbow": "tennis_elbow", "golfers_elbow": "golfers_elbow", "lateral_epicondylitis": "tennis_elbow", "medial_epicondylitis": "golfers_elbow",
    "lateral_epicondyle": "epicondyles", "medial_epicondyle": "epicondyles", "olecranon_bursa": "bursae",
    # wrist and hand
    "scaphoid": "scaphoid_bone", "lunate": "lunate_bone", "triquetrum": "triquetrum_bone", "triquetral": "triquetrum_bone", "pisiform": "pisiform_bone",
    "trapezium": "trapezium_bone", "trapezoid": "trapezoid_bone", "capitate": "capitate_bone", "hamate": "hamate_bone", "hook_of_hamate": "hamate_bone",
    "carpals": "carpal_bones", "carpal_bone": "carpal_bones", "wrist_bones": "carpal_bones", "wrist": "carpal_bones", "metacarpals": "metacarpals", "metacarpal": "metacarpals",
    "knuckles": "metacarpals", "phalanges": "finger_bones", "fingers": "finger_bones", "finger_bones": "finger_bones", "hand_bones": "hand_bones", "thumb": "thumb",
    "boxers_fracture": "fifth_metacarpal_bone", 
    "wrist_ligaments": "wrist_ligaments", "wrist_capsule": "articular_capsule_of_radiocarpal_joint", "tfcc": "tfcc", "triangular_fibrocartilage": "tfcc",
    "carpal_tunnel": "carpal_tunnel", "carpal_tunnel_syndrome": "carpal_tunnel", "median_nerve": "carpal_tunnel", 
     "extensor_retinaculum": "extensor_retinaculum_of_wrist", "thenar": "thenar_muscles", "hypothenar": "hypothenar_muscles",
    "lumbricals": "lumbrical_muscles_of_hand", "interossei": "interossei", "a2_pulley": "finger_pulleys", "finger_pulleys": "finger_pulleys", "trigger_finger": "finger_pulleys",
    "finger_tendon_sheath": "tendon_sheaths", "flexor_carpi_radialis": "flexor_carpi_radialis", "extensor_carpi_ulnaris": "extensor_carpi_ulnaris",
    # foot
    "tarsal": "tarsal_bones", "foot_bones": "foot_bones", "metatarsal": "metatarsals", "metatarsals": "metatarsals", "toes": "toe_bones", "toe_bones": "toe_bones", "big_toe": "first_metatarsal_bone",
    "talus_bone": "talus", "navicular": "navicular_bone", "cuboid": "cuboid_bone", "cuneiforms": "tarsal_bones", "sesamoids": "sesamoid_bones_of_foot", "jones_fracture": "fifth_metatarsal_bone",
    "bunion": "bunion", "hallux_valgus": "bunion", "flat_foot": "foot_arches", "arches": "foot_arches", "foot_arch": "foot_arches", "heel_pad": "fat_pads",
    "flexor_hallucis_longus": "flexor_hallucis_longus", "abductor_hallucis": "abductor_hallucis",
    # chest
    "rib": "ribs", "ribs": "ribs", "rib_cage": "rib_cage", "ribcage": "rib_cage", "thoracic_cage": "rib_cage", "sternum": "sternum", "breastbone": "sternum", "manubrium": "manubrium_of_sternum",
    "costal_cartilage": "costal_cartilages", "costal_cartilages": "costal_cartilages", "rib_cartilage": "costal_cartilages", "intercostals": "intercostal_muscles", "intercostal_muscles": "intercostal_muscles",
    "xiphoid": "xiphoid_process", "xiphoid_process": "xiphoid_process", "thoracic_vertebrae": "thoracic_spine",
    "costochondritis": "costal_cartilages", "lungs": "thoracic_organs", "heart": "thoracic_organs", "diaphragm": "thoracic_organs", "pleura": "thoracic_organs", "intercostal_nerves": "thoracic_organs",
    "thoracic_outlet": "thoracic_outlet_syndrome", "thoracic_outlet_syndrome": "thoracic_outlet_syndrome",
    # skull
    "cranium": "cranial_bones", "cranial_bones": "cranial_bones", "facial_bones": "facial_bones", "skull_bones": "skull_bones", "skull": "skull_bones", "jaw": "mandible", "jawbone": "mandible", "lower_jaw": "mandible",
    "upper_jaw": "maxilla", "cheekbone": "zygomatic_bone", "zygomatic": "zygomatic_bone", "frontal": "frontal_bone", "occipital": "occipital_bone", "temporal": "temporal_bone", "parietal": "parietal_bone",
    "sphenoid": "sphenoid_bone", "ethmoid": "ethmoid_bone", "hyoid": "hyoid_bone", "nasal_bones": "nasal_bone", "tmj": "temporomandibular_joint", "temporomandibular_joint": "temporomandibular_joint",
    "tmj_ligaments": "temporomandibular_joint", "tmj_disc": "temporomandibular_joint", "temporalis_muscle": "temporalis_muscle", "masseter": "masseter_muscle", "masseter_muscle": "masseter_muscle",
    "brain": "brain_and_nerves", "meninges": "brain_and_nerves", "cranial_nerves": "brain_and_nerves", "eye": "brain_and_nerves", "eyes": "brain_and_nerves", "teeth": "teeth", "sutures": "cranial_sutures",
    "coronal_suture": "cranial_sutures", "sagittal_suture": "cranial_sutures", "paranasal_sinuses": "sinuses", "sinuses": "sinuses", "foramen_magnum": "foramen_magnum",
})
LIMITS.update({
    "masseter_muscle": ("Masseter", "the masseter is not baked in this atlas; temporalis and the mandible can be drawn", ["temporalis_muscle", "mandible"]),
    "tennis_elbow": ("Tennis elbow (lateral epicondylitis)", "a condition, not a structure; draw the common extensor origin and humerus, explain the tendinopathy in text", ["humerus", "radius", "extensor_carpi_radialis_longus_muscle"]),
    "golfers_elbow": ("Golfer's elbow (medial epicondylitis)", "a condition, not a structure; draw the humerus and flexor muscles and explain in text", ["humerus", "ulna", "pronator_teres"]),
    "epicondyles": ("Humeral epicondyles", "landmarks on the humerus surface, not separate shapes; light the humerus instead", ["humerus"]),
    "tfcc": ("Triangular fibrocartilage complex (TFCC)", "only the articular disc of the distal radio-ulnar joint is modelled, not the whole complex", ["radius", "ulna", "articular_disc_of_distal_radio_ulnar_joint"]),
    "carpal_tunnel": ("Carpal tunnel and median nerve", "nerves are not in this atlas; the carpal bones and flexor retinaculum can be drawn, the tunnel contents cannot", ["flexor_retinaculum_of_hand", "carpal_bones"]),
    "thenar_muscles": ("Thenar muscles (as a set)", "the individual muscles can be drawn where baked; there is no single thenar shape", ["first_metacarpal_bone"]),
    "hypothenar_muscles": ("Hypothenar muscles (as a set)", "the individual muscles can be drawn where baked; there is no single hypothenar shape", ["fifth_metacarpal_bone"]),
    "finger_pulleys": ("Finger flexor pulleys (A1 to A5)", "annular pulleys are not modelled; draw the phalanges and metacarpals and explain the pulley in text", ["finger_bones", "metacarpals"]),
    "bunion": ("Bunion (hallux valgus)", "a condition, not a structure; draw the first metatarsal and big-toe phalanges and explain in text", ["first_metatarsal_bone", "toe_bones"]),
    "foot_arches": ("Arches of the foot", "an arrangement of bones and ligaments, not one shape; draw the tarsal and metatarsal bones and the plantar aponeurosis", ["foot_bones", "plantar_aponeurosis"]),
    "xiphoid_process": ("Xiphoid process", "a small landmark on the sternum, not baked as its own shape", ["body_of_sternum"]),
    "thoracic_organs": ("Lungs, heart, diaphragm, pleura, intercostal nerves", "organs and nerves are not part of this atlas", ["rib_cage"]),
    "thoracic_outlet_syndrome": ("Thoracic outlet syndrome", "a condition involving nerves and vessels, which are not in this atlas; first rib and clavicle can be drawn", ["first_rib", "clavicle"]),
    "brain_and_nerves": ("Brain, meninges, eyes, cranial nerves", "soft organs and nerves are not part of this atlas; the skull bones can be drawn", ["cranial_bones"]),
    "teeth": ("Teeth", "teeth are not baked into this atlas", ["mandible", "maxilla"]),
    "cranial_sutures": ("Cranial sutures", "sutures are joins between bones, not separate shapes; the bones themselves are drawn", ["cranial_bones"]),
    "sinuses": ("Paranasal sinuses", "air spaces are not modelled", ["maxilla", "frontal_bone", "ethmoid_bone"]),
    "foramen_magnum": ("Foramen magnum", "an opening, not a shape; light the occipital bone", ["occipital_bone"]),
})
