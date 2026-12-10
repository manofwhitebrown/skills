#!/usr/bin/env python3
"""BODY DECODED strategy layer: brief lint, post log, performance report, next-experiment suggestion.

  python scripts/strategy.py plan   --log post-log.jsonl                 # what was posted recently, what to rotate to
  python scripts/strategy.py check  content.json --strict [--log post-log.jsonl]  # brief, hooks, variety, CTA, evidence, alt, theme
  python scripts/strategy.py log-add content.json --log post-log.jsonl [--date YYYY-MM-DD] [--allow-unready]
  python scripts/strategy.py log-metrics --log post-log.jsonl --id <id> --window 24h|7d \
         --reach N [--likes N --comments N --saves N --shares N --profile_visits N --follows N]
  python scripts/strategy.py report --log post-log.jsonl                 # compare like with like, propose ONE experiment

The log is a plain JSONL file the user keeps and re-uploads each session (the sandbox does not persist files).
Everything here produces hypotheses, never proof. No analytics are invented: with no metrics logged, report says so.
"""
import argparse, datetime, json, os, re, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rules import alt_problem  # noqa: E402
from theme_resolve import resolve_theme, THEME_NAMES  # noqa: E402

PILLARS = {
    "anatomy_decoded": "Anatomy decoded",
    "biomechanics_explained": "Biomechanics explained",
    "exercise_science": "Exercise science",
    "fitness_misconceptions": "Fitness misconceptions",
    "science_fundamentals": "Science-backed fundamentals",
}
OBJECTIVES = ["saves", "shares", "comments", "follows", "likes", "profile_visits"]
HOOK_TYPES = ["curiosity_gap", "unexpected_anatomy", "misconception", "comparison", "problem_identification",
              "direct_question", "hidden_mechanism", "visual_revelation", "knowledge_challenge", "contradiction",
              "specific_promise", "unexpected_connection"]
PROMISE_HOOKS = {"specific_promise", "comparison", "direct_question", "problem_identification"}
CURIOSITY_HOOKS = set(HOOK_TYPES) - PROMISE_HOOKS
HOOK_COUNT = 10            # exactly this many candidates are recorded
MIN_HOOK_TYPES = 4         # at least this many genuinely different hook types among them
SCORE_KEYS = ("clarity", "curiosity", "specificity", "relevance")
STATUSES = ("established", "emerging", "contested", "uncertain", "unverified")
CHECK_METHODS = ("retrieved", "recalled", "user_supplied")   # only `retrieved` is verification
CHECK_SUPPORTS = ("yes", "partial", "no", "not_checked")
# slide types that state facts: each must be tied to at least one evidence entry (W); coaching/orientation slides get a NOTE
EVIDENCE_REQUIRED_SLIDES = ("spotlight", "facts", "points", "myth", "compare", "art", "bigtext")
EVIDENCE_NOTED_SLIDES = ("map", "exercises", "mistakes")
METRICS = ["reach", "likes", "comments", "saves", "shares", "profile_visits", "follows"]
PRIMARY_METRIC = {"saves": "saves", "shares": "shares", "comments": "comments", "likes": "likes",
                  "follows": "follows", "profile_visits": "profile_visits"}
BANNED_HOOK = [r"responsible for everything", r"biggest (fitness )?secret", r"nobody (knows|tells)", r"doing everything wrong",
               r"everything you need to know", r"will (change|blow) your", r"you won'?t believe", r"\bshocking\b", r"\bgame.?changer\b",
               r"\bgurus?\b", r"they don'?t want you to know"]
ABSOLUTES = [r"\bguarantee", r"\bproven to\b", r"\bonly way\b", r"\bbest exercise\b", r"\bburn(s)? fat\b", r"\bspot.?reduc"]
BANNED_CTA = [r"\btag (a |your |3 |two |\d+ )?(friend|buddy|someone)", r"comment (yes|\"?yes\"?|fire|🔥|1|me)\b", r"\blike (if|this if)\b",
              r"double.?tap if", r"\bshare if\b", r"follow (me )?(for|or)\b.*(or you|miss)", r"\bcomment below if you agree\b",
              r"\bsmash\b", r"\bdrop a [^ ]+ (below|if)\b"]
CTA_HINT = {
    "saves": r"\bsave|keep|bookmark|reference|come back|next (leg|push|pull|workout|session)",
    "shares": r"\bsend|share",
    "comments": r"\?",
    "follows": r"\bfollow|next (in|post|part)|series|part \d",
    "profile_visits": r"\bseries|more (posts|from)|profile|part \d|next",
    "likes": r"",
}


def words(t):
    return len(re.findall(r"\b[\w'’-]+\b", t or ""))


def read_log(path):
    if not path or not os.path.exists(path):
        return []
    out = []
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line:
            out.append(json.loads(line))
    return out


def write_log(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def cover_hook(data):
    for s in data.get("slides", []):
        if s.get("type") == "cover":
            return s.get("hook", "")
    return ""


def takeaway(data):
    for s in data.get("slides", []):
        if s.get("type") == "takeaway":
            return s
    return {}


def _norm_text(t):
    t = (t or "").replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", t).strip().lower()


def _norm_name(t):
    return re.sub(r"[^a-z0-9]+", "", (t or "").lower())


def _is_score(v):
    return isinstance(v, int) and not isinstance(v, bool) and 1 <= v <= 5


def check_hooks(b, hook, W, N):
    """Hook process enforcement. Every missing requirement is a W (a failure in strict mode), never just a NOTE."""
    cands = b.get("hook_candidates")
    if not isinstance(cands, list) or not cands:
        W.append(f"brief.hook_candidates is missing: record exactly {HOOK_COUNT} scored candidates (references/hooks.md)")
        return
    if len(cands) != HOOK_COUNT:
        W.append(f"{len(cands)} hook candidates recorded; exactly {HOOK_COUNT} are required")
    texts, valid_types, totals = [], set(), {}
    for i, c in enumerate(cands, 1):
        if not isinstance(c, dict):
            W.append(f"hook candidate {i} must be an object with text, type and scores, not {type(c).__name__}")
            continue
        text = c.get("text")
        if not isinstance(text, str) or not text.strip():
            W.append(f"hook candidate {i} has no text")
            continue
        texts.append(_norm_text(text))
        if words(text) > 14:
            W.append(f"hook candidate {i} is {words(text)} words (limit 14)")
        for pat in BANNED_HOOK + ABSOLUTES:
            if re.search(pat, text, re.I):
                W.append(f"hook candidate {i} uses an overused or unsubstantiable phrase ({pat}); delete it and write a replacement")
        t = c.get("type")
        if t not in HOOK_TYPES:
            W.append(f"hook candidate {i} has type {t!r}; must be one of the 12 keys in references/hooks.md")
        else:
            valid_types.add(t)
        sc = c.get("scores")
        if not isinstance(sc, dict):
            W.append(f"hook candidate {i} has no scores object ({', '.join(SCORE_KEYS)})")
            continue
        bad = [k for k in SCORE_KEYS if not _is_score(sc.get(k))]
        extra = [k for k in sc if k not in SCORE_KEYS]
        if bad:
            W.append(f"hook candidate {i} needs an integer 1-5 for: {', '.join(bad)}")
        if extra:
            W.append(f"hook candidate {i} has unknown score keys: {', '.join(extra)}")
        if not bad:
            totals[_norm_text(text)] = (sum(sc[k] for k in SCORE_KEYS), sc["specificity"], t)
    dupes = {t for t in texts if texts.count(t) > 1}
    if dupes:
        W.append("duplicate hook candidates (identical text); each of the 10 must be a different hook")
    if len(valid_types) < MIN_HOOK_TYPES:
        W.append(f"hook candidates use {len(valid_types)} valid hook type(s); at least {MIN_HOOK_TYPES} genuinely different types are required")
    # the chosen cover hook must be one of the recorded candidates, and consistent with the brief
    if not hook:
        W.append("no cover hook to match against the recorded candidates")
        return
    key = _norm_text(hook)
    if key not in texts:
        W.append("the cover hook is not one of the recorded hook candidates; choose the winner from the list")
        return
    if key in totals:
        total, spec, htype = totals[key]
        if b.get("hook_type") and b["hook_type"] != htype:
            W.append(f"brief.hook_type is {b['hook_type']!r} but the chosen candidate is recorded as {htype!r}")
        best = max(v[0] for v in totals.values())
        if total < best and not b.get("hook_override_reason"):
            W.append(f"chosen hook scores {total} but the top candidate scores {best}; pick the highest total "
                     "(or set brief.hook_override_reason, e.g. the user supplied the hook)")
        elif total == best:
            top_spec = max(v[1] for v in totals.values() if v[0] == best)
            if spec < top_spec and not b.get("hook_override_reason"):
                W.append("chosen hook ties on total score but not on specificity; ties break toward the more specific hook")


def _source_chunks(line):
    line = re.sub(r"not medical advice\.?", "", line or "", flags=re.I)
    return [c.strip(" .") for c in re.split(r"[;\n]", line) if c.strip(" .")]


def check_evidence(data, b, tk, W, N):
    """A source being listed is not the same as a source supporting the claim.

    Each ledger entry needs `checks`: per source, how it was consulted (`method`), where (`locator`) and whether it
    supports the claim (`supports`). Only method `retrieved` + supports `yes` + a locator counts as verification.
    `status` written by the user, or copied from a source name, is never accepted on its own.
    """
    ev = b.get("evidence")
    mode = str(b.get("verification_mode") or "online").lower()
    if mode not in ("online", "offline"):
        W.append(f"brief.verification_mode {mode!r} must be 'online' (sources retrieved) or 'offline' (search unavailable)")
        mode = "online"
    if not isinstance(ev, list) or not ev:
        W.append("brief.evidence is empty; every landmark, nerve, action and training claim needs a ledger entry")
        return
    n = len(data.get("slides", []))
    covered = set()
    verified_sources, recalled_sources = set(), set()
    for idx, e in enumerate(ev, 1):
        if not isinstance(e, dict):
            W.append(f"evidence #{idx} must be an object")
            continue
        claim = (e.get("claim") or "").strip()
        if not claim:
            W.append(f"evidence #{idx} has no claim")
            continue
        tag = claim[:70]
        st = str(e.get("status") or "").lower()
        if st in ("unverified", ""):
            W.append(f"claim not verified: {tag}")
        elif st not in STATUSES:
            W.append(f"evidence status {st!r} must be one of {list(STATUSES)}: {tag}")
        sl = e.get("slides")
        if not isinstance(sl, list) or not sl or not all(isinstance(x, int) and not isinstance(x, bool) and 1 <= x <= n for x in sl):
            W.append(f"evidence entry has no valid `slides` list (slide numbers 1-{n}) tying the claim to where it is made: {tag}")
        else:
            covered.update(sl)
        checks = e.get("checks")
        if not isinstance(checks, list) or not checks:
            named = f" (source named: {e['source']})" if e.get("source") else ""
            W.append(f"no source check recorded{named}; a listed source is not verification: add `checks` with method, locator and supports: {tag}")
            continue
        good, recalled = set(), set()
        for c in checks:
            if not isinstance(c, dict) or not str(c.get("source") or "").strip():
                W.append(f"a check has no source name: {tag}")
                continue
            src, method, sup = c["source"].strip(), c.get("method"), c.get("supports")
            if method not in CHECK_METHODS:
                W.append(f"check of {src!r} has method {method!r}; must be one of {list(CHECK_METHODS)}: {tag}")
                continue
            if sup not in CHECK_SUPPORTS:
                W.append(f"check of {src!r} has supports {sup!r}; must be one of {list(CHECK_SUPPORTS)}: {tag}")
                continue
            if sup == "no":
                W.append(f"{src} does not support this claim (checked and contradicted or silent); fix or remove it: {tag}")
            elif sup == "not_checked":
                W.append(f"{src} is listed but was not checked against the claim: {tag}")
            elif sup == "partial":
                N.append(f"{src} only partly supports this claim; narrow the slide wording to what it supports: {tag}")
            if sup == "yes":
                if method == "retrieved":
                    if str(c.get("locator") or "").strip():
                        good.add(_norm_name(src))
                    else:
                        W.append(f"check of {src!r} is marked retrieved but has no `locator` (URL, chapter/table, DOI or PMID) so nobody can re-check it: {tag}")
                elif method == "recalled":
                    recalled.add(_norm_name(src))
                # user_supplied never counts as support
        verified_sources |= good
        recalled_sources |= recalled
        if st == "established":
            if len(good) >= 2:
                pass
            elif mode == "offline" and len(good | recalled) >= 2:
                N.append(f"DOUBLE-CHECK (offline, not retrieved this session): {tag}")
            else:
                W.append(f"claim is marked established but only {len(good)} independent retrieved source(s) support it (need 2; "
                         f"a user-provided status or a source name is not proof): {tag}")
        elif st == "emerging":
            if len(good) >= 1:
                pass
            elif mode == "offline" and recalled:
                N.append(f"DOUBLE-CHECK (offline, not retrieved this session): {tag}")
            else:
                W.append(f"claim is marked emerging but no retrieved source supports it: {tag}")
            N.append(f"claim is emerging; the slide must say so (\"may\", \"early evidence\"): {tag}")
        elif st in ("contested", "uncertain"):
            N.append(f"claim is {st}; the slide must say so (\"may\", \"evidence is mixed\"): {tag}")
    # every factual slide must be tied to the ledger
    for i, s in enumerate(data.get("slides", []), 1):
        t = s.get("type")
        if i in covered:
            continue
        if t in EVIDENCE_REQUIRED_SLIDES:
            W.append(f"slide {i} ({t}) makes factual claims but no evidence entry lists it in `slides`")
        elif t in EVIDENCE_NOTED_SLIDES:
            N.append(f"slide {i} ({t}) is not referenced by any evidence entry; add one if it states a fact or training claim")
    # the sources line may name only sources that were actually checked
    pool = verified_sources if mode == "online" else (verified_sources | recalled_sources)
    for chunk in _source_chunks(tk.get("sources")):
        cn = _norm_name(chunk)
        if not any(cn and (cn in p or p in cn) for p in pool if p):
            msg = f"takeaway `sources` names {chunk!r}, but no evidence check records that source supporting a claim"
            (W if mode == "online" else N).append(msg)
    if mode == "offline":
        N.append("verification_mode is offline: nothing here was retrieved this session. Tell the user to double-check every claim marked DOUBLE-CHECK before posting")


def lint(data, log=None):
    """Returns (warns, notes). WARN = breaks a rule; NOTE = worth a look."""
    W, N = [], []
    b = data.get("brief")
    slides = data.get("slides", [])
    if not b:
        return ["no `brief` block: write the creative brief (audience, angle, pillar, objective, hook) before building"], N
    for k in ("audience", "problem", "angle", "pillar", "objective", "hook_type", "measurement"):
        if not b.get(k):
            W.append(f"brief.{k} is missing")
    if b.get("pillar") and b["pillar"] not in PILLARS:
        W.append(f"brief.pillar {b['pillar']!r} must be one of {sorted(PILLARS)}")
    if b.get("objective") and b["objective"] not in OBJECTIVES:
        W.append(f"brief.objective {b['objective']!r} must be exactly one of {OBJECTIVES}")
    if b.get("hook_type") and b["hook_type"] not in HOOK_TYPES:
        W.append(f"brief.hook_type {b['hook_type']!r} must be one of {HOOK_TYPES}")

    # hook
    hook = cover_hook(data)
    if words(hook) > 14:
        W.append(f"cover hook is {words(hook)} words (limit 14)")
    for pat in BANNED_HOOK + ABSOLUTES:
        if re.search(pat, hook, re.I):
            W.append(f"cover hook uses an overused or unsubstantiable phrase ({pat})")
    check_hooks(b, hook, W, N)

    # slide variety
    prev = None
    for i, s in enumerate(slides, 1):
        t = s.get("type")
        sig = (t, s.get("layout")) if t == "points" else (t,)
        if prev == sig:
            W.append(f"slides {i-1} and {i} are both `{t}`{' with the same layout' if t == 'points' else ''}; vary the device")
        prev = sig
    types = [s.get("type") for s in slides]
    if not any(t in ("spotlight", "bigtext", "art", "compare") for t in types):
        W.append("no spotlight, bigtext, art or compare slide; add one picture-led slide")
    if types.count("myth") > 1:
        W.append("more than one myth slide; use one")
    if types and types[0] != "cover":
        W.append("slide 1 must be the cover")
    if types and types[-1] != "takeaway":
        N.append("last slide is not a takeaway (the CTA and sources live there)")

    # slide count (heuristics, not research)
    n = len(slides)
    if n > 10:
        N.append(f"{n} slides; hard cap is 10 unless the user asked for more")
    if n < 5:
        N.append(f"{n} slides; very short carousels rarely reach the explanation depth a save-worthy post needs (heuristic)")

    # CTA
    tk = takeaway(data)
    cta = tk.get("cta", "") or ""
    for pat in BANNED_CTA:
        if re.search(pat, cta, re.I):
            W.append(f"CTA looks like engagement bait ({pat}); ask for a natural response tied to the post")
    obj = b.get("objective")
    if obj in CTA_HINT and CTA_HINT[obj] and cta and not re.search(CTA_HINT[obj], cta, re.I):
        N.append(f"CTA does not obviously serve the objective {obj!r}: {cta!r}")
    if obj == "comments" and cta and words(cta) < 6:
        N.append("a comments CTA should be a real question that needs a reason or an experience, not one word")
    cap = data.get("caption", "")
    for pat in BANNED_CTA:
        if re.search(pat, cap, re.I):
            W.append(f"caption contains engagement-bait phrasing ({pat})")
    for pat in ABSOLUTES:
        if re.search(pat, cap + " " + json.dumps(slides), re.I):
            W.append(f"unsubstantiable absolute in copy ({pat})")

    # evidence: a listed source is not proof; only a recorded check that the source supports the claim is
    if not tk.get("sources"):
        W.append("takeaway has no `sources` line (name only sources actually used)")
    check_evidence(data, b, tk, W, N)
    if b.get("needs_testing"):
        N.append("untested recommendations in this post: " + "; ".join(b["needs_testing"]))

    # alt text: hand-written alt is mandatory on the picture-led slides
    for i, sl in enumerate(slides, 1):
        prob = alt_problem(sl)
        if prob:
            W.append(f"slide {i} ({sl.get('type')}) {prob}")

    # theme: the resolved theme (never 'auto') must be a real theme
    theme, theme_problem = resolve_theme(data)
    if theme_problem:
        W.append(theme_problem)

    # rotation vs history
    if log:
        last = log[-1]
        if last.get("topic", "").lower() == data.get("topic", "").lower():
            W.append("this topic was the most recent post")
        elif any(r.get("topic", "").lower() == data.get("topic", "").lower() for r in log):
            N.append("this topic was covered before; give it a clearly different angle")
        if last.get("hook_type") == b.get("hook_type"):
            W.append(f"same hook type as the previous post ({b.get('hook_type')}); rotate")
        recent = [r.get("pillar") for r in log[-3:]]
        if len(recent) == 3 and all(p == b.get("pillar") for p in recent):
            W.append(f"pillar {b.get('pillar')} used 4 posts in a row; rotate unless the series demands it")
        if hook and any(r.get("hook", "").strip().lower() == hook.strip().lower() for r in log):
            W.append("this exact cover hook was used before")
        ser = data.get("series")
        if isinstance(ser, dict) and ser.get("name"):
            same = [r for r in log if (r.get("series") or {}).get("name") == ser.get("name")]
            legacy = [r for r in same if r.get("theme") not in THEME_NAMES]
            known = [r for r in same if r.get("theme") in THEME_NAMES]
            if legacy:
                N.append(f"{len(legacy)} earlier post(s) in series {ser['name']!r} logged theme {sorted({str(r.get('theme')) for r in legacy})} "
                         "instead of a real theme, so consistency cannot be checked for them; re-log them with the actual theme")
            odd = sorted({r["theme"] for r in known if r["theme"] != theme})
            if odd:
                msg = f"resolved theme {theme!r} differs from earlier posts in series {ser['name']!r} ({', '.join(odd)}); keep one theme per series"
                if b.get("theme_change_reason"):
                    N.append(msg + f" (reason given: {b['theme_change_reason']})")
                else:
                    W.append(msg + " unless the body area changes: set brief.theme_change_reason if that is the case")
    return W, N


def cta_type(cta):
    for k in ("saves", "shares", "follows", "comments"):
        if CTA_HINT[k] and re.search(CTA_HINT[k], cta or "", re.I):
            return k
    return "none"


def cmd_check(a):
    data = json.load(open(a.content, encoding="utf-8"))
    W, N = lint(data, read_log(a.log))
    strict = not a.lenient           # strict is the default: a broken mandatory rule means the post is NOT ready
    for w in W:
        print(("FAIL:" if strict else "WARN:"), w)
    for n in N:
        print("NOTE:", n)
    if strict:
        print("STRATEGY CHECK PASSED" if not W else f"STRATEGY CHECK FAILED: {len(W)} problem(s). The post is not ready.")
    elif not W and not N:
        print("strategy check clean")
    return 1 if W and strict else 0


def cmd_plan(a):
    log = read_log(a.log)
    if not log:
        print("No log yet. First post: pick any pillar; start a series so covers form a recognisable set.")
    else:
        print(f"{len(log)} posts logged. Last five:")
        for r in log[-5:]:
            print(f"  {r.get('date','?')}  {r.get('topic','?'):<22} pillar={r.get('pillar')}  obj={r.get('objective')}  hook={r.get('hook_type')}")
    counts = {p: 0 for p in PILLARS}
    for r in log:
        if r.get("pillar") in counts:
            counts[r["pillar"]] += 1
    print("Pillar coverage:", ", ".join(f"{PILLARS[p]}={n}" for p, n in counts.items()))
    last_pillars = [r.get("pillar") for r in log[-2:]]
    cands = [p for p, _ in sorted(counts.items(), key=lambda kv: kv[1]) if p not in last_pillars]
    print("Rotate toward:", ", ".join(PILLARS[p] for p in cands[:2]) or "any")
    last_h = log[-1].get("hook_type") if log else None
    print("Avoid as next hook type:", last_h or "none")
    print("Topics already covered:", ", ".join(sorted({r.get("topic", "?") for r in log})) or "none")


def cmd_log_add(a):
    data = json.load(open(a.content, encoding="utf-8"))
    b = data.get("brief") or {}
    rows = read_log(a.log)
    W, _ = lint(data, [r for r in rows if r.get("id") != f"{a.date or datetime.date.today().isoformat()}-"
                       + re.sub(r"[^a-z0-9]+", "-", data.get("topic", "post").lower()).strip("-")])
    if W and not a.allow_unready:
        for w in W:
            print("FAIL:", w)
        sys.exit(f"refusing to log: {len(W)} mandatory check(s) fail, so this post is not ready. Fix them, or pass --allow-unready to record it as not ready.")
    slug = re.sub(r"[^a-z0-9]+", "-", data.get("topic", "post").lower()).strip("-")
    date = a.date or datetime.date.today().isoformat()
    rid = f"{date}-{slug}"
    rows = [r for r in rows if r.get("id") != rid]
    theme, _problem = resolve_theme(data)          # the theme actually drawn, never "auto"
    rows.append({
        "id": rid, "date": date, "topic": data.get("topic"), "kind": data.get("kind"), "pillar": b.get("pillar"),
        "objective": b.get("objective"), "hook": cover_hook(data), "hook_type": b.get("hook_type"),
        "slides": len(data.get("slides", [])), "cta": takeaway(data).get("cta", ""), "cta_type": cta_type(takeaway(data).get("cta", "")),
        "theme": theme, "series": data.get("series"), "ready": not W,
        "verification_mode": str(b.get("verification_mode") or "online").lower(),
        "slide_types": [s.get("type") for s in data.get("slides", [])], "metrics": {},
    })
    write_log(a.log, rows)
    print(f"logged {rid} (theme {theme}) -> {a.log} ({len(rows)} posts). Keep this file and upload it next session.")


def cmd_log_metrics(a):
    rows = read_log(a.log)
    hit = [r for r in rows if r.get("id") == a.id or a.id in r.get("id", "")]
    if len(hit) != 1:
        sys.exit(f"need exactly one matching post id, found {len(hit)}")
    m = {k: getattr(a, k) for k in METRICS if getattr(a, k) is not None}
    if "reach" not in m:
        sys.exit("--reach is required (every rate is per reach)")
    hit[0].setdefault("metrics", {})[a.window] = m
    write_log(a.log, rows)
    print(f"recorded {a.window} metrics for {hit[0]['id']}: {m}")


def rate(r, window, metric):
    m = (r.get("metrics") or {}).get(window)
    if not m or not m.get("reach") or metric not in m:
        return None
    return m[metric] / m["reach"]


def bucket(n):
    return "4-5" if n <= 5 else "6-7" if n <= 7 else "8-10" if n <= 10 else "11+"


def cmd_report(a):
    log = read_log(a.log)
    done = [r for r in log if (r.get("metrics") or {}).get(a.window)]
    print(f"{len(log)} posts logged, {len(done)} with {a.window} metrics.")
    if not done:
        print("No performance data yet, so there is nothing to compare. Log metrics, then re-run. No numbers are assumed.")
        return
    MIN_N = 3  # heuristic floor, not a statistical test
    by_obj = defaultdict(list)
    for r in done:
        by_obj[r.get("objective")].append(r)
    for obj, rs in by_obj.items():
        pm = PRIMARY_METRIC.get(obj, "saves")
        print(f"\nObjective: {obj}  (primary metric: {pm} per reach, {a.window}; {len(rs)} posts)")
        print("  Posts in this comparison (each is a different topic, so topic is mixed into every number below):")
        for r in rs:
            v = rate(r, a.window, pm)
            reach = r["metrics"][a.window].get("reach")
            print(f"    {r.get('id','?')}: {r.get('topic','?')} | {r.get('pillar')} | hook={r.get('hook_type')} | "
                  + (f"{100*v:.2f}% of reach {reach}" if v is not None else "no value for this metric"))
        for name, keyf in (("hook type", lambda r: r.get("hook_type")), ("pillar", lambda r: r.get("pillar")),
                           ("slide count", lambda r: bucket(r.get("slides", 0))), ("CTA type", lambda r: r.get("cta_type"))):
            g, members = defaultdict(list), defaultdict(list)
            for r in rs:
                v = rate(r, a.window, pm)
                if v is not None:
                    g[str(keyf(r))].append(v)
                    members[str(keyf(r))].append(r)
            if len(g) < 2:
                continue
            line = []
            for k in sorted(g):     # alphabetical on purpose: the order is not a ranking
                vs = g[k]
                flag = "" if len(vs) >= MIN_N else " (too few)"
                rng = f", range {100*min(vs):.2f}-{100*max(vs):.2f}%" if len(vs) > 1 else ""
                line.append(f"{k}: mean {100*sum(vs)/len(vs):.2f}%{rng}, n={len(vs)}{flag}")
            print(f"  by {name} (observed rates, not a ranking): " + " | ".join(line))
            cautions = []
            if any(len(v) < MIN_N for v in g.values()):
                cautions.append(f"at least one group has fewer than {MIN_N} posts; treat the gap as an anecdote")
            topic_sets = [{str(r.get("topic")).lower() for r in members[k]} for k in g]
            if not any(topic_sets[i] & topic_sets[j] for i in range(len(topic_sets)) for j in range(i + 1, len(topic_sets))):
                cautions.append(f"no topic appears in more than one {name} group, so topic and {name} are confounded: "
                                "a gap may just reflect which topics landed in which group")
            if name != "pillar":
                pil_sets = [{r.get("pillar") for r in members[k]} for k in g]
                if not any(pil_sets[i] & pil_sets[j] for i in range(len(pil_sets)) for j in range(i + 1, len(pil_sets))):
                    cautions.append("the groups cover different content pillars, which is another difference besides " + name)
            reaches = [r["metrics"][a.window].get("reach") or 0 for k in g for r in members[k]]
            if reaches and min(reaches) and max(reaches) / min(reaches) >= 5:
                cautions.append("reach differs by 5x or more between posts; per-reach rates from small reach are unstable")
            for c in cautions:
                print(f"     caution: {c}")
    print("\nHow to read this: nothing above shows that a hook, format or CTA caused a result. Posts differ in topic, timing, reach and "
          "audience as well as in the variable named, and most groups are small. Use gaps only to decide what to test next.")
    # experiment suggestion
    pool = max(by_obj.values(), key=len)
    obj = pool[0].get("objective")
    p = [r for r in pool if r.get("hook_type") in PROMISE_HOOKS]
    c = [r for r in pool if r.get("hook_type") in CURIOSITY_HOOKS]
    print("\nSuggested next experiment (hypothesis to test, not a finding):")
    print(f"  Objective held constant: {obj}. Change ONE variable: cover style.")
    print(f"  A = direct educational promise (hook types: {', '.join(sorted(PROMISE_HOOKS))}); logged so far: {len(p)}")
    print(f"  B = curiosity-led hook (hook types: {', '.join(sorted(CURIOSITY_HOOKS))}); logged so far: {len(c)}")
    short = "A" if len(p) <= len(c) else "B"
    print(f"  Next: post the side with less data first ({short}). Keep pillar, slide count ({bucket(pool[-1].get('slides', 7))}), theme and CTA type the same across the pair.")
    print("  Topics cannot be identical across posts, so alternate A and B on comparable topics (same pillar and body area), or recut one topic with the other cover later.")
    print(f"  Compare {obj} per reach at {a.window} across at least {MIN_N} posts per side, then still call the result a hypothesis, not proof.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("plan"); s.add_argument("--log"); s.set_defaults(f=cmd_plan)
    s = sp.add_parser("check"); s.add_argument("content"); s.add_argument("--log")
    s.add_argument("--strict", action="store_true", help="fail (exit 1) on any mandatory problem; this is the default")
    s.add_argument("--lenient", action="store_true", help="drafting only: print problems as WARN and exit 0; never use before delivery")
    s.set_defaults(f=cmd_check)
    s = sp.add_parser("log-add"); s.add_argument("content"); s.add_argument("--log", required=True); s.add_argument("--date")
    s.add_argument("--allow-unready", action="store_true", help="log a post whose mandatory checks fail (recorded with ready=false)")
    s.set_defaults(f=cmd_log_add)
    s = sp.add_parser("log-metrics"); s.add_argument("--log", required=True); s.add_argument("--id", required=True)
    s.add_argument("--window", required=True, choices=["24h", "7d"])
    for k in METRICS:
        s.add_argument("--" + k, type=int)
    s.set_defaults(f=cmd_log_metrics)
    s = sp.add_parser("report"); s.add_argument("--log", required=True); s.add_argument("--window", default="7d", choices=["24h", "7d"]); s.set_defaults(f=cmd_report)
    a = ap.parse_args()
    sys.exit(a.f(a) or 0)


if __name__ == "__main__":
    main()
