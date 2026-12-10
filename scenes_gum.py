"""What happens if you swallow gum? -- scenes, timeline, overlays, frame(t).
Structure follows scenes.py; shared helpers come from lib.py."""
from lib import *
from kit import BAY, BAYER4, FLOATS, GRID_DIM, GRID_SHOW, RC, VIG, XX, YY, ZDIM, compose, floaters   # moved to kit.py

TOTAL = 30.0
# (name, start, end)
SCN = [("hook", 0.0, 3.0), ("stomach", 3.0, 6.0), ("acid", 6.0, 10.0), ("pylorus", 10.0, 13.0), ("intestine", 13.0, 20.0),
       ("skip", 20.0, 24.0), ("twist", 24.0, 28.0), ("loop", 28.0, 30.0)]
WIPE_IN = {"stomach", "intestine", "twist", "loop"}  # scenes that open with a slice wipe
WIPE = 0.5

G = {k: hx(v) for k, v in dict(
    gum0='#8a1f55', gum1='#d9488f', gum2='#ff86c0', gum3='#ffd3ea',
    brn0='#3b2416', brn1='#6b4128', brn2='#94613c', brn3='#c08c5e',
    acid0='#5e7a12', acid1='#b5d92f', acid2='#e9ff80', liq='#222a14',
    food0='#a5441a', food1='#e8782a', food2='#ffb060',
    lumen='#1c1219', eso0='#3a1622', eso1='#5c2232', eso2='#7e3444',
    si0='#6e2f3c', si1='#a8505e', si2='#d07a80', si3='#f0aaa6',
    co0='#40261a', co1='#6e452d', co2='#9a6a46', co3='#c49870',
).items()}

HL = {"gum": G['gum2'], "7": P['amber'], "years": P['amber'], "base": G['gum2'], "food": G['food2'],
      "A": P['amber'], "day": P['amber'], "or": P['amber'], "two": P['amber'], "Myth": P['green'], "lots": P['red'],
      "small": G['si3'], "intestine": G['si3']}
CAP = {"hook": "Swallowed gum?\n7 years stuck?", "stomach": "Stomach acid hits it", "acid": "Acids can't break\nthe gum base.",
       "pylorus": "Next stop:\nsmall intestine", "intestine": "It rides along with\nyour food", "skip": "A day or two later...",
       "twist": "Myth busted.\nRare risk: lots at once."}
CAP_SZ, LAB_SZ, HUD_SZ = 48, 40, 40  # multiples of 8 -> whole Silkscreen pixels

GRID = grid_bg()

# ================= sprites =================
def blob(d, x, y, k=0.0, sq=0.0, s=1.0):
    """chewed-gum blob. k: 0 pink -> 1 brown, sq: + flatter / - taller"""
    x, y = int(round(x)), int(round(y))
    cs = [mix(G[f'gum{i}'], G[f'brn{i}'], k) for i in range(4)]
    w = 9 * s * (1 + 0.35 * sq); h = 7 * s * (1 - 0.35 * sq)
    parts = [(0, 0, w, h), (-w * 0.45, -h * 0.5, w * 0.55, h * 0.6), (w * 0.5, h * 0.35, w * 0.5, h * 0.55)]
    for dx, dy, rx, ry in parts:
        d.ellipse([x + dx - rx - 1, y + dy - ry - 1, x + dx + rx + 1, y + dy + ry + 1], fill=P['ink'])
    for dx, dy, rx, ry in parts:
        d.ellipse([x + dx - rx, y + dy - ry, x + dx + rx, y + dy + ry], fill=cs[0])
    for dx, dy, rx, ry in parts:
        d.ellipse([x + dx - rx, y + dy - ry, x + dx + rx - 2, y + dy + ry - 2], fill=cs[1])
    d.ellipse([x - w * 0.65, y - h * 0.85, x + w * 0.05, y - h * 0.1], fill=cs[2])
    d.rectangle([x - w * 0.5, y - h * 0.65, x - w * 0.5 + 1, y - h * 0.65 + 1], fill=cs[3])
    return w, h

def food(d, x, y, k=0.0, r=2):
    x, y = int(round(x)), int(round(y))
    c0 = mix(G['food0'], G['brn1'], k); c1 = mix(G['food1'], G['brn2'], k); c2 = mix(G['food2'], G['brn3'], k)
    d.rectangle([x - r - 1, y - r - 1, x + r + 1, y + r + 1], fill=P['ink'])
    d.rectangle([x - r, y - r, x + r, y + r], fill=c1)
    if r > 1: d.rectangle([x - r + 1, y + r - 1, x + r, y + r], fill=c0)
    d.point((x - r, y - r), c2)
    if r > 1: d.point((x - r + 1, y - r), c2)

def sparkle(d, x, y, big, col):
    x, y = int(x), int(y)
    d.point((x, y), col)
    if big:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): d.point((x + dx, y + dy), col)

def dither_fade(im, y1=100):
    """ordered-dither the top y1 rows into the grid bg (crisp pixels, no alpha bands)"""
    a = np.array(im); g = np.array(GRID)
    yy, xx = np.mgrid[0:y1, 0:LW]
    m = BAYER4[yy % 4, xx % 4] < (y1 - yy) / y1
    a[:y1][m] = g[:y1][m]
    return Image.fromarray(a)

def cut_cap(d, x0, x1, y):
    """cross-section cut edge at the top of a tube"""
    d.line([x0, y, x1, y], fill=P['ink'])

def tag(big, D, x, y, s, tx, ty, col):
    """lib.label, but when the label sits below its target the leader stops at the box
    (lib draws it to ty+10, 2 px past the box bottom) -> restore that strip"""
    box = (tx - 6, ty + 9, tx + 7, ty + 14)
    keep = big.crop(box) if y * SC < ty else None
    label(D, x, y, s, tx, ty, col, LAB_SZ)
    if keep is not None: big.paste(keep, box[:2])

def hud_line(D, s, col=None, x=50, y=110):
    """lib.hud arrows, text aligned to the bigger HUD font"""
    col = col or P['white']
    hud(D, "", x=x, y=y, col=col)
    f = font(HUD_SZ); top = f.getbbox(s)[1]
    D.text((x + 44, y - top), s, font=f, fill=col, stroke_width=4, stroke_fill=P['ink'])

# ================= HOOK: gulp in the throat (outside) =================
HOOK_P = smooth_path([(150, 92), (146, 170), (131, 260), (128, 340), (137, 420), (140, 500)])
HOOK_PTS = densify(HOOK_P.pts, 1.0)
HOOK_V, HOOK_S0 = 50.0, 80.0

def make_hook_bg():
    im = grid_bg(); d = ImageDraw.Draw(im)
    pts = densify([(150, -12), (150, 92)], 1.0) + HOOK_PTS  # tube continues up past the top edge
    tube(d, pts, 34, G['eso0'], G['eso1'])
    tube(d, pts, 22, G['eso1'], G['eso2'])
    tube(d, pts, 15, G['eso2'], G['lumen'])
    for i in range(0, len(pts), 9):  # muscle rings
        x, y = pts[i]
        d.line([x - 17, y, x - 13, y], fill=G['eso0']); d.line([x + 13, y, x + 17, y], fill=G['eso0'])
    return dither_fade(im)  # soft dithered fade toward the top (behind the caption)
HOOK_BG = make_hook_bg()

def hook_blob_pos(lt):
    s = HOOK_S0 + HOOK_V * lt
    return s, HOOK_P.at(s)

def sc_hook(lt, im, d):
    im.paste(HOOK_BG)
    s, (bx, by) = hook_blob_pos(lt)
    # bulge: the tube stretches around the gum
    i0 = int(s)
    seg = HOOK_PTS[max(0, i0 - 9):i0 + 10]
    tube(d, seg, 38, G['eso0'], G['eso1'])
    tube(d, seg, 28, G['eso1'], G['eso2'])
    tube(d, seg, 21, G['eso2'], G['lumen'])
    # trachea in front of the oesophagus (overlaps its left wall, never the gum)
    for x, y in HOOK_PTS[::2]:
        if y < 96 or y > LH: continue
        f = min(1.0, (y - 96) / 16)
        d.rectangle([x - 40, y, x - 13, y + 1], fill=mix(P['bg'], hx('#2c3644'), f))
    for i in range(0, len(HOOK_PTS), 9):
        x, y = HOOK_PTS[i]
        if y < 100: continue
        d.rounded_rectangle([x - 41, y, x - 12, y + 3], 1, fill=hx('#3e4a5a'))
    # sparkle trail: emitted every 0.12 s at the blob, fades out
    k1 = math.floor(lt / 0.12)
    for k in range(k1 - 7, k1 + 1):
        te = k * 0.12; age = lt - te
        if age < 0 or age > 0.85: continue
        _, (px, py) = hook_blob_pos(te)
        jx = math.sin(k * 2.7) * 4
        col = [P['white'], G['gum3'], G['gum2']][k % 3]
        sparkle(d, px + jx, py - 12 - age * 4, age < 0.35 and (k + int(lt * 10)) % 2 == 0, mix(col, G['lumen'], age / 0.85))
    blob(d, bx, by, 0.0, -0.3, 1.1)
    return bx, by

# ================= BODY SILHOUETTE (outside zoom level, opening dive, loop, mini-map) =================
BODY_C = (135, 240)                      # world point at screen centre when z == 1
# proportions: head 56 tall (100-156), short neck, torso shoulders->hips ~3 heads (168->336), legs below
HEAD = (135, 128, 21, 28)                # cx, cy, rx, ry -- no face, outline only
NECK = (125, 150, 145, 172)
_TO = [(145, 170), (165, 176), (193, 183), (202, 194), (200, 214), (197, 244), (194, 284), (197, 318), (201, 340),
       (197, 390), (191, 450), (187, 500)]
_TI = [(143, 500), (141, 430), (139, 372), (135, 356)]
TORSO = _TO + _TI + [(270 - x, y) for x, y in reversed(_TI[:-1])] + [(270 - x, y) for x, y in reversed(_TO)]
MOUTH = (135, 148)
# gum route ------------------------------------------------------------------
GUT_ESO = smooth_path([(135, 148), (135, 172), (136, 200), (138, 228), (142, 238), (150, 246)], 8)  # midline, through the diaphragm slightly to the person's left
GUT_STOM = smooth_path([(150, 246), (156, 238), (166, 234), (178, 236), (184, 244), (186, 256), (182, 270), (172, 280),
                        (158, 284), (146, 282), (139, 274), (138, 264), (146, 261), (152, 255), (150, 246)], 6)  # J-shaped sac, viewer's right
STOM_C = (167, 261)
_DUO = [(138, 264), (130, 262), (123, 268), (121, 278), (125, 287), (134, 290)]                    # C-curve, viewer's left of midline
_SI = [(150, 294), (166, 296), (168, 301), (160, 304), (112, 304), (107, 308), (112, 312), (166, 312), (168, 317),
       (160, 320), (112, 320), (104, 323), (99, 325)]                                                # coils -> caecum (viewer's lower left)
_COLON = [(95, 312), (95, 290), (97, 274), (101, 267),                                               # ascending -> hepatic flexure
          (116, 282), (140, 290), (162, 289), (180, 278), (190, 262),                               # transverse -> splenic flexure (high)
          (189, 280), (187, 300), (185, 318),                                                       # descending (viewer's right)
          (176, 332), (160, 338), (148, 333), (139, 338), (136, 345), (135, 352)]                   # sigmoid -> rectum (midline)
GUT_LOW = smooth_path(_DUO + _SI + _COLON, 6)
def _s_at(pt):
    pts = GUT_LOW.pts; i = min(range(len(pts)), key=lambda k: math.dist(pts[k], pt))
    return sum(GUT_LOW.seg[:i])
S_DUO_END, S_CAECUM, S_HEPATIC, S_SPLENIC, S_SIGMOID = (_s_at((134, 290)), _s_at((99, 325)), _s_at((101, 267)),
                                                       _s_at((190, 262)), _s_at((185, 318)))
BODY_FILL, BODY_LINE, GUT_COL = hx('#161e2f'), hx('#6e82a7'), hx('#86425f')

SPINE, LUNG, LUNG_L, RIB = hx('#222b40'), hx('#2a2236'), hx('#4a3858'), hx('#3e4a62')
LIV, LIV_L, HEART, HEART_H = hx('#3a2420'), hx('#5a382a'), hx('#62202e'), hx('#7e2a3a')
SPLEEN, DIAPH, TRACH = hx('#3a1e36'), hx('#7a4a62'), hx('#4a5a70')
LUNG_R = [(118, 168), (106, 172), (94, 182), (85, 198), (81, 220), (82, 244), (90, 236), (112, 222), (128, 228),     # viewer's left
          (130, 206), (129, 184), (124, 172)]
LUNG_LT = [(152, 168), (164, 172), (176, 182), (185, 198), (189, 222), (193, 248), (176, 236), (162, 228),         # viewer's right, smaller,
           (156, 226), (151, 214), (146, 204), (141, 190), (141, 176), (146, 170)]                                # cardiac notch
DIAPH_PTS = [(78, 246), (90, 232), (112, 222), (128, 228), (136, 232), (148, 230), (162, 228), (180, 236), (194, 250)]
LIVER_PTS = [(82, 246), (84, 236), (96, 228), (112, 224), (126, 228), (140, 234), (156, 238), (166, 242),            # under the right dome,
             (152, 248), (138, 255), (116, 262), (96, 264), (86, 258)]                                             # tapering across the midline
HEART_PTS = [(132, 204), (140, 198), (154, 200), (161, 210), (164, 230), (148, 229), (136, 226), (130, 216)]       # apex down, viewer's right


def _scaled(pts, c, k): return [(c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k) for x, y in pts]

RIB_ENV = [(178, 10), (182, 36), (188, 48), (198, 56), (212, 60), (262, 61)]   # ribcage half-width by height
def rib_env(y):
    if y <= RIB_ENV[0][0]: return RIB_ENV[0][1]
    for (y0, w0), (y1, w1) in zip(RIB_ENV, RIB_ENV[1:]):
        if y <= y1: return lerp(w0, w1, (y - y0) / (y1 - y0))
    return RIB_ENV[-1][1]
ENV_POLY = [(135 + rib_env(y) - 3, y) for y in range(178, 264, 2)] + [(135 - rib_env(y) + 3, y) for y in range(262, 177, -2)]

def paint_lungs(im, T, z, tau):
    """lungs breathe but are clipped to the inside of the ribcage at every phase"""
    br = 1 + 0.035 * math.sin(2 * math.pi * tau / 3.0)
    lm = Image.new("L", im.size); ld = ImageDraw.Draw(lm)
    for pts, c in ((LUNG_R, (106, 210)), (LUNG_LT, (168, 210))):
        ld.polygon([T(q) for q in _scaled(pts, c, br)], fill=255)
    em = Image.new("L", im.size); ImageDraw.Draw(em).polygon([T(q) for q in ENV_POLY], fill=255)
    m = (np.array(lm) > 0) & (np.array(em) > 0)
    pm = np.pad(m, 1)
    er = pm[1:-1, 1:-1] & pm[:-2, 1:-1] & pm[2:, 1:-1] & pm[1:-1, :-2] & pm[1:-1, 2:]
    a = np.array(im); a[m] = LUNG; a[m & ~er] = LUNG_L
    im.paste(Image.fromarray(a))

def organs(d, T, z, tau):
    """behind the gut path: spine, lungs (breathing), heart (beating), diaphragm, liver, spleen"""
    lw = max(1, int(round(z)))
    d.polygon([T(q) for q in LIVER_PTS], fill=LIV, outline=LIV_L, width=lw)
    d.ellipse([T((185, 237)), T((195, 255))], fill=SPLEEN, outline=hx('#52304c'), width=lw)
    hb = 1 + 0.08 * max(0.0, math.sin(2 * math.pi * tau / 0.8)) ** 6
    d.polygon([T(q) for q in _scaled(HEART_PTS, (147, 215), hb)], fill=HEART, outline=HEART_H, width=lw)
    d.rectangle([T((137, 205)), T((140, 208))], fill=HEART_H)
    d.line([T(q) for q in DIAPH_PTS], fill=DIAPH, width=max(1, int(round(2 * z))), joint="curve")   # dome over liver/stomach, heart rests on it

def organs_front(d, T, z, tau):
    """in front of the gut path: trachea + bronchi (in front of the oesophagus), sternum, clavicles, ribs"""
    lw = max(1, int(round(z)))
    d.line([T((134, 150)), T((134, 197))], fill=TRACH, width=max(1, int(round(4 * z))))
    for y in range(152, 196, 4): d.line([T((132, y)), T((136, y))], fill=hx('#5e7088'), width=lw)
    d.line([T((134, 197)), T((124, 204)), T((116, 214))], fill=TRACH, width=max(1, int(round(2 * z))))
    d.line([T((134, 197)), T((144, 204)), T((152, 212))], fill=TRACH, width=max(1, int(round(2 * z))))
    d.rectangle([T((133, 180)), T((137, 228))], fill=RIB)
    for sg in (1, -1):
        d.line([T((135 + sg * 4, 178)), T((135 + sg * 26, 176)), T((135 + sg * 52, 184))], fill=RIB, width=lw)
        for i in range(8):
            y0 = 180 + 10 * i
            inner = 4 + max(0, i - 4) * 9
            pts = [(135 + sg * inner, y0 + max(0, i - 4) * 4), (135 + sg * rib_env(y0) * 0.5, y0 - 1 + max(0, i - 4) * 3),
                   (135 + sg * rib_env(y0 + 6), y0 + 6), (135 + sg * rib_env(y0 + 16), y0 + 16)]
            d.line([T(q) for q in pts], fill=RIB, width=lw)

def body_draw(im, z, c, o=(LW / 2, LH / 2), grid=True, lw=1.6, anim=None):
    """faceless head+torso outline with the gut path drawn faintly inside; vector -> crisp at any zoom"""
    cx, cy = c; ox, oy = o
    T = lambda q: ((q[0] - cx) * z + ox, (q[1] - cy) * z + oy)
    w_, h_ = im.size
    d = ImageDraw.Draw(im)
    if grid:
        d.rectangle([0, 0, w_, h_], fill=P['bg'])
        step = 10 * z
        x = ((math.ceil(((0 - ox) / z + cx) / 10) * 10) - cx) * z + ox
        while x < w_: d.line([int(x), 0, int(x), h_], fill=P['grid']); x += step
        y = ((math.ceil(((0 - oy) / z + cy) / 10) * 10) - cy) * z + oy
        while y < h_: d.line([0, int(y), w_, int(y)], fill=P['grid']); y += step
    if anim is not None: floaters(d, T, z, anim)
    mask = Image.new("L", im.size); md = ImageDraw.Draw(mask)
    md.polygon([T(q) for q in TORSO], fill=255)
    hx_, hy_, rx, ry = HEAD
    md.ellipse([T((hx_ - rx, hy_ - ry)), T((hx_ + rx, hy_ + ry))], fill=255)
    md.rectangle([T((NECK[0], NECK[1])), T((NECK[2], NECK[3]))], fill=255)
    m = np.array(mask) > 0
    pm = np.pad(m, 1, mode='edge')
    er = pm[1:-1, 1:-1] & pm[:-2, 1:-1] & pm[2:, 1:-1] & pm[1:-1, :-2] & pm[1:-1, 2:]
    a = np.array(im); a[m] = BODY_FILL; a[m & ~er] = BODY_LINE
    im.paste(Image.fromarray(a))
    d = ImageDraw.Draw(im)
    if anim is not None:
        for y in range(172, 356, 8): d.rectangle([T((132, y)), T((138, y + 5))], fill=SPINE)
        paint_lungs(im, T, z, anim); d = ImageDraw.Draw(im)
        organs(d, T, z, anim)
    w = max(1, int(round(lw * z)))
    for path in (GUT_ESO, GUT_STOM, GUT_LOW):
        d.line([T(q) for q in path.pts], fill=GUT_COL, width=w, joint="curve")
    if anim is not None: organs_front(d, T, z, anim)
    return T

def gum_dot(d, x, y, z):
    s = 0.85 + 0.05 * (z - 1)
    x, y = int(round(x)), int(round(y))
    w, h = 9 * s, 7 * s
    d.ellipse([x - w - 5, y - h - 5, x + w + 5, y + h + 5], outline=mix(G['gum1'], P['bg'], 0.45))
    d.ellipse([x - w - 3, y - h - 3, x + w + 3, y + h + 3], outline=G['gum3'])
    blob(d, x, y, 0.0, 0.0, s)

# opening timeline (hook-local seconds)
T_DROP, T_SWALLOW, T_DIVE, T_CUT, T_SETTLE = 0.75, 1.0, 1.0, 2.05, 0.35
GUM_START = (180, 112)
DIVE_ZMAX = 10.0

def gum_world(lt):
    if lt <= 0: return GUM_START
    if lt < T_DROP:
        u = lt / T_DROP
        return lerp(GUM_START[0], MOUTH[0], u), lerp(GUM_START[1], MOUTH[1], u) - 16 * math.sin(math.pi * u)
    if lt < T_SWALLOW:
        return GUT_ESO.at(GUT_ESO.L * 0.35 * ease((lt - T_DROP) / (T_SWALLOW - T_DROP)))
    return GUT_ESO.at(GUT_ESO.L * (0.35 + 0.15 * min(1.0, (lt - T_SWALLOW) / (T_CUT - T_SWALLOW))))

def dive_cam(lt):
    if lt <= T_DIVE: return 1.0, BODY_C, 0.0
    u = min(1.0, (lt - T_DIVE) / (T_CUT - T_DIVE))
    gx, gy = gum_world(lt)
    f = ease(u * 1.4)
    return 1.0 + (DIVE_ZMAX - 1.0) * u ** 3, (lerp(BODY_C[0], gx, f), lerp(BODY_C[1], gy, f)), u

def sc_body(im, d, lt, z, c, streak=0.0, gum_min_y=None, anim=0.0):
    """silhouette frame: lt = hook-local time for the gum, (z, c) camera, anim = organ/float clock"""
    T = body_draw(im, z, c, anim=anim)
    d = ImageDraw.Draw(im)
    if streak > 0:  # radial speed lines for the dive
        for i in range(28):
            a = i * 2.399
            r = (20 + (i * 37) % 90 + lt * 420) % 240 + 24
            ln = 4 + 26 * streak
            x0, y0 = LW / 2 + math.cos(a) * r, LH / 2 + math.sin(a) * r * 1.4
            x1, y1 = LW / 2 + math.cos(a) * (r + ln), LH / 2 + math.sin(a) * (r + ln) * 1.4
            d.line([x0, y0, x1, y1], fill=mix(P['bg'], P['white'], 0.25 + 0.5 * streak))
    if T_DROP - 0.05 < lt < T_SWALLOW + 0.25:  # gulp ripple at the mouth
        k = (lt - T_DROP + 0.05) / 0.3
        mx, my = T(MOUTH); r = (2 + k * 7) * z
        d.ellipse([mx - r, my - r * 0.6, mx + r, my + r * 0.6], outline=mix(G['gum2'], BODY_FILL, min(1, k)))
    if 0 < lt < T_DROP + 0.2:  # sparkle trail while it drops in
        k1 = math.floor(lt / 0.08)
        for k in range(max(0, k1 - 6), k1 + 1):
            te = k * 0.08; age = lt - te
            if age < 0 or age > 0.5 or te > T_DROP: continue
            px, py = T(gum_world(te))
            col = [P['white'], G['gum3'], G['gum2']][k % 3]
            sparkle(d, px + math.sin(k * 2.7) * 4, py - 12, age < 0.2, mix(col, P['bg'], age / 0.5))
    gx, gy = T(gum_world(lt))
    if gum_min_y is not None: gy = max(gy, gum_min_y)  # loop zoom: keep the gum below the title
    gum_dot(d, gx, gy, z)
    return gx, gy

def title(D, u):
    """approved hook caption; '7 years stuck?' line is bigger and pops on the beat"""
    pop = (u % 0.75) < 0.12
    caption(D, "Swallowed gum?", 1.0, y=196, sz=CAP_SZ, hl=HL)
    caption(D, "7 years stuck?", 1.0, y=282 - (4 if pop else 0), sz=88 if pop else 80, hl=HL)

# mini-map ("you are here"), drawn in low-res at the top-left under the HUD
MINI_Z, MINI_WH, MINI_XY, MINI_C = 0.22, (32, 64), (6, 39), (135, 250)
def make_mini():
    im = Image.new("RGB", MINI_WH, P['ink'])
    body_draw(im, MINI_Z, MINI_C, (MINI_WH[0] / 2, MINI_WH[1] / 2), grid=False, lw=1.0)
    return im
MINI = make_mini()
MINI_GUT = np.argwhere((np.array(MINI) == np.array(GUT_COL, np.uint8)).all(axis=2))  # (y, x) gut-line pixels

def mini_pos(name, lt):
    if name == "stomach":
        if lt < 1.6: return GUT_ESO.at(GUT_ESO.L * lerp(0.6, 1.0, ease((lt - 0.3) / 1.3)))
        return STOM_C
    if name == "acid": return STOM_C
    if name == "twist": return GUT_LOW.at(GUT_LOW.L - 2)   # rectum, on the way out
    if name == "pylorus":   # stomach -> pylorus -> duodenum
        if lt < 1.6: return (lerp(STOM_C[0], 138, ease((lt - 0.3) / 1.3)), lerp(STOM_C[1], 264, ease((lt - 0.3) / 1.3)))
        return GUT_LOW.at(lerp(0.0, S_DUO_END, ease((lt - 1.6) / 1.4)))
    if name == "intestine":   # HOUR 6: in the small-intestine coils
        return GUT_LOW.at(lerp(S_DUO_END, S_CAECUM - 6, lt / 7.0 * 0.85))
    # skip: end of coils -> caecum -> ascending -> transverse (DAY 1) -> descending -> sigmoid/rectum (DAY 2)
    keys = [(0.0, S_CAECUM - 10), (0.6, S_CAECUM), (1.3, S_HEPATIC), (2.0, S_SPLENIC), (2.6, S_SIGMOID), (3.8, GUT_LOW.L - 2)]
    for (t0, s0), (t1, s1) in zip(keys, keys[1:]):
        if lt <= t1: return GUT_LOW.at(lerp(s0, s1, max(0.0, (lt - t0) / (t1 - t0))))
    return GUT_LOW.at(GUT_LOW.L - 2)

def draw_mini(im, name, lt):
    d = ImageDraw.Draw(im)
    x0, y0 = MINI_XY
    d.rectangle([x0 - 2, y0 - 2, x0 + MINI_WH[0] + 1, y0 + MINI_WH[1] + 1], fill=P['ink'], outline=BODY_LINE)
    im.paste(MINI, MINI_XY)
    wx, wy = mini_pos(name, lt)
    mx = (wx - MINI_C[0]) * MINI_Z + MINI_WH[0] / 2; my = (wy - MINI_C[1]) * MINI_Z + MINI_WH[1] / 2
    if name != "acid" and not (name == "stomach" and lt >= 1.6) and not (name == "pylorus" and lt < 1.6):  # in the tubes: snap
        j = np.argmin((MINI_GUT[:, 1] - mx) ** 2 + (MINI_GUT[:, 0] - my) ** 2)
        my, mx = MINI_GUT[j]
    px, py = int(round(mx)) + x0, int(round(my)) + y0
    if name == "twist":   # gum leaves the frame ~1.8 s in: blink fast, then the body is empty
        if lt >= T_EXIT: return
        on = int(lt * 3) % 2 == 0 if lt < T_EXIT - 0.6 else int(lt * 10) % 2 == 0
        if on: d.rectangle([px - 1, py - 1, px + 1, py + 1], fill=G['gum2']); d.point((px, py), P['white'])
        elif lt < T_EXIT - 0.6: d.rectangle([px - 1, py - 1, px + 1, py + 1], fill=G['gum0'])
        return
    if int(lt * 3) % 2 == 0:
        d.rectangle([px - 1, py - 1, px + 1, py + 1], fill=G['gum2']); d.point((px, py), P['white'])
    else:
        d.rectangle([px - 1, py - 1, px + 1, py + 1], fill=G['gum0'])

# ================= STOMACH (inside) =================
ST_C, ST_RX, ST_RY = (132, 272), 90, 92
ESO_ST = [(100, 92), (98, 130), (104, 168), (114, 204)]
ST_IN = smooth_path(ESO_ST + [(126, 240), (132, 264)])
ST_REST = (132, 264)
LIQ_Y = 258

def make_stomach():
    im = grid_bg(); d = ImageDraw.Draw(im)
    ep = densify(smooth_path(ESO_ST).pts, 1.0)
    tube(d, ep, 38, G['eso0'], G['eso1'])
    tube(d, ep, 30, G['eso1'], G['eso2'])
    yy, xx = np.mgrid[0:LH, 0:LW].astype(float)
    dx = (xx - ST_C[0]) / ST_RX; dy = (yy - ST_C[1]) / ST_RY
    th = np.arctan2(dy, dx)
    r = np.hypot(dx, dy) / (1 + 0.05 * np.sin(3 * th + 1) + 0.03 * np.sin(5 * th + 2))
    outer, mid, rug = r < 1.12, r < 1.07, r < 1.0
    lum = r < 0.93 + 0.035 * np.sin(24 * th)
    a = np.array(im)
    a[outer] = P['mus0']; a[mid] = P['mus1']
    a[mid & ~rug & (r > 1.035) & (th > -2.7) & (th < -1.3)] = P['mus2']
    a[rug] = P['mus2']
    a[rug & ~lum & (np.sin(24 * th) > 0.55)] = P['mus3']
    a[lum] = G['lumen']
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    tube(d, ep[:int(len(ep) * 0.92)], 22, G['eso2'], G['lumen'])
    a = np.array(im)
    liq = lum & (yy > LIQ_Y + 2 * np.sin(xx / 9))
    a[liq] = G['liq']
    a[:92] = np.array(GRID)[:92]
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    cut_cap(d, 82, 120, 91)
    return im, lum
ST_BG, ST_LUM = make_stomach()

ACID = []
for i in range(80):
    rf = 0.18 + (i * 0.618) % 0.72
    ACID.append((rf, (i * 2.399) % 6.283, 0.55 + (i % 5) * 0.12, i % 4 == 0))

def stomach_blob(lt):
    if lt < 0.3: return None
    u = (lt - 0.3) / 1.3
    if u < 1:
        x, y = ST_IN.at(ST_IN.L * eio(u))
        return x, y, -0.5 * (1 - ease((u - 0.6) / 0.4))
    b = lt - 1.6
    return ST_REST[0] + math.sin(b * 1.3) * 2, ST_REST[1] + math.sin(b * 2.0) * 2, 0.0

ST_LIVER = [(0, 166), (26, 156), (58, 160), (80, 172), (84, 188), (74, 206), (56, 226), (34, 246), (12, 262), (0, 266)]
_lm = Image.new("1", (LW, LH)); ImageDraw.Draw(_lm).polygon(ST_LIVER, fill=1); _lm = np.array(_lm)
ST_LIVER_DOTS = [(x + (y // 10 % 2) * 5, y) for y in range(166, 262, 10) for x in range(2, 84, 10) if _lm[y, min(LW - 1, x + (y // 10 % 2) * 5)] and _lm[y + 1, min(LW - 1, x + (y // 10 % 2) * 5 + 1)]]
PEEL_T0, PEEL_DT, PEEL_LIFE = 3.0, 0.06, 1.7

PYL_RING = (55, 342)
DUO_PTS = densify(smooth_path([(48, 350), (30, 380), (24, 420), (34, 460), (60, 490), (100, 505), (140, 500)], 8).pts, 1.0)
JEJ_PTS = densify(smooth_path([(140, 500), (180, 510), (210, 540), (226, 600), (226, 660)], 8).pts, 1.0)
CANAL_PTS = densify([(82, 312), (48, 350)], 1.0)

def draw_outlet(d, op=0.0):
    """pyloric canal + sphincter ring, duodenum C-curve, start of the small intestine (world coords)"""
    tube(d, CANAL_PTS, 30, P['mus0'], P['mus1']); tube(d, CANAL_PTS, 13, P['mus2'], G['lumen'])
    tube(d, DUO_PTS, 34, P['mus0'], P['mus1']); tube(d, DUO_PTS, 26, P['mus1'], P['mus2']); tube(d, DUO_PTS, 20, P['mus2'], G['lumen'])
    tube(d, JEJ_PTS, 34, G['si0'], G['si1']); tube(d, JEJ_PTS, 26, G['si1'], G['si2']); tube(d, JEJ_PTS, 20, G['si2'], G['lumen'])
    rx, ry = 11 + 4 * op, 7 + 3 * op
    cx, cy = PYL_RING
    d.ellipse([cx - rx - 3, cy - ry - 3, cx + rx + 3, cy + ry + 3], outline=P['mus0'], width=3)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=P['mus3'], width=3)

def sc_stomach(lt, im, d, gum=True, op=0.0):
    im.paste(ST_BG)
    draw_outlet(d, op)
    # liquid surface shimmer
    for x in range(40, 226, 3):
        y = int(LIQ_Y + 2 * math.sin(x / 9) + math.sin(lt * 3 + x * 0.3))
        if 0 <= y < LH and ST_LUM[y, x]: d.point((x, y), G['acid0'])
    spin = 0.6 + 0.6 * ease((lt - 0.5) / 2.0)
    for rf, a0, w, hi in ACID:
        a = a0 + lt * w * spin * (1.6 - rf)
        x = int(ST_C[0] + math.cos(a) * rf * ST_RX * 0.9)
        y = int(ST_C[1] + 14 + math.sin(a) * rf * ST_RY * 0.62)
        if not (0 <= y < LH and 0 <= x < LW and ST_LUM[y, x]): continue
        if hi: d.rectangle([x, y, x + 1, y + 1], fill=G['acid1']); d.point((x, y), G['acid2'])
        else: d.point((x, y), G['acid1'] if y > LIQ_Y else G['acid0'])
    d.polygon(ST_LIVER, fill=hx('#4a2a20'), outline=hx('#6a3c2a'))   # liver (viewer's left) in front of the upper-left edge
    for xx, yy in ST_LIVER_DOTS: d.rectangle([xx, yy, xx + 1, yy + 1], fill=hx('#5c3426'))
    if not gum: return None
    st = stomach_blob(lt)
    if st is None: return None
    bx, by, sq = st
    s = 1.5
    w, h = 9 * s, 7 * s
    # peeling pixels (flavour/sugar coming off), blob keeps its shape
    if lt > PEEL_T0:
        k1 = math.floor((lt - PEEL_T0) / PEEL_DT)
        for k in range(max(0, k1 - 30), k1 + 1):
            age = lt - PEEL_T0 - k * PEEL_DT
            if age < 0 or age > PEEL_LIFE: continue
            ang = k * 2.399
            ex, ey = bx + math.cos(ang) * w * 0.95, by + math.sin(ang) * h * 0.95
            px = ex + math.cos(ang) * age * 11 - math.sin(ang) * age * 9
            py = ey + math.sin(ang) * age * 11 + math.cos(ang) * age * 9
            col = mix([G['gum3'], P['white'], G['gum2']][k % 3], G['liq'], ease((age - 0.5) / (PEEL_LIFE - 0.5)))
            ix, iy = int(px), int(py)
            if age < 0.7:
                d.rectangle([ix - 1, iy - 1, ix + 3, iy + 3], fill=mix(P['ink'], G['liq'], age / 0.7))
                d.rectangle([ix, iy, ix + 2, iy + 2], fill=col)
            elif age < 1.2: d.rectangle([ix, iy, ix + 1, iy + 1], fill=col)
            else: d.point((ix, iy), col)
        sq += math.sin(lt * 5.0) * 0.08  # acid sloshing: subtle wobble, shape kept
    blob(d, bx, by, 0.0, sq, s)
    if lt > PEEL_T0:  # acid-contact flashes on the rim
        for j in range(3):
            ph = math.floor(lt * 4) * 3 + j
            if (ph * 7) % 3 == 0: continue
            ang = ph * 1.7
            fx, fy = bx + math.cos(ang) * (w + 2), by + math.sin(ang) * (h + 2)
            sparkle(d, fx, fy, True, G['acid2'])
    return bx, by


# ================= PYLORUS beat (10-13 s): stomach squeezes, gum pushed through the pylorus into the duodenum =================
PAN = 150                                 # camera pans down this far (world canvas is LH + PAN tall)
ST_END = 7.0                              # stomach-local time at the end of the acid scene
_g0 = stomach_blob(ST_END)
PYL_GUM = smooth_path([(_g0[0], _g0[1]), (112, 286), (88, 308), (72, 322), (60, 336), (48, 350), (30, 380), (24, 420),
                       (34, 460), (60, 490), (100, 505), (140, 500), (180, 510), (210, 540), (226, 600)], 8)
def _ps(pt):
    pts = PYL_GUM.pts; i = min(range(len(pts)), key=lambda k: math.dist(pts[k], pt))
    return sum(PYL_GUM.seg[:i])
S_CANAL, S_RING_OUT, S_JEJ = _ps((72, 322)), _ps((48, 350)), _ps((180, 510))
PYL_WAVE_AX = ((186, 236), (70, 322))

def pyl_s(lt):
    if lt < 0.3: return 0.0
    if lt < 1.1: return S_CANAL * eio((lt - 0.3) / 0.8)
    if lt < 1.6: return lerp(S_CANAL, S_RING_OUT, (lt - 1.1) / 0.5)
    if lt < 3.0: return lerp(S_RING_OUT, S_JEJ, eio((lt - 1.6) / 1.4))
    return S_JEJ + 60 * (lt - 3.0)

def pyl_dy(lt): return int(round(PAN * eio((lt - 0.8) / 1.8)))

def _pinch(d, u, depth):
    (x0, y0), (x1, y1) = PYL_WAVE_AX
    L = math.hypot(x1 - x0, y1 - y0); dx, dy = (x1 - x0) / L, (y1 - y0) / L; nx, ny = -dy, dx
    ax, ay = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    for sg in (1, -1):
        t = 0
        while t < 140:
            x, y = int(ax + sg * nx * t), int(ay + sg * ny * t)
            if not (0 <= y < LH and 0 <= x < LW and ST_LUM[y, x]): break
            t += 1
        wx, wy = ax + sg * nx * (t + 3), ay + sg * ny * (t + 3)
        pts = [(wx + dx * v - sg * nx * depth * math.cos(v / 14 * math.pi / 2) ** 2, wy + dy * v - sg * ny * depth * math.cos(v / 14 * math.pi / 2) ** 2)
               for v in range(-14, 15, 2)]
        d.polygon(pts, fill=P['mus1']); d.line(pts, fill=P['mus3'], width=2)

def sc_pylorus(lt, im, d):
    W_ = Image.new("RGB", (LW, LH + PAN), P['bg']); dw = ImageDraw.Draw(W_)
    op = ease((lt - 0.9) / 0.25) * (1 - ease((lt - 1.6) / 0.3))     # sphincter opens for the gum
    sc_stomach(ST_END + lt, W_, dw, gum=False, op=op)
    for t0, dur in ((-0.2, 1.4), (0.6, 1.2)):        # two peristaltic squeeze waves toward the pylorus
        u = (lt - t0) / dur
        if 0 < u < 1: _pinch(dw, u, 18 * math.sin(math.pi * u))
    cx, cy = PYL_RING
    sg = pyl_s(lt)
    bx, by = PYL_GUM.at(sg)
    for k in range(10):                               # chyme riding along with the gum
        sk = sg - 10 - 8 * k
        if sk < 4: continue
        x, y = PYL_GUM.at(sk)
        j = math.sin(k * 2.3 + lt * 3) * 4
        dw.rectangle([x + j - 1, y - j * 0.5 - 1, x + j + 1, y - j * 0.5 + 1], fill=[hx('#c8a040'), hx('#a88430'), G['food1']][k % 3])
    if sg > S_CANAL - 4:                              # tube stretches around the gum
        seg_pts = DUO_PTS if sg > S_RING_OUT else CANAL_PTS
        i0 = min(range(len(seg_pts)), key=lambda k: math.dist(seg_pts[k], (bx, by)))
        seg = seg_pts[max(0, i0 - 8):i0 + 9]
        if sg > S_RING_OUT and sg < S_JEJ - 6:
            tube(dw, seg, 40, P['mus0'], P['mus1']); tube(dw, seg, 30, P['mus2'], G['lumen'])
    sq = 0.0 if sg < S_CANAL - 4 else (-0.75 if sg < S_RING_OUT else -0.45)
    blob(dw, bx, by, 0.0, sq, 1.5)
    dy = pyl_dy(lt)
    im.paste(W_.crop((0, dy, LW, dy + LH)), (0, 0))
    return bx, by - dy, cx, cy - dy, dy

# ================= SMALL INTESTINE -> COLON (inside, camera rides along) =================
I_CY, BX0, RS, RPER, VSCR = 240, 118, 60.0, 1.5, 40.0
OH, IH, SQA, BS = 100, 50, 26.0, 2.0
C2_TOP = 408  # top of the next (background) coil loop  # outer/inner half-heights, squeeze, blob scale
FOOD_LBL = 0
FOODS = [(62, I_CY + 36, 0.0, 2)]
_fr = random.Random(21)
while len(FOODS) < 30:
    x0, y0 = _fr.uniform(-10, 285), I_CY + _fr.uniform(-36, 36)
    if abs(x0 - BX0) < 30 and abs(y0 - I_CY) < 22: continue
    if any(abs(x0 - a) < 9 and abs(y0 - b) < 9 for a, b, _, _ in FOODS): continue
    FOODS.append((x0, y0, _fr.uniform(-1.5, 1.5), _fr.choice((1, 2, 2, 3))))

def rings(vt):
    out = []
    jmin = math.floor((vt - 380 / RS) / RPER) - 1; jmax = math.ceil(vt / RPER) + 1
    for j in range(jmin, jmax + 1):
        xr = -40 + (vt - j * RPER) * RS
        if -60 < xr < 340: out.append(xr)
    return out

def push(x, rs):
    return sum(10 * math.exp(-((xr - (x - 22)) / 16) ** 2) for xr in rs)

def int_state(vt):
    rs = rings(vt)
    bx = BX0 + push(BX0, rs)
    by = I_CY + math.sin(vt * 2) * 2
    return rs, bx, by

def walls(x, rs, bx, scroll, k):
    sq = 0.0
    for xr in rs:
        amp = SQA * (1 - 0.8 * math.exp(-((xr - bx) / 22) ** 2))
        sq += amp * math.exp(-((x - xr) / 17) ** 2)
    hs = k * 6 * abs(math.sin((x + scroll) * math.pi / 44)); wd = k * 6
    vil = 4 if (int(x + scroll) % 6 < 2 and k < 0.6) else 0
    ot = I_CY - OH - wd - hs + sq * 0.5; it = I_CY - IH - wd * 0.6 - hs * 0.6 + sq + vil
    ib = I_CY + IH + wd * 0.6 + hs * 0.6 - sq - vil; ob = I_CY + OH + wd + hs - sq * 0.5
    return ot, it, ib, ob, vil

def sc_gut(vt, im, d, k=0.0, ff=0.0, lt=0.0):
    im.paste(GRID)
    scroll = VSCR * vt
    # fast-forward streaks behind the tube
    if ff > 0:
        for i in range(16):
            y = [96, 102, 108, 114, 120, 126, 132, 99, 105, 111, 117, 123, 350, 356, 362, 353][i]
            x = (i * 97 - lt * 650) % 340 - 40
            d.line([x, y, x + 18 + (i * 7) % 26, y], fill=mix(P['bg'], P['dim'], ff * 0.7))
    rs, bx, by = int_state(vt)
    c0 = mix(G['si0'], G['co0'], k); c1 = mix(G['si1'], G['co1'], k)
    c2 = mix(G['si2'], G['co2'], k); c3 = mix(G['si3'], G['co3'], k)
    # next loop of the coil, dimmed, running the other way (no text, no claim)
    dm = lambda c: mix(c, P['bg'], 0.5)
    for x in range(LW):
        u = x - scroll
        hs = k * 6 * abs(math.sin(u * math.pi / 44))
        ot = C2_TOP - hs + 3 * math.sin(u / 23)
        it = ot + 24 + (3 if (int(u) % 6 < 2 and k < 0.6) else 0)
        d.line([x, ot, x, LH], fill=dm(c0))
        d.line([x, ot + 2, x, LH], fill=dm(c1))
        if int(u) % 9 == 0: d.line([x, ot + 4, x, it - 5], fill=dm(c0))
        d.line([x, it - 3, x, LH], fill=dm(c2))
        d.line([x, it, x, LH], fill=mix(G['lumen'], P['bg'], 0.3))
    for i in range(9):
        fx = (i * 37 - scroll) % 290 - 10
        food(d, fx, C2_TOP + 44 + (i * 13) % 50, k * 0.8, 1 + i % 2)
    edges = []
    for x in range(LW):
        ot, it, ib, ob, vil = walls(x, rs, bx, scroll, k)
        edges.append((it, ib))
        d.line([x, ot, x, ob], fill=c0)
        d.line([x, ot + 2, x, ob - 2], fill=c1)
        if int(x + scroll) % 9 == 0:
            d.line([x, ot + 4, x, it - 5], fill=c0); d.line([x, ib + 5, x, ob - 4], fill=c0)
        d.line([x, it - 3, x, ib + 3], fill=c2)
        if vil: d.point((x, it - 1), c3); d.point((x, ib + 1), c3)
        d.line([x, it, x, ib], fill=G['lumen'])
    for i, (x0, yo, kind, ci) in enumerate(BACT):  # bacteria: a few in the small intestine, many once it is colon
        if i >= 5 + int(21 * k): continue
        x = (x0 + 6 * math.sin(vt * 0.9 + i) + (i % 3 - 1) * 2 * vt) % 290 - 10
        if x > 236 and I_CY + yo > 225: continue
        it, ib = edges[int(max(0, min(LW - 1, x)))]
        y = max(it + 4, min(ib - 4, I_CY + yo + 3 * math.sin(vt * 1.7 + i * 2)))
        microbe(d, x, y, kind, tint_brown(BACT_COLS[ci], k * 0.7), vt * 1.5 + i)
    foods = []
    for i, (x0, y0, dr, r) in enumerate(FOODS):
        xb = (x0 + 15 + dr * vt) % 300 - 15
        x = xb + push(xb, rs)
        y = y0 + math.sin(vt * 3 + i) * 2
        xi = int(max(0, min(LW - 1, x)))
        it, ib = edges[xi]
        y = max(it + r + 3, min(ib - r - 3, y))
        food(d, x, y, k * 0.8, r); foods.append((x, y, r))
    p = push(BX0, rs) / 10
    blob(d, bx, by, k, 0.35 * p, BS)
    return bx, by, foods

def skip_vt(lt):
    """virtual time: intestine sim keeps running, fast-forwarded"""
    u = min(lt, 1.0)
    return 7.0 + lt + 6.5 * ((u ** 3 - u ** 4 / 2) + max(0.0, lt - 1.0))

# ================= TWIST (outside again) =================
def make_twist_bg():
    im = grid_bg(); d = ImageDraw.Draw(im)
    for y in range(0, LH):
        h = abs(math.sin(y * math.pi / 34))
        ro, ri = 24 + 9 * h, 15 + 7 * h
        d.line([135 - ro, y, 135 + ro, y], fill=G['co0'])
        d.line([135 - ro + 2, y, 135 + ro - 2, y], fill=G['co1'])
        d.line([135 - ri - 3, y, 135 + ri + 3, y], fill=G['co2'])
        d.line([135 - ri, y, 135 + ri, y], fill=G['lumen'])
        if h < 0.12: d.line([135 - ro + 2, y, 135 - ri - 4, y], fill=G['co0']); d.line([135 + ri + 4, y, 135 + ro - 2, y], fill=G['co0'])
    return dither_fade(im)
TWIST_BG = make_twist_bg()

def text_mask(s, sz):
    f = font(sz)
    t = Image.new("L", (int(f.getlength(s)) + 8, sz * 2)); dd = ImageDraw.Draw(t); dd.fontmode = "1"
    dd.text((4, 0), s, font=f, fill=255)
    return np.array(t.crop(t.getbbox())) > 0
YRS = text_mask("7 YEARS", 32)
YRS_X, YRS_Y = 135 - YRS.shape[1] // 2, 166 - YRS.shape[0] // 2
YRS_CELLS = []
_rr = random.Random(7)
for cy in range(0, YRS.shape[0], 2):
    for cx in range(0, YRS.shape[1], 2):
        if YRS[cy:cy + 2, cx:cx + 2].any():
            X, Y = YRS_X + cx, YRS_Y + cy
            YRS_CELLS.append((X, Y, (X - 135) * 1.3 + _rr.uniform(-25, 25), -_rr.uniform(30, 90) + (Y - 166) * 2))
T_SHOW, T_CRACK, T_BREAK, T_INSET = 0.45, 1.5, 1.8, 2.45
CRACK = [(52, 160), (78, 170), (96, 157), (120, 176), (142, 158), (166, 174), (190, 160), (218, 171)]
INSET = (40, 252, 228, 390)
CLUMP = [(118, 334), (132, 330), (146, 336), (160, 332)]

T_OUT = 1.7    # gum is fully off the bottom edge -> OUT OF BODY stamp
T_EXIT = 1.8   # twist-local time the gum is fully out of frame (twist_blob_y > LH + 12)
def twist_blob_y(lt):
    u = max(0.0, lt - 0.2) / 1.6
    return 212 + 320 * u * u

def sc_twist(lt, im, d):
    im.paste(TWIST_BG)
    for i in range(12):  # bacteria drifting down the colon lumen
        y = (i * 41 + lt * 18) % 400 + 92
        x = 135 + 9 * math.sin(i * 2.3 + lt * 0.8)
        microbe(d, x, y, i % 3, tint_brown(BACT_COLS[i % 4], 0.35), lt * 1.3 + i)
    by = twist_blob_y(lt)
    if by < LH + 20:
        sp = max(0.0, by - 212) / 320
        for i in range(4):  # motion streaks above the gum as it speeds out of frame
            yy = by - 16 - i * 7 - sp * 10
            if sp > 0.08 and yy > 192:
                d.line([128 + i * 4, yy, 128 + i * 4, yy - 3 - sp * 14], fill=mix(G['lumen'], G['brn3'], 0.7 - i * 0.12))
        blob(d, 135, by, 1.0, -0.4, 1.6)
    # big "7 YEARS"
    if T_SHOW <= lt < T_BREAK:
        col = P['white'] if lt < T_SHOW + 0.07 else P['amber']
        jx = 0
        m = YRS
        dil = m.copy()
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)):
            dil |= np.roll(np.roll(m, dy, 0), dx, 1)
        a = np.array(im)
        pad = np.zeros((LH, LW), bool); pm = np.zeros((LH, LW), bool)
        h, w = m.shape
        pad[YRS_Y:YRS_Y + h, YRS_X + jx:YRS_X + jx + w] = dil
        pm[YRS_Y:YRS_Y + h, YRS_X + jx:YRS_X + jx + w] = m
        a[YRS_Y - 6:YRS_Y + h + 6, YRS_X - 7:YRS_X + w + 7] = P['dim']
        a[YRS_Y - 5:YRS_Y + h + 5, YRS_X - 6:YRS_X + w + 6] = P['ink']
        a[pad] = P['ink']; a[pm] = col
        im.paste(Image.fromarray(a))
        if lt >= T_CRACK:
            n = len(CRACK) - 1
            grow = min(1.0, (lt - T_CRACK) / 0.12) * n
            pts = list(CRACK[:int(grow) + 1])
            if int(grow) < n:
                (x0, y0), (x1, y1) = CRACK[int(grow)], CRACK[int(grow) + 1]
                f = grow - int(grow); pts.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f))
            if len(pts) > 1:
                d.line(pts, fill=P['ink'], width=4, joint="curve")
                d.line(pts, fill=P['white'], width=1)
    elif T_BREAK <= lt < T_BREAK + 1.9:
        a_ = lt - T_BREAK
        fade = ease((a_ - 0.9) / 1.0)
        for X, Y, vx, vy in YRS_CELLS:  # pixels tumble down the tube after the gum
            x = X + vx * 0.25 * a_ + (135 - X) * 0.75 * ease(a_ / 0.9)
            y = Y + vy * 0.3 * a_ + 0.5 * 420 * a_ * a_
            if y > LH: continue
            sz = 1 if a_ < 1.0 else 0
            d.rectangle([x - 1, y - 1, x + sz + 1, y + sz + 1], fill=mix(P['ink'], G['lumen'], fade))
            d.rectangle([x, y, x + sz, y + sz], fill=mix(P['amber'], G['lumen'], fade))
    # inset: rare blockage
    if lt >= T_INSET:
        x0, y0, x1, y1 = INSET
        p = eio((lt - T_INSET) / 0.25)
        cy, hh = (y0 + y1) / 2, (y1 - y0) / 2 * p
        d.rectangle([x0, cy - hh, x1, cy + hh], fill=P['ink'], outline=P['red'], width=2)
        if p >= 1:
            ty = 334
            tube(d, densify([(48, ty), (220, ty)], 1.0), 14, P['wall0'], P['wall1'])
            tube(d, densify([(48, ty), (220, ty)], 1.0), 7, P['wall1'], G['lumen'])
            d.ellipse([104, ty - 17, 174, ty + 17], fill=P['wall0'])
            d.ellipse([106, ty - 15, 172, ty + 15], fill=P['wall1'])
            d.ellipse([109, ty - 12, 169, ty + 12], fill=G['lumen'])
            for i, (cx, cy2) in enumerate(CLUMP):
                blob(d, cx, cy2, 0.45, 0.2, 0.75)
            if int(lt * 3) % 2 == 0:
                for (x, y, sx, sy) in ((100, ty - 20, 1, 1), (178, ty - 20, -1, 1), (100, ty + 20, 1, -1), (178, ty + 20, -1, -1)):
                    d.line([x, y, x + sx * 6, y], fill=P['red']); d.line([x, y, x, y + sy * 6], fill=P['red'])
    return by

# ================= BACKDROP: depth layers behind every scene =================
C = lambda h: np.array(hx(h), np.uint8)
TWO_PI_X = 2 * np.pi * XX / LW                               # x-periodic terms -> seamless horizontal roll

def _paint(a, mask, col): a[mask] = col

def _particles(a, pts, col):
    for x, y in pts:
        x, y = int(x) % LW, int(y)
        if 0 <= y < LH: a[y, x] = col

def bd_body(tau):
    a = np.empty((LH, LW, 3), np.uint8); a[:] = P['bg']
    g = np.clip(1 - np.hypot((XX - 135) / 150, (YY - 255) / 215), 0, 1)
    _paint(a, BAY < g * 1.5, C('#0f1a22'))
    _paint(a, BAY < (g - 0.4) * 2.0, C('#11212b'))
    img = Image.fromarray(a); d = ImageDraw.Draw(img)
    rr = random.Random(5)
    for i in range(16):  # slow bokeh drift (up), dithered discs
        x0, y0, r = rr.uniform(0, LW), rr.uniform(0, 520), rr.choice((1, 2, 2, 3, 4))
        x = x0 + math.sin(tau * 0.4 + i) * 4; y = (y0 - tau * 5) % 520 - 20
        col = mix(P['bg'], hx('#2a4a58'), 0.55 if r > 1 else 0.9)
        if r == 1: d.point((x, y), col)
        else:
            d.ellipse([x - r, y - r, x + r, y + r], fill=mix(P['bg'], col, 0.6))
            d.point((x - r // 2, y - r // 2), col)
    return np.array(img)

def _tissue_field():
    n = (0.5 + 0.22 * np.sin(TWO_PI_X * 2 + YY / 41 + 1.3) + 0.18 * np.sin(TWO_PI_X * 3 - YY / 29)
         + 0.16 * np.sin(YY / 57 + 2.2 * np.sin(TWO_PI_X)) + 0.08 * np.sin(TWO_PI_X * 7 + YY / 13))
    return n
TISSUE = _tissue_field()

def bd_tissue(tau, rugae=False, bubbles=False):
    a = np.empty((LH, LW, 3), np.uint8); a[:] = P['bg']
    n = np.roll(TISSUE, int(tau * 3) % LW, axis=1)            # slow far-layer drift
    _paint(a, BAY < (n - 0.5) * 2.4, C('#190f16'))
    _paint(a, BAY < (n - 0.72) * 3.0, C('#21121b'))
    if rugae:
        fold = np.abs(np.sin((YY + 7 * np.sin(TWO_PI_X * 2 + YY / 30) + tau * 2) / 6.5)) > 0.93
        _paint(a, fold & (BAY < 0.5) & (YY > 100), C('#21111a'))
    img = Image.fromarray(a); d = ImageDraw.Draw(img)
    rr = random.Random(9)
    for i in range(22):  # tiny drifting specks
        x0, y0 = rr.uniform(0, LW), rr.uniform(0, LH)
        d.point(((x0 + tau * 3) % LW, (y0 + math.sin(tau * 0.5 + i) * 6) % LH), hx('#3a2230'))
    if bubbles:
        for i in range(14):  # faint rising bubbles in the far layer
            x0, y0, r = rr.uniform(10, LW - 10), rr.uniform(0, 520), rr.choice((1, 2, 2, 3))
            y = (y0 - tau * 14) % 520 - 20; x = x0 + math.sin(tau * 1.3 + i) * 3
            d.ellipse([x - r, y - r, x + r, y + r], outline=hx('#283019'))
    return np.array(img)

def _gut_far():
    im = Image.new("RGB", (LW * 3, LH), P['bg']); d = ImageDraw.Draw(im)
    rr = random.Random(13)
    for cx, cy, rx, ry in [(40, 60, 46, 30), (170, 96, 60, 34), (120, 410, 70, 38), (235, 380, 40, 26), (20, 330, 30, 22)]:
        for o in (0, LW, 2 * LW):  # coil rings, tiled so the roll is seamless
            d.ellipse([cx + o - rx, cy - ry, cx + o + rx, cy + ry], outline=(255, 0, 0), width=7)
    for o in (0, LW, 2 * LW):
        for x in range(0, LW, 7):  # villi silhouettes: two fringes, fingers pointing at the tube
            h = 10 + (x * 7) % 9
            d.rounded_rectangle([o + x, 96, o + x + 4, 96 + h], 2, fill=(0, 255, 0))
            d.rounded_rectangle([o + x + 3, 372 - h, o + x + 7, 372], 2, fill=(0, 255, 0))
    a = np.array(im)[:, LW:2 * LW]
    return a[:, :, 0] > 0, a[:, :, 1] > 0
GUT_RING, GUT_VILLI = _gut_far()

def bd_gut(scroll, k):
    a = np.empty((LH, LW, 3), np.uint8); a[:] = P['bg']
    sh = -int(scroll * 0.3) % LW                              # parallax: far layer at 30% of tube speed
    ring = np.roll(GUT_RING, sh, axis=1); vil = np.roll(GUT_VILLI, sh, axis=1)
    _paint(a, ring & (BAY < 0.75), np.array(mix(hx('#22131b'), hx('#21170f'), k), np.uint8))
    _paint(a, vil & (BAY < 0.6), np.array(mix(hx('#26151e'), hx('#251a11'), k), np.uint8))
    return a

def bd_colon(tau):
    a = np.empty((LH, LW, 3), np.uint8); a[:] = P['bg']
    yy = YY - tau * 4 + 4 * np.sin(TWO_PI_X * 2)
    fold = np.abs(np.sin(yy * np.pi / 34)) < 0.22                 # haustral folds
    band = (np.abs(XX - 40) < 3) | (np.abs(XX - 230) < 3)        # taenia bands
    _paint(a, fold & (BAY < 0.55), C('#1b130e'))
    _paint(a, band & (BAY < 0.5), C('#20160f'))
    tex = np.abs(np.sin(yy / 3 + XX / 9)) > 0.97
    _paint(a, tex & (BAY < 0.4), C('#18110c'))
    return a

# ================= ANATOMY: packed tissue + neighbouring organs behind every inside scene =================
BACT_COLS = [hx('#4f7a5c'), hx('#6a6898'), hx('#8a7c48'), hx('#7a5a7a')]
_br = random.Random(17)
BACT = [(_br.uniform(0, 290), _br.uniform(-40, 40), _br.choice((0, 0, 1, 2)), _br.randrange(4)) for _ in range(26)]
RBC_DIM = hx('#8a2c3a')

def tint_brown(c, k):
    if k <= 0: return c
    l = sum(c) / 3
    return mix(c, (min(255, int(l * 1.25)), int(l * 0.9), int(l * 0.6)), min(1.0, k))

def microbe(d, x, y, kind, col, ph):
    x, y = int(round(x)), int(round(y))
    if kind == 0:  # rod
        a = ph * 0.7
        dx, dy = round(math.cos(a) * 2), round(math.sin(a) * 1.5)
        d.line([x - dx, y - dy, x + dx, y + dy], fill=P['ink'], width=4)
        d.line([x - dx, y - dy, x + dx, y + dy], fill=col, width=2)
    elif kind == 1:  # pair of cocci
        for ox in (-2, 2):
            d.rectangle([x + ox - 2, y - 2, x + ox + 1, y + 1], fill=P['ink'])
            d.rectangle([x + ox - 1, y - 1, x + ox, y], fill=col)
    else:  # round with a little tail
        d.rectangle([x - 2, y - 2, x + 2, y + 2], fill=P['ink'])
        d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=col)
        d.point((x + 3, y + (1 if int(ph * 3) % 2 else 0)), col)

def rbc_dim(d, x, y, col=RBC_DIM):
    x, y = int(round(x)), int(round(y))
    d.ellipse([x - 2, y - 1, x + 2, y + 1], fill=col)
    d.point((x, y), mix(col, P['ink'], 0.4))

def molecule(d, x, y, rot, col, bond):
    at = [(x + math.cos(rot + k * 2.1) * 4, y + math.sin(rot + k * 2.1) * 4) for k in range(3)]
    for ax, ay in at: d.line([x, y, ax, ay], fill=bond)
    for ax, ay in at + [(x, y)]: d.rectangle([int(ax) - 1, int(ay) - 1, int(ax) + 1, int(ay) + 1], fill=col)

def vessel_path(d, pts, w, tau, speed, n, tint=0.0):
    pth = Path(densify(pts, 1.0))
    tube(d, pth.pts, w, tint_brown(hx('#5c1e2c'), tint), tint_brown(hx('#2a0c14'), tint))
    for i in range(n):
        x, y = pth.at((i * pth.L / n + tau * speed) % pth.L)
        rbc_dim(d, x, y, tint_brown(RBC_DIM, tint))

def _mosaic(n=190, seed=3):
    rr = np.random.default_rng(seed)
    pts = np.column_stack([rr.uniform(0, LW, n), rr.uniform(0, LH, n)])
    tiles = np.vstack([pts + [dx, dy] for dx in (-LW, 0, LW) for dy in (-LH, 0, LH)])
    lab = np.zeros((LH, LW), int); edge = np.zeros((LH, LW), bool)
    for y0 in range(0, LH, 12):
        ys, xs = YY[y0:y0 + 12].astype(float), XX[y0:y0 + 12].astype(float)
        dd = (xs[..., None] - tiles[:, 0]) ** 2 + (ys[..., None] - tiles[:, 1]) ** 2
        idx = np.argpartition(dd, 1, axis=-1)[..., :2]
        d2 = np.take_along_axis(dd, idx, -1)
        o = np.argsort(d2, -1); idx = np.take_along_axis(idx, o, -1); d2 = np.sort(d2, -1)
        lab[y0:y0 + 12] = idx[..., 0] % n
        edge[y0:y0 + 12] = (np.sqrt(d2[..., 1]) - np.sqrt(d2[..., 0])) < 1.3
    return lab, edge
MOS_LAB, MOS_EDGE = _mosaic()
MOS_WARM = ([hx('#1f1419'), hx('#23161c'), hx('#1b1217')], hx('#33202a'))
MOS_BROWN = ([hx('#1f1610'), hx('#231912'), hx('#1b130e')], hx('#33251a'))
MOS_TUBE = ([hx('#1c1420'), hx('#201724'), hx('#19121c')], hx('#30203a'))


def mosaic(pal, dx=0, dy=0, k=0.0, pal2=None):
    fills, edge = pal
    if pal2 is not None:
        fills = [mix(a, b, k) for a, b in zip(fills, pal2[0])]; edge = mix(edge, pal2[1], k)
    lab = np.roll(np.roll(MOS_LAB, dy, 0), dx, 1); ed = np.roll(np.roll(MOS_EDGE, dy, 0), dx, 1)
    a = np.array(fills, np.uint8)[lab % 3]
    a[ed] = edge
    return a

def zone_dim(a):
    bg = np.array(P['bg'], float)
    return (bg + (a.astype(float) - bg) * ZDIM[:, :, None]).astype(np.uint8)

def bd_tube(tau):
    """oesophagus: windpipe, blood vessel, nerves, ribs drifting past (camera rides down with the gum)"""
    sc = tau * 25
    img = Image.fromarray(mosaic(MOS_TUBE, dy=-int(sc) % LH)); d = ImageDraw.Draw(img)
    for j in range(6):
        y = (j * 90 - sc) % 540 - 30
        for sg in (1, -1):
            pts = [(135 + sg * 140, y), (135 + sg * 110, y + 6), (135 + sg * 78, y + 16)]
            d.line(pts, fill=hx('#383e52'), width=9); d.line([(x, y_ - 3) for x, y_ in pts], fill=hx('#4a5268'), width=2)
    vessel_path(d, [(60, -10), (58, 240), (62, 490)], 10, tau, 50, 12)
    d.rectangle([184, 0, 206, LH], fill=hx('#5c1e2c')); d.rectangle([188, 0, 202, LH], fill=hx('#2a0c14'))
    for i in range(14):
        rbc_dim(d, 195 + (i % 3 - 1) * 3, (i * 36 + tau * 60 - sc) % 504 - 12)
    for nx in (38, 224):
        pts = [(nx + 3 * math.sin((y + sc) / 14), y) for y in range(0, LH + 4, 4)]
        d.line(pts, fill=hx('#6a6234'))
        for gy in range(-int(sc) % 70, LH, 70): d.rectangle([nx - 1, gy - 1, nx + 2, gy + 2], fill=hx('#7a7040'))
    return zone_dim(np.array(img))

ST_ARC = [(ST_C[0] + math.cos(t) * ST_RX * 1.22, ST_C[1] + math.sin(t) * ST_RY * 1.2) for t in np.linspace(0.45, 2.7, 40)]
ST_MOLS = [(18, 132, 0), (68, 170, 1), (202, 168, 0), (16, 388, 1), (246, 112, 1), (22, 224, 0), (246, 410, 0), (110, 400, 1)]

def bd_stomach(tau, acid=False, oy=0):
    """stomach: diaphragm dome, liver lobe, spleen, gastric vessel with branches, floating acid/enzyme molecules"""
    mo = mosaic(MOS_WARM)
    img = Image.fromarray(np.concatenate([mo, mo[:PAN]])); d = ImageDraw.Draw(img)
    for x in range(-5, LW + 5):                                                                   # transverse colon below
        u = x + tau * 4
        top = 384 + 3 * abs(math.sin(u * math.pi / 30)); d.line([x, top, x, 412], fill=hx('#4a3020'))
        d.line([x, top + 2, x, 410], fill=hx('#5e3e28'))
        if int(u) % 30 == 0: d.line([x, top + 2, x, 410], fill=hx('#40281a'))
        d.line([x, 394, x, 402], fill=hx('#2a1a12'))
    d.ellipse([219, 146, 267, 214], fill=hx('#4a2244'), outline=hx('#62305a'), width=2)          # spleen
    d.arc([226, 160, 256, 200], 100, 220, fill=hx('#5a2a50'))
    for x in range(LW):                                                                          # diaphragm dome
        yc = 118 + 57 * ((x - 135) / 135) ** 2
        d.line([x, yc - 6, x, yc + 6], fill=hx('#4a2230'))
        if x % 5 == 0: d.line([x, yc - 4, x, yc + 4], fill=hx('#3a1a26'))
        d.point((x, yc - 6), hx('#5e2c3c'))
    vessel_path(d, ST_ARC, 7, tau, 22, 16)                                                       # gastric vessel
    for t in np.linspace(0.6, 2.55, 7):
        x0, y0 = ST_C[0] + math.cos(t) * ST_RX * 1.22, ST_C[1] + math.sin(t) * ST_RY * 1.2
        d.line([x0, y0, x0 - math.cos(t) * 14, y0 - math.sin(t) * 14], fill=hx('#5c1e2c'), width=3)
    for i, (mx, my, kind) in enumerate(ST_MOLS):
        col, bond = ((hx('#6a8424'), hx('#4a5c1c')) if kind == 0 else (hx('#4a6a90'), hx('#33496a')))
        molecule(d, mx + math.sin(tau * 0.7 + i) * 3, my + math.cos(tau * 0.6 + i * 2) * 3, tau * 0.8 + i, col, bond)
    if acid:
        rr = random.Random(9)
        for i in range(14):
            x0, y0, r = rr.uniform(10, 260), rr.uniform(0, 520), rr.choice((1, 2, 2, 3))
            y = (y0 - tau * 14) % 520 - 20; x = x0 + math.sin(tau * 1.3 + i) * 3
            d.ellipse([x - r, y - r, x + r, y + r], outline=hx('#4a5a22'))
    return zone_dim(np.array(img)[oy:oy + LH])

def bd_gut(scroll, k, tau):
    """intestine: neighbouring loop above, mesentery fan + arcade vessel with cells below, bacteria around"""
    T_ = lambda c: tint_brown(c, k)
    img = Image.fromarray(mosaic(MOS_WARM, dx=-int(scroll * 0.3) % LW, k=k, pal2=MOS_BROWN)); d = ImageDraw.Draw(img)
    for x in range(LW):                                                       # loop above (parallax 0.6)
        u = x + scroll * 0.6
        top = 98 + 2 * math.sin(u / 19); bot = 134 + 2 * math.sin(u / 23)
        d.line([x, top, x, bot], fill=T_(hx('#4e2430')))
        d.line([x, top + 2, x, bot - 2], fill=T_(hx('#6a3442')))
        if int(u) % 8 == 0: d.line([x, top + 3, x, top + 8], fill=T_(hx('#4e2430'))); d.line([x, bot - 8, x, bot - 3], fill=T_(hx('#4e2430')))
        d.line([x, top + 10, x, bot - 10], fill=T_(hx('#2a141c')))
    for i in range(2 + int(5 * k)):
        x = (i * 43 + tau * 9 - scroll * 0.6) % 290 - 10
        microbe(d, x, 116 + 3 * math.sin(tau * 2 + i), i % 3, T_(BACT_COLS[i % 4]), tau + i)
    for j in range(5):                                                        # mesentery fans (move with the tube)
        bx = (j * 90 - scroll) % 450 - 45
        for dx in (-36, -12, 12, 36):
            pts = [(bx, 470), (bx + dx * 0.5, 410), (bx + dx * 0.85, 372), (bx + dx, 336)]
            d.line(pts, fill=T_(hx('#5c1e2c')), width=3); d.line(pts, fill=T_(hx('#3a1018')))
        d.polygon([(bx, 470), (bx - 36, 372), (bx + 36, 372)], outline=T_(hx('#3a2430')))
    arc_pts = [(x, 372 + 3 * math.sin((x + scroll) / 15)) for x in range(-10, LW + 12, 4)]   # arcade vessel
    vessel_path(d, arc_pts, 6, tau, 30, 12, k)
    for i in range(1 + int(5 * k)):
        microbe(d, (i * 53 + tau * 7) % 290 - 10, 352 + (i * 7) % 12, i % 3, T_(BACT_COLS[(i + 1) % 4]), tau + i)
    return zone_dim(np.array(img))

LOOP_R = smooth_path([(206, 96), (226, 150), (198, 210), (226, 270), (200, 330), (222, 400), (206, 470)])
def bd_colon(tau):
    """colon: blood vessel with branches, neighbouring intestine loop, bacteria around"""
    img = Image.fromarray(mosaic(MOS_BROWN, dy=-int(tau * 6) % LH)); d = ImageDraw.Draw(img)
    vessel_path(d, [(64, 92), (60, 200), (66, 320), (62, 480)], 9, tau, 40, 14, 0.25)
    for y in (140, 200, 260, 320, 380):
        d.line([64, y, 104, y + 6], fill=hx('#5c1e2c'), width=3)
    lp = densify(LOOP_R.pts, 1.0)
    tube(d, lp, 24, hx('#4a2630'), hx('#5a303a')); tube(d, lp, 10, hx('#5a303a'), hx('#24121a'))
    for i in range(6):
        x, y = LOOP_R.at((i * LOOP_R.L / 6 + tau * 10) % LOOP_R.L)
        microbe(d, x, y, i % 3, BACT_COLS[i % 4], tau + i)
    for i in range(8):
        microbe(d, 18 + (i * 29) % 30 + 8 * math.sin(tau * 0.6 + i), (i * 57 + tau * 8) % 380 + 100, i % 3, tint_brown(BACT_COLS[i % 4], 0.3), tau + i)
    return zone_dim(np.array(img))


# ================= compositor =================
LOOP_Z0, LOOP_ZD, LOOP_C0 = 3.2, 1.6, (150, 336)
def loop_cam(lt):
    u = lt / LOOP_ZD
    if u >= 1.0: return 1.0, BODY_C
    e = 1 - (1 - max(0.0, u)) ** 3  # already moving when the wipe reveals it
    return lerp(LOOP_Z0, 1.0, e), (lerp(LOOP_C0[0], BODY_C[0], e), lerp(LOOP_C0[1], BODY_C[1], e))

def draw_lo(name, lt):
    im = Image.new("RGB", (LW, LH)); d = ImageDraw.Draw(im); d.fontmode = "1"
    if name == "hook":
        if lt < T_CUT:
            z, c, u = dive_cam(lt)
            info = ("body",) + sc_body(im, d, lt, z, c, streak=u, anim=lt)
        else:
            info = ("tube",) + sc_hook(lt - T_CUT, im, d)
    elif name == "stomach": info = sc_stomach(lt, im, d)
    elif name == "acid": info = sc_stomach(lt + 3.0, im, d)
    elif name == "pylorus": info = sc_pylorus(lt, im, d)
    elif name == "intestine": info = sc_gut(lt, im, d)
    elif name == "skip":
        info = sc_gut(skip_vt(lt), im, d, k=ease((lt - 0.3) / 2.8), ff=ease(lt / 0.6) * (1 - ease((lt - 2.2) / 1.0)), lt=lt)
    elif name == "twist": info = sc_twist(lt, im, d)
    else:
        z, c = loop_cam(lt)
        tau_l = round((lt - (SCN[-1][2] - SCN[-1][1] - 1 / FPS)) * FPS) / FPS   # == 0 on the last frame
        info = ("body",) + sc_body(im, d, 0.0, z, c, gum_min_y=GUM_START[1], anim=tau_l)
    # depth layers (loop drift time lands on the t=0 state on the last frame)
    outside = (name == "hook" and info[0] == "body") or name == "loop"
    if name == "hook": back = bd_body(lt) if info[0] == "body" else bd_tube(lt)
    elif name == "stomach": back = bd_stomach(3.0 + lt)
    elif name == "acid": back = bd_stomach(6.0 + lt, acid=True)
    elif name == "pylorus": back = bd_stomach(10.0 + lt, acid=True, oy=info[4])
    elif name == "intestine": back = bd_gut(VSCR * lt, 0.0, 13.0 + lt)
    elif name == "skip": back = bd_gut(VSCR * skip_vt(lt), ease((lt - 0.3) / 2.8), 20.0 + lt * 3)
    elif name == "twist": back = bd_colon(lt)
    else: back = bd_body(tau_l)
    im = compose(im, back, grid=outside)
    if name in ("stomach", "acid", "pylorus", "intestine", "skip", "twist"): draw_mini(im, name, lt)
    return im, info

def cap_alpha(name, lt):
    if name in WIPE_IN or name == "hook": return 1.0
    return ease(lt / 0.25)

def render_scene(i, lt):
    name = SCN[i][0]
    im, info = draw_lo(name, lt)
    big = None
    if name == "hook" and info[0] == "tube":
        st = (lt - T_CUT) / T_SETTLE
        if st < 1:  # tube view settles from a punch-in, continuing the dive
            z = lerp(1.5, 1.0, 1 - (1 - st) ** 2)
            bx, by = info[1], info[2]
            bw, bh = LW / z, LH / z
            l = max(0, min(LW - bw, bx - bw / 2)); t = max(0, min(LH - bh, by - bh / 2))
            big = im.resize((W, H), Image.NEAREST, box=(l, t, l + bw, t + bh))
    if big is None: big = im.resize((W, H), Image.NEAREST)
    D = ImageDraw.Draw(big); D.fontmode = "1"
    a = cap_alpha(name, lt)
    if name == "hook":
        if info[0] == "tube" and lt >= T_CUT + T_SETTLE:
            bx, by = info[1], info[2]
            label(D, bx + 11, by - 3, "GUM", int(bx * SC + 170), int(by * SC - 30), G['gum2'], 48)
        title(D, round(lt * FPS) / FPS)
        if lt >= T_CUT:
            n = int((lt - T_CUT) * FPS + 1e-6)
            fl = {0: 1.0, 1: 1.0, 2: 0.75, 3: 0.5, 4: 0.25}.get(n, 0.0)
            if fl > 0: big = Image.blend(big, Image.new("RGB", big.size, (255, 255, 255)), fl)
    elif name in ("stomach", "acid"):
        slt = lt + (3.0 if name == "acid" else 0.0)
        label(D, 40, 300, "STOMACH", 200, 488, P['mus3'], LAB_SZ)
        if info and slt > 1.7:
            bx, by = info
            if name == "stomach": label(D, bx + 11, by - 9, "GUM BASE", 780, 600, G['gum2'], LAB_SZ)
            else: tag(big, D, bx, by + 13, "gum base: not digested", 540, 1580, G['gum2'])
        if name == "acid": hud_line(D, "HOUR 1")
        caption(D, CAP[name], a, sz=CAP_SZ, hl=HL)
    elif name == "pylorus":
        hud_line(D, "HOUR 1")
        if lt > 0.5:
            _, _, rx_, ry_, _ = info
            label(D, rx_ + 14, ry_ - 4, "PYLORUS", int(rx_ * SC + 330), int(ry_ * SC + 30), P['mus3'], LAB_SZ)
        caption(D, CAP[name], a, sz=CAP_SZ, hl=HL)
    elif name == "intestine":
        bx, by, foods = info
        hud_line(D, "HOUR 6")
        label(D, 60, I_CY - OH + 12, "SMALL INTESTINE", 360, 500, G['si3'], LAB_SZ)
        fx, fy, fr = foods[FOOD_LBL]
        tag(big, D, fx, fy + fr + 2, "FOOD (same path)", 330, 1438, G['food2'])
        caption(D, CAP[name], a, sz=CAP_SZ, hl=HL)
    elif name == "skip":
        steps = [(0.0, "HOUR 6"), (1.3, "DAY 1"), (2.6, "DAY 2")]
        s, t0 = [(s, t0) for t0, s in steps if lt >= t0][-1]
        hud_line(D, s, P['amber'] if 0 < lt - t0 < 0.25 and t0 > 0 else P['white'])
        caption(D, CAP[name], a, sz=CAP_SZ, hl=HL)
    elif name == "twist":
        hud_line(D, "DAY 2")   # continues the skip's DAY 2 (no flash)
        if lt >= T_OUT:
            f = font(48); tx = "OUT OF BODY"; w = f.getlength(tx); top = f.getbbox(tx)[1]
            x0, y0 = W / 2 - w / 2 - 24, 436
            edge = P['white'] if lt < T_OUT + 0.1 else P['green']
            D.rectangle([x0, y0, x0 + w + 48, y0 + 72], fill=P['ink'], outline=edge, width=6)
            D.text((x0 + 24, y0 + 21 - top), tx, font=f, fill=P['green'])
        if lt >= T_INSET + 0.25:
            cx = sum(c[0] for c in CLUMP) / len(CLUMP)
            label(D, cx, 318, "RARE: large amounts", 540, 1062, P['red'], LAB_SZ)
        caption(D, CAP[name], a, sz=CAP_SZ, hl=HL)
    else:  # loop: title pulse phase lands on the t=0 state on the last frame
        b_ = SCN[i][2] - SCN[i][1]
        title(D, round((lt - (b_ - 1 / FPS)) * FPS) / FPS)
    return big

def which(t):
    for i, (n, a, b) in enumerate(SCN):
        if a <= t < b: return i
    return len(SCN) - 1

def frame(t):
    i = which(t)
    name, a, b = SCN[i]
    lt = t - a
    big = render_scene(i, lt)
    if name in WIPE_IN and lt < WIPE:
        pn, pa, pb = SCN[i - 1]
        prev = render_scene(i - 1, pb - pa + lt)
        yl = int(eio(lt / WIPE) * LH) * SC
        if yl >= H - 40: return big  # finished: no leftover line on the bottom rows
        prev.paste(big.crop((0, 0, W, yl)), (0, 0))
        D = ImageDraw.Draw(prev)
        D.rectangle([0, yl - 4, W, yl + 3], fill=P['white'])
        D.rectangle([0, yl + 4, W, yl + 7], fill=P['wat2'])
        big = prev
    return big

# timing hooks for the audio script
def thump_times():
    """intestine-scene times when a squeeze ring pushes the gum"""
    out = []
    for j in range(0, 8):
        vt = j * RPER + (BX0 - 22 + 40) / RS
        if 0.4 < vt < 7.0: out.append(vt)
    return out
