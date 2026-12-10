"""Example bespoke diagram: elbow flexion arc. Claude writes a file like this per post when a slide needs a
custom diagram. Required: draw(c, br, x, top, w, h, H). `top` is measured from the top of the slide;
H is a dict of helpers (fit, tracked, rrect, Y, arrow, mix, ...). Use br["accent"], br["text"], br["muscle_hi"]."""
import math
from reportlab.lib.colors import HexColor


def draw(c, br, x, top, w, h, H):
    Y = H["Y"]
    cx, cy = x + w * 0.36, top + h * 0.44                 # elbow pivot
    L = h * 0.34                                          # forearm length
    c.setLineCap(1)
    c.setStrokeColor(HexColor(br["muscle_hi"])); c.setLineWidth(46)
    c.line(cx, Y(cy - h * 0.30), cx, Y(cy))              # upper arm
    # ghost forearm (start) and bright forearm (end)
    for ang, col, al in ((0, br["muscle_lo"], 1), (140, br["accent"], 1)):
        a = math.radians(ang)
        ex, ey = cx + L * math.sin(a), cy + L * math.cos(a)
        c.setStrokeColor(HexColor(col)); c.setLineWidth(40); c.line(cx, Y(cy), ex, Y(ey))
    # dashed path of the hand
    c.setStrokeColor(HexColor(br["text"])); c.setLineWidth(4)
    pts = [(cx + (L + 46) * math.sin(math.radians(t)), cy + (L + 46) * math.cos(math.radians(t))) for t in range(0, 141, 4)]
    for j in range(0, len(pts) - 1, 2):
        c.line(pts[j][0], Y(pts[j][1]), pts[j + 1][0], Y(pts[j + 1][1]))
    c.setFillColor(HexColor(br["bg"])); c.setStrokeColor(HexColor(br["text"])); c.setLineWidth(5)
    c.circle(cx, Y(cy), 22, stroke=1, fill=1)
    ex = cx + L * math.sin(math.radians(140))
    H["fit"](c, "Start: arm straight", x, cy + L * 0.75, cx - 50 - x, 90, H["MED"], 30, 22, br["muted"], align="right")
    H["fit"](c, "End: fully curled", ex + 60, cy - L * 0.77 - 30, x + w - ex - 60, 90, H["B"], 34, 24, br["accent"])
    H["fit"](c, "Elbow flexion: your biceps shortens to pull the forearm up.", x + 8, top + h - 90, w - 16, 90,
             H["MED"], 30, 22, br["text"], lead=1.3)
