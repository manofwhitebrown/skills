# Changelog

## Ligament, bone and tendon posts now pass the checks
- `anatomy.py check` and `qa_export.py` only consulted the whole-body atlas, so a post naming a structure that only a Z-Anatomy crop can draw (ACL, PCL, menisci, bones) failed the documented strict chain even though the builder could draw it. Both now ask the same question the builder asks (`anatomy.z_figure_plan`). Only ligament, bone, tendon, cartilage, capsule and fascia terms are exempted; deep muscles (supraspinatus, brachialis ...) still fail as before.
- New fixture `assets/example-acl.json` (ligament post, Z-Anatomy knee crop) so the selftest covers this path (375 checks).

## Part 5: see-through exercise figure, no on-slide credits, lean prompt
- New `scripts/mannequin.py`: one tested, see-through side-view figure (squat, deadlift, curl, overhead press, push-up) with ghost frames, joint angles, to-scale equipment and muscle spindles that lengthen and shorten with the pose. 94 new checks in `selftest.py` (370 total). Docs: `references/exercise-figure.md`; example: `assets/art-example-squat.py` used in `assets/example-quads.json`.
- Credits moved off the slides: no Credits slide, no source or licence footer. The credit stays in `caption.txt`. Rule added to SKILL.md.
- The 120 KB v2.5 super prompt is archived in `archive/`; the live prompt is now a short core that points at this skill. Self-scoring gate removed in favour of the automated checks plus a written defect list.

## Second-pass technical audit

1. **Hook validation** (`strategy.py`): exactly 10 candidates; at least 4 distinct valid hook types; integer 1-5 scores for clarity, curiosity, specificity and relevance (strings, booleans, fractions, missing and unknown keys rejected); no duplicates; no banned phrase or over-14-word candidate; the cover hook must be one of the candidates; `brief.hook_type` must equal the chosen candidate's type; the chosen hook must be the top scorer (ties to specificity) unless `brief.hook_override_reason` is set. All failures, not notes.
2. **Strict mode**: `strategy.py check` is strict by default (exit 1, `FAIL:` lines, "not ready"); `--lenient` is for drafting only. `anatomy.py check` now exits 1 on any problem. The documented workflow runs the four commands chained with `&&` and `--strict`. `log-add` refuses a post that fails the checks (`--allow-unready` records `ready: false`).
3. **Alt text**: map, spotlight, art and compare all require hand-written `alt` (placeholders, blanks and non-strings count as missing) in the builder (WARN), the strategy check (FAIL) and export QA (FAIL). Export QA now also checks line format and order, minimum substance, placeholders, repeats of the on-slide title, duplicates, that `alt-text.txt` carries the hand-written text, that alt names what the slide shows (region or labels, both compare items, the art subject), that it never says an undrawable structure is highlighted, and that a knowledge-challenge cover does not reveal the answer. The builder's generated cover alt no longer names the answer for knowledge-challenge posts.
4. **Series theme tracking**: new `theme_resolve.py` is shared by the builder and the log, so the log stores the theme actually drawn (never `auto`). Series consistency compares resolved themes; a mismatch fails unless `brief.theme_change_reason` is set; legacy `auto` rows are reported as unverifiable. Unknown theme names are a FAIL (strategy) and a WARN (builder).
5. **Evidence verification**: the ledger records per-source `checks` (`method`, `locator`, `supports`) and the `slides` each claim appears on. Only `retrieved` + `supports: yes` + a locator counts. `established` needs 2 independent retrieved sources; user-provided status or support is never proof; `no` and `not_checked` fail; `partial` forces narrower wording; every factual slide must be covered; the takeaway `sources` line may name only checked sources. `brief.verification_mode: "offline"` allows recalled claims but prints a DOUBLE-CHECK list.
6. **Performance reporting**: groups print alphabetically (not ranked); every post is listed with its topic; cautions for no shared topic (confounded), different pillars, groups under 3 posts, and 5x reach spread; no causal or superlative wording; the experiment suggestion explains that topics cannot be held constant.
7. **Regression tests**: `scripts/selftest.py` gained blocks for each correction, including deliberately invalid input.

Fixtures: all seven examples were upgraded to pass the strict rules (10 scored hooks, a checked-by-method evidence ledger, hand-written alt). Their evidence is recorded honestly as `recalled` in offline mode, so each prints DOUBLE-CHECK notes; none was retrieved from a source. A few slide wordings were tightened to match what the ledger supports (Achilles cover hook, rectus abdominis "paired muscle", gluteus maximus rotation, hedged curl cues).

## Upgrade Part 1: baseline
Added `references/baseline-report.md` and `assets/baseline/before-rotator-cuff.png`: the 11 benchmark topics, what failed and why. No scripts changed.

## Part 2 (partial): Z-Anatomy bone/tendon/ligament art
Added zart.py, zanat crops (5 regions x 3 views; 10 as of Part 4), registry, bake tools, review renders. Wired into `anatomy.py` (`lookup` now reports Z-Anatomy crops; new `zlist` and `zpreview region view --hi ... --show ...`) and selftest section 6b (215 checks pass). Automatic per-slide choice of this art in build_carousel is Part 3.

## Part 3: automatic choice of Z-Anatomy art
`build_carousel.py` now draws a Z-Anatomy crop for the figure when the whole-body atlas cannot draw every muscle in the post (or when `"figure": "zanat"`), if one crop can show them all. Optional `"crop": {"region": "knee", "view": "front"}` picks the crop. The "where" slide shows one large crop; the caption gets the Z-Anatomy credit and CC BY-SA note. Rewrite any slide text that says a muscle "cannot be shown" when this art is used.

Part 3 follow-up: the spotlight (zoom + callouts) slide also uses the Z-Anatomy crop, with callouts anchored to the real structure; rotator cuff example text rewritten for the new art.

## Part 4: five more Z-Anatomy regions
- Added crops elbow, wrist_hand, foot, chest, skull (3 views each); registry now 650 structures, 74 groups, 370 aliases, 31 limits.
- Tools: extract keeps unsided skull bones; bake has per-region ligament filters, glob muscle context, incremental registry; names file has Part 4 aliases, groups, limits; preview tool writes review sheets.
- build_carousel.py: fixed wrong-view-under-front-title (`z_pick_view`) and callouts pointing at structures not drawn.
- New `scripts/exercise_figure.py`.
- selftest: 276 checks (was 215). Review images: `references/review/part3-*.png`.
