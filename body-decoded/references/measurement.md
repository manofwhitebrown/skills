# Measurement and the learning loop

No analytics are assumed. The skill only compares numbers the user gives it.

## The log
`post-log.jsonl` is a plain file the user keeps. The sandbox does not persist files, so ask the user to upload it at the start of a session and download the updated copy at the end.

```bash
python scripts/strategy.py log-add content.json --log post-log.jsonl --date 2026-12-10
python scripts/strategy.py log-metrics --log post-log.jsonl --id 2026-12-10-biceps-vs-brachialis --window 24h --reach 1200 --saves 40 --shares 12 --likes 90 --comments 6 --profile_visits 30 --follows 4
python scripts/strategy.py log-metrics --log post-log.jsonl --id 2026-12-10-biceps-vs-brachialis --window 7d --reach 3400 --saves 130 ...
python scripts/strategy.py report --log post-log.jsonl --window 7d
```
Each record stores date, topic, pillar, objective, hook, hook type, slide count, slide types, CTA and CTA type, series, whether the post passed its mandatory checks (`ready`), its verification mode, and the **resolved theme** (the one actually drawn, for example `ice`, never `auto`). `log-add` refuses a post that fails the strict check unless you pass `--allow-unready`. Series consistency is checked against the logged theme; older rows that say `auto` are reported as unverifiable. Metrics are added at 24h and 7d. Reach is required because every rate is per reach. Use the account's own Insights; enter only numbers it shows.

## Reading results
- Compare **like with like**: posts with the same objective, then the same format. Never rank a saves-objective post against a comments-objective post on raw likes.
- Use the post's own primary metric per reach (saves/reach for saves, and so on).
- Treat gaps as **hypotheses**. Topic, timing, and reach variation can all explain a difference; one post proves nothing. The report marks groups with fewer than 3 posts as "too few" (a pragmatic floor, not a statistical test).
- **Different topics are different audiences' interests.** A carousel on one muscle and a carousel on another differ in far more than the hook, so a gap between hook types, formats or CTAs is not evidence that the hook, format or CTA caused it. The report therefore lists every post with its topic, prints groups alphabetically (never as a ranking), and adds a caution when the groups share no topic, cover different pillars, differ 5x or more in reach, or have fewer than 3 posts.
- Do not write "X performed better" or "X caused more saves". Write "in these N posts, saves per reach were higher for X, but the posts covered different topics (hypothesis)".
- Change one variable at a time when you want to learn something.
- Meaningful comments (a reason, a question, an experience) count; emoji-only replies do not.

## Suggested first experiment **[TEST]**
Cover style, same objective: **A** a direct educational promise (`specific_promise`, `comparison`, `direct_question`, `problem_identification`) vs **B** a curiosity-led hook (`curiosity_gap`, `unexpected_anatomy`, `hidden_mechanism`, etc.). Hold pillar, slide count, theme and CTA type steady across at least 3 posts per side, then compare the primary metric per reach at 7 days. `strategy.py report` proposes the next pair from your log.

## What to do with a finding
Write it down as "Hypothesis: X seemed to help Y on this account (n=...)", try it again in a controlled way, and keep or drop it. Never present it to the user as a rule of Instagram.
