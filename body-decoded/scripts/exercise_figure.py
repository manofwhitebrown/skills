#!/usr/bin/env python3
"""Start / middle / end exercise figure, one polished layout for every post.

    python scripts/exercise_figure.py spec.json out.png [--theme volt]

spec.json: {"title": "Biceps curl", "region": "elbow", "side": "r",
            "stages": [{"label": "Start", "note": "arm straight", "view": "lateral", "hi": ["biceps"], "show": []},
                       {"label": "Middle", ...}, {"label": "End", ...}]}
Each stage is one Z-Anatomy crop (view + highlighted structures), so the target is lit the same way in all three.
In code: figure(c, br, x, y_top, w, h, spec). Art: Z-Anatomy / BodyParts3D, CC BY-SA 4.0 (zart.CREDIT).
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zart as Z
from reportlab.lib.colors import HexColor

DEFAULT_LABELS = ("Start", "Middle", "End")


def figure(c, br, x, y_top, w, h, spec):
    stages = spec["stages"][:3]
    if len(stages) < 2:
        raise ValueError("an exercise figure needs at least 2 stages")
    n, gap, head, foot = len(stages), 18, 46 if spec.get("title") else 0, 52
    pw = (w - gap * (n - 1)) / n
    if head:
        c.setFillColor(HexColor(br["text"])); c.setFont("Helvetica-Bold", 22); c.drawString(x, y_top - 30, spec["title"])
    for i, st in enumerate(stages):
        px = x + i * (pw + gap)
        c.setFillColor(HexColor(br["card"] if "card" in br else br["bg"])); c.roundRect(px, y_top - h, pw, h - head, 14, stroke=0, fill=1)
        sc = Z.scene(spec["region"], st.get("view", "lateral"), show=st.get("show", ()), hi=st.get("hi", spec.get("hi", ())),
                     side=spec.get("side", "r"), muscles=st.get("muscles", "ghost"))
        Z.draw(c, br, sc, px + 8, y_top - head - 8, pw - 16, h - head - foot - 16)
        c.setFillColor(HexColor(br["accent"])); c.circle(px + 22, y_top - h + foot - 14, 11, stroke=0, fill=1)
        c.setFillColor(HexColor(br["bg"])); c.setFont("Helvetica-Bold", 12); c.drawCentredString(px + 22, y_top - h + foot - 18, str(i + 1))
        c.setFillColor(HexColor(br["text"])); c.setFont("Helvetica-Bold", 15)
        c.drawString(px + 40, y_top - h + foot - 19, st.get("label", DEFAULT_LABELS[min(i, 2)]))
        if st.get("note"):
            c.setFillColor(HexColor(br["muted"])); c.setFont("Helvetica", 11); c.drawString(px + 14, y_top - h + 12, st["note"][:int(pw / 5.6)])
        if i < n - 1:
            ax = px + pw + gap / 2; ay = y_top - head - (h - head) / 2
            c.setStrokeColor(HexColor(br["accent"])); c.setLineWidth(2.5); c.line(ax - 5, ay, ax + 5, ay)
            c.line(ax + 1, ay + 5, ax + 5, ay); c.line(ax + 1, ay - 5, ax + 5, ay)
    c.setFillColor(HexColor(br["muted"])); c.setFont("Helvetica", 8); c.drawString(x, y_top - h - 12, Z.CREDIT[:150])


def render(spec, out, theme="volt", W=1500, H=620):
    import importlib.util
    here = os.path.dirname(os.path.abspath(__file__))
    sp = importlib.util.spec_from_file_location("bc", os.path.join(here, "build_carousel.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    br = m.load_brand({"brand": {"theme": theme}})
    from reportlab.pdfgen import canvas
    pdf = out.rsplit(".", 1)[0] + ".pdf"
    c = canvas.Canvas(pdf, pagesize=(W, H)); c.setFillColor(HexColor(br["bg"])); c.rect(0, 0, W, H, stroke=0, fill=1)
    figure(c, br, 24, H - 20, W - 48, H - 50, spec); c.save()
    import pypdfium2 as pdfium
    pdfium.PdfDocument(pdf)[0].render(scale=1).to_pil().save(out)
    if out.lower().endswith(".png"):
        os.remove(pdf)


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    theme = sys.argv[sys.argv.index("--theme") + 1] if "--theme" in sys.argv else "volt"
    if theme in a: a.remove(theme)
    render(json.load(open(a[0])), a[1], theme)
