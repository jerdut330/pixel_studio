"""04 Brain freeze (ice cream too fast), 45 s -- scenes, timeline, overlays, frame(t).
Copied from the breath2 structure. Reuses lib.py, avatar.py (variant A; new poses/expressions added there),
scenes_gum / scenes_breath / scenes_breath2 helpers (read-only). Anatomy follows out/brainfreeze/anatomy_brief.md:
front view, person's left = viewer's right; every head structure is in avatar world coords (BODY_C (135,240))
pushed through the scene camera T = cam(z, c)."""
from lib import *
import scenes_gum as SG
import scenes_breath as SB
import scenes_breath2 as S2
import avatar as AV
from scenes_gum import BAYER4, YY, XX, compose, floaters, bd_body, BODY_FILL, BODY_LINE
from scenes_breath import cam, cam_inv, erode, pmask, emask, fade_top, dim_layer, BAYF
from scenes_breath2 import lab, BIG, SM, grid_world, _masked
from kit import F, FGP, LBIG, LSM, View, _keys, cell_col, dimm, dith, fg_particles, hsh, pl2, shade4, tint, vor   # moved to kit.py

TOTAL = 45.0
SCN = [("hook", 0.0, 5.0), ("palate", 5.0, 9.0), ("endings", 9.0, 13.0), ("route", 13.0, 17.5),
       ("brain", 17.5, 23.5), ("artery", 23.5, 28.5), ("truth", 28.5, 36.0), ("warm", 36.0, 40.0),
       ("out", 40.0, 44.0), ("end", 44.0, 45.0)]
WIPE_IN = {"route", "brain", "artery", "truth", "warm", "out"}   # slice wipes; hook->palate = flash; palate->endings = dither
DISSOLVE_IN = {"endings"}
WIPE = 0.5
START = {n: a for n, a, _ in SCN}

def hc(h): return hx(h)
YEL = hc('#ffd84a')
BRAIN_R = (hx('#2a141e'), hx('#4a2a3a'), hx('#7a4a5a'), hx('#a8707a'), hx('#c88a90'))
BRAIN_HI = hx('#e4aaa8')
TEMP_R = (hx('#2a141e'), hx('#46283a'), hx('#704458'), hx('#9a6674'), hx('#b88088'))
BONE_R = (hx('#3a332b'), hx('#6a5f52'), hx('#a89a84'), hx('#cfc2a8'), hx('#ece2cc'))
PAL_R = (hx('#4a1a26'), hx('#8c4252'), hx('#b05c68'), hx('#c06a72'), hx('#e08a90'))
TONG_R = (hx('#4a1820'), hx('#7a2a3a'), hx('#a8424e'), hx('#c8606a'), hx('#e0828a'))
MUS_R = (hx('#24121a'), hx('#3e1e26'), hx('#4e262e'), hx('#5e3038'), hx('#6e3a42'))
TOOTH_R = (hx('#6a6458'), hx('#bdb6a6'), hx('#dcd6c8'), hx('#f3efe6'), hx('#ffffff'))
STEM_R = (hx('#3a2830'), hx('#6a5260'), hx('#8a6a78'), hx('#a8868f'), hx('#c8a4b0'))
CBL_R = (hx('#1e1218'), hx('#3a2230'), hx('#4c2c3e'), hx('#5e3a4c'), hx('#704a5c'))

# ============================== captions (global time) ==============================
CAPS = [(0.6, 4.2, ["Ice cream hurts your **head**.", "Your brain can't feel pain."]),
        (5.2, 8.9, ["Cold hits the **roof**", "of your mouth."]),
        (9.5, 13.0, ["Nerve **endings** there", "shout: it's **freezing**!"]),      # in after the dissolve (3.5 s)
        (13.5, 17.2, ["The signal rides the", "face's main **nerve**."]),          # in after the slice wipe
        (17.7, 23.3, ["**Wrong caller ID**: the", "brain says \"forehead\"."]),
        (23.7, 28.3, ["Head vessels may **widen** too.", "Experts still **debate** it."]),
        (28.6, 32.3, ["Nothing **froze** in your head.", "Brain tissue feels no pain."]),
        (32.4, 36.0, ["The **alarm** starts in your", "mouth, not the brain."]),
        (36.2, 39.9, ["Tongue on the **roof** of your", "mouth can **help**."]),
        (40.3, 44.0, ["Next bite? Go **slow**."])]
CAP_GY = 196                       # glyph top of line 1 (full res); HUD/dots/meter sit above it
CAP_MAXW = 1010

def _segs(s):
    return [(p, YEL if k % 2 else P['white']) for k, p in enumerate(s.split("**")) if p]

def cap_size(lines):
    for sz in (56, 48):
        if all(font(sz).getlength(l.replace("**", "")) <= CAP_MAXW for l in lines): return sz
    return 40

def draw_captions(D, t):
    for t0, t1, lines in CAPS:
        if t0 <= t < t1:
            a = min(ease((t - t0) / 0.15), ease((t1 - t) / 0.2))
            sz = cap_size(lines); f = font(sz); top = f.getbbox("A")[1]; ch = f.getbbox("A")[3] - top
            for k, s in enumerate(lines):
                y = CAP_GY + k * (ch + 22) - top
                segs = _segs(s); w = sum(f.getlength(p) for p, _ in segs); x = W / 2 - w / 2
                for p, col in segs:
                    c = mix(P['bg'], col, a) if a < 1 else col
                    D.text((x, y), p, font=f, fill=c, stroke_width=7, stroke_fill=P['ink'])
                    x += f.getlength(p)

# ============================== stage HUD + progress dots + meter ==============================
STAGES = [(5.0, 9.0, "COLD HITS", hx('#8fe6ff')), (9.0, 17.5, "SIGNAL", hx('#ffe066')),
          (17.5, 28.5, "PAIN PEAK", hx('#ff9a2e')), (28.5, 36.0, "THE TRUTH", hx('#7de0a8')),
          (36.0, 41.5, "WARM-UP", hx('#ff9a9a'))]
BEATS = [b for _, b, _ in SCN[:9]]  # beat starts (9 story beats; beat 10 = the loop frame)

def hud_alpha(t):
    if t < 5.0: return 0.0
    if t < 5.3: return ease((t - 5.0) / 0.3)
    if t >= 40.3: return max(0.0, 1 - ease((t - 40.3) / 0.9))
    return 1.0

def draw_hud(D, t):
    a = hud_alpha(t)
    if a <= 0.01: return
    st = next((s for s in STAGES if s[0] <= t < s[1]), STAGES[-1])
    col = st[3]
    if t - st[0] < 0.5: col = mix(P['white'], col, ease((t - st[0]) / 0.5))       # flash white on a new phase
    col = mix(P['bg'], col, a)
    x, y = 50, 30
    for ox in (0, 20):
        D.polygon([(x + ox - 2, y - 3), (x + ox + 18, y + 14), (x + ox - 2, y + 31)], fill=P['ink'])
        D.polygon([(x + ox, y), (x + ox + 15, y + 14), (x + ox, y + 28)], fill=col)
    f = font(48); top = f.getbbox(st[2])[1]
    D.text((x + 50, y - top), st[2], font=f, fill=col, stroke_width=4, stroke_fill=P['ink'])
    cur = max(i for i, b in enumerate(BEATS) if b <= t)                           # progress dots, one per beat
    for i in range(len(BEATS)):
        dx = x + i * 26; dy = 76
        pc = next((s[3] for s in STAGES if s[0] <= BEATS[i] < s[1]), P['dim'])
        if i < cur: c, r = mix(P['bg'], pc, 0.75 * a), 6
        elif i == cur: c, r = mix(P['bg'], P['white'] if (t * 2) % 1 < 0.5 else pc, a), 8
        else: c, r = mix(P['bg'], hx('#3a4252'), a), 5
        D.rectangle([dx - r - 2, dy + 8 - r - 2, dx + r + 2, dy + 8 + r + 2], fill=P['ink'])
        D.rectangle([dx - r, dy + 8 - r, dx + r, dy + 8 + r], fill=c)

def pain_frac(t):
    if t < 9.0: return 0.0
    if t < 13.0: return 0.45 * ease((t - 9.2) / 3.6)
    if t < 17.5: return lerp(0.45, 0.88, ease((t - 13.0) / 4.3))
    if t < 18.0: return lerp(0.88, 1.0, ease((t - 17.5) / 0.5))
    if t < 36.0: return 1.0
    return lerp(1.0, 0.08, ease((t - 36.2) / 3.4))

def draw_meter(D, t):
    a = hud_alpha(t)
    if a <= 0.01: return
    x, y, w, h = 50, 136, 420, 34
    f = font(40); top = f.getbbox("P")[1]
    D.text((x, 104 - top), "PAIN SIGNAL", font=f, fill=mix(P['bg'], hx('#ffc890'), a), stroke_width=4, stroke_fill=P['ink'])
    D.rectangle([x, y, x + w, y + h], fill=P['ink'], outline=mix(P['bg'], P['dim'], a), width=3)
    fr = pain_frac(t)
    full = 17.5 <= t < 36.0
    puls = 0.5 + 0.5 * math.sin(2 * math.pi * 2.0 * t) if full else 0.0
    c = mix(F['pain'], hx('#ffe0a0'), 0.35 * puls)
    fw = int((w - 12) * fr)
    if fw > 0:
        D.rectangle([x + 6, y + 6, x + 6 + fw, y + h - 6], fill=mix(P['bg'], c, a))
        D.rectangle([x + 6, y + 6, x + 6 + fw, y + 11], fill=mix(P['bg'], mix(c, (255, 255, 255), 0.4), a))
    for k in range(1, 4):                                                       # tick marks, no numbers
        D.line([x + w * k / 4, y + h - 8, x + w * k / 4, y + h - 4], fill=mix(P['bg'], P['dim'], a), width=2)

# ============================== mini-map ==============================
MINI_ICON = AV.mini_icon("A", 0.0, False)
MINI_POS = (6, 88)
GLOW = hx('#ffd070')
MK = {"mouth": (135, 144), "base": (147, 134), "brain": (135, 114)}

def mini_mark(name, lt):
    if name in ("palate", "endings", "warm"): return MK["mouth"]
    if name == "route":
        u = ease((lt - 0.5) / 3.5); return (lerp(135, 147, u), lerp(144, 134, u))
    return MK["brain"]

def draw_mini(im, name, lt):
    d = ImageDraw.Draw(im)
    x0, y0 = MINI_POS
    d.rectangle([x0 - 2, y0 - 2, x0 + AV.MINI_W + 1, y0 + AV.MINI_H + 1], fill=P['ink'], outline=BODY_LINE)
    im.paste(MINI_ICON, MINI_POS)
    mx, my = AV.mini_xy(*mini_mark(name, lt))
    px, py = x0 + int(math.floor(mx - 0.5)), y0 + int(math.floor(my - 0.5))
    per = 1.0
    r = 2 + int(((lt % per) / per) * 3)
    d.ellipse([px + 0.5 - r - 1, py + 0.5 - r - 1, px + 1.5 + r, py + 1.5 + r], outline=P['ink'])
    d.ellipse([px + 0.5 - r, py + 0.5 - r, px + 0.5 + r, py + 0.5 + r], outline=GLOW if r < 4 else mix(GLOW, P['ink'], 0.4))
    d.rectangle([px - 1, py - 1, px + 2, py + 2], fill=P['ink'])
    d.rectangle([px, py, px + 1, py + 1], fill=P['white'] if (lt % per) < per / 2 else GLOW)

# ============================== avatar cameo (beats 2-8, top-right) ==============================
for _e in ("neutral", "wince", "strain", "puzzled", "relieved"):
    _x = AV.EXPRESSIONS[_e]
    AV.EXPRESSIONS.setdefault(_e + "_blink", ("closed",) + _x[1:])           # runtime-only blink twins
CAMEO_BOX = (199, 88, 267, 160)          # canvas; above y 225 (safe zone), clear of captions and the mini-map
CAMEO_CROP = (102, 88)

def cameo_expr(t):
    if t < 7.2: e = "neutral"
    elif t < 13.0: e = "wince"
    elif t < 28.5: e = "strain"
    elif t < 36.0: e = "puzzled"
    else: e = "relieved"
    if e in ("neutral", "puzzled", "relieved") and AV.idle_blink(t, 2.9, 0.14, 0.6): e += "_blink"
    return e

def cameo_alpha(t):
    if t < 5.5 or t >= 40.0: return 0.0
    return min(ease((t - 5.5) / 0.5), ease((40.0 - t) / 0.4))

def draw_cameo(im, t):
    a = cameo_alpha(t)
    if a <= 0: return
    e = cameo_expr(t)
    sw = AV.EXPRESSIONS[e][5]
    S = AV.avatar_sprite("A", e, 0.0, AV._q(t) if sw else 0.0)
    x0, y0, x1, y1 = CAMEO_BOX
    w, h = x1 - x0, y1 - y0
    cx, cy = CAMEO_CROP
    por = np.empty((h, w, 3), np.uint8); por[:] = hx('#121824')
    gy, gx = np.mgrid[0:h, 0:w]
    por[((gx + cx) % 10 == 0) | ((gy + cy) % 10 == 0)] = hx('#18202e')
    rgb = S.rgb[cy:cy + h, cx:cx + w].copy(); body = S.body[cy:cy + h, cx:cx + w]
    if e.startswith(("wince", "strain")):                                    # faint cold tint (no red blush)
        rgb[body] = (rgb[body] * 0.9 + np.array(F['frostR']) * 0.1).astype(np.uint8)
    por[body] = rgb[body]
    bg = np.array(P['bg'], float)
    por = (bg + (por.astype(float) - bg) * 0.9).astype(np.uint8)
    m = Image.new("L", (w, h)); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 7, fill=255)
    pim = Image.fromarray(por)
    d = ImageDraw.Draw(pim); d.rounded_rectangle([0, 0, w - 1, h - 1], 7, outline=mix(BODY_LINE, P['bg'], 0.15))
    base = im.crop((x0 - 1, y0 - 1, x1 + 1, y1 + 1))
    fr = base.copy(); fd = ImageDraw.Draw(fr); fd.rounded_rectangle([0, 0, w + 1, h + 1], 8, fill=P['ink'])
    fr.paste(pim, (1, 1), m)
    im.paste(Image.blend(base, fr, a), (x0 - 1, y0 - 1))


# ============================== world view + texture helpers ==============================







def blob_cells(a, v, pts, cols, r=0.32):
    """tiny biconcave red cells at world points (rim + paler centre when big enough)"""
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    R = max(0.8, r * v.z)
    for (x, y), c in zip(pts, cols):
        X, Y = v.T((x, y))
        d.ellipse([X - R, Y - R * 0.8, X + R, Y + R * 0.8], fill=mix(c, P['ink'], 0.3))
        if R >= 2.2:
            d.ellipse([X - R + 1, Y - R * 0.8 + 1, X + R - 1, Y + R * 0.8 - 1], fill=c)
            d.point((X, Y), mix(c, (255, 255, 255), 0.3))
    a[:] = np.array(im)


def pth(pts, step=0.25): return Path(densify(pts, step))

# ============================== HEAD ANATOMY (avatar world coords, anatomy brief sec. 1) ==============================
HEAD_E = (135, 124, 24, 27)                    # head ellipse (111,97)-(159,151)
CR_O, CAV = (135, 120.5, 22, 22.5), (135, 120.5, 19, 19.5)
def mir(pts): return [(270 - x, y) for x, y in pts]
def _smooth_closed(pts, n=6): return smooth_path(pts + pts[:2], n).pts[n:-1]
HEM_L = _smooth_closed([(135, 102), (128, 101), (121, 104), (117, 111), (116, 119), (118, 127), (122, 132), (128, 133),
                        (133, 130), (135, 124)])
TEMP_L = _smooth_closed([(116, 121), (127, 123), (131, 130), (127, 133), (121, 132), (117, 127)])
LAT_FISS_L = [(117, 121), (122, 121.6), (127, 123)]
SPH_BODY = [(127, 128.5), (143, 128.5), (144, 133.5), (126, 133.5)]
NASAL = [(129, 133.5), (141, 133.5), (142.6, 139.2), (127.4, 139.2)]
SINUS_L = (125.2, 138.4, 4.3, 3.4)
JAW = AV.JAW
def pal_top(x): return 139 + 3 * ((np.clip(np.abs(np.asarray(x, float) - 135), 0, 13.5)) / 13) ** 2
# arteries (brief sec. 1): ICA -> A1 -> ACA (paired, x 134.2/135.8) + ACom; MCA out through the lateral fissure, fan up
ICA_L = [(125.5, 152), (125.5, 140), (125.0, 133), (125.2, 127), (125.5, 124)]
A1_L = [(125.5, 124), (130, 123.7), (134.2, 123)]
ACA_L = [(134.2, 123), (134.2, 112), (134.2, 104)]
MCA_L = [(125.8, 124), (122.5, 122.6), (119, 121)]
MCA_BR_L = [[(119, 121), (117.4, 116), (117.6, 111), (119.4, 106)], [(119.6, 121.2), (120.8, 116.5), (122.6, 111.5), (124.4, 107.5)],
            [(118.6, 121.4), (116.4, 119), (116.0, 115)]]
MMA_L = [[(117.8, 128), (117.2, 121), (117.9, 114), (120.2, 107)], [(117.3, 119), (119.0, 115.5)], [(117.9, 113), (116.9, 108.5)]]
# nerve V2 route (brief): palate shelf -> canal -> foramen rotundum -> ganglion -> sensory root -> pons side
NV_R = [(139.0, 142.4), (141.5, 142.9), (144, 143.0), (145.4, 141.0), (146, 139), (147.4, 137.2), (148, 136), (148.2, 134.6),
        (148, 133)]
ROOT_R = [(148, 133), (147.2, 131.4), (145.2, 130.2), (143, 129.4)]
GANG_R = (148, 131.6, 1.45, 1.05)
PONS_E = (135, 131, 7.8, 4.0)                   # brief: pons bulge x127-143, y127-135 (ghosted over the cerebrum, behind it)
SROOT_R = [(147.2, 131.5), (145.2, 130.3), (143.2, 129.8), (141.6, 129.9)]    # short, thick sensory root: ganglion -> pons side
PONS_IN_R = [(141.6, 129.9), (139.8, 130.3), (138.0, 130.6)]                 # pulses run on into the pons and meet there
NERVE_FULL_R = pth(NV_R + ROOT_R[1:2] + SROOT_R[1:] + PONS_IN_R[1:], 0.2)
NERVE_FULL_L = pth(mir(NV_R + ROOT_R[1:2] + SROOT_R[1:] + PONS_IN_R[1:]), 0.2)
PAL_FIB_R = [[(144, 143.0), (141, 143.4), (138.5, 142.6)], [(144.2, 143.3), (142.5, 144.0), (140, 143.9)], [(144.5, 143.4), (146.5, 144.4)]]
FORE = (135, 107)                               # forehead zone centre (V1 territory, symbolic lit band)
THAL = [(133, 117, 2.0, 3.0), (137, 117, 2.0, 3.0)]

def st_def(**kw):
    s = dict(t=0.0, tissue=True, face="coronal", brain=1.0, mening=True, art=1, part=0.0, tongue=150.0, frost=0.0,
             scoop=None, nerve=0.0, pulses=(), fore=0.0, thal=0.0, sph=True, lower=1.0, window=0.0, cap=1.0, ping=None,
             swell=0.0, flow=1.0, warm=0.0, bright=1.0, sparks=())
    s.update(kw); return s

def tissue_fill(a, v, st):
    """deep soft tissue behind everything: muscle fibres + fat lobules + fine capillaries (dim)"""
    WX, WY = v.WX, v.WY
    f = np.sin(WY * 2.1 + 0.9 * np.sin(WX * 0.55) + 0.4 * np.sin(WX * 1.7))
    shade4(a, np.ones((LH, LW), bool), MUS_R, 0.45 + 0.28 * f, outline=False)
    d1, gap, cid = vor(WX, WY, 2.6, 4.0)
    fat = (cid > 0.55) & (np.abs(WX - 135) > 14)
    a[fat] = hx('#4a3a2a'); a[fat & (gap < 0.09)] = hx('#2a1e18'); a[fat & (d1 < 0.18)] = hx('#5a4836')
    if v.z >= 4:
        cap = np.abs(np.sin(WX * 0.9 + 2.0 * np.sin(WY * 0.5)) * np.sin(WY * 0.7 + 1.5 * np.sin(WX * 0.4))) < 0.025
        a[cap] = hx('#5a1e2a')
    dimm(a, np.ones((LH, LW), bool), 0.75)

def hair_zone(a, v):
    WX, WY = v.WX, v.WY
    hz = v.ell(135, 113, 28.5, 28.5) & ~v.ell(*HEAD_E) & (WY < 122)
    if not hz.any(): return
    st_ = np.abs(np.sin(WX * 2.3 + 2 * np.sin(WY * 0.5))) < 0.12
    a[hz] = hx('#1e1b30'); a[hz & st_] = hx('#2e2a48')

def skull(a, v, st):
    WX, WY = v.WX, v.WY
    head = v.ell(*HEAD_E) | v.poly(JAW)
    ro = v.ell(*CR_O); cav = v.ell(*CAV) & (WY < 135 + 3 * np.clip(1 - np.abs(WX - 135) / 8, 0, 1))
    scalp = head & ~ro & (WY < 128)
    shade4(a, scalp, (hx('#4a2630'), hx('#a8604c'), hx('#c27a62'), hx('#d89070'), hx('#e6a483')), 0.75 - 0.5 * (WY - 97) / 30)
    bone = ro & ~cav & (WY < 136)
    rr = np.hypot((WX - CR_O[0]) / CR_O[2], (WY - CR_O[1]) / CR_O[3])
    dep = (1 - rr) * 22                                   # world px under the outer bone surface
    shade4(a, bone, BONE_R, 0.85 - 0.4 * (WY - 98) / 38, outline=False)
    if v.z >= 3:                                          # diploe: spongy middle between two tables
        dip = bone & (dep > 0.75) & (dep < 2.25)
        d1, gap, cid = vor(WX, WY, 0.45, 9.0)
        a[dip & (d1 < 0.32)] = BONE_R[1]; a[dip & (d1 < 0.16)] = hx('#5a3a30')
        a[bone & (np.abs(dep - 0.4) < 0.18)] = BONE_R[4]
    a[bone & ~erode(bone)] = BONE_R[0]
    return head, ro, cav, bone

def meninges(a, v, st, cav):
    WX, WY = v.WX, v.WY
    rr = np.hypot((WX - CAV[0]) / CAV[2], (WY - CAV[1]) / CAV[3])
    d = (1 - rr) * 19
    a[cav] = F['csf']
    if v.z >= 3:
        tr = cav & (hsh(np.floor(WX * 3), np.floor(WY * 3), 2.0) > 0.86)
        a[tr] = hx('#2e5462')                                                 # arachnoid trabeculae
    dura = cav & (d < 0.8)
    a[dura] = F['dura']; a[dura & (d < 0.25) & (WY < 120)] = F['duraL']
    for br in MMA_L:                                                          # middle meningeal vessels on the dura (dim)
        for pts in (br, mir(br)):
            m = v.line(pts, 0.32) & cav & (d < 1.2)
            a[m] = hx('#5a2232')
    sin_ = v.poly([(133.6, 100.6), (136.4, 100.6), (135, 103.4)])
    a[sin_] = F['sinus']; a[sin_ & ~erode(sin_)] = hx('#3a1420')
    return d

def brain(a, v, st, cav):
    WX, WY = v.WX, v.WY
    po = st['part']
    k = st['brain']
    # brainstem + cerebellum ghosts (behind)
    stem = (v.ell(135, 131, 8.2, 4.4) | ((np.abs(WX - 135) < 4) & (WY > 118) & (WY < 143))) & (WY < 143)
    if stem.any():
        shade4(a, stem, STEM_R, 0.8 - 0.45 * np.clip(np.abs(WX - 135) / 8, 0, 1) ** 2 - 0.3 * np.clip((WY - 135) / 8, 0, 1))
        pons = v.ell(135, 131, 8.2, 4.4)
        a[pons & (np.abs(np.sin(WY * 3.3)) < 0.18)] = STEM_R[1]                # transverse fibres
        a[stem & (np.abs(WX - 135) < 0.2) & (WY > 127)] = STEM_R[1]            # basilar groove
        fade = stem & (WY > 136)
        dimm(a, fade, 0.6)
    cb = (v.ell(125.5, 134.5, 7.5, 4.8) | v.ell(144.5, 134.5, 7.5, 4.8)) & ~v.ell(135, 131, 8.2, 4.4)
    if cb.any():
        shade4(a, cb, CBL_R, 0.7 - 0.4 * (WY - 130) / 9)
        a[cb & erode(cb) & (np.abs(np.sin(WY * 3.0 + 0.6 * np.sin(WX * 0.8))) < 0.3)] = hx('#24141c')
        dimm(a, cb, 0.7)
    # hemispheres
    f = (np.sin(WX / 0.9 + 2.4 * np.sin(WY / 2.0) + 1.2 * np.sin(WY / 0.9 + WX / 3.1))
         + 0.8 * np.sin(WY / 0.8 + 2.0 * np.sin(WX / 1.5)))                  # worm-like gyri (world-locked)
    g = np.sqrt(np.clip(np.abs(f) / 1.2, 0, 1))
    hems = np.zeros((LH, LW), bool)
    inb = (1 - np.hypot((WX - CAV[0]) / CAV[2], (WY - CAV[1]) / CAV[3])) * 19 >= 1.3     # brain stays inside dura + CSF
    for pts, dx in ((HEM_L, -po), (mir(HEM_L), po)):
        hm = v.poly([(x + dx, y) for x, y in pts]) & inb
        hems |= hm
        nx = np.clip(np.abs(WX - 135 - dx) / 19, 0, 1)
        vv = 0.42 + 0.55 * g - 0.3 * np.clip((WY - 101) / 33, 0, 1) - 0.3 * nx ** 2
        shade4(a, hm, BRAIN_R, vv, outline=False)
        if v.z >= 2.5:
            a[hm & erode(hm) & (np.abs(f) > 1.55) & (WY < 122)] = BRAIN_HI       # gyral crowns
    sul = hems & (np.abs(f) < (0.2 if v.z < 4 else 0.13))
    a[sul] = F['sulc']
    if v.z >= 4:
        sul2 = hems & (np.abs(f) >= 0.13) & (np.abs(f) < 0.26) & (f < 0)         # shadowed lip of each sulcus
        a[sul2] = BRAIN_R[1]
        pial = np.abs(np.sin(WX / 2.6 + 2.2 * np.sin(WY / 3.4)) * np.sin(WY / 2.2 + 1.7 * np.sin(WX / 3.0))) < 0.03
        a[hems & pial & ~st.get('nopial', np.zeros_like(hems))] = F['pialv']
    if v.z >= 9:                                                                 # capillary nets on the folds
        cn = hems & (np.abs(np.sin(WX * 3.1 + 2 * np.sin(WY * 1.3)) * np.sin(WY * 2.7 + 2 * np.sin(WX * 1.1))) < 0.03)
        a[cn] = hx('#8a3a48')
    # temporal lobes (lower sides), darker, horizontal gyri, lateral fissure above
    f2 = np.sin(WY / 0.75 + 1.6 * np.sin(WX / 1.6) + 0.8 * np.sin(WX / 0.7 + WY / 2.0))
    for pts, dx in ((TEMP_L, -po), (mir(TEMP_L), po)):
        tm = v.poly([(x + dx, y) for x, y in pts]) & inb
        shade4(a, tm, TEMP_R, 0.35 + 0.5 * np.sqrt(np.abs(f2)) - 0.3 * np.clip((WY - 121) / 12, 0, 1), outline=False)
        a[tm & (np.abs(f2) < 0.15)] = F['sulc']
    for pts, dx in ((LAT_FISS_L, -po), (mir(LAT_FISS_L), po)):
        a[v.line([(x + dx, y) for x, y in pts], 0.4) & hems] = F['fiss']
    # outlines: pia (pink) hugging the surface, dark fissure
    edge = hems & ~erode(hems)
    a[edge] = F['pia'] if v.z >= 4 else BRAIN_R[0]
    gap = (np.abs(WX - 135) <= 0.8 + po) & cav & (WY < 125)
    a[gap & ~hems] = F['fiss']
    if k < 1: dimm(a, hems | stem | cb, k)
    return hems, f

def falx(a, v, st, cav, hems):
    WX, WY = v.WX, v.WY
    po = st['part']
    sheet = cav & (np.abs(WX - 135) <= max(0.25, po + 0.35)) & (WY < 121) & (WY > 101) & ~hems
    if po > 0.05:
        g = 0.5 + 0.5 * np.sin(WY * 1.2 + WX * 0.3)
        shade4(a, sheet, (hx('#34302e'), hx('#5a5452'), hx('#726a68'), hx('#8a8280'), hx('#a49c98')), 0.35 + 0.3 * g, outline=False)
        a[sheet & (np.abs(np.sin(WY * 2.2 + WX * 1.1)) < 0.08)] = hx('#4a4442')       # collagen streaks (pale warm slate, not a vessel)
    else:
        a[sheet & (np.abs(WX - 135) < 0.2)] = hx('#5e6e8c')

def vessel(a, v, pts, w, t, speed, n, u0=0.4, u1=1.0, lit=1.0, cells=True):
    """artery: dark wall, red lumen, top-left highlight, red cells flowing along pts"""
    wall = v.line(pts, w); lum = v.line(pts, w * 0.62)
    a[wall] = mix(P['ink'], F['wall'], lit); a[lum] = mix(P['ink'], F['lumen'], lit)
    if v.z * w >= 4:
        a[v.line([(x - w * 0.15, y - w * 0.15) for x, y in pts], w * 0.16) & lum] = mix(P['ink'], F['arthi'], lit)
    if not cells or v.z * w < 3: return
    pp = pth(pts, 0.3)
    pos, cols = [], []
    for i in range(n):
        s = (i * pp.L / n + t * speed) % pp.L
        pos.append(pp.at(s)); cols.append(mix(P['ink'], cell_col(lerp(u0, u1, s / pp.L)), lit))
    blob_cells(a, v, pos, cols, r=w * 0.26)

def arteries(a, v, st, cav, hems):
    t = st['t']; fl = st['flow']; lit = 0.75 if st['art'] == 1 else 1.0
    for side in (0, 1):
        M = (lambda p: p) if side == 0 else mir
        vessel(a, v, M(ICA_L), 1.15, t, 3.0 * fl, 7, 0.55, 0.9, lit)
        vessel(a, v, M(A1_L), 0.72, t, 2.4 * fl, 3, 0.85, 0.95, lit)
        vessel(a, v, M(MCA_L), 0.8, t, 2.4 * fl, 3, 0.85, 0.95, lit)
        for br in MCA_BR_L: vessel(a, v, M(br), 0.42, t + side, 2.0 * fl, 3, 0.9, 1.0, lit * 0.85, cells=v.z > 6)
    vessel(a, v, [(134.2, 123), (135.8, 123)], 0.4, t, 1, 0, cells=False, lit=lit)
    if st['art'] >= 1:                                               # ACAs: in the fissure (only the gap shows them)
        for x in (134.2 - st['part'], 135.8 + st['part']):
            m0 = a.copy()
            vessel(a, v, [(x, 123), (x, 112), (x, 104)], 0.5 + 0.25 * min(1.0, st['part']), t, 3.2 * fl, 9, 0.85, 1.0, lit)
            if st['part'] < 0.3:
                keep = hems & ~(np.abs(v.WX - x) < 0.3)
                a[keep] = m0[keep]

def lower_face(a, v, st):
    """coronal section through the mouth at molar level (brief beat 2): sphenoid body + sinus, nasal cavity with
    turbinates, maxilla with sinuses, hard palate (bone + mucosa), molars, mouth gap, tongue, cheeks, mandible, floor"""
    WX, WY = v.WX, v.WY
    t = st['t']
    pt = pal_top(WX)
    # cheeks (buccinator) + masseter bands at the sides
    cheek = (np.abs(WX - 135) > 16) & (np.abs(WX - 135) < 23.5) & (WY > 134) & (WY < 156) & (v.ell(*HEAD_E) | v.poly(JAW))
    shade4(a, cheek, (hx('#3a1a22'), hx('#6a2e3a'), hx('#8a3e4a'), hx('#a8505c'), hx('#c06a72')),
           0.55 + 0.3 * np.sin(WX * 2.4), outline=False)
    a[cheek & (np.abs(np.sin(WY * 2.6 + WX * 0.4)) < 0.14)] = hx('#4a1e28')
    # mandible (two bone blocks under the lower molars) + floor of mouth + mylohyoid sling
    floor = v.poly([(121, 154), (128, 156.5), (135, 157.5), (142, 156.5), (149, 154), (151, 160), (135, 163), (119, 160)])
    shade4(a, floor, MUS_R, 0.6 + 0.3 * np.sin(WX * 1.2 + WY * 2.0), outline=False)
    a[floor & (np.abs(np.sin(WX * 1.6 - WY * 1.4)) < 0.15)] = hx('#24121a')
    for sg in (-1, 1):
        mand = v.ell(135 + sg * 14.5, 153.5, 5.2, 4.2)
        shade4(a, mand, BONE_R, 0.7 - 0.4 * (WY - 149) / 8)
        mc = mand & v.ell(135 + sg * 14.5, 154.5, 3.6, 2.4)
        d1, gap, cid = vor(WX, WY, 0.5, 5.0)
        a[mc & (d1 < 0.3)] = BONE_R[1]
        a[v.ell(135 + sg * 15.2, 155.5, 0.9, 0.7)] = hx('#6a2a34')           # inferior alveolar canal (vessel + nerve)
    hy = v.poly([(131, 162), (139, 162), (140, 163.5), (130, 163.5)])
    shade4(a, hy, BONE_R, 0.6)
    # maxilla block (bone, spongy) + skull-base bone
    maxi = v.poly([(118, 134), (152, 134), (153, 139), (151.5, 145.5), (147, 145.5), (146, 142.5), (124, 142.5), (123, 145.5),
                   (118.5, 145.5), (117, 139)])
    shade4(a, maxi, BONE_R, 0.62 - 0.25 * (WY - 134) / 11, outline=False)
    if v.z >= 3:
        d1, gap, cid = vor(WX, WY, 0.55, 7.0)
        a[maxi & (d1 < 0.26)] = BONE_R[1]
    a[maxi & ~erode(maxi)] = BONE_R[0]
    if st['sph']:
        sb = v.poly(SPH_BODY) | ((WY > 133.0) & (WY < 135.0) & (np.abs(WX - 135) < 19))
        shade4(a, sb, BONE_R, 0.7 - 0.3 * (WY - 128) / 7)
        if v.z >= 3:
            d1, gap, cid = vor(WX, WY, 0.5, 11.0)
            a[sb & erode(sb) & (d1 < 0.25)] = BONE_R[1]
        ss = v.ell(135, 131.2, 4.2, 1.9)
        a[ss] = F['air']; a[ss & ~erode(ss)] = hx('#7a4a52')
        a[ss & (np.abs(WX - 135) < 0.18)] = BONE_R[2]
    # maxillary sinuses (air, pink lining)
    for sg in (-1, 1):
        sn = v.ell(135 + sg * (135 - SINUS_L[0]), SINUS_L[1], SINUS_L[2], SINUS_L[3])
        a[sn] = hx('#141a24'); a[sn & ~erode(sn)] = hx('#8a4a56')
        if v.z >= 5: a[sn & (hsh(np.floor(WX * 2), np.floor(WY * 2), 3) > 0.97)] = hx('#26303e')
    # nasal cavity: dark air, pink lining, septum, curly turbinates (never frost here)
    nas = v.poly(NASAL)
    a[nas] = F['air']
    if v.z >= 3: a[nas & (np.abs(np.sin(WX * 1.4 + t * 0.6)) < 0.05)] = hx('#18242e')
    a[nas & ~erode(nas)] = hx('#b05868')
    for sg in (-1, 1):
        for cy, rx in ((135.4, 1.7), (137.4, 2.1)):
            tb = v.ell(135 + sg * 5.2, cy, rx, 0.75)
            shade4(a, tb & nas, PAL_R, 0.7 - 0.4 * (WY - cy + 0.75) / 1.5)
            a[v.ell(135 + sg * 5.2, cy, rx * 0.5, 0.25) & nas] = BONE_R[2]
    sep = (np.abs(WX - 135) < 0.35) & nas
    a[sep] = BONE_R[3]; a[sep & (WX > 135.15)] = BONE_R[1]
    # hard palate: bone shelf + mucosa (capillaries, rugae, nerve threads) -- the arch
    inarch = np.abs(WX - 135) <= 14.5
    pbone = inarch & (WY >= pt) & (WY < pt + 1.3)
    shade4(a, pbone, BONE_R, 0.8 - 0.5 * (WY - pt) / 1.3, outline=False)
    a[pbone & (np.abs(WY - pt) < 0.12)] = BONE_R[4]
    if v.z >= 5:
        d1, gap, cid = vor(WX, WY, 0.35, 13.0)
        a[pbone & (d1 < 0.22) & (WY - pt > 0.35)] = BONE_R[1]
    rug = 0.35 * np.maximum(0, np.sin((WX - 135) * 1.6)) * (np.abs(WX - 135) < 9)
    mbot = pt + 2.6 + rug
    muc = inarch & (WY >= pt + 1.3) & (WY < mbot)
    warm = st['warm']; fr = st['frost']
    shade4(a, muc, PAL_R, 0.75 - 0.35 * (WY - pt - 1.3) / 1.3 + 0.12 * np.sin(WX * 2.3), outline=False)
    if v.z >= 4:
        capl = muc & (np.abs(WY - (pt + 1.95 + 0.25 * np.sin(WX * 2.1))) < 0.11)
        a[capl] = hx('#7a1c2a')
        n = 26
        pos, cols = [], []
        for i in range(n):
            x = 121.5 + ((i * 27 / n + t * 2.2 * st['flow']) % 27)
            pos.append((x, float(pal_top(x)) + 1.95 + 0.25 * math.sin(x * 2.1))); cols.append(cell_col((x - 121.5) / 27))
        blob_cells(a, v, pos, cols, r=0.22)
        thr = muc & (np.abs(WY - (pt + 1.55 + 0.2 * np.sin(WX * 3.3 + 1))) < 0.07)
        a[thr] = mix(F['nerveD'], F['nerve2'], 0.25 + 0.5 * st['nerve'])
    a[inarch & (np.abs(WY - mbot) < 0.5 / v.z + 0.05)] = hx('#5a2030')
    # upper + lower molars (white crowns with cusps, roots into the bone), 3 per side seen in depth
    for sg in (-1, 1):
        for k, (dx, dk) in enumerate(((1.6, 0.45), (0.0, 1.0))):
            cx = 135 + sg * (12.6 + dx)
            up = v.poly([(cx - 2.8, 142.4), (cx + 2.8, 142.4), (cx + 2.9, 145.4), (cx + 1.5, 146.2), (cx, 145.6), (cx - 1.5, 146.2), (cx - 2.9, 145.4)])
            lo = v.poly([(cx - 2.8, 151.4), (cx + 2.8, 151.4), (cx + 2.9, 148.2), (cx + 1.5, 147.6), (cx, 148.2), (cx - 1.5, 147.6), (cx - 2.9, 148.2)])
            for m_, top in ((up, True), (lo, False)):
                if k == 0:
                    a[m_ & ~erode(m_)] = mix(TOOTH_R[0], P['ink'], 0.3); continue
                shade4(a, m_, TOOTH_R, 0.95 - 0.5 * np.clip((WX - cx + 2.9) / 5.8, 0, 1))
                if v.z >= 5:
                    a[m_ & (np.abs(WY - (145.2 if top else 148.6)) < 0.12) & (np.abs(WX - cx) < 2.2)] = TOOTH_R[1]
    # tongue (dome, papillae, midline groove)
    ty = st['tongue']
    # domed body: elliptic top (round shoulders) over a root that tapers into the floor of the mouth;
    # when it rises past the palate it flattens against the mucosa (0.45 px saliva film left)
    tdx = (WX - 135) / 11.5
    TRY = 6.5                                                                 # dome height (world px)
    yc = min(ty + TRY, 156.5)
    ttop = np.where(np.abs(tdx) < 1, yc - TRY * np.sqrt(np.clip(1 - tdx ** 2, 0, 1)), 999.0)
    press = np.maximum(ttop, mbot + 0.45)
    tw = np.where(WY < yc, 11.5 * np.sqrt(np.clip(1 - ((WY - yc) / TRY) ** 2, 0, 1)),
                  11.5 - 3.0 * np.clip((WY - yc) / max(0.5, 156.5 - yc), 0, 1) ** 1.6)     # half-width: round shoulders, root narrows
    tg = (WY >= press) & (WY < 156.5) & (np.abs(WX - 135) < tw)
    tcont = tg & (press > ttop + 0.05) & (WY < press + 0.6)                  # where it is squashed on the roof
    # mouth gap (dark) between palate mucosa and tongue
    gapm = inarch & (WY >= mbot) & ~tg & (v.ell(135, 146.5, 10.4, 6.0) | ((WY < 146) & (np.abs(WX - 135) < 10)))
    a[gapm] = F['mouth']
    if v.z >= 4: a[gapm & (hsh(np.floor(WX * 3), np.floor(WY * 3), 6) > 0.985)] = hx('#5a2a36')
    tu = np.clip((WX - 135) / np.maximum(tw, 0.5), -1, 1)                   # dome shading: lit crown, rolling off to the sides
    tv = 1.0 - 0.5 * np.clip((WY - press) / 9.0, 0, 1) - 0.38 * tu ** 2 - 0.12 * tu
    shade4(a, tg, TONG_R, tv)
    if v.z >= 3:
        pap = tg & erode(tg) & (hsh(np.floor(WX * 2.5), np.floor(WY * 2.5), 8) > 0.82) & (WY < press + 1.9)
        a[pap] = hx('#e49a9a')
        if v.z >= 6:                                          # tongue muscle: crossing fibres inside
            a[tg & erode(tg) & (WY > press + 2.5) & (np.abs(np.sin(WX * 2.2 + WY * 1.8)) < 0.1)] = TONG_R[1]
    hl = tg & erode(tg) & (WY - press < 0.75) & (tdx > -0.62) & (tdx < -0.08)      # wet sheen on the crown (top-left light)
    a[hl & (BAYF < 0.75)] = hx('#f2aab0')
    a[tg & (np.abs(WX - 135) < 0.25) & (WY < press + 3)] = TONG_R[0]
    if tcont.any():                                           # squashed on the roof: saliva film + contact crease
        film = inarch & (WY >= mbot) & (WY < press) & (press > ttop + 0.05)
        a[film] = hx('#d89aa2')
        a[tcont & (WY - press < 0.35)] = TONG_R[1]
    if warm > 0:                                              # tongue presses the roof: warm glow at the contact
        cont = inarch & (np.abs(WY - mbot) < 1.0) & (np.abs(WX - 135) < 10)
        tint(a, cont, hx('#ffb08a'), 0.45 * warm)
    return mbot, muc

def front_face(a, v, st):
    """beat 1 x-ray only: orbits, nasal opening, incisor rows, mandible U (front view)"""
    WX, WY = v.WX, v.WY
    for sg in (-1, 1):
        ob = v.ell(135 + sg * 10, 128, 6, 6)
        ring = ob & ~v.ell(135 + sg * 10, 128, 4.8, 4.8)
        a[ob & ~ring] = (a[ob & ~ring] * 0.75).astype(np.uint8)
        a[ring & (BAYF < 0.5)] = mix(BONE_R[2], BODY_FILL, 0.55)
    pear = v.poly([(132, 134), (138, 134), (139, 141), (135, 143), (131, 141)])
    a[pear] = hx('#0c1018'); a[pear & ~erode(pear)] = mix(BONE_R[2], BODY_FILL, 0.4)
    for row_y, h in ((143, 3.2), (148, 3.0)):
        for k in range(12):
            x0 = 122 + k * 26 / 12
            tm = v.poly([(x0 + 0.25, row_y), (x0 + 26 / 12 - 0.25, row_y), (x0 + 26 / 12 - 0.25, row_y + h), (x0 + 0.25, row_y + h)])
            a[tm] = TOOTH_R[3] if 3 <= k <= 8 else TOOTH_R[2]
    mand = v.line([(113, 137), (115, 147), (122, 154), (135, 157.5), (148, 154), (155, 147), (157, 137)], 1.4)
    a[mand] = mix(BONE_R[2], BODY_FILL, 0.4)

def nerve(a, v, st):
    """V2 cable both sides: palate fibres -> canal -> foramen rotundum -> ganglion -> sensory root -> pons.
    Unlit = dim olive; lit = yellow ramp; pulses = bright dashes moving up (st['pulses'] = (side, fraction) list)"""
    lit = st['nerve']
    if lit <= 0 and not st['pulses']: return
    for side in (0, 1):
        M = (lambda p: p) if side == 1 else mir
        for fib in PAL_FIB_R:
            m = v.line(M(fib), 0.28)
            a[m] = mix(F['nerveD'], F['nerve2'], lit)
        sh = v.line(M(NV_R + ROOT_R[1:]), 1.45)
        core = v.line(M(NV_R + ROOT_R[1:]), 0.95)
        hi_ = v.line([(x - 0.18, y - 0.18) for x, y in M(NV_R + ROOT_R[1:])], 0.3)
        a[sh] = mix(F['nerve0'], P['ink'], 0.3)
        a[core] = mix(F['nerveD'], F['nerve2'], lit)
        if v.z >= 4: a[hi_ & core] = mix(F['nerve1'], F['nerve3'], lit)
        if v.z >= 5:                                                    # fascicle stripes
            a[core & (np.abs(np.sin((v.WX + v.WY) * 5.0)) < 0.12)] = mix(F['nerve0'], F['nerve1'], 0.4 + 0.6 * lit)
        if st.get('pons', 0) > 0:                                       # short, thick sensory root into the side of the pons
            rp = M(SROOT_R)
            rsh = v.line(rp, 2.1); rco = v.line(rp, 1.5)
            a[rsh] = mix(F['nerve0'], P['ink'], 0.3)
            a[rco] = mix(F['nerveD'], F['nerve2'], lit)
            if v.z >= 4: a[v.line([(x - 0.25, y - 0.3) for x, y in rp], 0.4) & rco] = mix(F['nerve1'], F['nerve3'], lit)
            if v.z >= 5: a[rco & (np.abs(np.sin((v.WX - v.WY) * 4.0)) < 0.12)] = mix(F['nerve0'], F['nerve1'], 0.4 + 0.6 * lit)
        g = v.ell(*(GANG_R if side == 1 else (270 - GANG_R[0],) + GANG_R[1:]))
        shade4(a, g, (mix(F['nerve0'], P['ink'], 0.4), F['nerve0'], mix(F['nerveD'], F['nerve1'], lit),
                      mix(F['nerve1'], F['nerve2'], lit), mix(F['nerve2'], F['nerve3'], lit)),
               0.85 - 0.5 * (v.WY - 129) / 5.2)
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for side, u in st['pulses']:
        pp = NERVE_FULL_R if side == 1 else NERVE_FULL_L
        s = pp.L * u
        p0 = v.T(pp.at(max(0.0, s - 1.6))); p1 = v.T(pp.at(s))
        w = max(2, v.px(0.9))
        d.line([p0, p1], fill=F['nerve2'], width=w + 2)
        d.line([p0, p1], fill=F['nerve3'], width=w)
        x, y = p1; r = w * 0.7
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))
    a[:] = np.array(im)

def pons_ghost(a, v, st):
    """pons drawn as a ghost window over the lower cerebrum (it sits behind/below it): both sensory roots end on its sides
    and the pulses meet in it. st['pons'] = opacity 0..1"""
    k = st.get('pons', 0)
    if k <= 0: return
    WX, WY = v.WX, v.WY
    m = v.ell(*PONS_E)
    if not m.any(): return
    b = a.copy()
    nx = np.clip(np.abs(WX - PONS_E[0]) / PONS_E[2], 0, 1)
    shade4(b, m, STEM_R, 0.92 - 0.5 * nx ** 2 - 0.25 * np.clip((WY - 129) / 6, 0, 1))
    b[m & erode(m) & (np.abs(np.sin(WY * 3.3 + 0.4 * np.sin(WX * 0.7))) < 0.16)] = STEM_R[1]   # transverse fibres
    b[m & (np.abs(WX - 135) < 0.22) & (WY > 127.5)] = STEM_R[0]                          # basilar groove
    gl = 0.0                                                                       # pulses arriving -> pons lights where they meet
    for _, u in st['pulses']:
        if u >= 0.8: gl = max(gl, (u - 0.8) / 0.2)
    if gl > 0:
        c = v.ell(135, 130.6, 3.2 + 1.5 * gl, 1.8 + 0.8 * gl) & m
        tint(b, c, F['nerve3'], 0.55 * gl)
    rim = m & ~erode(m)
    b[rim] = mix(STEM_R[0], F['nerve1'], 0.35)
    a[m] = (a[m].astype(float) * (1 - 0.88 * k) + b[m].astype(float) * 0.88 * k).astype(np.uint8)

def frost_scoop(a, v, st, mbot):
    WX, WY = v.WX, v.WY
    t = st['t']
    sc = st['scoop']
    if sc is not None:
        cx, cy, rx, ry = sc
        sm = v.ell(cx, cy, rx, ry) & (WY >= mbot - 0.2)
        shade4(a, sm, (hx('#8a4a5a'), F['scoop0'], F['scoop1'], F['scoop2'], F['scoop3']),
               0.85 - 0.5 * np.clip((WY - cy + ry) / (2 * ry), 0, 1) - 0.2 * np.clip((WX - cx) / rx, 0, 1))
        if v.z >= 4:
            ch = sm & (hsh(np.floor(WX * 2), np.floor(WY * 2), 1) > 0.94)
            a[ch] = hx('#6a3a2a')                                         # little choc chips
        rim = sm & ~erode(erode(sm)) & (WY < cy)
        a[rim] = F['frostR']
    fr = st['frost']
    if fr > 0:
        band = (np.abs(WX - 135) < 13) & (np.abs(WY - (mbot + 0.25)) < 0.55)
        cov = fr * (0.55 + 0.45 * np.sin(WX * 1.7 + t * 3))
        a[dith(band, np.clip(cov, 0, 1))] = F['frostR']
        cr = band & (hsh(np.floor(WX * 1.5), np.floor(WY * 1.5 + t * 0), 2) > 1 - 0.25 * fr)
        a[cr] = F['frost']
        if v.z >= 5:
            for i in range(10):                                           # ice crystals glinting on the surface
                x = 123 + i * 2.5 + 0.6 * math.sin(i * 3.1)
                if (t * 2.5 + i * 0.37) % 1 < 0.35 * fr:
                    X, Y = v.T((x, float(pal_top(x)) + 2.9))
                    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): 
                        if 0 <= Y + dy < LH and 0 <= X + dx < LW: a[int(Y + dy), int(X + dx)] = F['frost']

def forehead_glow(a, v, st, ro, cav, hems=None):
    """pain felt: the forehead SCALP + FRONTAL BONE band lights orange (not the cortex). Symbolic, no cable to it.
    Everything is clipped to the scalp/bone ring above the dura: nothing orange touches the brain surface."""
    g = st['fore']
    if g <= 0: return
    WX, WY = v.WX, v.WY
    head = v.ell(*HEAD_E)
    cav_full = v.ell(*CAV)
    ring = head & ~cav_full & (WY < 113) & (np.abs(WX - 135) < 17)
    if hems is not None: ring &= ~hems
    band = ring
    tint(a, band, F['pain'], 0.75 * g)
    a[band & ro & (np.abs(np.sin(WX * 2.5)) < 0.1)] = mix(F['pain'], hx('#fff0c0'), 0.5 * g)
    scalp = band & ~ro                                                    # horizontal skin-layer hatching (scalp only)
    sl = scalp & (np.abs(np.sin(WY * 3.0)) < 0.22)
    a[dith(sl, 0.5 * g)] = F['painG']
    if st['ping'] is not None:
        u = st['ping']
        X, Y = v.T((FORE[0], CR_O[1] - CR_O[3] + 1.2))                 # ping rides the frontal bone, not the cortex
        im = Image.fromarray(a); d = ImageDraw.Draw(im)
        r = (8 + 60 * u)
        d.arc([X - r, Y - r * 0.55, X + r, Y + r * 0.55], 180, 360, fill=mix(P['bg'], hx('#ffd8a0'), (1 - u) * g), width=2)
        a2 = np.array(im); a[band] = a2[band]

def thalamus(a, v, st):
    k = st['thal']
    if k <= 0: return
    for cx, cy, rx, ry in THAL:
        m = v.ell(cx, cy, rx, ry)
        a[dith(m, 0.3 * k)] = mix(hx('#c89050'), hx('#fff2c0'), k)
        a[m & ~erode(m) & (BAYF < 0.5)] = mix(hx('#6a5040'), hx('#ffd070'), k)

def head_section(im, v, st, clip=None):
    """draw the whole head section into im (canvas RGB) for camera v. clip: bool mask (avatar head window) or None"""
    a = np.array(im)
    base = a.copy()
    if st['tissue']: tissue_fill(a, v, st)
    hair_zone(a, v)
    head, ro, cav, bone = skull(a, v, st)
    d = meninges(a, v, st, cav) if st['mening'] else None
    if not st['mening']: a[cav] = F['csf']
    hems, f = brain(a, v, st, cav)
    falx(a, v, st, cav, hems)
    if st['art']: arteries(a, v, st, cav, hems)
    thalamus(a, v, st)
    lf_a = a.copy()
    mbot, muc = lower_face(a, v, st)
    if st['lower'] < 1:
        low = (v.WY > 133) & ~(a == lf_a).all(2)
        dimm(a, low, st['lower'])
    if st['face'] == "front": front_face(a, v, st)
    frost_scoop(a, v, st, mbot)
    pons_ghost(a, v, st)
    nerve(a, v, st)
    forehead_glow(a, v, st, ro, cav, hems)
    if clip is not None: a[~clip] = base[~clip]
    im.paste(Image.fromarray(a))
    return dict(mbot=mbot, cav=cav, hems=hems)

# ============================== foreground depth particles (beats 3-6) ==============================

# ============================== BEAT 1: hook (avatar, cone, wince, scan, flash, dive) ==============================
HOOK_Z, HOOK_C = 2.0, (135, 160)
S0, S1 = 84.0, 292.0                      # scan line world y: hair tip .. below the frame
LAG_SK, LAG_F = 5.0, 13.0
T_SC0, T_SC1, T_DV0, T_FLASH = 3.0, 4.0, 4.0, 4.3
S_ALL = 9999.0
ARM_L_KEYS = [(0.40, (66, 258), (64, 318)), (0.85, (70, 250), (108, 194)), (1.05, (70, 250), (108, 194)),
              (1.30, (100, 236), (130, 170)), (1.62, (100, 236), (130, 170)), (1.90, (70, 250), (108, 194)),
              (2.05, (70, 250), (108, 194)), (2.45, (60, 252), (64, 300)), (2.90, (66, 258), (64, 318))]
ARM_R_KEYS = [(2.00, (204, 258), (206, 318)), (2.25, (188, 142), (141, 112)), (2.55, (188, 142), (141, 112)),
              (2.75, (196, 172), (178, 152)), (3.10, (204, 258), (206, 318))]      # hand fully down by 3.1 s, before the scan


def hook_arms(t):
    out = []
    for side, keys in (("L", ARM_L_KEYS), ("R", ARM_R_KEYS)):
        k = _keys(keys, t)
        if k: out.append((side, k[0][0], k[0][1], k[1][0], k[1][1]))
    return tuple(out) or None

def hook_cone(t):
    """cone grip point (world) or None; bite flag"""
    if t < 0.40 or t > 3.05: return None
    k = _keys(ARM_L_KEYS, t)
    hand = k[1] if k else (64, 318)
    if t < 0.85:                                             # slides in from the left edge to meet the hand
        u = eio((t - 0.40) / 0.45); return (lerp(40, hand[0], u), hand[1]), False
    if t > 2.45:
        return (hand[0] - (t - 2.45) * 90, hand[1]), True    # slides out of frame with the lowered hand
    return hand, t >= 1.45

def hook_expr(t):
    if t < 0.40: return "neutral"
    if t < 1.62: return "smile"
    if t < 2.0: return "relieved"
    if t < 3.5: return "wince"
    return "strain"

def draw_cone(im, T, z, hand, bitten, frost, fingers=True):
    hx_, hy_ = hand
    pre = np.array(im)
    d = ImageDraw.Draw(im)
    W_ = lambda x, y: T((hx_ + x, hy_ + y))
    tri = [W_(-6, -13), W_(6, -13), W_(0, 10)]
    d.polygon([W_(-7, -14), W_(7, -14), W_(0, 11.5)], fill=F['cone0'])
    d.polygon(tri, fill=F['cone2'])
    d.polygon([W_(1.5, -13), W_(6, -13), W_(0, 10)], fill=F['cone1'])
    for k in range(-3, 4):                                    # waffle grid
        d.line([W_(-6 + k * 3, -13), W_(-6 + k * 3 + 9, 0)], fill=F['cone1'])
        d.line([W_(6 - k * 3, -13), W_(6 - k * 3 - 9, 0)], fill=F['cone1'])
    d.line([W_(-6, -13), W_(6, -13)], fill=F['cone3'], width=max(1, int(z)))
    cx, cy, r = hx_, hy_ - 19, 8.5
    X, Y = T((cx, cy)); R = r * z
    d.ellipse([X - R - 1, Y - R - 1, X + R + 1, Y + R + 1], fill=hx('#8a4a5a'))
    d.ellipse([X - R, Y - R, X + R, Y + R], fill=F['scoop1'])
    d.ellipse([X - R * 0.85, Y - R * 0.9, X + R * 0.5, Y + R * 0.35], fill=F['scoop2'])
    d.ellipse([X - R * 0.6, Y - R * 0.75, X - R * 0.05, Y - R * 0.3], fill=F['scoop3'])
    for k in range(5):                                         # scalloped rim over the cone
        x0 = hx_ - 8 + k * 4
        d.ellipse([T((x0 - 2.2, hy_ - 14.5)), T((x0 + 2.2, hy_ - 11))], fill=F['scoop1'])
    d.rectangle([T((hx_ + 3, hy_ - 12)), T((hx_ + 4, hy_ - 9))], fill=F['scoop2'])        # drip
    for i in range(4):
        px_, py_ = T((cx - 5 + i * 3.3, cy - 3 + (i * 7) % 5))
        d.rectangle([px_, py_, px_ + max(1, z * 0.8), py_ + max(1, z * 0.8)], fill=hx('#6a3a2a'))
    if bitten:                                                 # crescent bite (background shows through)
        bx, by = T((cx + 6, cy - 6)); br = 5 * z
        a = np.array(im)
        m = np.hypot(XX - bx, YY - by) < br
        inside = np.hypot(XX - X, YY - Y) <= R + 1
        a[m & inside] = pre[m & inside]
        if frost > 0:
            rim = (np.abs(np.hypot(XX - bx, YY - by) - br) < 1.2) & inside
            a[rim] = F['frostR']
            a[(np.abs(np.hypot(XX - X, YY - Y) - R) < 1.0) & (YY < Y) & (BAYF < 0.5 * frost)] = F['frost']
        im.paste(Image.fromarray(a))
    if not fingers: return
    d = ImageDraw.Draw(im)
    sk = AV.VARIANTS["A"]['skin']                              # fingers wrap the cone's lower third
    for k, yy in enumerate((-4, -1, 2)):
        x0, y0 = T((hx_ - 6.5 + k * 0.8, hy_ + yy)); x1, y1 = T((hx_ + 3.5 - k * 1.2, hy_ + yy + 2.4))
        d.rounded_rectangle([x0 - 1, y0 - 1, x1 + 1, y1 + 1], 2, fill=sk[0])
        d.rounded_rectangle([x0, y0, x1, y1], 2, fill=sk[2])
        d.line([x0 + 1, y0, x1 - 1, y0], fill=sk[3])

def torso_xray(X, v, t):
    """neck + chest under the hoodie (dim): spine, airway, lungs, heart, ribs (breath2 drawing) + carotids to the head"""
    T, z = v.T, v.z
    d = ImageDraw.Draw(X)
    S2.spine2(d, T, z); S2.airway2(d, T, z)
    S2.paint_lungs2(X, T, z, 0.0, SB.diaph_curve(0.0, 0.0), v.WX, v.WY)
    S2.heart2(X, T, z, 0.0, S2.heart_hb(1.2 * t))
    S2.ribs_overlay(X, T, z, 0.0)
    a = np.array(X)
    for pts in ([(125.5, 205), (125.0, 180), (125.5, 152)], [(144.5, 205), (145.0, 180), (144.5, 152)]):
        vessel(a, v, pts, 2.0, t, 9.0, 6, 0.6, 0.9, 0.8)
    X.paste(Image.fromarray(a))

def bones_only(X, v, st):
    a = np.array(X)
    skull(a, v, st)
    front_face(a, v, st)
    X.paste(Image.fromarray(a))

def body_view(z, c, expr, et, s, tau_bg, arms=None, st=None, streak=0.0, post=None, throb=0.0):
    """avatar view (hook + ending). s = scan line (world y); s <= S0 -> dressed avatar only (frame-0 path)."""
    base = grid_world(z, c); v = View(z, c); T = v.T
    floaters(ImageDraw.Draw(base), T, z, tau_bg)
    cx, cy, sc = AV.anchor_from_cam(z, c)
    if s <= S0:
        lay = AV.avatar_layers(cx, cy, sc, expr, 0.0, 0.0, et, "A", arms=arms)
        base.paste(lay.front, (0, 0), lay.front)
        if throb > 0:                                         # forehead throb on the skin (dressed)
            a = np.array(base)
            m = v.ell(135, 113.5, 11, 3.6) & lay.body & (BAYF < 0.4 * throb)
            a[m] = (a[m] * 0.5 + np.array(F['pain']) * 0.5).astype(np.uint8)
            base = Image.fromarray(a)
        if post is not None: post(base, T)
        return compose(base, bd_body(tau_bg), grid=True)
    layx = AV.avatar_layers(cx, cy, sc, expr, 0.0, 1.0, et, "A", xray_head=1.0, arms=arms)
    win = layx.window
    B0 = base.copy(); B0.paste(layx.back, (0, 0), layx.back)
    wy_row = (np.arange(LH) - LH / 2) / z + c[1]
    headw = win & (v.WY < 152)
    bodyw = win & (v.WY >= 146)
    stages = {}
    if (wy_row < s - LAG_SK).any():
        SKi = B0.copy(); bones_only(SKi, v, st)
        X = B0.copy(); d = ImageDraw.Draw(X); S2.spine2(d, T, z); S2.ribs_overlay(X, T, z, 0.0)
        a = np.array(B0); a[headw] = np.array(SKi)[headw]; a[bodyw] = np.array(X)[bodyw]
        stages['S'] = a
    if (wy_row < s - LAG_F).any():
        H = B0.copy(); head_section(H, v, st)
        X = B0.copy(); torso_xray(X, v, st['t'])
        a = np.array(B0); a[headw] = np.array(H)[headw]; a[bodyw & ~headw] = np.array(X)[bodyw & ~headw]
        stages['F'] = a
    out = np.array(B0)
    rows = np.zeros(LH, int); rows[wy_row < s - LAG_SK] = 1; rows[wy_row < s - LAG_F] = 2
    for k, key in ((1, 'S'), (2, 'F')):
        sel = rows == k
        if sel.any() and key in stages: out[sel] = stages[key][sel]
    Xim = Image.fromarray(out); Xim.paste(layx.front, (0, 0), layx.front)
    if s < S_ALL:
        Dim = base.copy()
        layd = AV.avatar_layers(cx, cy, sc, expr, 0.0, 0.0, et, "A", arms=arms)
        Dim.paste(layd.front, (0, 0), layd.front)
        al = np.clip((s - wy_row) / 10.0, 0, 1)[:, None]
        pick = SG.BAY < al
        o = np.array(Dim); xa = np.array(Xim); o[pick] = xa[pick]
        Xim = Image.fromarray(o)
        if S0 < s < S1 - 0.5:                                  # scan line: 1 px cyan-white + soft glow
            ys = int(round((s - c[1]) * z + LH / 2))
            x0, x1 = max(0, int(T((52, 0))[0])), min(LW, int(T((218, 0))[0]))
            a = np.array(Xim).astype(float)
            for dy, k in ((-3, 0.12), (-2, 0.22), (-1, 0.4), (1, 0.4), (2, 0.22), (3, 0.12)):
                y = ys + dy
                if 0 <= y < LH: a[y, x0:x1] = a[y, x0:x1] * (1 - k) + np.array(hx('#4ad8e8')) * k
            if 0 <= ys < LH: a[ys, x0:x1] = hx('#e8ffff')
            Xim = Image.fromarray(a.astype(np.uint8))
    if post is not None: post(Xim, T)
    if streak > 0:
        d = ImageDraw.Draw(Xim)
        for i in range(28):
            ang = i * 2.399
            r = (20 + (i * 37) % 90 + streak * 300) % 240 + 24
            ln = 4 + 26 * streak
            x0, y0 = LW / 2 + math.cos(ang) * r, LH / 2 + math.sin(ang) * r * 1.4
            x1, y1 = LW / 2 + math.cos(ang) * (r + ln), LH / 2 + math.sin(ang) * (r + ln) * 1.4
            d.line([x0, y0, x1, y1], fill=mix(P['bg'], P['white'], 0.25 + 0.5 * streak))
    return compose(Xim, bd_body(tau_bg), grid=True)

def throb_at(t):
    """throb pulse 0..1: rate builds 1.3 -> 2.6 Hz from 2.0 s to the flash"""
    if t < 2.0 or t >= T_FLASH: return 0.0
    u = t - 2.0; ph = 1.3 * u + 0.6 * u * u / 2.3
    return max(0.0, math.sin(2 * math.pi * ph)) ** 4 * min(1.0, u / 0.6)

def hook_throb_times():
    out, t, prev = [], 2.0, 0.0
    while t < T_FLASH:
        u = t - 2.0; ph = 1.3 * u + 0.6 * u * u / 2.3
        if int(ph + 0.75) > prev: out.append(round(t, 3)); prev = int(ph + 0.75)
        t += 0.002
    return out

def hook_state(t):
    s = S0 if t < T_SC0 else lerp(S0, S1, min(1.0, eio((t - T_SC0) / (T_SC1 - T_SC0)) * 0.4 + 0.6 * (t - T_SC0) / (T_SC1 - T_SC0)))
    streak = 0.0
    if t <= T_DV0: z, c = HOOK_Z, HOOK_C
    else:
        u = (t - T_DV0) / (T_FLASH - T_DV0)
        e = ease(min(1.0, u * 1.5))
        z = HOOK_Z + 5.0 * u ** 2; c = (135, lerp(HOOK_C[1], 143, e)); streak = max(0.0, u - 0.2) / 0.8
    return z, c, s, streak

def hook_st(t):
    rev = max(0.0, min(1.0, (t - 3.5) / 0.5))                 # the mouth roof lights up before the flash
    th = throb_at(t)
    return st_def(t=t, tissue=False, face="front", sph=False, art=1, frost=rev, nerve=0.25 + 0.6 * rev,
                  fore=0.15 + 0.35 * th if rev > 0 else 0.0, tongue=147.0, mening=True)

def sc_hook(t):
    z, c, s, streak = hook_state(t)
    arms = hook_arms(t); cone = hook_cone(t)
    def post(im, T):
        if cone is not None: draw_cone(im, T, z, cone[0], cone[1], 1.0 if t > 1.5 else 0.0)
    return body_view(z, c, hook_expr(t), t, s, t, arms=arms, st=hook_st(t), streak=streak, post=post,
                     throb=throb_at(t) if s <= S0 else 0.0)

# ============================== nerve pulse schedule (global seconds) ==============================
def sched(t0, t1, g0, g1):
    out, t = [], t0
    while t < t1:
        out.append(round(t, 3)); t += lerp(g0, g1, (t - t0) / (t1 - t0))
    return out
PULSE_T = sched(13.3, 23.3, 0.55, 0.24) + sched(32.5, 35.8, 0.5, 0.5)
P_DUR = 0.8                                     # palate -> pons travel time

def pulses_at(t, lo=0.0):
    out = []
    for k, p in enumerate(PULSE_T):
        u = (t - p) / P_DUR
        if lo <= u < 1.0 and u >= 0: out.append((k % 2, u))
    return tuple(out)

def arrivals(t0, t1): return [p + P_DUR for p in PULSE_T if t0 <= p + P_DUR < t1]

# ============================== BEAT 2 + 8: palate (coronal mouth section) ==============================
PAL_Z, PAL_C = 8.5, (135, 143)
SCOOP = (135, 145.6, 4.8, 2.9)

def sc_palate(lt):
    t = 5.0 + lt
    v = View(PAL_Z + 0.35 * ease(lt / 4.0), PAL_C)
    fr = ease((lt + 0.3) / 1.6)
    st = st_def(t=t, brain=0.45, art=1, frost=fr, scoop=SCOOP, nerve=0.12 + 0.15 * fr, tongue=150.0, lower=1.0)
    im = Image.new("RGB", (LW, LH), P['bg'])
    head_section(im, v, st)
    return im, v

def warm_state(lt):
    ty = lerp(150.0, 141.5, eio((lt - 0.3) / 1.3))           # dome rises past the roof -> flattens against it
    fr = 1 - ease((lt - 0.9) / 2.2)
    warm = ease((lt - 1.2) / 1.2)
    return ty, fr, warm

def sc_warm(lt):
    t = 36.0 + lt
    v = View(PAL_Z + 0.35 - 0.35 * ease(lt / 4.0), PAL_C)
    ty, fr, warm = warm_state(lt)
    st = st_def(t=t, brain=0.45, art=1, frost=fr, scoop=None, nerve=0.6 * fr, tongue=ty, warm=warm, lower=1.0)
    im = Image.new("RGB", (LW, LH), P['bg'])
    head_section(im, v, st)
    return im, v

# ============================== BEAT 3: nerve endings (micro scene, canvas coords; mouth surface at the bottom) ==============================
SURF = 360
def BM(x): return 302 + 12 * math.sin(x / 17.0 + 0.6)
TIPS = [(34, 344), (76, 338), (112, 347), (150, 332), (190, 342), (224, 335)]
TRUNK = [(284, 232), (250, 236), (214, 232), (176, 238), (140, 236)]
def _branch(i, tip):
    x, y = tip
    tx = min(TRUNK, key=lambda q: abs(q[0] - x))
    tx = (max(140, min(250, x + 18)), 235)
    return pth(smooth_path([tx, (x + 10, 262), (x + 4, BM(x) - 6), (x + 1, BM(x) + 12), tip], 8).pts, 1.0)
BR = [_branch(i, tp) for i, tp in enumerate(TIPS)]
TRUNK_P = pth(smooth_path(TRUNK, 8).pts, 1.0)
LOOPS = [(x, pth(smooth_path([(x - 6, 196), (x - 7, 250), (x - 3, BM(x) + 4), (x + 4, BM(x) + 5), (x + 7, 252), (x + 6, 204)], 8).pts, 1.0))
         for x in (18, 56, 95, 132, 170, 208, 246)]
ART_Y, VEN_Y = 190, 203
TRUNK_S = [min(range(len(TRUNK_P.pts)), key=lambda k: math.dist(TRUNK_P.pts[k], b.pts[0])) * TRUNK_P.L / (len(TRUNK_P.pts) - 1) for b in BR]
SPARK_T = sched(9.35, 13.0, 0.5, 0.17)
SPARK_TIP = [(k * 4 + (k * k) % 3) % len(TIPS) for k in range(len(SPARK_T))]

def make_endings_bg():
    a = np.zeros((LH, LW, 3), np.uint8)
    X, Y = XX.astype(float), YY.astype(float)
    bm = 302 + 12 * np.sin(X / 17.0 + 0.6)
    # bone shelf (top)
    bone = Y < 116
    d1, gap, cid = vor(X, Y, 9.0, 1.0)
    shade4(a, bone, BONE_R, 0.7 - 0.3 * Y / 116 + 0.15 * cid, outline=False)
    a[bone & (gap < 0.08)] = BONE_R[1]
    a[bone & (d1 < 0.16)] = hx('#5a3a30')                                     # osteocyte lacunae
    for cx_, cy_ in ((40, 40), (130, 70), (220, 30)):                          # osteon rings
        r = np.hypot(X - cx_, Y - cy_)
        a[bone & (np.abs(np.sin(r / 2.2)) < 0.25) & (r < 22)] = BONE_R[2]
        a[bone & (r < 3)] = hx('#6a2a34')
    a[(Y >= 116) & (Y < 121)] = hx('#2a1820')                                  # periosteum
    a[(Y >= 116) & (Y < 121) & (np.abs(np.sin(X / 3)) < 0.3)] = hx('#3a2228')
    # submucosa + lamina propria: pink connective tissue, fibres, fibroblasts
    lp = (Y >= 121) & (Y < bm)
    f = np.sin(X / 7 + 2 * np.sin(Y / 11)) * np.sin(Y / 5 + 1.5 * np.sin(X / 13))
    shade4(a, lp, (hx('#3a1820'), hx('#5a2a36'), hx('#6e3442'), hx('#80404e'), hx('#924c5a')),
           0.35 + 0.35 * (Y - 121) / 180 + 0.2 * f, outline=False)
    a[lp & (np.abs(np.sin(X / 4.5 + Y / 9 + 2 * np.sin(Y / 23))) < 0.06)] = hx('#a85a68')      # collagen fibres
    rr = random.Random(5); im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for i in range(70):                                                         # fibroblast spindles
        x, y = rr.uniform(0, LW), rr.uniform(124, 296)
        if y > BM(x) - 4: continue
        ang = rr.uniform(-0.5, 0.5)
        d.line([x - 4 * math.cos(ang), y - 4 * math.sin(ang), x + 4 * math.cos(ang), y + 4 * math.sin(ang)], fill=hx('#b06a78'))
        d.point((x, y), hx('#4a1a28'))
    # minor salivary gland: acini cluster + duct to the surface
    for k in range(8):
        ang = k * 0.8; x, y = 66 + math.cos(ang) * 17 * (0.6 + 0.4 * (k % 2)), 154 + math.sin(ang) * 13
        d.ellipse([x - 9, y - 8, x + 9, y + 8], fill=hx('#7a3a48'))
        d.ellipse([x - 8, y - 7, x + 8, y + 7], fill=hx('#c8808a'))
        d.ellipse([x - 6, y - 6, x + 2, y - 1], fill=hx('#dc98a0'))
        for j in range(6):
            a2 = j * 1.05; d.point((x + math.cos(a2) * 5, y + math.sin(a2) * 4.5), hx('#5a2030'))
        d.ellipse([x - 1.5, y - 1, x + 1.5, y + 1], fill=hx('#3a1420'))
    d.line([(66, 168), (70, 220), (64, 270), (68, 330), (66, SURF)], fill=hx('#b07080'), width=3)
    d.line([(66, 168), (70, 220), (64, 270), (68, 330), (66, SURF)], fill=hx('#4a1a28'), width=1)
    # artery (bright) + vein (dark red, never blue) along the submucosa
    S2_tube = lambda pts, w, o, i_, hi: (d.line(pts, fill=o, width=w + 3), d.line(pts, fill=i_, width=w), d.line([(x, y - w // 3) for x, y in pts], fill=hi, width=1))
    S2_tube([(-5, ART_Y), (90, ART_Y + 3), (180, ART_Y - 2), (275, ART_Y + 2)], 7, hx('#4a1018'), hx('#b02a38'), hx('#e04a50'))
    S2_tube([(-5, VEN_Y + 4), (90, VEN_Y + 6), (180, VEN_Y + 2), (275, VEN_Y + 6)], 9, hx('#3a0c14'), hx('#6e1a26'), hx('#8a2a36'))
    for x, lp_ in LOOPS:                                                        # capillary loops toward the surface
        d.line(lp_.pts, fill=hx('#4a1220'), width=4); d.line(lp_.pts, fill=hx('#a83040'), width=2)
    a = np.array(im)
    # basement membrane + epithelium (basal cuboid -> prickle -> flat surface cells), nuclei
    ep = (Y >= bm) & (Y < SURF)
    dep = np.clip((Y - bm) / (SURF - bm), 0, 1)
    ys = Y + 0.0
    sq = 1 + 1.4 * dep                                                          # cells flatten toward the surface
    d1, gap, cid = vor(X / sq, Y * 1.0 + 0 * X, 7.5 / 1.0, 2.0)
    d1b, gapb, cidb = vor(X / 2.2, Y, 4.0, 6.0)
    flat = dep > 0.62
    D1 = np.where(flat, d1b, d1); GP = np.where(flat, gapb, gap); CI = np.where(flat, cidb, cid)
    shade4(a, ep, (hx('#8c4252'), hx('#c07080'), hx('#d4848e'), hx('#e2989e'), hx('#f0b0b2')),
           0.55 + 0.3 * CI - 0.25 * (D1 > 0.4) + 0.15 * dep, outline=False)
    a[ep & (GP < 0.07)] = hx('#a05866')
    a[ep & (D1 < (0.2 - 0.06 * dep))] = hx('#8c4252')                          # nuclei
    a[ep & (D1 < 0.08)] = hx('#5a2030')
    a[np.abs(Y - bm) < 1.2] = hx('#d8a0a0')                                     # wavy basement membrane
    a[(np.abs(Y - bm) < 2.2) & (np.abs(Y - bm) >= 1.2)] = hx('#6a2a38')
    a[(Y >= SURF) & (Y < SURF + 3)] = hx('#f0d0d8'); a[(Y >= SURF + 1) & (Y < SURF + 2)] = hx('#fff0f2')    # saliva film
    # mouth below: thin air, then the frozen scoop
    mo = Y >= SURF + 3
    a[mo] = hx('#1e0a12')
    sc = Y >= 386 + 6 * np.sin(X / 23)
    d1, gap, cid = vor(X, Y, 11.0, 8.0)
    shade4(a, sc, (hx('#8a4a5a'), F['scoop0'], F['scoop1'], F['scoop2'], F['scoop3']), 0.85 - 0.5 * (Y - 386) / 94 + 0.15 * cid, outline=False)
    a[sc & (gap < 0.06)] = hx('#c87890')
    dimm(a, sc, 0.62)
    a[sc & (np.abs(Y - 386 - 6 * np.sin(X / 23)) < 1.5)] = F['frostR']
    return a
END_BG = make_endings_bg()

def sc_endings(lt):
    t = 9.0 + lt
    a = END_BG.copy()
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for i in range(12):                                                         # cells in artery / vein
        x = (i * 24 + t * 30) % 300 - 15
        d.ellipse([x - 3, ART_Y - 2, x + 3, ART_Y + 2], fill=hx('#e0404a')); d.point((x, ART_Y), hx('#f27a74'))
        x2 = (i * 25 + t * 18) % 300 - 15
        d.ellipse([x2 - 3, VEN_Y + 3, x2 + 3, VEN_Y + 7], fill=hx('#8a1e2e'))
    for j, (x, lp_) in enumerate(LOOPS):                                        # single file in the loops: dark -> bright
        for k in range(3):
            s = (k * lp_.L / 3 + t * 22 + j * 7) % lp_.L
            px_, py_ = lp_.at(s); c = cell_col(1 - s / lp_.L)
            d.rectangle([px_ - 1, py_ - 1, px_ + 1, py_ + 1], fill=c)
    # nerve trunk + branches (dim yellow), bare tips
    d.line(TRUNK_P.pts, fill=hx('#4a3a1a'), width=11); d.line(TRUNK_P.pts, fill=F['nerve1'], width=8)
    for k in range(0, len(TRUNK_P.pts) - 1, 3):
        x, y = TRUNK_P.pts[k]; d.point((x, y - 2), F['nerve2']); d.point((x + 1, y + 2), F['nerve0'])
    d.line([(x, y - 3) for x, y in TRUNK_P.pts], fill=F['nerve2'])
    lit = {}
    for p, ti in zip(SPARK_T, SPARK_TIP):
        u = t - p
        if -0.35 <= u < 0: pass
        if 0 <= u < 0.6: lit[ti] = max(lit.get(ti, 0), 1 - u / 0.6)
    for i, b in enumerate(BR):
        k = lit.get(i, 0)
        d.line(b.pts, fill=mix(F['nerveD'], F['nerve2'], 0.3 + 0.7 * k), width=2)
        x, y = TIPS[i]
        for dx in (-3, 0, 3): d.line([(x, y - 3), (x + dx, y + 2)], fill=mix(F['nerve2'], F['nerve3'], k))
    # crystals rise to the surface; each touch = spark running up its thread + trunk
    rr = random.Random(2)
    for i in range(22):                                                         # idle shimmer crystals
        x = rr.uniform(4, 266); y = rr.uniform(366, 382)
        if (t * 1.7 + i * 0.31) % 1 < 0.5:
            d.point((x, y), F['frost']); d.point((x + 1, y), F['frost2'])
    for p, ti in zip(SPARK_T, SPARK_TIP):
        u = t - p; x, y = TIPS[ti]
        if -0.35 <= u < 0:
            cy = lerp(392, SURF + 5, ease((u + 0.35) / 0.35))
            d.polygon([(x, cy - 4), (x + 3, cy), (x, cy + 4), (x - 3, cy)], fill=F['frost'], outline=F['frost2'])
        elif 0 <= u < 0.25:
            d.polygon([(x, SURF + 1), (x + 3, SURF + 5), (x, SURF + 9), (x - 3, SURF + 5)], fill=F['frostR'])
        if 0 <= u < 0.75:                                                       # spark up the branch then along the trunk
            b = BR[ti]; L = b.L; tot = L + 120
            s = u / 0.75 * tot
            if s < L: px_, py_ = b.at(L - s)
            else: px_, py_ = TRUNK_P.at(max(0.0, TRUNK_S[ti] - (s - L) * TRUNK_S[ti] / 120))
            d.ellipse([px_ - 4, py_ - 4, px_ + 4, py_ + 4], fill=F['nerve2'])
            d.ellipse([px_ - 2, py_ - 2, px_ + 2, py_ + 2], fill=(255, 255, 255))
    fg_particles(im, t, hx('#e8a0b0'))
    return im

# ============================== BEAT 4: nerve route ==============================
def route_cam(lt):
    u = eio(lt / 4.5)
    return lerp(8.5, 8.0, u), (lerp(141, 140, u), lerp(143, 132, u))

def sc_route(lt):
    t = 13.0 + lt
    z, c = route_cam(lt); v = View(z, c)
    st = st_def(t=t, brain=0.6, art=1, frost=1.0, scoop=SCOOP, nerve=0.55 + 0.25 * ease(lt / 3), pulses=pulses_at(t),
                tongue=150.0, pons=ease((lt - 2.3) / 1.0))
    im = Image.new("RGB", (LW, LH), P['bg'])
    head_section(im, v, st)
    fg_particles(im, t, hx('#c89060'))
    return im, v

# ============================== BEAT 5 + 7: brain from the front (deepest, densest) ==============================
BR_Z, BR_C = 6.5, (135, 119)          # brief: z 6.8 (135,124); lowered so the forehead band clears the captions
def brain_signal(t):
    """thalamus flash + forehead after each arrival at the pons (beat 5 only)"""
    th, rise = 0.0, []
    for a_ in arrivals(17.3, 23.5):
        u = t - a_
        if 0 <= u < 0.15: rise.append(u / 0.15)
        if 0.15 <= u < 0.55: th = max(th, 1 - (u - 0.15) / 0.4)
    return th, rise

def sc_brain(lt):
    t = 17.5 + lt
    v = View(BR_Z + 0.25 * ease(lt / 6.0), BR_C)
    th, rise = brain_signal(t)
    on = ease((lt - 0.5) / 0.6)
    pulse2 = 0.5 + 0.5 * math.cos(2 * math.pi * 2.0 * (t - 18.0))
    st = st_def(t=t, art=2, sph=False, lower=0.5, frost=1.0, nerve=1.0, pulses=pulses_at(t), thal=th, pons=1.0,
                fore=on * (0.6 + 0.4 * pulse2), ping=((t - 18.0) * 2.0) % 1.0 if on > 0.5 else None, tongue=147.0)
    im = Image.new("RGB", (LW, LH), P['bg'])
    head_section(im, v, st)
    d = ImageDraw.Draw(im)
    for u in rise:                                                    # pons -> midline -> thalamus (relay)
        y = lerp(129, 117.5, u)
        p0, p1 = v.T((135, y + 1.6)), v.T((135, y))
        d.line([p0, p1], fill=F['nerve3'], width=4)
    if th > 0.2:                                                      # short fan from the relay (no cable to the forehead)
        for ex in (128, 135, 142):
            for k in range(3):
                q0 = v.T((lerp(135, ex, 0.15 + k * 0.25), lerp(115, 108, 0.15 + k * 0.25)))
                d.rectangle([q0[0] - 1, q0[1] - 1, q0[0] + 1, q0[1] + 1], fill=mix(P['ink'], F['nerve3'], th * (1 - 0.25 * k)))
    fg_particles(im, t, hx('#d890a0'))
    return im, v

PROBE_TIP = (127, 106)
PROBE_IN = (-6, 150)
def probe_u(lt):
    if lt < 0.4: return 0.0
    if lt < 1.1: return ease((lt - 0.4) / 0.7)
    if lt < 3.9: return 1.0
    return 1 - ease((lt - 3.9) / 0.6)

def sc_truth(lt):
    t = 28.5 + lt
    v = View(BR_Z, BR_C)
    pu = probe_u(lt)
    tip = v.T(PROBE_TIP)
    nop = np.hypot(XX - tip[0], YY - tip[1]) < 14
    pls = pulses_at(t) if lt > 3.9 else ()
    st = st_def(t=t, art=2, sph=False, lower=0.55, frost=1.0, nerve=0.85 + 0.15 * (lt > 3.9), pulses=pls, tongue=147.0, pons=1.0)
    st['nopial'] = nop
    im = Image.new("RGB", (LW, LH), P['bg'])
    info = head_section(im, v, st)
    if pu > 0:
        a = np.array(im)
        x0, y0 = PROBE_IN; x1, y1 = tip
        L = math.dist((x0, y0), (x1, y1)); ux, uy = (x1 - x0) / L, (y1 - y0) / L
        ex, ey = x0 + (x1 - x0) * pu, y0 + (y1 - y0) * pu           # probe tip now
        # cutaway window: bone + dura peeled back where the probe passes and around the tip
        along = (XX - x0) * ux + (YY - y0) * uy; perp = np.abs(-(XX - x0) * uy + (YY - y0) * ux)
        notch = (perp < 7) & (along > 0) & (along < L * pu + 6)
        WX, WY = v.WX, v.WY
        ro = v.ell(*CR_O); cav = v.ell(*CAV)
        boneN = notch & ro & ~cav & (WY < 136)
        a[boneN] = hx('#1e0e14'); a[boneN & ~erode(boneN)] = BONE_R[3]
        rr = np.hypot((WX - CAV[0]) / CAV[2], (WY - CAV[1]) / CAV[3]); dd = (1 - rr) * 19
        duraN = notch & cav & (dd < 0.8)
        a[duraN] = hx('#1e3a48')
        # small round cutaway window where the probe crosses scalp + bone + dura (opens as the probe arrives); the
        # brain surface is never cut: the tip rests on the cortex at PROBE_TIP
        wo = ease(min(1.0, pu * 2.5))
        if wo > 0:
            enter = exit_ = None
            for k in range(int(L * 2)):
                px_, py_ = x0 + ux * k * 0.5, y0 + uy * k * 0.5
                ix, iy = int(px_), int(py_)
                if not (0 <= ix < LW and 0 <= iy < LH): continue
                wx, wy = WX[iy, ix], WY[iy, ix]
                if enter is None and ((wx - CR_O[0]) / CR_O[2]) ** 2 + ((wy - CR_O[1]) / CR_O[3]) ** 2 < 1: enter = (px_, py_)
                if ((wx - CAV[0]) / CAV[2]) ** 2 + ((wy - CAV[1]) / CAV[3]) ** 2 < 1 and (1 - math.hypot((wx - CAV[0]) / CAV[2], (wy - CAV[1]) / CAV[3])) * 19 > 1.3:
                    exit_ = (px_, py_); break
            if enter is not None and exit_ is not None:
                cx_, cy_ = (enter[0] + exit_[0]) / 2, (enter[1] + exit_[1]) / 2
                rx_ = (abs(exit_[0] - enter[0]) / 2 + 4) * wo; ry_ = 11 * wo
                win = (((XX - cx_) / max(rx_, 0.5)) ** 2 + ((YY - cy_) / max(ry_, 0.5)) ** 2 < 1) & ~info['hems']
                win &= v.ell(*HEAD_E)
                if win.any():
                    a[win] = hx('#160a10')                                                 # dark hole (cut-away layers)
                    a[win & (BAYF < 0.25) & ((YY - cy_) > 0)] = hx('#24121a')
                    edge = win & ~erode(win)
                    a[edge & ro & ~cav] = BONE_R[4]                                        # bright cut bone edge
                    a[edge & ~ro] = hx('#e6a483')                                          # scalp cut edge
                    a[edge & cav] = F['duraL']                                             # dura cut edge
                    fl = (np.abs(np.hypot((XX - cx_) / max(rx_ + 2.5, 0.5), (YY - cy_) / max(ry_ + 2.5, 0.5)) - 1) < 0.12) \
                         & (YY < cy_ - ry_ * 0.2) & ~info['hems']                          # dura flap folded back above the hole
                    a[fl] = F['dura']; a[fl & (YY < cy_ - ry_ * 0.8)] = F['duraL']
        im = Image.fromarray(a); d = ImageDraw.Draw(im)
        d.line([(x0, y0), (ex - ux * 3, ey - uy * 3)], fill=P['ink'], width=7)
        d.line([(x0, y0), (ex - ux * 3, ey - uy * 3)], fill=F['probe'], width=5)
        d.line([(x0, y0 - 1), (ex - ux * 3, ey - uy * 3 - 1)], fill=hx('#d8e0ea'), width=1)
        d.line([(x0, y0 + 2), (ex - ux * 3, ey - uy * 3 + 2)], fill=hx('#5a6478'), width=1)
        d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=P['ink']); d.ellipse([ex - 3, ey - 3, ex + 3, ey + 3], fill=F['probeT'])
        if pu >= 1 and 1.1 <= lt < 2.3:                               # "no spark": a dim grey ring, nothing lights
            u = (lt - 1.1) / 1.2
            r = 6 + 10 * u
            for k in range(12):
                ang = k * math.pi / 6
                px_, py_ = ex + math.cos(ang) * r, ey + math.sin(ang) * r
                d.point((px_, py_), mix(hx('#7a8090'), P['ink'], u))
    return im, v

# ============================== BEAT 6: artery between the hemispheres ==============================
ART_Z, ART_C = 11.0, (135, 112)
def sc_artery(lt):
    t = 23.5 + lt
    v = View(ART_Z + 0.4 * ease(lt / 5.0), ART_C)
    part = ease((lt - 0.2) / 0.8)
    fl = lerp(1.0, 2.2, ease((lt - 0.8) / 2.0))
    st = st_def(t=t, art=2, sph=False, part=part, flow=fl, frost=0.0, nerve=0.0, tongue=147.0)
    im = Image.new("RGB", (LW, LH), P['bg'])
    head_section(im, v, st)
    d = ImageDraw.Draw(im)
    sw = ease((lt - 1.2) / 0.6)
    if sw > 0:                                                         # "maybe" widening: dashed wider outline, pulsing
        k = 0.5 + 0.5 * math.sin(2 * math.pi * 1.1 * (lt - 1.2))
        for x in (134.2 - part, 135.8 + part):
            w = 0.75 * (1.4 + 0.4 * k)
            for side in (-1, 1):
                X, _ = v.T((x + side * w / 2, 0))
                Ya, Yb = v.T((0, 105))[1], v.T((0, 122.5))[1]
                yy = Ya
                while yy < Yb:
                    d.line([(X, yy), (X, min(Yb, yy + 6))], fill=mix(P['ink'], F['pain'], 0.6 + 0.4 * k * sw), width=3)
                    yy += 9
        g = (lt * 1.1) % 1.0                                           # "?" glint (pixel question mark)
        if g < 0.6:
            qx, qy = v.T((138.4 + part, 107.0))
            k = sw * min(1.0, 1.6 * (1 - abs(g - 0.3) / 0.3 * 0.6))
            c = mix(P['ink'], hx('#ffe9a0'), k)
            Q = [".XXX.", "X...X", "...X.", "..X..", ".....", "..X.."]
            Z = 5                                                          # 5-canvas-px cells (20 px at 1080)
            for j, row in enumerate(Q if k > 0.5 else []):                 # dark outline, then the glyph
                for i, ch in enumerate(row):
                    if ch == "X": d.rectangle([qx + i * Z - 1, qy + j * Z - 1, qx + i * Z + Z, qy + j * Z + Z], fill=P['ink'])
            for j, row in enumerate(Q):
                for i, ch in enumerate(row):
                    if ch == "X": d.rectangle([qx + i * Z, qy + j * Z, qx + i * Z + Z - 1, qy + j * Z + Z - 1], fill=c)
    fg_particles(im, t, hx('#e07080'))
    return im, v

# ============================== BEATS 9-10: zoom out, reverse scan, gag, back to frame 0 ==============================
def tau_end(t): return round((t - (TOTAL - 1 / FPS)) * FPS) / FPS        # == 0 on the last frame (== frame 0)

def out_state(t):
    lt = t - 40.0
    if lt < 1.2:
        e = eio(lt / 1.2); z, c = lerp(6.0, HOOK_Z, e), (135, lerp(141, HOOK_C[1], e))
    else: z, c = HOOK_Z, HOOK_C
    if lt < 1.2: s = S1
    elif lt < 2.6: s = lerp(S1, S0, eio((lt - 1.2) / 1.4))
    else: s = S0
    if lt < 1.8: expr = "relieved"
    elif lt < 3.15: expr = "smile"
    elif lt < 3.85: expr = "glance"
    elif lt < 4.15: expr = "smile"
    else: expr = "neutral"
    return z, c, s, expr

# gag: the avatar's own viewer-left arm lifts the cone up beside the shoulder, glances at it, lowers it again.
# Arms are back at rest (None) from 44.15 s, so the last frame still equals frame 0.
GAG_ARM_KEYS = [(43.00, (66, 258), (64, 318)), (43.30, (68, 252), (86, 232)), (43.80, (68, 252), (86, 232)),
                (44.15, (66, 258), (64, 318))]

def gag_arms(t):
    k = _keys(GAG_ARM_KEYS, t)
    return (("L", k[0][0], k[0][1], k[1][0], k[1][1]),) if k and t < 44.15 else None

def gag_cone(t):
    """cone grip point (world) in the lifting hand, or None"""
    if t < 43.0 or t >= 44.15: return None
    k = _keys(GAG_ARM_KEYS, t)                                # None exactly on the first key (arm at rest, off frame)
    return k[1] if k else None                                # rises into view and drops out of frame with the hand

def sc_out(t):
    z, c, s, expr = out_state(t)
    gc = gag_cone(t)
    def post(im, T):
        if gc is not None: draw_cone(im, T, z, gc, True, 0.0, fingers=True)
    st = st_def(t=t, tissue=False, face="front", sph=False, art=1, frost=0.0, nerve=0.0, tongue=147.0)
    return body_view(z, c, expr, t, s, tau_end(t), arms=gag_arms(t), st=st, post=post)

# ============================== compositor ==============================
INSIDE = ("palate", "endings", "route", "brain", "artery", "truth", "warm")
def draw_lo(name, lt):
    t = lt + START[name]
    info = {}
    if name == "hook":
        if t < T_FLASH: return sc_hook(t), info
        im, v = sc_palate(t - 5.0); info['v'] = v
        im = compose(fade_top(im), SB.bd_tis(t), grid=False); draw_mini(im, "palate", t - 4.3); return im, info
    if name in ("out", "end"): return sc_out(t), info
    if name == "palate": im, v = sc_palate(lt)
    elif name == "endings": im, v = sc_endings(lt), None
    elif name == "route": im, v = sc_route(lt)
    elif name == "brain": im, v = sc_brain(lt)
    elif name == "artery": im, v = sc_artery(lt)
    elif name == "truth": im, v = sc_truth(lt)
    else: im, v = sc_warm(lt)
    info['v'] = v
    im = compose(fade_top(im), SB.bd_tis(t), grid=False)
    draw_mini(im, name, lt)
    draw_cameo(im, t)
    return im, info

def label_set(name, lt, info):
    """labels as (alpha, draw(D)) pairs: each fades in after its scene's wipe has finished (t_on >= 0.55 s) and fades out
    before the scene ends, so no label ghosts through the next wipe/dissolve"""
    v = info.get('v')
    out = []
    i = next(k for k, s in enumerate(SCN) if s[0] == name)
    dur = SCN[i][2] - SCN[i][1]
    def add(t_on, *args):
        a = min(ease((lt - t_on) / 0.25), ease((dur - 0.1 - lt) / 0.3))
        if a > 0.01: out.append((a, lambda D: lab(D, *args)))
    if name == "palate":
        add(0.4, pl2("ROOF OF MOUTH", "palate", hx('#ffb8c0')), 310, 640, v.T((129.5, 142.3)), hx('#ffb8c0'))
    elif name == "endings":
        add(0.6, pl2("NERVE ENDINGS", "cold sensors", F['nerve2']), 320, 560, TIPS[3], F['nerve2'])
    elif name == "route":
        add(0.6, pl2("FACE NERVE", "trigeminal", F['nerve2']), 330, 1290, v.T((146.4, 138.6)), F['nerve2'])
    elif name == "brain":
        add(0.6, pl2("MOUTH", "signal starts", F['nerve3']), 255, 1110, v.T((125.4, 141.0)), F['nerve3'])
        add(1.0, pl2("FOREHEAD", "pain felt", F['pain']), 260, 780, v.T((118.3, 108.0)), F['pain'])
    elif name == "artery":
        part = ease((lt - 0.2) / 0.8)
        add(1.0, pl2("BRAIN ARTERY", "cerebral", hx('#ff8a8a')), 275, 1000, v.T((134.2 - part, 117.0)), hx('#ff8a8a'))
    elif name == "truth":
        add(1.0, pl2("BRAIN TISSUE", "no pain sensors", hx('#f0c0c8')), 300, 760, v.T(PROBE_TIP), hx('#f0c0c8'))
    elif name == "warm":
        add(1.0, pl2("TONGUE", "warms the palate", hx('#ffb08a')), 305, 600, v.T((131, 143.4)), hx('#ffb08a'))
    return out

def render_scene(i, lt):
    name = SCN[i][0]
    t = SCN[i][1] + lt
    im, info = draw_lo(name, lt)
    big = None
    if name == "hook" and t >= T_FLASH:
        st_ = (t - T_FLASH) / 0.35
        if st_ < 1:
            z = lerp(1.6, 1.0, 1 - (1 - st_) ** 2)
            bw, bh = LW / z, LH / z
            l, tp = (LW - bw) / 2, min((LH - bh) / 2 + 10, LH - bh)
            big = im.resize((W, H), Image.NEAREST, box=(l, tp, l + bw, tp + bh))
    if big is None: big = im.resize((W, H), Image.NEAREST)
    for a_, draw in label_set(name, lt, info):
        if a_ >= 0.999:
            D = ImageDraw.Draw(big); D.fontmode = "1"; draw(D)
        else:
            lay = big.copy(); D = ImageDraw.Draw(lay); D.fontmode = "1"; draw(D)
            big = Image.blend(big, lay, a_)
    if name == "hook" and t >= T_FLASH:
        n = int((t - T_FLASH) * FPS + 1e-6)
        fl = 1.0 if n <= 1 else max(0.0, 1.0 - n / 12.0) ** 1.5
        if fl > 0: big = Image.blend(big, Image.new("RGB", big.size, (255, 255, 255)), fl)
    return big

def which(t):
    for i, (n, a, b) in enumerate(SCN):
        if a <= t < b: return i
    return len(SCN) - 1

DITH_FULL = None
def frame(t):
    if AV.avatar_sprite.cache_info().currsize > 40: AV.avatar_sprite.cache_clear()
    i = which(t)
    name, a, b = SCN[i]
    lt = t - a
    big = render_scene(i, lt)
    if name in WIPE_IN and lt < WIPE:
        pn, pa, pb = SCN[i - 1]
        prev = render_scene(i - 1, pb - pa + lt)
        yl = int(eio(lt / WIPE) * LH) * SC
        if yl < H - 40:
            prev.paste(big.crop((0, 0, W, yl)), (0, 0))
            D = ImageDraw.Draw(prev)
            D.rectangle([0, yl - 4, W, yl + 3], fill=P['white'])
            D.rectangle([0, yl + 4, W, yl + 7], fill=hx('#8fe6ff'))
            big = prev
    elif name in DISSOLVE_IN and lt < WIPE:                       # ordered-dither dissolve (pixel-sized Bayer cells)
        pn, pa, pb = SCN[i - 1]
        prev = np.array(render_scene(i - 1, pb - pa + lt))
        u = ease(lt / WIPE)
        m = np.repeat(np.repeat(BAYF < u, SC, 0), SC, 1)
        prev[m] = np.array(big)[m]
        big = Image.fromarray(prev)
    D = ImageDraw.Draw(big); D.fontmode = "1"
    draw_hud(D, t)
    draw_meter(D, t)
    draw_captions(D, t)
    return big

# timing hooks for the audio script (global seconds)
def spark_times(): return list(SPARK_T)
def pulse_times(): return list(PULSE_T)
def arrival_times(): return arrivals(17.3, 23.5)
