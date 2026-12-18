"""Hand-placed pixel art: the little walking Ritik + four project illustrations.
Writes PNGs to assets/scene/ and assets/art/. Run from repo root: python scripts/sprites.py"""
import os
import numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(R, 'assets/art'), exist_ok=True)

C = {'K': '#1f2327', 'k': '#3a3f47', 'S': '#c08a62', 's': '#94623f', 'G': '#20252c', 'w': '#d9ecf8', 'L': '#e2bd96',
     'B': '#4f77a6', 'b': '#35557f', 'P': '#2b3442', 'p': '#1d242f', 'O': '#141619', 'E': '#1a1a1a', 'W': '#ffffff'}
HEAD = ["....KKKKKK....",
        "...KKKKKKKK...",
        "..KKKkKKkKKK..",
        "..KKSSSSSSKK..",
        "..KSSSSSSSSK..",
        "..GGGGSGGGG...",
        "..GLEGSGLEG...",
        "..SSSSsSSSS...",
        "...SSSSSSS....",
        "...SSsssSS....",
        "....SSSSS.....",
        ".....SSS......"]
BODY = ["...BBbBBbBB...",
        "..BBBbBBbBBB..",
        ".BBBBbBBbBBBB.",
        ".SBBBbBBbBBBS.",
        ".SBBBbBBbBBBS.",
        "..BBBbBBbBBB..",
        "...PPPPPPPP..."]
LEGS = {'idle': ["...PPP..PPP...", "...PPP..PPP...", "...PPP..PPP...", "...OOO..OOO..."],
        'walk1': ["...PPP..PPP...", "..PPP....PPP..", "..PPP....PPp..", "..OOO.....OOO."],
        'walk2': ["...PPPPPPP....", "....PPPPPP....", "....PPP.PP....", "....OOO.OO...."]}

def draw(rows, path, scale=1):
    h = len(rows); w = max(len(r) for r in rows)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); px = im.load()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in C: px[x, y] = tuple(int(C[ch][i:i + 2], 16) for i in (1, 3, 5)) + (255,)
    if scale > 1: im = im.resize((w * scale, h * scale), Image.NEAREST)
    im.save(path); return im

frames = []
for k in ['idle', 'walk1', 'idle', 'walk2']:
    frames.append(draw(HEAD + BODY + LEGS[k], f'/tmp/f_{k}.png'))
# blink frame
blink = [r.replace('E', 'L') for r in HEAD] + BODY + LEGS['idle']
frames.append(draw(blink, '/tmp/f_blink.png'))
# sprite sheet: idle, walk1, idle, walk2, blink
w, h = frames[0].size
sheet = Image.new('RGBA', (w * len(frames), h), (0, 0, 0, 0))
for i, f in enumerate(frames): sheet.paste(f, (i * w, 0))
sheet.save(os.path.join(R, 'assets/scene/ritik-sheet.png'))
sheet.resize((sheet.width * 8, h * 8), Image.NEAREST).save('/tmp/sheet_big.png')
print('sprite', w, h)

# ---------- project illustrations (96 x 60, cream paper) ----------
AW, AH = 96, 60
def hx(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.uint8)
def canvas(bg): a = np.zeros((AH, AW, 3), np.uint8); a[:] = hx(bg); return a
INK = '#1b2230'; CREAM = '#f4efe2'; OLIVE = '#6b8f23'
rng = np.random.default_rng(7)

# cancer: three clusters on a PCA plot
a = canvas('#f7f3e8')
for y in range(4, AH - 6, 8): a[y, 8:AW - 4] = hx('#e6dfcb')
for x in range(8, AW - 4, 8): a[4:AH - 6, x] = hx('#e6dfcb')
a[AH - 7, 6:AW - 4] = hx(INK); a[4:AH - 6, 7] = hx(INK)
for (cx, cy, col) in [(26, 36, '#d4876a'), (54, 18, '#6f8fa6'), (72, 40, OLIVE)]:
    for _ in range(26):
        x = int(cx + rng.normal(0, 5)); y = int(cy + rng.normal(0, 4))
        if 9 <= x < AW - 5 and 5 <= y < AH - 8:
            a[y, x] = hx(col); a[y, x + 1] = hx(col); a[y + 1, x] = hx(col); a[y + 1, x + 1] = hx(col)
Image.fromarray(a).save(os.path.join(R, 'assets/art/cancer.png'))

# vayu: heatmap tiles + satellite
a = canvas('#1d2a3a')
heat = ['#25405a', '#2f5a6e', '#4f8a72', '#a9c04a', '#f2c96d', '#e9894a', '#d4574a']
yy, xx = np.mgrid[0:AH, 0:AW]
f = (np.exp(-((xx - 30) ** 2 + (yy - 38) ** 2) / 160) + .8 * np.exp(-((xx - 66) ** 2 + (yy - 26) ** 2) / 110) + .15 * rng.random((AH, AW)))
for ty in range(0, AH, 4):
    for tx in range(0, AW, 4):
        v = f[ty:ty + 4, tx:tx + 4].mean(); i = min(len(heat) - 1, int(v * 6.5))
        a[ty:ty + 3, tx:tx + 3] = hx(heat[i])
sat = ["WW.....WW", "WWW.R.WWW", "..WRRRW..", "....R....", "..W.R.W..", "WWW...WWW", "WW.....WW"]
for y, r in enumerate(sat):
    for x, ch in enumerate(r):
        if ch != '.': a[3 + y, 80 + x] = hx('#dfe8f2' if ch == 'W' else '#f2c96d')
Image.fromarray(a).save(os.path.join(R, 'assets/art/vayu.png'))

# skillmap: winding roadmap with milestone flags
a = canvas('#eef3e6')
pts = [(10, 50), (28, 44), (40, 32), (58, 36), (72, 22), (86, 12)]
for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
    n = max(abs(x1 - x0), abs(y1 - y0))
    for t in range(n):
        x = round(x0 + (x1 - x0) * t / n); y = round(y0 + (y1 - y0) * t / n)
        if t % 3 != 2: a[y:y + 2, x:x + 2] = hx('#c9b98a')
for i, (x, y) in enumerate(pts):
    col = OLIVE if i < 3 else ('#f2c96d' if i == 3 else '#a8b0b6')
    a[y - 2:y + 3, x - 2:x + 3] = hx(INK); a[y - 1:y + 2, x - 1:x + 2] = hx(col)
    if i in (2, 5):
        a[y - 10:y - 1, x + 2] = hx(INK); a[y - 10:y - 6, x + 3:x + 8] = hx('#d4876a')
Image.fromarray(a).save(os.path.join(R, 'assets/art/skillmap.png'))

# monastery: stepped monastery + prayer flags at dusk
a = canvas('#f3d9b8')
for y in range(AH):
    t = y / AH; a[y] = (hx('#a99cc4') * (1 - t) + hx('#f3d9b8') * t).astype(np.uint8)
a[44:, :] = hx('#8a9b6a')
for (x0, x1, y0, y1, col) in [(30, 66, 30, 46, '#efe4cc'), (36, 60, 22, 30, '#efe4cc'), (42, 54, 15, 22, '#efe4cc')]:
    a[y0:y1, x0:x1] = hx(col); a[y0 - 2:y0, x0 - 2:x1 + 2] = hx('#a84b3a')
for x in range(32, 66, 5): a[34:40, x:x + 2] = hx(INK)
a[11:15, 47:49] = hx('#f2c96d')
cols = ['#4f77a6', '#ffffff', '#d4574a', '#6b8f23', '#f2c96d']
for i, x in enumerate(range(4, 30, 3)): a[18 + i:20 + i, x:x + 2] = hx(cols[i % 5])
for i, x in enumerate(range(68, 94, 3)): a[26 - i:28 - i, x:x + 2] = hx(cols[i % 5])
Image.fromarray(a).save(os.path.join(R, 'assets/art/monastery.png'))
print('art ok')
