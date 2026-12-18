"""Procedural pixel-art valley (original art, Bengaluru-flavoured: Western Ghats hills, a lake, coconut palms).
Writes day + sunset versions as separate parallax layers and a flat composite.
Run from repo root:  python scripts/landscape.py"""
import os, math
import numpy as np
from PIL import Image

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(R, 'assets', 'scene'); os.makedirs(OUT, exist_ok=True)
W, H = 384, 216
rng0 = 2826

BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + .5) / 16
def bayer(h, w): return np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
def hx(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32)

def noise1d(n, scale, octaves, seed, rough=.5):
    rng = np.random.default_rng(seed); out = np.zeros(n); amp = 1; tot = 0
    for o in range(octaves):
        pts = int(n / scale * 2 ** o) + 3
        v = rng.random(pts); x = np.linspace(0, pts - 3, n)
        i = x.astype(int); f = x - i; f = f * f * (3 - 2 * f)
        out += amp * (v[i] * (1 - f) + v[i + 1] * f); tot += amp; amp *= rough
    return out / tot

def layer(): return np.zeros((H, W, 4), np.float32)

def put(L, mask, col, a=1.0):
    L[mask, :3] = hx(col) if isinstance(col, str) else col
    L[mask, 3] = a

def gradient_fill(L, mask, cols, y0, y1):
    """vertical banded gradient with ordered dither between bands"""
    ys = np.arange(H)[:, None].repeat(W, 1)
    t = np.clip((ys - y0) / max(1, (y1 - y0)), 0, .999) * (len(cols) - 1)
    i = t.astype(int); f = t - i
    pick = np.where(f > bayer(H, W), np.minimum(i + 1, len(cols) - 1), i)
    C = np.array([hx(c) for c in cols])
    L[mask, :3] = C[pick[mask]]; L[mask, 3] = 1

PAL = {
 'day': dict(sky=['#5fa8ea', '#72b6ef', '#86c3f3', '#9fd1f6', '#bfe1f8'], cloud=['#ffffff', '#e6eef7', '#c9d8ea'],
             far=['#86a8cf', '#7798c2', '#6a8ab6'], farhi='#a9c3e0', mist='#d6e7f4',
             mid=['#4f8a72', '#457e66', '#3b705b'], midhi='#6aa384',
             side=['#2f6b3f', '#3d7f45', '#4e9348', '#285c37'], trunk='#6b4a2e', palm=['#3f8a3a', '#2e6e2f', '#5aa646'],
             rock=['#9a9a8c', '#b9b8a8', '#7d7d72'],
             lake=['#7fbff0', '#a6d4f6', '#5e9fd6'], shore='#cdbb86',
             meadow=['#a9d13c', '#95c234', '#7fb12d', '#6b9c28'], flower=['#ffffff', '#f7d24c', '#f3a3c0', '#c9b8f0'],
             roof='#c8603a', wall='#efe4cc', path='#d8c68f', temple=['#e8d6a8', '#c9b07a', '#a88f5e']),
 'sunset': dict(sky=['#6c5aa8', '#9a6bb4', '#d07ea8', '#f2959a', '#f8b48a', '#fbd29a'], cloud=['#ffd7b8', '#f4a7a6', '#b98bb8'],
             far=['#a77fae', '#8f6ea4', '#7a5f97'], farhi='#d6a3b8', mist='#f3c2b4',
             mid=['#5e6b86', '#525e79', '#47516c'], midhi='#7d7f9c',
             side=['#334a4a', '#3f5a4f', '#516b53', '#2a3e3f'], trunk='#4a3426', palm=['#3f5f45', '#2f4b3a', '#5a7a50'],
             rock=['#8a7f8c', '#a8919c', '#6e6676'],
             lake=['#f2a49a', '#fbc9a0', '#b97fa8'], shore='#b8957a',
             meadow=['#9ca64a', '#8a9640', '#768437', '#62702f'], flower=['#fff1e0', '#f7c15a', '#f39ab4', '#c4a6e8'],
             roof='#a84b3a', wall='#e8cdb8', path='#c09a78', temple=['#f0c9a0', '#c99a7a', '#9a7360']),
}

def build(theme):
    P = PAL[theme]; rng = np.random.default_rng(rng0)
    ys = np.arange(H)[:, None].repeat(W, 1); xs = np.arange(W)[None, :].repeat(H, 0)
    layers = {}

    # ---- sky
    L = layer(); gradient_fill(L, np.ones((H, W), bool), P['sky'], 0, 120)
    if theme == 'sunset':
        sx, sy = 192, 96
        d = np.hypot(xs - sx, (ys - sy) * 1.1)
        glow = (d < 18) | ((d < 22) & (bayer(H, W) > .5))
        put(L, glow & (ys < 118), '#fff0c4')
    layers['sky'] = L

    # ---- clouds (own layer so they can drift)
    L = layer()
    def cloud(cx, cy, s, seed):
        r = np.random.default_rng(seed); blobs = [(cx + r.integers(-s * 2, s * 2), cy + r.integers(-s // 2, 1), r.integers(s // 2, s + 1)) for _ in range(7)]
        m = np.zeros((H, W), bool)
        for bx, by, br in blobs: m |= ((xs - bx) ** 2 + ((ys - by) * 1.6) ** 2) < br ** 2
        m &= ys <= cy + 2
        top = m & ~np.roll(m, 2, 0)
        shade = m & (ys > cy - 1)
        put(L, m, P['cloud'][0]); put(L, shade, P['cloud'][1]); put(L, m & (ys >= cy + 1), P['cloud'][2])
    for i, (cx, cy, s) in enumerate([(40, 26, 9), (118, 16, 6), (300, 24, 10), (360, 46, 5), (228, 40, 5)]):
        cloud(cx, cy, s, 7 + i)
    layers['clouds'] = L

    # ---- far mountains (Western Ghats-ish, rounded, layered blue)
    L = layer()
    for k, (base, amp, sc, col) in enumerate([(98, 34, 90, P['far'][0]), (112, 24, 60, P['far'][1]), (124, 14, 40, P['far'][2])]):
        n = noise1d(W, sc, 4, 50 + k)
        valley = 1 - .55 * np.exp(-((np.arange(W) - 192) / 70) ** 2)  # dip in the middle
        ridge = (base - amp * n * valley).astype(int)
        m = ys >= ridge[None, :]
        put(L, m, col)
        if k == 0:
            hi = m & (ys < ridge[None, :] + 3) & (bayer(H, W) > .35)
            put(L, hi, P['farhi'])
    # mist bands
    for y0, h, dens in [(116, 2, .3), (118, 3, .1)]:
        mm = (ys >= y0) & (ys < y0 + h) & (np.random.default_rng(y0).random((H, W)) < dens) & (L[..., 3] > 0)
        put(L, mm, P['mist'])
    layers['far'] = L

    # ---- mid hills + small temple on a hill + lake valley floor
    L = layer()
    n = noise1d(W, 70, 4, 91)
    ridge = (136 - 16 * n * (1 - .6 * np.exp(-((np.arange(W) - 200) / 60) ** 2))).astype(int)
    m = ys >= ridge[None, :]
    gradient_fill(L, m, P['mid'], 120, 150)
    tex = m & (rng.random((H, W)) < .18); put(L, tex, P['mid'][2])
    hi = m & (ys <= ridge[None, :] + 1) & (bayer(H, W) > .5); put(L, hi, P['midhi'])
    # tiny temple silhouette on the hill top (nod to Nandi Hills)
    tx = 262; ty = ridge[tx] - 1
    tm = P['temple']
    for i, (w, h) in enumerate([(9, 3), (7, 3), (5, 3), (3, 2), (1, 2)]):
        y = ty - sum(hh for _, hh in [(9, 3), (7, 3), (5, 3), (3, 2), (1, 2)][:i + 1])
        L[y:y + h, tx - w // 2:tx + w // 2 + 1, :3] = hx(tm[i % 2]); L[y:y + h, tx - w // 2:tx + w // 2 + 1, 3] = 1
    # valley floor: paddy-field strips + lake
    floor = ys >= 146
    gradient_fill(L, floor, P['meadow'][1:], 146, 170)
    strips = [P['meadow'][0], P['meadow'][1], P['meadow'][2], '#c9c66a' if theme == 'day' else '#b49a5a']
    for j, y0 in enumerate(range(146, 168, 3)):
        for seg in range(0, W, 26):
            c = strips[(j + seg // 26) % 4]
            sm = (ys >= y0) & (ys < y0 + 3) & (xs >= seg + (j % 2) * 9) & (xs < seg + 24 + (j % 2) * 9)
            put(L, sm, c)
        put(L, (ys == y0) & (bayer(H, W) > .5), P['meadow'][3])
    lake = ((xs - 196) ** 2 / 58 ** 2 + (ys - 153) ** 2 / 6.5 ** 2) < 1
    gradient_fill(L, lake, P['lake'][:2], 147, 160)
    shimmer = lake & (rng.random((H, W)) < .12) & (ys % 2 == 0); put(L, shimmer, P['lake'][1])
    edge = (((xs - 196) ** 2 / 60 ** 2 + (ys - 153) ** 2 / 7.6 ** 2) < 1) & ~lake; put(L, edge, P['shore'])
    # two little houses by the lake
    for hxp, hyp in [(132, 150), (258, 151)]:
        L[hyp - 4:hyp, hxp:hxp + 9, :3] = hx(P['wall']); L[hyp - 4:hyp, hxp:hxp + 9, 3] = 1
        for r in range(4):
            L[hyp - 5 - r, hxp - 1 + r:hxp + 10 - r, :3] = hx(P['roof']); L[hyp - 5 - r, hxp - 1 + r:hxp + 10 - r, 3] = 1
        L[hyp - 3:hyp - 1, hxp + 2, :3] = hx('#3b4a5a'); L[hyp - 3:hyp - 1, hxp + 6, :3] = hx('#3b4a5a')
    layers['mid'] = L

    # ---- side hills framing the valley, with trees and palms
    L = layer()
    def side(xc, dirn, seed):
        nn = noise1d(H, 40, 3, seed)
        for y in range(H):
            pass
        prof = np.zeros(W)
        xx = np.arange(W)
        d = (xx - xc) * dirn  # distance into valley
        top = 40 + np.clip(d, 0, None) ** 1.35 * .55 + noise1d(W, 30, 3, seed) * 10
        return top
    topL = side(0, 1, 11); topR = side(W - 1, -1, 12)
    top = np.minimum(topL, topR); top = np.where(np.arange(W) < 192, topL, topR)
    m = ys >= top[None, :].astype(int)
    m &= (ys < 175) | True
    gradient_fill(L, m, P['side'][:3], 30, 170)
    # rocky cliff faces
    cliff = m & (rng.random((H, W)) < .10) & (ys < 140)
    put(L, cliff & (bayer(H, W) > .5), P['rock'][2])
    # dense canopy: shaded blobs, light from upper-left
    S = [hx(c) for c in P['side']]
    for _ in range(900):
        x = int(rng.integers(-4, W + 4)); x_ = min(W - 1, max(0, x))
        yt = int(top[x_]) + int(rng.integers(-2, 140))
        if yt > 172 or yt < top[x_] - 2: continue
        r = int(rng.integers(2, 6))
        blob = ((xs - x) ** 2 + (ys - yt) ** 2) < r * r
        L[blob, :3] = S[3] if rng.random() < .25 else S[1]; L[blob, 3] = 1
        lit = blob & (((xs - x + r * .4) ** 2 + (ys - yt + r * .4) ** 2) < (r * .55) ** 2)
        L[lit, :3] = S[2]
        dk = blob & (((xs - x - r * .5) ** 2 + (ys - yt - r * .6) ** 2) < (r * .5) ** 2)
        L[dk, :3] = S[3]
    # waterfall on the right cliff
    wx = 362
    y_top = int(top[wx]) + 14
    for y in range(y_top, 170):
        w = 3 + (y - y_top) // 30
        for dx in range(-1, w):
            c = '#ffffff' if (dx + y // 2) % 3 else '#cfe9fb'
            L[y, wx + dx, :3] = hx(c); L[y, wx + dx, 3] = 1
        if rng.random() < .5: L[y, wx - 2, :3] = hx('#e6f4fd'); L[y, wx - 2, 3] = 1
    spray = ((xs - wx - 1) ** 2 + ((ys - 169) * 2) ** 2 < 49) & (rng.random((H, W)) < .55)
    put(L, spray, '#ffffff')
    
    # coconut palms: straight-ish trunk + drooping fronds
    def palm(x, y, h, lean):
        for i in range(h):
            px = min(W - 1, max(0, int(round(x + lean * (i / h) ** 2 * 3))))
            L[y - i, px, :3] = hx(P['trunk'] if i % 3 else P['side'][3]); L[y - i, px, 3] = 1
            if i < h // 3 and px + 1 < W: L[y - i, px + 1, :3] = hx(P['side'][3]); L[y - i, px + 1, 3] = 1
        cx = min(W - 1, max(0, int(round(x + lean * 3)))); cy = y - h
        for dx, dy0 in [(-1, 0), (1, 0), (-1, -1), (1, -1), (-.4, -1.2), (.4, -1.2)]:
            for k in range(1, 9):
                fx = int(round(cx + dx * k)); fy = int(round(cy + dy0 * k * .55 + k * k * .09))
                for t_ in (0, 1):
                    if 0 <= fx < W and 0 <= fy + t_ < H:
                        L[fy + t_, fx, :3] = hx(P['palm'][2 if t_ == 0 else 1]); L[fy + t_, fx, 3] = 1
        L[cy:cy + 2, max(0, cx - 1):cx + 2, :3] = hx('#7a5532'); L[cy:cy + 2, max(0, cx - 1):cx + 2, 3] = 1
    for x, y, h, lean in [(24, 166, 30, 1), (46, 172, 22, -1), (352, 166, 30, -1), (372, 172, 20, 1), (112, 160, 14, 1), (290, 161, 13, -1)]:
        palm(x, y, h, lean)
    layers['side'] = L

    # ---- foreground meadow
    L = layer()
    n = noise1d(W, 90, 3, 33)
    edge_y = (168 + 6 * n).astype(int)
    m = ys >= edge_y[None, :]
    gradient_fill(L, m, P['meadow'], 166, 216)
    blades = m & (rng.random((H, W)) < .22); put(L, blades & (bayer(H, W) > .5), P['meadow'][0])
    put(L, m & (rng.random((H, W)) < .06), P['meadow'][3])
    # dirt path curving toward the lake
    t = np.linspace(0, 1, 60)
    for tt in t:
        px = int(196 + 40 * math.sin(tt * 2.4) * (1 - tt)); py = int(214 - tt * 46); w = int(10 * (1 - tt) + 2)
        if py < H: L[py:py + 2, max(0, px - w):px + w, :3] = hx(P['path']); L[py:py + 2, max(0, px - w):px + w, 3] = 1
    # grass tufts
    for _ in range(260):
        x = int(rng.integers(1, W - 1)); y = int(rng.integers(176, H - 2))
        if L[y, x, 3] == 0: continue
        L[y, x, :3] = hx(P['meadow'][3]); L[y - 1, x - 1, :3] = hx(P['meadow'][2]); L[y - 1, x + 1, :3] = hx(P['meadow'][2]); L[y - 2, x, :3] = hx(P['meadow'][0])
    # bushes at the edges
    for bx, by, r in [(8, 186, 9), (30, 198, 7), (378, 190, 10), (356, 204, 7)]:
        b = ((xs - bx) ** 2 + ((ys - by) * 1.3) ** 2) < r * r
        put(L, b, P['side'][1]); put(L, b & (((xs - bx + 3) ** 2 + ((ys - by + 3) * 1.3) ** 2) < (r * .55) ** 2), P['side'][2])
    # big flowers close to the camera
    for _ in range(60):
        x = int(rng.integers(1, W - 2)); y = int(rng.integers(196, H - 2)); c = P['flower'][int(rng.integers(0, 4))]
        L[y, x - 1:x + 2, :3] = hx(c); L[y - 1:y + 2, x, :3] = hx(c); L[y, x, :3] = hx('#f7d24c' if c != '#f7d24c' else '#ffffff'); L[y + 2, x, :3] = hx(P['meadow'][3])
    # flowers
    for _ in range(320):
        x = int(rng.integers(0, W)); y = int(rng.integers(176, H))
        if L[y, x, 3] == 0: continue
        c = P['flower'][int(rng.integers(0, 4))]
        L[y, x, :3] = hx(c)
        if rng.random() < .3 and x + 1 < W: L[y, x + 1, :3] = hx(c)
    layers['meadow'] = L
    return layers

def to_img(L): return Image.fromarray(np.clip(L, 0, 255).astype(np.uint8) if L.shape[2] == 4 else L, 'RGBA')

if __name__ == '__main__':
    for theme in ['day', 'sunset']:
        layers = build(theme)
        comp = np.zeros((H, W, 3), np.float32)
        for k in ['sky', 'clouds', 'far', 'mid', 'side', 'meadow']:
            L = layers[k]; a = L[..., 3:4]
            comp = comp * (1 - a) + L[..., :3] * a
            im = L.copy(); im[..., 3] *= 255
            Image.fromarray(im.astype(np.uint8), 'RGBA').save(os.path.join(OUT, f'{theme}-{k}.png'), optimize=True)
        Image.fromarray(comp.astype(np.uint8)).save(os.path.join(OUT, f'{theme}.png'), optimize=True)
        Image.fromarray(comp.astype(np.uint8)).resize((W * 4, H * 4), Image.NEAREST).save(f'/tmp/{theme}_big.png')
    print('ok')
