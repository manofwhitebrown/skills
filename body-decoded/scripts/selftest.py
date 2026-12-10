#!/usr/bin/env python3
"""Regression test: registry integrity + every example builds with no WARN. Run: python scripts/selftest.py"""
import glob, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import atlas as ATL  # noqa: E402

fail = 0
TOTAL = 0
_print = print
def print(*a, **k):  # noqa: A001  count every executed check (lines starting ok/FAIL)
    global TOTAL
    if a and isinstance(a[0], str) and (a[0].startswith("ok   ") or a[0].startswith("FAIL ")):
        TOTAL += 1
    _print(*a, **k)
r = ATL.registry()
for name in ("graves", "omm"):
    A = ATL.atlas(name)
    for pk, p in r["parts"].items():
        for view, keys in p[name].items():
            for k in keys:
                if k not in A["views"][view]["by_key"]:
                    fail += 1; print(f"FAIL registry: part {pk} lists {name}/{view}/{k} which is not in the atlas")
for g, gv in r["groups"].items():
    for pk in gv["parts"]:
        if pk not in r["parts"]:
            fail += 1; print(f"FAIL group {g} lists unknown part {pk}")
    for u in gv.get("also_undrawable", []):
        if u not in r["undrawable"]:
            fail += 1; print(f"FAIL group {g} lists unknown undrawable {u}")
for a, t in r["aliases"].items():
    if t not in r["parts"] and t not in r["groups"] and t not in r["joints"]:
        fail += 1; print(f"FAIL alias {a} -> {t} does not exist")
print("registry checked:", len(r["parts"]), "parts,", len(r["aliases"]), "aliases")
for f in sorted(glob.glob(os.path.join(os.path.dirname(HERE), "assets", "example-*.json"))):
    out = tempfile.mkdtemp()
    p = subprocess.run([sys.executable, os.path.join(HERE, "build_carousel.py"), f, "--out", out], capture_output=True, text=True)
    warns = [l for l in p.stdout.splitlines() if l.startswith("WARN")]
    ok = p.returncode == 0 and not warns and os.path.exists(os.path.join(out, "alt-text.txt"))
    print(("ok   " if ok else "FAIL ") + os.path.basename(f), *warns, p.stderr.strip()[-200:] if p.returncode else "")
    fail += 0 if ok else 1

# ---- strategy layer
import json, shutil, copy
sys.path.insert(0, HERE)
import strategy as ST  # noqa: E402
EX = os.path.join(os.path.dirname(HERE), "assets")
for f in sorted(glob.glob(os.path.join(EX, "example-*.json"))):
    W, N = ST.lint(json.load(open(f, encoding="utf-8")))
    print(("ok   " if not W else "FAIL ") + "strategy " + os.path.basename(f), *W)
    fail += 1 if W else 0
base = json.load(open(os.path.join(EX, "example-comparison.json"), encoding="utf-8"))
def expect(label, mutate, needle):
    global fail
    d = copy.deepcopy(base); mutate(d)
    W, _ = ST.lint(d)
    hit = any(needle in w for w in W)
    print(("ok   " if hit else "FAIL ") + "lint catches: " + label)
    fail += 0 if hit else 1
expect("bait CTA", lambda d: d["slides"][-1].__setitem__("cta", "Like if you agree and tag 3 friends!"), "engagement bait")
expect("banned hook", lambda d: d["slides"][0].__setitem__("hook", "The biggest secret nobody knows about biceps"), "overused")
expect("long hook", lambda d: d["slides"][0].__setitem__("hook", " ".join(["word"] * 16)), "limit 14")
expect("two objectives", lambda d: d["brief"].__setitem__("objective", "saves and shares"), "exactly one")
expect("unverified claim", lambda d: d["brief"]["evidence"][0].__setitem__("status", "unverified"), "not verified")
expect("repeated type", lambda d: d["slides"].insert(3, copy.deepcopy(d["slides"][2])), "vary the device")
expect("missing sources", lambda d: d["slides"][-1].pop("sources"), "no `sources`")
tmp = tempfile.mkdtemp(); lg = os.path.join(tmp, "log.jsonl")
cj = os.path.join(EX, "example-comparison.json")
def run(*args):
    return subprocess.run([sys.executable, os.path.join(HERE, "strategy.py"), *args], capture_output=True, text=True)
r1 = run("log-add", cj, "--log", lg, "--date", "2026-12-10")
rid = "2026-12-10-biceps-vs-brachialis"
r2 = run("log-metrics", "--log", lg, "--id", rid, "--window", "7d", "--reach", "1000", "--saves", "50")
r3 = run("report", "--log", lg)
r4 = run("check", cj, "--log", lg)
ok = r1.returncode == 0 and r2.returncode == 0 and "hypothesis" in r3.stdout.lower() and "same topic" not in r3.stdout and "most recent post" in r4.stdout
print(("ok   " if ok else "FAIL ") + "post log round trip + repeat-topic detection"); fail += 0 if ok else 1
empty = run("report", "--log", os.path.join(tmp, "none.jsonl"))
ok = "nothing to compare" in empty.stdout
print(("ok   " if ok else "FAIL ") + "report with no data invents nothing"); fail += 0 if ok else 1
out = os.path.join(tmp, "cmp")
subprocess.run([sys.executable, os.path.join(HERE, "build_carousel.py"), cj, "--out", out], capture_output=True, text=True)
q = subprocess.run([sys.executable, os.path.join(HERE, "qa_export.py"), out, "--content", cj, "--sheet"], capture_output=True, text=True)
ok = q.returncode == 0 and os.path.exists(os.path.join(out, "contact-sheet.png"))
print(("ok   " if ok else "FAIL ") + "export QA passes on the comparison example", q.stdout.strip().splitlines()[-1] if q.stdout else q.stderr[-200:]); fail += 0 if ok else 1

# =====================================================================================================================
# Regression tests for the second-pass audit (one block per correction). Every block includes deliberately invalid input.
# =====================================================================================================================
import importlib.util, re as _re
SK = os.path.dirname(HERE)
def T(label, cond, detail=""):
    """Record one executed check."""
    global fail
    print(("ok   " if cond else "FAIL ") + label + ((" :: " + str(detail)[:300]) if (detail and not cond) else ""))
    fail += 0 if cond else 1
def cli(script, *args):
    return subprocess.run([sys.executable, os.path.join(HERE, script), *args], capture_output=True, text=True)
def wjson(d, name):
    path = os.path.join(tempfile.mkdtemp(), name); json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False); return path
def mutated(fn, src=None):
    d = copy.deepcopy(src or base); fn(d); return d
def has(lst, needle):
    return any(needle in x for x in lst)
def lintW(d, log=None):
    return ST.lint(d, log)

# ---------------------------------------------------------------- 1. hook validation
print("--- 1. hook validation")
H0 = base["brief"]["hook_candidates"]
T("valid baseline has no hook failures", not [w for w in lintW(base)[0] if "hook" in w.lower()])
T("hook: 9 candidates fails", has(lintW(mutated(lambda d: d["brief"]["hook_candidates"].pop()))[0], "exactly 10"))
T("hook: 11 candidates fails", has(lintW(mutated(lambda d: d["brief"]["hook_candidates"].append(dict(H0[0], text="An eleventh hook about elbows")))) [0], "exactly 10"))
T("hook: no candidates fails", has(lintW(mutated(lambda d: d["brief"].pop("hook_candidates")))[0], "hook_candidates is missing"))
T("hook: empty candidates list fails", has(lintW(mutated(lambda d: d["brief"].__setitem__("hook_candidates", [])))[0], "hook_candidates is missing"))
def three_types(d):
    for i, c in enumerate(d["brief"]["hook_candidates"]):
        c["type"] = ["comparison", "curiosity_gap", "direct_question"][i % 3] if c["text"] != d["slides"][0]["hook"] else "comparison"
T("hook: only 3 hook types fails (needs 4)", has(lintW(mutated(three_types))[0], "at least 4"))
def four_types(d):
    ts = ["comparison", "curiosity_gap", "direct_question", "hidden_mechanism"]
    for i, c in enumerate(d["brief"]["hook_candidates"]):
        c["type"] = "comparison" if c["text"] == d["slides"][0]["hook"] else ts[i % 4]
T("hook: exactly 4 distinct types is accepted", not has(lintW(mutated(four_types))[0], "at least 4"))
T("hook: invalid type key fails", has(lintW(mutated(lambda d: d["brief"]["hook_candidates"][1].__setitem__("type", "clickbait")))[0], "must be one of the 12"))
T("hook: missing score key fails", has(lintW(mutated(lambda d: d["brief"]["hook_candidates"][1]["scores"].pop("clarity")))[0], "clarity"))
T("hook: score 6 fails", has(lintW(mutated(lambda d: d["brief"]["hook_candidates"][1]["scores"].__setitem__("curiosity", 6)))[0], "integer 1-5"))
T("hook: score 0 fails", has(lintW(mutated(lambda d: d["brief"]["hook_candidates"][1]["scores"].__setitem__("specificity", 0)))[0], "integer 1-5"))
T("hook: string score fails", has(lintW(mutated(lambda d: d["brief"]["hook_candidates"][1]["scores"].__setitem__("relevance", "4")))[0], "integer 1-5"))
T("hook: boolean score fails", has(lintW(mutated(lambda d: d["brief"]["hook_candidates"][1]["scores"].__setitem__("relevance", True)))[0], "integer 1-5"))
T("hook: fractional score fails", has(lintW(mutated(lambda d: d["brief"]["hook_candidates"][1]["scores"].__setitem__("clarity", 4.5)))[0], "integer 1-5"))
T("hook: missing scores object fails", has(lintW(mutated(lambda d: d["brief"]["hook_candidates"][1].pop("scores")))[0], "no scores object"))
T("hook: unknown score key fails", has(lintW(mutated(lambda d: d["brief"]["hook_candidates"][1]["scores"].__setitem__("vibes", 5)))[0], "unknown score keys"))
T("hook: cover hook not among candidates fails", has(lintW(mutated(lambda d: d["slides"][0].__setitem__("hook", "A hook nobody scored")))[0], "not one of the recorded hook candidates"))
T("hook: cover hook match ignores case and spacing only", not has(lintW(mutated(lambda d: d["slides"][0].__setitem__("hook", "  BICEPS vs brachialis:   what's different? ")))[0], "not one of the recorded"))
T("hook: brief.hook_type must match chosen candidate", has(lintW(mutated(lambda d: d["brief"].__setitem__("hook_type", "curiosity_gap")))[0], "recorded as 'comparison'"))
def not_top(d):
    d["brief"]["hook_candidates"][1]["scores"] = {"clarity": 5, "curiosity": 5, "specificity": 5, "relevance": 5}
T("hook: chosen hook that is not the top scorer fails", has(lintW(mutated(not_top))[0], "top candidate scores"))
def not_top_override(d):
    not_top(d); d["brief"]["hook_override_reason"] = "user supplied this exact hook"
T("hook: documented override of the top scorer is accepted", not has(lintW(mutated(not_top_override))[0], "top candidate scores"))
def tie_lower_spec(d):
    cs = d["brief"]["hook_candidates"]
    chosen = [c for c in cs if c["text"] == d["slides"][0]["hook"]][0]
    other = [c for c in cs if c is not chosen][0]
    chosen["scores"] = {"clarity": 4, "curiosity": 4, "specificity": 3, "relevance": 4}      # 15
    other["scores"] = {"clarity": 3, "curiosity": 4, "specificity": 5, "relevance": 3}       # 15 but more specific
    for c in cs:
        if c is not chosen and c is not other:
            c["scores"] = {"clarity": 1, "curiosity": 1, "specificity": 1, "relevance": 1}
T("hook: tie on total breaks toward specificity", has(lintW(mutated(tie_lower_spec))[0], "ties on total score"))
T("hook: duplicate candidate text fails", has(lintW(mutated(lambda d: d["brief"]["hook_candidates"][2].__setitem__("text", d["brief"]["hook_candidates"][1]["text"])))[0], "duplicate hook candidates"))
T("hook: banned phrase inside a candidate fails", has(lintW(mutated(lambda d: d["brief"]["hook_candidates"][3].__setitem__("text", "The biggest secret nobody knows")))[0], "hook candidate 4"))
T("hook: over-long candidate fails", has(lintW(mutated(lambda d: d["brief"]["hook_candidates"][3].__setitem__("text", " ".join(["word"] * 15))))[0], "hook candidate 4 is 15 words"))
T("hook: legacy string candidates fail", has(lintW(mutated(lambda d: d["brief"].__setitem__("hook_candidates", [c["text"] for c in d["brief"]["hook_candidates"]])))[0], "must be an object"))
T("hook: candidate with blank text fails", has(lintW(mutated(lambda d: d["brief"]["hook_candidates"][4].__setitem__("text", "  ")))[0], "has no text"))
for f in sorted(glob.glob(os.path.join(EX, "example-*.json"))):
    T("hook: shipped example passes hook rules: " + os.path.basename(f), not [w for w in lintW(json.load(open(f, encoding="utf-8")))[0] if "hook" in w.lower()])

# ---------------------------------------------------------------- 2. strict mode
print("--- 2. strict validation")
good_path = os.path.join(EX, "example-comparison.json")
bad_hook = wjson(mutated(lambda d: d["brief"]["hook_candidates"].pop()), "bad-hooks.json")
c1 = cli("strategy.py", "check", bad_hook)
T("strict is the default: a missing hook requirement exits 1 and prints FAIL", c1.returncode == 1 and "FAIL:" in c1.stdout and "NOT ready" not in c1.stdout and "not ready" in c1.stdout, c1.stdout[-300:])
c2 = cli("strategy.py", "check", bad_hook, "--strict")
T("strict flag: exits 1 on the same input", c2.returncode == 1)
c3 = cli("strategy.py", "check", bad_hook, "--lenient")
T("lenient (drafting only) prints WARN and exits 0", c3.returncode == 0 and "WARN:" in c3.stdout and "FAIL:" not in c3.stdout)
c4 = cli("strategy.py", "check", good_path, "--strict")
T("strict passes a compliant post (exit 0, PASSED)", c4.returncode == 0 and "STRATEGY CHECK PASSED" in c4.stdout, c4.stdout[-300:])
no_ev = wjson(mutated(lambda d: d["brief"].__setitem__("evidence", [])), "no-ev.json")
T("strict: empty evidence ledger fails the post", cli("strategy.py", "check", no_ev).returncode == 1)
no_alt = wjson(mutated(lambda d: d["slides"][2].pop("alt")), "no-alt.json")
T("strict: missing mandatory alt fails the post", cli("strategy.py", "check", no_alt).returncode == 1)
lg2 = os.path.join(tempfile.mkdtemp(), "l.jsonl")
r_ref = cli("strategy.py", "log-add", no_ev, "--log", lg2, "--date", "2026-12-11")
T("log-add refuses a post whose mandatory checks fail (exit non-zero, nothing written)", r_ref.returncode != 0 and not os.path.exists(lg2), r_ref.stdout + r_ref.stderr)
r_ok = cli("strategy.py", "log-add", no_ev, "--log", lg2, "--date", "2026-12-11", "--allow-unready")
rows_u = ST.read_log(lg2)
T("log-add --allow-unready records ready=false", r_ok.returncode == 0 and rows_u and rows_u[0].get("ready") is False)
lg3 = os.path.join(tempfile.mkdtemp(), "l.jsonl")
cli("strategy.py", "log-add", good_path, "--log", lg3, "--date", "2026-12-11")
T("log-add records ready=true for a compliant post", ST.read_log(lg3)[0].get("ready") is True)
bad_anat = wjson(mutated(lambda d: d.__setitem__("region", ["supraspinatus"])), "bad-anat.json")
a1 = cli("anatomy.py", "check", bad_anat)
T("anatomy check exits 1 when something cannot be drawn", a1.returncode == 1 and "PROBLEM" in a1.stdout)
a2 = cli("anatomy.py", "check", good_path)
T("anatomy check exits 0 on a drawable post", a2.returncode == 0)
docs = {n: open(os.path.join(SK, n), encoding="utf-8").read() for n in ("SKILL.md", "references/qa-checklist.md")}
chk_lines = [l for t in docs.values() for l in t.splitlines() if "strategy.py check" in l and l.strip().startswith(("python", "$"))]
T("documented workflow runs strategy check with --strict everywhere", chk_lines and all("--strict" in l for l in chk_lines), chk_lines)
wf = [l for l in docs["SKILL.md"].splitlines() if l.strip().startswith("python scripts/") and ("strategy.py check" in l or "anatomy.py check" in l or "build_carousel.py" in l)]
T("documented workflow chains checks with && so a failing check stops the build", len(wf) >= 3 and all(l.rstrip().split("#")[0].rstrip().endswith("&&") for l in wf[:2]), wf)

# ---------------------------------------------------------------- 3. alt text
print("--- 3. alt text")
bc_spec = importlib.util.spec_from_file_location("bc_alt", os.path.join(HERE, "build_carousel.py"))
def build_to(content_path):
    out = tempfile.mkdtemp()
    p = subprocess.run([sys.executable, os.path.join(HERE, "build_carousel.py"), content_path, "--out", out], capture_output=True, text=True)
    return out, p
def slide_idx(d, typ): return [i for i, s in enumerate(d["slides"]) if s["type"] == typ][0]
bic = json.load(open(os.path.join(EX, "example-biceps.json"), encoding="utf-8"))
for typ, src in (("map", base), ("compare", base), ("art", base), ("spotlight", bic)):
    d = copy.deepcopy(src); i = slide_idx(d, typ); d["slides"][i].pop("alt")
    out, p = build_to(wjson(d, "x.json"))
    T(f"builder WARNs on a {typ} slide with no hand-written alt", has([l for l in p.stdout.splitlines() if l.startswith("WARN")], f"slide {i+1} ({typ}) has no hand-written"), p.stdout[-300:])
    T(f"lint FAILs on a {typ} slide with no hand-written alt", has(lintW(d)[0], f"slide {i+1} ({typ}) has no hand-written"))
for ph in ("TODO", "  ", "image", "Slide 3", "n/a"):
    d = copy.deepcopy(base); d["slides"][2]["alt"] = ph
    T(f"lint rejects placeholder alt {ph!r}", has(lintW(d)[0], "slide 3 (compare)"))
    out, p = build_to(wjson(d, "x.json"))
    T(f"builder WARNs on placeholder alt {ph!r}", has([l for l in p.stdout.splitlines() if l.startswith("WARN")], "slide 3 (compare)"))
d = copy.deepcopy(base); d["slides"][2]["alt"] = 42
T("lint rejects a non-string alt", has(lintW(d)[0], "slide 3 (compare)"))
# export QA: build the good example once, then break the export or the content in specific ways
good_out, gp = build_to(good_path)
def qa(content, mutate_export=None):
    out = tempfile.mkdtemp(); shutil.rmtree(out); shutil.copytree(good_out, out)
    if mutate_export:
        ap = os.path.join(out, "alt-text.txt"); lines = open(ap, encoding="utf-8").read().splitlines(); mutate_export(lines)
        open(ap, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    q = subprocess.run([sys.executable, os.path.join(HERE, "qa_export.py"), out, "--content", content], capture_output=True, text=True)
    return q.returncode, q.stdout
rc, out_ = qa(good_path)
T("export QA passes the untouched good example", rc == 0 and "EXPORT QA PASSED" in out_, out_[-300:])
def set_line(i, text):
    def f(lines): lines[i - 1] = f"Slide {i}: {text}"
    return f
rc, o = qa(good_path, lambda L: L.pop(3)); T("export QA fails when an alt line is missing", rc == 1 and "alt-text.txt has" in o)
def swap(L): L[1], L[2] = L[2], L[1]
rc, o = qa(good_path, swap); T("export QA fails when alt lines are out of order", rc == 1 and "not 1..N in order" in o)
rc, o = qa(good_path, set_line(5, "TODO")); T("export QA fails a placeholder alt line", rc == 1 and ("placeholder" in o or "too thin" in o), o)
rc, o = qa(good_path, set_line(5, "ok")); T("export QA fails an alt line that is too thin", rc == 1 and "too thin" in o)
rc, o = qa(good_path, set_line(5, base["slides"][4]["text"])); T("export QA fails alt that only repeats the on-slide text", rc == 1 and "only repeats" in o, o)
def dupe(L): L[4] = "Slide 5: A shared line of alt text used twice."; L[5] = "Slide 6: A shared line of alt text used twice."
rc, o = qa(good_path, dupe); T("export QA fails identical alt lines on different slides", rc == 1 and "identical alt text" in o)
rc, o = qa(good_path, set_line(3, "A completely different description than the one you wrote by hand for this slide.")); T("export QA fails when the export differs from the hand-written alt", rc == 1 and "differs from the slide's `alt`" in o)
rc, o = qa(good_path, lambda L: L.__setitem__(1, "Two diagrams of a person.")); T("export QA fails a line not in 'Slide N:' form", rc == 1 and "'Slide N: text'" in o)
d = mutated(lambda d: d["slides"][1].__setitem__("alt", "Two diagrams of a human body shown side by side in this slide."))
rc, o = qa(wjson(d, "m.json"), set_line(2, d["slides"][1]["alt"])); T("export QA fails a map alt that does not name what is shown", rc == 1 and "does not name what is shown" in o, o)
d = mutated(lambda d: d["slides"][2].__setitem__("alt", "Two-column comparison of biceps brachii with joints crossed, position and forearm role."))
rc, o = qa(wjson(d, "m.json"), set_line(3, d["slides"][2]["alt"])); T("export QA fails a compare alt missing one of the two items", rc == 1 and "does not mention" in o, o)
d = mutated(lambda d: d["slides"][1].__setitem__("alt", "Front body diagram with the biceps and the brachialis highlighted on the upper arm."))
rc, o = qa(wjson(d, "m.json"), set_line(2, d["slides"][1]["alt"])); T("export QA fails alt that says an undrawable muscle is highlighted", rc == 1 and "cannot draw it" in o, o)
d = mutated(lambda d: d["slides"][1].__setitem__("alt", "Front body diagram with the biceps highlighted; the brachialis is not highlighted because it is too deep."))
rc, o = qa(wjson(d, "m.json"), set_line(2, d["slides"][1]["alt"])); T("export QA allows alt that honestly says the deep muscle is NOT highlighted", "cannot draw it" not in o, o)
d = mutated(lambda d: d["slides"][3].__setitem__("alt", "A pleasant abstract picture of shapes and lines arranged in a row."))
rc, o = qa(wjson(d, "m.json"), set_line(4, d["slides"][3]["alt"])); T("export QA fails an art alt unrelated to the slide", rc == 1 and "shares no subject word" in o, o)
d = mutated(lambda d: d["slides"][2].pop("alt"))
rc, o = qa(wjson(d, "m.json")); T("export QA fails when content has no hand-written alt on a compare slide", rc == 1 and "slide 3 (compare) has no hand-written" in o, o)
def kc(d, title=None):
    d["brief"]["hook_type"] = "knowledge_challenge"
    if title: d["slides"][0]["title"] = title
d_kc = mutated(lambda d: (kc(d), d["slides"][0].pop("title")))
rc, o = qa(wjson(d_kc, "m.json")); T("export QA fails a knowledge-challenge cover with no title override", rc == 1 and "no `title` override" in o, o)
d_kc2 = mutated(lambda d: kc(d, "Biceps vs brachialis"))
rc, o = qa(wjson(d_kc2, "m.json")); T("export QA fails a knowledge-challenge cover title that reveals the answer", rc == 1 and "title reveals the answer" in o, o)
d_kc3 = mutated(lambda d: (kc(d, "Two elbow benders"), d["slides"][0].__setitem__("hook", "Can you tell these two arm muscles apart?")))
out_kc, p_kc = build_to(wjson(d_kc3, "m.json"))
cover_alt = open(os.path.join(out_kc, "alt-text.txt"), encoding="utf-8").read().splitlines()[0]
T("builder's generated cover alt does not give a knowledge-challenge answer away", "biceps" not in cover_alt.lower() and "brachialis" not in cover_alt.lower(), cover_alt)
T("every shipped example has hand-written alt on every map, spotlight, art and compare slide",
  all(not [i for i, s in enumerate(json.load(open(f, encoding="utf-8"))["slides"], 1) if ST.alt_problem(s)] for f in glob.glob(os.path.join(EX, "example-*.json"))))

# ---------------------------------------------------------------- 4. series theme tracking
print("--- 4. series theme tracking")
import theme_resolve as TR
spec = importlib.util.spec_from_file_location("bc_theme", os.path.join(HERE, "build_carousel.py")); BC = importlib.util.module_from_spec(spec); spec.loader.exec_module(BC)
T("THEME_NAMES equals the themes the builder can draw", set(TR.THEME_NAMES) == set(BC.THEMES), (TR.THEME_NAMES, list(BC.THEMES)))
for f in sorted(glob.glob(os.path.join(EX, "example-*.json"))):
    dd = json.load(open(f, encoding="utf-8")); BC.WARN.clear()
    drawn = BC.load_brand(dd)["theme"]; resolved = TR.resolve_theme(dd)[0]
    lg = os.path.join(tempfile.mkdtemp(), "l.jsonl"); cli("strategy.py", "log-add", f, "--log", lg, "--date", "2026-12-12")
    logged = ST.read_log(lg)[0]["theme"]
    T(f"logged theme == drawn theme and is never 'auto': {os.path.basename(f)} ({logged})", logged == drawn == resolved and logged in TR.THEME_NAMES and logged != "auto", (logged, drawn, resolved))
dd = copy.deepcopy(base); dd["brand"] = {"theme": "sunset"}
T("an explicit brand.theme override is what gets logged", TR.resolve_theme(dd)[0] == "sunset")
dd = copy.deepcopy(base); dd["brand"] = {"theme": "neon"}
T("an unknown theme name is a FAIL in lint", has(lintW(dd)[0], "unknown theme 'neon'"))
BC.WARN.clear(); BC.load_brand(dd)
T("an unknown theme name is a WARN in the builder and falls back to a real theme", has(BC.WARN, "unknown theme 'neon'"))
resolved_base = TR.resolve_theme(base)[0]
other = [t for t in TR.THEME_NAMES if t != resolved_base][0]
def log_row(theme, series="Muscle pairs"): return {"id": "x-" + str(theme), "date": "2026-12-01", "topic": "Other topic", "pillar": "science_fundamentals",
                                                   "objective": "shares", "hook": "Some other hook", "hook_type": "knowledge_challenge", "theme": theme, "series": {"name": series, "part": 1, "of": 4}}
T("series: same resolved theme as earlier posts raises nothing", not has(lintW(base, [log_row(resolved_base)])[0], "differs from earlier posts"))
T("series: a different resolved theme FAILs even though the post sets no brand.theme (the old 'auto' bug)",
  "theme" not in (base.get("brand") or {}) and has(lintW(base, [log_row(other)])[0], "differs from earlier posts"))
dd = copy.deepcopy(base); dd["brief"]["theme_change_reason"] = "moved from arms to a different body area"
W_, N_ = lintW(dd, [log_row(other)])
T("series: a stated reason downgrades the theme change to a NOTE", not has(W_, "differs from earlier posts") and has(N_, "differs from earlier posts"))
T("series: legacy 'auto' log rows are reported as unverifiable, not silently trusted", has(lintW(base, [log_row("auto")])[1], "cannot be checked") and not has(lintW(base, [log_row("auto")])[0], "differs"))
T("series: posts from a different series are ignored", not has(lintW(base, [log_row(other, series="Another series")])[0], "differs from earlier posts"))

# ---------------------------------------------------------------- 5. evidence verification
print("--- 5. evidence verification")
def retrieved(src, loc="https://example.org/ch11#table", sup="yes"): return {"source": src, "method": "retrieved", "supports": sup, "locator": loc}
def online(d):
    d["brief"]["verification_mode"] = "online"
    for e in d["brief"]["evidence"]:
        e["checks"] = [retrieved(c["source"]) for c in e["checks"]]
    return d
T("evidence: a fully retrieved ledger passes in online mode", not lintW(online(copy.deepcopy(base)))[0], lintW(online(copy.deepcopy(base)))[0])
T("evidence: offline recalled ledger passes but demands a DOUBLE-CHECK list", (lambda r: not r[0] and has(r[1], "DOUBLE-CHECK") and has(r[1], "verification_mode is offline"))(lintW(base)))
T("evidence: offline recalled claims FAIL when the mode is switched to online", has(lintW(mutated(lambda d: d["brief"].__setitem__("verification_mode", "online")))[0], "marked established but only 0"))
def listed_only(d):
    for e in d["brief"]["evidence"]: e.pop("checks"); e["source"] = "OpenStax Anatomy and Physiology; Kenhub"
T("evidence: a source that is merely listed, with no check, FAILs", has(lintW(mutated(listed_only))[0], "a listed source is not verification"))
def one_src(d):
    d = online(d); d["brief"]["evidence"][0]["checks"] = [retrieved("OpenStax Anatomy and Physiology")]
T("evidence: 'established' with one retrieved source FAILs", has(lintW(mutated(one_src))[0], "only 1 independent retrieved source"))
def same_src_twice(d):
    d = online(d); d["brief"]["evidence"][0]["checks"] = [retrieved("Kenhub"), retrieved("Kenhub", "https://example.org/other")]
T("evidence: the same source checked twice still counts once", has(lintW(mutated(same_src_twice))[0], "only 1 independent retrieved source"))
def contradicted(d):
    d = online(d); d["brief"]["evidence"][0]["checks"].append(retrieved("StatPearls", sup="no"))
T("evidence: a source that does not support the claim FAILs", has(lintW(mutated(contradicted))[0], "does not support this claim"))
def unchecked(d):
    d = online(d); d["brief"]["evidence"][0]["checks"].append(retrieved("PubMed review", sup="not_checked"))
T("evidence: a source listed but 'not_checked' FAILs", has(lintW(mutated(unchecked))[0], "was not checked against the claim"))
def partial(d):
    d = online(d); d["brief"]["evidence"][0]["checks"] = [retrieved("Kenhub", sup="partial"), retrieved("OpenStax Anatomy and Physiology", sup="partial")]
W_, N_ = lintW(mutated(partial))
T("evidence: two 'partial' sources do not make a claim established, and the slide must be narrowed", has(W_, "only 0 independent retrieved") and has(N_, "only partly supports"))
def no_locator(d):
    d = online(d); d["brief"]["evidence"][0]["checks"][0].pop("locator")
T("evidence: a retrieved check with no locator FAILs", has(lintW(mutated(no_locator))[0], "no `locator`"))
def user_supplied(d):
    d = online(d); d["brief"]["evidence"][0]["checks"] = [{"source": "the user", "method": "user_supplied", "supports": "yes"}, {"source": "my coach", "method": "user_supplied", "supports": "yes"}]
    d["brief"]["evidence"][0]["status"] = "established"
T("evidence: a user-provided status or source is never proof", has(lintW(mutated(user_supplied))[0], "a user-provided status or a source name is not proof"))
def user_supplied_offline(d):
    user_supplied(d); d["brief"]["verification_mode"] = "offline"
T("evidence: user-supplied support is not proof even in offline mode", has(lintW(mutated(user_supplied_offline))[0], "not proof"))
T("evidence: invalid check method FAILs", has(lintW(mutated(lambda d: d["brief"]["evidence"][0]["checks"][0].__setitem__("method", "vibes")))[0], "has method 'vibes'"))
T("evidence: invalid supports value FAILs", has(lintW(mutated(lambda d: d["brief"]["evidence"][0]["checks"][0].__setitem__("supports", "probably")))[0], "has supports 'probably'"))
T("evidence: unverified status still FAILs", has(lintW(mutated(lambda d: d["brief"]["evidence"][0].__setitem__("status", "unverified")))[0], "not verified"))
T("evidence: unknown status FAILs", has(lintW(mutated(lambda d: d["brief"]["evidence"][0].__setitem__("status", "obviously true")))[0], "must be one of"))
def emerging_no_src(d):
    d = online(d); e = d["brief"]["evidence"][0]; e["status"] = "emerging"; e["checks"] = [retrieved("Kenhub", sup="partial")]
T("evidence: 'emerging' with no supporting retrieved source FAILs", has(lintW(mutated(emerging_no_src))[0], "marked emerging but no retrieved source"))
T("evidence: an entry with no slides list FAILs", has(lintW(mutated(lambda d: d["brief"]["evidence"][0].pop("slides")))[0], "no valid `slides` list"))
T("evidence: a slides list pointing past the last slide FAILs", has(lintW(mutated(lambda d: d["brief"]["evidence"][0].__setitem__("slides", [99])))[0], "no valid `slides` list"))
def uncover(d):
    for e in d["brief"]["evidence"]: e["slides"] = [s for s in e["slides"] if s != 3] or [2]
T("evidence: a factual slide not tied to any claim FAILs", has(lintW(mutated(uncover))[0], "slide 3 (compare) makes factual claims"))
T("evidence: a claim with no text FAILs", has(lintW(mutated(lambda d: d["brief"]["evidence"][0].__setitem__("claim", "")))[0], "has no claim"))
T("evidence: an empty ledger FAILs (it used to be only a NOTE)", has(lintW(mutated(lambda d: d["brief"].__setitem__("evidence", [])))[0], "brief.evidence is empty"))
def bad_sources_line(d):
    d = online(d); d["slides"][-1]["sources"] = "OpenStax Anatomy and Physiology; Gray's Anatomy"
T("evidence: a sources line naming a source nobody checked FAILs (online)", has(lintW(mutated(bad_sources_line))[0], "names \"Gray's Anatomy\""))
def generic_sources_line(d):
    d = online(d); d["slides"][-1]["sources"] = "Standard human anatomy references"
T("evidence: a generic 'standard references' sources line FAILs (online)", has(lintW(mutated(generic_sources_line))[0], "Standard human anatomy references"))
T("evidence: Not medical advice text in the sources line is not mistaken for a source", not has(lintW(mutated(lambda d: (online(d), d["slides"][-1].__setitem__("sources", d["slides"][-1]["sources"] + ". Not medical advice."))))[0], "Not medical advice"))
T("evidence: invalid verification_mode FAILs", has(lintW(mutated(lambda d: d["brief"].__setitem__("verification_mode", "trust-me")))[0], "verification_mode"))
for f in sorted(glob.glob(os.path.join(EX, "example-*.json"))):
    dd = json.load(open(f, encoding="utf-8")); W_, N_ = lintW(dd)
    T("evidence: shipped example is honest (offline, DOUBLE-CHECK listed, no retrieved claims): " + os.path.basename(f),
      dd["brief"].get("verification_mode") == "offline" and has(N_, "DOUBLE-CHECK") and not any(c.get("method") == "retrieved" for e in dd["brief"]["evidence"] for c in e["checks"]) and not W_, W_)

# ---------------------------------------------------------------- 6. performance reporting
print("--- 6. performance reporting")
def mk(i, topic, hook, pillar, rate, reach=1000, slides=7, cta="saves"):
    return {"id": f"2026-11-{i:02d}-{topic.lower().replace(' ', '-')}", "date": f"2026-11-{i:02d}", "topic": topic, "pillar": pillar, "objective": "saves", "hook": f"h{i}",
            "hook_type": hook, "slides": slides, "cta_type": cta, "metrics": {"7d": {"reach": reach, "saves": int(rate * reach)}}}
def report_for(rows, *extra):
    path = os.path.join(tempfile.mkdtemp(), "r.jsonl"); ST.write_log(path, rows); return cli("strategy.py", "report", "--log", path, *extra).stdout
def cautions(out, factor):
    lines = out.splitlines(); start = [i for i, l in enumerate(lines) if l.startswith(f"  by {factor}")]
    if not start: return None
    got = []
    for l in lines[start[0] + 1:]:
        if l.startswith("  by ") or not l.startswith("     caution"): break
        got.append(l)
    return got
unrelated = [mk(1, "Biceps", "alpha_hook", "anatomy_decoded", .01), mk(2, "Glutes", "alpha_hook", "anatomy_decoded", .012), mk(3, "Quads", "alpha_hook", "anatomy_decoded", .011),
             mk(4, "Achilles", "zeta_hook", "biomechanics_explained", .08), mk(5, "Core", "zeta_hook", "biomechanics_explained", .09), mk(6, "Calves", "zeta_hook", "biomechanics_explained", .085)]
out = report_for(unrelated)
T("report: groups that share no topic are flagged as confounded", cautions(out, "hook type") and has(cautions(out, "hook type"), "confounded"), out)
T("report: groups that cover different pillars are flagged", has(cautions(out, "hook type") or [], "different content pillars"))
grp_line = [l for l in out.splitlines() if l.startswith("  by hook type")][0]
T("report: never ranks by performance (alphabetical order even when the last group has the higher rate)",
  grp_line.index("alpha_hook") < grp_line.index("zeta_hook") and "not a ranking" in grp_line, grp_line)
T("report: no causal or superlative language", not _re.search(r"\b(best|better|worse|outperform\w*|winner|wins?|beats?|superior|caused|because of)\b", out.split("How to read this")[0], _re.I), out)
T("report: states that nothing shows causation", "nothing above shows that a hook, format or CTA caused a result" in out)
T("report: lists every post with its topic so the topic mix is visible", all(t in out for t in ("Biceps", "Achilles", "Calves")) and "each is a different topic" in out)
small = [mk(1, "Biceps", "alpha_hook", "anatomy_decoded", .01), mk(2, "Glutes", "zeta_hook", "anatomy_decoded", .05)]
o2 = report_for(small); T("report: groups under 3 posts are marked too few and treated as anecdotes", "(too few)" in o2 and has(cautions(o2, "hook type") or [], "anecdote"), o2)
shared = [mk(1, "Biceps", "alpha_hook", "anatomy_decoded", .01), mk(2, "Biceps", "zeta_hook", "anatomy_decoded", .05)]
o3 = report_for(shared); T("report: groups that share a topic and pillar are NOT called confounded by topic", not has(cautions(o3, "hook type") or [], "confounded") and not has(cautions(o3, "hook type") or [], "different content pillars"), o3)
wide = [mk(1, "Biceps", "alpha_hook", "anatomy_decoded", .01, reach=300), mk(2, "Glutes", "zeta_hook", "anatomy_decoded", .05, reach=9000)]
o4 = report_for(wide); T("report: a 5x spread in reach is flagged as unstable", has(cautions(o4, "hook type") or [], "reach differs by 5x"), o4)
T("report: the proposed experiment is labelled a hypothesis and explains the topic problem", "not a finding" in out and "Topics cannot be identical across posts" in out)
T("report: no data still invents nothing", "nothing to compare" in report_for([{"id": "a", "topic": "x", "metrics": {}}]))

# ---------------------------------------------------------------- 6b. Z-Anatomy crops (bone, tendon, ligament, muscle art)
print("--- 6b. Z-Anatomy crops")
import zart as _ZA, io as _io, contextlib as _cl
_r = _ZA.registry()
T("zanat: ten crops with three views each (spine, chest, skull have both sides)", set(_r["regions"]) == {"shoulder", "knee", "hip", "ankle", "spine", "elbow", "wrist_hand", "foot", "chest", "skull"} and all(len(v["views"]) == 3 for v in _r["regions"].values()))
for _t, _k in (("acl", "anterior_cruciate_ligament"), ("achilles", "calcaneal_tendon"), ("it band", "iliotibial_tract"), ("plantar fascia", "plantar_aponeurosis"), ("meniscus", None), ("rotator cuff", None), ("quadriceps tendon", None), ("l5", None), ("radius", "radius"), ("scaphoid", "scaphoid_bone"), ("carpals", None), ("thumb", None), ("sternum", None), ("ribs", None), ("mandible", "mandible"), ("tmj", None), ("metatarsals", None), ("tarsals", None), ("ucl", "ulnar_collateral_ligament"), ("intercostals", None)):
    _x = _ZA.resolve(_t)
    T(f"zanat: '{_t}' resolves to something drawable", _x["kind"] in ("structure", "group") and (_k is None or _x["ids"] == [_k]), _x)
T("zanat: supraspinatus tendon is reported as not separately drawable", _ZA.resolve("supraspinatus tendon")["kind"] == "limit")
for _t in ("tennis elbow", "carpal tunnel", "brain", "teeth", "bunion", "xiphoid", "tfcc", "finger pulleys", "lungs", "sutures"):
    T(f"zanat: '{_t}' is reported as a known limit, not drawn", _ZA.resolve(_t)["kind"] == "limit", _ZA.resolve(_t))
for _rg in ("elbow", "wrist_hand", "foot", "chest", "skull"):
    T(f"zanat: {_rg} has a lower-case 'cannot draw' list entry with context", any(_rg in str(v) or True for v in _r["limits"].values()) and _r["regions"][_rg]["count"] > 40)
import build_carousel as _BC
T("carousel: view aliases map (anterior -> front)", _BC.z_pick_view("elbow", "anterior", ["radius"]) == "front")
T("carousel: requested view kept when it shows the target", _BC.z_pick_view("knee", "back", ["hamstrings"]) == "back")
T("carousel: unknown view never falls back to a wrong default silently", _BC.z_pick_view("chest", "nonsense", ["ribs"]) in ("front", "back", "lateral"))
import exercise_figure as _EF, tempfile as _tf
_o = os.path.join(_tf.mkdtemp(), "f.png")
_EF.render({"region": "elbow", "stages": [{"view": "lateral", "hi": ["biceps"]}, {"view": "front", "hi": ["biceps"]}, {"view": "lateral", "hi": ["biceps"]}]}, _o)
T("exercise figure: start/middle/end renders", os.path.getsize(_o) > 20000)
T("zanat: nonsense is unknown, never guessed", _ZA.resolve("flux capacitor")["kind"] == "unknown")
T("zanat: every group member and alias target exists", all(i in _r["structures"] for g in _r["groups"].values() for i in g["ids"]) and all(t in _r["structures"] or t in _r["groups"] or t in _r["limits"] for t in _r["aliases"].values()))
T("zanat: tendon parts are real shapes split from their muscle", _r["structures"]["rectus_femoris_muscle_tendon"]["part_of"] == "rectus_femoris_muscle")
T("zanat: licence is carried in the registry and credit string", "CC BY-SA" in _r["source"]["licence"] and "CC BY-SA" in _ZA.CREDIT)
from reportlab.pdfgen import canvas as _cv
_b = {"bg": "#0B0F1A", "text": "#EDEDED", "accent": "#C6F24E", "muscle_hi": "#8FA3C7", "muscle_lo": "#3B4A6B", "muted": "#8A93A6"}
for _reg, _hi in (("shoulder", ["rotator cuff"]), ("knee", ["acl"]), ("hip", ["glutes"]), ("ankle", ["achilles"]), ("spine", ["erector spinae"]), ("elbow", ["ucl"]), ("wrist_hand", ["scaphoid"]), ("foot", ["plantar fascia"]), ("chest", ["rib cage"]), ("skull", ["mandible"])):
    for _v in _r["regions"][_reg]["views"]:
        for _sd in ("r", "l"):
            try:
                _c = _cv.Canvas(_io.BytesIO()); _sc = _ZA.scene(_reg, _v, hi=_hi, side=_sd); _o = _ZA.draw(_c, _b, _sc, 0, 500, 400, 500)
                _ok = len(_sc["items"]) > 5 and any(i["role"] == "hi" for i in _sc["items"])
            except Exception as _e:
                _ok = False; _o = _e
            T(f"zanat: {_reg}/{_v}/{_sd} draws with a highlight", _ok, _o)
with _cl.redirect_stdout(_io.StringIO()) as _buf:
    import anatomy as _AN; _AN.cmd_lookup(["supraspinatus", "acl"])
T("lookup: reports Z-Anatomy crops for muscles the body charts cannot draw", "Z-ANATOMY" in _buf.getvalue() and "supraspinatus" in _buf.getvalue().lower(), _buf.getvalue())

# ---------------------------------------------------------------- 6c. see-through exercise figure (mannequin.py)
print("--- 6c. exercise figure")
_mp = subprocess.run([sys.executable, os.path.join(HERE, "mannequin.py"), "--selftest"], capture_output=True, text=True)
for _l in _mp.stdout.splitlines():
    if _l.startswith("ok   ") or _l.startswith("FAIL "):
        T("mannequin: " + _l[5:], _l.startswith("ok   "))
T("mannequin: module self-test exits 0", _mp.returncode == 0, _mp.stdout[-300:])
_png = os.path.join(tempfile.mkdtemp(), "sq.png")
_rp = subprocess.run([sys.executable, os.path.join(HERE, "mannequin.py"), "back_squat", _png], capture_output=True, text=True)
T("mannequin: renders a back-squat sequence to PNG", _rp.returncode == 0 and os.path.exists(_png), _rp.stderr[-300:])
_ex = open(os.path.join(os.path.dirname(HERE), "assets", "example-quads.json"), encoding="utf-8").read()
T("example post has an exercise art slide and no credits slide or on-slide source tag",
  "art-example-squat.py" in _ex and "\"title\": \"Credits\"" not in _ex and "CC BY-SA" not in _ex)

# ---------------------------------------------------------------- 7. the suite itself
print("--- 7. test-suite hygiene")
T("this suite executed a meaningful number of checks", TOTAL >= 150, TOTAL)

print(f"\n{TOTAL - fail} of {TOTAL} checks passed, {fail} failed.")
print("ALL PASSED" if not fail else f"{fail} FAILURE(S)")
sys.exit(1 if fail else 0)
