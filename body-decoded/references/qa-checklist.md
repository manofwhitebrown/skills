# Publish checklist (run after every build; fix, rebuild, up to 3 rounds)

Automated first, in strict mode, stopping at the first failure:
```bash
python scripts/strategy.py check content.json --strict --log post-log.jsonl &&
python scripts/anatomy.py check content.json &&
python scripts/build_carousel.py content.json --out /mnt/user-data/outputs/<slug> &&
python scripts/qa_export.py /mnt/user-data/outputs/<slug> --content content.json --sheet
```
Every `WARN`/`FAIL` is fixed (a post with an unresolved strategy FAIL, anatomy PROBLEM, builder WARN or export FAIL is not ready). Every `DOUBLE-CHECK` note is handed to the user. View `contact-sheet.png` for coherence, then every slide PNG at full size.

## Accuracy
- [ ] Every landmark, nerve, action and training claim is in `brief.evidence` with `slides` and per-source `checks` (method, locator, supports); `established` has 2 retrieved sources; none is `unverified`; no status came only from the user
- [ ] Uncertain or mixed evidence is worded as such ("may", "evidence is mixed")
- [ ] No invented statistic, study, author or quote; the `sources` line names only what was used
- [ ] No medical advice, diagnosis, rehab, supplement, drug or diet claims; disclaimer on the takeaway
- [ ] The hook promises nothing the slides do not deliver

## Anatomy and visuals
- [ ] The lit structure is the one named; front/back correct; left and right symmetrical
- [ ] Every spotlight label has a `part`; nothing undrawable is shown lit (`lookup` was run)
- [ ] Schematic diagrams say they are schematic; labels are true
- [ ] One theme for the whole post and the same resolved theme as the rest of the series (the log stores the real theme, not `auto`); fonts, header and grid unchanged
- [ ] No two neighbouring slides with the same device; a clear focal point on each
- [ ] Text readable on a phone: large, high contrast, nothing clipped or touching an edge

## Accessibility
- [ ] Hand-written `alt` on every `map`, `spotlight`, `art`, `compare` slide that names what is shown (both items on a compare); essentials in the first ~100 characters; `alt-text.txt` carries exactly that text; a knowledge-challenge cover does not reveal the answer
- [ ] Contrast WARNs resolved; body text 23 px or larger, fine print 18 px or larger
- [ ] Plain language first, technical term in brackets; abbreviations defined

## Strategy
- [ ] Brief complete: audience, problem, angle, pillar, ONE objective, hook type, measurement
- [ ] Exactly 10 hook candidates with integer 1-5 scores across at least 4 types; the cover hook is the top-scoring one; hook differs in type from the last post
- [ ] CTA fits the objective and is not engagement bait; caption is audience-first and under 2,200 characters
- [ ] 3-5 hashtags; art credit line present in the caption

## Export and upload
- [ ] N PNGs, 1080x1350, RGB, no transparency (`qa_export.py` passes)
- [ ] Upload the PNGs in order (Instagram does not accept the PDF); paste each alt-text line
- [ ] Keep the "Anatomy art" credit; do not paste the "Story sticker idea" block into the caption
- [ ] `log-add` run and the updated `post-log.jsonl` handed back to the user

- **No credit text on any slide image** (no Credits slide, no licence or source footer). The credit is in `caption.txt` only.
- **Exercise slides:** the figure is see-through (bone line and muscle visible through the body), feet on the floor, same camera in every frame, and the caption says "Simplified illustration".
