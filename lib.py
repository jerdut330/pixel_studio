import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

LW, LH, SC = 270, 480, 4
W, H = LW * SC, LH * SC
FPS = 30
from pathlib import Path
SILK = str(Path(__file__).parent / "fonts" / "Silkscreen.ttf")
_f = {}
def font(sz):
    if sz not in _f: _f[sz] = ImageFont.truetype(SILK, sz)
    return _f[sz]

def hx(h):
    h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

P = {k: hx(v) for k, v in dict(
    bg='#0e1219', grid='#161c27', ink='#0a0c12', white='#f3efe6', dim='#8a93a6',
    rbc0='#6e1222', rbc1='#b5202f', rbc2='#e0414a', rbc3='#f27a74',
    plasma0='#c9786c', plasma1='#dc9283', plasma2='#eaa996',
    wall0='#5c1626', wall1='#8f2537', wall2='#b8404d',
    mus0='#6a2232', mus1='#9c3445', mus2='#c35262', mus3='#e2808a',
    liv0='#4a2318', liv1='#7a3c26', liv2='#9c5534', liv3='#bf7448', nuc='#3a1810',
    cap0='#b9867a', cap1='#e2b3a1', cap2='#f6d5c2', lumen='#f9e6cf',
    urea0='#6f7a1f', urea1='#c3d23f', urea2='#ecf58a',
    wat0='#1f5fa8', wat1='#4aa3ec', wat2='#a8dcff',
    am1='#ffcf5a', am2='#5ad1c8', am3='#7be07a',
    pee='#e8cf4a', pee2='#f7e48a', green='#4fd07a', red='#ff4d5a', amber='#ffb347',
    kid0='#5e1f2a', kid1='#8e3443', kid2='#b9505c', kid3='#da7d82', kid4='#f2aaa6',
    shk0='#2b3442', shk1='#4a5668', shk2='#7f8ea3', shk3='#c9d6e6',
    choc0='#5a3320', choc1='#8a5634', choc2='#b47a4c', choc3='#d9a374', cap='#1c2028', capH='#3a4252',
).items()}

def grid_bg():
    im = Image.new("RGB", (LW, LH), P['bg'])
    d = ImageDraw.Draw(im)
    for x in range(0, LW, 10): d.line([x, 0, x, LH], fill=P['grid'])
    for y in range(0, LH, 10): d.line([0, y, LW, y], fill=P['grid'])
    return im

def ease(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def eio(t):
    t = max(0.0, min(1.0, t)); return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2
def lerp(a, b, t): return a + (b - a) * t
def mix(c1, c2, t): return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))

def rbc(d, x, y, s=1.0, tint=0.0):
    """biconcave red blood cell, ~8x5"""
    x, y = int(x), int(y)
    c0, c1, c2, c3 = [mix(P[k], (70, 40, 90), tint) for k in ('rbc0', 'rbc1', 'rbc2', 'rbc3')]
    d.ellipse([x - 4, y - 3, x + 4, y + 3], fill=c0)
    d.ellipse([x - 3, y - 2, x + 3, y + 2], fill=c2)
    d.rectangle([x - 1, y - 1, x + 1, y], fill=c1)
    d.point((x - 2, y - 2), c3)

def amino(d, x, y, ph=0.0):
    x, y = int(x), int(y)
    cols = [P['am1'], P['am2'], P['am3']]
    for i in range(3):
        cx = x + i * 3 - 3
        cy = y + int(round(math.sin(ph + i) * 1))
        d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=P['ink'])
        d.point((cx, cy), cols[i]); d.point((cx - 1, cy), cols[i]); d.point((cx, cy - 1), cols[i])

def urea(d, x, y):
    x, y = int(x), int(y)
    d.rectangle([x - 2, y - 2, x + 2, y + 2], fill=P['urea0'])
    d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=P['urea1'])
    d.point((x - 1, y - 1), P['urea2'])

def water(d, x, y):
    x, y = int(x), int(y)
    d.polygon([(x, y - 3), (x - 2, y), (x - 2, y + 1), (x, y + 2), (x + 2, y + 1), (x + 2, y)], fill=P['wat1'])
    d.point((x - 1, y), P['wat2']); d.point((x, y + 2), P['wat0'])

class Path:
    def __init__(self, pts):
        self.pts = pts
        self.seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
        self.L = sum(self.seg)
    def at(self, s):
        s = max(0, min(self.L, s))
        for i, l in enumerate(self.seg):
            if s <= l or i == len(self.seg) - 1:
                t = s / l if l else 0
                (x0, y0), (x1, y1) = self.pts[i], self.pts[i + 1]
                return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            s -= l

def smooth_path(ctrl, n=12):
    """Catmull-Rom through control points"""
    out = []
    pts = [ctrl[0]] + ctrl + [ctrl[-1]]
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t +
                                    (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in range(2)))
    out.append(ctrl[-1])
    return Path(out)

def tube(d, path_pts, width, c_out, c_in, c_hi=None):
    """draw a thick tube along points"""
    r_o, r_i = width / 2 + 1.5, width / 2
    for x, y in path_pts:
        d.ellipse([x - r_o, y - r_o, x + r_o, y + r_o], fill=c_out)
    for x, y in path_pts:
        d.ellipse([x - r_i, y - r_i, x + r_i, y + r_i], fill=c_in)
    if c_hi:
        for x, y in path_pts:
            d.point((int(x - r_i * 0.4), int(y - r_i * 0.5)), c_hi)

def densify(pts, step=1.5):
    out = []
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        n = max(1, int(math.dist(pts[i], pts[i + 1]) / step))
        for k in range(n):
            out.append((x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n))
    out.append(pts[-1]); return out

# ---------- full-res text helpers ----------
def label(D, x, y, s, tx, ty, col=None, sz=28):
    """small label at (tx,ty) full-res with leader line to point (x,y) low-res"""
    col = col or P['white']
    X, Y = x * SC, y * SC
    D.line([X, Y, tx, ty + 10], fill=col, width=3)
    D.rectangle([X - 4, Y - 4, X + 4, Y + 4], fill=col)
    f = font(sz)
    w = f.getlength(s)
    ax = tx - w / 2
    D.rectangle([ax - 8, ty - sz - 2, ax + w + 8, ty + 8], fill=P['ink'])
    D.text((ax, ty - sz), s, font=f, fill=col)

def caption(D, s, alpha=1.0, y=270, sz=44, hl=None):
    if alpha <= 0: return
    f = font(sz)
    lines = []
    for part in s.split("\n"): lines.append(part)
    yy = y - (len(lines) - 1) * (sz + 14) / 2
    for ln in lines:
        w = f.getlength(ln)
        x = W / 2 - w / 2
        # draw word-by-word to color highlight words
        for word in ln.split(" "):
            col = (hl or {}).get(word.strip(".,!?:"), P['white'])
            if alpha < 1: col = mix(P['bg'], col, alpha)
            D.text((x, yy), word, font=f, fill=col, stroke_width=6, stroke_fill=P['ink'])
            x += f.getlength(word + " ")
        yy += sz + 14

def hud(D, s, x=50, y=110, sz=30, col=None):
    col = col or P['white']
    D.polygon([(x, y), (x + 14, y + 11), (x, y + 22)], fill=col)
    D.polygon([(x + 16, y), (x + 30, y + 11), (x + 16, y + 22)], fill=col)
    D.text((x + 44, y - 4), s, font=font(sz), fill=col)

def meter(D, x, y, w, h, frac, col, lab, blink=False):
    D.rectangle([x, y, x + w, y + h], fill=P['ink'], outline=P['dim'], width=3)
    fw = int((w - 12) * max(0, min(1, frac)))
    c = col
    if blink: c = P['red']
    if fw > 0:
        D.rectangle([x + 6, y + 6, x + 6 + fw, y + h - 6], fill=c)
        D.rectangle([x + 6, y + 6, x + 6 + fw, y + 12], fill=mix(c, (255, 255, 255), 0.35))
    D.text((x, y - 34), lab, font=font(24), fill=P['dim'])
