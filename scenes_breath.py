"""Holding your breath -- scenes, timeline, overlays, frame(t).
Structure follows scenes_gum.py. Shared helpers come from lib.py; the gum body constants, backdrop, compose, tag and
hud_line helpers are imported from scenes_gum.py (read-only reuse, nothing there is changed).
Anatomy follows out/breath/anatomy_brief.md (front view: person's left = viewer's right)."""
from lib import *
import scenes_gum as SG
from scenes_gum import (BODY_C, HEAD, NECK, BODY_FILL, BODY_LINE, SPINE, LUNG, LUNG_L, RIB, LIV, LIV_L, HEART, HEART_H,
                        SPLEEN, DIAPH, TRACH, LUNG_R, LIVER_PTS, HEART_PTS, GUT_STOM, floaters, bd_body, compose, tag,
                        hud_line, vessel_path, rbc_dim, BAYER4, YY, XX, _scaled, CAP_SZ, LAB_SZ,
                        MINI_Z, MINI_WH, MINI_XY, MINI_C, MOS_WARM, MOS_TUBE)
from kit import BAYF, FADE_M, cam, cam_inv, erode, fade_top, pmask, put_inset   # moved to kit.py

TOTAL = 30.0
SCN = [("hook", 0.0, 3.0), ("alveolus", 3.0, 8.0), ("acid", 8.0, 13.0), ("sensor", 13.0, 18.0), ("rhythm", 18.0, 22.0),
       ("twitch", 22.0, 26.0), ("gasp", 26.0, 28.5), ("loop", 28.5, 30.0)]
WIPE_IN = {"acid", "sensor", "twitch", "loop"}   # rhythm = continuous zoom/cutaway, gasp = same view as twitch
WIPE = 0.5
SM = 40                                         # small label size (multiple of 8 -> whole Silkscreen pixels)
BIG = 48                                        # key labels
INSIDE = ("alveolus", "acid", "sensor", "rhythm", "twitch", "gasp")

B = {k: hx(v) for k, v in dict(
    o2='#e6fbff', o2r='#4f97aa', co2='#c9cdd6', hp='#ffb020', hco3='#c8b0f0', cl='#6fc878', h2o='#a8dcff',
    rbcB='#d8323c', rbcE='#b02834', rbcD='#8a1e2e',
    alv='#10222c', alvh='#173240', rim='#e0b0b0', sep='#4a3040', sepD='#2a1c26',
    brw='#7a5a64', brm='#a07080', blum='#0c1820',
    glow='#ffd070', glowh='#ff9a30',
    mid='#9a7a86', pons='#a8868f', med='#b08c98', medL='#c8a4b0', stemL='#6a5260', olive='#987480',
    cbl='#3a2230', cblL='#4c2c3e', cbr='#3a2a34', cbrL='#4a3642', cream='#e8d8a8', phren='#e8d68a',
    art='#c02a36', artO='#6a1620', artD='#6a2a34', fluid='#2e4c54', fluidH='#3c626c',
    cabody='#c8a070', ijv='#5a1e3a', tendon='#d8c0c8', dia2='#a85a7a', icost='#4a2a30', icost2='#7a3a48',
    green2='#c8ffd8').items()}

HL = {"breath": P['amber'], "oxygen": B['o2'], "dips…": P['amber'], "dips": P['amber'], "gone": B['o2'],
      "CO2": hx('#9fd8c8'), "acidic": B['hp'], "acid": B['hp'], "sensors": B['glow'], "never": P['green'],
      "Diaphragm": hx('#f0a0c0'), "left": B['o2']}
CAP = {"hook": "Hold your breath.\nOut of oxygen?", "alveolus": "Oxygen dips…\nbut isn't gone",
       "acid": "CO2 piles up.\nBlood turns acidic.", "sensor": "Brain sensors\nread the acid",
       "rhythm": "Your brain never\nstops the rhythm", "twitch": "Diaphragm twitches.\nNo air moves.",
       "gasp": "You gasp with\noxygen left", "loop": "Hold your breath.\nOut of oxygen?"}

# ================= small sprites =================
def dot(d, x, y, col, s=2, edge=None):
    x, y = int(round(x)), int(round(y))
    d.rectangle([x - 1, y - 1, x + s, y + s], fill=edge or P['ink'])
    d.rectangle([x, y, x + s - 1, y + s - 1], fill=col)

def o2dot(d, x, y): dot(d, x, y, B['o2'], 2, B['o2r'])
def co2dot(d, x, y): dot(d, x, y, B['co2'])
def hdot(d, x, y): dot(d, x, y, B['hp'])

def rbc_s(d, x, y, col):
    """small red cell (5x5), single file in a capillary"""
    x, y = int(round(x)), int(round(y))
    dk = mix(col, P['ink'], 0.35)
    d.rectangle([x - 2, y - 1, x + 2, y + 1], fill=col)
    d.line([x - 1, y - 2, x + 1, y - 2], fill=col); d.line([x - 1, y + 2, x + 1, y + 2], fill=dk)
    d.point((x, y), mix(col, (255, 255, 255), 0.25))

def rbc_big(d, x, y, w, col, tilt=0.0):
    """biconcave disc: thick bright rim, thin pale centre, lit upper-left, shadow lower-right"""
    ww, hh = w / 2, w * (1 - 0.55 * tilt) / 2
    W_ = (255, 255, 255)
    d.ellipse([x - ww - 1, y - hh - 1, x + ww + 1, y + hh + 1], fill=P['ink'])
    d.ellipse([x - ww, y - hh, x + ww, y + hh], fill=mix(col, P['ink'], 0.4))
    d.ellipse([x - ww + 1, y - hh + 1, x + ww - 1, y + hh - 1], fill=col)
    d.ellipse([x - ww * 0.5, y - hh * 0.5, x + ww * 0.5, y + hh * 0.5], fill=mix(col, W_, 0.2))
    d.ellipse([x - ww * 0.28, y - hh * 0.28, x + ww * 0.28, y + hh * 0.28], fill=mix(col, W_, 0.3))
    d.arc([x - ww + 1, y - hh + 1, x + ww - 1, y + hh - 1], 190, 260, fill=mix(col, W_, 0.45))
    d.arc([x - ww + 1, y - hh + 1, x + ww - 1, y + hh - 1], 10, 80, fill=mix(col, P['ink'], 0.3))




def inset_ring(d, cx, cy, r, p, border):
    rr = max(1, r * p)
    d.ellipse([cx - rr - 1, cy - rr - 1, cx + rr + 1, cy + rr + 1], fill=P['ink'], outline=border, width=2)


ZDIM_B = np.clip(0.3 + (YY - 90) / 25 * 0.7, 0.3, 1)
def zone_dim_b(a):
    bg = np.array(P['bg'], float)
    return (bg + (a.astype(float) - bg) * ZDIM_B[:, :, None]).astype(np.uint8)

def dim_layer(im, f):
    """dim everything that is not empty bg/grid toward bg (keeps the subject brighter)"""
    a = np.array(im)
    empty = (a == np.array(P['bg'], np.uint8)).all(2) | (a == np.array(P['grid'], np.uint8)).all(2)
    bg = np.array(P['bg'], float)
    a2 = (bg + (a.astype(float) - bg) * f).astype(np.uint8)
    a[~empty] = a2[~empty]
    return Image.fromarray(a)

# ================= BODY (beats 1, 6, 7, 8; mini-map) =================
_TO = [(145, 170), (165, 176), (193, 183), (202, 194), (200, 214), (197, 244), (194, 284), (197, 318), (201, 340),
       (197, 390), (191, 450), (187, 500)]
_TI = [(143, 500), (141, 430), (139, 372), (135, 356)]


def emask(size, box):
    m = Image.new("L", size); ImageDraw.Draw(m).ellipse(box, fill=255); return np.array(m) > 0

def ramp_of(base, k=1.0):
    """(outline, dark, base, light, highlight)"""
    return (mix(base, P['ink'], 0.45), mix(base, P['ink'], 0.22 * k), base, mix(base, (255, 255, 255), 0.12 * k),
            mix(base, (255, 255, 255), 0.3 * k))

def shade(a, m, ramp, v, outline=True, hi=True):
    """pixel-art ramp fill on a full-frame array: 3 dithered tones by v (0 dark .. 1 light), 1-px outline,
    highlight on the upper edge"""
    if not m.any(): return
    v = np.broadcast_to(v, m.shape)
    idx = np.clip(np.floor(v * 3 + BAYF - 0.5), 0, 2).astype(np.int8)
    cols = np.array([ramp[1], ramp[2], ramp[3]], np.uint8)
    a[m] = cols[idx[m]]
    if outline: a[m & ~erode(m)] = ramp[0]
    if hi:
        up = np.zeros_like(m); up[1:] = m[:-1]
        a[m & ~up] = ramp[4]

def vgrad(m, top=0.95, bot=0.2):
    ys = YY[m]
    if ys.size == 0: return 0.5
    y0, y1 = ys.min(), ys.max()
    return top + (bot - top) * (YY - y0) / max(1, y1 - y0)

def chest_x(b): return 2 * b + 9 * max(0.0, b - 1)      # chest outline swing (bold on the gasp, b>1)
def rib_x(b): return 3 * b + 9 * max(0.0, b - 1)        # rib envelope swing
def diaph_be(b): return b + 0.6 * max(0.0, b - 1)       # diaphragm drop (extra on the gasp)

def torso(b):
    """gum TORSO; chest (y 195-300) out 2 px per side and shoulders up 1 px at b=1"""
    cx = chest_x(b)
    to = [(x + (cx if 195 <= y <= 300 else 0), y - (b if 176 <= y <= 194 else 0)) for x, y in _TO]
    return to + _TI + [(270 - x, y) for x, y in reversed(_TI[:-1])] + [(270 - x, y) for x, y in reversed(to)]

DIAPH0 = [(78, 246), (90, 232), (112, 222), (127, 229), (136, 235), (147, 232), (162, 228), (180, 236), (194, 250)]   # central dip 3 px deeper than the brief so the two domes read
DIAPH_DY = [4, 9, 12, 10, 8, 10, 12, 9, 4]       # b=1: right apex 222->234, centre 232->240, left apex 228->240, ends +4
DIAPH_TW = [0, 2, 4, 4, 4, 4, 4, 2, 0]           # twitch: domes down 4 px
def diaph_curve(b, tw=0.0):
    be = diaph_be(b)
    return smooth_path([(x, y + dy * be + t * tw) for (x, y), dy, t in zip(DIAPH0, DIAPH_DY, DIAPH_TW)], 6).pts
def diaph_y(x, cur): return float(np.interp(x, [p[0] for p in cur], [p[1] for p in cur]))

LUNG_LT_B = [(152, 168), (164, 172), (176, 182), (185, 198), (186, 222), (189, 247), (176, 236), (162, 228),
             (156, 226), (151, 214), (146, 204), (141, 190), (141, 176), (146, 170)]   # gum shape, 3 px narrower at the bottom
def lung_tf(p, b, cx):
    return (cx + (p[0] - cx) * (1 + 0.03 * b + 0.06 * max(0.0, b - 1)), 168 + (p[1] - 168) * (1 + 0.16 * diaph_be(b)))
FISS_R = [((84, 207), (127, 207)), ((84, 207), (113, 226))]   # viewer's-left lung: horizontal + oblique (3 lobes)
FISS_L = [((188, 205), (163, 229))]                           # viewer's-right lung: oblique (2 lobes)
BR_TREE = {106: [[(118, 212), (112, 204), (104, 192), (98, 182)], [(110, 202), (108, 188)], [(104, 192), (93, 195)],
                 [(118, 212), (113, 218), (106, 222)], [(118, 212), (116, 222), (110, 233), (101, 240)],
                 [(114, 226), (97, 228)], [(112, 231), (119, 240)]],
           168: [[(154, 214), (160, 204), (166, 192), (172, 182)], [(162, 200), (177, 198)], [(166, 192), (160, 184)],
                 [(154, 214), (160, 224), (170, 234), (178, 240)], [(164, 228), (182, 226)], [(168, 232), (166, 242)]]}
LUNG_RAMP = (hx('#4a3858'), hx('#1e1928'), hx('#2a2236'), hx('#352b45'), hx('#5c4a76'))
def renv(y, b): return SG.rib_env(y) + rib_x(b)

def paint_lungs_b(im, T, z, b, cur, WX, WY):
    """lungs: shaded lobes, fissures, bronchial tree inside, spongy speckle, pleural highlight; clipped to ribs + diaphragm"""
    lw = max(1, int(round(z)))
    env = [(135 + renv(y, b) - 3, y) for y in range(176, 272, 2)] + [(135 - renv(y, b) + 3, y) for y in range(270, 175, -2)]
    em = pmask(im.size, [T(q) for q in env])
    am = pmask(im.size, [T(q) for q in cur] + [T((cur[-1][0], 120)), T((cur[0][0], 120))])
    a = np.array(im)
    q = max(1, round(z / 1.5))
    h = np.abs(np.modf(np.sin(np.floor(WX * q) * 12.9898 + np.floor(WY * q) * 78.233) * 43758.5453)[0])
    med = np.clip(1 - np.abs(WX - 135) / 60, 0, 1)
    for pts, cx, fis in ((LUNG_R, 106, FISS_R), (LUNG_LT_B, 168, FISS_L)):
        m = pmask(im.size, [T(lung_tf(p, b, cx)) for p in pts]) & em & am
        if not m.any(): continue
        shade(a, m, LUNG_RAMP, vgrad(m, 0.95, 0.25) + 0.25 * med - 0.1)
        inner = erode(m)
        a[inner & (h > 0.9)] = hx('#3c3150')                 # alveolar speckle
        a[inner & (h < 0.06)] = hx('#18131f')
        lm = Image.new("L", im.size); ld = ImageDraw.Draw(lm)
        for br in BR_TREE[cx]: ld.line([T(lung_tf(p, b, cx)) for p in br], fill=255, width=lw)
        a[(np.array(lm) > 0) & inner] = hx('#4a586c')         # bronchial tree
        fm = Image.new("L", im.size); fd = ImageDraw.Draw(fm)
        for p0, p1 in fis: fd.line([T(lung_tf(p0, b, cx)), T(lung_tf(p1, b, cx))], fill=255, width=lw + (1 if z >= 1.5 else 0))
        f_ = (np.array(fm) > 0) & m
        a[f_] = hx('#7a68a0')                                  # lobe fissures: light line, dark shadow side below
        f2 = np.zeros_like(f_); f2[1:] = f_[:-1]
        a[f2 & m & ~f_] = hx('#0c0910')
    im.paste(Image.fromarray(a))

def abdo_draw(im, T, z, b, tw):
    """stomach (viewer's right), spleen, liver lobes (viewer's left, across the midline) -- shaded"""
    lw = max(1, int(round(z)))
    sh = lambda pts, dy: [(x_, y_ + dy) for x_, y_ in pts]
    dl = 10 * diaph_be(b) + tw; ds = 8 * diaph_be(b) + tw
    a = np.array(im)
    ms = pmask(im.size, [T(q) for q in sh(GUT_STOM.pts, ds)])
    shade(a, ms, ramp_of(hx('#2e1c2e')), vgrad(ms, 0.95, 0.2))
    msp = emask(im.size, [T((186, 248 + ds)), T((196, 264 + ds))])
    shade(a, msp, ramp_of(SPLEEN), vgrad(msp))
    ml = pmask(im.size, [T(q) for q in sh(LIVER_PTS, dl)])
    shade(a, ml, ramp_of(LIV), vgrad(ml, 1.05, 0.1))
    im.paste(Image.fromarray(a)); d = ImageDraw.Draw(im)
    for row in ([(150, 262), (162, 258), (176, 262)], [(148, 270), (164, 268), (178, 271)], [(152, 277), (166, 276)]):
        d.line([T((x, y + ds)) for x, y in row], fill=hx('#1e121c'), width=lw)                       # stomach folds
    d.ellipse([T((161, 240 + ds)), T((171, 246 + ds))], fill=hx('#3a2c40'))                       # gas bubble in the fundus
    d.line([T((130, 232 + dl)), T((126, 246 + dl)), T((124, 258 + dl))], fill=hx('#241410'), width=lw)   # falciform line: right | left lobe
    d.ellipse([T((107, 259 + dl)), T((115, 265 + dl))], fill=hx('#2e2e1c'), outline=hx('#1e1e12'))     # gallbladder tip

def draw_diaph(d, T, z, cur, col, tcol, th=4, glow=0.0):
    """muscular rim with fibres running in toward the pale central tendon; two domes with lit crowns"""
    lw = max(1, int(round(z)))
    dark, light, hi = mix(col, P['ink'], 0.4), mix(col, (255, 255, 255), 0.22), mix(col, (255, 255, 255), 0.55)
    d.line([T((x, y + th + 0.7)) for x, y in cur], fill=mix(col, P['ink'], 0.7), width=lw)       # shadow under
    top = [T(q) for q in cur]
    d.polygon(top + [T((x, y + th)) for x, y in reversed(cur)], fill=col)
    for x, y in densify(cur, 2.6)[1:-1]:
        if 123 <= x <= 157: continue
        k = 1 if x < 136 else -1
        d.line([T((x, y + 0.6)), T((x + k * 1.0, y + th - 0.6))], fill=dark, width=1)
    seg = [q for q in cur if 124 <= q[0] <= 156]
    if len(seg) > 1:
        d.polygon([T(q) for q in seg] + [T((x, y + th)) for x, y in reversed(seg)], fill=tcol)
        d.line([T(q) for q in seg], fill=mix(tcol, (255, 255, 255), 0.4), width=1)
    d.line(top, fill=light, width=lw)
    for x0, x1 in ((98, 126), (150, 176)):
        d.line([T(q) for q in cur if x0 <= q[0] <= x1], fill=mix(light, hi, glow), width=lw + (1 if glow > 0.3 else 0))

def airway(d, T, z):
    """larynx (thyroid shield + cricoid), ringed trachea, main bronchi (drawn BEFORE the heart)"""
    lw = max(1, int(round(z)))
    w4 = max(2, int(round(4 * z)))
    d.line([T((134, 161)), T((134, 197))], fill=hx('#2e3a4a'), width=w4 + 2)
    d.line([T((134, 161)), T((134, 197))], fill=TRACH, width=w4)
    for y in np.arange(163, 196, 2.5): d.line([T((132.2, y)), T((135.8, y))], fill=hx('#6e82a0'), width=1)
    for pts, w in (([(134, 197), (126, 204), (118, 212)], 2.6), ([(134, 197), (146, 204), (154, 214)], 2.2)):
        ww = max(1, int(round(w * z)))
        d.line([T(q) for q in pts], fill=hx('#2e3a4a'), width=ww + 2)
        d.line([T(q) for q in pts], fill=TRACH, width=ww)
    d.polygon([T(q) for q in [(129.5, 151), (140.5, 151), (139, 158), (135, 161), (131, 158)]], fill=hx('#5e7088'), outline=hx('#8a9cb4'))
    d.line([T((133, 151)), T((135, 154)), T((137, 151))], fill=hx('#2e3a4a'), width=lw)
    d.line([T((131.5, 162.5)), T((136.5, 162.5))], fill=hx('#8a9cb4'), width=lw)

def rib_lines(b, jit=0.0):
    out = {}
    for sg in (1, -1):
        for i in range(8):
            y0 = 180 + 10 * i
            inner = 4 + max(0, i - 4) * 9
            out[(sg, i)] = [(135 + sg * inner, y0 + max(0, i - 4) * 4 + jit),
                            (135 + sg * renv(y0, b) * 0.5, y0 - 1 + max(0, i - 4) * 3 - 0.5 * b + jit),
                            (135 + sg * renv(y0 + 6, b), y0 + 6 - 1.5 * b + jit),
                            (135 + sg * renv(y0 + 16, b), y0 + 16 - 1.5 * b + jit)]
    return out

RIB_B, RIB_HI, RIB_SH, CART = hx('#46526a'), hx('#64718c'), hx('#262e3e'), hx('#56667c')
STERN = [[(130, 178), (140, 178), (139, 187), (131, 187)], [(131, 188), (139, 188), (139.5, 221), (130.5, 221)],
         [(132, 222), (138, 222), (135, 229)]]
def ribs_b(d, T, z, b, jit=0.0, ic=None):
    """intercostal strips, shaded ribs with costal cartilage, dim sternum (all BEFORE the heart)"""
    lw = max(1, int(round(z)))
    R = rib_lines(b, jit); ic = ic or B['icost']
    for sg in (1, -1):
        for i in range(7):
            r1, r2 = R[(sg, i)], R[(sg, i + 1)]
            p1, p2 = Path(r1), Path(r2)
            for f in (np.arange(0.3, 0.97, 0.085) if z >= 1.5 else ()):    # fibre dashes only when zoomed in
                x1, y1 = p1.at(p1.L * f); _, y2 = p2.at(p2.L * f)
                d.line([T((x1, y1 + 1.5)), T((x1 - sg * 2.2, y2 - 1.5))], fill=ic, width=lw)
    for pts in STERN:
        d.polygon([T(q) for q in pts], fill=mix(RIB_B, BODY_FILL, 0.65), outline=mix(RIB_B, BODY_FILL, 0.25))
    for sg in (1, -1):
        cl = [T((135 + sg * 5, 178 - b)), T((135 + sg * 26, 176 - b)), T((135 + sg * 52, 184 - b))]
        d.line([(x, y + lw) for x, y in cl], fill=RIB_SH, width=lw); d.line(cl, fill=RIB_B, width=lw)
        for i in range(8):
            pts = R[(sg, i)]
            c1 = (lerp(pts[0][0], pts[1][0], 0.55), lerp(pts[0][1], pts[1][1], 0.55))
            d.line([T(pts[0]), T(c1)], fill=CART, width=lw)                   # costal cartilage
            bone = [T(c1)] + [T(q) for q in pts[1:]]
            d.line([(x, y + lw) for x, y in bone], fill=RIB_SH, width=lw)
            d.line(bone, fill=RIB_B, width=lw)
            if z >= 1.5: d.line([(x, y - 0.5 * lw) for x, y in bone], fill=RIB_HI, width=1)

# heart (front view): RA viewer's left, RV in front, LV + apex viewer's right; great vessels on top
H_RA = [(129, 212), (131, 203), (136, 202), (137, 212), (136, 224), (131, 220)]
H_RV = [(136, 202), (146, 201), (153, 203), (157, 210), (159, 222), (159, 230), (150, 229), (141, 227), (136, 224), (137, 212)]
H_LV = [(153, 203), (159, 203), (162, 210), (164, 218), (165, 226), (163, 231), (159, 230), (159, 222), (157, 210)]
H_LAU = [(154, 201), (159, 198), (163, 201), (161, 205), (157, 205)]
H_RAU = [(131, 203), (134, 200), (138, 202), (136, 206), (132, 206)]
H_IVG = [(153, 203), (156, 212), (158, 222), (159, 229)]
H_AVG = [(137, 203), (137, 214), (138, 226)]
AORTA = [(141, 206), (139, 196), (140, 189), (145, 185), (151, 186), (154, 191), (155, 198)]
AO_BR = [[(141.5, 187), (139, 177)], [(146, 185), (146, 176)], [(151, 186), (154, 178)]]
SVC = [(125, 184), (130, 184), (132, 204), (127, 204)]
PT = [(148, 205), (149, 198), (152, 193)]
PT_BR = [[(151, 194), (142, 195)], [(152, 194), (159, 196)]]

HEART_DX = 6
def heart_draw(im, T, z, b, tau):
    lw = max(1, int(round(z)))
    hb = 1 + 0.08 * max(0.0, math.sin(2 * math.pi * tau / 0.8)) ** 6
    H = lambda pts, dx=HEART_DX: [T((147 + dx + (x - 147) * 1.1 * hb, 215 + (y - 215) * 1.1 * hb + 3 * b)) for x, y in pts]
    d = ImageDraw.Draw(im)
    d.polygon(H(SVC, 0) [:2] + H(SVC[2:]), fill=hx('#4e1a2c'), outline=hx('#2e0e1a'))     # top stays right of the trachea                              # superior vena cava
    for br in AO_BR: d.line(H(br, 2), fill=hx('#7a1e2c'), width=max(1, int(round(2 * z))))
    ao = H(AORTA[:2]) + H(AORTA[2:], 2)
    d.line(ao, fill=hx('#5a141e'), width=max(2, int(round(5 * z))), joint='curve')             # aortic arch
    d.line(ao, fill=hx('#a02a38'), width=max(1, int(round(3.4 * z))), joint='curve')
    d.line([(x - 0.8 * z, y - 0.8 * z) for x, y in ao], fill=hx('#c85060'), width=1)
    a = np.array(im)
    for pts, base, dv in ((H_LV, hx('#561a28'), -0.1), (H_RV, hx('#68222f'), 0.05), (H_RA, hx('#702a3a'), 0.0),
                          (H_LAU, hx('#7a3040'), 0.1), (H_RAU, hx('#7a3040'), 0.1)):
        m = pmask(im.size, H(pts))
        shade(a, m, ramp_of(base), vgrad(m, 1.0, 0.25) + dv)
    im.paste(Image.fromarray(a)); d = ImageDraw.Draw(im)
    for g in (H_IVG, H_AVG):                                                                   # coronary vessels in the grooves
        if z >= 1.5: d.line(H(g), fill=hx('#8a6a3a'), width=max(1, int(round(1.6 * z))))
        d.line(H(g), fill=hx('#c03848'), width=1)
    pt = H(PT)                                                                                 # pulmonary trunk (in front)
    d.line(pt, fill=hx('#3e1222'), width=max(2, int(round(4.6 * z)))); d.line(pt, fill=hx('#7a2a44'), width=max(1, int(round(3.2 * z))))
    for br in PT_BR: d.line(H(br), fill=hx('#6a2440'), width=max(1, int(round(2 * z))))

def body_draw_b(im, z, c, b, tau, o=(LW / 2, LH / 2), tw=0.0, jit=0.0, dimf=None, floats=True):
    """faceless silhouette with the breathing chest. b: 0 rest .. 1 full (1.65 = gasp). tw: diaphragm twitch 0..1.2"""
    T = cam(z, c, o); WX, WY = cam_inv(z, c, o)
    w_, h_ = im.size; cx, cy = c; ox, oy = o
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w_, h_], fill=P['bg'])
    step = 10 * z
    x = ((math.ceil(((0 - ox) / z + cx) / 10) * 10) - cx) * z + ox
    while x < w_: d.line([int(x), 0, int(x), h_], fill=P['grid']); x += step
    y = ((math.ceil(((0 - oy) / z + cy) / 10) * 10) - cy) * z + oy
    while y < h_: d.line([0, int(y), w_, int(y)], fill=P['grid']); y += step
    if floats: floaters(d, T, z, tau)
    mask = Image.new("L", im.size); md = ImageDraw.Draw(mask)
    md.polygon([T(q) for q in torso(b)], fill=255)
    hx_, hy_, rx, ry = HEAD
    md.ellipse([T((hx_ - rx, hy_ - ry)), T((hx_ + rx, hy_ + ry))], fill=255)
    md.rectangle([T((NECK[0], NECK[1])), T((NECK[2], NECK[3]))], fill=255)
    m = np.array(mask) > 0
    pm = np.pad(m, 1, mode='edge')
    er = pm[1:-1, 1:-1] & pm[:-2, 1:-1] & pm[2:, 1:-1] & pm[1:-1, :-2] & pm[1:-1, 2:]
    a = np.array(im); a[m] = BODY_FILL; a[m & ~er] = BODY_LINE
    im.paste(Image.fromarray(a))
    d = ImageDraw.Draw(im)
    for yy in range(172, 356, 8):
        d.rectangle([T((132, yy)), T((138, yy + 5))], fill=SPINE)
        d.line([T((132, yy)), T((138, yy))], fill=hx('#2e3a52'), width=1)
    cur = diaph_curve(b, tw)
    paint_lungs_b(im, T, z, b, cur, WX, WY)
    abdo_draw(im, T, z, b, tw)
    d = ImageDraw.Draw(im)
    contracting = tw > 0.3
    dcol = B['dia2'] if contracting else DIAPH
    draw_diaph(d, T, z, cur, dcol, mix(B['tendon'], DIAPH, 0.45))
    ribs_b(d, T, z, b, jit, B['icost2'] if contracting else B['icost'])
    airway(d, T, z)                       # trachea + bronchi, then the heart ON TOP (carina behind the top of the heart)
    heart_draw(im, T, z, b, tau)
    if dimf is not None:
        im.paste(dim_layer(im, dimf)); d = ImageDraw.Draw(im)
        draw_diaph(d, T, z, cur, B['dia2'] if contracting else hx('#8a5470'), B['tendon'], glow=min(1.0, tw))
    return T, cur

# opening timeline (hook-local seconds)
T_IN0, T_IN1, T_Z0, T_Z1, T_FLASH = 0.3, 1.3, 1.7, 2.3, 2.5
def hook_b(lt): return eio((lt - T_IN0) / (T_IN1 - T_IN0)) if lt > T_IN0 else 0.0

def dive_cam(lt):
    if lt <= T_Z0: return 1.0, BODY_C, 0.0
    if lt <= T_Z1:
        u = eio((lt - T_Z0) / (T_Z1 - T_Z0)); return lerp(1.0, 2.2, u), (135, lerp(240, 212, u)), 0.0
    u = (lt - T_Z1) / (T_FLASH - T_Z1)
    return 2.2 + 4.8 * u * u, (lerp(135, 104, ease(u)), lerp(212, 214, u)), u

def sc_body(im, lt, z, c, b, tau, streak=0.0):
    T, _ = body_draw_b(im, z, c, b, tau)
    d = ImageDraw.Draw(im)
    if streak > 0:  # radial speed lines for the dive
        for i in range(28):
            a = i * 2.399
            r = (20 + (i * 37) % 90 + lt * 420) % 240 + 24
            ln = 4 + 26 * streak
            x0, y0 = LW / 2 + math.cos(a) * r, LH / 2 + math.sin(a) * r * 1.4
            x1, y1 = LW / 2 + math.cos(a) * (r + ln), LH / 2 + math.sin(a) * (r + ln) * 1.4
            d.line([x0, y0, x1, y1], fill=mix(P['bg'], P['white'], 0.25 + 0.5 * streak))
    return T

# ---- mini-map ("you are here"), top-left during beats 2-7 ----
def make_mini():
    im = Image.new("RGB", MINI_WH, P['ink'])
    T = cam(MINI_Z, MINI_C, (MINI_WH[0] / 2, MINI_WH[1] / 2))
    mask = Image.new("L", im.size); md = ImageDraw.Draw(mask)
    md.polygon([T(q) for q in torso(0)], fill=255)
    hx_, hy_, rx, ry = HEAD
    md.ellipse([T((hx_ - rx, hy_ - ry)), T((hx_ + rx, hy_ + ry))], fill=255)
    md.rectangle([T((NECK[0], NECK[1])), T((NECK[2], NECK[3]))], fill=255)
    m = np.array(mask) > 0
    a = np.array(im); a[m] = BODY_FILL; a[m & ~erode(m)] = BODY_LINE
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    d.ellipse([T((121, 110)), T((149, 138))], fill=hx('#3a2a40'))
    d.line([T((135, 136)), T((135, 150))], fill=hx('#6a5260'))
    for pts in (LUNG_R, LUNG_LT_B): d.polygon([T(q) for q in pts], fill=hx('#3e3050'))
    d.polygon([T(q) for q in _scaled(HEART_PTS, (147, 215), 1.1)], fill=HEART_H)
    d.line([T(q) for q in DIAPH0], fill=DIAPH)
    d.line([T((134, 150)), T((134, 197))], fill=TRACH)
    return im
MINI = make_mini()
MINI_MARK = {"alveolus": (9, 24), "acid": (19, 24), "brain": (16, 8), "carotid": (14, 11), "glottis": (16, 12), "diaph": (16, 27)}

def mini_key(name, lt):
    if name == "sensor": return "carotid" if 2.0 <= lt < 3.0 else "brain"
    if name == "rhythm": return "brain"
    if name == "twitch": return "glottis" if lt < 0.8 else "diaph"
    if name == "gasp": return "glottis" if lt < 0.5 else "diaph"
    return name

def draw_mini(im, name, lt):
    d = ImageDraw.Draw(im)
    x0, y0 = MINI_XY
    d.rectangle([x0 - 2, y0 - 2, x0 + MINI_WH[0] + 1, y0 + MINI_WH[1] + 1], fill=P['ink'], outline=BODY_LINE)
    im.paste(MINI, MINI_XY)
    k = mini_key(name, lt)
    mx, my = MINI_MARK[k]
    px, py = x0 + mx, y0 + my
    fast = k == "carotid"
    if int(lt * (8 if fast else 3)) % 2 == 0:
        d.rectangle([px - 1, py - 1, px + 1, py + 1], fill=B['glow'] if fast else P['amber']); d.point((px, py), P['white'])
    else:
        d.rectangle([px - 1, py - 1, px + 1, py + 1], fill=hx('#7a5a20'))

# ================= BEAT 2: alveolus cluster + capillary =================
AL_C = (120, 272)
def _alv_layout():
    rr = random.Random(4)
    seeds, ring = [AL_C], [0]
    for k in range(6):
        a = math.radians(15 + 60 * k) + rr.uniform(-.15, .15); r = 86 + rr.uniform(-5, 5)
        seeds.append((AL_C[0] + math.cos(a) * r, AL_C[1] + math.sin(a) * r)); ring.append(1)
    for k in range(12):
        a = math.radians(30 * k) + rr.uniform(-.12, .12); r = 168 + rr.uniform(-10, 10)
        seeds.append((AL_C[0] + math.cos(a) * r, AL_C[1] + math.sin(a) * r)); ring.append(2)
    for rad, n in ((252, 18), (335, 22)):
        for k in range(n):
            a = 2 * math.pi * k / n + rr.uniform(-.1, .1); r = rad + rr.uniform(-12, 12)
            seeds.append((AL_C[0] + math.cos(a) * r, AL_C[1] + math.sin(a) * r)); ring.append(3)
    return seeds, ring
AL_SEEDS, AL_RING = _alv_layout()

def _voronoi(seeds):
    """nearest + second seed, gap, and a corner-rounded wall distance (soft-min over the 2nd/3rd seeds)"""
    S = np.array(seeds, float)
    dd = (XX[..., None] - S[:, 0]) ** 2 + (YY[..., None] - S[:, 1]) ** 2
    idx = np.argpartition(dd, 2, axis=-1)[..., :3]
    d3 = np.take_along_axis(dd, idx, -1)
    o = np.argsort(d3, -1); idx = np.take_along_axis(idx, o, -1); d3 = np.sqrt(np.sort(d3, -1))
    k = 2.2
    dr = -k * np.log(np.exp(-(d3[..., 1] - d3[..., 0]) / (2 * k)) + np.exp(-(d3[..., 2] - d3[..., 0]) / (2 * k)))
    return idx[..., 0], idx[..., 1], d3[..., 1] - d3[..., 0], dr
AL_L1, AL_L2, AL_GAP, AL_DR = _voronoi(AL_SEEDS)

BRONCH = densify(smooth_path([(60, -12), (64, 88), (68, 140), (82, 194)], 8).pts, 1.0)
DUCT = ((82, 194), (97, 240))
def _seg_dist(px, py, a, b):
    ax, ay = a; bx, by = b; vx, vy = bx - ax, by - ay
    t = np.clip(((px - ax) * vx + (py - ay) * vy) / (vx * vx + vy * vy), 0, 1)
    return np.hypot(px - ax - t * vx, py - ay - t * vy)
DUCT_D = _seg_dist(XX, YY, *DUCT)

def _wall_r(deg):
    a = math.radians(deg); r = 6.0
    while True:
        x, y = int(AL_C[0] + math.cos(a) * r), int(AL_C[1] + math.sin(a) * r)
        if AL_L1[y, x] != 0: return r
        r += 0.5
CAPW = [(deg, _wall_r(deg)) for deg in np.linspace(-80, 105, 38)]
CAP_C = [(AL_C[0] + math.cos(math.radians(g)) * (r + 4.5), AL_C[1] + math.sin(math.radians(g)) * (r + 4.5)) for g, r in CAPW]
CAP_IN = [(AL_C[0] + math.cos(math.radians(g)) * (r - 2), AL_C[1] + math.sin(math.radians(g)) * (r - 2)) for g, r in CAPW]
ART = [(98, 88), (102, 150), (114, 200), CAP_C[0]]
VEN = [CAP_C[-1], (112, 350), (150, 400), (196, 446), (226, 492)]
_art = densify(smooth_path(ART, 8).pts, 1.0); _cap = densify(smooth_path(CAP_C, 4).pts, 1.0); _ven = densify(smooth_path(VEN, 8).pts, 1.0)
BLOOD = Path(_art + _cap[1:] + _ven[1:])
S_CAP0 = Path(_art).L; CAP_L = Path(_cap).L

def _segments():
    wall = AL_GAP < 1.7
    ys, xs = np.nonzero(wall)
    l1, l2 = AL_L1[wall], AL_L2[wall]
    key = np.minimum(l1, l2) * 1000 + np.maximum(l1, l2)
    out = []
    for k in np.unique(key):
        i, j = divmod(int(k), 1000)
        if i == 0 or AL_RING[i] > 2 or AL_RING[j] > 2: continue
        sel = key == k
        if sel.sum() < 12: continue
        px, py = xs[sel], ys[sel]
        (xi, yi), (xj, yj) = AL_SEEDS[i], AL_SEEDS[j]
        dx, dy = -(yj - yi), xj - xi
        pr = px * dx + py * dy
        p0, p1 = (px[pr.argmin()], py[pr.argmin()]), (px[pr.argmax()], py[pr.argmax()])
        mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        if min(math.dist((mx, my), q) for q in BRONCH[::4]) < 18: continue
        out.append((p0, p1, max(AL_RING[i], AL_RING[j])))
    return out
SEPTA = _segments()

def make_alv_bg():
    a = np.empty((LH, LW, 3), np.uint8); a[:] = P['bg']
    rg = np.array(AL_RING)[AL_L1]; rg2 = np.array(AL_RING)[AL_L2]
    S = np.array(AL_SEEDS); dx = XX - S[AL_L1, 0]; dy = YY - S[AL_L1, 1]
    diag = (dx + dy) / (np.hypot(dx, dy) + 1e-6)                    # -1 upper-left .. +1 lower-right inside each sac
    mesh = ((np.abs(np.sin(XX * 0.36 + 2 * np.sin(YY * 0.19))) < 0.12) | (np.abs(np.sin(YY * 0.34 + 2 * np.sin(XX * 0.21))) < 0.12))
    for r, k in ((0, 0.0), (1, 0.3), (2, 0.58)):
        sel = rg == r
        dk = lambda c: mix(c, P['bg'], k)
        a[sel] = dk(B['alv'])                                        # deep hollow
        a[sel & (AL_DR < 5)] = dk(B['alvh'])                         # curved inner wall
        a[sel & (AL_DR < 2.6)] = dk(hx('#1d3a48'))
        a[sel & (AL_DR < 3.6) & (diag < -0.5)] = dk(hx('#2a5262'))   # light catches the upper-left inside of each sac
        a[sel & (AL_DR < 2.6) & (diag > 0.55)] = dk(hx('#0c1a22'))   # shadow lower-right
        if r > 0: a[sel & mesh & (AL_DR > 1.6)] = dk(hx('#4a1a28'))  # capillary mesh over the neighbour sacs
    AL_GAP_ = AL_DR
    wall = AL_GAP_ < 0.8; wr = np.minimum(rg, rg2)
    a[wall & (wr == 2)] = B['sepD']; a[wall & (wr == 1)] = B['sep']; a[wall & (wr == 0)] = B['rim']
    duct = (DUCT_D < 7.5) & (rg < 3)
    a[duct] = B['alv']; a[(DUCT_D >= 7.5) & (DUCT_D < 9) & (rg < 3) & ~wall] = B['sep']
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for p0, p1, r in SEPTA:                                    # capillaries in the shared walls (dim)
        d.line([p0, p1], fill=hx('#5a1e2c') if r == 1 else hx('#3a1420'), width=2)
    tube(d, BRONCH, 24, B['brw'], B['brw'])                     # terminal bronchiole: thicker wall + muscle dashes
    tube(d, BRONCH, 15, mix(B['brw'], P['ink'], 0.3), B['blum'])
    for i in range(3, len(BRONCH) - 3, 6):
        (x0, y0), (x1, y1) = BRONCH[i - 2], BRONCH[i + 2]
        n = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / n, (x1 - x0) / n
        x, y = BRONCH[i]
        for sg in (1, -1): d.line([x + sg * nx * 9, y + sg * ny * 9, x + sg * nx * 11, y + sg * ny * 11], fill=B['brm'])
    tube(d, _art, 7, hx('#5c1e2c'), hx('#3a0c16'))             # pulmonary arteriole (dark blood)
    tube(d, _ven, 8, hx('#7a2030'), hx('#5a1420'))             # venule (bright blood)
    tube(d, _cap, 5, hx('#8a3040'), hx('#4a1420'))             # capillary: one thin line on the wall
    tx, ty = CAP_IN[0]
    g, r = 160, _wall_r(160)                                    # type II cell bump in the wall
    x, y = AL_C[0] + math.cos(math.radians(g)) * (r - 2), AL_C[1] + math.sin(math.radians(g)) * (r - 2)
    d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=hx('#b07888')); d.point((x - 1, y - 1), hx('#e0a8b4')); d.point((x + 1, y + 1), hx('#7a4a58'))
    return im
ALV_BG = make_alv_bg()

def _air_pt(rr):
    while True:
        x, y = rr.uniform(80, 165), rr.uniform(232, 314)
        xi, yi = int(x), int(y)
        if AL_L1[yi, xi] == 0 and AL_GAP[yi, xi] > 6 and DUCT_D[yi, xi] > 12: return (x, y)

def _alv_events():
    rr = random.Random(8)
    o2, t = [], -0.8
    while t < 5.0:
        k = rr.randrange(len(CAP_IN) - 4) + 2
        o2.append((t, _air_pt(rr), CAP_IN[k])); t += lerp(0.13, 0.42, max(0.0, t) / 5)
    co2, t = [], -0.8
    while t < 5.0:
        k = rr.randrange(len(CAP_IN) - 4) + 2
        co2.append((t, CAP_IN[k], _air_pt(rr), rr.uniform(0, 6))); t += 0.55
    return o2, co2
O2E, CO2E = _alv_events()

def alv_cell_col(s):
    return mix(B['rbcD'], B['rbcB'], ease((s - (S_CAP0 + 0.12 * CAP_L)) / (0.45 * CAP_L)))

def sc_alveolus(lt, im, d):
    im.paste(ALV_BG); d = ImageDraw.Draw(im)
    for k, (p0, p1, r) in enumerate(SEPTA):
        L = math.dist(p0, p1); u = ((lt * 9 + k * 13) % (L + 8)) / (L + 8)
        x, y = lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u)
        rbc_dim(d, x, y, hx('#8a2c3a') if r == 1 else hx('#5a2030'))
    mx, my = 142 + 6 * math.sin(lt * 0.3), 352 + 4 * math.cos(lt * 0.25)       # alveolar macrophage in a neighbour sac
    d.ellipse([mx - 7, my - 5, mx + 7, my + 5], fill=hx('#3a3e48'), outline=hx('#5a5e6a'))
    d.ellipse([mx + 4, my - 8, mx + 9, my - 3], fill=hx('#3a3e48'), outline=hx('#5a5e6a'))
    d.ellipse([mx - 3, my - 2, mx + 2, my + 2], fill=hx('#262a34'))
    for i in range(int(BLOOD.L / 12) + 1):
        s = (i * 12 + lt * 14) % BLOOD.L
        x, y = BLOOD.at(s); rbc_s(d, x, y, alv_cell_col(s))
    for t0, p0, p1, w in CO2E:                    # CO2 leaves the blood and lingers in the sac (slowly fills with grey)
        a = lt - t0
        if a < 0: continue
        u = ease(min(1.0, a / 1.8))
        x = lerp(p0[0], p1[0], u) + u * 2.5 * math.sin(lt * 0.9 + w)
        y = lerp(p0[1], p1[1], u) + u * 2.5 * math.cos(lt * 0.7 + w * 2)
        co2dot(d, x, y)
    for t0, p0, p1 in O2E:                         # O2 moves from the sac into the blood: fewer later, never zero
        a = lt - t0
        if 0 <= a < 1.1:
            u = ease(a / 1.1); o2dot(d, lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u))
    return {}

def o2_frac(name, lt):
    if name == "alveolus": return lerp(0.92, 0.62, ease(lt / 5.0))
    return 0.62

# ================= BEAT 3: tissue capillary, CO2 -> H+ in the red cell =================
CAPX = densify(smooth_path([(-14, 132), (60, 126), (140, 130), (210, 124), (284, 128)], 10).pts, 1.0)
CAPX_P = Path(CAPX)
def capx_y(x): return float(np.interp(x, [p[0] for p in CAPX], [p[1] for p in CAPX]))
TIS_C, TIS_R = (58, 204), 26
MAG_C, MAG_R = (164, 300), 76
LENS_T = (176, 140)
DIM_CELLS = [(232, 196, 20), (24, 296, 21), (36, 404, 24), (246, 424, 20), (144, 452, 22), (250, 318, 14)]

def make_acid_bg():
    im = Image.new("RGB", (LW, LH), P['bg']); d = ImageDraw.Draw(im)
    for x, y, r in DIM_CELLS:                                          # neighbouring tissue cells (dim)
        d.ellipse([x - r, y - r, x + r, y + r], fill=hx('#22181f'), outline=hx('#3a2a34'))
        d.arc([x - r + 2, y - r + 2, x + r - 2, y + r - 2], 200, 260, fill=hx('#33242e'))
        d.ellipse([x - r * 0.35, y - r * 0.3, x + r * 0.35, y + r * 0.3], fill=hx('#1a1218'), outline=hx('#2e2028'))
        d.point((x + 1, y - 1), hx('#3a2a34'))
        for k in range(3):
            a = k * 2.1 + x
            d.rectangle([x + math.cos(a) * r * 0.6, y + math.sin(a) * r * 0.6, x + math.cos(a) * r * 0.6 + 2, y + math.sin(a) * r * 0.6 + 1], fill=hx('#2c1c24'))
    for k in range(9):                                                 # thin fibres
        y0 = 160 + k * 37
        d.line([(0, y0), (90, y0 + 14), (180, y0 - 6), (270, y0 + 10)], fill=hx('#22161d'))
    x, y, r = TIS_C[0], TIS_C[1], TIS_R                                # the CO2-source tissue cell
    d.ellipse([x - r - 1, y - r - 1, x + r + 1, y + r + 1], fill=P['ink'])
    d.ellipse([x - r, y - r, x + r, y + r], fill=hx('#5a4652'), outline=hx('#8a7482'))
    d.ellipse([x - r + 3, y - r + 3, x + r - 3, y + r - 3], fill=hx('#4a3844'))
    d.arc([x - r + 1, y - r + 1, x + r - 1, y + r - 1], 195, 265, fill=hx('#a890a0'))   # lit membrane
    for k in range(3):                                                 # rough ER around the nucleus
        d.arc([x - 15 - k * 3, y - 11 - k * 3, x + 13 + k * 3, y + 15 + k * 3], 120, 230, fill=hx('#5e4a58'))
    d.ellipse([x - 10, y - 6, x + 8, y + 10], fill=hx('#2e2034'), outline=hx('#6a5a76'))
    d.ellipse([x - 3, y, x + 1, y + 4], fill=hx('#5a4a70'))           # nucleolus
    for k in range(3):                                                 # Golgi stack
        d.arc([x + 4, y + 8 + k * 2, x + 18, y + 16 + k * 2], 200, 340, fill=hx('#8a6a7a'))
    for mx_, my_ in ((x + 12, y - 12), (x - 16, y + 8), (x + 2, y - 18)):  # mitochondria with a cristae line
        d.rounded_rectangle([mx_ - 4, my_ - 2, mx_ + 4, my_ + 2], 2, fill=hx('#7a4048'), outline=hx('#4a2028'))
        d.line([mx_ - 2, my_, mx_ + 2, my_], fill=hx('#a06068'))
    tube(d, CAPX, 26, hx('#7a2232'), hx('#3a1218'))                    # the tissue capillary (plasma inside)
    for x_ in range(-10, 280, 2):
        y_ = capx_y(x_)
        d.point((x_, y_ - 13), hx('#a04050')); d.point((x_, y_ + 13), hx('#a04050'))
    for x_ in range(8, 270, 38):                                       # endothelial cell nuclei in the wall
        for sg in (-1, 1):
            y_ = capx_y(x_ + sg * 9) + sg * 13.5
            d.ellipse([x_ + sg * 9 - 4, y_ - 1, x_ + sg * 9 + 4, y_ + 1], fill=hx('#5a1a28'))
    return im
ACID_BG = make_acid_bg()

def cell3_col(lt): return mix(B['rbcB'], B['rbcE'], ease((lt - 0.8) / 4.2))   # one palette step darker (O2 falling)

HB_DOTS = [(-14, -8), (-4, -18), (8, -14), (18, -2), (14, 12), (2, 20), (-12, 14), (-20, 2), (-2, 4), (6, -4)]
def _rx_events():
    rr = random.Random(31)
    ev, j = [], 0
    for k in range(14):
        t0 = 0.45 + 0.28 * k
        a_in = math.radians(225 + rr.uniform(-12, 12))
        p_in = (MAG_R + math.cos(a_in) * 74, MAG_R + math.sin(a_in) * 74)
        R = (MAG_R + rr.uniform(-18, 2), MAG_R + rr.uniform(-18, 2))
        buf = k % 3 == 1
        if buf:
            hb = min(HB_DOTS, key=lambda q: math.dist((MAG_R + q[0], MAG_R + q[1]), R)); G = (MAG_R + hb[0], MAG_R + hb[1])
        else:
            G = (MAG_R + 3 + (j % 4) * 5, MAG_R + 5 + (j // 4) * 5); j += 1
        a_out = math.radians(rr.uniform(-25, 30)); p_out = (MAG_R + math.cos(a_out) * 76, MAG_R + math.sin(a_out) * 76)
        a_cl = math.radians(rr.uniform(-55, -15)); p_cl = (MAG_R + math.cos(a_cl) * 76, MAG_R + math.sin(a_cl) * 76)
        p_cl1 = (MAG_R + math.cos(a_cl) * 22, MAG_R + math.sin(a_cl) * 22)
        ev.append((t0, p_in, R, G, buf, p_out, p_cl, p_cl1))
    return ev
RX = _rx_events()
H_POPS = [e[0] + 1.0 for e in RX if not e[4]]
H_CENTRE = (MAG_C[0] + 10, MAG_C[1] + 12)
CO2_GATE = (MAG_C[0] + math.cos(math.radians(225)) * 54, MAG_C[1] + math.sin(math.radians(225)) * 54)

def mag_content(lt):
    S = 2 * MAG_R + 1; c = MAG_R
    mg = Image.new("RGB", (S, S), hx('#2a1218')); d = ImageDraw.Draw(mg)
    for i in range(26):                                     # plasma proteins (dim specks)
        x = (i * 53 + lt * 6) % S; y = (i * 97) % S
        d.point((x, y), hx('#4a2028'))
    col = cell3_col(lt); r = 34; W_ = (255, 255, 255)
    d.ellipse([c - r - 2, c - r - 2, c + r + 2, c + r + 2], fill=P['ink'])
    d.ellipse([c - r, c - r, c + r, c + r], fill=mix(col, P['ink'], 0.4))        # dark edge
    d.ellipse([c - r + 2, c - r + 2, c + r - 2, c + r - 2], fill=mix(col, P['ink'], 0.12))
    d.ellipse([c - r + 5, c - r + 5, c + r - 5, c + r - 5], fill=col)                # thick rim (lots of haemoglobin)
    d.ellipse([c - 18, c - 18, c + 18, c + 18], fill=mix(col, W_, 0.1))
    d.ellipse([c - 12, c - 12, c + 12, c + 12], fill=mix(col, W_, 0.2))             # thin, pale centre
    d.arc([c - 18, c - 18, c + 18, c + 18], 20, 80, fill=mix(col, P['ink'], 0.15), width=2)
    d.arc([c - r + 3, c - r + 3, c + r - 3, c + r - 3], 195, 262, fill=mix(col, W_, 0.45), width=2)
    d.arc([c - r + 3, c - r + 3, c + r - 3, c + r - 3], 15, 80, fill=mix(col, P['ink'], 0.35), width=2)
    for hx_, hy_ in HB_DOTS: d.rectangle([c + hx_ - 1, c + hy_ - 1, c + hx_ + 1, c + hy_ + 1], fill=hx('#5a0c18'))
    for t0, p_in, R, G, buf, p_out, p_cl, p_cl1 in RX:
        a = lt - t0
        if a < 0: continue
        if a < 0.9:                                         # CO2 into the cell
            u = ease(a / 0.9); co2dot(d, lerp(p_in[0], R[0], u), lerp(p_in[1], R[1], u))
        if 0.4 <= a < 0.9: dot(d, R[0] + 3, R[1] + 1, B['h2o'], 1)   # + water
        if 0.9 <= a < 1.0:                                  # carbonic acid flash
            x, y = int(R[0]), int(R[1])
            d.rectangle([x - 2, y, x + 3, y + 1], fill=P['white']); d.rectangle([x, y - 2, x + 1, y + 3], fill=P['white'])
        if a >= 1.0:                                        # H+ stays (or is buffered by haemoglobin)
            u = ease((a - 1.0) / 0.6)
            if buf:
                if a < 1.7: hdot(d, lerp(R[0], G[0], u), lerp(R[1], G[1], u))
                elif a < 1.85: d.rectangle([G[0] - 2, G[1] - 2, G[0] + 2, G[1] + 2], outline=B['hp'])
            else:
                j = 0 if u < 1 else math.sin(lt * 6 + t0 * 9) * 0.6
                hdot(d, lerp(R[0], G[0], u) + j, lerp(R[1], G[1], u))
        if 1.0 <= a < 2.3:                                  # bicarbonate leaves the cell
            u = ease((a - 1.0) / 1.3)
            if a < 2.0: dot(d, lerp(R[0], p_out[0], u), lerp(R[1], p_out[1], u), B['hco3'])
        if 1.3 <= a < 2.7:                                  # chloride comes in (chloride shift)
            u = ease((a - 1.3) / 1.0)
            if a < 2.5: dot(d, lerp(p_cl[0], p_cl1[0], u), lerp(p_cl[1], p_cl1[1], u), B['cl'])
    return mg

def sc_acid(lt, im, d):
    im.paste(ACID_BG); d = ImageDraw.Draw(im)
    vessel_path(d, [(-10, 236), (40, 250), (70, 300), (60, 370), (-10, 430)], 6, lt + 8, 26, 9)        # neighbouring capillaries
    vessel_path(d, [(284, 224), (252, 262), (262, 360), (230, 400), (284, 470)], 6, lt + 8, 26, 9)
    vessel_path(d, [(-10, 474), (100, 468), (200, 478), (284, 470)], 5, lt + 8, 30, 10)
    col = cell3_col(lt)
    for i in range(14):                                     # red cells flowing in the tissue capillary
        x = (i * 22 + lt * 24) % 308 - 18
        rbc_big(d, x, capx_y(x) + math.sin(i * 1.7) * 3, 16, col, 0.5 + 0.5 * math.sin(i * 2.3 + lt))
    for k in range(int(lt / 0.18) - 14, int(lt / 0.18) + 1):   # CO2 from the tissue cell into the blood
        t0 = k * 0.18; a = lt - t0
        if a < 0 or a > 2.2: continue
        ox = math.sin(k * 2.7) * 14
        x0, y0 = TIS_C[0] + ox, TIS_C[1] - TIS_R + 2
        if a < 0.8:
            u = ease(a / 0.8); x, y = x0, lerp(y0, capx_y(x0) + 4 + math.sin(k) * 4, u)
        else:
            x, y = x0 + (a - 0.8) * 24, capx_y(x0) + 4 + math.sin(k) * 4
        if a < 2.0: co2dot(d, x, y)
    cx, cy = MAG_C                                          # magnifier on one red cell
    d.line([LENS_T, (cx - MAG_R * 0.55, cy - MAG_R * 0.84)], fill=hx('#6a6070'))
    d.line([LENS_T, (cx + MAG_R * 0.6, cy - MAG_R * 0.8)], fill=hx('#6a6070'))
    d.ellipse([LENS_T[0] - 9, LENS_T[1] - 22, LENS_T[0] + 9, LENS_T[1] - 4], outline=hx('#8a8090'))
    put_inset(im, mag_content(lt), cx, cy, MAG_R, hx('#b8a8b4'))
    return {}

# ================= BEAT 4/5: brainstem (front view), sensors, carotid inset =================
def hw_pons(y): return float(np.interp(y, [184, 198, 215, 232, 246], [30, 38, 42, 39, 32]))
def hw_med(y): return float(np.interp(y, [246, 312], [23, 15]))
PONS_P = [(135 + hw_pons(y), y) for y in range(184, 247, 2)] + [(135 - hw_pons(y), y) for y in range(246, 183, -2)]
MED_P = [(135 + hw_med(y), y) for y in range(244, 313, 2)] + [(135 - hw_med(y), y) for y in range(312, 243, -2)]
MID_P = [(107, 130), (122, 131), (130, 136), (135, 142), (140, 136), (148, 131), (163, 130), (161, 160), (165, 186),
         (105, 186), (109, 160)]
VA_L = [(108, 420), (112, 350), (116, 312), (122, 282), (130, 252), (135, 246)]
ARTS = [VA_L, [(270 - x, y) for x, y in VA_L], [(135, 246), (135, 186)],
        [(135, 186), (124, 181), (110, 183), (96, 176)], [(135, 186), (146, 181), (160, 183), (174, 176)],
        [(135, 193), (118, 195), (102, 201)], [(135, 193), (152, 195), (168, 201)],
        [(135, 236), (118, 240), (100, 247)], [(135, 236), (152, 240), (170, 247)]]
ART_P = [Path(densify(p, 1.0)) for p in ARTS]
SV = [[(126.5, 266), (120, 266.5), (112, 264), (105, 258)], [(143.5, 266), (150, 266.5), (158, 264), (165, 258)]]
PATCH = [(119, 255), (151, 255)]

CBR = (hx('#1c141a'), hx('#2c2028'), hx('#3a2a34'), hx('#463440'), hx('#574250'))
CBL = (hx('#1e1218'), hx('#2c1a24'), hx('#3a2230'), hx('#482a3a'), hx('#5a3448'))
def brain_draw(im, T, z, c, o):
    """front/under view: two hemispheres with gyri + sulci, temporal lobes, cerebellum (folia) behind/below,
    shaded brainstem (midbrain, pons bulge, medulla with pyramids + olives), cranial nerve stubs"""
    lw = max(1, int(round(z)))
    WX, WY = cam_inv(z, c, o)
    E = lambda x0, y0, x1, y1: [T((x0, y0)), T((x1, y1))]
    a = np.array(im)
    hl = emask(im.size, E(20, 36, 142, 268)) & (WX < 134.2)
    hr = emask(im.size, E(128, 36, 250, 268)) & (WX > 135.8)
    hem = hl | hr
    f = np.sin(WX / 6.5 + 1.6 * np.sin(WY / 9.0)) + np.sin(WY / 5.5 + 1.4 * np.sin(WX / 8.0))
    for hm in (hl, hr):
        shade(a, hm, CBR, vgrad(hm, 0.9, 0.35) + 0.12 * f - 0.35 * np.clip(np.abs(WX - 135) / 115, 0, 1) ** 2)
    a[erode(hem) & (np.abs(f) < 0.18)] = hx('#1e161c')                                  # sulci
    a[(emask(im.size, E(20, 36, 250, 268))) & (np.abs(WX - 135) <= 0.8)] = hx('#120c10')  # longitudinal fissure
    cb = emask(im.size, E(34, 250, 128, 350)) | emask(im.size, E(142, 250, 236, 350))
    shade(a, cb, CBL, vgrad(cb, 0.85, 0.3))
    a[erode(cb) & (np.abs(np.sin(WY / 2.4 + 0.6 * np.sin(WX / 11))) < 0.28)] = hx('#24141c')   # folia
    tm = emask(im.size, E(29, 138, 101, 264)) | emask(im.size, E(169, 138, 241, 264))
    f2 = np.sin(WY / 4.6 + 1.3 * np.sin(WX / 10))
    shade(a, tm, (hx('#120c10'),) + CBR[1:], vgrad(tm, 0.95, 0.3) + 0.12 * f2)     # outline = lateral sulcus
    a[erode(tm) & (np.abs(f2) < 0.2)] = hx('#1e161c')
    im.paste(Image.fromarray(a)); d = ImageDraw.Draw(im)
    d.line([T((122, 108)), T((148, 124))], fill=hx('#6a6050'), width=lw)                    # optic chiasm
    d.line([T((148, 108)), T((122, 124))], fill=hx('#6a6050'), width=lw)
    d.line([T((135, 116)), T((135, 112))], fill=hx('#8a7060'), width=lw)                    # pituitary stalk
    for x in (131, 139): d.ellipse(E(x - 3, 125, x + 3, 131), fill=hx('#6a5060'), outline=hx('#4a3842'))
    a = np.array(im)
    cyl = lambda hw: 1.05 - 0.8 * np.clip(np.abs(WX - 135) / hw, 0, 1) ** 2
    mid = pmask(im.size, [T(q) for q in MID_P]); shade(a, mid, ramp_of(B['mid']), cyl(30))
    cord = (np.abs(WX - 135) <= 14) & (WY >= 310); shade(a, cord, ramp_of(hx('#a8848f')), cyl(15), hi=False)
    med = pmask(im.size, [T(q) for q in MED_P]); shade(a, med, ramp_of(B['med']), cyl(24))
    for cx_ in (113, 157):
        ol = emask(im.size, E(cx_ - 6, 259, cx_ + 6, 285)); shade(a, ol, ramp_of(B['olive']), vgrad(ol, 1.0, 0.2))
    pons = pmask(im.size, [T(q) for q in PONS_P]); shade(a, pons, ramp_of(B['pons']), cyl(44) + 0.15 * vgrad(pons, 0.5, -0.5))
    im.paste(Image.fromarray(a)); d = ImageDraw.Draw(im)
    for sg in (1, -1): d.line([T((135 + sg * 6, 184)), T((135 + sg * 16, 134))], fill=B['stemL'], width=lw)   # peduncles
    d.line([T((135, 142)), T((135, 184))], fill=B['stemL'], width=lw)
    for y in range(190, 244, 5):                                                             # transverse pontine fibres
        w = hw_pons(y) - 4
        d.line([T((135 - w, y)), T((135 + w, y))], fill=mix(B['pons'], B['stemL'], 0.45), width=1)
    for x in (127, 143):                                                                     # pyramids
        d.line([T((x, 250)), T((x, 306))], fill=B['medL'], width=lw)
        d.line([T((x + (2 if x < 135 else -2), 252)), T((x + (2 if x < 135 else -2), 304))], fill=mix(B['med'], B['stemL'], 0.4), width=1)
    d.line([T((135, 248)), T((135, 520))], fill=B['stemL'], width=lw)                       # midline fissure
    for y in range(322, 520, 14):
        for sg in (1, -1): d.line([T((135 + sg * 14, y)), T((135 + sg * 22, y + 4))], fill=hx('#8a7060'), width=lw)
    for sg in (1, -1):                                                                       # cranial nerve stubs
        s_ = -sg
        for (x0, y0), (x1, y1) in (((135 + s_ * 29, 280), (135 + s_ * 38, 281)), ((135 + s_ * 29, 284), (135 + s_ * 39, 289)),
                                   ((135 + s_ * 27, 248), (135 + s_ * 36, 246)), ((135 + s_ * 27, 251), (135 + s_ * 37, 253)),
                                   ((135 + s_ * 42, 212), (135 + s_ * 52, 209))):
            d.line([T((x0, y0)), T((x1, y1))], fill=B['cream'], width=lw)

def arteries(d, T, z, tau):
    for pth in ART_P:
        pts = [T(q) for q in pth.pts]
        tube(d, pts, max(1.5, 1.4 * z), B['artO'], hx('#a8283a'))
        n = max(1, int(pth.L / 10))
        for i in range(n):
            x, y = T(pth.at((i * pth.L / n + tau * 16) % pth.L))
            d.point((int(x), int(y)), hx('#ff9a9a'))

PINGS = []
_t = 0.6
while _t < 5.0: PINGS.append(_t); _t += lerp(1.0, 0.42, _t / 5.0)
def pv_at(lt, times, k=6.0):
    v = 0.0
    for p in times:
        if p <= lt: v = max(v, math.exp(-(lt - p) * k))
    return v

def _hring():
    rr = random.Random(12); out = []
    for k, p in enumerate(PINGS):
        side = k % 2
        a = rr.uniform(0, 2 * math.pi); r = rr.uniform(7, 10)
        px, py = PATCH[side]
        out.append((p, side, (px + math.cos(a) * r, py + math.sin(a) * r * 0.8)))
    return out
HRING = _hring()

def sensors_draw(d, T, z, lt, pv, inflight=True):
    lw = max(1, int(round(z)))
    for side, (px, py) in enumerate(PATCH):
        d.ellipse([T((px - 15, py - 9)), T((px + 15, py + 15))], fill=mix(B['med'], B['fluid'], 0.6))     # brain fluid at the surface
    for pts in SV:                                                                                  # small brain capillary (thick wall)
        tube(d, [T(q) for q in densify(pts, 1.0)], max(2, 3 * z), B['artD'], hx('#5a1620'))
    for side, (px, py) in enumerate(PATCH):
        h = 2 + 2.5 * pv
        d.ellipse([T((px - 5.5 - h, py - 3.5 - h)), T((px + 5.5 + h, py + 3.5 + h))], fill=mix(B['fluid'], B['glowh'], 0.35 + 0.6 * pv))
        d.ellipse([T((px - 5.5, py - 3.5)), T((px + 5.5, py + 3.5))], fill=mix(hx('#c89040'), B['glow'], 0.5 + 0.5 * pv))
    for p, side, (x, y) in HRING:
        if lt >= p - 0.05:
            X, Y = T((x, y)); s = max(2, int(round(z * 1.4)))
            dot(d, X, Y, B['hp'], s)
        elif inflight and lt >= p - 0.6:                                                            # CO2 crossing the vessel wall
            u = ease((lt - (p - 0.6)) / 0.55)
            sx, sy = SV[side][1]
            X, Y = T((lerp(sx, x, u), lerp(sy, y, u))); co2dot(d, X, Y)

def fluid_inset(lt):
    S = 81; im = Image.new("RGB", (S, S), B['fluid']); d = ImageDraw.Draw(im)
    for i in range(30): d.point(((i * 37) % 80, (i * 53 + lt * 3) % 80), B['fluidH'])
    d.rectangle([3, 0, 22, 80], fill=B['artD']); d.rectangle([7, 0, 18, 80], fill=hx('#3a0c16'))   # capillary, thick wall (BBB)
    d.line([22, 0, 22, 80], fill=hx('#8a4a54'))
    for i in range(6):
        y = (i * 15 + lt * 10) % 90 - 5
        rbc_s(d, 12.5, y, B['rbcE'])
    SC_Y = [14, 30, 46, 62]
    for i, ys in enumerate(SC_Y):                                    # sensor neurons at the surface
        g = 0.0
        for k, p in enumerate(PINGS):
            if k % 4 == i and p <= lt: g = max(g, math.exp(-(lt - p) * 5))
        d.ellipse([60 - 2 - 2 * g, ys - 7 - 2 * g, 74 + 2 + 2 * g, ys + 7 + 2 * g], fill=mix(B['fluid'], B['glowh'], 0.3 + 0.6 * g))
        d.ellipse([60, ys - 5, 72, ys + 5], fill=mix(hx('#a07830'), B['glow'], 0.4 + 0.6 * g))
        d.line([72, ys, 80, ys + 3], fill=hx('#a08040'))
    rr = random.Random(5)
    for k, p in enumerate(PINGS):
        y0 = rr.uniform(10, 70); ys = SC_Y[k % 4]; y1 = lerp(y0, ys, 0.5)
        a = lt - (p - 1.2)
        if a < 0: continue
        if a < 0.3: co2dot(d, lerp(12, 20, a / 0.3), y0)
        elif a < 0.45: co2dot(d, 21, y0)                             # crossing the wall
        elif a < 0.8: u = ease((a - 0.45) / 0.35); co2dot(d, lerp(23, 42, u), lerp(y0, y1, u))
        elif a < 0.85: d.rectangle([41, y1 - 1, 44, y1 + 2], fill=P['white'])
        if 0.85 <= a < 1.2: u = ease((a - 0.85) / 0.35); hdot(d, lerp(42, 57, u), lerp(y1, ys, u))
        elif 1.2 <= a < 1.6: hdot(d, 57, ys)
        if 0.85 <= a < 1.6: dot(d, 40, y1 + (a - 0.85) * 16, B['hco3'])
    return im

def stube(d, pts, w, base, wall, hi, sh):
    """straight shaded vessel: wall, lit side (viewer's left), shadow side"""
    tube(d, densify(pts, 1.0), w, wall, base)
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    n = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / n, (x1 - x0) / n
    if nx > 0: nx, ny = -nx, -ny
    for off, col in ((w * 0.28, hi), (-w * 0.3, sh)):
        d.line([(x0 + nx * off, y0 + ny * off), (x1 + nx * off, y1 + ny * off)], fill=col, width=max(1, int(w / 6)))

def carotid_inset(lt):
    """person's RIGHT carotid fork (viewer's left): ICA posterolateral -> viewer's left and behind; ECA anteromedial ->
    viewer's right, in front, with its first branch; carotid body behind the crotch; jugular lateral; vagus behind"""
    S = 81; im = Image.new("RGB", (S, S), hx('#1a1218')); d = ImageDraw.Draw(im)
    for k in range(8): d.line([(0, 4 + k * 10), (40, 8 + k * 10), (80, 2 + k * 10)], fill=hx('#22141c'))
    stube(d, [(11, 84), (8, -4)], 13, B['ijv'], hx('#2e0e1c'), hx('#7a2a4a'), hx('#3a1226'))      # internal jugular
    d.line([25, 0, 25, 80], fill=hx('#9a8a6a')); d.line([26, 0, 26, 80], fill=hx('#5a5040'))      # vagus
    d.ellipse([33, 26, 49, 38], fill=hx('#7a5a38')); d.ellipse([34, 27, 48, 37], fill=B['cabody'])  # carotid body (~half the artery width)
    for gx, gy in ((37, 29), (41, 28), (45, 30), (36, 33), (40, 32), (44, 34)):                      # glomus cell clusters
        d.rectangle([gx, gy, gx + 1, gy + 1], fill=hx('#e8c890')); d.point((gx + 1, gy + 1), hx('#8a6a40'))
    stube(d, [(41, 60), (0, -6)], 12, hx('#9a2434'), hx('#5a1420'), hx('#c04a58'), hx('#6a1824'))   # ICA: posterolateral, behind
    stube(d, [(41, 60), (82, -6)], 12, B['art'], hx('#7a1a26'), hx('#e06a74'), hx('#8a2030'))      # ECA: anteromedial, in front
    stube(d, [(41, 92), (41, 54)], 24, B['art'], hx('#7a1a26'), hx('#e06a74'), hx('#8a2030'))      # common carotid
    d.line([(46, 29), (51, 14), (56, -2)], fill=B['cream'])                                       # nerve IX up the open V
    return im

IX_PATH = Path(densify([(64, 327), (69, 312), (74, 298), (90, 282), (106, 269)], 1.0))
FL_C, CA_C, IN_R = (192, 338), (58, 338), 40
IN_OUT = 4.55    # sensor-local time the insets + labels start fading out (before the beat-5 zoom)
FL_T0, CA_T0 = 0.6, 2.0

def draw_insets(im, d, lt, p_fl, p_ca):
    if p_fl > 0.25:
        if p_fl >= 1:
            for q in ((FL_C[0] - 34, FL_C[1] - 22), (FL_C[0] + 10, FL_C[1] - 39)): d.line([(151, 259), q], fill=hx('#4a5466'))
        put_inset(im, fluid_inset(lt), FL_C[0], FL_C[1], IN_R, hx('#8ac0c8'), p_fl)
    if p_ca > 0.25:
        d = ImageDraw.Draw(im)
        if p_ca >= 1:
            d.line(IX_PATH.pts, fill=B['cream'])
            for k in range(3):
                x, y = IX_PATH.at((k * IX_PATH.L / 3 + lt * 60) % IX_PATH.L)
                d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=P['white'])
        put_inset(im, carotid_inset(lt), CA_C[0], CA_C[1], IN_R, hx('#c8a070'), p_ca)

def sc_sensor(lt, im, d):
    T = cam(1.0, (135, 240))
    brain_draw(im, T, 1.0, (135, 240), (135, 240))
    arteries(d, T, 1.0, lt + 13)
    sensors_draw(d, T, 1.0, lt, pv_at(lt, PINGS))
    out = 1 - ease((lt - IN_OUT) / 0.3)
    draw_insets(im, d, lt, ease((lt - FL_T0) / 0.25) * out, ease((lt - CA_T0) / 0.25) * out)
    return {}

# ---- beat 5: cutaway into the medulla to the rhythm clusters ----
R_C = (135, 262)
RINGS = [0.9 + k for k in range(4)]
CL = [(111, 284), (159, 284)]
CL_OFF = [(0, 0), (-9, -4), (9, -5), (-6, 7), (7, 8), (-1, -11), (1, 11), (-11, 3)]
OUT_F = [Path(densify([(111, 294), (116, 330), (122, 400), (124, 490)], 1.0)),
         Path(densify([(159, 294), (154, 330), (148, 400), (146, 490)], 1.0))]
BRAKE_Y = 322
WIN_NEURONS = [(90, 238), (180, 240), (96, 318), (176, 316), (135, 236), (88, 270), (184, 272), (135, 335), (126, 258), (146, 300)]
def rh_z(lt): return 1 + 1.2 * eio(lt / 0.7)
def brake_y(lt): return lerp(96, BRAKE_Y, ease((lt - 1.3) / 0.4)) if lt >= 1.3 else None
def win_open(lt): return ease((lt - 0.7) / 0.4)

def window_layer(lt):
    wim = Image.new("RGB", (LW, LH), hx('#150e17')); d = ImageDraw.Draw(wim)
    for x in range(78, 194, 5):
        d.line([(x + 2 * math.sin(y / 17 + x), y) for y in range(220, 352, 6)], fill=hx('#21172a'))
    vessel_path(d, [(76, 300), (110, 326), (160, 320), (196, 334)], 5, lt + 18, 20, 9)
    for i, (x, y) in enumerate(WIN_NEURONS):
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=hx('#33263c'))
        for k in range(3):
            a = i + k * 2.1; d.line([x, y, x + math.cos(a) * 9, y + math.sin(a) * 9], fill=hx('#2a2032'))
    for i in range(8):
        x, y = 84 + (i * 37) % 104, 228 + (i * 53) % 112
        for k in range(4): a = k * 1.57 + i; d.line([x, y, x + math.cos(a) * 4, y + math.sin(a) * 4], fill=hx('#221a28'))
    pv = pv_at(lt, [tr - 0.35 for tr in RINGS])
    for (px, py), (cx, cy) in zip(((100, 247), (170, 247)), CL):                # sensors -> rhythm cluster
        d.line([(px, py + 6), (cx, cy - 12)], fill=hx('#8a7a5a'))
        h = 3 + 3 * pv                                                           # sensor patch (front surface, above)
        d.ellipse([px - 12 - h, py - 8 - h, px + 12 + h, py + 8 + h], fill=mix(hx('#150e17'), B['glowh'], 0.3 + 0.6 * pv))
        d.ellipse([px - 12, py - 8, px + 12, py + 8], fill=mix(hx('#c89040'), B['glow'], 0.5 + 0.5 * pv))
        for tr in RINGS:
            a = lt - (tr - 0.35)
            if 0 <= a < 0.35:
                u = a / 0.35; d.rectangle([lerp(px, cx, u) - 1, lerp(py + 6, cy - 12, u) - 1, lerp(px, cx, u) + 1, lerp(py + 6, cy - 12, u) + 1], fill=B['glow'])
    for f in OUT_F: d.line(f.pts, fill=hx('#9a8a6a'), width=2)
    for tr in RINGS:                                                             # pulse rings: both sides together
        a = lt - tr
        if 0 <= a < 0.9:
            r = 14 + 16 * ease(a / 0.9); col = mix(hx('#fff4d8'), hx('#150e17'), a / 0.9)
            for cx, cy in CL: d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=2 if a < 0.3 else 1)
    fire = max([math.exp(-(lt - tr) * 8) for tr in RINGS if tr <= lt] + [0])
    for cx, cy in CL:
        for ox, oy in CL_OFF:
            x, y = cx + ox, cy + oy
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=mix(hx('#d8c8a0'), P['white'], fire), outline=hx('#6a5a40'))
            d.point((x, y), hx('#6a5030'))
    return wim

def sc_rhythm(lt, im, d):
    z = rh_z(lt); T = cam(z, R_C, R_C)
    brain_draw(im, T, z, R_C, R_C)
    arteries(d, T, z, lt + 18)
    sensors_draw(d, T, z, 5.0, pv_at(lt, [tr - 0.35 for tr in RINGS] + [-0.2]), inflight=False)
    if lt > 0.5: im.paste(dim_layer(im, lerp(1.0, 0.5, ease((lt - 0.5) / 0.5)))); d = ImageDraw.Draw(im)
    w = win_open(lt)
    if w > 0:
        x0, y0, x1, y1 = 135 - 55 * w, 285 - 60 * w, 135 + 55 * w, 285 + 60 * w
        m = Image.new("L", (LW, LH)); ImageDraw.Draw(m).rounded_rectangle([x0, y0, x1, y1], 4, fill=255)
        im.paste(window_layer(lt), (0, 0), m); d = ImageDraw.Draw(im)
        d.rounded_rectangle([x0 - 1, y0 - 1, x1 + 1, y1 + 1], 5, outline=P['ink'], width=1)
        d.rounded_rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], 6, outline=hx('#8a6a78'), width=1)
    if w >= 1:
        by = brake_y(lt)
        for k, f in enumerate(OUT_F):                                            # output toward the spinal cord / phrenic
            d.line([q for q in f.pts if q[1] > 346], fill=hx('#9a8a6a'), width=2)
            for tr in RINGS:
                s = (lt - tr - 0.05) * 110
                if 0 <= s <= f.L:
                    x, y = f.at(s); held = by is not None and y > by
                    d.rectangle([x - 1, y - 2, x + 1, y + 2], fill=mix(B['cream'], hx('#3a3030'), 0.7) if held else P['white'])
        if by is not None:                                                       # "hold" from the cortex, from above
            d.line([(135, 92), (135, by - 4)], fill=hx('#ff9a50'), width=2)
            for k in range(6):
                y = 92 + ((lt * 60 + k * 40) % max(1, by - 96))
                d.rectangle([134, y, 136, y + 3], fill=hx('#ffe0a0'))
            d.rectangle([101, by - 4, 169, by + 4], fill=P['ink'])
            d.rectangle([103, by - 3, 167, by + 3], fill=hx('#ff7a3a'))
            for x in range(108, 166, 8): d.line([x, by - 2, x + 3, by + 2], fill=hx('#ffc080'))
    return {}

# ================= BEAT 6/7: thorax, glottis inset, phrenic nerves, diaphragm =================
TH_Z, TH_C = 1.9, (135, 205)
TW_T = [0.6, 1.5, 2.2, 2.8, 3.3, 3.7]
def tw_val(lt):
    v = 0.0
    for i, t0 in enumerate(TW_T):
        a = lt - t0; amp = 1 + 0.2 * i / 5
        if 0 <= a < 0.12: v = max(v, amp * ease(a / 0.12))
        elif 0.12 <= a < 0.32: v = max(v, amp * (1 - ease((a - 0.12) / 0.2)))
    return v

PH = [[(126, 158), (124, 174), (126, 190), (128, 205), (126, 220)],     # viewer's left = person's right
      [(144, 158), (150, 172), (161, 182), (167, 196), (171, 210), (171, 222)]]     # viewer's right = person's left (over the left ventricle)
PH_FAN = [(106, 110, 115, 120), (163, 168, 173, 178)]
PH_ROOTS = [[((131, 151), (126, 158)), ((131, 165), (126, 160))], [((139, 151), (144, 158)), ((139, 165), (144, 160))]]
GL_C, GL_R = (205, 140), 38
AIR_PATHS = [Path(densify([(134, 152), (134, 197), (118, 212), (104, 226)], 1.0)),
             Path(densify([(134, 152), (134, 197), (154, 214), (168, 226)], 1.0))]

def glottis_img(op, r=GL_R):
    """larynx from ABOVE: epiglottis at the front (bottom), arytenoids at the back (top); op 1 = open V, 0 = one line"""
    S = 2 * r + 1; s = S / 120
    im = Image.new("RGB", (S, S), hx('#6a4038')); d = ImageDraw.Draw(im)
    L = lambda x, y: (x * s, y * s)
    for k, col in enumerate(('#7a4a42', '#8a5a52', '#946460')):                      # mucosa, lighter toward the middle
        e = 10 + k * 14; d.ellipse([L(e - 8, e - 14), L(128 - e, 132 - e)], fill=hx(col))
    d.rectangle([L(0, 0), L(120, 12)], fill=hx('#2e1418')); d.line([L(0, 13), L(120, 13)], fill=hx('#4a2226'))
    aL, aR = lerp(55, 42, op), lerp(65, 78, op)
    for p0, p1 in (((22, 92), (aL - 7, 20)), ((98, 92), (aR + 7, 20))):              # aryepiglottic folds (rim)
        d.line([L(*p0), L(*p1)], fill=hx('#b07a70'), width=max(2, int(5 * s)))
        d.line([L(p0[0], p0[1] - 2), L(p1[0], p1[1] - 2)], fill=hx('#d09a90'), width=1)
    for p0, p1 in (((54, 80), (aL - 4, 26)), ((66, 80), (aR + 4, 26))):              # ventricular (false) folds
        d.line([L(*p0), L(*p1)], fill=hx('#b47c78'), width=max(2, int(7 * s)))
    fold, foldH = hx('#e0c8c0'), hx('#fff0ea')
    if op > 0.15:
        d.polygon([L(60, 78), L(aL + 2, 24), L(aR - 2, 24)], fill=hx('#2e0e18'))     # the glottis (dark gap)
        d.polygon([L(60, 66), L(lerp(60, aL + 9, op), 36), L(lerp(60, aR - 9, op), 36)], fill=hx('#5a2434'))
        for yy in (44, 54):                                                             # tracheal rings deep down
            u = op * (78 - yy) / 56
            d.line([L(lerp(60, aL + 10, u), yy), L(lerp(60, aR - 10, u), yy)], fill=hx('#7a3a4a'))
    else:
        d.polygon([L(60, 78), L(aL, 22), L(aR, 22)], fill=fold)                        # folds pressed together: one line
    w = max(2, int(round(4 * s)))
    for ax in (aL, aR): d.line([L(60, 78), L(ax, 22)], fill=fold, width=w)
    d.line([L(60, 76), L(aL + 2, 24)], fill=foldH); d.line([L(60, 76), L(aR - 2, 24)], fill=foldH)
    for ax in (aL, aR):                                                                 # arytenoids (back), shaded
        d.ellipse([L(ax - 9, 11), L(ax + 9, 29)], fill=hx('#a08060'))
        d.ellipse([L(ax - 8, 11), L(ax + 7, 26)], fill=hx('#d0b098'))
        d.ellipse([L(ax - 5, 13), L(ax + 2, 19)], fill=hx('#ecd4c0'))
    d.ellipse([L(16, 82), L(104, 132)], fill=hx('#8a6450'))                             # epiglottis (front = bottom)
    d.ellipse([L(18, 84), L(102, 128)], fill=hx('#c9a48a'))
    d.ellipse([L(26, 96), L(94, 130)], fill=hx('#b08a70'))
    d.arc([L(20, 86), L(100, 124)], 195, 345, fill=hx('#ecd0b8'), width=2)
    d.ellipse([L(56, 92), L(64, 98)], fill=hx('#d8b498'))
    return im

def phrenic(d, T, cur, lt, pulse_times):
    for side in (0, 1):
        for p, q in PH_ROOTS[side]: d.line([T(p), T(q)], fill=B['phren'])
        end = PH[side][-1]
        fan = [(x, diaph_y(x, cur) + 1.5) for x in PH_FAN[side]]
        pts = [T(q) for q in PH[side]]
        d.line(pts, fill=P['ink'], width=3); d.line(pts, fill=B['phren'], width=1)
        for q in fan: d.line([T(end), T(q)], fill=B['phren'])
        pth = Path(PH[side] + [fan[1]])
        for ti in pulse_times:
            a = lt - (ti - 0.25)
            if 0 <= a <= 0.3:
                x, y = T(pth.at(pth.L * min(1.0, a / 0.25)))
                d.rectangle([x - 2, y - 2, x + 2, y + 2], fill=B['phren']); d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=P['white'])

def air_arrow(d, T, fill_u=0.0, stub=False, xmark=False, branch_u=0.0):
    sx, sy0 = T((134, 163)); _, sy1 = T((134, 190))
    grey = hx('#5a6478')
    shaft = [sx - 2, sy0, sx + 2, sy1 - 6]
    head = [(sx - 6, sy1 - 7), (sx + 6, sy1 - 7), (sx, sy1)]
    d.rectangle([shaft[0] - 1, shaft[1] - 1, shaft[2] + 1, shaft[3] + 1], fill=P['ink'])
    d.polygon([(sx - 7, sy1 - 8), (sx + 7, sy1 - 8), (sx, sy1 + 1)], fill=P['ink'])
    d.rectangle(shaft, outline=grey); d.polygon(head, outline=grey)
    if stub: d.rectangle([sx - 1, sy0 + 1, sx + 1, sy0 + 5], fill=hx('#9aa4b8'))
    if fill_u > 0:
        yb = lerp(sy0, sy1, fill_u)
        d.rectangle([sx - 2, sy0, sx + 2, min(yb, sy1 - 6)], fill=B['green2'])
        if fill_u >= 1: d.polygon(head, fill=B['green2'])
    if xmark:
        x, y = sx + 9, sy0 + 4
        d.line([x - 3, y - 3, x + 3, y + 3], fill=P['red'], width=2); d.line([x - 3, y + 3, x + 3, y - 3], fill=P['red'], width=2)
    if branch_u > 0:
        for path in ([(134, 197), (118, 212), (104, 226)], [(134, 197), (154, 214), (168, 226)]):
            pth = Path(path); n = pth.L * branch_u
            pts = [T(pth.at(s)) for s in np.arange(0, n, 1.0)] + [T(pth.at(n))]
            if len(pts) > 1: d.line(pts, fill=B['green2'], width=2)

def sc_thorax(lt, im, d, gasp=False):
    if not gasp:
        b, tw = 1.0, tw_val(lt); op = 0.0
    else:
        tw = 0.0; op = ease(lt / 0.2)
        if lt < 0.2: b = 1.0
        elif lt < 0.35: b = 1.0 - 0.08 * math.sin(math.pi * (lt - 0.2) / 0.15)    # small puff out first
        else: b = lerp(1.0, 1.65, eio((lt - 0.35) / 0.5))
    jit = 0.6 if tw > 0.4 else 0.0
    T, cur = body_draw_b(im, TH_Z, TH_C, b, 22 + lt, tw=tw, jit=jit, dimf=0.5, floats=False)
    d = ImageDraw.Draw(im)
    phrenic(d, T, cur, lt, [0.35] if gasp else TW_T)
    if not gasp:
        recent = [t0 for t0 in TW_T if 0 <= lt - t0 < 0.4]
        stub = any(0 <= lt - t0 < 0.15 for t0 in recent); xm = any(0.12 <= lt - t0 < 0.4 for t0 in recent)
        air_arrow(d, T, stub=stub, xmark=xm)
    else:
        air_arrow(d, T, fill_u=ease((lt - 0.3) / 0.45), branch_u=ease((lt - 0.75) / 0.45))
    lx, ly = T((136, 158))
    d.line([(GL_C[0] - GL_R + 2, GL_C[1] + 6), (lx + 3, ly)], fill=hx('#8a93a6'))
    d.rectangle([lx, ly - 2, lx + 3, ly + 1], outline=hx('#8a93a6'))
    if tw > 0.3:                                                     # both domes pull down (two chevrons each)
        for ax_ in (112, 162):
            x_, y_ = T((ax_, diaph_y(ax_, cur) + 5))
            for k in range(2):
                yy = y_ + 3 + k * 5
                d.line([(x_ - 4, yy), (x_, yy + 3), (x_ + 4, yy)], fill=hx('#f0a0c0'), width=1)
    if gasp and 0.3 <= lt < 1.5:                                     # air rush down the trachea into both lungs
        for k in range(18):
            pth = AIR_PATHS[k % 2]; sk = (lt - 0.3) * 95 - k * 5.5
            if 0 <= sk <= pth.L:
                x_, y_ = T(pth.at(sk)); o2dot(d, x_ + (k % 3 - 1) * 1.5, y_)
    put_inset(im, glottis_img(op), GL_C[0], GL_C[1], GL_R, hx('#e0c8c0'))
    return {"T": T, "cur": cur}

# ================= BEAT 8: zoom out to the resting silhouette (= frame 0) =================
def loop_state(lt):
    u = lt / 1.0
    if u >= 1.0: z, c = 1.0, BODY_C
    else:
        e = 1 - (1 - max(0.0, u)) ** 3
        z, c = lerp(2.2, 1.0, e), (135, lerp(212, 240, e))
    b = 0.0 if lt >= 1.3 else 1.65 * (1 - eio(lt / 1.3))
    return z, c, b

# ================= backdrops =================
LUNG_PAL = ([hx('#0f1a20'), hx('#111d24'), hx('#0d161b')], hx('#1d2a33'))
def bd_lung(tau):
    img = Image.fromarray(SG.mosaic(LUNG_PAL, dx=int(tau * 2) % LW)); d = ImageDraw.Draw(img)
    rr = random.Random(41)
    for i in range(30):                                     # far alveoli (small lit rings)
        x0, y0, r = rr.uniform(0, LW), rr.uniform(0, LH), rr.choice((4, 5, 6, 7))
        x = (x0 + tau * 2) % (LW + 20) - 10
        d.ellipse([x - r, y0 - r, x + r, y0 + r], outline=hx('#1a2a33')); d.point((x - r * 0.4, y0 - r * 0.5), hx('#24384a'))
    vessel_path(d, [(-10, 120), (40, 200), (20, 330), (60, 490)], 5, tau, 18, 10)
    vessel_path(d, [(280, 110), (240, 210), (262, 330), (230, 490)], 5, tau, 18, 10)
    return zone_dim_b(np.array(img))

def bd_tis(tau):
    img = Image.fromarray(SG.mosaic(MOS_WARM, dx=int(tau * 2) % LW)); d = ImageDraw.Draw(img)
    rr = random.Random(9)
    for i in range(22):
        x0, y0 = rr.uniform(0, LW), rr.uniform(0, LH)
        d.point(((x0 + tau * 3) % LW, (y0 + math.sin(tau * 0.5 + i) * 6) % LH), hx('#3a2230'))
    return zone_dim_b(np.array(img))

def bd_brain(tau):
    img = Image.fromarray(SG.mosaic(MOS_TUBE, dy=int(tau * 2) % LH)); d = ImageDraw.Draw(img)
    rr = random.Random(21)
    for i in range(14):                                     # dim neuron / glia icons
        x, y = rr.uniform(0, LW), rr.uniform(100, LH)
        x += math.sin(tau * 0.4 + i) * 2
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=hx('#2a2030'))
        for k in range(3): a = i + k * 2.1; d.line([x, y, x + math.cos(a) * 7, y + math.sin(a) * 7], fill=hx('#241a2a'))
    return zone_dim_b(np.array(img))

# ================= compositor =================
def draw_lo(name, lt):
    im = Image.new("RGB", (LW, LH), P['bg']); d = ImageDraw.Draw(im); d.fontmode = "1"
    info = {}
    if name == "hook":
        if lt < T_FLASH:
            z, c, u = dive_cam(lt)
            sc_body(im, lt, z, c, hook_b(lt), lt, streak=u)
            return compose(im, bd_body(lt), grid=True), info
        sc_alveolus(lt - 3.0, im, d)
        return compose(fade_top(im), bd_lung(lt - 3.0), grid=False), info
    if name == "loop":
        z, c, b = loop_state(lt)
        tau_l = round((lt - (SCN[-1][2] - SCN[-1][1] - 1 / FPS)) * FPS) / FPS   # == 0 on the last frame
        sc_body(im, 0.0, z, c, b, tau_l)
        return compose(im, bd_body(tau_l), grid=True), info
    if name == "alveolus": sc_alveolus(lt, im, d); back = bd_lung(lt)
    elif name == "acid": sc_acid(lt, im, d); back = bd_tis(lt)
    elif name == "sensor": sc_sensor(lt, im, d); back = bd_brain(lt)
    elif name == "rhythm": sc_rhythm(lt, im, d); back = bd_brain(5.0 + lt)
    elif name == "twitch": info = sc_thorax(lt, im, d); back = bd_body(22 + lt)
    else: info = sc_thorax(lt, im, d, gasp=True); back = bd_body(26 + lt)
    im = compose(fade_top(im), back, grid=False)
    draw_mini(im, name, lt)
    return im, info

def cap_alpha(name, lt):
    if name in WIPE_IN or name == "hook": return 1.0
    return ease(lt / 0.25)

MET_Y = 1450
def o2_meter(D, frac):
    meter(D, 150, MET_Y, 780, 44, frac, B['o2'], "")
    f = font(BIG); s = "O2: LOWER, NOT EMPTY"; top = f.getbbox(s)[1]
    D.rectangle([142, MET_Y - 62, 150 + f.getlength(s) + 8, MET_Y - 12], fill=P['ink'])
    D.text((150, MET_Y - 54 - top), s, font=f, fill=B['o2'])

def label2(D, x, y, lines, tx, ty, col, sz):
    """two-line label box (top at ty) with a leader from its lower-right corner to the low-res point (x, y)"""
    f = font(sz); w = max(f.getlength(t) for t in lines); lh = sz + 14
    x0, y0, x1, y1 = tx - w / 2 - 8, ty - 8, tx + w / 2 + 8, ty + lh * len(lines) - 8
    D.line([x * SC, y * SC, x1 - 6, y1 - 6], fill=col, width=3)
    D.rectangle([x * SC - 4, y * SC - 4, x * SC + 4, y * SC + 4], fill=col)
    D.rectangle([x0, y0, x1, y1], fill=P['ink'])
    for k, t in enumerate(lines):
        D.text((tx - f.getlength(t) / 2, ty + k * lh - f.getbbox(t)[1]), t, font=f, fill=col)

def tag_s(big, D, x, y, s, tx, ty, col, sz=LAB_SZ):
    """gum tag() with a size: label below its target, leader stops at the box"""
    box = (tx - 6, ty + 9, tx + 7, ty + 14)
    keep = big.crop(box) if y * SC < ty else None
    label(D, x, y, s, tx, ty, col, sz)
    if keep is not None: big.paste(keep, box[:2])

def render_scene(i, lt):
    name = SCN[i][0]
    im, info = draw_lo(name, lt)
    big = None
    if name == "hook" and lt >= T_FLASH:
        st = (lt - T_FLASH) / 0.35
        if st < 1:  # inside view settles from a punch-in, continuing the dive
            z = lerp(1.6, 1.0, 1 - (1 - st) ** 2)
            bw, bh = LW / z, LH / z
            l = max(0, min(LW - bw, AL_C[0] - bw / 2)); t = max(0, min(LH - bh, AL_C[1] - bh / 2))
            big = im.resize((W, H), Image.NEAREST, box=(l, t, l + bw, t + bh))
    if big is None: big = im.resize((W, H), Image.NEAREST)
    D = ImageDraw.Draw(big); D.fontmode = "1"
    a = cap_alpha(name, lt)
    if name == "alveolus":
        if lt > 0.3:
            tag_s(big, D, 130, 305, "AIR SAC", 620, 1330, hx('#a8e0f0'), BIG)
            label(D, 171, 262, "CAPILLARY", 760, 860, hx('#ff8a8a'), BIG)
        o2_meter(D, o2_frac(name, lt))
    elif name == "acid":
        hud_line(D, "EASY PHASE")
        tag_s(big, D, TIS_C[0], TIS_C[1] + TIS_R, "TISSUE CELL", 210, 1010, hx('#c8b0c0'), BIG)
        if lt > 0.9: label(D, CO2_GATE[0], CO2_GATE[1], "CO2", 120, 1290, B['co2'], BIG)
        if lt > 1.5: tag_s(big, D, H_CENTRE[0], H_CENTRE[1] + 4, "H+ = acid", 300, 1500, B['hp'], BIG)
    elif name == "sensor":
        hud_line(D, "EASY PHASE")
        show = lt < IN_OUT
        if 0.3 < lt and show: label2(D, 115, 253, ["CO2 / acid", "sensors"], 200, 700, B['glow'], SM)
        if FL_T0 + 0.25 <= lt and show:
            label(D, FL_C[0] + 4, FL_C[1] - 14, "BRAIN FLUID", 768, 1170, hx('#8ac0c8'), SM)
            tag_s(big, D, FL_C[0] - 28, FL_C[1] + 20, "BLOOD", 700, 1580, hx('#ff8a8a'), SM)
        if CA_T0 + 0.25 <= lt and show:
            caps = font(SM); s = "EXTRA SENSOR"; w = caps.getlength(s)                 # plain title under the inset
            D.rectangle([232 - w / 2 - 8, 1580 - SM - 2, 232 + w / 2 + 8, 1588], fill=P['ink'])
            D.text((232 - w / 2, 1580 - SM), s, font=caps, fill=B['cabody'])
            label(D, 57, 328, "CAROTID BODY", 220, 1130, B['cabody'], SM)               # leader comes down the open V
            label(D, 106, 269, "NERVE IX", 170, 985, B['cream'], SM)
    elif name == "rhythm":
        hud_line(D, "EASY PHASE")
        if lt > 1.1: tag(big, D, CL[1][0] + 12, CL[1][1], "RHYTHM: still on", 700, 1560, P['green'])
        if lt > 1.75: label(D, 101, BRAKE_Y + 1, "YOU: HOLD", 170, 1300, hx('#ff9a50'), LAB_SZ)
    elif name in ("twitch", "gasp"):
        T, cur = info["T"], info["cur"]
        col = P['amber'] if name == "twitch" and 0.3 < lt < 0.7 else P['white']
        hud_line(D, "STRUGGLE PHASE", col)
        if name == "twitch" or lt < 0.2:
            tag(big, D, GL_C[0], GL_C[1] + GL_R, "GLOTTIS SHUT", 820, 790, hx('#e0c8c0'))
        else:
            tag(big, D, GL_C[0], GL_C[1] + GL_R, "GLOTTIS OPEN", 820, 790, B['green2'])
        ax, ay = T((134, 163))
        label(D, ax, ay - 1, "AIR IN", ax * SC, 500, hx('#c8d0dc'), BIG)     # straight up, above the nerves
        dx, dy = T((170, diaph_y(170, cur) + 1))
        tag(big, D, dx, dy + 2, "DIAPHRAGM", 760, 1320, hx('#f0a0c0'))
        if name == "twitch":
            px, py = T((124.5, 182))
            label(D, px, py, "PHRENIC NERVE", 260, 640, B['phren'], SM)
        else:
            o2_meter(D, o2_frac(name, lt))
            if lt >= 1.0:
                f = font(48); tx = "ALARM, NOT EMPTY"; w = f.getlength(tx); top = f.getbbox(tx)[1]
                x0, y0 = W / 2 - w / 2 - 24, 1500
                edge = P['white'] if lt < 1.1 else P['amber']
                D.rectangle([x0, y0, x0 + w + 48, y0 + 72], fill=P['ink'], outline=edge, width=6)
                D.text((x0 + 24, y0 + 21 - top), tx, font=f, fill=P['amber'])
    elif name == "loop":
        if lt < 1.0: hud_line(D, "STRUGGLE PHASE")
    caption(D, CAP[name], a, sz=CAP_SZ, hl=HL)
    if name == "hook" and lt >= T_FLASH:
        n = int((lt - T_FLASH) * FPS + 1e-6)
        fl = {0: 1.0, 1: 1.0, 2: 0.75, 3: 0.5, 4: 0.25}.get(n, 0.0)
        if fl > 0: big = Image.blend(big, Image.new("RGB", big.size, (255, 255, 255)), fl)
    return big

def which(t):
    for i, (n, a, b) in enumerate(SCN):
        if a <= t < b: return i
    return len(SCN) - 1

EARLY, LEAD = {"acid", "sensor", "twitch"}, 0.2   # these wipes start LEAD s before the beat boundary
def frame(t):
    i = which(t)
    name, a, b = SCN[i]
    lt = t - a
    if i + 1 < len(SCN) and SCN[i + 1][0] in EARLY and t >= SCN[i + 1][1] - LEAD:
        i, name, lt = i + 1, SCN[i + 1][0], t - SCN[i + 1][1]          # new scene at negative local time
    lead = LEAD if name in EARLY else 0.0
    big = render_scene(i, lt)
    if name in WIPE_IN and lt + lead < WIPE:
        pn, pa, pb = SCN[i - 1]
        prev = render_scene(i - 1, pb - pa + lt)
        yl = int(eio((lt + lead) / WIPE) * LH) * SC
        if yl >= H - 40: return big
        prev.paste(big.crop((0, 0, W, yl)), (0, 0))
        D = ImageDraw.Draw(prev)
        D.rectangle([0, yl - 4, W, yl + 3], fill=P['white'])
        D.rectangle([0, yl + 4, W, yl + 7], fill=B['o2'])
        big = prev
    return big

# timing hooks for the audio script (scene-local seconds)
def twitch_times(): return list(TW_T)
def ping_times(): return list(PINGS)
def ring_times(): return list(RINGS)
def hplus_times(): return list(H_POPS)
