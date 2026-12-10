# Hook engine

The cover earns attention quickly and accurately. The slides must deliver exactly what the hook promises.

## Process (required for every post)
1. Write **10 candidate hooks** that use **at least 4 different hook types** (below). Wording variants of one idea count as one type.
2. Delete anything generic, exaggerated, misleading or recently used (check `post-log.jsonl`) and write a replacement, so that 10 clean candidates remain. Candidates containing a banned phrase or over 14 words fail the check.
3. Check each factual implication against the evidence ledger. A hook that implies something the carousel cannot show is out.
4. Score every candidate with an **integer 1-5** on **clarity, curiosity, specificity, relevance** (the keys are exactly `clarity`, `curiosity`, `specificity`, `relevance`). Highest total wins; break ties toward specificity. If the user supplied the hook, theirs wins: set `brief.hook_override_reason`.
5. Put all 10 in `brief.hook_candidates` as `{"text","type","scores":{...}}`, set `brief.hook_type` to the winner's type, and use the winner's exact text as the cover `hook` (under 14 words).
6. The cover `title` (big text) can differ from the hook (subline). Do not repeat the same words in both.

## Hook types (illustrative examples, not templates)

| key | type | example |
|---|---|---|
| `curiosity_gap` | Curiosity gap | The muscle doing more than you think |
| `unexpected_anatomy` | Unexpected anatomy | Your biceps actually has two heads |
| `misconception` | Misconception | You're confusing these two muscles |
| `comparison` | Comparison | Biceps vs brachialis: what's different? |
| `problem_identification` | Problem identification | Why this movement feels different |
| `direct_question` | Direct question | What actually moves your shoulder? |
| `hidden_mechanism` | Hidden mechanism | What's happening beneath your skin? |
| `visual_revelation` | Visual revelation | One muscle. Three distinct parts. |
| `knowledge_challenge` | Knowledge challenge | Can you identify this muscle? (set cover `title` to something other than the answer) |
| `contradiction` | Contradiction | More weight doesn't always mean more growth |
| `specific_promise` | Specific promise | Understand the rotator cuff in six slides |
| `unexpected_connection` | Unexpected connection | The link between your calf and Achilles tendon |

## What `strategy.py check --strict` fails on
Not exactly 10 candidates; fewer than 4 distinct valid types; an unknown type key; any score missing, outside 1-5, not an integer (strings, booleans and 4.5 are rejected) or an unknown score key; duplicate candidate text; a candidate with a banned phrase or over 14 words; a cover hook that is not one of the candidates (matching ignores only case and extra spaces); `brief.hook_type` different from the chosen candidate's type; a chosen hook that is not the top scorer (or, on a tie, not the most specific) without `brief.hook_override_reason`. These are failures, not notes: the post is not ready.

## Banned or flagged (the linter checks these)
"responsible for everything", "the biggest secret nobody knows", "you're doing everything wrong", "everything you need to know", "will change your...", "you won't believe", "shocking", "game changer", "they don't want you to know", and absolutes such as "guaranteed", "proven to", "only way", "best exercise", "burns fat", "spot reduce".

## Hook history
Never reuse a hook type two posts in a row, and never reuse an exact hook. `strategy.py check --log` enforces both.

## Cover test
Would you tap this in your own feed, and could you say in one line what the post teaches? If not, rewrite.
