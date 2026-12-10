# Baseline report (Part 1): what the skill could not do before the upgrade

Measured with `scripts/anatomy.py lookup` and by building `assets/example-rotator-cuff.json`. Picture: `assets/baseline/before-rotator-cuff.png`.

## Benchmark topics (rebuild these after every part and compare)

| # | topic | figure result at baseline | what the slide shows instead |
|---|---|---|---|
| 1 | rotator cuff | only infraspinatus lit; supraspinatus, teres minor, subscapularis cannot be drawn | plain oval and two grey bars |
| 2 | ACL | CANNOT DRAW, no context offered | text only |
| 3 | Achilles tendon | drawn (omm atlas, back view) | works, but no bone (calcaneus) context |
| 4 | plantar fascia | CANNOT DRAW | text only; nearest context is "shins" |
| 5 | spine | CANNOT DRAW | context "back" muscles only |
| 6 | scapula | CANNOT DRAW (bones) | no context at all |
| 7 | hip joint | NOT RECOGNISED | nothing |
| 8 | meniscus | CANNOT DRAW | no context at all |
| 9 | wrist | NOT RECOGNISED | nothing |
| 10 | shin splints | NOT RECOGNISED | nothing |
| extra | femur | CANNOT DRAW (bones) | no context |

Result: 1 of 11 drawn properly, 3 not even recognised, 7 undrawable.

## Defects seen in the built rotator cuff post

1. Bones in `art` slides are plain rounded bars; the muscle is a flat oval. This is the "just a line" problem.
2. A rotator-cuff cover lights two shoulder-blade patches only (infraspinatus). The cover looks like the whole cuff is lit, which overstates what is drawn.
3. The arm-raise diagram: the label "Arm lifted out to the side" is cut off at the right edge, and "Arm by your side" overlaps the trunk bar. Export QA did not catch either.
4. Subscapularis, supraspinatus and teres minor get only a NOTE line from the builder, not a visual.

## Root causes

- Both atlases (graves, omm) are muscle drawings with no skeleton, ligament or tendon art except the Achilles.
- `art_kit.py` has no bone shapes, so `origin_insertion`, `joint_arc` and `lever` draw bars.
- Theme is tied to body area, and there is a single font, so every post looks alike.

## Targets for the next parts

- Part 2: bone, tendon and ligament art so topics 2 to 8 and 11 are drawable.
- Part 3: automatic choice of source per slide, and recognition of joint and condition names (topics 7, 9, 10).
- Part 4: per-post palette, font and layout variety.
- Part 5: replace bar bones in the diagram kit; fix label clipping.
