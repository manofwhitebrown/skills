"""Shaded 3D render of a zart scene (same camera and crop as the 2D art, so callouts land on the same spot).
Needs numpy and Pillow. Highlighted parts hidden behind other tissue show through faintly."""
import os
import numpy as np
from PIL import Image
import zart

DIR = os.path.join(zart.ASSETS, "atlas", "zanat3d")
BASIS = {"front": ((1, 0, 0), (0, -1, 0)), "back": ((-1, 0, 0), (0, 1, 0)), "lateral": ((0, -1, 0), (-1, 0, 0))}   # right, toward
CENTRE = {"shoulder": (-.175, .04, 1.33), "knee": (-.078, .03, .43), "hip": (-.085, .03, .88), "ankle": (-.078, .05, .10),
          "elbow": (-.235, .02, 1.08), "wrist_hand": (-.285, -.035, .79), "foot": (-.078, -.03, .06), "chest": (0, 0, 1.25),
          "skull": (0, 0, 1.60), "spine": (0, .04, 1.19)}
SCALE = {"chest": 1500., "spine": 1300.}
LIGHT = np.array([-.45, .6, .66]) / np.linalg.norm([-.45, .6, .66])


def available(region):
    return os.path.exists(os.path.join(DIR, region + ".npz"))


def _layer(meshes, W, H):
    """meshes: [(xy, depth, tris, vertex_normals_in_view, rgb)] -> (rgb image, depth buffer)."""
    zb = np.full(W * H, -np.inf); col = np.zeros((W * H, 3), np.float32)
    for xy, dp, T, N, rgb in meshes:
        P = xy[T]; lo = np.floor(P.min(1)).astype(int); size = (np.ceil(P.max(1)).astype(int) - lo).max(1) + 1
        on = (lo[:, 0] < W) & (lo[:, 1] < H) & (lo[:, 0] + size > 0) & (lo[:, 1] + size > 0)
        b = 2
        prev = 0
        while prev < 1024:
            idx = np.nonzero(on & (size > prev) & (size <= b))[0]
            prev, b = b, b * 2
            step = max(1, 200000 // (prev * prev))
            for s in range(0, len(idx), step):
                i = idx[s:s + step]
                gy, gx = np.mgrid[0:prev, 0:prev]
                X = lo[i, 0, None] + gx.ravel()[None]; Y = lo[i, 1, None] + gy.ravel()[None]
                (x0, y0), (x1, y1), (x2, y2) = (P[i, j].T[:, :, None] for j in range(3))
                den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
                den = np.where(np.abs(den) < 1e-9, np.inf, den)
                a = ((y1 - y2) * (X + .5 - x2) + (x2 - x1) * (Y + .5 - y2)) / den
                bb = ((y2 - y0) * (X + .5 - x2) + (x0 - x2) * (Y + .5 - y2)) / den
                cc = 1 - a - bb
                r, c = np.nonzero((a >= -1e-6) & (bb >= -1e-6) & (cc >= -1e-6) & (X >= 0) & (X < W) & (Y >= 0) & (Y < H) & np.isfinite(den))
                if not len(r):
                    continue
                w = np.stack([a[r, c], bb[r, c], cc[r, c]], 1)
                tri = T[i[r]]
                d = (dp[tri] * w).sum(1)
                pix = Y[r, c] * W + X[r, c]
                o = np.lexsort((d, pix)); last = np.r_[pix[o][1:] != pix[o][:-1], True]; o = o[last]
                o = o[d[o] > zb[pix[o]]]
                n = (N[tri[o]] * w[o, :, None]).sum(1)
                n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
                n[n[:, 2] < 0] *= -1
                lam = np.clip(n @ LIGHT, 0, 1); spec = np.clip(n @ LIGHT, 0, 1) ** 24
                shade = (.30 + .75 * lam) * (.65 + .35 * n[:, 2])
                zb[pix[o]] = d[o]
                col[pix[o]] = np.clip(rgb[None] * shade[:, None] + .16 * spec[:, None], 0, 1)
    return col.reshape(H, W, 3), zb.reshape(H, W)


def render(br, sc, px_w):
    """RGBA PIL image of the scene, px_w wide."""
    region, view = sc["region"], sc["view"]
    P = zart.palette(br); data = np.load(os.path.join(DIR, region + ".npz"))
    right, toward = (np.array(v, float) for v in BASIS[view]); up = np.array((0, 0, 1.))
    S = SCALE.get(region, 2000.); c3 = np.array(CENTRE[region], float)
    x0 = c3 @ right - sc["w"] / S / 2; y1 = c3 @ up + sc["h"] / S / 2
    W = int(px_w * 2); k = W / sc["w"]; H = int(round(sc["h"] * k))
    tone = {"bone": "bone", "cartilage": "cart", "muscle": "muscle"}
    groups = {"solid": [], "hi": [], "ghost": []}
    for it in sc["items"]:
        if it["id"] + "|v" not in data:
            continue
        V = data[it["id"] + "|v"] / 10000.; T = data[it["id"] + "|t"].astype(np.int64)
        fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V)
        for j in range(3):
            np.add.at(N, T[:, j], fn)
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
        xy = np.stack([(V @ right - x0) * S * k, (y1 - V @ up) * S * k], 1)
        c = P["ac"] if it["role"] == "hi" else P[tone.get(it["cat"], "conn")]
        g = "hi" if it["role"] == "hi" else "ghost" if it["role"] == "ghost" else "solid"
        groups[g].append((xy, V @ toward, T, np.stack([N @ right, N @ up, N @ toward], 1), np.array([c.red, c.green, c.blue])))
    rgb, zs = _layer(groups["solid"], W, H)
    alpha = np.isfinite(zs).astype(np.float32)
    for name, front, behind in (("ghost", .16, 0.), ("hi", 1., .45)):
        col, zz = _layer(groups[name], W, H)
        a = np.where(np.isfinite(zz), np.where(zz >= zs - .0005, front, behind), 0.).astype(np.float32)
        tot = a + alpha * (1 - a)
        rgb = (col * a[..., None] + rgb * (alpha * (1 - a))[..., None]) / np.maximum(tot, 1e-6)[..., None]
        alpha = tot
    img = Image.fromarray((np.dstack([rgb, alpha]) * 255).astype(np.uint8), "RGBA")
    if sc["side"] == "l" and not zart._both_sides(region):
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
    return img.resize((W // 2, H // 2), Image.LANCZOS)
