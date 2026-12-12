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


# ---- added 2026-12-10 for 08 bruise: the "any-zoom" tissue renderer (NEW names only; nothing above changed) ----------
# Organs become layer bands + cell parameters. Everything is world-locked cellular noise, so a texture seen at zoom 1 is the
# same tissue at zoom 20 (no screen-grid "QR code" speckle): per-cell domed 4-tone lighting, borders that stay ~1 screen px at
# any zoom, a polygon-inset "shrink a cell" pass, off-centre lumpy nuclei, world-scaled granules. First used by
# scenes_bruise.py (fat lobules, epidermis, osteons, macrophage interior).
def vor2(gx, gy, seed, jit=0.75):
    """cellular noise in cell units: (d1, d2-d1, seed ix, seed iy, offset x, offset y from the seed) (07's vor2, moved)"""
    ix, iy = np.floor(gx), np.floor(gy)
    d1 = np.full(gx.shape, 9.0); d2 = np.full(gx.shape, 9.0)
    kx = np.zeros(gx.shape); ky = np.zeros(gx.shape); rx = np.zeros(gx.shape); ry = np.zeros(gx.shape)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            cx, cy = ix + dx, iy + dy
            px_ = cx + 0.5 + jit * (hsh(cx, cy, seed) - 0.5); py_ = cy + 0.5 + jit * (hsh(cx, cy, seed + 3.1) - 0.5)
            ux, uy = gx - px_, gy - py_
            dd = np.hypot(ux, uy)
            c = dd < d1
            d2 = np.where(c, d1, np.minimum(d2, dd)); d1 = np.where(c, dd, d1)
            kx = np.where(c, cx, kx); ky = np.where(c, cy, ky); rx = np.where(c, ux, rx); ry = np.where(c, uy, ry)
    return d1, d2 - d1, kx, ky, rx, ry

def tone_idx(v, off=(0, 0)):
    """value field 0..1 -> 4-tone ramp index with ordered dither between tones. Any shape: a sub-window of the canvas
    passes its top-left corner as off=(y0, x0) so the dither stays locked to the screen."""
    v = np.asarray(v, float)
    if v.shape == BAYF.shape and off == (0, 0): b = BAYF
    else: b = BAYER4[(np.arange(v.shape[0])[:, None] + off[0]) % 4, (np.arange(v.shape[1])[None, :] + off[1]) % 4]
    return np.clip(np.floor(v * 4 + b - 0.5), 0, 3).astype(np.int8)

def paint(a, m, rmp, v, off=(0, 0)):
    """fill mask m with ramp rmp (outline + 4 tones) by value field v (no outline); off = window corner (see tone_idx)"""
    if not m.any(): return
    v = np.broadcast_to(v, m.shape)
    a[m] = np.array(rmp[1:5], np.uint8)[tone_idx(v, off)[m]]

def blend_px(a, m, col, k):
    if k <= 0 or not m.any(): return
    a[m] = (a[m].astype(float) * (1 - k) + np.array(col, float) * k).astype(np.uint8)

class Cells:
    """A sheet of cells for one camera: Cells(WX, WY, z, (sx, sy), seed, jit, off). WX/WY = world coords of every canvas
    pixel (View.WX/WY), z = zoom, (sx, sy) = cell size in world units. Per-pixel fields: d1, gap (d2-d1 in cell units),
    kx/ky (cell id), rx/ry (offset from the cell's seed, world units), nx/ny (offset / half cell size), h (per-cell hash).
      border(px)      cell borders ~px screen pixels wide at any zoom
      inside(inset)   polygon inset: the cell shrunk away from its borders (a gap opens; "shrink a cell")
      dome(...)       domed light from the top-left, darker toward the border, per-cell tone variation -> value 0..1
      nucleus(...)    off-centre, lumpy nucleus per cell (never a centred round dot: reads as an eye)
      paint(a, m, ramp, ...)  one call: domed 4-tone cells + zoom-scaled 1-px borders in ramp[0]"""
    def __init__(self, WX, WY, z, size, seed=0.0, jit=0.75, off=(0.0, 0.0)):
        self.z, self.sx, self.sy, self.seed = z, float(size[0]), float(size[1]), seed
        gx, gy = (WX - off[0]) / self.sx, (WY - off[1]) / self.sy
        self.d1, self.gap, self.kx, self.ky, rx, ry = vor2(gx, gy, seed, jit)
        self.rx, self.ry = rx * self.sx, ry * self.sy
        self.nx, self.ny = rx * 2.0, ry * 2.0
        self.h = hsh(self.kx, self.ky, seed + 0.5)
    def ident(self): return self.kx * 1000.0 + self.ky
    def border(self, px=0.8, lo=0.02):
        return self.gap < max(lo, px / (min(self.sx, self.sy) * self.z))
    def inside(self, inset=0.0):
        return self.gap > inset
    def dome(self, light=(-0.6, -0.5), k=0.32, base=0.62, rim=0.25, var=0.08, inset=0.0):
        v = base + k * (self.nx * light[0] + self.ny * light[1])
        v = v - rim * np.clip(1 - (self.gap - inset) / 0.22, 0, 1) + var * (self.h - 0.5)
        return v
    def nucleus(self, off=(-0.18, -0.12), r=(0.34, 0.27), lump=0.2, jit=0.14, seed=0.0):
        ox = off[0] + jit * (hsh(self.kx, self.ky, self.seed + seed + 1.7) - 0.5) * 2
        oy = off[1] + jit * (hsh(self.kx, self.ky, self.seed + seed + 2.9) - 0.5) * 2
        dx, dy = self.nx - ox, self.ny - oy
        ang = np.arctan2(dy, dx)
        rr = 1 + lump * (0.55 * np.sin(3 * ang + self.h * 6.283) + 0.45 * np.sin(5 * ang + self.h * 17.0))
        q = np.hypot(dx / r[0], dy / r[1]) / rr
        return q < 1, q, dx, dy
    def paint(self, a, m, ramp, light=(-0.6, -0.5), k=0.32, base=0.62, rim=0.25, var=0.08, inset=0.0, border_px=0.8):
        """domed 4-tone cells inside mask m; inset > 0 leaves the gaps unpainted (returns the painted mask)"""
        cm = m & self.inside(inset)
        paint(a, cm, ramp, self.dome(light, k, base, rim, var, inset))
        if border_px > 0:
            a[cm & (self.gap < inset + max(0.02, border_px / (min(self.sx, self.sy) * self.z)))] = ramp[0]
        return cm

def speckle(WX, WY, size, seed, density=0.5, rad=0.3):
    """world-scaled granules (chromatin, ribosomes, pigment): dots of radius rad (cell units) on a jittered grid of
    `size` world units; density = fraction of grid points that carry a dot"""
    d1, _, kx, ky, _, _ = vor2(WX / size, WY / size, seed)
    return (d1 < rad) & (hsh(kx, ky, seed + 2.2) < density)

def bands(WY, edges):
    """layer bands top -> bottom: edges = [y0, y1, ...] (floats or per-pixel arrays) -> [mask(y0<=Y<y1), ...]"""
    return [(WY >= e0) & (WY < e1) for e0, e1 in zip(edges, edges[1:])]


# ---- added 2026-12-12 for 09 sweat: one cell, edge to edge, from a parameter list (NEW names only; nothing above changed) ----
# cell_interior(view, spec) paints the inside of any cell at any zoom. A cell type = a spec dict (see scenes_sweat.BACT_SPEC:
# a Gram-positive bacterium: mesh wall + bilayer, packed ribosomes, a DNA tangle, no nucleus). Everything is world-locked.
#   depth      f(X, Y) -> (dep, s): dep = world units inside the outer surface (> 0 = inside the cell), s = arc length along it
#   outside    f(a, m, v, dep, s): paints everything outside the cell (m = mask)
#   envelope   layers from the outer surface inward, each dict(kind, w, ...):
#                "fuzz"    w world units of loose threads OUTSIDE dep 0: cols=(thread, dot)
#                "mesh"    porous diagonal lattice: hole, strand, light, node colours + k = mesh size in world units
#                "bilayer" two rows of heads with tails between (two lines at low zoom): head, shade, tail, gap colours
#                "plain"   flat band: ramp
#   cytoplasm  dict(ramp, base, sway)          4-tone streaming ground
#   specks     [dict(size, seed, density, rad, col)]   world-scaled grain
#   nucleoid   dict(q=f(X, Y) (< 1 inside), fill=ramp, strands=[[world pts]], cols=(dark, mid, light), w, amp, pitch)
#              a membrane-free DNA tangle: each strand is drawn as a twisted pair (one line at low zoom)
#   ribosomes  dict(size, r, seed, density, ramps=[ramp, ...], drift=(dx, dy), thin=f(X, Y) -> 0..1)   two-subunit dots
#   bodies     [f(a, v, cyt_mask)]             anything else (vesicles, a nucleus, mitochondria ...)
# Returns dict(base, dep, s, cell, cyt, bands={kind: mask}).
def _mesh_band(a, m, dep, s, z, L):
    k = L['k']
    p1, p2 = (s + dep) / k, (s - dep) / k
    f1 = np.abs(p1 - np.floor(p1) - 0.5); f2 = np.abs(p2 - np.floor(p2) - 0.5)
    lw = max(0.11, 0.62 / (k * z))
    a[m] = L['hole']
    st2 = m & (f2 < lw); st1 = m & (f1 < lw)
    a[st2] = L['strand']; a[st1] = L['light']
    if k * z >= 9:                                                     # lit edge of the strands + sugar beads on the nodes
        a[m & (f1 >= lw) & (f1 < lw + 0.8 / (k * z)) & (p1 - np.floor(p1) > 0.5)] = mix(L['light'], L['hole'], 0.55)
        a[m & (f2 >= lw) & (f2 < lw + 0.8 / (k * z)) & (p2 - np.floor(p2) > 0.5)] = mix(L['strand'], L['hole'], 0.55)
        nd = m & (np.hypot(f1, f2) < max(0.2, 1.2 / (k * z)))
        a[nd] = L['node']

def _bilayer_band(a, m, dep, s, z, L, d0):
    w = L['w']; u = (dep - d0) / w
    if w * z < 5:
        a[m] = L['gap']; a[m & (u < 0.5)] = L['head']; a[m & (u >= 0.5)] = L['shade']; return
    hs = L.get('pitch', 1.2)
    f = s / hs; fr = f - np.floor(f) - 0.5
    a[m] = L['gap']
    a[m & (np.abs(fr) < 0.24) & (u > 0.2) & (u < 0.8) & (np.abs(u - 0.5) > 0.06)] = L['tail']
    r = min(0.46, 0.27 * w / hs)
    for uc in (0.2, 0.8):
        dd = np.hypot(fr, (u - uc) * w / hs)
        hm = m & (dd < r)
        a[hm] = L['head']; a[hm & (fr + (u - uc) * w / hs > r * 0.45)] = L['shade']

def ribosome_dots(a, v, m, R):
    """packed ribosomes inside mask m: big + small subunit, random tilt, domed 3-tone light, 1-px dark rim; R = spec dict"""
    z, r = v.z, R['r']; dx, dy = R.get('drift', (0.0, 0.0)); sz = R['size']
    d1, gap, kx, ky, rx, ry = vor2((v.WX - dx) / sz, (v.WY - dy) / sz, R['seed'], R.get('jit', 0.8))
    rx, ry = rx * sz, ry * sz
    h = hsh(kx, ky, R['seed'] + 1.3); an = hsh(kx, ky, R['seed'] + 2.1) * 6.283
    keep = hsh(kx, ky, R['seed'] + 4.7)
    cx, cy = v.WX - rx, v.WY - ry                                     # the dot's own centre: thinning is per dot, never a cut
    dens = R['density'] * (R['thin'](cx, cy) if 'thin' in R else 1.0)
    on = m & (keep < dens) & (np.hypot(rx, ry) < 1.4 * r)
    jit = R.get('jit', 0.8); cen = lambda i, j: (i + 0.5 + jit * (hsh(i, j, R['seed']) - 0.5), j + 0.5 + jit * (hsh(i, j, R['seed'] + 3.1) - 0.5))
    ox, oy = cen(kx, ky); lim = 2.25 * r / sz
    for i in (-1, 0, 1):                                              # two dots too close: only one stays (dots are never cut in half)
        for j in (-1, 0, 1):
            if i or j:
                nx, ny = cen(kx + i, ky + j)
                on &= ~((np.hypot(nx - ox, ny - oy) < lim) & (hsh(kx + i, ky + j, R['seed'] + 1.3) < h) & (hsh(kx + i, ky + j, R['seed'] + 4.7) < R['density']))
    ca, sa = np.cos(an), np.sin(an)
    u, w = rx * ca + ry * sa, -rx * sa + ry * ca
    qb = np.hypot((u + 0.18 * r) / (0.86 * r), w / r); qs = np.hypot((u - 0.62 * r) / (0.46 * r), w / (0.78 * r))
    big, small = on & (qb < 1), on & (qs < 1) & ~(qb < 1)
    rim = min(0.4, 1.0 / (0.8 * r * z))
    val = 0.62 - 0.36 * (rx + ry) / r
    if r * z > 6: val = val + 0.16 * (speckle(rx + kx * 31.0, ry + ky * 17.0, r * 0.42, 5.0, 0.6, 0.34) - 0.3)
    n = len(R['ramps'])
    for i, rp in enumerate(R['ramps']):
        sel = (h * n).astype(int) == i
        paint(a, big & sel, rp, val); paint(a, small & sel, rp, val - 0.2)
        a[(big & sel) & (qb > 1 - rim)] = rp[0]; a[(small & sel) & (qs > 1 - 1.6 * rim)] = rp[0]
    return big | small

def dna_tangle(a, v, m, N):
    """membrane-free DNA tangle: a pale dithered cloud + scribbled strands (a twisted pair with rungs once zoomed in)"""
    q = N['q'](v.WX, v.WY); z = v.z
    cl = m & (q < 1) & (BAYF < np.clip((1 - q) * 2.2, 0, 1))
    paint(a, cl, N['fill'], 0.75 - 0.5 * q)
    lay = Image.fromarray(a); d = ImageDraw.Draw(lay)
    dk, md, lt = N['cols']; w = max(1, int(round(N['w'] * z)))
    for pts in N['strands']:
        P_ = v.P(pts)
        if N['amp'] * z < 2.2:
            d.line([(x, y + 1) for x, y in P_], fill=dk, width=w); d.line(P_, fill=md, width=w); continue
        A, B, L = [], [], 0.0
        for i, (x, y) in enumerate(P_):
            x0, y0 = P_[max(0, i - 1)]; x1, y1 = P_[min(len(P_) - 1, i + 1)]
            tl = math.hypot(x1 - x0, y1 - y0) or 1.0; nx, ny = -(y1 - y0) / tl, (x1 - x0) / tl
            L += math.hypot(x - x0, y - y0); o = math.sin(L / (N['pitch'] * z) * 2 * math.pi) * N['amp'] * z
            A.append((x + nx * o, y + ny * o)); B.append((x - nx * o, y - ny * o))
            if i % 3 == 0 and abs(o) > 1.2: d.line([A[-1], B[-1]], fill=dk, width=1)
        d.line([(x, y + 1) for x, y in B], fill=dk, width=w + 1); d.line(B, fill=md, width=w)
        d.line([(x, y + 1) for x, y in A], fill=dk, width=w + 1); d.line(A, fill=lt, width=w)
    b = np.array(lay); a[m] = b[m]

def cell_interior(v, spec):
    X, Y, z = v.WX, v.WY, v.z
    a = np.empty((LH, LW, 3), np.uint8); a[:] = P['bg']
    dep, s = spec['depth'](X, Y)
    cell = dep >= 0
    if 'outside' in spec: spec['outside'](a, ~cell, v, dep, s)
    d0 = 0.0; bands_ = {}
    for L in spec.get('envelope', ()):
        if L['kind'] == "fuzz":
            w = L['w']; u = -dep / w
            edge = 0.45 + 0.5 * np.abs(np.sin(s * 0.31 + 1.7 * np.sin(s * 0.083)))
            fm = (dep < 0) & (u < edge)
            th = fm & (np.abs(np.sin(s * 1.15 + 1.4 * np.sin(u * 4 + s * 0.2))) < max(0.2, 0.5 / z))
            a[th] = L['cols'][0]; a[fm & speckle(X, Y, 1.9, 211.0, 0.5, max(0.2, 0.4 / z))] = L['cols'][1]
            bands_['fuzz'] = fm; continue
        m = cell & (dep >= d0) & (dep < d0 + L['w'])
        if L['kind'] == "mesh": _mesh_band(a, m, dep, s, z, L)
        elif L['kind'] == "bilayer": _bilayer_band(a, m, dep, s, z, L, d0)
        else: paint(a, m, L['ramp'], 0.7 - 0.4 * (dep - d0) / L['w'])
        if 'edge' in L: a[m & (dep - d0 < max(0.3, 1.0 / z))] = L['edge']
        bands_[L['kind']] = m; d0 += L['w']
    cyt = dep >= d0
    C = spec['cytoplasm']
    paint(a, cyt, C['ramp'], C.get('base', 0.5) + C.get('sway', 0.12) * np.sin(X * 0.045 + 1.7 * np.sin(Y * 0.031)) * np.sin(Y * 0.052 + 0.6)
          + 0.05 * np.sin((X + Y) * 0.13) - 0.3 * np.clip(1 - (dep - d0) / 14.0, 0, 1))
    for g in spec.get('specks', ()): a[cyt & speckle(X, Y, g['size'], g['seed'], g['density'], g['rad'])] = g['col']
    if 'nucleoid' in spec: dna_tangle(a, v, cyt, spec['nucleoid'])
    if 'ribosomes' in spec: ribosome_dots(a, v, cyt & (dep > d0 + spec['ribosomes']['r'] * 0.5), spec['ribosomes'])
    for f in spec.get('bodies', ()): f(a, v, cyt)
    return dict(base=a, dep=dep, s=s, cell=cell, cyt=cyt, bands=bands_)
