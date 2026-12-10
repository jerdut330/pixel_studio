"""Shared drawing helpers for every video (moved verbatim from the older scene files, 2026-12-10).
New scenes_<topic>.py files import from here, not from older scenes_*.py files.
Everything works on the 270x480 canvas (LW x LH from lib). Organ drawing (gut, ribs, spine, lungs, body outline) still
lives in the older scene files until body.py exists.
Do not change behaviour here: every video from 02 on renders through these functions, and loops must stay pixel-exact."""
from lib import *


# ---- from scenes_gum.py (02 gum) ------------------------------------------------------------
BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16

FLOATS = [(38, 134, 0, 10), (228, 126, 1, 0), (24, 262, 1, 0), (34, 372, 0, 8), (236, 198, 0, 6), (222, 372, 1, 0)]

def floaters(d, T, z, tau):
    for i, (fx, fy, kind, r) in enumerate(FLOATS):
        x, y = T((fx + math.sin(tau * 0.5 + i * 1.7) * 3, fy + math.cos(tau * 0.4 + i) * 4))
        if kind == 0:  # cell icon
            R = r * z
            d.ellipse([x - R, y - R * 0.85, x + R, y + R * 0.85], fill=hx('#132430'), outline=hx('#2c5868'), width=max(1, int(z)))
            d.ellipse([x - R * 0.35 + 1, y - R * 0.3, x + R * 0.35 + 1, y + R * 0.3], fill=hx('#24485a'))
        else:  # molecule icon
            rot = tau * 0.3 + i
            at = [(x + math.cos(rot + k * 2.1) * 6 * z, y + math.sin(rot + k * 2.1) * 6 * z) for k in range(3)]
            for ax, ay in at: d.line([x, y, ax, ay], fill=hx('#2a4a5a'), width=max(1, int(z)))
            for ax, ay in at + [(x, y)]:
                rr_ = 2 * z
                d.ellipse([ax - rr_, ay - rr_, ax + rr_, ay + rr_], fill=hx('#3a6476'))

# Scenes draw their empty areas in exactly P['bg'] / P['grid']; compose() swaps those pixels for a
# location-matched backdrop: far dithered shapes + slow drift particles + centre-only dim grid + vignette.
YY, XX = np.mgrid[0:LH, 0:LW]
BAY = BAYER4[YY % 4, XX % 4]
RC = np.hypot((XX - 135) / 135, (YY - 240) / 240)
VIG = np.clip((RC - 0.7) / 0.7, 0, 1)                       # 0 centre -> 1 corners
GRID_SHOW = BAY < np.clip(0.85 - RC * 0.8, 0, 1) * 0.9      # grid only partly visible, fading out to the edges
GRID_DIM = np.array(mix(P['bg'], P['grid'], 0.75), np.uint8)

ZDIM = np.ones((LH, LW))
ZDIM = np.minimum(ZDIM, np.clip(0.3 + (YY - 90) / 25 * 0.7, 0.3, 1))      # caption rows: very dark
ZDIM[YY > 405] = np.minimum(ZDIM[YY > 405], 0.55)                          # bottom UI zone: calm
ZDIM[(XX > 237) & (YY > 225) & (YY < 400)] = 0.55                           # right UI strip: calm

def compose(im, back, grid=True):
    a = np.array(im)
    isbg = (a == np.array(P['bg'], np.uint8)).all(axis=2)
    isgr = (a == np.array(P['grid'], np.uint8)).all(axis=2)
    empty = isbg | isgr
    a[empty] = back[empty]
    if grid: a[isgr & GRID_SHOW] = GRID_DIM
    a = (a * (1 - 0.42 * VIG)[:, :, None]).astype(np.uint8)  # vignette (per low-res pixel -> stays crisp)
    return Image.fromarray(a)


# ---- from scenes_breath.py (03 breath v1) ------------------------------------------------------------
def cam(z, c, o=(LW / 2, LH / 2)):
    cx, cy = c; ox, oy = o
    return lambda q: ((q[0] - cx) * z + ox, (q[1] - cy) * z + oy)

def erode(m):
    pm = np.pad(m, 1)
    return pm[1:-1, 1:-1] & pm[:-2, 1:-1] & pm[2:, 1:-1] & pm[1:-1, :-2] & pm[1:-1, 2:]

def put_inset(im, content, cx, cy, r, border, p=1.0):
    if p < 1:
        r = max(2, int(round(r * p))); content = content.resize((2 * r + 1, 2 * r + 1), Image.NEAREST)
    S = 2 * r + 1
    m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).ellipse([0, 0, S - 1, S - 1], fill=255)
    im.paste(content, (cx - r, cy - r), m)
    d = ImageDraw.Draw(im)
    d.ellipse([cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1], outline=P['ink'], width=1)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=border, width=2)

FADE_M = BAYER4[YY % 4, XX % 4] < np.clip((100 - YY) / 100, 0, 1)
def fade_top(im):
    """ordered-dither the caption rows into the backdrop (empty = bg, compose fills it)"""
    a = np.array(im); a[FADE_M] = P['bg']; return Image.fromarray(a)

BAYF = BAYER4[YY % 4, XX % 4]

def cam_inv(z, c, o=(LW / 2, LH / 2)):
    """screen pixel grid -> world coords (for world-locked texture)"""
    return (XX - o[0]) / z + c[0], (YY - o[1]) / z + c[1]

def pmask(size, pts):
    m = Image.new("L", size); ImageDraw.Draw(m).polygon(pts, fill=255); return np.array(m) > 0


# ---- from scenes_breath2.py (03 breath v2) ------------------------------------------------------------
def lab(D, lines, tx, ty, target=None, col=None, src=None, via=None):
    """lines = [[(text, size, colour), ...], ...]; box centred on tx, top at ty; leader from the low-res target point
    to the nearest point of the box; plain word big, science word small (own colour)."""
    col = col or P['white']
    rows = []
    for ln in lines:
        ws = [font(sz).getlength(s) for s, sz, _ in ln]
        caps = [font(sz).getbbox(s)[3] - font(sz).getbbox(s)[1] for s, sz, _ in ln]
        rows.append((ln, ws, max(caps), sum(ws) + 16 * (len(ln) - 1)))
    w = max(r[3] for r in rows); h = sum(r[2] for r in rows) + 18 * (len(rows) - 1)
    x0, y0, x1, y1 = tx - w / 2 - 14, ty - 12, tx + w / 2 + 14, ty + h + 12
    if target is not None:
        X, Y = target[0] * SC, target[1] * SC
        qx, qy = src if src is not None else (min(max(X, x0), x1), min(max(Y, y0), y1))
        pts = [(qx, qy)] + list(via or []) + [(X, Y)]
        D.line(pts, fill=P['ink'], width=7, joint='curve')
        D.line(pts, fill=col, width=3, joint='curve')
        D.rectangle([X - 5, Y - 5, X + 5, Y + 5], fill=P['ink']); D.rectangle([X - 3, Y - 3, X + 3, Y + 3], fill=col)
    D.rectangle([x0, y0, x1, y1], fill=P['ink'], outline=mix(P['ink'], col, 0.35), width=2)
    yb = ty
    for ln, ws, ch, lw in rows:
        x = tx - lw / 2; yb += ch
        for (s, sz, c), wd in zip(ln, ws):
            f = font(sz); D.text((x, yb - f.getbbox(s)[3]), s, font=f, fill=c or col); x += wd + 16
        yb += 18
    return (x0, y0, x1, y1)

def grid_world(z, c):
    im = Image.new("RGB", (LW, LH), P['bg']); d = ImageDraw.Draw(im)
    cx, cy = c; ox, oy = LW / 2, LH / 2; step = 10 * z
    x = ((math.ceil(((0 - ox) / z + cx) / 10) * 10) - cx) * z + ox
    while x < LW: d.line([int(x), 0, int(x), LH], fill=P['grid']); x += step
    y = ((math.ceil(((0 - oy) / z + cy) / 10) * 10) - cy) * z + oy
    while y < LH: d.line([0, int(y), LW, int(y)], fill=P['grid']); y += step
    return im

def _masked(img, base, win):
    a = np.array(base); o = np.array(img); a[win] = o[win]; return a


# ---- from scenes_brainfreeze.py (04 brain freeze) ------------------------------------------------------------
F = {k: hx(v) for k, v in dict(
    frost='#e8fbff', frost2='#7acbe6', frostR='#bfefff', scoop0='#c8708a', scoop1='#f0a0b8', scoop2='#f8c8d4', scoop3='#fff0f4',
    cone0='#7a4a1e', cone1='#b0742e', cone2='#d89a48', cone3='#f0c070',
    nerve0='#6a5a2a', nerve1='#b09a40', nerve2='#e8d060', nerve3='#fff2a0', nerveD='#5e5434', spark='#fff2a0',
    pain='#ff9a2e', painG='#ff7a1a', dura='#4a5a78', duraL='#7890b0', csf='#1e3a48', pia='#d08898', sinus='#5a2234',
    pialv='#4a1e28', sulc='#2a141e', fiss='#120c10', wall='#6a1c28', lumen='#b02a38', arthi='#e04a50', cellB='#ff6a6a',
    cellD='#7a1c2a', cellM='#e0404a', mouth='#2a0e16', air='#101820', probe='#9aa4b4', probeT='#efe4c8',
    skin='#e6a483', hair='#2a2640', mus='#6a3a3a').items()}

def pl2(plain, sci, col):
    """two-line label: plain word (56) over the science word (48, dimmer; cap height 30 px >= 24)"""
    return [[(plain, LBIG, col)], [(sci.upper(), LSM, mix(col, P['dim'], 0.3))]]
LBIG, LSM = 56, 48                       # multiples of 8 -> whole Silkscreen pixels

class View:
    """camera into avatar world coords: T(world)->canvas, WX/WY = world coords of every canvas pixel"""
    def __init__(self, z, c, o=(LW / 2, LH / 2)):
        self.z, self.c, self.o = z, c, o
        self.T = cam(z, c, o)
        self.WX, self.WY = cam_inv(z, c, o)
    def P(self, pts): return [self.T(q) for q in pts]
    def ell(self, cx, cy, rx, ry): return ((self.WX - cx) / rx) ** 2 + ((self.WY - cy) / ry) ** 2 < 1
    def poly(self, pts): return pmask((LW, LH), self.P(pts))
    def line(self, pts, w):
        m = Image.new("L", (LW, LH)); ImageDraw.Draw(m).line(self.P(pts), fill=255, width=max(1, int(round(w * self.z))), joint="curve")
        if w * self.z >= 3:
            dd = ImageDraw.Draw(m); r = w * self.z / 2
            for x, y in self.P([pts[0], pts[-1]]): dd.ellipse([x - r, y - r, x + r, y + r], fill=255)
        return np.array(m) > 0
    def px(self, w): return max(1, int(round(w * self.z)))

def hsh(ix, iy, seed=0.0):
    return np.abs(np.modf(np.sin(ix * 12.9898 + iy * 78.233 + seed * 37.719) * 43758.5453)[0])

def vor(WX, WY, s, seed=0.0, jit=0.7):
    """world-locked cellular noise: (dist to nearest seed, edge gap d2-d1, cell hash) in cell units"""
    gx, gy = WX / s, WY / s
    ix, iy = np.floor(gx), np.floor(gy)
    d1 = np.full(gx.shape, 9.0); d2 = np.full(gx.shape, 9.0); cid = np.zeros(gx.shape)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            cx, cy = ix + dx, iy + dy
            h1 = hsh(cx, cy, seed)
            px_ = cx + 0.5 + jit * (h1 - 0.5); py_ = cy + 0.5 + jit * (hsh(cx, cy, seed + 3.1) - 0.5)
            d = np.hypot(gx - px_, gy - py_)
            closer = d < d1
            d2 = np.where(closer, d1, np.minimum(d2, d)); cid = np.where(closer, h1, cid); d1 = np.minimum(d1, d)
    return d1, d2 - d1, cid

def shade4(a, m, ramp, v, outline=True, hi=None):
    """4-tone ordered-dither ramp fill (ramp = outline + 4 tones), 1-px outline, optional top-edge highlight colour"""
    if not m.any(): return
    v = np.broadcast_to(v, m.shape)
    idx = np.clip(np.floor(v * 4 + BAYF - 0.5), 0, 3).astype(np.int8)
    cols = np.array(ramp[1:5], np.uint8)
    a[m] = cols[idx[m]]
    if hi is not None:
        up = np.zeros_like(m); up[1:] = m[:-1]
        a[m & ~up] = hi
    if outline: a[m & ~erode(m)] = ramp[0]

def tint(a, m, col, k):
    if k <= 0 or not m.any(): return
    a[m] = (a[m].astype(float) * (1 - k) + np.array(col, float) * k).astype(np.uint8)

def dimm(a, m, f, to=None):
    to = np.array(P['bg'] if to is None else to, float)
    a[m] = (to + (a[m].astype(float) - to) * f).astype(np.uint8)

def dith(m, k):
    """ordered-dither subset of mask m with coverage k (0..1)"""
    return m & (BAYF < k)

def cell_col(u):
    """blood colour along a vessel: dark red -> bright red (never blue)"""
    return mix(F['cellD'], F['cellM'], max(0.0, min(1.0, u)))

FGP = [(0.0, 0.10, 9, 0.9), (1.3, 0.85, 7, 1.2), (2.1, 0.30, 11, 0.7), (3.4, 0.62, 6, 1.4)]
def fg_particles(im, t, col, xs=(0, 46), ys=(240, 470)):
    """a few large, soft (dithered), fast particles near the frame edge: depth without covering text/subject"""
    a = np.array(im)
    for ph, fx, r, sp in FGP:
        u = ((t * 0.28 * sp + ph * 0.37) % 1.0)
        x = lerp(xs[0], xs[1], fx) + 8 * math.sin(t * 1.3 + ph)
        y = lerp(ys[1] + r, ys[0] - r, u)
        if fx > 0.5: x = LW - x + 4
        d = np.hypot(XX - x, YY - y) / r
        m = (d < 1) & (BAYF < 0.45 * (1 - d ** 2))
        a[m] = (a[m] * 0.45 + np.array(col) * 0.55).astype(np.uint8)
    im.paste(Image.fromarray(a))

def _keys(keys, t):
    if t <= keys[0][0] or t >= keys[-1][0]: return None
    for (t0, e0, h0), (t1, e1, h1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            u = eio((t - t0) / (t1 - t0))
            return (lerp(e0[0], e1[0], u), lerp(e0[1], e1[1], u)), (lerp(h0[0], h1[0], u), lerp(h0[1], h1[1], u))
