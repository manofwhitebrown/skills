#!/usr/bin/env python3
"""Check what the body figure can draw BEFORE writing a post.

  python scripts/anatomy.py lookup "rotator cuff" "serratus" brachialis   what is drawable, which atlas, what is not
  python scripts/anatomy.py list                                          every drawable part, group and joint
  python scripts/anatomy.py check content.json                            audit a content file (regions, label parts)
  python scripts/anatomy.py preview biceps "triceps" --theme volt --out /tmp/p.png   quick picture of the highlight
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import atlas as ATL  # noqa: E402
import zart as ZA  # noqa: E402


def z_lookup(t):
    """Report what the Z-Anatomy crops (bone, tendon, ligament, muscle art) can do for this term."""
    r = ZA.resolve(t)
    reg = ZA.registry()
    k = r["kind"]
    if k == "limit":
        i = r["info"]
        print(f"   Z-ANATOMY: CANNOT DRAW {i['name']} ({i['why']}); context you can draw: {', '.join(i['context']) or 'none'}")
        return False
    if k == "ambiguous":
        print("   Z-ANATOMY: ambiguous, did you mean:", ", ".join(r["ids"]))
        return False
    if k == "unknown":
        return False
    regs = {}
    for i in r["ids"]:
        for rg, views in reg["structures"][i]["regions"].items():
            regs.setdefault(rg, set()).update(views)
    where = "; ".join(f"{rg} ({'/'.join(sorted(v))})" for rg, v in regs.items())
    print(f"   Z-ANATOMY {k} -> {r['name']}: {len(r['ids'])} structure(s), drawable in crops: {where}")
    if r.get("note"):
        print(f"   note: {r['note']}")
    return True


def cmd_lookup(terms):
    for t in terms:
        res = ATL.resolve(t)
        sel = ATL.selection([t])
        print(f"\n== {t!r}")
        if res["kind"] == "unknown":
            if not z_lookup(t):
                print("   NOT RECOGNISED. Try another spelling, run `list`, or use an art slide.")
            continue
        if res["kind"] == "undrawable":
            i = res["info"]
            print(f"   CANNOT DRAW in the body charts: {i['name']} ({i['why']})")
            if not z_lookup(t):
                print(f"   Show instead (context): {', '.join(i['context']) or 'nothing suitable'}; explain it in text or build an `art` slide")
            continue
        if res["kind"] == "joint":
            print(f"   joint zone '{res['key']}': a soft glow placed from muscle landmarks (approximate; never call it exact)")
            continue
        print(f"   {res['kind']} -> {res.get('name')}  | atlas: {sel['atlas']} (coverage graves={sel['coverage']['graves']} omm={sel['coverage']['omm']})  | best view: {sel['view']}")
        for p in sel["parts"]:
            n = ATL.registry()["parts"][p["key"]]["name"]
            print(f"   - {p['key']:<34} {n}")
        for m in sel["missing"]:
            print(f"   - {m}: NOT drawable in the {sel['atlas']} atlas")
        for u in sel["undrawable"]:
            print(f"   ! also involved but cannot be drawn: {u['info']['name']} ({u['info']['why']})")
        for n in sel["notes"]:
            print(f"   note: {n}")
        z_lookup(t)


def cmd_zlist():
    r = ZA.registry()
    for rg, v in r["regions"].items():
        print(f"{rg}: views {', '.join(v['views'])}; sides {v['sides']}; {v['count']} structures")
    print("GROUPS:", ", ".join(sorted(r["groups"])))
    print("LIMITS (cannot be drawn):", ", ".join(sorted(r["limits"])))


def cmd_zpreview(region, view, hi, show, theme, out, side):
    import importlib.util
    from reportlab.pdfgen import canvas
    spec = importlib.util.spec_from_file_location("bc", os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_carousel.py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    br = m.load_brand({"brand": {"theme": theme}})
    W, H = 900, 1000
    pdf = out.rsplit(".", 1)[0] + ".pdf"
    c = canvas.Canvas(pdf, pagesize=(W, H)); c.setFillColor(m.HexColor(br["bg"])); c.rect(0, 0, W, H, stroke=0, fill=1)
    sc = ZA.scene(region, view, show=show, hi=hi, side=side)
    ZA.draw(c, br, sc, 30, H - 30, W - 60, H - 90)
    c.setFillColor(m.HexColor(br["muted"])); c.setFont("Helvetica", 9); c.drawString(30, 18, ZA.CREDIT)
    c.save()
    try:
        import pypdfium2 as pdfium
        pdfium.PdfDocument(pdf)[0].render(scale=1.5).to_pil().save(out); print("preview:", out)
    except Exception as e:  # noqa
        print("preview PDF:", pdf, "(PNG export unavailable:", e, ")")


def cmd_list():
    r = ATL.registry()
    print("GROUPS:", ", ".join(sorted(r["groups"])))
    print("\nPARTS:")
    for k, p in r["parts"].items():
        a = [n for n in ("graves", "omm") if any(p[n].values())]
        print(f"  {k:<34} {p['name']:<52} [{'+'.join(a) or 'via group'}]")
    print("\nJOINT ZONES:", ", ".join(r["joints"]))
    print("\nCANNOT BE DRAWN (use art slides / text):", ", ".join(sorted(r["undrawable"])))


def collect_terms(d):
    """Every body-part term a content JSON asks the figure to draw: [(term, where)]."""
    terms = []
    def add(r, where):
        for t in ([r] if isinstance(r, str) else (r or [])):
            terms.append((t, where))
    add(d.get("region") or d.get("regions"), "post")
    for i, s in enumerate(d.get("slides", []), 1):
        add(s.get("region"), f"slide {i}")
        for lb in s.get("labels", []) or []:
            if lb.get("part"):
                add(lb["part"], f"slide {i} label")
    return terms


def z_nonmuscle(term):
    """True when the Z-Anatomy registry knows the term and every structure behind it is a ligament, bone, tendon,
    cartilage, capsule or fascia. Deep MUSCLES stay under the body-atlas rule (never claimed as lit), crop or not."""
    r = ZA.resolve(term)
    ids = (r.get("ids") or []) if r.get("kind") in ("structure", "group") else []
    return bool(ids) and all((ZA.resolve(i).get("cat") or "muscle") != "muscle" for i in ids)


def z_figure_plan(d, terms=None):
    """The Z-Anatomy crop plan the builder will use for this post, or None. Mirrors build_carousel.plan_figure: a crop is
    used when figure is zanat / figure_style is 3d or both, or when the whole-body atlas cannot draw every term and one
    crop can. Bones, tendons and ligaments (ACL, menisci ...) are only drawable this way."""
    names = [t for t, _ in (terms if terms is not None else collect_terms(d))]
    if not names:
        return None
    import importlib.util
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location("bc", os.path.join(here, "build_carousel.py"))
    bc = importlib.util.module_from_spec(spec); spec.loader.exec_module(bc)
    crop = d.get("crop") or {}
    zp = bc.z_plan(names, crop.get("region"), crop.get("view"))
    want = (d.get("figure") or "auto").lower()
    if (d.get("figure_style") or "2d").lower() in ("3d", "both") and want == "auto":
        want = "prefer3d"
    if zp and (want in ("zanat", "prefer3d") or bc._body_atlas_fails(names)):
        return zp
    return None


def cmd_check(path):
    d = json.load(open(path, encoding="utf-8"))
    terms = collect_terms(d)
    bad = 0
    zp = z_figure_plan(d, terms)
    if zp:   # ligaments, bones, tendons and menisci are drawn from the Z-Anatomy crop; muscles are still judged below
        zt = [t for t, _ in terms if z_nonmuscle(t)]
        terms = [(t, w) for t, w in terms if t not in zt]
        if zt:
            print(f"Z-Anatomy {zp['region']} crop ({zp['view']} view) draws: {', '.join(sorted(set(zt)))}")
    for t, where in terms:
        res = ATL.resolve(t)
        if res["kind"] in ("unknown", "undrawable"):
            bad += 1
            print(f"PROBLEM  {where}: {t!r} -> {res['kind']}" + (f" ({res['info']['why']})" if res["kind"] == "undrawable" else ""))
    if terms:
        sel = ATL.selection([t for t, _ in terms], atl=(d.get("figure") if d.get("figure") in ("graves", "omm") else None))
        print(f"atlas that will be used: {sel['atlas']} (graves covers {sel['coverage']['graves']} parts, omm covers {sel['coverage']['omm']})")
        for m in sel["missing"]:
            bad += 1; print(f"PROBLEM  {m} is not drawable in {sel['atlas']}")
    print("OK" if not bad else f"{bad} problem(s) to fix")
    return 1 if bad else 0


def cmd_preview(terms, theme, out, view):
    import importlib.util
    from reportlab.pdfgen import canvas
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location("bc", os.path.join(here, "build_carousel.py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    br = m.load_brand({"brand": {"theme": theme}})
    sel = ATL.selection(terms, view=view)
    W, H = 1100, 1000
    pdf = out.rsplit(".", 1)[0] + ".pdf"
    c = canvas.Canvas(pdf, pagesize=(W, H))
    c.setFillColor(m.HexColor(br["bg"])); c.rect(0, 0, W, H, stroke=0, fill=1)
    ox = 20
    for v in ("front", "back"):
        w, _ = ATL.figure(c, br, dict(sel, view=v), v, ox, 30, 940, H)
        ox += w + 30
    c.save()
    try:
        import pypdfium2 as pdfium
        pdfium.PdfDocument(pdf)[0].render(scale=1).to_pil().save(out)
        print("preview:", out)
    except Exception as e:  # noqa
        print("preview PDF:", pdf, "(PNG export unavailable:", e, ")")
    print("atlas:", sel["atlas"], "| lit parts:", ", ".join(p["key"] for p in sel["parts"]) or "none")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("lookup"); a.add_argument("terms", nargs="+")
    sub.add_parser("list")
    b = sub.add_parser("check"); b.add_argument("content")
    c = sub.add_parser("preview"); c.add_argument("terms", nargs="+"); c.add_argument("--theme", default="volt"); c.add_argument("--out", default="preview.png"); c.add_argument("--view", default=None)
    sub.add_parser("zlist")
    z = sub.add_parser("zpreview"); z.add_argument("region"); z.add_argument("view"); z.add_argument("--hi", nargs="*", default=[]); z.add_argument("--show", nargs="*", default=[])
    z.add_argument("--theme", default="volt"); z.add_argument("--out", default="zpreview.png"); z.add_argument("--side", default="r")
    n = ap.parse_args()
    if n.cmd == "zlist": cmd_zlist(); return
    if n.cmd == "zpreview": cmd_zpreview(n.region, n.view, n.hi, n.show, n.theme, n.out, n.side); return
    if n.cmd == "lookup": cmd_lookup(n.terms)
    elif n.cmd == "list": cmd_list()
    elif n.cmd == "check": sys.exit(cmd_check(n.content))
    else: cmd_preview(n.terms, n.theme, n.out, n.view)


if __name__ == "__main__":
    main()
