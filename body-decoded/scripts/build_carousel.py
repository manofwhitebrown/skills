#!/usr/bin/env python3
"""Build an Instagram carousel (PDF + PNG slides + caption.txt) from a content JSON.

Usage:
    python build_carousel.py content.json [--out OUTDIR]

Slide size is 1080x1350 (Instagram 4:5 portrait). See SKILL.md for the JSON schema.
Only needs reportlab (and pdftoppm or pypdfium2 for the PNG export).
"""
import argparse, json, math, os, shutil, subprocess, sys, zipfile
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, Color
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

W, H, M = 1080, 1350, 84
HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
WARN = []

# ---------------------------------------------------------------- brand / theme
BASE_THEME = {
    "series": "BODY DECODED", "handle": "", "theme": "volt",
    "bg": "#070B14", "card": "#0F1624", "line": "#22304A", "text": "#F2F5FA", "muted": "#8FA0B8",
    "danger": "#F0707C", "accent": "#BADF6B", "grid": "#FFFFFF",
    "muscle_hi": "#6F809C", "muscle_lo": "#323F57", "body": "#121A29", "body_line": "#2A3856",
}
THEMES = {
    # dark themes
    "volt": {},                                                    # electric lime on midnight navy
    "ember": {"accent": "#F28A5C", "bg": "#0C0A0A", "card": "#171212", "line": "#2E2222", "muted": "#A89B96",
              "muscle_hi": "#7C6A64", "muscle_lo": "#3D3330", "body": "#161111", "body_line": "#352A28"},
    "ice": {"accent": "#7CCFE6", "bg": "#060D14", "card": "#0D1A26", "line": "#1B3247", "muted": "#8DA6BC",
            "muscle_hi": "#6485A6", "muscle_lo": "#2C4260", "body": "#0F1B2A", "body_line": "#25405E"},
    "mint": {"accent": "#7FD9B6", "bg": "#06130F", "card": "#0D211B", "line": "#1D3D33", "muted": "#8DB5A8",
             "muscle_hi": "#5E8B7D", "muscle_lo": "#2C4A41", "body": "#0C1D18", "body_line": "#24473C"},
    "sunset": {"accent": "#F290AA", "bg": "#140B1F", "card": "#1E1330", "line": "#35214F", "text": "#FBF3FF",
               "muted": "#B9A4CF", "muscle_hi": "#8F73AC", "muscle_lo": "#4A3562", "body": "#1A1028",
               "body_line": "#3A2656", "danger": "#F2A06A"},
    "gold": {"accent": "#E3BF70", "bg": "#0E0C08", "card": "#1A160E", "line": "#35301F", "text": "#FAF5E8",
             "muted": "#B5AA92", "muscle_hi": "#8A7C60", "muscle_lo": "#47402F", "body": "#17130C",
             "body_line": "#3D3626"},
    # light theme: editorial anatomy-plate look
    "paper": {"accent": "#C23F1C", "bg": "#F4F1EA", "card": "#FFFFFF", "line": "#DDD6C8", "text": "#17181C",
              "muted": "#656975", "grid": "#000000", "danger": "#C62F3D", "muscle_hi": "#D4C6B3",
              "muscle_lo": "#A89883", "body": "#E9E3D6", "body_line": "#CFC7B6"},
}
LOWER = ("quad", "rectus", "vastus", "adductor", "hip", "knee", "glute", "hamstring", "biceps_femoris", "semi",
         "calves", "gastroc", "soleus", "tibialis", "ankle")
UPPERR = ("biceps", "triceps", "delt", "chest", "forearm", "shoulder", "neck", "serratus", "elbow")


from theme_resolve import auto_theme, resolve_theme, THEME_NAMES  # noqa: E402  (shared with strategy.py)
from rules import ALT_REQUIRED_TYPES, hand_alt, alt_problem  # noqa: E402


DEFAULT_BRAND = dict(BASE_THEME)
THEME = {}


def load_brand(data):
    b = dict(BASE_THEME)
    p = os.path.join(SKILL, "assets", "brand.json")
    user = {}
    if os.path.exists(p):
        user.update({k: v for k, v in json.load(open(p, encoding="utf-8")).items() if v not in (None, "")})
    user.update({k: v for k, v in (data.get("brand") or {}).items() if v not in (None, "")})
    name, problem = resolve_theme(data)
    if problem:
        WARN.append(problem)
    b.update(THEMES[name])
    b.update(user)
    b["theme"] = name          # always the resolved theme, never "auto"
    THEME.clear(); THEME.update(b)
    check_contrast(b)
    return b


def _lum(hx):
    col = HexColor(hx)
    f = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(col.red) + 0.7152 * f(col.green) + 0.0722 * f(col.blue)


def contrast(a, b):
    la, lb = _lum(a), _lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def check_contrast(b):
    for fg, bgk, need in (("text", "bg", 7), ("muted", "bg", 4.5), ("muted", "card", 4.5), ("accent", "bg", 4.5),
                          ("bg", "accent", 4.5), ("danger", "bg", 3.5)):
        r = contrast(b[fg], b[bgk])
        if r < need:
            WARN.append(f"low contrast {fg} on {bgk}: {r:.1f}:1 (want {need}+) in theme {b.get('theme')}")


def mix(h1, h2, t):
    a, c2 = HexColor(h1), HexColor(h2)
    return Color(a.red + (c2.red - a.red) * t, a.green + (c2.green - a.green) * t, a.blue + (c2.blue - a.blue) * t)


def mixhex(h1, h2, t):
    m = mix(h1, h2, t)
    return "#%02X%02X%02X" % (round(m.red * 255), round(m.green * 255), round(m.blue * 255))


def register_fonts():
    d = os.path.join(SKILL, "assets", "fonts")
    for key, f in (("R", "Poppins-Regular.ttf"), ("M", "Poppins-Medium.ttf"), ("B", "Poppins-Bold.ttf")):
        pdfmetrics.registerFont(TTFont("P-" + key, os.path.join(d, f)))


R, MED, B = "P-R", "P-M", "P-B"
SUBS = {"\u2192": "to", "\u2013": "-", "\u2265": ">=", "\u2264": "<=", "\u00d7": "x", "\u2192": "to", "\u2713": "", "\u2022": "-"}


def clean(t):
    t = str(t or "")
    face = pdfmetrics.getFont(R).face
    out = []
    for ch in t:
        if ch in "\n " or ord(ch) in face.charToGlyph:
            out.append(ch)
        elif ch in SUBS:
            out.append(SUBS[ch])
        else:
            WARN.append(f"character {ch!r} not in font, dropped")
    return "".join(out).strip()


# ---------------------------------------------------------------- text helpers
def Y(top):
    return H - top


def fit(c, text, x, top, w, max_h, font, size, min_size, color, lead=1.28, align="left", draw=True):
    """Draw wrapped text, shrinking the font until it fits. Returns (height_used, size)."""
    text = clean(text)
    if not text:
        return 0, size
    s = size
    while True:
        lines = simpleSplit(text, font, s, w)
        words_ok = max(pdfmetrics.stringWidth(wd, font, s) for wd in text.split()) <= w
        h = len(lines) * s * lead
        if (h <= max_h and words_ok) or s <= min_size:
            break
        s -= 2
    if (h > max_h + 1 or not words_ok) and draw:
        WARN.append(f"text overflow ({h:.0f}>{max_h:.0f}px) at size {s}: {text[:50]!r}")
    if not draw:
        return h, s
    c.setFillColor(HexColor(color))
    c.setFont(font, s)
    for i, ln in enumerate(lines):
        yy = Y(top + s * 0.86 + i * s * lead)
        if align == "center":
            c.drawCentredString(x + w / 2, yy, ln)
        elif align == "right":
            c.drawRightString(x + w, yy, ln)
        else:
            c.drawString(x, yy, ln)
    return h, s


def tracked(c, text, x, top, font, size, color, space=3, align="left"):
    c.setFillColor(HexColor(color))
    c.setFont(font, size)
    text = clean(text).upper()
    width = pdfmetrics.stringWidth(text, font, size) + space * (len(text) - 1)
    if align == "right":
        x = x - width
    t = c.beginText(x, Y(top + size * 0.86))
    t.setFont(font, size)
    t.setCharSpace(space)
    t.textLine(text)
    t.setCharSpace(0)
    c.drawText(t)
    return width


def rrect(c, x, top, w, h, r, fill=None, stroke=None, lw=2):
    if fill and fill == THEME.get("card") and not stroke:
        stroke, lw = THEME["line"], 1.6
    c.saveState()
    if fill:
        c.setFillColor(HexColor(fill))
    if stroke:
        c.setStrokeColor(HexColor(stroke))
        c.setLineWidth(lw)
    c.roundRect(x, Y(top + h), w, h, r, stroke=1 if stroke else 0, fill=1 if fill else 0)
    c.restoreState()


def check_icon(c, cx, cy_top, size, color, lw=7):
    c.saveState()
    c.setStrokeColor(HexColor(color)); c.setLineWidth(lw); c.setLineCap(1); c.setLineJoin(1)
    p = c.beginPath(); y = Y(cy_top)
    p.moveTo(cx - size * .5, y); p.lineTo(cx - size * .12, y - size * .38); p.lineTo(cx + size * .52, y + size * .42)
    c.drawPath(p, stroke=1, fill=0); c.restoreState()


def x_icon(c, cx, cy_top, size, color, lw=7):
    c.saveState()
    c.setStrokeColor(HexColor(color)); c.setLineWidth(lw); c.setLineCap(1)
    y = Y(cy_top); d = size * .42
    c.line(cx - d, y - d, cx + d, y + d); c.line(cx - d, y + d, cx + d, y - d); c.restoreState()


def arrow(c, x, top, length, color, lw=4):
    c.saveState()
    c.setStrokeColor(HexColor(color)); c.setFillColor(HexColor(color)); c.setLineWidth(lw); c.setLineCap(1)
    y = Y(top); c.line(x, y, x + length, y)
    p = c.beginPath(); p.moveTo(x + length + 10, y); p.lineTo(x + length - 4, y + 9); p.lineTo(x + length - 4, y - 9); p.close()
    c.drawPath(p, stroke=0, fill=1); c.restoreState()


# ---------------------------------------------------------------- body figure
# Anatomy-chart style figure drawn with smooth curves. Unit space: 100 wide x 200 tall, origin bottom-left.
# Each zone is a list of shapes drawn for the LEFT side and mirrored to the right:
#   (points, fibre_angle_deg)  -> closed smooth curve through the points     |  ("c", cx, cy, r) -> joint circle
SIL = [(44, 178), (44, 171), (36, 167), (27, 164), (21, 160), (19, 150), (17, 138), (16.5, 126), (14, 112),
       (11.5, 100), (10, 93), (11, 87), (14.5, 86), (16.5, 92), (18.5, 100), (21, 112), (23, 124), (24.5, 138),
       (27, 148), (30, 142), (31, 132), (33, 120), (32.5, 108), (31, 100), (32, 90), (33, 75), (34, 62), (35, 52),
       (35, 42), (34.5, 33), (36.5, 18), (36, 9), (35, 3), (43, 1), (47, 3), (46, 10), (46, 22), (46, 36),
       (46, 48), (47, 62), (48, 76), (49.5, 92), (50, 95)]

FRONT = {
    "adductors": [([(49, 93), (46, 91), (42.5, 82), (42, 72), (45, 68), (48, 76)], 8)],
    "vastus_lateralis": [([(36, 97), (33.5, 87), (34, 71), (36, 59), (39.5, 62), (40.5, 76), (40, 91)], 5)],
    "rectus_femoris": [([(42, 97), (39.5, 87), (39, 71), (41.5, 60), (44.5, 70), (45.5, 87)], 0)],
    "vastus_medialis": [([(47.5, 78), (45, 71), (43.5, 63), (45, 56), (47.5, 58), (48.5, 67)], -8)],
    "obliques": [([(32, 140), (33, 124), (36.5, 114), (40, 119), (40, 133)], -25)],
    "abs": [([(49.5, 139), (41.5, 138), (40.8, 125), (41.8, 112), (49.5, 108)], 0)],
    "chest_clavicular": [([(49.5, 158.5), (40.5, 160), (33.5, 156.5), (34.5, 152), (42, 152.8), (49.5, 153)], -12)],
    "chest_sternal": [([(49.5, 151.8), (42, 151.5), (34.2, 150.8), (33, 145), (35, 141.5), (41, 139.5), (49.5, 141)], -28)],
    "neck": [([(46.5, 176), (44.2, 172), (44.8, 167.5), (47.5, 169.5), (48.8, 174)], 55)],
    "serratus": [([(32.5, 149), (31.2, 143), (33.5, 137), (36.2, 141), (35.5, 148)], -35)],
    "traps": [([(44, 173), (36, 167), (29, 163), (35, 160), (42, 164)], 25)],
    "delt_anterior": [([(27, 165), (23.8, 161.5), (22, 155), (23.5, 147.5), (27, 147), (29.5, 152), (30, 159)], 8)],
    "delt_lateral": [([(22.8, 161), (20.2, 157.5), (19.4, 151), (20.6, 146), (22.8, 148), (23.2, 154)], 14)],
    "biceps_long_head": [([(21.8, 148.5), (19.8, 142), (18.8, 134), (19, 127.5), (21, 127), (22.1, 133), (22.6, 141)], 3)],
    "biceps_short_head": [([(24.2, 149), (22.7, 142), (22.1, 134), (22.1, 127.5), (24, 127), (25.2, 133), (25.4, 141)], -3)],
    "forearms": [([(19, 124), (16, 118), (13.5, 108), (12.3, 100), (15.5, 100), (19, 108), (22, 118)], 4)],
    "knee": [("c", 41.5, 52, 3.2)],
    "gastrocnemius_lateral": [([(36, 49), (34, 41), (34.8, 31), (37.5, 29), (38.5, 40)], 4)],
    "tibialis_anterior": [([(39.5, 49), (38.5, 40), (38.8, 28), (40.5, 17), (42.8, 27), (43, 40), (42, 49)], 0)],
    "gastrocnemius_medial": [([(46, 48), (44, 40), (43.6, 30), (45, 27), (46.5, 38)], -4)],
    "elbow": [("c", 20.5, 124, 3)],
    "hip": [("c", 34.5, 100, 3.6)],
    "ankle": [("c", 41, 10, 2.8)],
}
BACK = {
    "traps": [([(50, 178), (44, 172), (36, 166), (29, 162), (34, 154), (42, 146), (50, 138)], -15)],
    "delt_posterior": [([(27, 165), (23.5, 161.5), (21.8, 155), (21.2, 148), (24.5, 145), (28.5, 150), (29.8, 158)], 10)],
    "delt_lateral": [([(22.8, 161), (20.2, 157.5), (19.4, 151), (20.6, 146), (22.8, 148), (23.2, 154)], 14)],
    "upper_back": [([(36, 158), (31, 152), (30, 146), (36, 143), (42, 148), (42, 155)], 35)],
    "lats": [([(29, 147), (33, 148), (40, 144), (45, 134), (47, 120), (45, 114), (38, 122), (33, 134)], -30)],
    "lower_back": [([(49.5, 138), (45.5, 130), (45, 116), (49.5, 108)], 0)],
    "triceps_lateral_head": [([(21.8, 149), (19.2, 144), (18.4, 136), (18.6, 129), (20.8, 128), (21.9, 135), (21.8, 143)], 3)],
    "triceps_long_head": [([(24.6, 150), (22.8, 146), (22, 138), (22.5, 129.5), (24.5, 128.5), (25.4, 136), (25.4, 144)], -3)],
    "triceps_medial_head": [([(22.2, 134), (20.9, 131), (21, 127), (23, 126.6), (23.7, 130)], 0)],
    "forearms": [([(19, 124), (16, 118), (13.5, 108), (12.3, 100), (15.5, 100), (19, 108), (22, 118)], 4)],
    "glutes": [([(49.5, 107), (40, 107), (34.5, 99), (34, 92), (38, 86.5), (46, 87), (49.5, 92)], -20)],
    "biceps_femoris": [([(40, 86), (35, 80), (34.5, 66), (37, 55), (41, 58), (41.5, 70)], 3)],
    "semitendinosus": [([(46.5, 86), (41.5, 86), (42, 70), (41.5, 58), (45, 55), (47, 66)], -3)],
    "gastrocnemius_lateral": [([(40.5, 53), (35.5, 46), (34, 38), (36, 30), (40, 28), (41, 38)], 4)],
    "gastrocnemius_medial": [([(46, 52), (42, 50), (41, 38), (42, 28), (45, 30), (46.5, 40)], -4)],
    "soleus": [([(38.5, 29), (36.3, 24), (37.4, 18), (40, 17), (40.6, 24)], 0)],
    "achilles": [([(42.2, 28), (41.2, 20), (41.6, 11), (43.4, 10.5), (43.8, 20), (44.4, 28)], 0)],
    "elbow": [("c", 20.5, 124, 3)],
    "hip": [("c", 34.5, 100, 3.6)],
    "knee": [("c", 41.5, 55, 3.0)],
    "ankle": [("c", 41, 10, 2.8)],
}
# A parent name lights all of its parts; ask for a single part (e.g. "triceps_medial_head") to light just that head.
PARTS = {
    "biceps": ["biceps_long_head", "biceps_short_head"],
    "triceps": ["triceps_long_head", "triceps_lateral_head", "triceps_medial_head"],
    "shoulders": ["delt_anterior", "delt_lateral", "delt_posterior"],
    "chest": ["chest_clavicular", "chest_sternal"],
    "quads": ["rectus_femoris", "vastus_lateralis", "vastus_medialis"],
    "hamstrings": ["biceps_femoris", "semitendinosus"],
    "calves": ["gastrocnemius_lateral", "gastrocnemius_medial", "soleus"],
}
ALIASES = {"sternocleidomastoid": "neck", "serratus_anterior": "serratus", "delts": "shoulders", "deltoids": "shoulders", "pecs": "chest", "core": "abs", "back": "lats",
           "rotator_cuff": "upper_back", "gastrocnemius": "calves", "pec_major": "chest", "long_head_biceps": "biceps_long_head",
           "short_head_biceps": "biceps_short_head", "medial_head": "triceps_medial_head", "lateral_head": "triceps_lateral_head",
           "long_head": "triceps_long_head", "anterior_deltoid": "delt_anterior", "lateral_deltoid": "delt_lateral",
           "posterior_deltoid": "delt_posterior", "rear_delts": "delt_posterior", "front_delts": "delt_anterior", "gluteal": "glutes", "hamstring": "hamstrings", "quadriceps": "quads",
           "calf": "calves", "forearm": "forearms", "trapezius": "traps", "lumbar": "lower_back",
           "achilles_tendon": "achilles", "hips": "hip", "oblique": "obliques", "latissimus": "lats",
           "adductor": "adductors", "bicep": "biceps", "tricep": "triceps", "ab": "abs"}
FRONT_ONLY = set(FRONT) - set(BACK)
BACK_ONLY = set(BACK) - set(FRONT)
TENDON = {"achilles"}


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import atlas as ATL  # noqa: E402
import zart as ZA  # noqa: E402

FIG = {"engine": "atlas", "atlas": None, "side": "both", "cache": {}, "z": None}
Z_VIEW = {"shoulder": "back", "knee": "front", "hip": "front", "ankle": "lateral", "spine": "back",
          "elbow": "front", "wrist_hand": "front", "foot": "lateral", "chest": "front", "skull": "front"}
VIEW_ALIAS = {"anterior": "front", "ventral": "front", "posterior": "back", "dorsal": "back", "rear": "back", "side": "lateral", "sagittal": "lateral"}


def z_pick_view(region, view, terms):
    """Choose the Z-Anatomy view to draw. The requested view is honoured whenever it shows at least one target structure;
    otherwise the view that shows the most of them wins, and the switch is reported (never a silent default)."""
    reg = ZA.registry()
    views = list(reg["regions"][region]["views"])
    want = str(view or "").lower()
    want = VIEW_ALIAS.get(want, want)
    ids = set()
    for t in terms or []:
        ids |= set(ZA.resolve(t, region).get("ids", []))
    cover = lambda vw: sum(1 for i in ids if vw in reg["structures"][i]["regions"].get(region, []))
    if want in views and (not ids or cover(want) > 0):
        return want
    if ids:
        best = max(views, key=cover)
        if cover(best) > 0:
            if want in views:
                WARN.append(f"{region}: the {want} view does not show {sorted(ids)[:3]}; drew the {best} view instead")
            return best
    return want if want in views else Z_VIEW.get(region, views[0])



def z_plan(terms, region=None, view=None):
    """Can the Z-Anatomy crops (bone, tendon, ligament, muscle art) draw ALL of these terms in one region? -> plan dict or None."""
    hits, ids = {}, []
    for t in terms:
        r = ZA.resolve(t)
        if r["kind"] not in ("structure", "group") or not r["ids"]:
            return None
        regs = set()
        for i in r["ids"]:
            regs |= set(ZA.registry()["structures"][i]["regions"])
        for g in regs:
            hits[g] = hits.get(g, 0) + 1
        ids.append(regs)
    ok = [g for g in hits if all(g in x for x in ids)]
    if region:
        ok = [g for g in ok if g == region]
    if not ok:
        return None
    g = ok[0]
    return {"region": g, "view": z_pick_view(g, view, terms), "terms": list(terms)}


def terms_of(s):
    r = s.get("region") or s.get("_regions") or []
    return [r] if isinstance(r, str) else list(r)


def get_sel(terms, view=None, side=None):
    key = (tuple(terms), view, side or FIG["side"], FIG["atlas"])
    if key not in FIG["cache"]:
        FIG["cache"][key] = ATL.selection(list(terms), atl=FIG["atlas"], view=view, side=side or FIG["side"])
    return FIG["cache"][key]


def norm_regions(regions):
    if isinstance(regions, str):
        regions = [regions]
    out = []
    for r in regions or []:
        r = str(r).lower().replace(" ", "_")
        r = ALIASES.get(r, r)
        out.extend(PARTS.get(r, [r]))
    return out


def primary_view(regions):
    if any(r in FRONT_ONLY for r in regions):
        return "front"
    if any(r in BACK_ONLY for r in regions):
        return "back"
    return "front"


def mirror_pts(pts):
    return [(100 - x, y) for x, y in pts]


def spline(c, pts, ox, oy, k):
    """Closed Catmull-Rom curve through pts, converted to bezier."""
    P = [(ox + x * k, oy + y * k) for x, y in pts]
    n = len(P)
    p = c.beginPath()
    p.moveTo(*P[0])
    for i in range(n):
        p0, p1, p2, p3 = P[(i - 1) % n], P[i], P[(i + 1) % n], P[(i + 2) % n]
        p.curveTo(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6,
                  p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, p2[0], p2[1])
    p.close()
    return p


def hatch(c, pts, ox, oy, k, angle, color, alpha, gap=1.7):
    xs = [ox + x * k for x, _ in pts]
    ys = [oy + y * k for _, y in pts]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    d = math.hypot(max(xs) - min(xs), max(ys) - min(ys)) / 2 + 4
    th = math.radians(angle)
    ux, uy, vx, vy = math.sin(th), math.cos(th), math.cos(th), -math.sin(th)
    c.setStrokeColor(color); c.setStrokeAlpha(alpha); c.setLineWidth(max(0.8, k * 0.28))
    s = -d
    while s <= d:
        c.line(cx + vx * s - ux * d, cy + vy * s - uy * d, cx + vx * s + ux * d, cy + vy * s + uy * d)
        s += gap * k
    c.setStrokeAlpha(1)


def draw_shape(c, br, shape, ox, oy, k, lit, tendon=False, tone=0):
    for mir in (False, True):
        if shape[0] == "c":
            _, cx, cy, r = shape
            cx = 100 - cx if mir else cx
            top_c = mix(br["accent"], "#FFFFFF", .2) if lit else HexColor(br["muscle_hi"])
            bot_c = HexColor(br["accent"]) if lit else HexColor(br["muscle_lo"])
            p = c.beginPath(); p.circle(ox + cx * k, oy + cy * k, r * k)
            if lit:
                c.saveState(); c.setStrokeColor(HexColor(br["accent"])); c.setStrokeAlpha(.28); c.setLineWidth(r * k * 1.6)
                c.drawPath(p, stroke=1, fill=0); c.restoreState()
            c.saveState(); c.clipPath(p, stroke=0, fill=0)
            c.linearGradient(ox + (cx - r) * k, oy + (cy + r) * k, ox + (cx + r) * k, oy + (cy - r) * k, (top_c, bot_c))
            c.restoreState()
            c.setStrokeColor(HexColor(br["bg"])); c.setLineWidth(1.2); c.drawPath(p, stroke=1, fill=0)
            continue
        pts, ang = shape
        if mir:
            pts, ang = mirror_pts(pts), -ang
        path = spline(c, pts, ox, oy, k)
        xs = [x for x, _ in pts]; ys = [y for _, y in pts]
        x0, x1, y0, y1 = ox + min(xs) * k, ox + max(xs) * k, oy + min(ys) * k, oy + max(ys) * k
        if tendon:
            cols = (HexColor("#E9EEF6"), HexColor("#9AA7BB"))
        elif lit:
            cols = [(mix(br["accent"], "#FFFFFF", .20), mix(br["accent"], "#000000", .22)),
                    (mix(br["accent"], "#FFFFFF", .42), mix(br["accent"], "#FFFFFF", .04)),
                    (mix(br["accent"], "#FFFFFF", .06), mix(br["accent"], "#000000", .42))][tone % 3]
        else:
            cols = (HexColor(br["muscle_hi"]), HexColor(br["muscle_lo"]))
        if lit:                                           # soft glow behind the target
            c.saveState(); c.setStrokeColor(HexColor(br["accent"])); c.setLineJoin(1)
            for wdt, al in ((18, .07), (11, .12), (5, .20)):
                c.setStrokeAlpha(al); c.setLineWidth(wdt * k / 4.5); c.drawPath(path, stroke=1, fill=0)
            c.restoreState()
        c.saveState(); c.clipPath(path, stroke=0, fill=0)
        c.linearGradient((x0 + x1) / 2, y1, (x0 + x1) / 2 + (x1 - x0) * 0.3, y0, cols)
        if not tendon:
            hatch(c, pts, ox, oy, k, ang, HexColor("#050810"), .30 if lit else .38)
        c.restoreState()
        c.setStrokeColor(HexColor(br["bg"])); c.setLineWidth(max(1.0, k * 0.22)); c.setLineJoin(1)
        c.drawPath(path, stroke=1, fill=0)


def draw_figure(c, br, ox, top, height, view, regions, w=None):
    """Draw the body figure with its top edge at `top`, `height` px tall. `regions` = raw muscle names (any spelling).
    Uses the atlas engine unless the post asked for figure=classic."""
    if FIG.get("z"):
        zp = FIG["z"]
        terms = [regions] if isinstance(regions, str) else list(regions or [])
        if not terms or z_plan(terms, zp["region"]) is None:
            terms = zp["terms"]
        zv = z_pick_view(zp["region"], view, terms) if view else zp["view"]
        sc = ZA.scene(zp["region"], zv, hi=terms, side="l" if FIG["side"] == "left" else "r")
        ZA.draw(c, br, sc, ox, Y(top), w or height * sc["w"] / sc["h"], height)
        return True
    if FIG["engine"] == "atlas":
        sel = get_sel(regions if not isinstance(regions, str) else [regions], view)
        v = view if view in ("front", "back") else sel["view"]
        fw = height * ATL.atlas(sel["atlas"])["views"][v]["w"] / ATL.atlas(sel["atlas"])["views"][v]["h"]
        x = ox + ((w - fw) / 2 if w else 0)
        ATL.figure(c, br, sel, v, x, top, height, H)
        return bool(sel["counts"][v])
    return _draw_fig(c, br, ox, Y(top + height), height / 200.0, view, norm_regions(regions))


def target_bbox(view, regions):
    """Bounding box (unit space, left side of the body) of the highlighted zones."""
    zones = FRONT if view == "front" else BACK
    xs, ys = [], []
    for r in regions:
        for sh in zones.get(r, []):
            if sh[0] == "c":
                xs += [sh[1] - sh[3], sh[1] + sh[3]]; ys += [sh[2] - sh[3], sh[2] + sh[3]]
            else:
                xs += [x for x, _ in sh[0]]; ys += [y for _, y in sh[0]]
    if not xs:
        return 20, 90, 50, 130
    return min(xs), min(ys), max(xs), max(ys)


def _draw_fig(c, br, ox, oy, k, view, regions):
    zones = FRONT if view == "front" else BACK
    c.saveState()
    # silhouette + head (mirror the left contour)
    full = SIL + list(reversed(mirror_pts(SIL)))
    sp = spline(c, full, ox, oy, k)
    c.setFillColor(HexColor(br["body"])); c.setStrokeColor(HexColor(br["body_line"])); c.setLineWidth(max(1.2, k * .35))
    c.setLineJoin(1); c.drawPath(sp, stroke=1, fill=1)
    hp = c.beginPath(); hp.ellipse(ox + 41.5 * k, oy + 178 * k, 17 * k, 21 * k)
    c.drawPath(hp, stroke=1, fill=1)
    hit = [r for r in regions if r in zones]
    for name, shapes in zones.items():                 # context muscles first
        if name in hit:
            continue
        for sh in shapes:
            if sh[0] == "c":                           # joint markers only appear when they are the target
                continue
            draw_shape(c, br, sh, ox, oy, k, False, tendon=name in TENDON)
    if view == "front":                                # ab segments + navel for realism
        c.setStrokeColor(HexColor(br["bg"])); c.setLineWidth(max(1, k * .3))
        for yy in (132, 125, 118):
            c.line(ox + 41 * k, oy + yy * k, ox + 59 * k, oy + yy * k)
        c.setFillColor(HexColor(br["bg"])); c.circle(ox + 50 * k, oy + 111 * k, k * .9, stroke=0, fill=1)
    for idx, name in enumerate(hit):                   # target on top, glowing; each part gets its own tone
        for sh in zones[name]:
            draw_shape(c, br, sh, ox, oy, k, True, tendon=False, tone=idx)
    c.restoreState()
    return bool(hit)


def figure_or_image(c, br, s, data, ox, top, height, view, regions, w=None):
    """Use a supplied anatomical illustration if given, otherwise draw the built-in figure."""
    img = s.get("figure_image") or data_fig.get("image")
    if img and os.path.exists(img):
        from reportlab.lib.utils import ImageReader
        ir = ImageReader(img)
        iw, ih = ir.getSize()
        bw = w or height / 2
        sc = min(bw / iw, height / ih)
        dw, dh = iw * sc, ih * sc
        c.drawImage(ir, ox + (bw - dw) / 2, Y(top + height) + (height - dh) / 2, dw, dh, mask="auto")
        return True
    return draw_figure(c, br, ox, top, height, view, regions, w=w)


data_fig = {}


# ---------------------------------------------------------------- chrome
def chrome(c, br, i, n, last=False):
    c.setFillColor(HexColor(br["bg"])); c.rect(0, 0, W, H, stroke=0, fill=1)
    c.saveState(); c.setStrokeColor(HexColor(br["grid"])); c.setStrokeAlpha(.035); c.setLineWidth(1)
    for g in range(0, W + 1, 60):
        c.line(g, 0, g, H)
    for g in range(0, H + 1, 60):
        c.line(0, g, W, g)
    c.restoreState()
    c.saveState(); c.setFillColor(HexColor(br["accent"]))
    for g in range(14):
        c.setFillAlpha(.006); c.circle(W - 80, H - 120, 540 - g * 30, stroke=0, fill=1)
    c.restoreState()
    c.setFillColor(HexColor(br["accent"])); c.circle(M - 26, Y(66 - 4), 7, stroke=0, fill=1)
    tracked(c, br["series"], M, 66, B, 21, br["accent"], 4)
    tracked(c, f"{i:02d} / {n:02d}", W - M, 66, MED, 21, br["muted"], 3, align="right")
    seg_w = (W - 2 * M - (n - 1) * 8) / n
    for j in range(n):
        c.setFillColor(HexColor(br["accent"] if j < i else br["line"]))
        c.roundRect(M + j * (seg_w + 8), Y(H - 96 + 6), seg_w, 6, 3, stroke=0, fill=1)
    if br.get("handle"):
        c.setFillColor(HexColor(br["muted"])); c.setFont(MED, 24)
        c.drawString(M, Y(H - 36), clean(br["handle"]))
    if last:
        tracked(c, "Save this post", W - M, H - 52, B, 21, br["accent"], 3, align="right")
    else:
        w = tracked(c, "Swipe", W - M - 56, H - 52, B, 21, br["muted"], 3, align="right")
        arrow(c, W - M - 44, H - 41, 34, br["muted"])


def title_block(c, br, s, top=150):
    t = top
    if s.get("kicker"):
        tracked(c, s["kicker"], M, t, B, 22, br["accent"], 4); t += 40
    h, size = fit(c, s.get("title", ""), M, t, W - 2 * M, 190, B, 70, 46, br["text"], lead=1.12)
    return t + h + 34


# ---------------------------------------------------------------- slide types
def s_cover(c, br, s, i, n):
    chrome(c, br, i, n)
    regions = terms_of(s)
    view = s.get("view") or (get_sel(regions)["view"] if FIG["engine"] == "atlas" else primary_view(norm_regions(regions)))
    c.saveState(); c.setFillColor(HexColor(br["accent"]))
    for g in range(12):
        c.setFillAlpha(.008); c.circle(W - M - 205, Y(620), 360 - g * 25, stroke=0, fill=1)
    c.restoreState()
    figure_or_image(c, br, s, None, W - M - 430, 150, 960, view, regions, w=450)
    top = 330
    kick = clean(s.get("kicker") or "")
    if kick:
        wk = pdfmetrics.stringWidth(kick.upper(), B, 21) + 3 * len(kick) + 44
        rrect(c, M, top, wk, 52, 26, fill=br["accent"])
        tracked(c, kick, M + 22, top + 14, B, 21, br["bg"], 3)
        top += 96
    h, size = fit(c, s.get("title", ""), M, top, 500, 420, B, 96, 54, br["text"], lead=1.05)
    top += h + 28
    fit(c, s.get("hook", ""), M, top, 440, 330, MED, 36, 28, br["muted"], lead=1.35)


def s_map(c, br, s, i, n):
    chrome(c, br, i, n)
    regions = terms_of(s)
    top = title_block(c, br, s)
    bw = W - 2 * M - 72
    th, _ = fit(c, s.get("body", ""), 0, 0, bw, 400, MED, 36, 26, br["text"], lead=1.35, draw=False)
    ch = max(130, th + 64)
    ctop = H - 130 - ch
    gap = 50
    fh = min(ctop - 64 - top - 24, 860)
    fw = fh * (0.53 if FIG["engine"] == "atlas" else 0.5)
    x0 = (W - (2 * fw + gap)) / 2
    if s.get("figure_image") or data_fig.get("image"):
        figure_or_image(c, br, s, None, M, top, fh, "front", regions, w=W - 2 * M)
    elif FIG.get("z"):          # one large close-up crop instead of two whole-body panels
        zv = FIG["z"]["view"]
        draw_figure(c, br, M, top, fh, zv, regions, w=W - 2 * M)
        lab = zv.upper() + " VIEW"
        tracked(c, lab, W / 2 - (pdfmetrics.stringWidth(lab, B, 20) + 3 * 4) / 2, top + fh + 16, B, 20, br["muted"], 3)
    else:
        for j, (v, lab) in enumerate((("front", "FRONT"), ("back", "BACK"))):
            ox = x0 + j * (fw + gap)
            draw_figure(c, br, ox, top, fh, v, regions)
            tracked(c, lab, ox + fw / 2 - (pdfmetrics.stringWidth(lab, B, 20) + 3 * 4) / 2, top + fh + 16, B, 20, br["muted"], 3)
    rrect(c, M, ctop, W - 2 * M, ch, 26, fill=br["card"])
    fit(c, s.get("body", ""), M + 36, ctop + 32, bw, ch - 60, MED, 36, 26, br["text"], lead=1.35)


def s_facts(c, br, s, i, n):
    chrome(c, br, i, n)
    top = title_block(c, br, s)
    items = s.get("items", [])[:5]
    gap = 18
    avail = H - 130 - top
    rh = min(230, (avail - gap * (len(items) - 1)) / max(1, len(items)))
    for j, it in enumerate(items):
        y = top + j * (rh + gap)
        rrect(c, M, y, W - 2 * M, rh, 22, fill=br["card"])
        c.setFillColor(HexColor(br["accent"])); c.roundRect(M, Y(y + rh), 8, rh, 4, stroke=0, fill=1)
        tracked(c, it.get("label", ""), M + 40, y + 24, B, 20, br["accent"], 3)
        fit(c, it.get("value", ""), M + 40, y + 66, W - 2 * M - 80, rh - 84, MED, 42, 28, br["text"], lead=1.25)


def s_points(c, br, s, i, n):
    chrome(c, br, i, n)
    top = title_block(c, br, s)
    items = s.get("points", [])[:4]
    layout = s.get("layout", "cards")
    gap = 22
    avail = H - 130 - top
    rh = (avail - gap * (len(items) - 1)) / max(1, len(items))
    if layout == "timeline":
        c.setStrokeColor(HexColor(br["line"])); c.setLineWidth(4)
        c.line(M + 38, Y(top + 20), M + 38, Y(top + avail - 40))
    for j, it in enumerate(items):
        y = top + j * (rh + gap)
        if layout == "cards":
            rrect(c, M, y, W - 2 * M, rh, 22, fill=br["card"])
            cyn = y + min(rh / 2, 62)
            c.setFillColor(HexColor(br["accent"])); c.circle(M + 62, Y(cyn), 32, stroke=0, fill=1)
            c.setFillColor(HexColor(br["bg"])); c.setFont(B, 34); c.drawCentredString(M + 62, Y(cyn) - 12, str(j + 1))
            tx, tw, ty = M + 120, W - 2 * M - 150, y + 30
        elif layout == "timeline":
            c.setFillColor(HexColor(br["bg"])); c.setStrokeColor(HexColor(br["accent"])); c.setLineWidth(4)
            c.circle(M + 38, Y(y + 36), 26, stroke=1, fill=1)
            c.setFillColor(HexColor(br["accent"])); c.setFont(B, 28); c.drawCentredString(M + 38, Y(y + 36) - 10, str(j + 1))
            tx, tw, ty = M + 100, W - 2 * M - 100, y + 8
        else:                                            # bignum
            c.setFillColor(HexColor(br["accent"])); c.setFont(B, 120); c.drawString(M, Y(y + 100), "%02d" % (j + 1))
            if j:
                c.setStrokeColor(HexColor(br["line"])); c.setLineWidth(2); c.line(M, Y(y - gap / 2), W - M, Y(y - gap / 2))
            tx, tw, ty = M + 190, W - 2 * M - 190, y + 6
        big = layout != "cards"
        hh, hs = fit(c, it.get("head", ""), tx, ty, tw, 64, B, 48 if big else 42, 30, br["text"], lead=1.15)
        fit(c, it.get("body", ""), tx, ty + hh + 10, tw, rh - hh - 34, R, 38 if big else 34, 24, br["muted"], lead=1.35)


def s_bigtext(c, br, s, i, n):
    chrome(c, br, i, n, last=bool(s.get("last")))
    top = 190
    if s.get("kicker"):
        tracked(c, s["kicker"], M, top, B, 24, br["accent"], 5)
        top += 60
    c.setFillColor(HexColor(br["accent"])); c.roundRect(M, Y(top + 10), 120, 10, 5, stroke=0, fill=1)
    top += 56
    box = 560 if s.get("sub") else 760
    h, _ = fit(c, s.get("text", ""), M, top, W - 2 * M, box, B, 150, 60, br["text"], lead=1.05)
    if s.get("sub"):
        fit(c, s["sub"], M, top + h + 44, W - 2 * M - 40, H - 140 - (top + h + 44), MED, 40, 28, br["muted"], lead=1.35)


def s_spotlight(c, br, s, i, n):
    """Large zoom on the target with callout chips pointing at it."""
    chrome(c, br, i, n)
    regions = terms_of(s)
    zmode = bool(FIG.get("z"))
    atlas_mode = FIG["engine"] == "atlas" and not zmode
    sel = get_sel(regions, s.get("view")) if atlas_mode else None
    view = s.get("view") or (FIG["z"]["view"] if zmode else sel["view"] if atlas_mode else primary_view(norm_regions(regions)))
    top = title_block(c, br, s)
    wx, w = M, W - 2 * M
    body = s.get("body")
    bh_ = 0
    if body:
        th_, _ = fit(c, body, 0, 0, W - 2 * M - 72, 300, MED, 34, 26, br["text"], lead=1.35, draw=False)
        bh_ = max(120, th_ + 56)
    h = H - 130 - top - (bh_ + 28 if body else 0)
    rrect(c, wx, top, w, h, 28, fill=br["card"])
    if zmode:                                            # Z-Anatomy crop: bone, tendon, ligament and muscle together
        zp = FIG["z"]
        terms = [t for t in regions if z_plan([t], zp["region"])] or zp["terms"]
        zv = z_pick_view(zp["region"], view, terms) if view else zp["view"]
        zsc = ZA.scene(zp["region"], zv, hi=terms, side="l" if FIG["side"] == "left" else "r")
        c.saveState()
        clip = c.beginPath(); clip.roundRect(wx, Y(top + h), w, h, 28); c.clipPath(clip, stroke=0, fill=0)
        zres = ZA.draw(c, br, zsc, wx + 16, Y(top + 16), w * 0.66, h - 32)
        c.restoreState()
        ox, cx, k, oy, by0, by1 = wx + 0.36 * w, 0, 1, 0, 0, 0
    elif atlas_mode:
        box, items = ATL.target_box(sel, view, s.get("zoom_side", "auto"))
        if box is None:
            box = (150, 300, 450, 700); items = []
        bx0, by0, bx1, by1 = box
        cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
        bw, bh = max(bx1 - bx0, 110), max(by1 - by0, 130)
        k = min(0.5 * w / bw, 0.62 * h / bh, 7.0)
        ox = wx + 0.36 * w - cx * k
        oy_top = Y(top + h / 2) + cy * k
        c.saveState()
        clip = c.beginPath(); clip.roundRect(wx, Y(top + h), w, h, 28); c.clipPath(clip, stroke=0, fill=0)
        ATL.draw(c, br, sel, view, ox, oy_top, k, clip_rect=(wx, Y(top + h), wx + w, Y(top)), dim_context=True)
        c.restoreState()
    else:
        bx0, by0, bx1, by1 = target_bbox(view, norm_regions(regions))
        cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
        bw, bh = max(bx1 - bx0, 26), max(by1 - by0, 30)
        k = min(0.5 * w / bw, 0.62 * h / bh, 24)
        ox = wx + 0.36 * w - cx * k
        oy = Y(top + h / 2) - cy * k
        c.saveState()
        clip = c.beginPath(); clip.roundRect(wx, Y(top + h), w, h, 28); c.clipPath(clip, stroke=0, fill=0)
        _draw_fig(c, br, ox, oy, k, view, norm_regions(regions))
        c.restoreState()
    rrect(c, wx, top, w, h, 28, stroke=br["line"], lw=1.6)
    labels = s.get("labels", [])[:3]
    for j, lb in enumerate(labels):
        cw = 320
        lx = wx + w - cw - 24
        # measure first
        c.saveState()
        _w = cw - 44
        t1 = simpleSplit(clean(lb.get("label", "")), B, 30, _w)
        t2 = simpleSplit(clean(lb.get("note", "")), R, 22, _w) if lb.get("note") else []
        ch = 28 + len(t1) * 38 + (len(t2) * 30 + 6 if t2 else 0)
        c.restoreState()
        cyc = top + h * (j + 0.5) / len(labels)
        ctop = cyc - ch / 2
        frac = lb.get("at", (j + 0.5) / len(labels))
        tx_ = ox + cx * k
        if zmode:
            tx_, ty_ = wx + 0.36 * w, Y(cyc)
            no_pointer = False
            if lb.get("part"):
                zr = ZA.resolve(lb["part"], zp["region"])
                bx_lo, bx_hi, by_lo, by_hi = wx + 16, wx + 16 + w * 0.66, Y(top + h - 16), Y(top + 16)
                hit = [zres["anchors"][i] for i in zr.get("ids", []) if i in zres["anchors"]
                       and bx_lo <= zres["anchors"][i][0] <= bx_hi and by_lo <= zres["anchors"][i][1] <= by_hi]
                if hit:
                    tx_, ty_ = hit[0]
                else:
                    no_pointer = True
                    WARN.append(f"label part {lb['part']!r} is not drawn in the Z-Anatomy {zp['region']} {zv} view; fix `part` so the callout points at what it names")
        elif atlas_mode:
            ty_ = oy_top - (by0 + (by1 - by0) * (0.15 + 0.7 * frac)) * k
            if lb.get("part"):
                res = ATL.resolve(lb["part"])
                pk = res["parts"][0] if res.get("parts") else None
                anc = ATL.part_anchor(sel, pk, view, restrict=items) if pk else None
                if anc:
                    tx_, ty_ = ox + anc[0] * k, oy_top - anc[1] * k
                else:
                    WARN.append(f"label part {lb['part']!r} is not lit in this view; fix `region` or `part` so the callout points at what it names")
        else:
            ty_ = oy + (by1 - (by1 - by0) * 0.15 - (by1 - by0) * 0.7 * frac) * k
        if not (zmode and no_pointer):               # a callout with nothing to point at gets no line
            c.saveState(); c.setStrokeColor(HexColor(br["accent"])); c.setLineWidth(3); c.setStrokeAlpha(.9)
            c.line(lx, Y(cyc), tx_, ty_); c.setFillColor(HexColor(br["accent"])); c.setFillAlpha(1)
            c.circle(tx_, ty_, 8, stroke=0, fill=1); c.restoreState()
        c.saveState(); c.setFillColor(HexColor(br["bg"])); c.setFillAlpha(.94)
        c.roundRect(lx, Y(ctop + ch), cw, ch, 18, stroke=0, fill=1); c.restoreState()
        rrect(c, lx, ctop, cw, ch, 18, stroke=br["accent"], lw=2)
        hh, _ = fit(c, lb.get("label", ""), lx + 22, ctop + 14, _w, 120, B, 30, 24, br["text"], lead=1.15)
        if t2:
            fit(c, lb.get("note", ""), lx + 22, ctop + 14 + hh + 6, _w, 100, R, 22, 18, br["muted"], lead=1.3)
    if body:
        ctop = top + h + 28
        ch = H - 130 - ctop
        rrect(c, M, ctop, W - 2 * M, ch, 26, fill=br["card"])
        fit(c, body, M + 36, ctop + 28, W - 2 * M - 72, ch - 52, MED, 34, 26, br["text"], lead=1.35)


def s_art(c, br, s, i, n):
    """Bespoke diagram drawn by a small Python file written for this post (see references/custom-art.md)."""
    chrome(c, br, i, n)
    top = title_block(c, br, s)
    body = s.get("body")
    bh = 200 if body else 0
    box_h = H - 130 - top - (bh + 24 if body else 0)
    path = s.get("art_file")
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("post_art", path)
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        helpers = dict(fit=fit, tracked=tracked, rrect=rrect, Y=Y, check_icon=check_icon, x_icon=x_icon, arrow=arrow,
                       draw_figure=draw_figure, spline=spline, mix=mix, clean=clean, W=W, H=H, M=M, R=R, MED=MED, B=B)
        import art_kit
        helpers["kit"] = art_kit.ArtKit(c, br, helpers)
        c.saveState()
        mod.draw(c, br, M, top, W - 2 * M, box_h, helpers)
        c.restoreState()
    except Exception as e:  # noqa
        WARN.append(f"art slide failed ({path}): {e}")
    if body:
        ctop = H - 130 - bh
        rrect(c, M, ctop, W - 2 * M, bh, 26, fill=br["card"])
        fit(c, body, M + 36, ctop + 26, W - 2 * M - 72, bh - 52, MED, 34, 26, br["text"], lead=1.35)


def s_exercises(c, br, s, i, n):
    chrome(c, br, i, n)
    top = title_block(c, br, s)
    items = s.get("items", [])[:4]
    gap = 20
    avail = H - 130 - top
    rh = (avail - gap * (len(items) - 1)) / max(1, len(items))
    for j, it in enumerate(items):
        y = top + j * (rh + gap)
        rrect(c, M, y, W - 2 * M, rh, 22, fill=br["card"])
        tag = clean(it.get("tag", ""))
        tw_tag = 0
        if tag:
            tw_tag = pdfmetrics.stringWidth(tag.upper(), B, 18) + 3 * len(tag) + 40
            rrect(c, W - M - 24 - tw_tag, y + 24, tw_tag, 40, 20, stroke=br["accent"], lw=2)
            tracked(c, tag, W - M - 24 - tw_tag + 20, y + 33, B, 18, br["accent"], 3)
        hh, _ = fit(c, it.get("name", ""), M + 36, y + 24, W - 2 * M - 72 - tw_tag - 10, 90, B, 40, 28, br["text"], lead=1.15)
        fit(c, it.get("cue", ""), M + 36, y + 24 + max(hh, 46) + 8, W - 2 * M - 72, rh - max(hh, 46) - 56, R, 30, 23, br["muted"], lead=1.35)


def s_mistakes(c, br, s, i, n):
    chrome(c, br, i, n)
    top = title_block(c, br, s)
    items = s.get("items", [])[:4]
    gap = 20
    avail = H - 130 - top
    rh = (avail - gap * (len(items) - 1)) / max(1, len(items))
    for j, it in enumerate(items):
        y = top + j * (rh + gap)
        rrect(c, M, y, W - 2 * M, rh, 22, fill=br["card"])
        half = rh / 2
        x_icon(c, M + 52, y + half * 0.5 + 6, 30, br["danger"], 6)
        fit(c, it.get("wrong", ""), M + 100, y + 18, W - 2 * M - 130, half - 18, MED, 30, 23, br["muted"], lead=1.25)
        check_icon(c, M + 52, y + half * 1.5 - 2, 30, br["accent"], 6)
        fit(c, it.get("fix", ""), M + 100, y + half + 6, W - 2 * M - 130, half - 22, B, 30, 23, br["text"], lead=1.25)
        c.setStrokeColor(HexColor(br["line"])); c.setLineWidth(2); c.line(M + 30, Y(y + half), W - M - 30, Y(y + half))


def s_myth(c, br, s, i, n):
    chrome(c, br, i, n)
    w = W - 2 * M
    myth = '"' + clean(s.get("myth", "")) + '"'
    h1, _ = fit(c, myth, 0, 0, w, 360, B, 64, 38, br["muted"], lead=1.18, draw=False)
    h2, _ = fit(c, s.get("fact", ""), 0, 0, w, 340, B, 58, 36, br["text"], lead=1.18, draw=False)
    h3 = 0
    if s.get("why"):
        h3, _ = fit(c, s["why"], 0, 0, w, 220, R, 34, 24, br["muted"], lead=1.4, draw=False)
        h3 += 30
    total = 54 + 30 + h1 + 44 + 3 + 44 + 54 + 30 + h2 + h3
    area_top, area_bot = 140, H - 130
    top = area_top + max(30, (area_bot - area_top - total) * 0.42)
    rrect(c, M, top, 150, 54, 27, fill=br["danger"])
    tracked(c, "Myth", M + 36, top + 15, B, 22, "#FFFFFF" if br.get("theme") != "paper" else "#FFFFFF", 4)
    fit(c, myth, M, top + 84, w, 360, B, 64, 38, br["muted"], lead=1.18)
    mid = top + 84 + h1 + 44
    c.setStrokeColor(HexColor(br["line"])); c.setLineWidth(3); c.line(M, Y(mid), W - M, Y(mid))
    mid += 44
    rrect(c, M, mid, 150, 54, 27, fill=br["accent"])
    tracked(c, "Fact", M + 44, mid + 15, B, 22, br["bg"], 4)
    fit(c, s.get("fact", ""), M, mid + 84, w, 340, B, 58, 36, br["text"], lead=1.18)
    if s.get("why"):
        fit(c, s["why"], M, mid + 84 + h2 + 30, w, 220, R, 34, 24, br["muted"], lead=1.4)


def s_takeaway(c, br, s, i, n):
    chrome(c, br, i, n, last=True)
    top = title_block(c, br, s)
    pts = s.get("points", [])[:4]
    foot = 210 if (s.get("sources") or s.get("disclaimer", True)) else 120
    cta_h = 190
    avail = H - 130 - top - cta_h - 30 - foot
    rh = min(150, (avail - 14 * (len(pts) - 1)) / max(1, len(pts)))
    y = top
    for p in pts:
        check_icon(c, M + 24, y + 24, 34, br["accent"], 7)
        fit(c, p, M + 80, y, W - 2 * M - 80, rh, MED, 34, 25, br["text"], lead=1.28)
        y += rh + 14
    ctop = H - 130 - foot - cta_h + 40
    ctop = max(ctop, y + 10)
    rrect(c, M, ctop, W - 2 * M, cta_h, 28, fill=mixhex(br["card"], br["accent"], .16 if br.get("theme") != "paper" else .10))
    rrect(c, M, ctop, W - 2 * M, cta_h, 28, stroke=br["accent"], lw=2.5)
    c.setFillColor(HexColor(br["accent"])); c.roundRect(M + 40, Y(ctop + 36), 64, 8, 4, stroke=0, fill=1)
    fit(c, s.get("cta", "Which one surprised you? Tell me below."), M + 40, ctop + 56, W - 2 * M - 80, cta_h - 80, B, 40, 28, br["text"], lead=1.2)
    ftop = ctop + cta_h + 26
    if s.get("sources"):
        fit(c, "Sources: " + s["sources"], M, ftop, W - 2 * M, 80, R, 22, 18, br["muted"], lead=1.35)
        ftop += 78
    if s.get("disclaimer", True):
        fit(c, "Educational content, not medical advice. Check with a qualified professional for pain or injury.", M, ftop, W - 2 * M, 66, R, 22, 18, br["muted"], lead=1.35)


def s_compare(c, br, s, i, n):
    """Side-by-side comparison of two things (A vs B) across 3-5 rows. Fields: title, a, b (column names), rows[{label,a,b}]."""
    chrome(c, br, i, n)
    top = title_block(c, br, s)
    rows = s.get("rows", [])[:5]
    w = W - 2 * M
    colw = (w - 24) / 2
    heads = ((s.get("a", "A"), M, br["accent"]), (s.get("b", "B"), M + colw + 24, br["text"]))
    for name, x, col in heads:
        rrect(c, x, top, colw, 76, 20, fill=mixhex(br["card"], col, .14), stroke=col, lw=2)
        fit(c, name, x + 22, top + 14, colw - 44, 52, B, 36, 24, col, lead=1.1, align="left")
    top += 96
    gap = 16
    avail = H - 130 - top
    rh = min(215, (avail - gap * (len(rows) - 1)) / max(1, len(rows)))
    top += max(0, (avail - (rh * len(rows) + gap * (len(rows) - 1))) * 0.35)
    for j, r in enumerate(rows):
        y = top + j * (rh + gap)
        for k, x in enumerate((M, M + colw + 24)):
            rrect(c, x, y, colw, rh, 20, fill=br["card"])
            tracked(c, r.get("label", ""), x + 24, y + 18, B, 18, br["accent"] if k == 0 else br["muted"], 3)
            fit(c, r.get("a" if k == 0 else "b", ""), x + 24, y + 54, colw - 48, rh - 70, MED, 30, 22, br["text"], lead=1.25)


TYPES = {"cover": s_cover, "map": s_map, "spotlight": s_spotlight, "bigtext": s_bigtext, "art": s_art, "facts": s_facts, "points": s_points, "exercises": s_exercises,
         "mistakes": s_mistakes, "myth": s_myth, "takeaway": s_takeaway, "compare": s_compare}


# ---------------------------------------------------------------- build
def export_pngs(pdf, outdir):
    os.makedirs(outdir, exist_ok=True)
    if shutil.which("pdftoppm"):
        subprocess.run(["pdftoppm", "-png", "-r", "72", pdf, os.path.join(outdir, "slide")], check=True)
        for f in os.listdir(outdir):                 # normalise slide-1.png -> slide-01.png
            if f.startswith("slide-") and f.endswith(".png"):
                num = f[6:-4]
                new = f"slide-{int(num):02d}.png"
                if new != f:
                    os.replace(os.path.join(outdir, f), os.path.join(outdir, new))
        return True
    try:
        import pypdfium2 as pdfium
        doc = pdfium.PdfDocument(pdf)
        for k in range(len(doc)):
            doc[k].render(scale=1).to_pil().save(os.path.join(outdir, f"slide-{k + 1:02d}.png"))
        return True
    except Exception as e:  # noqa
        WARN.append(f"PNG export skipped: {e}")
        return False


NOTES = []


def _snip(*parts, limit=230):
    t = " ".join(clean(str(p)) for p in parts if p).strip()
    return t if len(t) <= limit else t[:limit].rsplit(" ", 1)[0] + "..."


def auto_alt(sl, data):
    """Plain-language alt text for one slide. Key info comes first (Instagram may cut long alt text). Override with an `alt` field."""
    t = sl.get("type")
    head = clean(sl.get("title") or sl.get("hook") or sl.get("heading") or data.get("topic", ""))
    kind = {"cover": "Title slide", "map": "Front and back body diagrams", "spotlight": "Zoomed anatomy diagram", "points": "Key points",
            "facts": "Facts", "exercises": "Exercise list", "mistakes": "Common mistakes and fixes", "myth": "Myth versus fact",
            "takeaway": "Summary and call to action", "art": "Diagram", "steps": "Steps", "bigtext": "Statement",
            "compare": "Comparison"}.get(t, "Slide")
    if t == "cover" and (data.get("brief") or {}).get("hook_type") == "knowledge_challenge":
        return f"Title slide: {_snip(sl.get('hook'))} A highlighted muscle is shown on a body diagram; its name is hidden."
    regs = terms_of(sl) or terms_of({"_regions": data.get("region")})
    hl = (" Highlighted: " + ", ".join(str(r).replace("_", " ") for r in regs) + ".") if t in ("cover", "map", "spotlight") and regs else ""
    detail = ""
    if t == "cover":
        detail = _snip(sl.get("hook"))
    elif t == "facts":
        detail = _snip(*[f"{x.get('label','')}: {x.get('value','')}." for x in sl.get("items", [])[:5]])
    elif t == "points":
        detail = _snip(*[x.get("head", "") + "." for x in sl.get("points", [])[:4] if isinstance(x, dict)])
    elif t == "spotlight":
        detail = _snip("Labels:", ", ".join(x.get("label", "") for x in sl.get("labels", [])))
    elif t == "exercises":
        detail = _snip(", ".join(x.get("name", "") for x in sl.get("items", [])))
    elif t == "mistakes":
        detail = _snip(*[x.get("fix", "") + "." for x in sl.get("items", [])[:4]])
    elif t == "myth":
        detail = _snip("Myth:", sl.get("myth"), "Fact:", sl.get("fact"))
    elif t == "bigtext":
        detail = _snip(sl.get("text"))
    elif t == "compare":
        detail = _snip(f"{sl.get('a','A')} versus {sl.get('b','B')}:", ", ".join(x.get("label", "") for x in sl.get("rows", [])))
    elif t == "takeaway":
        detail = _snip(*[str(x) + "." for x in sl.get("points", [])[:3]], sl.get("cta"))
    return f"{kind}: {head}.{hl} {detail}".replace("..", ".").strip()


def _body_atlas_fails(terms):
    """True when the whole-body atlas cannot draw every term (so a Z-Anatomy crop is the better figure)."""
    sel = ATL.selection(list(terms), atl=None)
    return bool(sel["undrawable"] or sel["missing"] or sel["unknown"])


def plan_figure(data, regions):
    """Pick one figure engine/atlas for the whole post and report anything that cannot be drawn."""
    want = (data.get("figure") or "auto").lower()
    if (data.get("figure_style") or "2d").lower() in ("3d", "both") and want == "auto":
        want = "prefer3d"
    allterms = []
    def add(r):
        allterms.extend([r] if isinstance(r, str) else list(r or []))
    add(regions)
    for sl in data.get("slides", []):
        add(sl.get("region"))
        for lb in sl.get("labels", []) or []:
            if lb.get("part"):
                add(lb["part"])
    FIG["side"] = data.get("side", "both")
    FIG["z"] = None
    if want in ("auto", "zanat", "prefer3d") and allterms:
        zp = z_plan(allterms, (data.get("crop") or {}).get("region"), (data.get("crop") or {}).get("view"))
        if zp and (want in ("zanat", "prefer3d") or _body_atlas_fails(allterms)):
            FIG["z"] = zp; FIG["engine"] = "atlas"; FIG["cache"].clear()
            NOTES.append(f"figure: drawn from the Z-Anatomy {zp['region']} crop ({zp['view']} view), which shows bone, tendon, ligament and muscle together")
            return None
    elif want == "zanat":
        WARN.append("figure=zanat but no region terms given")
    if want == "classic":
        FIG["engine"] = "classic"; return None
    FIG["engine"] = "atlas"
    FIG["atlas"] = want if want in ("graves", "omm") else None
    sel = ATL.selection(allterms, atl=FIG["atlas"])
    FIG["atlas"] = sel["atlas"]
    FIG["cache"].clear()
    for u in sel["undrawable"]:
        ctx = ", ".join(u["info"]["context"]) or "none"
        if u.get("implied_by"):
            NOTES.append(f"{u['info']['name']} is part of the {u['implied_by']} story but cannot be drawn ({u['info']['why']}); explain it in text rather than showing it lit")
            continue
        WARN.append(f"cannot draw {u['info']['name']} ({u['info']['why']}). Do not claim it is lit. Show context ({ctx}) and explain it in text, or use an `art` slide")
    for k in sel["unknown"]:
        WARN.append(f"unknown muscle/region name {k!r}: check scripts/anatomy.py lookup, or use an `art` slide")
    for k in sel["missing"]:
        WARN.append(f"{k} is not drawable in the {sel['atlas']} atlas; the figure will not light it")
    if not sel["parts"] and not sel["joints"]:
        WARN.append("nothing in this post can be highlighted on the body figure; use art slides or supply figure_image")
    return sel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("content")
    ap.add_argument("--out", default="carousel_out")
    a = ap.parse_args()
    data = json.load(open(a.content, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(a.content))
    for sl in data.get("slides", []):
        if sl.get("art_file") and not os.path.isabs(sl["art_file"]):
            sl["art_file"] = os.path.join(base, sl["art_file"])
        if sl.get("figure_image") and not os.path.isabs(sl["figure_image"]):
            sl["figure_image"] = os.path.join(base, sl["figure_image"])
    if data.get("figure_image") and not os.path.isabs(data["figure_image"]):
        data["figure_image"] = os.path.join(base, data["figure_image"])
    register_fonts()
    br = load_brand(data)
    slides = data.get("slides", [])
    if not slides:
        sys.exit("No slides in JSON")
    regions = data.get("region") or data.get("regions")
    data_fig["image"] = data.get("figure_image")
    plan = plan_figure(data, regions)
    os.makedirs(a.out, exist_ok=True)
    slug = "".join(ch.lower() if ch.isalnum() else "-" for ch in data.get("topic", "carousel")).strip("-")
    slug = "-".join(p for p in slug.split("-") if p) or "carousel"
    pdf = os.path.join(a.out, f"{slug}.pdf")
    c = canvas.Canvas(pdf, pagesize=(W, H))
    c.setTitle(data.get("topic", "Carousel")); c.setAuthor(br.get("handle") or br["series"])
    n = len(slides)
    for i, s in enumerate(slides, 1):
        t = s.get("type")
        if t not in TYPES:
            sys.exit(f"Unknown slide type {t!r}; use one of {sorted(TYPES)}")
        s.setdefault("_regions", regions)
        # 2d / 3d / both. "both": 3D for the hero slides, flat 2D where labels and comparisons must read clearly.
        mode = (s.get("figure_style") or data.get("figure_style") or "2d").lower()
        if mode not in ("2d", "3d", "both"):
            sys.exit(f"figure_style must be 2d, 3d or both, not {mode!r}")
        ZA.STYLE = ("3d" if t in ("cover", "takeaway", "facts", "bigtext", "points") else "2d") if mode == "both" else mode
        if ZA.STYLE == "3d" and not FIG["z"]:
            WARN.append(f"slide {i}: no 3D art for this figure, drawn in 2D")
        if t == "cover":
            ser = data.get("series") or {}
            if isinstance(ser, dict) and ser.get("part") and ser.get("of"):
                s.setdefault("kicker", f"{ser.get('name') or data.get('kind', 'Body')} {ser['part']}/{ser['of']}")
            else:
                s.setdefault("kicker", f"{data.get('kind', 'Body')} decoded")
            s.setdefault("title", data.get("topic", ""))
        TYPES[t](c, br, s, i, n)
        c.showPage()
    c.save()
    pngdir = os.path.join(a.out, "slides")
    shutil.rmtree(pngdir, ignore_errors=True)
    ok = export_pngs(pdf, pngdir)
    if ok:
        z = os.path.join(a.out, f"{slug}-slides.zip")
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
            for f in sorted(os.listdir(pngdir)):
                zf.write(os.path.join(pngdir, f), f)
    cap = [data.get("caption", "").strip()]
    tags = data.get("hashtags") or []
    if len(tags) > 5:
        WARN.append(f"{len(tags)} hashtags; Instagram now works best with 3-5 (extra ones add noise)")
    if n > 10:
        NOTES.append(f"{n} slides: engagement data shows 4-10 slides do best; keep going only if every slide earns its place")
    if data.get("hashtags"):
        cap += ["", " ".join(h if h.startswith("#") else "#" + h for h in data["hashtags"])]
    sp = data.get("story_poll")
    if sp:
        cap += ["", "--- Story sticker idea ---", f"Poll/question: {sp.get('question', '')}",
                "Options: " + " / ".join(sp.get("options", []))]
    if FIG.get("z"):
        cap += ["", "Anatomy art: " + ZA.CREDIT + ". Shared under CC BY-SA 4.0."]
    elif plan is not None and FIG["engine"] == "atlas":
        cap += ["", "Anatomy art: " + ATL.CREDITS[FIG["atlas"]] + "."]
    for line in data.get("extra_credits") or []:   # downloaded art: caption only, never on a slide
        cap += ["", str(line)]
    open(os.path.join(a.out, "caption.txt"), "w", encoding="utf-8").write("\n".join(cap).strip() + "\n")
    alts = []
    for i, sl in enumerate(slides, 1):
        prob = alt_problem(sl)
        if prob:
            WARN.append(f"slide {i} ({sl.get('type')}) {prob}; write one that names what is lit or shown (map, spotlight, art and compare slides need it)")
        alts.append(f"Slide {i}: " + (hand_alt(sl) or auto_alt(sl, data)))
    open(os.path.join(a.out, "alt-text.txt"), "w", encoding="utf-8").write("\n".join(alts) + "\n")
    print(f"PDF: {pdf}  ({n} slides, {W}x{H})")
    if ok:
        print(f"PNGs: {pngdir}")
    for w in dict.fromkeys(WARN):
        print("WARN:", w)
    for w in dict.fromkeys(NOTES):
        print("NOTE:", w)


if __name__ == "__main__":
    main()
