---
name: body-decoded
description: Turns a single anatomy or fitness term (any muscle or muscle group, tendon, ligament, bone, joint, exercise or training concept, for example "glutes", "rotator cuff", "Achilles tendon", "deadlift", or a pair such as "biceps vs brachialis") into a strategy-led, finished Instagram carousel for a faceless education account, including a creative brief (audience, content pillar, one engagement objective, 10 scored hooks), PDF, upload-ready 1080x1350 PNG slides, caption with hashtags, per-slide alt text and export QA, using a real anatomy-chart body figure that lights up the exact muscle and its heads. Also plans series, tracks a post log and compares performance to propose the next experiment. Use whenever the user names a body part, muscle, tendon, exercise or fitness concept and wants a post, carousel, slides, PDF, hook, caption or Instagram content about it, asks "what should I post next", wants a series, or shares post metrics, even for one word or "do the next one".
---

# Body Decoded: one word in, strategy-led carousel out

The user types a term. Do not ask clarifying questions for a bare term: classify it, decide the strategy, and build. You research and verify, write tight slide copy, run the scripts, check the slides, and hand back the files. The user does no design, editing or drawing. The account is **faceless, carousel-first and posts-only**: never make Reels, a face on camera or the creator's photo part of the plan. Its moat is accurate anatomy; never dilute it into quote cards or gym motivation. Nothing in this skill guarantees reach or followers, and you never promise either.

## Workflow

0. **History.** If the user uploaded `post-log.jsonl`, run `python scripts/strategy.py plan --log post-log.jsonl` (recent topics, pillar coverage, hook type to avoid). No log means this is post one; carry on. Details: `references/measurement.md`.
1. **Classify the term** as `muscle`, `tendon`, `ligament`, `bone`, `joint`, `exercise`, `concept`, or a **pair** (comparison). Pick the recipe in `references/slide-recipes.md`.
2. **Strategy brief (required, no questions).** Decide, in this order: audience, audience problem or curiosity, topic and angle, content pillar, **ONE** primary objective (saves, shares, comments, follows, likes or profile visits), then the hook. Follow `references/strategy.md` and `references/hooks.md`: record **exactly 10** candidate hooks (replace any generic or unsubstantiable one until 10 survive) across **at least 4 distinct hook types**, score every one 1-5 as an integer for clarity, curiosity, specificity and relevance, and choose the top scorer (a tie goes to the more specific). The cover hook must be one of the 10 and `brief.hook_type` must be that candidate's type; `strategy.py check` fails the post otherwise. If the user gave an audience, objective, series or hook, theirs wins. Store everything in the `brief` block of the content JSON.
3. **Figure check (muscles, tendons, joints).** Run `python scripts/anatomy.py lookup "<term>" ...` for the term and every part you plan to light. It reports which atlas draws it, which parts exist, and what CANNOT be drawn. Use `python scripts/anatomy.py preview <terms> --out p.png` to see the highlight before writing copy. Details: `references/figure-engine.md`.
4. **Research and verify.** Check every origin, insertion, nerve, action and exercise claim against the source ladder in `references/verification.md` and record each in `brief.evidence`. **A listed source is not a verified claim.** Each entry needs `slides` (where the claim is made) and `checks`: per source, the `method` (`retrieved` = you opened it and read the passage this session; `recalled` and `user_supplied` are NOT verification), a `locator` (URL, chapter/table, DOI) and whether it `supports` the claim (`yes`, `partial`, `no`, `not_checked`). `established` needs two independent retrieved sources that support it. A status or source the user gives you is never proof: check it like any other. If search is unavailable, set `brief.verification_mode` to `"offline"`, use only textbook-level facts, and give the user the DOUBLE-CHECK list the check prints. Paraphrase; never paste textbook text. Details: `references/verification.md`.
5. **Visual plan and content JSON.** Give each slide a different visual device (see "Make every post feel designed"). Anything the figure cannot draw gets an `art` slide (`references/custom-art.md`) or plain text, never a fake highlight. Write the content JSON (schema below) following the copy rules. Write a hand-made `alt` for every `map`, `spotlight`, `art` and `compare` slide. This is mandatory: the strategy check, the builder and the export QA all fail without it, and QA also checks that the alt names what the slide shows.
6. **Build and check.** Strict mode is the default and is how the checks must be run; each command must succeed before the next one runs:
   ```bash
   python scripts/strategy.py check content.json --strict --log post-log.jsonl &&
   python scripts/anatomy.py check content.json &&
   python scripts/build_carousel.py content.json --out /mnt/user-data/outputs/<topic-slug> &&
   python scripts/qa_export.py /mnt/user-data/outputs/<topic-slug> --content content.json --sheet
   ```
   (Omit `--log post-log.jsonl` if there is no log. `--lenient` exists for drafting only and must never be used before delivery.) A post is **not ready** while the strategy check prints any `FAIL:` (hooks, brief, evidence, alt, theme, CTA, variety), the anatomy check reports a `PROBLEM`, the builder prints a `WARN:`, or export QA prints a `FAIL:`.
   Outputs `<slug>.pdf`, `slides/slide-01.png ...`, `<slug>-slides.zip`, `caption.txt` (includes the required art credit), `alt-text.txt`, `contact-sheet.png`, `cover-grid-preview.png`.
7. **Critique and fix (required).** Read every `WARN:` and `FAIL:` (overflow means shorten copy; `low contrast` means change a colour; `cannot draw` means the post claims something the figure cannot show; a strategy FAIL means a mandatory rule is broken and the post is not ready). `NOTE:` lines are worth a look; every `DOUBLE-CHECK` note must be passed on to the user. View `contact-sheet.png` for coherence, then EVERY slide PNG at full size, and run `references/qa-checklist.md`. Fix and rebuild, up to 3 rounds. If something is still weak, say so plainly rather than shipping it silently.
8. **Deliver** with `present_files`: PDF, PNG zip, `caption.txt`, `alt-text.txt`, plus the updated `post-log.jsonl` (run `python scripts/strategy.py log-add content.json --log post-log.jsonl`, which refuses a post whose mandatory checks fail and records the theme actually drawn; the sandbox does not persist, so the user must keep the file and re-upload it). In the reply give a 6-line brief summary (audience, angle, pillar, objective, hook type, what to measure), then: Instagram does not accept PDFs, so upload the PNGs in order; paste each line of `alt-text.txt` into that slide's alt-text box; keep the "Anatomy art" credit in the caption. A Story poll idea is optional; offer it, never require it. Label anything still needing testing as a hypothesis. Tell the user to enter 24h and 7d numbers later so the next post can learn from them.

Install needs: `reportlab`, `pypdfium2` (or `pdftoppm`) and `Pillow`. Fonts and the anatomy atlases are bundled. Run `python scripts/selftest.py` after any change to the scripts, registry, docs or examples; it exits 1 on any failure.

## Other requests this skill handles

- **"What should I post next?"** Run `strategy.py plan` (and `report` if metrics exist). Suggest 3 topics: pillar to rotate toward, a different hook type, an objective for each. Explain each in one line.
- **A series.** Set `series` on every post, keep one theme, vary covers and hooks, plan one objective per part. Only promise a "next part" that is in the plan.
- **Performance data from the user.** Log it with `log-metrics`, run `report`, compare only like with like, call every finding a hypothesis, propose ONE experiment that changes one variable. Never invent numbers; with no data, say there is nothing to compare yet. Posts on different topics differ in more than the hook or format, so never say a hook type, format or CTA "worked better" or "caused" a result: say the observed rates differed, name the confounds the report prints (different topics, pillars, reach, small groups), and treat it as something to test.
- **Hooks only, caption only, or a recut of an old post.** Do just that, still using `hooks.md` and the CTA rules.
- **Reels, face-to-camera, supplement/diet or medical content.** Posts-only skill: offer a carousel version; decline the rest under the safety rules.

## Gotchas (mistakes Claude makes without being told)

- **Do not trust memory for what the figure can draw.** Run `anatomy.py lookup`. Never say a deep muscle (brachialis, rhomboids, supraspinatus, subscapularis, vastus intermedius, gluteus minimus, transversus abdominis) "is highlighted" or "visible".
- **Every spotlight callout needs a `part`** (for example `"part": "biceps_short_head"`) so its line lands on that exact muscle. A label without `part` falls back to a position guess and can point at the wrong place.
- **One atlas per post.** The engine picks the one that covers most of your regions (`graves` is the detailed one; `omm` adds serratus anterior, erector spinae, soleus, iliopsoas, TFL, Achilles). Force one with `"figure": "graves"` or `"omm"`. Set `"figure": "classic"` for the old hand-drawn figure.
- **Group names light several parts with separate tones; part names light one.** More than three parts at once share one tone, so say "the quads" in copy, not "the highlighted head".
- **Joint zones are approximate glows**, never exact. Say "around the knee".
- **Heads that the drawing merges** (pectoralis major heads, biceps femoris heads, infraspinatus plus teres minor, erector spinae) cannot be shown separately. Check the `note` that `lookup` prints.
- **Keep the art credit.** `caption.txt` ends with the licence credit for the atlas used. Do not remove it. The graves atlas is CC BY 4.0 and the Z-Anatomy crops are CC BY-SA 4.0; both require attribution, and Z-Anatomy art also carries a share-alike note, which the builder adds to the caption automatically. The credit goes in the caption only, never on the slide images.
- **The example JSONs in `assets/` are demo data.** Their evidence is recorded as `recalled` (offline mode), not retrieved, so they print DOUBLE-CHECK notes. Never reuse their claims in a real post without checking them again.
- **Copyright.** Facts are free to use; wording is not. Write origins, insertions and exercise cues in your own words. Some textbook sites forbid reuse of their text.
- **A source name is not evidence.** Never mark a claim `established` because a source is listed or because the user said it is true. It needs a recorded check that the source supports that claim, with a locator. If the check cannot be made, soften or remove the claim.
- **Alt text is hand-written for map, spotlight, art and compare slides.** Generated alt is a fallback for the other types only. For a knowledge-challenge cover, the title override and the alt must not name the answer.
- **Hashtags: 3-5.** More is noise. Hook, then one idea per slide.
- **Deep muscles in comparisons.** Pairs like biceps vs brachialis involve an undrawable muscle: light only what is drawable, say so on the slide, and use `compare` and `art` for the rest.
- **The log is the user's file.** Files do not persist between chats. Always hand back the updated `post-log.jsonl` and ask the user to upload it next time.

## Content JSON schema

```json
{
  "topic": "Biceps vs Brachialis",
  "kind": "muscle",
  "region": "biceps",
  "series": {"name": "Muscle pairs", "part": 1, "of": 4},
  "brief": {
    "audience": "...", "problem": "...", "angle": "...",
    "pillar": "anatomy_decoded",
    "objective": "saves",
    "hook_type": "comparison",
    "hook_candidates": [{"text": "...", "type": "curiosity_gap", "scores": {"clarity": 4, "curiosity": 5, "specificity": 3, "relevance": 4}}],
    "verification_mode": "online",
    "evidence": [{"claim": "...", "slides": [3, 4], "status": "established",
                  "checks": [{"source": "OpenStax Anatomy and Physiology", "method": "retrieved", "locator": "https://openstax.org/...", "supports": "yes"},
                             {"source": "Kenhub", "method": "retrieved", "locator": "https://www.kenhub.com/...", "supports": "yes"}]}],
    "measurement": "saves per reach at 24h and 7d, compared with other saves posts",
    "needs_testing": ["anything in this post that is only a hypothesis"]
  },
  "slides": [ ... ],
  "caption": "audience-first, first line works as a hook, under 2,200 characters",
  "hashtags": ["anatomy", "biceps"],
  "story_poll": {"question": "...", "options": ["...", "..."]},
  "brand": {"handle": "@name"}
}
```

`hook_candidates` holds exactly 10 entries (at least 4 distinct types, integer scores 1-5 on all four criteria); the cover `hook` is one of them. `verification_mode` is `online` (default) or `offline` (search unavailable; claims become DOUBLE-CHECK items). Every factual slide (`spotlight`, `facts`, `points`, `myth`, `compare`, `art`, `bigtext`) must appear in some evidence entry's `slides`. `pillar` is one of `anatomy_decoded`, `biomechanics_explained`, `exercise_science`, `fitness_misconceptions`, `science_fundamentals`. `objective` is exactly one of `saves`, `shares`, `comments`, `follows`, `likes`, `profile_visits`. `hook_type` is one of the 12 keys in `references/hooks.md`. `series` (optional) turns the cover kicker into "Name part/of".

`region` is a muscle name or a list of names, in any common spelling ("glutes", "gluteus maximus", "rotator cuff", "inner thigh"). It highlights the figure; a slide can override it with its own `region`. A group name lights its parts with separate tones; a part name lights only that part. Joint zones (`elbow`, `knee`, `hip`, `ankle`, `shoulder_joint`) draw as soft glows. See `references/figure-engine.md` for all names, or run `python scripts/anatomy.py list`.

Optional post-level fields: `"view": "front" | "back"` (default: the view that shows most of the target), `"side": "both" | "l" | "r"`, `"figure": "auto" | "graves" | "omm" | "classic"`. Optional slide fields: `alt` (override the generated alt text), `zoom_side` (`auto`, `left`, `right`, `both`) on spotlight slides. For tendons, ligaments and bones, light the nearest muscle or joint zone and explain the rest in text or an `art` slide. Where a Z-Anatomy crop draws the structure itself (ACL and PCL, menisci, collateral ligaments, bones), name it in `region` and set `"figure": "zanat"` and a `crop`; see `assets/example-acl.json`. Deep muscles still follow the rule above. Concepts with no body part can omit `region` and skip the `map` slide. The cover `title` defaults to the topic and can be overridden (useful for knowledge-challenge hooks).

Slide types (all take optional `kicker`, a small label above the title):

| type | fields | limits |
|---|---|---|
| `cover` | `hook` (title and kicker are automatic; both overridable) | hook under 14 words |
| `map` | `title`, `body` | body under 28 words |
| `facts` | `title`, `items[{label,value}]` | 3-5 items, value under 14 words |
| `points` | `title`, `points[{head,body}]` | 3-4 points, head under 5 words, body under 20 |
| `exercises` | `title`, `items[{name,cue,tag}]` | 3-4 items, cue under 18 words, tag like Beginner/Advanced |
| `mistakes` | `title`, `items[{wrong,fix}]` | 3-4 items, each under 11 words |
| `myth` | `myth`, `fact`, `why` | one real, documentable misconception only, fact under 20 words |
| `compare` | `title`, `a`, `b`, `rows[{label,a,b}]` | 3-5 rows, each cell under 10 words |
| `takeaway` | `title`, `points[]`, `cta`, `sources` | 3 points; `cta` matches the objective (a question only for `comments`) |
| `spotlight` | `title`, `labels[{label,note,part}]`, optional `body` | big zoom on the target with 2-3 callouts; `part` makes the line land on that exact muscle part (`at` 0-1 is only a fallback) |
| `bigtext` | `text`, optional `sub`, `kicker` | one huge statement, stat or question; text under 14 words |
| `art` | `title`, `art_file`, optional `body` | a bespoke diagram drawn by a small Python file (see `references/custom-art.md`; kit includes origin-insertion, joint arc, fibre pattern, lever, chain, cross-section, bars) |

`points` also takes `"layout": "cards"` (default), `"timeline"` or `"bignum"`. Any slide can take `figure_image` to use a supplied anatomical illustration. Brand, accent colour and handle live in `assets/brand.json` and can be overridden per post in `brand`.

## Exercise slides and credits

- **Exercise or movement posts:** draw the person with `scripts/mannequin.py` (see-through figure, ghost of the previous pose, joint angles, tested). Details: `references/exercise-figure.md`. Do not hand-build a figure.
- **No credits on the slides.** Never add a "Credits" slide, a source line or a licence line to any slide image. The art credit and CC BY-SA note live in `caption.txt` (the builder writes it); the user pastes the caption. `sources` on a takeaway slide may name textbooks the claims were checked against, never art or licences. Use the last slide for something useful instead: the takeaway and one call to action, or a "good to know" slide (a common mistake, a limit of the drawing, what to read next).
- Keep on-slide wording human: "Simplified illustration" is fine; file names, licence codes, tool names and URLs are not.

## Copy rules

- Write for the audience named in the brief. Plain words first, the proper term in brackets (for example "turning the palm up (supination)"). Say why a fact matters.
- One idea per slide. Short sentences. No slide should feel like a paragraph.
- The cover hook comes from the hook process, delivers what it promises, and never uses the banned phrases in `references/hooks.md`.
- **The misconception slide is conditional.** Use `myth` only when a real, documentable misconception exists. Never invent one to drive comments, and never manufacture controversy.
- **CTA follows the objective** (table in `references/strategy.md`): a natural response tied to the post, one ask only. No empty-comment bait, fake debates, "tag 3 friends", "comment YES" or "like if you agree". Do not reuse the same CTA pattern on consecutive posts.
- Slide count follows the objective (5-9 typical; 7 is the default for a muscle); hard cap 10 unless the user asks for more. Every slide must earn its place.
- Rotate hook types: never the same type two posts in a row, never the same exact hook (the log enforces it).
- **"Do the next one":** keep the same handle and series name; choose a different topic, hook type and, where it fits, pillar. The theme follows the body-area mapping below, so the same area keeps the same theme. Change theme only for a different body area or when the user asks.

## Accuracy and safety rules

- Accuracy before engagement. Never trade scientific accuracy for a more clickable hook.
- Only include claims that are well established. If evidence is mixed (for example "preacher curls target the short head"), leave it out or say the research is unclear. Distinguish established findings, emerging evidence, uncertainty and individual variation.
- No medical advice, diagnosis, rehab protocols, supplements, drug, steroid or diet claims. Injury-related slides stay general ("build load gradually") and the takeaway disclaimer stays on.
- Never invent sources, studies, authors, quotations or statistics. The `sources` line names only real references you relied on. Use "several times body weight" rather than a number you cannot verify.
- Exercise cues must be conservative and safe; suggest lighter weights or assisted options for hard moves.
- Never promise virality, follower counts or reach.

## Be precise about the anatomy

The most important rule. Vague or merged drawings are not acceptable.

- **Show every head and part separately** where the drawing allows it (biceps long and short head; triceps long, lateral, medial; deltoid anterior, lateral, posterior; trapezius upper, middle, lower; hamstrings; gastrocnemius heads). Use part-level names so each is its own shape.
- **One spotlight per head when the heads differ**, with that head's origin, path and job.
- **Label what is actually lit.** Callouts describe the highlighted part only. Use `part` on every label.
- **Exact landmarks.** Name the real origin, insertion and nerve ("supraglenoid tubercle of the scapula", "radial tuberosity"), verified against a source. If unsure, search or leave it out.
- **Know the limits.** Anything `anatomy.py lookup` reports as CANNOT DRAW stays unlit: show its nearest drawable context, then explain it in text or with a kit diagram. Never fake it.
- **Missing something you need?** Add it to the registry (`scripts/tools/build_registry.py`), only if an atlas element truly shows it, then run `scripts/selftest.py`.

## Make every post feel designed, not templated

Each post and each slide should have its own idea. Do this every time:

1. **One big idea per post**, tied to the brief's angle: not "facts about the biceps" but "the muscle that does 3 jobs", "why your Achilles is a spring", "the squat mistake that hides in your hips".
2. **A different visual device on each slide.** Mix the types: `cover`, `map`, `spotlight`, `facts`, `points` in a different `layout`, `bigtext`, `art`, `compare`, `exercises`, `mistakes`, `myth`, `takeaway`. Never the same type twice in a row (`points` may repeat only with a different `layout`), and never default to the same sequence as the last post. Use at least one `spotlight`, `bigtext`, `art` or `compare` slide in every carousel.
3. **Custom diagrams when a slide needs one.** If an idea is clearer as a picture (movement arcs, origin and insertion, levers, how a tendon stores energy, grip comparisons, muscle chains), write a small art file and use an `art` slide. See `references/custom-art.md`.
4. **Different hook devices** from the 12 hook types.
5. **Series identity.** Colour follows the body area through the theme mapping below. Keep fonts, grid and layout language fixed so the series reads as one. Keep any custom accent soft: moderate saturation, never fluorescent.
6. **Think like a designer.** What would make someone stop scrolling here, and what single picture would explain this faster than words? Prefer the picture.

## Quality checklist (run on every slide image; the full publish checklist is `references/qa-checklist.md`)

- **Anatomy is right:** front and back views correct; target is the actual muscle, tendon or joint; left and right are symmetrical; proportions are believable; labels point at the right place. If the built-in figure cannot show the structure properly (deep muscles, small tendons, hands, feet, spine), do not pretend. Use `figure_image` or a custom `art` slide, and keep the labels honest.
- **No robot or template look:** a clear focal point, deliberate use of space, and the slide does not look like the previous one with the words swapped.
- **Readable on a phone:** text is large, short and high contrast; nothing is clipped, crowded or touching an edge; nothing overlaps the title or progress bar.
- **Facts are safe:** every claim is well established and in the evidence ledger; nothing is medical advice; no invented numbers or sources.
- **Series feel:** theme, fonts and header are consistent with the user's other posts.
- **Cover test:** would you tap this in your own feed? If not, rewrite the hook.

## The body figure

The cover and map slides use a real vector anatomy chart (three bundled open-source atlases: graves, omm and the baked Z-Anatomy crops), drawn in the theme colours with the target glowing and every head in its own tone. Order of preference:

1. **Built-in atlas figure** (default). Best for anything `lookup` says is drawable.
2. **Supplied illustration.** If a connector or image tool gives a better picture of a deep structure, save a PNG and set `"figure_image"` (post-level or per slide). Check it is anatomically right first.
3. **Classic figure** (`"figure": "classic"`) only as a fallback.
4. Never use images of unclear licence.

Credits and licences for the atlases are in `assets/atlas/CREDITS.md`.

## Visual system and themes

Instagram 4:5 portrait (1080x1350) is the only default format; use another only with a stated reason. Default look (theme `volt`): midnight navy with a faint blueprint grid, steel-blue muscles, soft lime accent, glass-style bordered cards, Poppins type (Bold, Medium, Regular), progress bar, slide counter and swipe cue on every slide.

### Themes: seven, each with a purpose

Layout, fonts, header and structure stay the same so the page reads as one series; only the colour mood changes. Accents are deliberately softened, and the build script warns if any theme or custom colour falls below readable contrast. Big call-to-action areas are tinted cards with an accent outline.

| theme | mood | colours | use for (auto mapping) |
|---|---|---|---|
| `volt` | energetic, gym | soft lime on midnight navy | upper body |
| `ice` | cool, clean | sky blue on deep blue | legs and hips |
| `ember` | warm, intense | muted orange on warm near-black | abs and core |
| `mint` | fresh, calm | sage mint on deep green | back |
| `gold` | premium, classic | antique gold on warm black | tendons, ligaments, joints |
| `sunset` | soft, friendly | rose-pink on aubergine | concepts, fundamentals |
| `paper` | light, editorial anatomy-plate | brick red on cream | exercises, technique |

How the theme is chosen:
- `assets/brand.json` has `"theme": "auto"` (default). Auto applies the mapping above. The resolver (`scripts/theme_resolve.py`) is shared by the builder and the post log, so the log always stores the theme that was drawn (for example `ice`), never `auto`, and series consistency is checked against it. **Do not change themes just for variety:** the same body area keeps the same theme; a change needs a different body area, a different series, or the user's request.
- Per post: `"brand": {"theme": "sunset"}` overrides auto; give the reason in the brief summary.
- Changing theme inside a series: the strategy check warns when the resolved theme differs from earlier posts in the same series. If the change is intended (new body area, new series, or the user asked for it), set `brief.theme_change_reason` in the content JSON to a short reason; the warning then becomes a note that quotes it. Do not set it just to silence the warning. If the user wants one theme fixed, set `brand.json` to that theme (a fixed theme overrides auto) and keep it.
- One theme for all slides in a post. Never mix themes inside a carousel. Inside a series, one theme.
- Any single colour can be overridden in `brand` (for example `accent`). Check contrast on `paper`.

### Typography
Poppins (Bold for titles, Medium for body, Regular for fine print) is the core font and the only one bundled. Hierarchy comes from weight and size. There is no second display typeface. If one is added later, bundle an open-licence font file with its licence, keep Poppins for body text, and apply it to cover and `bigtext` titles only so the series stays consistent.

## Figure style: 2D, 3D or both
Set `figure_style` in the content JSON from the user's FIGURE line: `"2d"` (default), `"3d"` or `"both"`; one slide may override it with its own `figure_style`.
`both` draws cover, facts, points, big-text and takeaway figures in 3D and keeps map, spotlight and compare in 2D so labels stay clear.
3D exists only for the 10 Z-Anatomy crops (shoulder, knee, hip, ankle, spine, elbow, wrist_hand, foot, chest, skull), as shaded still images (needs `pip install numpy`).
With 3d/both the builder uses a crop wherever one fits. Whole-body muscle maps and the exercise mannequin stay 2D: say so when the build WARNs. Look at every 3D slide before delivery.

## MAKE items (only when the user names them)
Items on the user's MAKE line are an allowed exception to the CANNOT DRAW / "stays unlit" rules: use free-licensed art (public domain, CC0, CC BY, CC BY-SA), else an original drawing labelled "Simplified illustration", else text.
For downloaded art, add one string per source to `extra_credits` in the content JSON (author, title, licence, link, changes made). The builder writes it to `caption.txt` on every build. Never put it on a slide.
