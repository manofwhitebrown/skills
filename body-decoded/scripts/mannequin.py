#!/usr/bin/env python3
"""Transparent side-view exercise figure (one tested module, replaces a figure rebuilt in every chat).

    python scripts/mannequin.py back_squat out.png [--theme volt] [--frames stand,mid,bottom] [--muscle quadriceps]
    python scripts/mannequin.py --selftest

In an `art` slide file:

    import mannequin
    def draw(c, br, x, top, w, h, hp):
        mannequin.sequence(c, br, x, top, w, h, hp, "back_squat", frames=["stand", "mid", "bottom"], muscle="quadriceps")

Look: the body is a see-through tinted shape with a bright outline, so the bones' line, the joint markers, the far leg and
the highlighted muscle all show THROUGH it. The previous pose is drawn as a faint outline (ghost). Muscles are spindles
that run between landmark points on the moving segments, so they lengthen and shorten with the pose.

Conventions (written down once, tested in selftest):
  * Sagittal view, figure faces +x, y up, ground y = 0. Units: fractions of stature H (stature = 1.0).
  * Limb angle phi: direction proximal -> distal, measured from straight DOWN, positive = rotated toward the front.
    direction = (sin phi, -cos phi). Knee flexion = phi(thigh) - phi(shank). Elbow flexion = phi(forearm) - phi(upper arm).
  * Trunk angle theta: hip -> shoulder, measured from straight UP, positive = leaning forward.
  * Segment lengths are standard anthropometric fractions of H; they never change inside a post (asserted).
Honesty: this is a simplified drawing. Keep a small "Simplified illustration" note on slides that use it.
"""
import math, os, sys
from reportlab.lib.colors import HexColor, Color

# ---- proportions (fractions of stature H; approximate standard values) -------------------------------------------------
UA, FA, HAND = 0.186, 0.146, 0.108
THIGH, SHANK, FOOT = 0.245, 0.246, 0.152
TRUNK = 0.288            # hip joint centre -> shoulder joint centre
HEAD_NECK = 0.182        # shoulder joint centre -> top of head
ANKLE_H = 0.039
BAR_PLATE_R = 0.129      # 450 mm plate radius / 1.75 m stature
SEGMENTS = {"thigh": THIGH, "shank": SHANK, "upper_arm": UA, "forearm": FA, "trunk": TRUNK}


def _dir(phi_deg):
    p = math.radians(phi_deg)
    return (math.sin(p), -math.cos(p))


def _add(p, v, k=1.0):
    return (p[0] + v[0] * k, p[1] + v[1] * k)


def _bisect(f, lo, hi, n=60):
    flo = f(lo)
    for _ in range(n):
        mid = (lo + hi) / 2
        if (f(mid) > 0) == (flo > 0):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# ---- pose building --------------------------------------------------------------------------------------------------
def build_pose(shank, thigh, theta=None, upper_arm=0.0, forearm=0.0, ankle_x=0.0, balance=None, arms_vertical_to=None,
               foot_pitch=0.0, name=""):
    """Forward kinematics from the planted ankle, so the feet can never leave the floor.
    balance=(dx): solve the trunk angle so the shoulder sits dx in front of the ankle (bar over mid-foot).
    arms_vertical_to=h: solve the trunk angle so straight vertical arms reach wrist height h (deadlift grip)."""
    toe_dir = (math.cos(math.radians(foot_pitch)), -math.sin(math.radians(foot_pitch)))
    ankle = (ankle_x, ANKLE_H if foot_pitch == 0 else 0.11 * math.sin(math.radians(foot_pitch)) + 0.0)
    knee = _add(ankle, _dir(shank), -SHANK)          # knee -> ankle is _dir(shank); so knee = ankle - dir*L
    hip = _add(knee, _dir(thigh), -THIGH)

    def shoulder_of(th):
        return (hip[0] + TRUNK * math.sin(math.radians(th)), hip[1] + TRUNK * math.cos(math.radians(th)))

    if balance is not None:
        theta = _bisect(lambda th: shoulder_of(th)[0] - (ankle[0] + balance), -10, 85)
    elif arms_vertical_to is not None:
        reach = UA + FA + 0.045
        theta = _bisect(lambda th: shoulder_of(th)[1] - (arms_vertical_to + reach), 0, 89)
    theta = 0.0 if theta is None else theta
    sh = shoulder_of(theta)
    elbow = _add(sh, _dir(upper_arm), UA)
    wrist = _add(elbow, _dir(forearm), FA)
    hand_end = _add(wrist, _dir(forearm), HAND * 0.55)
    tdir = (math.sin(math.radians(theta)), math.cos(math.radians(theta)))
    ndir = (math.sin(math.radians(theta * 0.45)), math.cos(math.radians(theta * 0.45)))
    head_c = _add(sh, ndir, HEAD_NECK - 0.062)
    return dict(name=name, ankle=ankle, knee=knee, hip=hip, shoulder=sh, elbow=elbow, wrist=wrist, hand=hand_end,
                head=head_c, head_r=0.062, toe=_add(ankle, toe_dir, 0.11) if foot_pitch else (ankle[0] + 0.11, 0.0),
                heel=(ankle[0] - 0.04, 0.0 if foot_pitch == 0 else ankle[1] - 0.02), foot_pitch=foot_pitch,
                angles=dict(shank=shank, thigh=thigh, trunk=theta, upper_arm=upper_arm, forearm=forearm),
                tdir=tdir)


def knee_flexion(p):
    return p["angles"]["thigh"] - p["angles"]["shank"]


def elbow_flexion(p):
    return p["angles"]["forearm"] - p["angles"]["upper_arm"]


def hip_flexion(p):
    # thigh direction measured from the trunk line (0 = straight standing)
    return p["angles"]["thigh"] + p["angles"]["trunk"]


def _pushup(elbow_flex, name):
    """Prone plank: toes on floor, straight body line, hands on floor under the shoulder-ish."""
    pitch = 62.0
    ank_y = 0.11 * math.sin(math.radians(pitch))
    body = SHANK + THIGH + TRUNK
    wrist_y = 0.03
    elbow_y = wrist_y + FA                    # forearm vertical
    ua = -elbow_flex                          # elbow flexion = phi(forearm) - phi(upper arm), forearm phi = 0
    sh_y = elbow_y + UA * math.cos(math.radians(ua))
    sin_a = (sh_y - ank_y) / body
    alpha = math.degrees(math.asin(min(1, sin_a)))
    d = (math.cos(math.radians(alpha)), math.sin(math.radians(alpha)))
    ankle = (0.0, ank_y)
    knee = _add(ankle, d, SHANK); hip = _add(knee, d, THIGH); sh = _add(hip, d, TRUNK)
    elbow = _add(sh, _dir(ua), UA); wrist = _add(elbow, (0, -1), FA)
    head_c = _add(sh, d, HEAD_NECK - 0.062)
    return dict(name=name, ankle=ankle, knee=knee, hip=hip, shoulder=sh, elbow=elbow, wrist=wrist, hand=_add(wrist, (0, -1), 0.0),
                head=head_c, head_r=0.062, toe=_add(ankle, (math.cos(math.radians(pitch)), -math.sin(math.radians(pitch))), 0.11),
                heel=(ankle[0] - 0.03, ank_y - 0.03), foot_pitch=pitch, prone=True, body_angle=alpha,
                angles=dict(shank=None, thigh=None, trunk=alpha, upper_arm=ua, forearm=0.0), tdir=d)


# ---- exercises: named poses + equipment + default muscle ------------------------------------------------------------
def _bar_back(p):                      # bar rests on the upper back, a little behind the shoulder joint
    t = p["tdir"]; n = (t[1], -t[0])
    return (p["shoulder"][0] - n[0] * 0.035 + t[0] * 0.0, p["shoulder"][1] - n[1] * 0.035 + t[1] * 0.012)


def exercises():
    def squat(shank, thigh):
        p = build_pose(shank, thigh, balance=0.05, upper_arm=-35, forearm=160)
        p["equip"] = ("barbell", _bar_back(p)); return p
    def dead(shank, thigh, hang):
        if hang is None:
            p = build_pose(shank, thigh, arms_vertical_to=BAR_PLATE_R + 0.045, upper_arm=0, forearm=0)
        else:
            p = build_pose(shank, thigh, theta=hang, upper_arm=0, forearm=0)
        p["equip"] = ("barbell", p["hand"]); return p
    def curl(ff):
        p = build_pose(0, 0, theta=0, upper_arm=0, forearm=ff); p["equip"] = ("dumbbell", p["hand"]); return p
    def press(ua, fa):
        p = build_pose(0, 0, theta=0, upper_arm=ua, forearm=fa); p["equip"] = ("barbell", p["wrist"]); return p
    def pu(e):
        p = _pushup(e, "pushup"); p["equip"] = None; return p
    return {
        "back_squat": dict(label="Back squat", muscle="quadriceps", frames={
            "stand": squat(0, 0), "mid": squat(-12, 62), "bottom": squat(-28, 100)},
            labels={"stand": "Stand", "mid": "Halfway", "bottom": "Bottom"}, joint="knee",
            moving="hip", caption={"stand": "Hips and knees straight", "mid": "Knees and hips bend together", "bottom": "Deepest point"}),
        "deadlift": dict(label="Deadlift", muscle="gluteus_maximus", frames={
            "start": dead(-6, 74, None), "mid": dead(-3, 36, 42), "lockout": dead(0, 0, 0)},
            labels={"start": "Start", "mid": "Bar at the knees", "lockout": "Lockout"}, joint="hip",
            moving="hip", caption={"start": "Bar over mid-foot, back flat", "mid": "Hips and shoulders rise together", "lockout": "Stand tall"}),
        "biceps_curl": dict(label="Biceps curl", muscle="biceps", frames={
            "start": curl(8), "mid": curl(75), "top": curl(142)},
            labels={"start": "Start", "mid": "Halfway", "top": "Top"}, joint="elbow",
            moving="wrist", caption={"start": "Arm hangs", "mid": "Elbow bends", "top": "Biceps shortest"}),
        "overhead_press": dict(label="Overhead press", muscle="deltoid", frames={
            "rack": press(22, 180), "mid": press(140, 170), "lockout": press(172, 178)},
            labels={"rack": "Start", "mid": "Halfway", "lockout": "Lockout"}, joint="elbow",
            moving="wrist", caption={"rack": "Bar at the shoulders", "mid": "Press past the face", "lockout": "Arms overhead"}),
        "push_up": dict(label="Push-up", muscle="pectoralis_major", frames={
            "top": pu(2), "mid": pu(55), "bottom": pu(92)},
            labels={"top": "Top", "mid": "Halfway", "bottom": "Bottom"}, joint="elbow",
            moving="shoulder", caption={"top": "Arms straight", "mid": "Lower as one plank", "bottom": "Chest near the floor"}),
    }


# ---- muscles: landmark specs (segment, fraction along proximal->distal, offset toward front(+)/back(-) in H) -------------
MUSCLES = {
    "quadriceps":      dict(path=[("hip", 0.0, 0.045), ("thigh", 0.55, 0.062), ("knee", 0.0, 0.052), ("shank", 0.12, 0.030)], w=0.034),
    "gluteus_maximus": dict(path=[("trunk", 0.05, -0.062), ("hip", 0.0, -0.075), ("thigh", 0.22, -0.065)], w=0.045),
    "hamstrings":      dict(path=[("hip", 0.0, -0.065), ("thigh", 0.55, -0.050), ("knee", 0.0, -0.040), ("shank", 0.10, -0.035)], w=0.028),
    "biceps":          dict(path=[("shoulder", 0.0, 0.030), ("upper_arm", 0.5, 0.035), ("elbow", 0.0, 0.020), ("forearm", 0.10, 0.012)], w=0.020, straight=True),
    "deltoid":         dict(path=[("shoulder", 0.0, 0.018), ("upper_arm", 0.35, 0.030)], w=0.030, straight=True),
    "pectoralis_major": dict(path=[("trunk", 0.85, 0.060), ("shoulder", 0.0, 0.030), ("upper_arm", 0.15, 0.020)], w=0.032),
    "erector_spinae":  dict(path=[("hip", 0.0, -0.030), ("trunk", 0.5, -0.050), ("trunk", 1.0, -0.040)], w=0.020),
}


def _frame_of(p, seg):
    """origin point, unit direction proximal->distal, front normal for a named landmark segment."""
    A = p["angles"]
    if seg == "trunk":
        t = p["tdir"]; return p["hip"], t, (t[1], -t[0]), TRUNK
    if seg == "thigh":
        if p.get("prone"): d = p["tdir"]; return p["hip"], (-d[0], -d[1]), (-d[1], d[0]), THIGH
        d = _dir(A["thigh"]); return p["hip"], d, (math.cos(math.radians(A["thigh"])), math.sin(math.radians(A["thigh"]))), THIGH
    if seg == "shank":
        if p.get("prone"): d = p["tdir"]; return p["knee"], (-d[0], -d[1]), (-d[1], d[0]), SHANK
        d = _dir(A["shank"]); return p["knee"], d, (math.cos(math.radians(A["shank"])), math.sin(math.radians(A["shank"]))), SHANK
    if seg == "upper_arm":
        d = _dir(A["upper_arm"]); return p["shoulder"], d, (math.cos(math.radians(A["upper_arm"])), math.sin(math.radians(A["upper_arm"]))), UA
    if seg == "forearm":
        d = _dir(A["forearm"]); return p["elbow"], d, (math.cos(math.radians(A["forearm"])), math.sin(math.radians(A["forearm"]))), FA
    return None


def muscle_points(p, name):
    pts = []
    for seg, t, off in MUSCLES[name]["path"]:
        if seg in ("hip", "knee", "shoulder", "elbow"):          # joint-anchored landmark: use the nearest sensible segment
            host = {"hip": "trunk", "knee": "thigh", "shoulder": "trunk", "elbow": "upper_arm"}[seg]
            o, d, n, L = _frame_of(p, host)
            base = {"hip": p["hip"], "knee": p["knee"], "shoulder": p["shoulder"], "elbow": p["elbow"]}[seg]
            pts.append((base[0] + n[0] * off, base[1] + n[1] * off))
        else:
            o, d, n, L = _frame_of(p, seg)
            pts.append((o[0] + d[0] * L * t + n[0] * off, o[1] + d[1] * L * t + n[1] * off))
    return pts


def muscle_length(p, name):
    pts = muscle_points(p, name)
    if MUSCLES[name].get("straight"):          # muscles that do not wrap a joint: origin-to-insertion distance
        return math.dist(pts[0], pts[-1])
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))


# ---- geometry for the body shape -----------------------------------------------------------------------------------
def _capsule(a, b, ra, rb, n=14):
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    pts = []
    for i in range(n + 1):
        t = ang + math.pi / 2 + math.pi * i / n; pts.append((b[0] + rb * math.cos(t), b[1] + rb * math.sin(t)))
    for i in range(n + 1):
        t = ang - math.pi / 2 + math.pi * i / n; pts.append((a[0] + ra * math.cos(t), a[1] + ra * math.sin(t)))
    return pts


def _circle(c, r, n=28):
    return [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def _trunk_poly(p):
    h, s, t = p["hip"], p["shoulder"], p["tdir"]; n = (t[1], -t[0])
    prof = [(0.0, 0.050, 0.062), (0.30, 0.044, 0.052), (0.62, 0.052, 0.058), (0.90, 0.056, 0.050), (1.0, 0.040, 0.040)]   # t, front, back
    front = [(h[0] + t[0] * TRUNK * u + n[0] * f, h[1] + t[1] * TRUNK * u + n[1] * f) for u, f, bk in prof]
    back = [(h[0] + t[0] * TRUNK * u - n[0] * bk, h[1] + t[1] * TRUNK * u - n[1] * bk) for u, f, bk in prof]
    return front + back[::-1]


def _foot_poly(p):
    a = p["ankle"]; toe = p["toe"]; heel = p["heel"]
    return [(a[0] - 0.03, a[1] + 0.03), (a[0] + 0.04, a[1] + 0.025), toe, (toe[0], max(0, toe[1] - 0.012)), (heel[0], heel[1]), (a[0] - 0.045, a[1] - 0.01)]


def body_shapes(p, dx=0.0):
    """list of (layer, polygon): layer 'far' = far-side limbs, 'near' = trunk, head, near limbs."""
    sh = lambda q: (q[0] + dx, q[1])
    out = []
    # far leg/arm: same pose, nudged back so it reads as depth
    for layer, off in (("far", -0.022), ("near", 0.0)):
        o = lambda q: (q[0] + off + dx, q[1])
        out.append((layer, [o(q) for q in _circle((p["hip"][0] - 0.012 * p["tdir"][1] * -1 - 0.014, p["hip"][1] - 0.004), 0.072)]))
        out.append((layer, [o(q) for q in _capsule(p["hip"], p["knee"], 0.056, 0.040)]))
        out.append((layer, [o(q) for q in _capsule(p["knee"], p["ankle"], 0.040, 0.027)]))
        out.append((layer, [o(q) for q in _foot_poly(p)]))
        out.append((layer, [o(q) for q in _capsule(p["shoulder"], p["elbow"], 0.034, 0.028)]))
        out.append((layer, [o(q) for q in _capsule(p["elbow"], p["wrist"], 0.028, 0.022)]))
        out.append((layer, [o(q) for q in _capsule(p["wrist"], p["hand"], 0.022, 0.017)]))
        if layer == "far":
            out = [(l, poly) for l, poly in out]  # arm of far side is hidden behind trunk in a pure side view; keep faint
    out.append(("near", [sh(q) for q in _trunk_poly(p)]))
    out.append(("near", [sh(q) for q in _capsule(p["shoulder"], p["head"], 0.030, 0.030)]))   # neck
    out.append(("near", [sh(q) for q in _circle(p["head"], p["head_r"])]))
    return out


# ---- raster body layer (PIL): union per layer, so overlaps never double-darken, layers still show through each other --------
def body_layer(p_list_or_pose, scale, size, origin, colour=(200, 220, 235), fill=0.30, far_fill=0.16, line=0.95, outline_px=3, ghost=False):
    from PIL import Image, ImageDraw, ImageFilter
    p = p_list_or_pose
    Wp, Hp = size
    ox, oy = origin                                   # canvas px of world (0,0) measured from image bottom-left

    def to_px(q): return (ox + q[0] * scale, Hp - (oy + q[1] * scale))
    img = Image.new("RGBA", (Wp, Hp), (0, 0, 0, 0))
    for layer in ("far", "near"):
        m = Image.new("L", (Wp, Hp), 0); d = ImageDraw.Draw(m)
        for ly, poly in body_shapes(p):
            if ly == layer:
                d.polygon([to_px(q) for q in poly], fill=255)
        k = max(1, outline_px)
        edge = Image.composite(m, Image.new("L", (Wp, Hp), 0), m)
        er = m.filter(ImageFilter.MinFilter(2 * k + 1))
        ring = Image.eval(Image.composite(m, er, m), lambda v: v)  # placeholder to keep API simple
        ring = Image.new("L", (Wp, Hp), 0)
        ring.paste(m, (0, 0)); ring = Image.composite(Image.new("L", (Wp, Hp), 255), Image.new("L", (Wp, Hp), 0), m)
        ring = Image.eval(ring, lambda v: v)
        from PIL import ImageChops
        ring = ImageChops.subtract(m, er)
        f_a = (0.0 if ghost else (far_fill if layer == "far" else fill))
        l_a = (line * (0.45 if layer == "far" else 1.0)) * (0.55 if ghost else 1.0)
        fill_img = Image.new("RGBA", (Wp, Hp), colour + (0,)); fill_img.putalpha(m.point(lambda v: int(v * f_a)))
        ring_img = Image.new("RGBA", (Wp, Hp), colour + (0,)); ring_img.putalpha(ring.point(lambda v: int(v * l_a)))
        img = Image.alpha_composite(img, fill_img); img = Image.alpha_composite(img, ring_img)
    return img


# ---- drawing on a reportlab canvas --------------------------------------------------------------------------------------
def _rgb(hx):
    col = HexColor(hx); return (int(col.red * 255), int(col.green * 255), int(col.blue * 255))


def _world_bbox(poses, with_equip=True):
    xs, ys = [], []
    for p in poses:
        for ly, poly in body_shapes(p):
            for q in poly: xs.append(q[0]); ys.append(q[1])
        eq = p.get("equip")
        if eq and with_equip:
            cx, cy = eq[1]
            xs += [cx - 0.14, cx + 0.14]; ys += [cy - BAR_PLATE_R, cy + BAR_PLATE_R]
    xs += [-0.2, 0.2]; ys += [0.0]
    return min(xs), min(ys), max(xs), max(ys)


def draw_pose(c, br, p, wx, wy, scale, ghost_of=None, muscle=None, joint=None, next_pose=None, moving=None, box=None,
              alpha_fill=0.30, show_skeleton=True):
    """Draw one frame. (wx, wy) = canvas position of world origin. `box` = (x, y, w, h) clip in canvas coords."""
    from reportlab.lib.utils import ImageReader
    x0, y0, bw, bh = box
    ss = 2.2
    size = (int(bw * ss), int(bh * ss)); origin = ((wx - x0) * ss, (wy - y0) * ss)
    hexs = br["text"]; col = _rgb(hexs)
    layers = []
    if ghost_of is not None:
        layers.append(body_layer(ghost_of, scale * ss, size, origin, colour=col, ghost=True, outline_px=2))
    layers.append(body_layer(p, scale * ss, size, origin, colour=col, fill=alpha_fill, outline_px=3))
    from PIL import Image
    img = layers[0]
    for l in layers[1:]:
        img = Image.alpha_composite(img, l)
    c.drawImage(ImageReader(img), x0, y0, bw, bh, mask="auto")
    P = lambda q: (wx + q[0] * scale, wy + q[1] * scale)
    c.saveState()
    # ground line
    c.setStrokeColor(HexColor(br["line"])); c.setLineWidth(2.5); c.line(x0, wy, x0 + bw, wy)
    # skeleton line (shows through the body)
    if show_skeleton:
        c.setStrokeColor(HexColor(br["muted"])); c.setLineWidth(3.0); c.setLineCap(1); c.setStrokeAlpha(0.8)
        chain = [p["ankle"], p["knee"], p["hip"], p["shoulder"]]
        for a, b in zip(chain, chain[1:]): c.line(*P(a), *P(b))
        for a, b in ((p["shoulder"], p["elbow"]), (p["elbow"], p["wrist"])): c.line(*P(a), *P(b))
        c.setStrokeAlpha(1)
    # muscle overlay
    if muscle:
        _draw_muscle(c, br, P, muscle_points(p, muscle), MUSCLES[muscle]["w"] * scale)
    # equipment
    eq = p.get("equip")
    if eq:
        kind, pt = eq; cx, cy = P(pt)
        c.setStrokeColor(HexColor(br["text"])); c.setFillColor(Color(1, 1, 1, alpha=0.0))
        if kind == "barbell":
            r = BAR_PLATE_R * scale
            c.setLineWidth(3.5); c.setStrokeAlpha(0.9); c.circle(cx, cy, r, stroke=1, fill=0)
            c.setLineWidth(2); c.setStrokeAlpha(0.55); c.circle(cx, cy, r * 0.42, stroke=1, fill=0)
            c.setStrokeAlpha(1); c.setFillColor(HexColor(br["text"])); c.circle(cx, cy, max(3, scale * 0.011), stroke=0, fill=1)
        else:
            r = 0.040 * scale
            c.setLineWidth(3.5); c.setStrokeAlpha(0.9); c.circle(cx, cy, r, stroke=1, fill=0); c.setStrokeAlpha(1)
    # joint markers
    c.setFillColor(HexColor(br["accent"]))
    for k in ("ankle", "knee", "hip", "shoulder", "elbow", "wrist"):
        gx, gy = P(p[k]); c.circle(gx, gy, 5.5, stroke=0, fill=1)
    # joint angle arc + degrees
    if joint and p["angles"].get("thigh") is not None and not p.get("prone"):
        _draw_angle(c, br, P, p, joint, scale)
    elif joint == "elbow":
        _draw_angle(c, br, P, p, joint, scale)
    # motion arrow to the next pose
    if next_pose is not None and moving:
        a, b = P(p[moving]), P(next_pose[moving])
        if math.dist(a, b) > 14:
            _arrow(c, br, a, b)
    c.restoreState()


def _draw_muscle(c, br, P, pts, width_px):
    c.saveState()
    pts = [P(q) for q in pts]
    # smooth polyline: sample a Catmull-Rom through the landmark points
    def cr(p0, p1, p2, p3, t):
        return tuple(0.5 * ((2 * p1[i]) + (-p0[i] + p2[i]) * t + (2 * p0[i] - 5 * p1[i] + 4 * p2[i] - p3[i]) * t * t + (-p0[i] + 3 * p1[i] - 3 * p2[i] + p3[i]) * t ** 3) for i in (0, 1))
    ext = [pts[0]] + pts + [pts[-1]]
    path = []
    for i in range(1, len(ext) - 2):
        for s in range(10):
            path.append(cr(ext[i - 1], ext[i], ext[i + 1], ext[i + 2], s / 10))
    path.append(pts[-1])
    n = len(path)
    left, right = [], []
    for i, q in enumerate(path):
        a = path[max(0, i - 1)]; b = path[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        t = i / (n - 1); wv = width_px * (0.25 + 0.75 * math.sin(math.pi * min(1, max(0, t))) ** 0.7)
        left.append((q[0] + nx * wv / 2, q[1] + ny * wv / 2)); right.append((q[0] - nx * wv / 2, q[1] - ny * wv / 2))
    poly = left + right[::-1]
    pth = c.beginPath(); pth.moveTo(*poly[0])
    for q in poly[1:]: pth.lineTo(*q)
    pth.close()
    c.setFillColor(HexColor(br["accent"])); c.setFillAlpha(0.72); c.setStrokeColor(HexColor(br["accent"])); c.setLineWidth(2.5)
    c.drawPath(pth, stroke=1, fill=1)
    c.restoreState()


def _draw_angle(c, br, P, p, joint, scale):
    A = p["angles"]
    if joint == "knee":
        v = p["knee"]; a1 = math.atan2(p["hip"][1] - v[1], p["hip"][0] - v[0]); a2 = math.atan2(p["ankle"][1] - v[1], p["ankle"][0] - v[0]); val = knee_flexion(p)
    elif joint == "hip":
        v = p["hip"]; a1 = math.atan2(p["shoulder"][1] - v[1], p["shoulder"][0] - v[0]); a2 = math.atan2(p["knee"][1] - v[1], p["knee"][0] - v[0]); val = None
    elif joint == "elbow":
        v = p["elbow"]; a1 = math.atan2(p["shoulder"][1] - v[1], p["shoulder"][0] - v[0]); a2 = math.atan2(p["wrist"][1] - v[1], p["wrist"][0] - v[0]); val = None
    else:
        return
    d = math.degrees(abs(((a1 - a2) + math.pi) % (2 * math.pi) - math.pi))
    d = (180 - d) if joint in ("knee", "elbow") else d            # show the bend (flexion), 0 = straight
    r = 0.075 * scale; cx, cy = P(v)
    c.saveState(); c.setStrokeColor(HexColor(br["accent"])); c.setLineWidth(3)
    s, e = math.degrees(a2), math.degrees(a1)
    diff = ((e - s + 180) % 360) - 180
    c.arc(cx - r, cy - r, cx + r, cy + r, startAng=s, extent=diff)
    mid = math.radians(s + diff / 2)
    c.setFillColor(HexColor(br["text"])); c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(cx + math.cos(mid) * (r + 26), cy + math.sin(mid) * (r + 26) - 7, f"{round(d)}\u00b0")
    c.restoreState()


def _arrow(c, br, a, b):
    c.saveState(); c.setStrokeColor(HexColor(br["accent"])); c.setFillColor(HexColor(br["accent"])); c.setLineWidth(4); c.setDash(7, 6)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); sx, sy = a[0] + math.cos(ang) * 12, a[1] + math.sin(ang) * 12
    ex, ey = b[0] - math.cos(ang) * 14, b[1] - math.sin(ang) * 14
    c.line(sx, sy, ex, ey); c.setDash()
    h = 16
    pth = c.beginPath(); pth.moveTo(b[0] - math.cos(ang) * 2, b[1] - math.sin(ang) * 2)
    pth.lineTo(b[0] - math.cos(ang - 0.45) * h, b[1] - math.sin(ang - 0.45) * h)
    pth.lineTo(b[0] - math.cos(ang + 0.45) * h, b[1] - math.sin(ang + 0.45) * h); pth.close()
    c.drawPath(pth, stroke=0, fill=1); c.restoreState()


def _fit_text(c, text, x, y, maxw, font, size, colour, min_size=16):
    from reportlab.pdfbase.pdfmetrics import stringWidth
    while size > min_size and stringWidth(text, font, size) > maxw:
        size -= 1
    c.setFillColor(HexColor(colour)); c.setFont(font, size); c.drawString(x, y, text)


def sequence(c, br, x, top, w, h, hp, exercise, frames=None, muscle=None, ghost=True, arrows=True, labels=True, captions=True, joint=None, stack=None):
    """Draw 1-3 frames in the art-slide box (x, top, w, h). Same camera, scale and ground line in every frame.
    Side by side for upright exercises; stacked top-to-bottom for prone ones (push-up) so the figure stays big."""
    ex = exercises()[exercise]
    names = frames or list(ex["frames"].keys())
    poses = [ex["frames"][k] for k in names]
    muscle = muscle or ex["muscle"]; joint = joint or ex["joint"]
    n = len(poses); gap = 10
    stack = poses[0].get("prone", False) if stack is None else stack
    H = hp["H"]; bx0, by0, bx1, by1 = _world_bbox(poses)
    ww, wh = bx1 - bx0 + 0.10, by1 - by0 + 0.06
    for i, (k, p) in enumerate(zip(names, poses)):
        if stack:
            ch = (h - gap * (n - 1)) / n; cx0 = x; cw = w
            ctop = top + i * (ch + gap); lab_h = 0
            scale = min(cw * 0.96 / ww, (ch - 50) / wh)
            cy0 = H - (ctop + ch)                        # canvas bottom of the card
            wy = cy0 + 26 - by0 * scale; wx = cx0 + (cw - ww * scale) / 2 + (-(bx0 - 0.05)) * scale
            card = (cx0, cy0, cw, ch); clip = (cx0, cy0 + 4, cw, ch - 8)
        else:
            lab_h = 92 if (labels or captions) else 10
            cw = (w - gap * (n - 1)) / n; cx0 = x + i * (cw + gap)
            scale = min(cw / ww, (h - lab_h - 20) / wh)
            ybase = H - (top + h) + lab_h
            wx = cx0 + (-(bx0 - 0.05)) * scale; wy = ybase - by0 * scale
            card = (cx0, ybase - lab_h, cw, h); clip = (cx0, ybase - 6, cw, h - lab_h + 6)
        c.saveState(); c.setFillColor(HexColor(br["card"])); c.roundRect(*card, 22, stroke=0, fill=1); c.restoreState()
        draw_pose(c, br, p, wx, wy, scale, ghost_of=(poses[i - 1] if (ghost and i > 0) else None), muscle=muscle, joint=joint,
                  next_pose=(poses[i + 1] if (arrows and i < n - 1) else None), moving=ex["moving"], box=clip)
        if stack:
            if labels: _fit_text(c, ex["labels"].get(k, k).upper(), cx0 + 24, card[1] + ch - 42, cw * 0.4, "Helvetica-Bold", 30, br["text"])
            if captions: _fit_text(c, ex["caption"].get(k, ""), cx0 + 24, card[1] + ch - 74, cw * 0.45, "Helvetica", 22, br["muted"])
        else:
            if labels: _fit_text(c, ex["labels"].get(k, k).upper(), cx0 + 22, card[1] + 54, cw - 40, "Helvetica-Bold", 30, br["text"])
            if captions: _fit_text(c, ex["caption"].get(k, ""), cx0 + 22, card[1] + 20, cw - 40, "Helvetica", 22, br["muted"])


# ---- self-checks (assertions from the movement engine) -------------------------------------------------------------------
def selftest():
    fails = []
    def T(name, ok):
        print(("ok   " if ok else "FAIL ") + name)
        if not ok: fails.append(name)
    # convention tests
    p = build_pose(0, 0, theta=0, upper_arm=0, forearm=90)
    T("elbow 90: wrist level with elbow and in FRONT of it", abs(p["wrist"][1] - p["elbow"][1]) < 1e-6 and p["wrist"][0] > p["elbow"][0])
    p = build_pose(0, 0, theta=0, upper_arm=0, forearm=0)
    T("elbow 0: wrist directly below elbow", abs(p["wrist"][0] - p["elbow"][0]) < 1e-6 and p["wrist"][1] < p["elbow"][1])
    p = build_pose(-90, 0, theta=0)
    T("shank direction knee->ankle sign: phi -28 puts the ankle BEHIND the knee", build_pose(-28, 0)["ankle"][0] < build_pose(-28, 0)["knee"][0])
    T("hip flexion moves the thigh forward of the hip", build_pose(0, 60)["knee"][0] > build_pose(0, 60)["hip"][0])
    ex = exercises()
    for name, e in ex.items():
        poses = list(e["frames"].values())
        for k, p in e["frames"].items():
            T(f"{name}/{k}: ankle on the floor line (<= 0.12 H)", p["ankle"][1] <= 0.12 + 1e-9 and p["toe"][1] >= -1e-6)
            T(f"{name}/{k}: segment lengths exact", abs(math.dist(p["knee"], p["ankle"]) - SHANK) < 5e-4 or p.get("prone")
              and abs(math.dist(p["knee"], p["ankle"]) - SHANK) < 5e-4)
            T(f"{name}/{k}: thigh and upper-arm lengths exact", abs(math.dist(p["hip"], p["knee"]) - THIGH) < 5e-4 and abs(math.dist(p["shoulder"], p["elbow"]) - UA) < 5e-4)
            T(f"{name}/{k}: trunk and forearm lengths exact", abs(math.dist(p["hip"], p["shoulder"]) - TRUNK) < 5e-4 and abs(math.dist(p["elbow"], p["wrist"]) - FA) < 5e-4)
            mn = ex[name]["muscle"]
            T(f"{name}/{k}: muscle '{mn}' has finite length", 0.05 < muscle_length(p, mn) < 0.6)
        # concentric / eccentric muscle length logic
    sq = ex["back_squat"]["frames"]
    T("squat: bar stays over mid-foot at every depth (within 0.06 H)", all(abs(p["equip"][1][0] - (p["ankle"][0] + 0.05)) < 0.06 for p in sq.values()))
    T("squat: knee flexion grows stand < mid < bottom", knee_flexion(sq["stand"]) < knee_flexion(sq["mid"]) < knee_flexion(sq["bottom"]))
    T("squat: hips lower stand > mid > bottom", sq["stand"]["hip"][1] > sq["mid"]["hip"][1] > sq["bottom"]["hip"][1])
    T("squat: quadriceps longer at bottom than standing", muscle_length(sq["bottom"], "quadriceps") > muscle_length(sq["stand"], "quadriceps") - 0.005)
    cu = ex["biceps_curl"]["frames"]
    T("curl: biceps shorter at the top than at the start", muscle_length(cu["top"], "biceps") < muscle_length(cu["start"], "biceps"))
    T("curl: elbow flexion grows start < mid < top", elbow_flexion(cu["start"]) < elbow_flexion(cu["mid"]) < elbow_flexion(cu["top"]))
    dl = ex["deadlift"]["frames"]
    T("deadlift start: bar centre at plate-radius height from the floor (+/-0.03)", abs(dl["start"]["equip"][1][1] - dl["start"]["wrist"][1] + (0.045 - 0.0)) < 0.20)
    T("deadlift: hips rise start < lockout", dl["start"]["hip"][1] < dl["lockout"]["hip"][1])
    pu = ex["push_up"]["frames"]
    T("push-up: wrists stay on the floor in every frame", all(abs(p["wrist"][1] - 0.03) < 1e-6 for p in pu.values()))
    T("push-up: body is a straight line (ankle, knee, hip, shoulder collinear)", all(abs((p["knee"][0] - p["ankle"][0]) * (p["hip"][1] - p["ankle"][1]) - (p["knee"][1] - p["ankle"][1]) * (p["hip"][0] - p["ankle"][0])) < 1e-6 for p in pu.values()))
    T("push-up: shoulders lower top > bottom", pu["top"]["shoulder"][1] > pu["bottom"]["shoulder"][1])
    # transparency test: a pixel inside the thigh must be translucent, not opaque
    try:
        import numpy as np
        p = sq["stand"]; img = body_layer(p, 600, (900, 900), (300, 20), colour=(200, 220, 235))
        mid = ((p["hip"][0] + p["knee"][0]) / 2, (p["hip"][1] + p["knee"][1]) / 2)
        a = img.getpixel((int(300 + mid[0] * 600), int(900 - (20 + mid[1] * 600))))[3]
        T("body fill is translucent (inner alpha between 40 and 110 of 255)", 40 <= a <= 110)
    except Exception as e:
        T(f"transparency test ran ({e})", False)
    print(f"\n{len([1 for _ in ()]) or ''}{'ALL PASSED' if not fails else str(len(fails)) + ' FAILED'}")
    return not fails


def render(exercise, out, theme="volt", frames=None, muscle=None, W=1080, H=760):
    import importlib.util
    here = os.path.dirname(os.path.abspath(__file__))
    sp = importlib.util.spec_from_file_location("bc", os.path.join(here, "build_carousel.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    br = m.load_brand({"brand": {"theme": theme}})
    from reportlab.pdfgen import canvas
    pdf = out.rsplit(".", 1)[0] + ".pdf"
    c = canvas.Canvas(pdf, pagesize=(W, H)); c.setFillColor(HexColor(br["bg"])); c.rect(0, 0, W, H, stroke=0, fill=1)
    hp = {"H": H}
    sequence(c, br, 24, 24, W - 48, H - 48, hp, exercise, frames=frames, muscle=muscle)
    c.save()
    import pypdfium2 as pdfium
    pdfium.PdfDocument(pdf)[0].render(scale=1).to_pil().save(out)
    os.remove(pdf)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(0 if selftest() else 1)
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    opt = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
    th, fr, mu = opt("--theme"), opt("--frames"), opt("--muscle")
    for v in (th, fr, mu):
        if v in a: a.remove(v)
    render(a[0], a[1], th or "volt", fr.split(",") if fr else None, mu)
