# Strategy engine (read before writing any slide)

BODY DECODED is a **faceless, carousel-first** fitness-anatomy education account. Its moat is accurate, visually strong anatomy (the figure engine, spotlight zooms, custom diagrams). Do not dilute it into quote cards or gym motivation. Nothing here guarantees reach or followers; items marked **[TEST]** are hypotheses to be checked against the account's own numbers.

## The order of decisions

audience -> problem -> topic and angle -> pillar -> ONE primary objective -> hook -> slide narrative -> visual plan -> evidence -> quality review -> measurement

For a bare term ("glutes") do not ask questions. Decide each item yourself, record it in the `brief` block of the content JSON, and show it to the user as a 6-line summary with the delivery. If the user supplies an audience, objective or series, theirs wins.

## 1. Audience and problem
Pick one: curious beginner, gym-goer who trains the muscle, anatomy enthusiast, or a named group the user gave. Then write the *problem or curiosity* in one sentence ("people know 'quads' but not that it is four muscles"). A post without a problem is a fact dump: rewrite the angle.

## 2. Topic and angle
Narrow the topic to one idea you can finish in a carousel. Angle = the most interesting **true** way to explain it ("one muscle, two heads, three jobs"). If the angle needs a claim the evidence does not support, change the angle, not the evidence.

## 3. Pillars (every post belongs to at least one; record the main one)

| key | pillar | covers | usual job |
|---|---|---|---|
| `anatomy_decoded` | Anatomy decoded | structure, heads, origin, insertion, action, relationships | authority, saves, follows |
| `biomechanics_explained` | Biomechanics explained | joint mechanics, levers, leverage, movement patterns | curiosity, shares |
| `exercise_science` | Exercise science | technique, variations, training variables, evidence-based explanations | practical value, saves |
| `fitness_misconceptions` | Fitness misconceptions | correcting real, documented misunderstandings; never manufactured controversy | discussion, shares |
| `science_fundamentals` | Science-backed fundamentals | progressive overload, recovery, adaptation, basics | trust, beginners, follows |

Rotation: run `python scripts/strategy.py plan --log post-log.jsonl`. Do not post the same pillar four times in a row without a reason (a deliberate series is a reason). Do not repeat a covered topic without a clearly different angle.

## 4. ONE primary objective
A post can produce several outcomes but gets one main job. Choose it before writing; it drives slide count, the CTA and what you measure. Default by pillar is a starting guess **[TEST]**; override when the angle points elsewhere.

| objective | build the post like this | CTA style | measure |
|---|---|---|---|
| `saves` | reference value: clear structure, checklists, comparisons, step-by-step; 7-9 slides; short text per slide | "Save this for your next leg day." | saves per reach |
| `shares` | a relatable discovery or surprising-but-true fact; strong cover; 5-7 slides | "Send this to a friend who thinks glutes are one muscle." | shares (sends) per reach |
| `comments` | a real question that needs a reason or an experience; 5-6 slides | "Which grip do you use for curls, and why?" | meaningful comments, not emoji |
| `follows` | distinctive expertise, a recurring series, a clear promise | "Next in the series: the deltoid. Follow so you do not miss it." | follows attributed to the post, where shown |
| `likes` | visually compelling, instantly understood; 5-7 slides | none required | likes per reach |
| `profile_visits` | strong cover, recognisable series, connected topics | "More muscle pairs are on the profile." | profile activity, follow conversion |

Defaults **[TEST]**: anatomy_decoded -> saves; biomechanics_explained -> shares; exercise_science -> saves; fitness_misconceptions -> shares (or comments if the question is genuinely open); science_fundamentals -> follows.

Posts-only: everything above works for static carousels. Do not assume a Reels tactic transfers, and never make video or a face on camera part of the plan.

## 5. Slide narrative
hook -> context -> explanation -> visual proof or example -> takeaway -> CTA. Every slide must add information and move the story on; if a slide could be deleted without loss, delete it. Recipes by kind are in `slide-recipes.md`.

## 6. Series (recognisable identity)
Set `"series": {"name": "Muscle pairs", "part": 1, "of": 4}` and the cover kicker becomes "Muscle pairs 1/4". Keep one theme per series, vary the cover figure/hook device, and say honestly what comes next. Never promise a part you do not intend to make.

## 7. CTA rules
- Natural response connected to the post; one ask only.
- Never: "tag 3 friends", "comment YES", "like if you agree", "follow or you'll miss out", fake debates, empty-emoji prompts. `strategy.py check` flags these.
- The CTA lives on the takeaway slide and, in different words, in the caption. Do not use the same sentence pattern on consecutive posts.

## 8. Rules that override anything above
Accuracy before engagement. No fabricated studies, authors, statistics or quotes. Say "may", "evidence is mixed" or "varies between people" where that is true. No guaranteed outcomes: never promise virality, follower counts or reach.
