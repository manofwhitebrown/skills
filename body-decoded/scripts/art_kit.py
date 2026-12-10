"""Reusable diagram builders for `art` slides: things the body figure cannot show (deep muscles, fibre layouts,
joint movement, origin/insertion, comparisons). Use inside an art file as:

    def draw(c, br, x, top, w, h, hp):
        kit = hp["kit"]
        kit.origin_insertion(x, top, w, h, origin="Shoulder blade", insertion="Radius (forearm)", muscle="Biceps", joint="Elbow")

All coordinates: x = left edge, top = px from the top of the page, w/h = box size. Everything is schematic: label it as a
simplified diagram in the slide text, never as exact anatomy.
"""
import math
from reportlab.lib.colors import HexColor, Color


def _mix(a, b, t):
    A, B = HexColor(a), HexColor(b)
    return Color(A.red + (B.red - A.red) * t, A.green + (B.green - A.green) * t, A.blue + (B.blue - A.blue) * t)


class ArtKit:
    def __init__(self, c, br, hp):
        self.c, self.br, self.hp = c, br, hp
        self.H = hp["H"]

    # -- primitives
    def Y(self, t):
        return self.H - t

    def text(self, s, x, top, w, size=26, color=None, font=None, align="left", max_h=120, min_size=18):
        hp = self.hp
        return hp["fit"](self.c, s, x, top, w, max_h, font or hp["MED"], size, min_size, color or self.br["text"], lead=1.2, align=align)

    def _bone(self, x, top, w, h, r=None, label=None):
        c, br = self.c, self.br
        r = r or min(w, h) / 2
        c.saveState(); c.setFillColor(_mix(br["muted"], br["bg"], .55)); c.setStrokeColor(_mix(br["muted"], br["bg"], .25)); c.setLineWidth(3)
        c.roundRect(x, self.Y(top + h), w, h, r, stroke=1, fill=1); c.restoreState()

    def _muscle(self, x0, y0, x1, y1, thick, tone=0):
        """Spindle-shaped muscle belly between two points (canvas coords y-up) with tendon ends."""
        c, br = self.c, self.br
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; nx, ny = -uy, ux
        t0, t1 = 0.18, 0.82
        p = c.beginPath()
        a = (x0 + ux * L * t0, y0 + uy * L * t0); b = (x0 + ux * L * t1, y0 + uy * L * t1)
        p.moveTo(*a)
        p.curveTo(a[0] + nx * thick * 1.1, a[1] + ny * thick * 1.1, b[0] + nx * thick * 1.1, b[1] + ny * thick * 1.1, *b)
        p.curveTo(b[0] - nx * thick * 1.1, b[1] - ny * thick * 1.1, a[0] - nx * thick * 1.1, a[1] - ny * thick * 1.1, *a)
        c.saveState()
        c.setStrokeColor(_mix(br["text"], br["bg"], .35)); c.setLineWidth(max(6, thick * .12)); c.setLineCap(1)
        c.line(x0, y0, a[0], a[1]); c.line(b[0], b[1], x1, y1)
        c.setFillColor(HexColor(br["accent"])); c.setStrokeColor(_mix(br["accent"], "#FFFFFF", .35)); c.setLineWidth(3)
        c.drawPath(p, stroke=1, fill=1); c.restoreState()

    # -- diagrams
    def origin_insertion(self, x, top, w, h, origin, insertion, muscle, joint=None):
        """Two bones, a joint between them and a muscle running across it. Origin = fixed end, insertion = moving end."""
        c, br = self.c, self.br
        cx = x + w * 0.36; bw = min(110, w * 0.2)
        top_b = top + h * 0.04; mid = top + h * 0.5; bone_h = h * 0.4
        self._bone(cx - bw / 2, top_b, bw, bone_h)
        self._bone(cx - bw / 2, mid + 14, bw, bone_h)
        if joint:
            c.saveState(); c.setFillColor(HexColor(br["bg"])); c.setStrokeColor(HexColor(br["muted"])); c.setLineWidth(3)
            c.circle(cx, self.Y(mid + 7), 20, stroke=1, fill=1); c.restoreState()
        ox_, oy_ = cx + bw / 2 + 22, self.Y(top_b + 34)
        ix_, iy_ = cx + bw / 2 + 22, self.Y(mid + bone_h * 0.45)
        self._muscle(ox_, oy_, ix_, iy_, 34)
        lx = x + w * 0.62; lw = x + w - lx
        for lab, name, ty, tx, tyy in (("ORIGIN", origin, top_b + 4, ox_, oy_), ("MUSCLE", muscle, mid - 50, ox_ + 20, (oy_ + iy_) / 2),
                                       ("INSERTION", insertion, mid + bone_h * 0.45 - 30, ix_, iy_)):
            self.hp["tracked"](c, lab, lx, ty, self.hp["B"], 20, br["accent"], 3)
            self.text(name, lx, ty + 32, lw, 30, br["text"], self.hp["B"], max_h=90)
            c.saveState(); c.setStrokeColor(HexColor(br["accent"])); c.setStrokeAlpha(.7); c.setLineWidth(2.5)
            c.line(tx + 14, tyy, lx - 12, self.Y(ty + 20)); c.restoreState()
        if joint:
            self.text(joint, cx - bw / 2 - 150, mid - 4, 130, 24, br["muted"], self.hp["MED"], align="right", max_h=60)

    def joint_arc(self, x, top, w, h, start_label, end_label, angle_from=0, angle_to=140, fixed="Fixed segment", moving="Moving segment", note=None):
        """A fixed vertical segment and a moving segment sweeping between two angles with a dashed arc."""
        c, br = self.c, self.br
        px, py = x + w * 0.30, self.Y(top + h * 0.55); L = min(h * 0.46, w * 0.38)
        c.saveState(); c.setLineCap(1)
        c.setStrokeColor(_mix(br["text"], br["bg"], .55)); c.setLineWidth(34); c.line(px, py + L * .15, px, py - L)
        def end(a):
            r = math.radians(a)
            return px + L * math.sin(r), py - L * math.cos(r)
        c.setStrokeColor(HexColor(br["muted"])); c.setLineWidth(34); c.setStrokeAlpha(.35); ex, ey = end(angle_from); c.line(px, py, ex, ey)
        c.setStrokeAlpha(1); c.setStrokeColor(HexColor(br["accent"])); ex, ey = end(angle_to); c.line(px, py, ex, ey)
        c.setStrokeColor(HexColor(br["muted"])); c.setLineWidth(3); c.setDash(10, 10)
        pth = c.beginPath(); n = 40
        for i in range(n + 1):
            a = angle_from + (angle_to - angle_from) * i / n; ax, ay = end(a)
            ax = px + (ax - px) * 1.0; ay = py + (ay - py) * 1.0
            (pth.moveTo if i == 0 else pth.lineTo)(ax, ay)
        c.drawPath(pth, stroke=1, fill=0); c.setDash()
        c.setFillColor(HexColor(br["bg"])); c.setStrokeColor(HexColor(br["text"])); c.setLineWidth(5); c.circle(px, py, 15, stroke=1, fill=1)
        c.restoreState()
        ex0, ey0 = end(angle_from); ex1, ey1 = end(angle_to)
        self.text(start_label, ex0 + 24, self.H - ey0 - 18, w - (ex0 - x) - 40, 26, br["muted"], self.hp["MED"], max_h=70)
        self.text(end_label, min(ex1 + 24, x + w * 0.62), self.H - ey1 - 22, x + w - min(ex1 + 24, x + w * 0.62), 26, br["accent"], self.hp["B"], max_h=70)
        self.text(fixed, x, top + h - 36, w * 0.5, 22, br["muted"], self.hp["R"], max_h=40, min_size=16)
        if note:
            self.text(note, x + w * 0.5, top + h - 70, w * 0.5, 22, br["muted"], self.hp["R"], align="right", max_h=70, min_size=16)

    def fibre_pattern(self, x, top, w, h, kind="bipennate", label=None):
        """Muscle fibre architecture. kind: parallel | fusiform | unipennate | bipennate | convergent."""
        c, br = self.c, self.br
        c.saveState()
        mx0, mx1 = x + 20, x + w - 20; cy = self.Y(top + h * 0.45); half = h * 0.30
        p = c.beginPath()
        if kind == "parallel":
            p.roundRect(mx0, cy - half * .6, mx1 - mx0, half * 1.2, 16)
        elif kind == "convergent":
            p.moveTo(mx0, cy + half); p.lineTo(mx0, cy - half); p.lineTo(mx1, cy - half * .08); p.lineTo(mx1, cy + half * .08); p.close()
        else:
            p.moveTo(mx0, cy); p.curveTo(mx0 + (mx1 - mx0) * .25, cy + half * 1.2, mx0 + (mx1 - mx0) * .75, cy + half * 1.2, mx1, cy)
            p.curveTo(mx0 + (mx1 - mx0) * .75, cy - half * 1.2, mx0 + (mx1 - mx0) * .25, cy - half * 1.2, mx0, cy)
        c.setFillColor(_mix(br["accent"], br["bg"], .55)); c.setStrokeColor(HexColor(br["accent"])); c.setLineWidth(3)
        c.drawPath(p, stroke=1, fill=1)
        c.clipPath(p, stroke=0, fill=0)
        c.setStrokeColor(_mix(br["accent"], "#FFFFFF", .45)); c.setLineWidth(3); c.setLineCap(1)
        n = 9
        for i in range(n + 1):
            f = i / n
            xx = mx0 + (mx1 - mx0) * f
            if kind in ("parallel", "fusiform"):
                yy = cy - half + 2 * half * f
                c.line(mx0, yy, mx1, yy) if kind == "parallel" else c.line(mx0, cy + (yy - cy) * .15, mx1, cy + (yy - cy) * .15 + 0)
        if kind == "fusiform":
            for i in range(-3, 4):
                c.setLineWidth(3); q = c.beginPath(); q.moveTo(mx0, cy); q.curveTo(mx0 + (mx1 - mx0) * .3, cy + i * half * .4, mx0 + (mx1 - mx0) * .7, cy + i * half * .4, mx1, cy); c.drawPath(q, stroke=1, fill=0)
        if kind in ("unipennate", "bipennate"):
            c.setStrokeColor(_mix(br["text"], br["bg"], .3)); c.setLineWidth(5); c.line(mx0 - 10, cy, mx1 + 10, cy)
            c.setStrokeColor(_mix(br["accent"], "#FFFFFF", .45)); c.setLineWidth(3)
            for i in range(1, 12):
                xx = mx0 + (mx1 - mx0) * i / 12
                c.line(xx, cy, xx + half * .55, cy + half * 1.1)
                if kind == "bipennate":
                    c.line(xx, cy, xx + half * .55, cy - half * 1.1)
        if kind == "convergent":
            for i in range(-4, 5):
                c.line(mx0, cy + i * half / 4.2, mx1, cy)
        c.restoreState()
        if label:
            self.text(label, x, top + h * 0.85, w, 28, self.br["text"], self.hp["B"], align="center", max_h=80)

    def compare_bars(self, x, top, w, h, items, unit="", highlight=None):
        """Horizontal bars. items = [(label, value)]. Values are drawn to scale from zero. Only use numbers you can cite."""
        c, br = self.c, self.br
        mx = max(v for _, v in items) or 1
        row = h / len(items)
        lab_w = w * 0.34
        for i, (lab, v) in enumerate(items):
            ty = top + i * row
            self.text(lab, x, ty + row * .22, lab_w - 14, 26, br["text"], self.hp["MED"], max_h=row)
            bw = (w - lab_w - 120) * (v / mx)
            hl = (highlight == lab) or highlight is None
            c.saveState(); c.setFillColor(HexColor(br["accent"]) if hl else _mix(br["muted"], br["bg"], .4))
            c.roundRect(x + lab_w, self.Y(ty + row * .78), max(bw, 8), row * .56, 12, stroke=0, fill=1); c.restoreState()
            self.text(f"{v:g}{unit}", x + lab_w + max(bw, 8) + 14, ty + row * .26, 110, 28, br["text"], self.hp["B"], max_h=60)

    def chain_flow(self, x, top, w, h, steps, vertical=True):
        """Boxes joined by arrows: movement chains, force paths, nerve-to-muscle signal paths."""
        c, br = self.c, self.br
        n = len(steps); gap = 34
        if vertical:
            bh = (h - gap * (n - 1)) / n
            for i, s in enumerate(steps):
                ty = top + i * (bh + gap)
                c.saveState(); c.setFillColor(HexColor(br["card"])); c.setStrokeColor(HexColor(br["accent"]) if i in (0, n - 1) else HexColor(br["line"])); c.setLineWidth(2.5)
                c.roundRect(x, self.Y(ty + bh), w, bh, 22, stroke=1, fill=1); c.restoreState()
                self.text(s, x + 28, ty + bh * .5 - 18, w - 56, 32, br["text"], self.hp["B"], max_h=bh - 16, min_size=20)
                if i < n - 1:
                    self.hp["x_icon"] if False else None
                    c.saveState(); c.setFillColor(HexColor(br["accent"]))
                    ax, ay = x + w / 2, self.Y(ty + bh + gap / 2 + 2)
                    p = c.beginPath(); p.moveTo(ax - 14, ay + 8); p.lineTo(ax + 14, ay + 8); p.lineTo(ax, ay - 10); p.close(); c.drawPath(p, stroke=0, fill=1); c.restoreState()
        else:
            bw = (w - gap * (n - 1)) / n
            for i, s in enumerate(steps):
                tx = x + i * (bw + gap)
                c.saveState(); c.setFillColor(HexColor(br["card"])); c.setStrokeColor(HexColor(br["accent"]) if i in (0, n - 1) else HexColor(br["line"])); c.setLineWidth(2.5)
                c.roundRect(tx, self.Y(top + h), bw, h, 22, stroke=1, fill=1); c.restoreState()
                self.text(s, tx + 14, top + h * .5 - 20, bw - 28, 26, br["text"], self.hp["B"], align="center", max_h=h - 20, min_size=16)
                if i < n - 1:
                    self.hp["arrow"](c, tx + bw + 4, top + h / 2, gap - 22, br["accent"], 4)

    def lever(self, x, top, w, h, kind=3, fulcrum="Joint (fulcrum)", effort="Muscle pull (effort)", load="Weight (load)", note=None):
        """Schematic lever diagram for biomechanics. kind 1: effort-fulcrum-load; 2: fulcrum-load-effort; 3: fulcrum-effort-load (most arm exercises)."""
        c, br = self.c, self.br
        pos = {1: dict(E=.12, F=.5, L=.88), 2: dict(F=.1, L=.5, E=.9), 3: dict(F=.1, E=.5, L=.9)}[kind]
        by = top + h * .52                                   # beam centre line (distance from top)
        bx0, bx1 = x + 20, x + w - 20
        tx = lambda f: x + 20 + (w - 40) * f
        c.saveState(); c.setStrokeColor(HexColor(br["muscle_hi"])); c.setLineWidth(22); c.setLineCap(1)
        c.line(bx0 + 10, self.Y(by), bx1 - 10, self.Y(by)); c.restoreState()
        fx = tx(pos["F"])                                    # fulcrum triangle
        c.saveState(); c.setFillColor(HexColor(br["line"])); c.setStrokeColor(HexColor(br["muted"])); c.setLineWidth(3)
        p = c.beginPath(); p.moveTo(fx - 34, self.Y(by + 92)); p.lineTo(fx + 34, self.Y(by + 92)); p.lineTo(fx, self.Y(by + 14)); p.close(); c.drawPath(p, stroke=1, fill=1); c.restoreState()
        alen = min(150, h * .3)
        def vec(ax, direction, col):
            """direction 'up' = arrow pointing up from the beam; 'down' = arrow pointing down onto the beam."""
            c.saveState(); c.setStrokeColor(HexColor(col)); c.setFillColor(HexColor(col)); c.setLineWidth(7); c.setLineCap(1)
            if direction == "up":
                y_tail, y_tip = by - 20, by - 20 - alen
            else:
                y_tail, y_tip = by - 20 - alen, by - 20
            c.line(ax, self.Y(y_tail), ax, self.Y(y_tip + (14 if direction == "up" else -14)))
            sgn = 1 if direction == "up" else -1
            p = c.beginPath(); p.moveTo(ax - 18, self.Y(y_tip + 26 * sgn)); p.lineTo(ax + 18, self.Y(y_tip + 26 * sgn)); p.lineTo(ax, self.Y(y_tip)); p.close()
            c.drawPath(p, stroke=0, fill=1); c.restoreState()
        ex, lx = tx(pos["E"]), tx(pos["L"])
        vec(ex, "down" if kind == 1 else "up", br["accent"])
        vec(lx, "down", br["danger"])
        lw = min(260, w * .32)
        self.text(effort, ex - lw / 2, by + 118, lw, 26, br["accent"], self.hp["B"], align="center", max_h=90, min_size=18)
        self.text(load, lx - lw / 2, by + 118, lw, 26, br["danger"], self.hp["B"], align="center", max_h=90, min_size=18)
        self.text(fulcrum, fx - lw / 2, by + 118 + (96 if abs(fx - ex) < lw or abs(fx - lx) < lw else 0), lw, 26, br["muted"], self.hp["B"], align="center", max_h=90, min_size=18)
        self.text(f"Class {kind} lever (schematic)", x, top, w, 28, br["text"], self.hp["B"], max_h=44, min_size=20)
        if note:
            self.text(note, x, top + h - 52, w, 22, br["muted"], self.hp["R"], max_h=60, min_size=18)

    def cross_section(self, x, top, w, h, parts, title=None):
        """Limb cross-section as labelled wedges (compartments). parts = [(label, share 0-1)]. Schematic, not to scale."""
        c, br = self.c, self.br
        r = min(w * 0.30, h * 0.46); cx, cy = x + w * 0.30, self.Y(top + h * 0.5)
        ang = 90.0; tot = sum(s for _, s in parts) or 1
        tones = [br["accent"], _mix(br["accent"], br["bg"], .4), _mix(br["muted"], br["bg"], .2), _mix(br["accent"], "#FFFFFF", .3), _mix(br["muted"], br["bg"], .5), _mix(br["accent"], br["bg"], .65)]
        for i, (lab, share) in enumerate(parts):
            sweep = 360 * share / tot
            c.saveState(); c.setFillColor(tones[i % len(tones)]); c.setStrokeColor(HexColor(br["bg"])); c.setLineWidth(5)
            c.wedge(cx - r, cy - r, cx + r, cy + r, ang, -sweep, stroke=1, fill=1); c.restoreState()
            mid = math.radians(ang - sweep / 2)
            ly = self.H - (cy + math.sin(mid) * r * 1.0)
            c.saveState(); c.setFillColor(tones[i % len(tones)]); c.circle(x + w * 0.66, self.Y(top + h * (0.12 + 0.76 * (i + .5) / len(parts))) , 11, stroke=0, fill=1); c.restoreState()
            self.text(lab, x + w * 0.66 + 26, top + h * (0.12 + 0.76 * (i + .5) / len(parts)) - 16, w * 0.34 - 30, 26, br["text"], self.hp["MED"], max_h=60, min_size=16)
            ang -= sweep
        c.saveState(); c.setFillColor(HexColor(br["bg"])); c.circle(cx, cy, r * 0.2, stroke=0, fill=1); c.restoreState()
