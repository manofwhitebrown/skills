# Verifying anatomy and fitness claims

Every post makes claims. Verify them with web search when available. Prefer sources in this order and cite only what you used.

1. **Anatomy textbooks and open textbooks**: OpenStax Anatomy and Physiology (muscle tables with origin, insertion, action; chapter 11), Gray's Anatomy (public domain, older terminology).
2. **Clinical anatomy sites**: Kenhub, TeachMeAnatomy, StatPearls (NCBI Bookshelf; good for nerve supply and clinical notes), Physiopedia.
3. **Peer-reviewed research** for training claims (PubMed, systematic reviews). Prefer reviews and meta-analyses over single small studies.
4. Avoid: fitness blogs, supplement sites, social media, forum answers.

## Rules

- **Two sources for any specific landmark or nerve.** If they disagree, say nothing specific or use the more general wording.
- **Training claims** ("preacher curls target the short head", "lower abs") are usually weak or contested. Leave them out unless a review supports them, and phrase with "may" when evidence is limited.
- **Do not copy wording.** Write facts in your own words. Several textbook sites restrict reuse of their text and ingestion into AI products. Facts are free; sentences are not.
- **No invented numbers.** Use "several times body weight" unless you have a citable figure.
- **No medical advice** or rehab protocols. Injury slides stay general and keep the disclaimer.
- Put only sources you actually used in the takeaway `sources` line, by name (for example "OpenStax Anatomy and Physiology; Kenhub").
- Anatomy names: use the standard English term, with the Latin in brackets only when it helps.
- Variation: some muscles are absent in some people (for example palmaris longus). Say so when relevant.

## Evidence ledger (required, goes in `brief.evidence`)

**A source being listed is not a source supporting the claim.** For every claim that needs a source (landmark, nerve, action, training claim, number) add an entry, and record what was actually checked:

```json
{"claim": "The musculocutaneous nerve supplies the biceps brachii",
 "slides": [4],
 "status": "established",
 "checks": [
   {"source": "StatPearls", "method": "retrieved", "locator": "https://www.ncbi.nlm.nih.gov/books/NBK...", "supports": "yes"},
   {"source": "Kenhub", "method": "retrieved", "locator": "https://www.kenhub.com/...", "supports": "yes"}]}
```

- `slides`: the slide numbers where the claim is made. Every `spotlight`, `facts`, `points`, `myth`, `compare`, `art` and `bigtext` slide must be listed in at least one entry (`map`, `exercises`, `mistakes` get a NOTE if not).
- `method`: `retrieved` (you opened the source this session and read the relevant passage), `recalled` (from memory; not verification), `user_supplied` (the user told you; not verification).
- `locator`: where to re-check it (URL, chapter and table, DOI, PMID). Required for `retrieved`.
- `supports`: `yes`, `partial` (narrow the slide to what the source supports), `no` (fails the post), `not_checked` (fails the post).

### What counts as proof
Only `method: retrieved` + `supports: yes` + a `locator`. The same source twice counts once. **A status or a source name that the user provides is never proof**: if the user says "that's established" or lists a reference, check it like any other claim, and if it cannot be checked, soften or remove the claim.

### Status rules (enforced by `strategy.py check`)
- `established`: at least **2 independent retrieved sources** support it. Fewer fails the post.
- `emerging`: at least one retrieved source supports it; the slide must say "may" or "early evidence".
- `contested` / `uncertain`: sources disagree or evidence is mixed. Leave it out, or say plainly that it is mixed.
- `unverified`: could not be checked. **Do not publish**: verify, soften, or remove.

### Offline mode
If search is unavailable, set `brief.verification_mode` to `"offline"`. `recalled` checks are then accepted for textbook-level claims, but every such claim is printed as `DOUBLE-CHECK (offline, not retrieved this session)` and you must give that list to the user before they post. `user_supplied` support is never accepted, offline or not. Do not use offline mode when search is available.

### The takeaway `sources` line
In online mode it may name only sources that appear in a check with `retrieved` + `supports: yes`. A generic line such as "standard anatomy references" fails. Variation notes (for example palmaris longus is absent in some people) belong in the ledger as claims. Never invent a study, author, statistic or quote.
