#!/usr/bin/env python3
"""Export QA for a built carousel folder.

  python scripts/qa_export.py <out_dir> --content content.json [--sheet]

Checks: PNG count = slide count, every PNG is 1080x1350 RGB with no transparency, caption length and hashtag count, art credit
present when an atlas figure was used, no empty slides, and alt text that is actually useful (not just present):
  - one `Slide N:` line per slide, in order, none blank, none a placeholder, none that only repeats the on-slide title, no duplicates;
  - every map, spotlight, art and compare slide has hand-written `alt` in the content JSON, and alt-text.txt carries exactly that text;
  - the alt names what the slide shows (region or labels for map/spotlight, both items for compare, the diagram subject for art);
  - alt never says an undrawable structure is highlighted, and a knowledge-challenge cover does not give the answer away.
--sheet also writes contact-sheet.png (all slides side by side, for judging visual coherence at a glance) and
cover-grid-preview.png (cover cropped to a centred 3:4 area, a rough stand-in for the profile-grid crop; check the real app).
Exit code 1 if any FAIL.
"""
import argparse, glob, json, os, re, sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rules import ALT_REQUIRED_TYPES, PLACEHOLDER_ALT, alt_problem, hand_alt  # noqa: E402

CAPTION_LIMIT = 2200      # Instagram caption character limit
SIZE = (1080, 1350)


STOP = {"with", "that", "this", "from", "into", "over", "under", "their", "there", "which", "about", "slide", "diagram", "image",
        "front", "back", "view", "zoomed", "schematic", "simplified", "body", "labelling", "labelled", "highlighted", "shows", "showing"}


def toks(text, minlen=4):
    return {w for w in re.findall(r"[a-z]+", str(text or "").lower().replace("_", " ")) if len(w) >= minlen and w not in STOP}


def region_terms(data, sl):
    r = sl.get("region") or data.get("region") or data.get("regions") or []
    return [r] if isinstance(r, str) else list(r)


def region_words(term):
    """Words that may legitimately name a region in alt text: the term itself, its canonical name and its part names
    (so 'quads' accepts 'quadriceps' and 'glutes' accepts 'gluteus maximus')."""
    words = toks(term, 3)
    try:
        import atlas as ATL
        res = ATL.resolve(term)
        words |= toks(res.get("name"), 3)
        for pk in res.get("parts") or []:
            words |= toks(pk, 4)
            words |= toks(ATL.registry()["parts"][pk].get("name"), 4)
    except Exception:  # noqa
        pass
    try:
        import zart as ZA
        zr = ZA.resolve(term)
        if zr.get("kind") in ("structure", "group"):
            words |= toks(zr.get("name"), 3)
    except Exception:  # noqa
        pass
    return words


def undrawable_names():
    try:
        import atlas as ATL
        out = []
        for k, info in ATL.registry().get("undrawable", {}).items():
            out += [info.get("name", k).lower(), k.replace("_", " ").lower()]
        return sorted(set(out))
    except Exception:  # noqa
        return []


def check_alt(data, lines, fails, notes):
    """Alt-text QA beyond 'a line exists'. `lines` are the non-empty lines of alt-text.txt."""
    slides = data.get("slides", [])
    n = len(slides)
    parsed = []
    for k, l in enumerate(lines, 1):
        m = re.match(r"^Slide (\d+):\s*(.*)$", l)
        if not m:
            fails.append(f"alt-text.txt line {k} is not in the form 'Slide N: text': {l[:50]!r}")
            parsed.append((None, l))
        else:
            parsed.append((int(m.group(1)), m.group(2).strip()))
    if [p[0] for p in parsed] != list(range(1, len(parsed) + 1)):
        fails.append("alt-text.txt slide numbers are not 1..N in order")
    bodies = {}
    ud = undrawable_names()
    try:  # a Z-Anatomy crop can draw ligaments, bones and tendons the whole-body atlas cannot
        import anatomy as AN, zart as ZA
        if AN.z_figure_plan(data):
            ud = [n for n in ud if n not in ("bones", "ligaments") and not AN.z_nonmuscle(n)]
    except Exception:  # noqa
        pass
    for i, sl in enumerate(slides, 1):
        if i > len(parsed):
            break
        body = parsed[i - 1][1]
        t = sl.get("type")
        # 1. the hand-written alt rule, enforced on the content, not just on the export
        prob = alt_problem(sl)
        if prob:
            fails.append(f"slide {i} ({t}) {prob}")
        # 2. the export must carry exactly the hand-written text
        ha = hand_alt(sl)
        if ha and body != ha:
            fails.append(f"slide {i}: alt-text.txt differs from the slide's `alt`; rebuild so the export carries what you wrote")
        # 3. substance
        need = 30 if t in ALT_REQUIRED_TYPES else 12
        if len(body) < need:
            fails.append(f"slide {i} alt text too thin ({len(body)} characters, need {need}+): {body[:60]!r}")
        if PLACEHOLDER_ALT.match(body):
            fails.append(f"slide {i} alt text is a placeholder: {body[:40]!r}")
        shown = re.sub(r"\W+", " ", str(sl.get("title") or sl.get("hook") or sl.get("text") or "")).strip().lower()
        if shown and re.sub(r"\W+", " ", body).strip().lower() == shown:
            fails.append(f"slide {i} alt text only repeats the on-slide title; describe what the picture shows")
        if len(body) > 100:
            notes.append(f"slide {i} alt text is over 100 characters; put the key info first in case the app trims it")
        if re.match(r"^(image|picture|photo|graphic) of\b", body, re.I):
            notes.append(f"slide {i} alt text starts with 'image of'; screen readers already say it is an image")
        bodies.setdefault(body.lower(), []).append(i)
        # 4. does it name what the slide shows?
        a = toks(body, 3)
        if t in ("map", "spotlight"):
            want = set()
            for r in region_terms(data, sl):
                want |= region_words(r)
            if t == "spotlight":
                for lb in sl.get("labels", []) or []:
                    want |= toks(lb.get("label"), 4) | toks(lb.get("part"), 4)
            if want and not (a & want):
                fails.append(f"slide {i} ({t}) alt does not name what is shown; expected one of: {', '.join(sorted(want)[:6])}")
        elif t == "compare":
            for side in ("a", "b"):
                w = toks(sl.get(side), 4)
                if w and not (a & w):
                    fails.append(f"slide {i} (compare) alt does not mention {sl.get(side)!r}")
        elif t == "art":
            w = toks(sl.get("title"), 4) | toks(sl.get("body"), 5)
            if w and not (a & w):
                fails.append(f"slide {i} (art) alt shares no subject word with the slide title or body; say what the diagram shows")
        # 5. never claim an undrawable structure is lit
        for sent in re.split(r"[.;]", body):
            sl_ = sent.lower()
            if re.search(r"highlight|\blit\b|glow|lights? up|illuminat", sl_) and not re.search(r"\bnot\b|cannot|can't|isn't|aren't|without|unlit|only", sl_):
                for name in ud:
                    if re.search(rf"\b{re.escape(name)}\b", sl_):
                        fails.append(f"slide {i} alt says {name} is highlighted, but the figure cannot draw it")
                        break
    for body, idxs in bodies.items():
        if len(idxs) > 1:
            fails.append(f"slides {idxs} have identical alt text")
    # knowledge-challenge cover must not reveal the answer
    if (data.get("brief") or {}).get("hook_type") == "knowledge_challenge" and slides and slides[0].get("type") == "cover":
        cover = slides[0]
        secret = toks(data.get("topic"), 4)
        for r in region_terms(data, cover):
            secret |= toks(r, 4)
        if not cover.get("title"):
            fails.append("knowledge-challenge cover has no `title` override, so the big title defaults to the topic and gives the answer away")
        elif secret & toks(cover.get("title"), 4):
            fails.append("knowledge-challenge cover title reveals the answer")
        if len(parsed) >= 1 and secret & toks(parsed[0][1], 4):
            fails.append("knowledge-challenge cover alt text reveals the answer")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--content", required=True)
    ap.add_argument("--sheet", action="store_true")
    a = ap.parse_args()
    data = json.load(open(a.content, encoding="utf-8"))
    n = len(data.get("slides", []))
    fails, notes = [], []

    pngs = sorted(glob.glob(os.path.join(a.out, "slides", "slide-*.png")))
    if len(pngs) != n:
        fails.append(f"{len(pngs)} PNGs for {n} slides")
    ims = []
    for p in pngs:
        im = Image.open(p)
        ims.append(im.convert("RGB"))
        if im.size != SIZE:
            fails.append(f"{os.path.basename(p)} is {im.size[0]}x{im.size[1]}, expected {SIZE[0]}x{SIZE[1]}")
        if im.mode in ("RGBA", "LA", "P") and im.mode != "P":
            ext = im.getchannel("A").getextrema()
            if ext[0] < 255:
                fails.append(f"{os.path.basename(p)} has transparency")
            else:
                notes.append(f"{os.path.basename(p)} is {im.mode}; flatten to RGB before upload")
        small = ims[-1].resize((54, 68))
        if len(small.getcolors(maxcolors=100000) or []) < 6:
            fails.append(f"{os.path.basename(p)} looks blank")

    alt_p = os.path.join(a.out, "alt-text.txt")
    if os.path.exists(alt_p):
        alts = [l for l in open(alt_p, encoding="utf-8").read().splitlines() if l.strip()]
        if len(alts) != n:
            fails.append(f"alt-text.txt has {len(alts)} lines for {n} slides")
        check_alt(data, alts, fails, notes)
    else:
        fails.append("alt-text.txt missing")

    cap_p = os.path.join(a.out, "caption.txt")
    if os.path.exists(cap_p):
        cap = open(cap_p, encoding="utf-8").read()
        if len(cap) > CAPTION_LIMIT:
            fails.append(f"caption is {len(cap)} characters (limit {CAPTION_LIMIT})")
        tags = re.findall(r"#\w+", cap)
        if len(tags) > 5:
            fails.append(f"{len(tags)} hashtags; house rule is 3-5")
        if len(tags) < 3 and data.get("hashtags"):
            notes.append("fewer than 3 hashtags")
        first = cap.strip().splitlines()[0] if cap.strip() else ""
        if len(first) > 125:
            notes.append("caption first line is long; only the first lines show before 'more'")
        if (data.get("region") or data.get("regions")) and data.get("figure") != "classic" and "Anatomy art:" not in cap:
            fails.append("art credit line missing from caption (CC BY 4.0 attribution)")
        if re.search(r"--- Story sticker idea ---", cap):
            notes.append("caption.txt contains a Story idea block; do not paste that part into the post caption")
    else:
        fails.append("caption.txt missing")

    if a.sheet and ims:
        tw, th, gap, per = 270, 338, 14, 5
        rows = (len(ims) + per - 1) // per
        sheet = Image.new("RGB", (per * (tw + gap) + gap, rows * (th + gap) + gap), (24, 24, 28))
        for i, im in enumerate(ims):
            sheet.paste(im.resize((tw, th)), (gap + (i % per) * (tw + gap), gap + (i // per) * (th + gap)))
        sheet.save(os.path.join(a.out, "contact-sheet.png"))
        cw = int(1350 * 3 / 4)
        left = (1080 - cw) // 2
        ims[0].crop((left, 0, left + cw, 1350)).save(os.path.join(a.out, "cover-grid-preview.png"))
        print("wrote contact-sheet.png and cover-grid-preview.png")

    for f in fails:
        print("FAIL:", f)
    for x in notes:
        print("NOTE:", x)
    print("EXPORT QA PASSED" if not fails else f"EXPORT QA: {len(fails)} FAIL")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
