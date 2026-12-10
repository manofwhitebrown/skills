# Figure engine reference

The body figure is drawn from two open-source vector atlases (see `assets/atlas/CREDITS.md`):

| atlas | strengths | gaps |
|---|---|---|
| `graves` (default) | very detailed: separate heads and parts, face, hands, feet, tendons | no serratus anterior, erector spinae, soleus, iliopsoas, TFL; pectoralis and gastrocnemius are single shapes |
| `omm` | adds serratus anterior, erector spinae, soleus, iliopsoas, TFL, Achilles tendon, calf heads | simpler drawing; some parts are merged groups |

The engine picks the atlas that can draw the most of the post's regions (ties go to `graves`) and uses it on every slide. Override with `"figure": "graves" | "omm" | "classic"`.

## Tools

```bash
python scripts/anatomy.py lookup "rotator cuff" serratus brachialis   # drawable? which atlas? what is missing?
python scripts/anatomy.py list                                        # everything below
python scripts/anatomy.py preview biceps triceps --theme sunset --out p.png   # picture of the highlight, front and back
python scripts/anatomy.py check content.json                          # audit a finished content file
```

## Groups (light several parts, each its own tone when 3 or fewer)

| group | parts |
|---|---|
| `biceps` | `biceps_long_head`, `biceps_short_head` |
| `triceps` | `triceps_long_head`, `triceps_lateral_head`, `triceps_medial_head` |
| `shoulders` | `delt_anterior`, `delt_lateral`, `delt_posterior` |
| `chest` | `pectoralis_major` |
| `traps` | `traps_upper`, `traps_middle`, `traps_lower` |
| `lats` | `latissimus_dorsi` |
| `back` | `latissimus_dorsi`, `traps_upper`, `traps_middle`, `traps_lower`, `infraspinatus`, `erector_spinae` |
| `rotator_cuff` | `infraspinatus` |
| `forearm_flexors` | `flexor_carpi_radialis`, `palmaris_longus`, `flexor_digitorum_superficialis`, `flexor_carpi_ulnaris`, `pronator_teres` |
| `forearm_extensors` | `extensor_carpi_radialis_longus`, `extensor_digitorum`, `extensor_carpi_ulnaris` |
| `forearms` | `flexor_carpi_radialis`, `palmaris_longus`, `flexor_digitorum_superficialis`, `flexor_carpi_ulnaris`, `pronator_teres`, `extensor_carpi_radialis_longus`, `extensor_digitorum`, `extensor_carpi_ulnaris`, `brachioradialis` |
| `abs` | `rectus_abdominis` |
| `obliques` | `external_oblique` |
| `core` | `rectus_abdominis`, `external_oblique`, `serratus_anterior` |
| `glutes` | `gluteus_maximus`, `gluteus_medius` |
| `adductors` | `adductor_longus`, `gracilis`, `pectineus`, `adductor_magnus` |
| `quads` | `rectus_femoris`, `vastus_lateralis`, `vastus_medialis` |
| `hamstrings` | `biceps_femoris`, `semitendinosus`, `semimembranosus` |
| `calves` | `gastrocnemius`, `soleus`, `achilles` |
| `calf_muscles` | `gastrocnemius_lateral_head`, `gastrocnemius_medial_head`, `soleus` |
| `shins` | `tibialis_anterior`, `fibularis_longus`, `extensor_digitorum_longus`, `extensor_hallucis_longus` |
| `hip_flexors` | `iliopsoas`, `rectus_femoris`, `sartorius`, `tensor_fasciae_latae` |
| `neck` | `sternocleidomastoid`, `platysma` |
| `serratus` | `serratus_anterior` |

## Parts (light exactly one)

| part | muscle | area | atlas | views |
|---|---|---|---|---|
| `biceps_long_head` | Biceps brachii, long head | upper arm | graves | front |
| `biceps_short_head` | Biceps brachii, short head | upper arm | graves | front |
| `triceps_long_head` | Triceps brachii, long head | upper arm | graves | back/front |
| `triceps_lateral_head` | Triceps brachii, lateral head | upper arm | graves | back/front |
| `triceps_medial_head` | Triceps brachii, medial head | upper arm | graves | back |
| `anconeus` | Anconeus | elbow | graves | back |
| `brachioradialis` | Brachioradialis | forearm | graves | back/front |
| `flexor_carpi_radialis` | Flexor carpi radialis | forearm | graves | front |
| `palmaris_longus` | Palmaris longus | forearm | graves | front |
| `flexor_digitorum_superficialis` | Flexor digitorum superficialis | forearm | graves | front |
| `flexor_carpi_ulnaris` | Flexor carpi ulnaris | forearm | graves | back |
| `pronator_teres` | Pronator teres | forearm | graves | front |
| `pronator_quadratus` | Pronator quadratus | forearm | graves | front |
| `extensor_carpi_radialis_longus` | Extensor carpi radialis longus | forearm | graves | front |
| `extensor_digitorum` | Extensor digitorum | forearm | graves | back |
| `extensor_carpi_ulnaris` | Extensor carpi ulnaris | forearm | graves | back |
| `delt_anterior` | Deltoid, anterior part | shoulder | graves+omm | front |
| `delt_lateral` | Deltoid, lateral (middle) part | shoulder | graves+omm | back/front |
| `delt_posterior` | Deltoid, posterior part | shoulder | graves+omm | back |
| `infraspinatus` | Infraspinatus | shoulder | graves | back |
| `posterior_rotator_cuff` | Infraspinatus + teres minor (drawn as one) | shoulder | omm | back |
| `pectoralis_major` | Pectoralis major | chest | graves+omm | front |
| `serratus_anterior` | Serratus anterior | ribcage | omm | front |
| `traps_upper` | Trapezius, upper fibres | back | graves | back/front |
| `traps_middle` | Trapezius, middle fibres | back | graves | back |
| `traps_lower` | Trapezius, lower fibres | back | graves | back |
| `latissimus_dorsi` | Latissimus dorsi | back | graves+omm | back/front |
| `erector_spinae` | Erector spinae (group) | back | omm | back |
| `sternocleidomastoid` | Sternocleidomastoid | neck | graves+omm | back/front |
| `platysma` | Platysma | neck | graves | front |
| `rectus_abdominis` | Rectus abdominis | abdomen | graves+omm | front |
| `external_oblique` | External oblique | abdomen | graves+omm | back/front |
| `gluteus_maximus` | Gluteus maximus | hip | graves+omm | back |
| `gluteus_medius` | Gluteus medius | hip | graves+omm | back/front |
| `tensor_fasciae_latae` | Tensor fasciae latae | hip | omm | front |
| `iliopsoas` | Iliopsoas (iliacus + psoas major) | hip | omm | front |
| `sartorius` | Sartorius | thigh | graves+omm | front |
| `gracilis` | Gracilis | thigh | graves | front |
| `adductor_longus` | Adductor longus | thigh | graves | front |
| `pectineus` | Pectineus | thigh | graves | front |
| `adductor_magnus` | Adductor magnus | thigh | graves | back |
| `iliotibial_tract` | Iliotibial tract (IT band) | thigh | graves+omm | back/front |
| `rectus_femoris` | Rectus femoris | thigh | graves+omm | front |
| `vastus_lateralis` | Vastus lateralis | thigh | graves+omm | front |
| `vastus_medialis` | Vastus medialis | thigh | graves+omm | front |
| `biceps_femoris` | Biceps femoris | thigh | graves+omm | back |
| `semitendinosus` | Semitendinosus | thigh | graves | back/front |
| `semimembranosus` | Semimembranosus | thigh | graves | back |
| `medial_hamstrings` | Medial hamstrings (semitendinosus + semimembranosus) | thigh | omm | back |
| `tibialis_anterior` | Tibialis anterior | lower leg | graves+omm | front |
| `fibularis_longus` | Fibularis (peroneus) longus | lower leg | graves | front |
| `fibularis_group` | Fibularis (peroneal) group | lower leg | omm | front |
| `extensor_digitorum_longus` | Extensor digitorum longus | lower leg | graves | front |
| `extensor_hallucis_longus` | Extensor hallucis longus | lower leg | graves | front |
| `gastrocnemius` | Gastrocnemius | calf | graves+omm | back/front |
| `gastrocnemius_lateral_head` | Gastrocnemius, lateral head | calf | omm | back |
| `gastrocnemius_medial_head` | Gastrocnemius, medial head | calf | omm | back |
| `soleus` | Soleus | calf | omm | back |
| `achilles` | Achilles tendon | ankle | omm | back |

Joint zones (soft approximate glows): `elbow`, `knee`, `hip`, `ankle`, `shoulder_joint`.

## Cannot be drawn (do not claim they are lit)

Brachialis, Supraspinatus, Subscapularis, Teres minor, Teres major, Rhomboid major and minor, Levator scapulae, Coracobrachialis, Pectoralis minor, Vastus intermedius, Gluteus minimus, Piriformis, Transversus abdominis, Internal oblique, Quadratus lumborum, Multifidus, Diaphragm, Pelvic floor muscles, Tibialis posterior, Popliteus, Flexor hallucis longus, Spine / vertebrae, Bones, Cruciate ligaments (ACL/PCL), Ligaments, Meniscus, Rotator cuff tendons, Hand muscles, Foot muscles / plantar fascia, Facial muscles.

For these: show the nearest drawable context (`lookup` names it), then use text or an `art` slide (`references/custom-art.md`). Common aliases work, for example "glutes", "inner thigh", "peroneals", "six pack", "rear delts".

## Adding or fixing a part

1. Confirm an atlas element really shows that muscle (preview it with `anatomy.py preview`).
2. Edit `scripts/tools/build_registry.py` and run it. 3. Run `python scripts/selftest.py`. Never map a merged drawing to a single named head.

## Exercise figure (start / middle / end)
`scripts/exercise_figure.py` draws the same three-panel figure for every post: numbered stage chips, arrows, optional notes, target lit in each panel, credit line. Spec: `{"title","region","side","stages":[{"label","note","view","hi","show"}]}`. CLI: `python scripts/exercise_figure.py spec.json out.png [--theme volt]`; in code: `figure(c, br, x, y_top, w, h, spec)`. Any of the 10 Z-Anatomy regions works. Use the pose-appropriate view per stage; the art is static anatomy, so the stages show the target from the angle that best explains each phase.
