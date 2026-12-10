# Slide recipes by kind

Pick the recipe, then adapt it to the post's **objective** (see the table at the end). Rules that apply to every recipe:
- Slide 1 is the `cover`; the last slide is the `takeaway`.
- No two neighbouring slides share a type. The one exception is `points`, which may repeat only with a different `layout`. Where a recipe lists two similar slides, swap one for `bigtext`, `compare`, `art` or `spotlight`.
- At least one `spotlight`, `bigtext`, `art` or `compare` slide per post (the linter enforces this).
- The `myth` slide is for a **real, documentable** misconception. If there is none, use `compare`, `bigtext` or `mistakes` instead. Never invent a myth to drive comments.

## muscle (7 slides default)
1. `cover`: hook (see `hooks.md`)
2. `map`: where it sits, what it crosses
3. `spotlight`: one callout per head or part (with `part`), or `facts` if only one drawable shape
4. `facts`: parts/heads, starts at, attaches to, nerve supply (only if verified)
5. `points` or `art`: what it does (2-3 jobs); `art` when a movement or lever explains it faster
6. `exercises` or `mistakes`: 3-4 items with one cue each
7. `takeaway`
Add `myth` (slide 7, takeaway becomes 8) only when a real misconception exists. Add `compare` when a neighbouring muscle is commonly confused with it.

## comparison / pair (6-7 slides) *(new)*
1. `cover` (hook type `comparison` or `misconception`), 2. `map` or `spotlight` (both lit when drawable; deep muscles stay unlit and are explained in text), 3. `compare` (3-5 rows: crosses, position, job, typical exercise), 4. `art` (lever, origin-insertion or chain), 5. `bigtext` (the one thing to remember), 6. `takeaway`. Reference fixture: `assets/example-comparison.json`.

## tendon / ligament (6-7 slides)
1. `cover`, 2. `map` (nearest joint zone), 3. `facts` (connects what to what, other names, load it handles), 4. `art` or `bigtext` (what it does, e.g. the spring idea), 5. `mistakes` or `points` (why it gets overloaded: general, not diagnostic), 6. `myth` only if real, 7. `takeaway` (gradual loading, see a professional for pain)

## bone / joint (6-7 slides)
Same as tendon/ligament; `facts` covers joint type, bones that meet, movements allowed; use `art` `joint_arc` for the range of movement.

## exercise (7-8 slides)
1. `cover`, 2. `map` (muscles worked), 3. `points` (setup in 3-4 steps), 4. `art` (the movement path) or `bigtext`, 5. `mistakes`, 6. `exercises` (easier and harder variations), 7. `takeaway`; `myth` only if real.

## concept (e.g. progressive overload, recovery) (6-7 slides)
1. `cover`, 2. `points` (what it is, `layout: cards`), 3. `bigtext` (the key idea in one line), 4. `points` (how to apply it, `layout: timeline`), 5. `mistakes`, 6. `myth` only if real, 7. `takeaway`. Omit `region`. No diet numbers, doses or supplement claims.

## Slide count and objective **[TEST]** (heuristics from the brief, not measured on this account)
| objective | start from | note |
|---|---|---|
| saves | 7-9 slides | reference density without crowding: max about 28 words per slide |
| shares | 5-7 | one clean surprise, fast payoff |
| comments | 5-6 | the question must be answerable from the post |
| follows / profile_visits | 6-8 | series kicker on the cover, next-part line on the takeaway |
| likes | 5-7 | strongest visual slide early |
Hard cap 10 slides unless the user asks for more. Instagram allows up to 20, but padding hurts.

## Series ideas
Muscle pairs, Muscle of the week, Fix your form, Tendon Tuesday, Basics Sunday, Lever of the week. Name a series on the cover with the `series` field.

## Design notes
- `volt`: background #070B14 with a faint grid, cards #0F1624 with #22304A border, accent #BADF6B, text #F2F5FA, muted #8FA0B8, danger #FF5C6C.
- Muscles are steel-blue gradients with fibre lines; the target glows in the accent colour; tendons are pale.
- Minimum body text is about 23px on a 1080px-wide slide; fine print (sources, disclaimer) at least 18px.
- Change the accent colour or series name in `assets/brand.json` to restyle every future post at once.
- Body regions are drawn in `scripts/build_carousel.py` (dictionaries FRONT and BACK); add a zone there if a new body part is needed.
