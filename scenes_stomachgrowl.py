"""05 Why your stomach growls (it's not begging for food), 45 s -- scenes, timeline, overlays, frame(t).
Copied from the 04 brain freeze structure. Reuses lib.py, avatar.py (variant A; new expressions/poses appended there),
scenes_gum / scenes_breath / scenes_breath2 / scenes_brainfreeze helpers (read-only).
Anatomy follows out/stomachgrowl/anatomy_brief.md: front view, person's left = viewer's right. Every organ is in avatar
world coords (BODY_C (135,240)) pushed through the scene camera; tubes (duodenum, jejunum/ileum, colon, pancreas,
esophagus) are drawn from per-pixel nearest-path fields (cKDTree), so rings, glows and contents move along the gut."""
from lib import *
import scenes_gum as SG
import scenes_breath as SB
import scenes_breath2 as S2
import scenes_brainfreeze as BF
import avatar as AV
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
from scenes_gum import YY, XX, compose, floaters, bd_body, BODY_FILL, BODY_LINE
from scenes_breath import erode, fade_top, BAYF
from scenes_breath2 import lab, grid_world
from scenes_brainfreeze import View, vor, shade4, tint, dimm, dith, cell_col, hsh, pl2, LBIG, LSM, _keys, fg_particles

TOTAL = 45.0
SCN = [("hook", 0.0, 5.0), ("fed", 5.0, 9.0), ("empty", 9.0, 13.0), ("wave", 13.0, 17.5), ("wall", 17.5, 23.5),
       ("sound", 23.5, 28.5), ("truth", 28.5, 36.0), ("eat", 36.0, 40.0), ("out", 40.0, 44.0), ("end", 44.0, 45.0)]
WIPE_IN = {"wave", "sound", "truth", "eat", "out"}   # slice wipes; hook->fed = flash; fed->empty = fast-forward; ->wall = dither
DISSOLVE_IN = {"wall"}
FF_IN = {"empty"}
WIPE = 0.5
START = {n: a for n, a, _ in SCN}
YEL = hx('#ffd84a')

G = {k: hx(v) for k, v in dict(
    st0='#4a2026', st1='#8a4a48', st2='#b86a64', st3='#d88c80', st4='#f0b0a0', ring='#ff9a9a',
    muc='#e8a090', mucD='#9a4e50', mucL='#f8c8b8', lum='#24121a', lumD='#140a10',
    food0='#3e2a1c', food1='#7a5a3c', food2='#a07c52', food3='#c8a070', crumb='#e8c898',
    gasF='#2a2f3c', gasL='#d8dce4', fluid='#c89a48', fluidL='#f0cc78', fluidD='#8a6a30',
    si0='#4e2224', si1='#9a4e4a', si2='#c46e68', si3='#dc8c84', si4='#f4b0a4', il2='#d4807c', du2='#d88478',
    col0='#2e1c1c', col1='#5a3634', col2='#7a4e4a', col3='#946460', col4='#a87870',
    liv0='#24140e', liv1='#4a2a1e', liv2='#5a382a', liv3='#7a4a3a', liv4='#8e5a46',
    gb0='#2a2a14', gb2='#5e5a30', gb3='#7a7440', pan0='#3a2e14', pan1='#8a7440', pan2='#b09650', pan3='#c8a860', pan4='#dcc078',
    spl0='#200c1e', spl1='#40183c', spl2='#5a2a52', spl3='#6e3a66', spl4='#84507a',
    dia='#c07090', tendon='#e0c0c8', eso0='#5a3030', eso='#e0a090', esoD='#a06058',
    wave='#9fe8de', waveH='#e8fffa', sound='#cfe8f0', lime='#b8ee5a', limeH='#efffc0',
    art='#e0404a', artW='#5a1018', vein='#7a1c2a', veinW='#3a0a12', lymph='#f0e0a8',
    fat0='#2a2216', fat1='#4e4028', fat2='#6a5834', fat3='#8a7444', fat4='#a89058',
    skin='#c27a62', mus='#8a3a40', musD='#5a2228', perit='#e8c8b8', bone='#a89a84',
    bact='#b89ad0', mucus='#f0e0a8', icon='#ffd27a').items()}
ST_R = (G['st0'], G['st1'], G['st2'], G['st3'], G['st4'])
SI_R = (G['si0'], G['si1'], G['si2'], G['si3'], G['si4'])
DU_R = (G['si0'], G['si1'], G['du2'], G['si3'], G['si4'])
COL_R = (G['col0'], G['col1'], G['col2'], G['col3'], G['col4'])
LIV_R = (G['liv0'], G['liv1'], G['liv2'], G['liv3'], G['liv4'])
PAN_R = (G['pan0'], G['pan1'], G['pan2'], G['pan3'], G['pan4'])
SPL_R = (G['spl0'], G['spl1'], G['spl2'], G['spl3'], G['spl4'])
FAT_R = (G['fat0'], G['fat1'], G['fat2'], G['fat3'], G['fat4'])
FOOD_R = (G['food0'], G['food1'], G['food2'], G['food3'], G['crumb'])
BONE_R = (hx('#3a332b'), hx('#6a5f52'), hx('#a89a84'), hx('#cfc2a8'), hx('#ece2cc'))
MUS_R = (hx('#24121a'), hx('#4a1e26'), hx('#6a2a34'), hx('#8a3a44'), hx('#a84a54'))

# ============================== captions (global time) ==============================
CAPS = [(0.6, 4.2, ["Quiet room. Tummy **growls**.", "Is it **hungry**? Not quite."]),
        (5.2, 8.9, ["Full gut: food **muffles**", "the noise."]),
        (9.4, 12.95, ["Squeeze **gas** and water", "and it gurgles."]),
        (13.55, 17.2, ["Every couple of hours, a", "**cleaning** wave sweeps by."]),
        (17.75, 23.3, ["It **sweeps** out leftovers,", "mucus and germs."]),
        (24.0, 28.3, ["Not just the stomach.", "**Empty** gut = no padding."]),
        (28.9, 32.4, ["A growl doesn't always", "mean **hungry**."]),
        (32.5, 36.0, ["It's the **cleaning** crew", "on a fasting timer."]),
        (36.45, 39.95, ["Eat, and the wave **stops.**", "Sounds get muffled."]),
        (40.62, 44.15, ["Just **housekeeping.**", "Carry on."])]
CAP_GY = 196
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
STAGES = [(5.0, 9.0, "AFTER A MEAL", hx('#e8c898')), (9.0, 13.0, "HOURS LATER", hx('#b8c8e8')),
          (13.0, 28.5, "CLEAN-UP WAVE", G['wave']), (28.5, 36.0, "THE TRUTH", hx('#7de0a8')),
          (36.0, 41.5, "EAT AGAIN", hx('#ffb08a'))]
BEATS = [b for _, b, _ in SCN[:9]]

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
    if t - st[0] < 0.5: col = mix(P['white'], col, ease((t - st[0]) / 0.5))
    col = mix(P['bg'], col, a)
    x, y = 50, 30
    for ox in (0, 20):
        D.polygon([(x + ox - 2, y - 3), (x + ox + 18, y + 14), (x + ox - 2, y + 31)], fill=P['ink'])
        D.polygon([(x + ox, y), (x + ox + 15, y + 14), (x + ox, y + 28)], fill=col)
    f = font(48); top = f.getbbox(st[2])[1]
    D.text((x + 50, y - top), st[2], font=f, fill=col, stroke_width=4, stroke_fill=P['ink'])
    cur = max(i for i, b in enumerate(BEATS) if b <= t)
    for i in range(len(BEATS)):
        dx = x + i * 26; dy = 76
        pc = next((s[3] for s in STAGES if s[0] <= BEATS[i] < s[1]), P['dim'])
        if i < cur: c, r = mix(P['bg'], pc, 0.75 * a), 6
        elif i == cur: c, r = mix(P['bg'], P['white'] if (t * 2) % 1 < 0.5 else pc, a), 8
        else: c, r = mix(P['bg'], hx('#3a4252'), a), 5
        D.rectangle([dx - r - 2, dy + 8 - r - 2, dx + r + 2, dy + 8 + r + 2], fill=P['ink'])
        D.rectangle([dx - r, dy + 8 - r, dx + r, dy + 8 + r], fill=c)

def noise_frac(t):
    if t < 5.0: return 0.0
    if t < 9.0: return 0.18 + 0.03 * math.sin(t * 5.0)
    if t < 13.0: return lerp(0.18, 0.55, ease((t - 9.2) / 3.6))
    if t < 17.5: return lerp(0.55, 0.9, ease((t - 13.0) / 4.3))
    if t < 18.0: return lerp(0.9, 1.0, ease((t - 17.5) / 0.5))
    if t < 28.5: return 1.0
    if t < 36.0: return 1.0
    return lerp(1.0, 0.14, ease((t - 36.3) / 3.2))

NOISE_C = hx('#ffc05a')
def draw_meter(D, t):
    a = hud_alpha(t)
    if a <= 0.01: return
    x, y, w, h = 50, 136, 420, 34
    f = font(40); top = f.getbbox("G")[1]
    D.text((x, 104 - top), "GUT NOISE", font=f, fill=mix(P['bg'], hx('#ffe0a0'), a), stroke_width=4, stroke_fill=P['ink'])
    D.rectangle([x, y, x + w, y + h], fill=P['ink'], outline=mix(P['bg'], P['dim'], a), width=3)
    fr = noise_frac(t)
    full = 17.5 <= t < 36.0
    puls = 0.5 + 0.5 * math.sin(2 * math.pi * 2.0 * t) if full else 0.0
    c = mix(NOISE_C, hx('#fff0c0'), 0.4 * puls)
    fw = int((w - 12) * fr)
    if fw > 0:
        D.rectangle([x + 6, y + 6, x + 6 + fw, y + h - 6], fill=mix(P['bg'], c, a))
        D.rectangle([x + 6, y + 6, x + 6 + fw, y + 11], fill=mix(P['bg'], mix(c, (255, 255, 255), 0.4), a))
    for k in range(1, 4):
        D.line([x + w * k / 4, y + h - 8, x + w * k / 4, y + h - 4], fill=mix(P['bg'], P['dim'], a), width=2)
    for k in range(3):                                                         # little sound-wave glyph after the label
        xx = x + font(40).getlength("GUT NOISE") + 22 + k * 12
        hh = 6 + 5 * k
        D.arc([xx - hh, 120 - hh, xx + hh, 120 + hh], -50, 50, fill=mix(P['bg'], hx('#ffe0a0'), a * (0.9 - 0.2 * k)), width=4)

# ============================== world geometry (avatar world coords, anatomy brief sec. 1) ==============================
def _closed(pts, n=5): return smooth_path(pts + pts[:2], n).pts[n:-1]
DIAPH = SB.diaph_curve(0.0, 0.0)                               # breath DIAPH0: domes (112,222) / (162,228), centre 235
def diaph_y(x): return SB.diaph_y(x, DIAPH)
DIA_TH = 4.0                                                   # band thickness (draw_diaph th): organs start under it
# stomach outlines (greater curve from the cardia over the fundus to the pylorus, then the lesser curve back);
# the fundus is tucked under the person's-left (viewer's-right) dome: every top point is >= diaph_y + DIA_TH
_LC = [(124, 284), (131, 282), (137, 283.5), (143, 280), (148, 271), (150.5, 257), (150.5, 246)]
STOM_E_C = [(150.5, 240.5), (155, 236.5), (162, 234), (170, 235.5), (178, 239.5), (184, 246.5), (186.5, 256), (185.5, 268),
            (181, 280), (173, 290), (161, 297), (147, 298), (135, 295), (124, 291)] + _LC
STOM_F_C = [(150.5, 240.5), (155, 236.5), (162, 234), (170, 235.5), (178, 239.5), (185, 245.5), (189, 253), (190, 265),
            (190, 279), (186, 293), (177, 304), (162, 311), (147, 309), (135, 302), (124, 292)] + _LC
STOM_E, STOM_F = _closed(STOM_E_C), _closed(STOM_F_C)
N_GREATER = 15 * 5                                             # smoothed points on the greater curve

class Tube:
    """dense centreline + KD tree: per-pixel nearest arc length s, distance d, signed normal offset n, normal (Nx, Ny)"""
    def __init__(self, ctrl, n=8, step=0.3):
        P_ = np.array(densify(smooth_path(ctrl, n).pts, step), float)
        seg = np.hypot(*np.diff(P_, axis=0).T); P_ = P_[np.r_[True, seg > 1e-6]]
        seg = np.hypot(*np.diff(P_, axis=0).T)
        self.P = P_; self.S = np.r_[0.0, np.cumsum(seg)]; self.L = float(self.S[-1])
        tg = np.gradient(P_, axis=0); tg /= np.maximum(1e-9, np.hypot(tg[:, 0], tg[:, 1]))[:, None]
        self.N = np.stack([-tg[:, 1], tg[:, 0]], 1)
        self.tree = cKDTree(P_)
    def at(self, s):
        s = np.clip(s, 0, self.L); return float(np.interp(s, self.S, self.P[:, 0])), float(np.interp(s, self.S, self.P[:, 1]))
    def nrm(self, s):
        i = int(np.clip(np.searchsorted(self.S, s), 0, len(self.S) - 1)); return self.N[i]
    def s_of(self, pt): return float(self.S[self.tree.query(pt)[1]])
    def field(self, WX, WY, maxd):
        q = np.stack([WX.ravel(), WY.ravel()], 1)
        d, i = self.tree.query(q, distance_upper_bound=maxd)
        ok = i < len(self.P); i2 = np.where(ok, i, 0)
        off = q - self.P[i2]; N = self.N[i2]
        n = (off * N).sum(1)
        shp = WX.shape
        return dict(s=self.S[i2].reshape(shp), d=np.where(ok, d, np.inf).reshape(shp), n=n.reshape(shp),
                    Nx=N[:, 0].reshape(shp), Ny=N[:, 1].reshape(shp))

ES = Tube([(138.5, 198), (139.5, 212), (141, 224), (143, 232), (146.5, 237.5), (151, 241.5)])
STC = Tube([(167, 238), (169, 250), (168, 264), (163, 277), (154, 287), (142, 290), (131, 288.5), (121, 287.5)])
DU = Tube([(123, 287.5), (116, 286), (109.5, 288), (105.5, 293), (104.5, 300), (105, 307), (108, 312.5), (115, 315.5),
           (126, 316.5), (137, 316), (145, 313), (149.5, 307), (150.5, 300), (150, 296)])
JI = Tube([(150, 296), (154, 301), (162, 304), (178, 304), (184, 306), (186, 309), (184, 312.5), (176, 313), (147, 313),
           (141, 315), (139, 318), (141, 321), (147, 322), (178, 322), (184, 324), (186, 327), (184, 330), (176, 331),
           (104, 331), (98, 333), (96.5, 336), (98, 339), (104, 340), (160, 340), (166, 342), (168, 345), (166, 348),
           (160, 349), (106, 349), (98, 348), (90, 346.5)])
CO = Tube([(85, 356), (83.5, 342), (82.5, 322), (83, 305), (85, 295), (91, 291), (99, 296), (112, 303), (126, 308.5),
           (135, 310.5), (146, 308.5), (160, 303), (174, 296), (183, 286), (187.5, 274), (190, 279), (191, 296),
           (190.5, 318), (189, 338), (187, 356)])
PA = Tube([(118, 307), (124, 303), (134, 298), (146, 292), (160, 284), (172, 277), (181, 271), (186.5, 267.5)])
ARC = Tube([(119.5, 290.5), (112.5, 293), (110, 299.5), (110.5, 306.5), (114, 311), (124, 312.2), (136, 312), (143.5, 309.5)])
AO = Tube([(138.2, 226), (138.6, 260), (138.6, 300), (138.2, 352)])
IVC = Tube([(129.8, 228), (130.2, 262), (130.2, 300), (130.6, 352)])
SMA = [[(138.4, 284), (137, 296), (139, 307), (152, 309.5), (170, 309)], [(137, 296), (133, 312), (136, 326.5), (160, 327.5), (178, 327)],
       [(133, 312), (128, 327), (122, 335.5), (106, 336)], [(128, 327), (126, 340), (120, 344.5), (104, 345)],
       [(136, 326.5), (150, 335.5), (162, 336)], [(139, 307), (145, 317.5), (170, 318)]]
SMV = [[(x - 1.6, y + 1.6) for x, y in br] for br in SMA]
SMA_T = [Tube(b, 6, 0.4) for b in SMA]; SMV_T = [Tube(b[::-1], 6, 0.4) for b in SMV]
L_STC = STC.L
S_ANT = STC.s_of((152, 288.5))                                # antrum: where the cleaning wave starts
G_DU0 = L_STC; G_JI0 = L_STC + DU.L

LIVER = ([(x, diaph_y(x) + DIA_TH - 0.4) for x in range(80, 144, 4)] +
         [(144, 236.5), (150, 241.2), (156, 245.5), (157, 248), (152, 251), (142, 256), (130, 262), (116, 267), (102, 269),
          (90, 267), (82, 262), (78.5, 254)])
GB = (109.5, 270.5, 3.4, 4.8)
SPL = (189.5, 252, 5.2, 13.5)
ILIAC_A = [Tube([(138.4, 340), (128, 356), (116, 376)], 6, 0.4), Tube([(138.4, 340), (148, 356), (158, 376)], 6, 0.4)]
ILIAC_V = [Tube([(112, 378), (122, 358), (130.4, 344)], 6, 0.4), Tube([(154, 378), (144, 360), (130.4, 344)], 6, 0.4)]
PUBIS_L = [(100, 352), (108, 358), (126, 368), (133.5, 370), (133.5, 375), (124, 374), (106, 364), (98, 357)]
BLADDER = (135, 372, 12, 8.5)
ILIUM_L = [(75, 324), (82, 318), (94, 321), (104, 334), (108, 350), (100, 354), (88, 342), (78, 336)]
HW_SI, WALL_SI = 3.4, 1.25

# ============================== fields per camera (cached) ==============================
_FC = {}
def fields(v):
    key = (round(v.z, 4), round(v.c[0], 3), round(v.c[1], 3))
    f = _FC.get(key)
    if f is not None: return f
    WX, WY = v.WX, v.WY
    f = dict(du=DU.field(WX, WY, 6), ji=JI.field(WX, WY, 6), co=CO.field(WX, WY, 7), pa=PA.field(WX, WY, 9),
             es=ES.field(WX, WY, 6), stc=STC.field(WX, WY, 60), arc=ARC.field(WX, WY, 2), ao=AO.field(WX, WY, 3),
             ivc=IVC.field(WX, WY, 3))
    f['torso'] = v.poly(AV.torso_poly(0))
    if len(_FC) > 3: _FC.clear()
    _FC[key] = f
    return f

def smoothstep(e0, e1, x): x = np.clip((x - e0) / (e1 - e0), 0, 1); return x * x * (3 - 2 * x)

# ============================== cleaning-wave profile ==============================
def wave_prof(Garr, front, t, g0, rings=3, glow=True):
    """rings (0..1 squeeze), glow (0..1) and 'ahead' (contents pushed: slight widening) along gut coordinate Garr"""
    rel = front - Garr
    ok = Garr >= g0
    pulse = 0.72 + 0.28 * math.sin(2 * math.pi * 2.0 * t)
    ring = np.zeros_like(Garr, dtype=float)
    for k in range(rings):
        ring = np.maximum(ring, np.exp(-((rel - 2.0 - 17.0 * k) / 2.1) ** 2) * pulse * (1 - 0.1 * k))
    ring = np.where(ok, ring, 0.0)
    gl = (np.where(ok & (rel >= -2.5) & (rel <= 46), 0.78 + 0.22 * np.clip(1 - rel / 46.0, 0, 1), 0.0) +
          np.where(ok & (rel > 46) & (rel <= 58), 0.78 * (58 - rel) / 12, 0.0)) if glow else 0.0 * ring
    ahead = np.where(rel < 0, np.exp(-((rel + 6) / 4.5) ** 2), 0.0)
    return ring, gl, ahead

def st_def(**kw):
    s = dict(t=0.0, fill=1.0, food_top=241.5, food_cut=0.0, gas=0.0, gas_y=246.0, fluid=0.0, fluid_y=292.0, ripple=0.6,
             wave=None, wave_a=1.0, glow_st=0.0, duo_flash=0.0, squeeze=None, contents="chyme", push=None, throb=0.0,
             rings=(), muffle=False, motilin=(), bolus=None, only_neigh=False, dim=1.0, duo_food=(), lime_tick=None,
             bright=1.0, ji_items=(), food_on=True)
    s.update(kw); return s

# ============================== drawing helpers ==============================
def pil_do(a, fn):
    im = Image.fromarray(a); fn(ImageDraw.Draw(im), im); a[:] = np.array(im)

def vline(d, v, pts, w, col):
    d.line([v.T(q) for q in pts], fill=col, width=max(1, int(round(w * v.z))), joint="curve")

def vessel_cells(d, v, tube, t, speed, n, w, lumc, wallc, u0=0.3, u1=1.0, cells=True, dark=False):
    """small vessel: dark wall, red lumen, red cells (dark -> bright red along the flow), never blue"""
    pts = [v.T(q) for q in tube.P[::6]] + [v.T(tuple(tube.P[-1]))]
    ww = max(1, int(round(w * v.z)))
    d.line(pts, fill=wallc, width=ww + 2, joint="curve")
    d.line(pts, fill=lumc, width=ww, joint="curve")
    if not cells: return
    r = max(0.5, 0.42 * w * v.z)
    for i in range(n):
        s = (i * tube.L / n + t * speed) % tube.L
        x, y = v.T(tube.at(s)); u = lerp(u0, u1, s / tube.L)
        c = mix(hx('#5a1420'), hx('#a02838'), u) if dark else cell_col(u)
        if r < 1.2: d.rectangle([x - 0.5, y - 0.5, x + 0.5, y + 0.5], fill=c)
        else:
            d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=mix(c, P['ink'], 0.3))
            if r >= 2: d.ellipse([x - r + 1, y - r * 0.8 + 1, x + r - 1, y + r * 0.8 - 1], fill=c)

def spine_bone(d, v, y0=146, y1=356):
    """vertebral bodies in dim bone tones + dark discs (replaces breath2's slate spine2 in this video)"""
    for yy in range(y0, y1, 8):
        d.rectangle([v.T((131.5, yy)), v.T((138.5, yy + 5.5))], fill=hx('#5a5044'))
        d.line([v.T((131.5, yy)), v.T((138.5, yy))], fill=hx('#7a6e5e'), width=1)
        d.line([v.T((131.5, yy + 6.5)), v.T((138.5, yy + 6.5))], fill=hx('#2a221c'), width=max(1, int(round(v.z))))

def tissue_fill(a, v, win, st):
    """mesentery / retroperitoneal fat lobules + fine capillaries (dim): no bare grid inside the body"""
    WX, WY = v.WX, v.WY
    d1, gap, cid = vor(WX, WY, 4.2, 5.0)
    vv = 0.5 + 0.22 * (cid - 0.5) - 0.3 * np.clip(d1 - 0.4, 0, 1)
    shade4(a, win, (hx('#20140e'), hx('#3e2a1c'), hx('#584028'), hx('#6e5232'), hx('#82623c')), vv, outline=False)
    a[win & (gap < 0.06)] = hx('#2a1810')
    a[win & (d1 < 0.1) & (cid > 0.6)] = hx('#6a3a28')                           # adipocyte nuclei
    if v.z >= 1.5:
        cap = np.abs(np.sin(WX * 0.8 + 2.2 * np.sin(WY * 0.33)) * np.sin(WY * 0.6 + 1.7 * np.sin(WX * 0.29))) < 0.03
        a[win & cap] = hx('#6a2430')
    dimm(a, win, 0.6)
    dimm(a, win & (WY > 352), 0.6)                                             # below the pelvis: thighs, darker

def chest_layer(a, v, win, st):
    """above the diaphragm (dim): spine, airway, lungs, heart (breath2 drawing)"""
    im = Image.fromarray(a); d = ImageDraw.Draw(im); T, z = v.T, v.z
    spine_bone(d, v); S2.airway2(d, T, z, False)
    S2.paint_lungs2(im, T, z, 0.0, DIAPH, v.WX, v.WY)
    S2.heart2(im, T, z, 0.0, S2.heart_hb(1.1 * st['t']))
    b = np.array(im)
    above = win & (v.WY < np.interp(v.WX, [p[0] for p in DIAPH], [p[1] for p in DIAPH]) + 2)
    a[above] = b[above]
    dimm(a, above, 0.55)

def ribs_layer(a, v, win):
    im = Image.fromarray(a)
    S2.ribs_overlay(im, v.T, v.z, 0.0, a_rib=0.38, a_ic=0.16)
    b = np.array(im); a[win] = b[win]

def tube_masks(f, hw, wall):
    m = f['d'] < hw
    lum = f['d'] < np.maximum(0.0, hw - wall)
    return m, lum

def shade_tube(a, v, f, m, lum, hw, ramp, lumc, st, kind="si"):
    """cut-open gut tube: shaded muscular wall (lit top-left), dark lumen with mucosa fuzz and folds"""
    d, n, Ny, Nx, s = f['d'], f['n'], f['Ny'], f['Nx'], f['s']
    oy = n * Ny; ox = n * Nx
    vv = 0.72 - 0.42 * (d / np.maximum(hw, 0.5)) ** 2 - 0.34 * (oy + 0.5 * ox) / np.maximum(hw, 0.5)
    wallm = m & ~lum
    shade4(a, wallm, ramp, vv, outline=False)
    if v.z >= 1.4:
        a[wallm & (np.abs(np.sin(s * 2.4)) < 0.16) & (d < hw - 0.5)] = ramp[1]          # circular muscle striations
    a[m & ~erode(m)] = ramp[0]
    if lum.any():
        a[lum] = lumc
        fz = lum & ~erode(lum)
        a[fz & (BAYF < 0.6)] = mix(ramp[3], lumc, 0.35)                               # villi fuzz on the lining
        if v.z >= 1.4:
            fold = lum & (np.abs(np.sin(s * 1.35 + 0.4)) < 0.2) & erode(lum)
            a[fold & (BAYF < 0.5)] = mix(ramp[2], lumc, 0.55)                          # plicae (circular folds)
    return wallm

def contents_draw(a, v, tube, lum, items):
    """items: (s, offset, kind, r) along a tube; drawn into its lumen only (no spill onto the wall)"""
    if not items: return
    b = a.copy(); im = Image.fromarray(b); d = ImageDraw.Draw(im)
    for s, off, kind, r in items:
        x, y = tube.at(s); N = tube.nrm(s); x += N[0] * off; y += N[1] * off
        X, Y = v.T((x, y)); R = max(1.0, r * v.z)
        if kind == "gas":
            d.ellipse([X - R, Y - R, X + R, Y + R], fill=G['gasF'], outline=G['gasL'])
            d.point((X - R * 0.4, Y - R * 0.45), (255, 255, 255))
        elif kind == "drop":
            d.ellipse([X - R, Y - R, X + R, Y + R], fill=G['fluid']); d.point((X - R * 0.3, Y - R * 0.3), G['fluidL'])
        elif kind == "chyme":
            d.ellipse([X - R, Y - R * 0.8, X + R, Y + R * 0.8], fill=G['food2'], outline=G['food1'])
            d.point((X - R * 0.3, Y - R * 0.3), G['food3'])
        elif kind == "lime":
            d.rectangle([X - 1, Y - 1, X + 1, Y + 1], fill=G['lime'])
    b = np.array(im); a[lum] = b[lum]

def gut_coord(f, which):
    if which == "st": return f['stc']['s']
    if which == "du": return f['du']['s'] + G_DU0
    return f['ji']['s'] + G_JI0

# ============================== the abdomen (cutaway) ==============================
def stom_outline(fill):
    return [(lerp(e[0], g[0], fill), lerp(e[1], g[1], fill)) for e, g in zip(STOM_E, STOM_F)]

def draw_stomach(a, v, f, st, win):
    t = st['t']; z = v.z
    pts = stom_outline(st['fill'])
    m = v.poly(pts) & win
    if not m.any(): return m, m
    WX, WY = v.WX, v.WY
    sc = f['stc']; s, n = sc['s'], sc['n']
    dep = distance_transform_edt(m) / z
    ant = smoothstep(S_ANT - 22, S_ANT + 6, s)
    wall = 2.4 + 1.5 * ant + 1.2 * smoothstep(L_STC - 6, L_STC, s)              # thicker antrum + pyloric sphincter
    rp = st['ripple']
    if rp > 0:                                                                 # slow peristaltic ripples body -> antrum
        for k in range(2):
            pos = ((t / 3.0 + k * 0.5) % 1.0) * (L_STC + 10) - 5
            wall = wall + rp * 1.6 * np.exp(-((s - pos) / 3.2) ** 2) * smoothstep(8, 20, s)
    ring = gl = 0.0
    if st['wave'] is not None:
        ring, gl, _ = wave_prof(s, st['wave'], t, S_ANT - 4)
        ring = ring * st['wave_a']; gl = gl * st['wave_a']
        wall = wall + 5.0 * ring
    if st['glow_st'] > 0:
        gl = np.maximum(gl, st['glow_st'] * (0.55 + 0.45 * math.sin(2 * math.pi * 1.6 * t)) * ant)
    rug = np.sin(n * 1.45 + 1.5 * np.sin(s * 0.22 + n * 0.15) + 0.5 * np.sin(s * 0.9))
    fill = st['fill']
    inner = dep > wall + (0.55 + 0.75 * rug) * (1 - 0.75 * fill)
    lum = m & inner
    wallm = m & ~lum
    # wall: serosa line, muscle (fibre stripes), mucosa (pale, rugae edge)
    light = 0.78 - 0.28 * (WX - 150) / 40 - 0.22 * (WY - 236) / 70
    mus = wallm & (dep < wall * 0.68)
    shade4(a, mus, ST_R, light - 0.15 * (dep < 0.9), outline=False)
    if z >= 1.4:
        a[mus & (np.abs(np.sin(s * 1.6 + n * 0.5)) < 0.14) & (dep > 0.7)] = ST_R[1]      # muscle fibre bundles
    mu = wallm & ~mus
    shade4(a, mu, (G['mucD'], G['mucD'], G['muc'], G['mucL'], G['mucL']), light + 0.1 * rug, outline=False)
    a[m & ~erode(m)] = ST_R[0]
    if np.ndim(ring) and np.max(ring) > 0.02:
        rm = wallm & (ring > 0.25)
        tint(a, rm, G['ring'], 0.55)
    # lumen
    if lum.any():
        a[lum] = G['lum']
        rf = lum & (rug > 0.45 - 0.5 * fill)                                     # rugae folds visible in the collapsed lumen
        a[rf] = mix(G['mucD'], G['lum'], 0.5)
        a[rf & (rug > 0.85)] = mix(G['muc'], G['lum'], 0.45)
        a[lum & ~erode(lum) & (BAYF < 0.6)] = mix(G['muc'], G['lum'], 0.4)
        # food (dull brown/tan, chunky, slowly churning)
        food = lum & (WY > st['food_top']) & (s >= st['food_cut']) & st['food_on']
        if food.any():
            d1, gp, cid = vor(WX + 0.5 * math.sin(t * 0.7), WY - 0.25 * t, 1.6, 7.0)
            shade4(a, food, (G['food0'], G['food0'], G['food1'], G['food2'], G['food3']),
                   0.3 + 0.45 * cid - 0.3 * (gp < 0.1) + 0.1 * np.sin(WX * 0.9) - 0.15 * (WY - 250) / 60, outline=False)
            a[food & (d1 < 0.11) & (cid > 0.75)] = G['food3']
            top = food & ~np.roll(food, 1, axis=0)
            a[top & (WY > st['food_top'] + 0.3)] = G['food3']
        # gas pocket at the top of the fundus, flat lower edge (air-fluid level)
        if st['gas'] > 0:
            gm = lum & (WY < st['gas_y']) & ~food
            a[gm] = mix(G['lum'], G['gasF'], st['gas'])
            a[gm & (BAYF < 0.12)] = mix(G['gasF'], G['gasL'], 0.25 * st['gas'])
            lvl = lum & (np.abs(WY - st['gas_y']) < 0.55 / z + 0.25) & ~food
            a[lvl] = mix(G['lum'], G['gasL'], 0.8 * st['gas'])
        if st['fluid'] > 0:
            fm = lum & (WY > st['fluid_y']) & ~food
            a[fm] = mix(G['lum'], G['fluid'], st['fluid'])
            a[fm & (BAYF < 0.25)] = mix(G['lum'], G['fluidD'], st['fluid'])
            a[lum & (np.abs(WY - st['fluid_y']) < 0.5) & ~food] = mix(G['lum'], G['fluidL'], st['fluid'])
    if np.ndim(gl) and np.max(gl) > 0.01:
        gw = wallm & (gl > 0.02)
        a[gw] = (a[gw] * (1 - 0.72 * gl[gw, None]) + np.array(G['wave']) * 0.72 * gl[gw, None]).astype(np.uint8)
        gi = lum & (gl > 0.02)
        a[gi] = (a[gi] * (1 - 0.35 * gl[gi, None]) + np.array(G['waveH']) * 0.35 * gl[gi, None]).astype(np.uint8)
    if st['throb'] > 0: tint(a, wallm, G['ring'], 0.45 * st['throb'])
    return m, lum

def draw_tube(a, v, f, st, key, tube, ramp, g0, win, items=(), hw0=HW_SI, wall0=WALL_SI, flash=0.0):
    t = st['t']
    ff = f[key]; s = ff['s']
    G_ = s + g0
    hw = np.full(s.shape, hw0); wall = np.full(s.shape, wall0)
    gl = None
    if st['wave'] is not None:
        ring, gl, ahead = wave_prof(G_, st['wave'], t, S_ANT - 4)
        ring = ring * st['wave_a']; gl = gl * st['wave_a']
        hw = hw * (1 - 0.64 * ring) * (1 + 0.18 * ahead * st['wave_a']); wall = wall + 1.1 * ring
    if st['squeeze'] is not None and key == "ji":                              # beat 3: one ordinary squeeze ring
        sq = np.exp(-((s - st['squeeze']) / 2.2) ** 2)
        hw = hw * (1 - 0.45 * sq); wall = wall + 0.8 * sq
    m, lum = tube_masks(ff, hw, wall)
    m &= win; lum &= win
    wallm = shade_tube(a, v, ff, m, lum, hw, ramp, G['lum'], st)
    if st['wave'] is not None and np.max(ring) > 0.02:
        tint(a, wallm & (ring > 0.3), G['ring'], 0.5)
    if st['squeeze'] is not None and key == "ji":
        tint(a, wallm & (sq > 0.3), G['ring'], 0.45)
    contents_draw(a, v, tube, lum, items)
    if gl is not None and np.max(gl) > 0.01:
        gw = m & (gl > 0.02)
        k = 0.72 * gl[gw, None]
        a[gw] = (a[gw] * (1 - k) + np.array(G['wave']) * k).astype(np.uint8)
        hot = m & (gl > 0.9)
        a[hot & (BAYF < 0.6)] = G['waveH']
        rr_ = m & ~lum & (ring > 0.4)
        a[rr_] = G['waveH']                                                         # squeeze rings: bright bands
        ed = m & ~erode(m) & (gl > 0.3)
        a[ed] = mix(G['waveH'], G['wave'], 0.3)                                     # lit tube outline along the zone
        lz = lum & (gl > 0.3)
        a[lz] = (a[lz] * 0.5 + np.array(G['wave']) * 0.5).astype(np.uint8)
    if flash > 0:
        fm = m & (s < 34)
        a[fm] = (a[fm] * (1 - 0.5 * flash) + np.array(G['wave']) * 0.5 * flash).astype(np.uint8)
    if st['throb'] > 0: tint(a, wallm, G['ring'], 0.45 * st['throb'])
    return m, lum

def solid_tube(a, v, f, key, hwf, ramp, win, tex=None):
    ff = f[key]; s, d = ff['s'], ff['d']
    hw = hwf(s)
    m = (d < hw) & win
    if not m.any(): return m
    vv = 0.72 - 0.45 * (d / hw) ** 2 - 0.3 * (ff['n'] * ff['Ny'] + 0.5 * ff['n'] * ff['Nx']) / hw
    shade4(a, m, ramp, vv, outline=True)
    if tex is not None: tex(a, m, s, d, hw)
    return m

def gut_section(im, v, st, win=None):
    """the whole abdominal cutaway into im (canvas RGB) for camera v; win = bool window (torso or avatar x-ray window)"""
    a = np.array(im); base = a.copy()
    f = fields(v)
    win = f['torso'] if win is None else win
    t, z = st['t'], v.z
    WX, WY = v.WX, v.WY
    tissue_fill(a, v, win, st)
    chest_layer(a, v, win, st)
    # pelvis (ilium wings) + lumbar spine + aorta / IVC (behind everything abdominal)
    bl = v.ell(*BLADDER[:2], BLADDER[2], BLADDER[3]) & win                       # bladder (empty, behind the pubis)
    shade4(a, bl, (hx('#3a2228'), hx('#7a4a50'), hx('#9a6066'), hx('#b07a7a'), hx('#c89090')), 0.8 - 0.5 * (WY - 364) / 17)
    a[bl & erode(bl) & (np.abs(np.sin(WX * 1.3 + WY * 0.4)) < 0.12)] = hx('#6a3a40')
    dimm(a, bl, 0.6)
    for pts in (ILIUM_L, [(270 - x, y) for x, y in ILIUM_L], PUBIS_L, [(270 - x, y) for x, y in PUBIS_L]):
        il = v.poly(pts) & win
        shade4(a, il, BONE_R, 0.7 - 0.4 * (WY - 318) / 36, outline=True)
        if z >= 1.5:
            d1, gp, cid = vor(WX, WY, 1.1, 3.0)
            a[il & erode(il) & (d1 < 0.22)] = BONE_R[1]
        dimm(a, il, 0.55)
    def back(d, im_):
        spine_bone(d, v, 236, 356)
        for tb in ILIAC_V: vessel_cells(d, v, tb, t, 6.0, 4, 2.4, hx('#4e1820'), hx('#2a0a10'), 0.1, 0.4, dark=True)
        for tb in ILIAC_A: vessel_cells(d, v, tb, t, 9.0, 4, 2.2, hx('#802430'), hx('#40101a'), 0.5, 0.75)   # dimmed 25 %
        vessel_cells(d, v, IVC, t, 7.0, 9, 3.2, hx('#6a1a26'), hx('#3a0a12'), 0.1, 0.4, dark=True)
        vessel_cells(d, v, AO, t, 12.0, 9, 3.0, hx('#b02a38'), hx('#5a1018'), 0.7, 1.0)
        for tb in SMV_T: vessel_cells(d, v, tb, t, 5.0, 4, 0.9, hx('#6a1a26'), hx('#3a0a12'), 0.1, 0.4, cells=z >= 1.4, dark=True)
        for tb in SMA_T: vessel_cells(d, v, tb, t, 7.0, 4, 0.9, hx('#c03040'), hx('#5a1018'), 0.6, 1.0, cells=z >= 1.4)
    pil_do(a, back)
    a[~win] = base[~win]
    # colon frame (dim, behind the coils AND the duodenum so the C-loop stays readable): haustra bumps
    def co_tex(a_, m, s, d, hw):
        a_[m & (np.abs(np.sin(s * 0.42)) < 0.12) & (d < hw - 0.6)] = COL_R[1]
    cm = solid_tube(a, v, f, 'co', lambda s: 3.4 + 0.5 * np.abs(np.sin(s * 0.42 + 1.57)), COL_R, win, co_tex)
    dimm(a, cm, 0.66)
    # pancreas (behind), spleen
    def pa_tex(a_, m, s, d, hw):
        if z >= 1.4:
            d1, gp, cid = vor(WX, WY, 0.9, 2.0)
            a_[m & erode(m) & (gp < 0.1)] = PAN_R[1]
    pm = solid_tube(a, v, f, 'pa', lambda s: np.interp(s, [0, 12, 30, PA.L], [6.5, 6.0, 4.2, 2.6]), PAN_R, win, pa_tex)
    dimm(a, pm, 0.78)
    spm = v.ell(*SPL[:2], SPL[2], SPL[3]) & win
    shade4(a, spm, SPL_R, 0.8 - 0.5 * (WX - 184) / 11 - 0.2 * (WY - 240) / 26)
    dimm(a, spm, 0.75)
    neigh = st['only_neigh']
    # pancreaticoduodenal arcade (red vessel in the C: motilin dots hop into it)
    def arc(d, im_):
        vessel_cells(d, v, ARC, t, 6.0, 7, 1.0, hx('#d03444'), hx('#5a1018'), 0.6, 1.0, cells=z >= 1.4)
    pil_do(a, arc)
    a[~win] = base[~win]
    out = {}
    if not neigh:
        items = [(s_, 0.0, "chyme", 1.5) for s_ in st['duo_food']]
        out['du'] = draw_tube(a, v, f, st, 'du', DU, DU_R, G_DU0, win, items, flash=st['duo_flash'])
    if not neigh:
        out['ji'] = draw_tube(a, v, f, st, 'ji', JI, SI_R, G_JI0, win, st['ji_items'])
        # stomach + gastric vessels along both curvatures
        out['st'] = draw_stomach(a, v, f, st, win)
        pts = stom_outline(st['fill'])
        cx_, cy_ = 165, 268
        gc = [(x + 1.9 * (x - cx_) / math.hypot(x - cx_, y - cy_), y + 1.9 * (y - cy_) / math.hypot(x - cx_, y - cy_))
              for x, y in pts[12:N_GREATER - 2]]
        gtube = Tube(gc[::3], 4, 0.4)
        pil_do(a, lambda d, im_: vessel_cells(d, v, gtube, t, 8.0, 10, 0.75, hx('#c83444'), hx('#5a1018'), 0.6, 1.0, cells=z >= 1.4))
        a[~win] = base[~win]
    # gallbladder + liver (over the stomach's upper-inner edge, never over the cardia)
    gbm = v.ell(*GB[:2], GB[2], GB[3]) & win
    shade4(a, gbm, (G['gb0'], hx('#3a3a1e'), G['gb2'], G['gb3'], hx('#9a9258')), 0.8 - 0.5 * (WY - 266) / 9)
    dimm(a, gbm, 0.8)
    lm = v.poly(LIVER) & win
    d1, gp, cid = vor(WX, WY, 2.3, 1.7)
    shade4(a, lm, LIV_R, 0.85 - 0.45 * (WY - 226) / 44 - 0.25 * (WX - 80) / 78 + 0.1 * (cid - 0.5))
    a[lm & erode(lm) & (gp < 0.06)] = LIV_R[1]                                  # hepatic lobules
    a[lm & erode(lm) & (d1 < 0.09)] = hx('#2a1410')                             # central veins
    a[lm & v.line([(128, 232), (126, 246), (124, 260)], 0.5)] = LIV_R[0]        # falciform line
    dimm(a, lm, 0.72)
    # esophagus stub (the only food entrance) + bolus
    if not neigh:
        ef = f['es']
        hw = np.full(ef['s'].shape, 2.6)
        if st['bolus'] is not None:
            hw = hw + 1.4 * np.exp(-((ef['s'] - st['bolus']) / 2.6) ** 2)
        em, elum = tube_masks(ef, hw, 0.9)
        em &= win; elum &= win
        shade_tube(a, v, ef, em, elum, hw, (G['eso0'], G['esoD'], hx('#c07a70'), G['eso'], hx('#f4c0b0')), hx('#2a1218'), st)
        if st['bolus'] is not None and st['bolus'] < ES.L + 2:
            bm = elum & (np.abs(ef['s'] - st['bolus']) < 2.4)
            shade4(a, bm, FOOD_R, 0.75 - 0.4 * np.abs(ef['n']) / 2.6, outline=False)
    # diaphragm band (domes), abdominal wall rim, ribs
    def dia(d, im_):
        SB.draw_diaph(d, v.T, z, DIAPH, G['dia'], G['tendon'], th=DIA_TH)
    pil_do(a, dia)
    a[~win] = base[~win]
    dw = distance_transform_edt(win) / z
    side = win & (WY > 232)
    sk = side & (dw < 0.9); ft = side & (dw >= 0.9) & (dw < 2.4); mu = side & (dw >= 2.4) & (dw < 4.6)
    a[sk] = mix(G['skin'], P['ink'], 0.35)
    a[ft] = mix(G['fat3'], P['ink'], 0.4); a[ft & (BAYF < 0.3)] = mix(G['fat2'], P['ink'], 0.4)
    a[mu] = mix(G['mus'], P['ink'], 0.25); a[mu & (np.abs(np.sin(WY * 2.4)) < 0.3)] = mix(G['musD'], P['ink'], 0.2)
    a[side & (dw >= 4.6) & (dw < 5.1)] = mix(G['perit'], P['ink'], 0.45)
    ribs_layer(a, v, win)
    if st['dim'] < 1: dimm(a, win, st['dim'])
    a[~win] = base[~win]
    im.paste(Image.fromarray(a))
    return out, f

# ============================== effects: sound rings, motilin dots, foreground ==============================
def sound_rings(im, v, rings, clip=None):
    """rings: (world centre, radius world, alpha 0..1). Thin pale arcs; clip = bool mask (muffled: lumen only)"""
    if not rings: return
    a = np.array(im)
    for (cx, cy), r, al in rings:
        if al <= 0.01 or r <= 0: continue
        X, Y = v.T((cx, cy)); R = r * v.z
        dd = np.abs(np.hypot(XX - X, YY - Y) - R)
        m = dd < 0.75
        if clip is not None: m &= clip
        a[m] = (a[m] * (1 - al) + np.array(G['sound']) * al).astype(np.uint8)
        m2 = (dd >= 0.75) & (dd < 1.6)
        if clip is not None: m2 &= clip
        a[m2] = (a[m2] * (1 - 0.3 * al) + np.array(G['sound']) * 0.3 * al).astype(np.uint8)
    im.paste(Image.fromarray(a))

def emit(t, t0, t1, period, src, rmax, amp=1.0, life=1.1, r0=2.0):
    out = []
    k0 = int(math.floor((t - t0 - life) / period)) - 1
    for k in range(max(0, k0), int((t1 - t0) / period) + 1):
        tk = t0 + k * period
        if tk > t or tk >= t1: continue
        u = (t - tk) / life
        if 0 <= u < 1: out.append((src, lerp(r0, rmax, ease(u) * 0.7 + 0.3 * u), amp * (0.8 - 0.7 * u)))
    return out

def lime_dots(im, v, dots):
    """motilin dots: lime 3x3 with a dithered halo; dots = world points (+ alpha)"""
    a = np.array(im)
    for (x, y), al in dots:
        if al <= 0.01: continue
        X, Y = v.T((x, y))
        hm = (np.hypot(XX - X, YY - Y) < 3.6) & (BAYF < 0.5 * al)
        a[hm] = (a[hm] * 0.5 + np.array(G['lime']) * 0.5).astype(np.uint8)
        cm = (np.abs(XX - X) <= 1) & (np.abs(YY - Y) <= 1)
        a[cm] = mix(P['ink'], G['lime'], al)
        a[(XX == int(X)) & (YY == int(Y))] = mix(P['ink'], G['limeH'], al)
    im.paste(Image.fromarray(a))

# ============================== mini-map ==============================
def _mini_icon():
    im = AV.mini_icon("A", 1.0, False); d = ImageDraw.Draw(im)
    M = lambda pts: [AV.mini_xy(x, y) for x, y in pts]
    d.polygon(M(LIVER), fill=mix(BODY_FILL, G['liv3'], 0.8))
    d.polygon(M([(96, 302), (190, 302), (190, 352), (96, 352)]), fill=mix(BODY_FILL, G['si2'], 0.75))
    d.polygon(M(STOM_E_C), fill=mix(BODY_FILL, G['st3'], 0.9))
    d.line(M([(82, 246), (110, 228), (135, 236), (162, 230), (190, 250)]), fill=mix(BODY_FILL, G['dia'], 0.8))
    return im
MINI_ICON = _mini_icon()
MINI_POS = (6, 88)
GLOW = hx('#ffd070')
MK = {"st": (165, 262), "du": (118, 296), "si": (140, 328), "belly": (135, 290)}

def mini_mark(name, lt):
    if name == "fed": return MK["st"] if lt < 1.4 else MK["si"]
    if name in ("empty", "eat"): return MK["st"]
    if name == "wave":
        if lt < 1.3: return MK["st"]
        if lt < 2.1:
            u = ease((lt - 1.3) / 0.8); return (lerp(165, 118, u), lerp(262, 296, u))
        u = ease((lt - 2.1) / 1.6); return (lerp(118, 140, u), lerp(296, 328, u))
    if name == "truth": return MK["du"]
    return MK["si"]

def draw_mini(im, name, lt):
    d = ImageDraw.Draw(im)
    x0, y0 = MINI_POS
    d.rectangle([x0 - 2, y0 - 2, x0 + AV.MINI_W + 1, y0 + AV.MINI_H + 1], fill=P['ink'], outline=BODY_LINE)
    im.paste(MINI_ICON, MINI_POS)
    mx, my = AV.mini_xy(*mini_mark(name, lt))
    px, py = x0 + int(math.floor(mx - 0.5)), y0 + int(math.floor(my - 0.5))
    per = 1.0
    r = 2 + int(((lt % per) / per) * 2)
    d.ellipse([px + 0.5 - r - 1, py + 0.5 - r - 1, px + 1.5 + r, py + 1.5 + r], outline=P['ink'])
    d.ellipse([px + 0.5 - r, py + 0.5 - r, px + 0.5 + r, py + 0.5 + r], outline=GLOW if r < 3 else mix(GLOW, P['ink'], 0.4))
    d.rectangle([px - 1, py - 1, px + 2, py + 2], fill=P['ink'])
    d.rectangle([px, py, px + 1, py + 1], fill=P['white'] if (lt % per) < per / 2 else GLOW)

# ============================== avatar cameo (beats 2-8, top-right) ==============================
for _e in ("neutral", "bored", "curious", "puzzled", "relieved"):
    _x = AV.EXPRESSIONS[_e]
    AV.EXPRESSIONS.setdefault(_e + "_blink", ("closed",) + _x[1:])           # runtime-only blink twins
CAMEO_BOX = (199, 82, 267, 148)          # canvas: under the captions, above the fundus (canvas y >= 155), safe zone
CAMEO_CROP = (102, 91)

def cameo_expr(t):
    if t < 9.0: e = "neutral"
    elif t < 13.0: e = "bored"
    elif t < 17.5: e = "surprised"
    elif t < 20.6: e = "curious"
    elif t < 23.5: e = "strain"
    elif t < 28.5: e = "curious"
    elif t < 36.0: e = "puzzled"
    else: e = "relieved"
    if e in ("neutral", "bored", "curious", "puzzled", "relieved") and AV.idle_blink(t, 2.9, 0.14, 0.6): e += "_blink"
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
    rgb = S.rgb[cy:cy + h, cx:cx + w]; body = S.body[cy:cy + h, cx:cx + w]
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

# ============================== contents schedules ==============================
CHYME = [(k * 23.0 + 7.0) % 380 for k in range(17)]
BUBBLES = [(18, "gas", 2.0), (34, "drop", 1.0), (52, "gas", 1.6), (75, "gas", 2.1), (88, "drop", 1.1), (112, "gas", 1.7),
           (140, "gas", 2.0), (152, "drop", 1.0), (176, "gas", 1.8), (205, "gas", 2.1), (222, "drop", 1.1),
           (250, "gas", 1.7), (281, "gas", 2.0), (300, "drop", 1.0), (330, "gas", 1.8), (362, "gas", 1.6)]

def chyme_items(t, speed=1.6):
    return [((s0 + t * speed) % JI.L, 0.0, "chyme", 1.35 + 0.35 * ((k * 7) % 3) / 2) for k, s0 in enumerate(CHYME)]

def bubble_items(t, front=None, shrink=1.0):
    out = []
    for k, (s0, kind, r) in enumerate(BUBBLES):
        s = s0 + 0.6 * math.sin(t * 1.3 + k)
        if front is not None and front - 70 < s < front + 5 + 3 * (k % 3):
            s = front + 5 + 3 * (k % 3)                                         # pushed ahead of the squeeze
        off = 0.35 * math.sin(t * 2.0 + k) if kind == "gas" else 0.6 * math.sin(t * 1.4 + k)
        out.append((min(s, JI.L - 1), off, kind, r * shrink))
    return out

# ============================== GUT VIEW (beats 2, 3, 6, 7, 8) ==============================
GV_Z, GV_C = 1.85, (135, 279)            # brief: z 2.0 (135,298); moved up/out so the fundus clears the cameo and the
GW_Z, GW_C = 1.7, (135, 281)             # coils end above the label strip (canvas 372-402)
ST_PT, SI_PT = (170, 262), (150, 326)

def gv(): return View(GV_Z, GV_C)

def fed_state(t):
    return st_def(t=t, fill=1.0, food_top=241.5, gas=0.8, gas_y=241.2, ripple=1.0, ji_items=chyme_items(t), contents="chyme")

def sc_fed(lt):
    t = 5.0 + lt; v = gv()
    st = fed_state(t)
    im = Image.new("RGB", (LW, LH), P['bg'])
    out, f = gut_section(im, v, st)
    clip = out['st'][1] | out['ji'][1]
    rings = emit(t, 4.6, 9.0, 0.9, SI_PT, 9, 0.5, 0.9) + emit(t, 5.05, 9.0, 1.3, ST_PT, 8, 0.45, 0.9)
    sound_rings(im, v, rings, clip)                                            # muffled: stop at the food
    return im, v

SQ0, SQ1 = 10.4, 12.95
def empty_state(t):
    u = ease((t - 9.25) / 1.9)                                               # food leaves through the pylorus
    fill = 1 - ease((t - 9.5) / 1.9)
    gas = ease((t - 10.0) / 0.8)
    sq = lerp(30, 215, (t - SQ0) / (SQ1 - SQ0)) if SQ0 <= t < SQ1 else None
    duo_food = [((t - 9.5 - k * 0.32) * 34.0) for k in range(5) if 0 <= (t - 9.5 - k * 0.32) * 34.0 < DU.L]
    ji = [it for it in chyme_items(t) if it[0] < 120 and t < 11.0]
    ji_b = bubble_items(t, sq, shrink=ease((t - 9.6) / 0.8))
    return st_def(t=t, fill=fill, food_top=241.5, food_cut=u * (L_STC + 4), gas=gas, gas_y=lerp(241.2, 246.0, gas),
                  fluid=ease((t - 10.3) / 0.7), fluid_y=291.5, ripple=0.6, squeeze=sq, duo_food=duo_food,
                  ji_items=(ji_b if t >= 9.6 else []) + ji, contents="gas")

def sc_empty(lt):
    t = 9.0 + lt; v = gv()
    st = empty_state(t)
    im = Image.new("RGB", (LW, LH), P['bg'])
    out, f = gut_section(im, v, st)
    rings = []
    if st['squeeze'] is not None:
        p = JI.at(min(JI.L, st['squeeze'] + 7))
        g = ease((t - SQ0) / 2.0)
        rings += emit(t, SQ0 + 0.2, SQ1, 0.55, p, 10 + 18 * g, 0.4 + 0.5 * g, 1.0)
    rings += emit(t, 10.6, 13.0, 1.2, (172, 243), 14, 0.55, 1.0)
    sound_rings(im, v, rings)
    fg_particles(im, t, hx('#c8b0a0'))
    return im, v

def gut_pt(Gv):
    """world point at gut coordinate Gv (stomach centreline -> duodenum -> jejunum/ileum)"""
    if Gv < L_STC: return STC.at(max(0.0, Gv))
    if Gv < G_JI0: return DU.at(Gv - G_DU0)
    return JI.at(min(JI.L, Gv - G_JI0))

def wave_front4(t):
    keys = [(13.55, S_ANT - 2), (14.3, L_STC + 2), (15.05, G_JI0 + 2), (17.5, G_JI0 + 245)]
    if t < keys[0][0]: return None
    for (t0, g0), (t1, g1) in zip(keys, keys[1:]):
        if t <= t1: return lerp(g0, g1, (t - t0) / (t1 - t0))
    return keys[-1][1] + (t - 17.5) * 120

MOT4 = [(13.9, 'du', 8.0, 1), (14.3, 'du', 22.0, 1), (14.8, 'du', 34.0, 1), (15.2, 'du', 52.0, 1), (15.6, 'du', 64.0, 1),
        (16.0, 'ji', 14.0, 1)]
def motilin_pts(t, sched):
    """dots emerge from the duodenal (or upper jejunal) wall, hop into the nearest red vessel, then ride it"""
    out = []
    for t0, which, s0, _ in sched:
        u = t - t0
        if u < 0 or u > 2.0: continue
        tube = DU if which == 'du' else JI
        x0, y0 = tube.at(s0); N = tube.nrm(s0)
        ins = 1 if which == 'du' else -1
        p0 = (x0 + N[0] * ins * 2.2, y0 + N[1] * ins * 2.2)
        tgt = ARC if which == 'du' else SMA_T[0]
        sv = tgt.s_of(p0); p1 = tgt.at(sv)
        if u < 0.35: p = (lerp(x0, p0[0], u / 0.35), lerp(y0, p0[1], u / 0.35)); al = ease(u / 0.2)
        elif u < 0.9:
            k = ease((u - 0.35) / 0.55); p = (lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k)); al = 1.0
        else:
            p = tgt.at(sv + (u - 0.9) * 9.0); al = 1 - ease((u - 1.5) / 0.5)
        out.append((p, al))
    return out

def sc_wave(lt):
    t = 13.0 + lt; v = View(GW_Z, GW_C)
    fr = wave_front4(t)
    flash = max(0.0, 1 - abs(t - 13.75) / 0.35) * 0.8
    st = st_def(t=t, food_on=False, fill=0.0, gas=1.0, gas_y=246.0, fluid=1.0, fluid_y=291.5, ripple=0.4, wave=fr, duo_flash=flash,
                ji_items=bubble_items(t, None if fr is None else fr - G_JI0), contents="gas")
    im = Image.new("RGB", (LW, LH), P['bg'])
    out, f = gut_section(im, v, st)
    lime_dots(im, v, motilin_pts(t, MOT4))
    rings = []
    if fr is not None:
        g = fr - G_JI0
        src = JI.at(min(JI.L, max(0.0, g))) if g > 0 else (DU.at(min(DU.L, fr - G_DU0)) if fr > G_DU0 else STC.at(fr))
        rings = emit(t, 13.7, 17.5, 0.42, src, 16, 0.75, 0.75)
    sound_rings(im, v, rings)
    fg_particles(im, t, hx('#9fd8cc'))
    return im, v

def sound_front(t): return G_JI0 + lerp(120, 205, (t - 23.5) / 5.0)

def sc_sound(lt):
    t = 23.5 + lt; v = gv()
    st = st_def(t=t, food_on=False, fill=0.0, gas=1.0, gas_y=246.0, fluid=1.0, fluid_y=291.5, ripple=0.4, wave=sound_front(t),
                glow_st=0.75, ji_items=bubble_items(t, sound_front(t) - G_JI0), contents="gas")
    im = Image.new("RGB", (LW, LH), P['bg'])
    out, f = gut_section(im, v, st)
    rings = emit(t, 23.7, 28.5, 0.5, ST_PT, 44, 0.95, 1.25) + emit(t, 23.95, 28.5, 0.5, SI_PT, 44, 0.95, 1.25)
    sound_rings(im, v, rings)
    fg_particles(im, t, hx('#cfe8f0'))
    return im, v

def truth_front(t): return G_JI0 + lerp(70, 215, (t - 32.6) / 3.4) if t >= 32.6 else None
LIME_TICK = [(105.5, 291), (104.2, 297), (104.2, 303), (105, 309), (108.5, 313.6), (114, 316.4)]

def sc_truth(lt):
    t = 28.5 + lt; v = gv()
    fr = truth_front(t)
    st = st_def(t=t, food_on=False, fill=0.0, gas=1.0, gas_y=246.0, fluid=1.0, fluid_y=291.5, ripple=0.4, wave=fr,
                wave_a=ease((t - 32.6) / 0.4) if fr is not None else 1.0, glow_st=0.5 * ease((t - 32.6) / 0.6) if t > 32.6 else 0.0,
                ji_items=bubble_items(t, None if fr is None else fr - G_JI0), contents="gas", dim=0.85 if t < 32.4 else 1.0)
    im = Image.new("RGB", (LW, LH), P['bg'])
    out, f = gut_section(im, v, st)
    dots = []
    if t >= 32.5:                                                          # motilin dots tick round the duodenum like a clock
        k = int((t - 32.5) / 0.5)
        for i, p in enumerate(LIME_TICK):
            if i <= k: dots.append((p, 1.0 if i == k % len(LIME_TICK) or k >= len(LIME_TICK) else 0.55))
    else:
        dots.append(((106, 298), 0.4 + 0.3 * math.sin(t * 3)))
    lime_dots(im, v, dots)
    if fr is not None:
        g = fr - G_JI0
        sound_rings(im, v, emit(t, 32.8, 36.0, 0.6, JI.at(min(JI.L, g)), 22, 0.7, 1.0))
    hunger_icon(im, t)
    return im, v

def hunger_icon(im, t):
    """HUD icon (no face): fork + apple in a dark disc, dims at 'not always'; then a ring of 12 timer dots ticks round"""
    if t < 29.0: return
    a_in = ease((t - 29.0) / 0.3)
    dimk = 1 - 0.6 * ease((t - 30.6) / 0.6)
    cx, cy, R = 58, 182, 17
    d = ImageDraw.Draw(im)
    d.ellipse([cx - R - 2, cy - R - 2, cx + R + 2, cy + R + 2], fill=P['ink'])
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=mix(P['ink'], hx('#2a2030'), a_in), outline=mix(P['ink'], hx('#5a4a60'), a_in))
    k = a_in * dimk
    ap = [(cx + 1, cy - 4), (cx + 6, cy - 6), (cx + 10, cy - 2), (cx + 10, cy + 5), (cx + 6, cy + 10), (cx + 3, cy + 9),
          (cx, cy + 10), (cx - 3, cy + 6), (cx - 3, cy - 1), (cx - 1, cy - 4)]
    ap = [(x + 2, y) for x, y in ap]
    d.polygon(ap, fill=mix(P['ink'], hx('#e04a50'), k), outline=mix(P['ink'], hx('#7a1c2a'), k))
    d.line([(cx + 4, cy - 5), (cx + 5, cy - 9)], fill=mix(P['ink'], hx('#6a4a2a'), k), width=1)
    d.polygon([(cx + 5, cy - 8), (cx + 9, cy - 10), (cx + 8, cy - 7)], fill=mix(P['ink'], hx('#5ac060'), k))
    d.point((cx + 4, cy - 1), mix(P['ink'], hx('#ffb0a8'), k))
    fx = cx - 7                                                             # fork
    d.rectangle([fx - 1, cy - 2, fx + 1, cy + 11], fill=mix(P['ink'], hx('#d8dce4'), k))
    for dx in (-3, -1, 1, 3): d.line([(fx + dx, cy - 10), (fx + dx, cy - 4)], fill=mix(P['ink'], hx('#d8dce4'), k))
    d.line([(fx - 3, cy - 3), (fx + 3, cy - 3)], fill=mix(P['ink'], hx('#d8dce4'), k))
    if t >= 30.6:                                                           # "not always": a slash
        u = ease((t - 30.6) / 0.35)
        d.line([(cx - 12, cy + 12), (cx - 12 + 24 * u, cy + 12 - 24 * u)], fill=hx('#ff9a50'), width=2)
    if t >= 32.5:                                                           # timer ring
        ph = (t - 32.5) / 0.5
        for i in range(12):
            ang = -math.pi / 2 + i * math.pi / 6
            x, y = cx + math.cos(ang) * (R + 6), cy + math.sin(ang) * (R + 6)
            lit = i <= int(ph) % 12 if ph < 12 else True
            c = G['lime'] if i == int(ph) % 12 else (mix(P['ink'], G['lime'], 0.55) if lit else hx('#3a4252'))
            d.rectangle([x - 2, y - 2, x + 2, y + 2], fill=P['ink']); d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=c)

BOLUS0, BOLUS1, FILL0, FILL1 = 36.35, 37.15, 37.0, 38.7
def eat_state(t):
    bol = lerp(0, ES.L + 3, (t - BOLUS0) / (BOLUS1 - BOLUS0)) if BOLUS0 <= t < BOLUS1 else None
    u = ease((t - FILL0) / (FILL1 - FILL0))
    fr = G_JI0 + 215 + (t - 36.0) * 30
    wa = 1 - ease((t - 36.9) / 1.0)
    return st_def(t=t, fill=u, food_top=lerp(312, 241.5, u), gas=1.0 - 0.2 * u, gas_y=lerp(246.0, 241.2, u),
                  fluid=1 - u, fluid_y=291.5, ripple=lerp(0.4, 1.0, u), wave=fr if wa > 0 else None, wave_a=wa,
                  glow_st=0.5 * (1 - ease((t - 36.2) / 0.6)), bolus=bol,
                  ji_items=bubble_items(t, None, 1 - u) if u < 0.98 else chyme_items(t), contents="gas")

def sc_eat(lt):
    t = 36.0 + lt; v = gv()
    st = eat_state(t)
    im = Image.new("RGB", (LW, LH), P['bg'])
    out, f = gut_section(im, v, st)
    clip = out['st'][1] | out['ji'][1]
    rings = emit(t, 37.6, 40.0, 1.0, SI_PT, 9, 0.45, 0.9) + emit(t, 38.1, 40.0, 1.3, ST_PT, 8, 0.4, 0.9)
    sound_rings(im, v, rings, clip)
    return im, v

# ============================== BEAT 5: small-intestine wall close-up (deepest, canvas coords) ==============================
LUMC = 245                       # lumen centre row; top wall layers per the brief table, bottom wall mirrored
def shade4h(a, m, ramp, v, outline=True):
    """shade4 for arrays of any height (Bayer tiled to the array)"""
    if not m.any(): return
    h, w = m.shape
    bay = SG.BAYER4[np.arange(h)[:, None] % 4, np.arange(w)[None, :] % 4]
    v = np.broadcast_to(v, m.shape)
    idx = np.clip(np.floor(v * 4 + bay - 0.5), 0, 3).astype(np.int8)
    a[m] = np.array(ramp[1:5], np.uint8)[idx[m]]
    if outline: a[m & ~erode(m)] = ramp[0]

def make_wall_half(seed):
    rr = random.Random(seed)
    Hh = 246
    X, Y = XX[:Hh].astype(float), YY[:Hh].astype(float)
    a = np.zeros((Hh, LW, 3), np.uint8)
    # outer: mesentery fat lobules + a neighbouring vessel pair (rows 0-85)
    outer = Y < 85
    d1, gp, cid = vor(X, Y, 9.0, seed)
    shade4h(a, outer, (hx('#3a2418'), hx('#8a6444'), hx('#a67a52'), hx('#bc9060'), hx('#d0a874')),
            0.35 + 0.45 * cid - 0.6 * np.clip(d1 - 0.45, 0, 1), outline=False)
    a[outer & (gp < 0.06)] = hx('#6a3a30')                                     # connective septa between fat lobules
    a[outer & (d1 < 0.09) & (cid > 0.4)] = hx('#5a2a24')                       # adipocyte nuclei
    a[outer & (np.abs(Y - (79 + 2 * np.sin(X / 15 + seed))) < 1.2)] = hx('#c88a84')   # mesentery sheet edge
    imo = Image.fromarray(a); do = ImageDraw.Draw(imo)                         # mesenteric artery + vein pair
    oa = [(x, 58 + 3 * math.sin(x / 47 + seed)) for x in range(-6, LW + 8, 4)]
    ov = [(x, 69 + 3 * math.sin(x / 41 + seed + 2)) for x in range(-6, LW + 8, 4)]
    do.line(oa, fill=G['artW'], width=10); do.line(oa, fill=hx('#c02a38'), width=7); do.line([(x, y - 2) for x, y in oa], fill=hx('#f06068'), width=1)
    do.line(ov, fill=G['veinW'], width=11); do.line(ov, fill=G['vein'], width=8)
    for k in range(4):                                                          # small branches dipping to the serosa
        bx = 30 + k * 68 + seed
        do.line([(bx, 60), (bx + 6, 74), (bx + 4, 88)], fill=hx('#a02838'), width=2)
    a = np.array(imo)
    # serosa 85-105 (pale, smooth, tiny vessels) with the mesothelium line on top
    ser = (Y >= 85) & (Y < 105)
    shade4h(a, ser, (hx('#6a3a40'), hx('#b07a7c'), hx('#c48c8c'), hx('#d4a0a0'), hx('#e8bcb8')), 0.55 + 0.25 * np.sin(X / 9 + Y / 5), outline=False)
    a[(Y >= 85) & (Y < 87)] = hx('#f0d0cc'); a[(Y >= 87) & (Y < 88)] = hx('#8a5a5c')
    sv = ser & (np.abs(Y - (95 + 3 * np.sin(X / 23 + seed))) < 0.8)
    a[sv] = hx('#a83040')
    # longitudinal muscle 105-125: fibres along the flow, elongated nuclei
    lon = (Y >= 105) & (Y < 125)
    shade4h(a, lon, MUS_R[:1] + (hx('#8a4a4e'), hx('#a85a5e'), hx('#b8686a'), hx('#c87a7c')), 0.5 + 0.3 * np.sin(Y * 1.7 + 0.4 * np.sin(X / 13)), outline=False)
    a[lon & (np.abs(np.sin(Y * 1.7 + 0.4 * np.sin(X / 13))) < 0.15)] = hx('#6e3438')
    for k in range(60):
        x, y = rr.uniform(0, LW), rr.uniform(107, 123)
        a[int(y), int(x):min(LW, int(x) + 4)] = hx('#4a1e26')
    # myenteric plexus between the layers: yellow ganglia + thin linking nerve
    a[(Y >= 124) & (Y < 125.5)] = hx('#8a7a3a')
    for k in range(7):
        gx = 18 + k * 40 + rr.uniform(-6, 6)
        gm = ((X - gx) / 6.5) ** 2 + ((Y - 125) / 2.6) ** 2 < 1
        a[gm] = hx('#c8b060'); a[gm & (BAYF[:Hh] < 0.3)] = hx('#e8d888')
        a[gm & (((X - gx) / 6.5) ** 2 + ((Y - 125) / 2.6) ** 2 > 0.6)] = hx('#6a5a2a')
    # circular muscle 126-150: rows of cut fibre ends (ovals) with nuclei
    cm = (Y >= 126) & (Y < 150)
    a[cm] = hx('#a84a54')
    for row, y0 in enumerate(range(127, 149, 5)):
        for x0 in range(-4 + (row % 2) * 4, LW + 8, 8):
            om = ((X - x0) / 3.6) ** 2 + ((Y - y0 - 2) / 2.3) ** 2 < 1
            vv = 0.55 + 0.3 * (1 - ((X - x0 + 1) / 3.6) ** 2 - ((Y - y0 - 1) / 2.3) ** 2)
            shade4h(a, om & cm, (hx('#8a3440'), hx('#c8606a'), hx('#e07a80'), hx('#ec9094'), hx('#f8b0b0')), vv, outline=False)
            if 0 <= y0 + 2 < Hh and 0 <= x0 < LW: a[y0 + 2, x0] = hx('#6a2030')
    # submucosa 150-168: loose pink-grey tissue, artery, vein, lymph, plexus, glands
    sub = (Y >= 150) & (Y < 168)
    shade4h(a, sub, (hx('#5a4448'), hx('#8a7072'), hx('#a08888'), hx('#b49c9c'), hx('#c8b0b0')), 0.5 + 0.3 * np.sin(X / 5 + 2 * np.sin(Y / 4)), outline=False)
    a[sub & (np.abs(np.sin(X / 3.5 + Y / 2 + 2 * np.sin(Y / 6))) < 0.07)] = hx('#c8b4b4')
    img = Image.fromarray(a); d = ImageDraw.Draw(img)
    art = [(x, 156 + 2.0 * math.sin(x / 40 + seed)) for x in range(-6, LW + 8, 4)]
    vei = [(x, 162.5 + 1.8 * math.sin(x / 33 + seed + 1)) for x in range(-6, LW + 8, 4)]
    d.line(art, fill=G['artW'], width=7); d.line(art, fill=hx('#c02a38'), width=5); d.line([(x, y - 1.5) for x, y in art], fill=hx('#f06068'), width=1)
    d.line(vei, fill=G['veinW'], width=7); d.line(vei, fill=G['vein'], width=5)
    for k in range(6):                                                       # lymph vessels (cream, cut)
        x = 25 + k * 45 + rr.uniform(-8, 8); d.ellipse([x - 4, 150.5, x + 4, 154], fill=hx('#a89a70'), outline=hx('#f0e0a8'))
    for k in range(9):                                                       # submucosal plexus dots
        x = 10 + k * 30 + rr.uniform(-5, 5); d.ellipse([x - 2, 164.5, x + 2, 167.5], fill=hx('#d8c070'))
    for gx in (70, 205):                                                     # duodenal gland clusters
        for j in range(5):
            ang = j * 1.25; x, y = gx + math.cos(ang) * 6, 159 + math.sin(ang) * 3
            d.ellipse([x - 3, y - 2.5, x + 3, y + 2.5], fill=hx('#e8d0c8'), outline=hx('#9a7a78'))
    # villus centres (tips bend downstream, to the right)
    vil = []
    x = 4 + rr.uniform(0, 3)
    while x < LW + 10:
        vil.append((x, rr.uniform(35, 40))); x += 13 + rr.uniform(-0.8, 0.8)
    for vx, _ in vil:                                                        # feeder arterioles up from the artery
        d.line([(vx - 2, 158), (vx - 2, 172)], fill=hx('#a02838'))
        d.line([(vx + 2, 164), (vx + 2, 172)], fill=hx('#5a1420'))
    a = np.array(img)
    # muscularis mucosae 168-170 (thin wavy cream line) + crypt layer 170-185
    mm = np.abs(Y - (169 + 0.8 * np.sin(X / 7))) < 0.9
    cry = (Y >= 170) & (Y < 186)
    shade4h(a, cry, (hx('#8a4a4e'), hx('#c07a78'), hx('#d89088'), hx('#e4a098'), hx('#f0b4aa')), 0.5 + 0.2 * np.sin(X * 0.9), outline=False)
    a[mm] = hx('#e8d0a8')
    for k, (vx, _) in enumerate(vil):                                        # crypt wells between villus bases
        cxw = vx + 6.5
        well = (np.abs(X - cxw) < 1.4) & (Y >= 172) & (Y < 186)
        a[well] = hx('#4a1e26')
        a[(np.abs(X - cxw) >= 1.4) & (np.abs(X - cxw) < 2.6) & (Y >= 172) & (Y < 186) & (BAYF[:Hh] < 0.5)] = hx('#7a3a40')
    # lumen side (villi are drawn per frame by draw_villi so they can bend cleanly in a squeeze ring)
    a[Y >= 186] = hx('#1a1218')
    return a, art, vei, vil

VIL_RAMP = (hx('#8a4a48'), hx('#d48a80'), hx('#e8a094'), hx('#f0b0a0'), hx('#fcd0c0'))
def draw_villi(a, vil, bends, t, seed):
    """finger-like villi with a clean outline, lit left edge, central lacteal, capillary loop with single-file cells,
    goblet cells; bends[i] = extra downstream tip lean (px) for villus i (squeeze ring flattens them)"""
    Hh = a.shape[0]
    vm_all = np.zeros((Hh, LW), bool)
    for i, (vx, hgt) in enumerate(vil):
        b = 4.5 + bends[i]
        y0, y1 = 184, int(186 + hgt) + 1
        x0, x1 = max(0, int(vx - 6)), min(LW, int(vx + b + 7))
        if x1 <= x0: continue
        Ys, Xs = np.mgrid[y0:y1, x0:x1].astype(float)
        u = np.clip((Ys - 186) / hgt, 0, 1)
        cx = vx + b * u ** 2
        hwv = 3.9 * np.where(u < 0.82, 1.0, np.sqrt(np.clip(1 - ((u - 0.82) / 0.18) ** 2, 0, 1)))
        m = (Ys < 186 + hgt) & (np.abs(Xs - cx) < hwv)
        sub = a[y0:y1, x0:x1]
        lr = (Xs - cx) / np.maximum(hwv, 0.5)
        shade4h(sub, m, VIL_RAMP, 0.62 - 0.38 * lr + 0.18 * u, outline=False)
        inner = erode(m)
        sub[m & ~inner & (lr < 0)] = hx('#fce0d0')                              # lit epithelium edge
        sub[m & ~inner & (lr >= 0)] = hx('#b8706a')                             # shaded edge
        sub[m & inner & (np.abs(Xs - cx) < 0.5) & (u < 0.85)] = G['lymph']      # central lacteal
        sub[m & inner & (np.abs(Xs - (cx - 2.2)) < 0.5) & (u < 0.9)] = hx('#c83040')   # capillary loop: in (red) ...
        sub[m & inner & (np.abs(Xs - (cx + 2.2)) < 0.5) & (u < 0.9)] = hx('#7a1c2a')   # ... out (dark red)
        for k in range(3):                                                      # goblet cells
            gy = 194 + 9 * k + (i * 3 + seed) % 5
            if gy >= 186 + hgt - 5: continue
            gu = (gy - 186) / hgt; gx = vx + b * gu ** 2 + (2.9 if k % 2 else -2.9)
            if x0 <= int(gx) < x1: sub[gy - y0:gy - y0 + 2, int(gx) - x0] = hx('#f8f0d8')
        L = 2 * hgt                                                             # single-file red cells round the loop
        for k in range(3):
            s_ = (k * L / 3 + t * 30 + i * 5) % L
            if s_ < hgt - 4: yy = 186 + s_; side = -2.2; c = cell_col(1.0 - 0.3 * s_ / hgt)
            else:
                yy = 186 + hgt - 4 - (s_ - hgt); side = 2.2
                if yy < 186: continue
                c = cell_col(0.25 + 0.3 * (yy - 186) / hgt)
            xx = int(round(vx + b * ((yy - 186) / hgt) ** 2 + side)); yi = int(yy)
            if x0 <= xx < x1 and y0 <= yi < y1: sub[yi - y0, xx - x0] = c; sub[max(0, yi - y0 - 1), xx - x0] = c
        vm_all[y0:y1, x0:x1] |= m
    lum = (np.arange(Hh)[:, None] >= 186) & ~vm_all
    fr = lum & (np.roll(vm_all, 1, axis=1) | np.roll(vm_all, -1, axis=1))
    a[fr & (SG.BAYER4[np.arange(Hh)[:, None] % 4, np.arange(LW)[None, :] % 4] < 0.5)] = hx('#e8c8b8')   # brush-border fuzz

WALL_A = make_wall_half(11)
WALL_B = make_wall_half(23)
WALL_LIME = [(0, 2), (1, 9), (0, 16)]          # (half, villus index): motilin cell on that crypt wall

def wall_cells(a, t, art, vei, caps, phase, seed=0):
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for i in range(12):                                                      # outer mesenteric pair
        x = (i * 26 + t * 40 + phase * 3) % 320 - 20
        y = 58 + 3 * math.sin(x / 47 + seed)
        d.ellipse([x - 3, y - 2, x + 3, y + 2], fill=hx('#e0404a')); d.point((x - 1, y - 1), hx('#f88a84'))
        x2 = (i * 27 + t * 22 + phase) % 320 - 20
        y2 = 69 + 3 * math.sin(x2 / 41 + seed + 2)
        d.ellipse([x2 - 3, y2 - 2, x2 + 3, y2 + 2], fill=hx('#8a1e2e'))
    for i in range(14):                                                      # artery: bright red, fast; vein: darker
        x = (i * 21 + t * 46 + phase) % 300 - 15
        y = 156 + 2.0 * math.sin(x / 40 + phase)
        d.ellipse([x - 2.5, y - 1.5, x + 2.5, y + 1.5], fill=hx('#e0404a')); d.point((x, y), hx('#f88a84'))
        x2 = (i * 22 + t * 24 + phase * 2) % 300 - 15
        y2 = 162.5 + 1.8 * math.sin(x2 / 33 + phase + 1)
        d.ellipse([x2 - 2.5, y2 - 1.5, x2 + 2.5, y2 + 1.5], fill=hx('#8a1e2e'))
    return np.array(im)

def wall_rings(lt):
    """ring x positions (zone of 3) and the front"""
    x0 = -24 + 62 * (lt - 0.35)
    return [x0 - 95 * k for k in range(3)]

def pinch_x(lt):
    xs = np.arange(LW, dtype=float)
    pulse = 0.82 + 0.18 * math.sin(2 * math.pi * 2.0 * (17.5 + lt))
    p = np.zeros(LW)
    for k, rx in enumerate(wall_rings(lt)):
        p = np.maximum(p, np.exp(-((xs - rx) / 10.0) ** 2) * pulse * (1 - 0.12 * k))
    return np.clip(p, 0, 1)

WALL_PARTS = []
_rr = random.Random(41)
for _i in range(34):
    kind = _rr.choice(["gas", "gas", "drop", "drop", "crumb", "crumb", "crumb", "mucus", "bact", "bact"])
    WALL_PARTS.append((_rr.uniform(-10, 285), _rr.uniform(-1, 1), kind, _rr.uniform(0, 6.28)))
WALL_LATE = []                                    # sparse leftovers still drifting in behind the front (lumen never empty)
for _i in range(16):
    WALL_LATE.append((0.5 + _i * 0.36, _rr.uniform(-0.9, 0.9), _rr.choice(["mucus", "bact", "drop", "gas", "crumb", "bact"]),
                      _rr.uniform(0, 6.28)))
WSC = 1.0                                         # 1:1 (no row duplication); mesentery layers fill to the edges

def _seg(y, o0, o1, s0, s1): return s0 + (y - o0) * (s1 - s0) / np.maximum(o1 - o0, 1e-3)

def wall_part(d, x, y, kind, i, t, ph):
    if kind == "gas":
        r = 4 + (i % 3)
        d.ellipse([x - r, y - r, x + r, y + r], fill=G['gasF'], outline=G['gasL']); d.point((x - r * 0.4, y - r * 0.5), (255, 255, 255))
        d.arc([x - r + 1, y - r + 1, x + r - 1, y + r - 1], 200, 260, fill=hx('#9aa4b4'))
    elif kind == "drop":
        r = 2 + (i % 2)
        d.ellipse([x - r, y - r, x + r, y + r], fill=hx('#e8c070')); d.point((x - 1, y - 1), hx('#fff0c0'))
    elif kind == "crumb":
        r = 2 + (i % 3)
        d.polygon([(x - r, y), (x - 1, y - r), (x + r, y - 1), (x + 1, y + r)], fill=hx('#c8a070'), outline=hx('#7a5a3c'))
    elif kind == "mucus":
        pts = [(x - 9 + j * 2, y + 1.5 * math.sin(j * 1.3 + t * 3 + ph)) for j in range(9)]
        d.line(pts, fill=G['mucus'], width=1)
    else:
        ang = ph + t
        dx, dy = math.cos(ang) * 1.6, math.sin(ang) * 1.0
        d.line([(x - dx, y - dy), (x + dx, y + dy)], fill=G['bact'], width=2)

def sc_wall(lt):
    t = 17.5 + lt
    p = pinch_x(lt)
    A = wall_cells(WALL_A[0].copy(), t, *WALL_A[1:], 0.0, 11)
    B = wall_cells(WALL_B[0].copy(), t, *WALL_B[1:], 2.3, 23)
    for H_, seed in ((A, 11), (B, 23)):
        vil = (WALL_A if seed == 11 else WALL_B)[3]
        bends = [9.0 * p[int(np.clip(135 + (vx + 2 - 135) * WSC, 0, LW - 1))] for vx, _ in vil]
        draw_villi(H_, vil, bends, t, seed)
    src = np.zeros((LH, LW, 3), np.uint8)
    src[:246] = A
    Bf = B[::-1]                                                              # rows 245..0 -> 245..490
    src[245:] = Bf[:LH - 245]
    for half, vi in WALL_LIME:                                                # motilin cells in the crypt walls
        vx = (WALL_A if half == 0 else WALL_B)[3][vi][0] + 6 - 2.4
        for yy in (176, 177):
            y = yy if half == 0 else 490 - yy
            on = 0.6 + 0.4 * math.sin(t * 4 + vi)
            src[y, int(vx)] = mix(P['ink'], G['lime'], on); src[y, int(vx) - 1] = mix(P['ink'], G['lime'], 0.6 * on)
    # screen -> wall space (x1.22 about the lumen centre), then the ring remap per column:
    # the circular muscle takes 60 % of the squeeze (it thickens), the mucosa bulges in, lumen 40 -> 12 px
    Xw = 135 + (XX - 135) / WSC; Yw = LUMC + (YY - LUMC) / WSC
    top = Yw <= LUMC
    yt = np.where(top, Yw, 490 - Yw)
    q = 14.0 * p[None, :]
    o2 = 150 + 0.6 * q; o3 = 225 + q
    sy = np.where(yt <= 126, yt, np.where(yt <= o2, _seg(yt, 126, o2, 126, 150),
                  np.where(yt <= o3, _seg(yt, o2, o3, 150, 225), _seg(yt, o3, 245, 225, 245))))
    sx = Xw
    sy = np.where(top, sy, 490 - sy)
    a = src[np.clip(np.round(sy).astype(int), 0, LH - 1), np.clip(np.round(sx).astype(int), 0, LW - 1)]
    circ = ((sy >= 126) & (sy < 150)) | ((sy > 340) & (sy <= 364))
    kk = np.broadcast_to(0.3 * p[None, :], a.shape[:2])
    ci = circ & (kk > 0.03)
    a[ci] = (a[ci] * (1 - kk[ci, None]) + np.array(hx('#ff8a94')) * kk[ci, None]).astype(np.uint8)
    xs = np.arange(LW, dtype=float); rx = wall_rings(lt)
    wv = np.broadcast_to(0.16 * p[None, :], a.shape[:2])                       # cleaning-wave sheen on the squeezing muscle
    a[ci] = (a[ci] * (1 - wv[ci, None]) + np.array(G['wave']) * wv[ci, None]).astype(np.uint8)
    lum_half = (20 - 14 * p) * WSC                                              # screen px
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for x0r in rx:                                                              # thin teal-white glints at each ring (in the lumen)
        if -10 < x0r < LW + 10:
            h = lum_half[int(np.clip(x0r, 0, LW - 1))]
            d.line([(x0r, LUMC - h + 2), (x0r, LUMC + h - 2)], fill=mix(G['lumD'], G['waveH'], 0.45), width=1)
    # lumen particles: the leading ring pushes the leftovers ahead of it...
    for i, (x0, oy, kind, ph) in enumerate(WALL_PARTS):
        x = x0 + 8 * lt
        if x > rx[0] - 40: x = max(x, rx[0] + 12 + (i % 5) * 7)
        else: continue
        if x > LW + 20: continue
        hh = max(2.0, lum_half[int(np.clip(x, 0, LW - 1))] - 5)
        wall_part(d, x, LUMC + oy * hh * 0.8 + 1.5 * math.sin(t * 2 + ph), kind, i, t, ph)
    # ...and sparse new bits keep drifting in behind it, nudged on by the following rings
    for j, (te, oy, kind, ph) in enumerate(WALL_LATE):
        x = -14 + 30 * (lt - te)
        if x < -14: continue
        for rk in rx[1:]:
            if rk - 30 < x < rk + 9: x = rk + 9 + (j % 3) * 4
        if x > rx[0] - 30 or x > LW + 14: continue
        hh = max(2.0, lum_half[int(np.clip(x, 0, LW - 1))] - 5)
        wall_part(d, x, LUMC + oy * hh * 0.8 + 1.2 * math.sin(t * 2.2 + ph), kind, j + 3, t, ph)
    a = np.array(im)
    dimm(a, YY >= 448, 0.75)
    a = (a * np.clip(0.5 + YY / 180.0, 0.5, 1.0)[:, :, None]).astype(np.uint8)   # top rows darker under the caption (no fade-out)
    im = Image.fromarray(a)
    fg_particles(im, t, hx('#f0c0b0'), xs=(0, 40), ys=(300, 470))
    return im, None

# ============================== BEAT 1: hook (avatar, rumble, hands, scan, dive) ==============================
HOOK_Z, HOOK_C = 1.0, (135, 230)
S0, S1 = 166.0, 392.0                     # scan line world y: under the chin .. below the hem
LAG_R, LAG_N, LAG_G = 6.0, 16.0, 28.0      # ribs -> liver/colon -> stomach + coils
T_RUM0, T_RUM1 = 0.95, 1.6
T_SC0, T_SC1, T_DV0, T_FLASH = 3.0, 4.0, 4.0, 4.3
DIVE_TO = (165, 265)
ARM_L_KEYS = [(1.22, (66, 258), (64, 318)), (1.45, (64, 248), (112, 292)), (2.42, (64, 248), (112, 292)), (2.9, (66, 258), (64, 318))]
ARM_R_KEYS = [(1.26, (204, 258), (206, 318)), (1.49, (206, 248), (158, 292)), (2.38, (206, 248), (158, 292)), (2.86, (204, 258), (206, 318))]

def arms_from(keys_list, t):
    out = []
    for side, keys in keys_list:
        k = _keys(keys, t)
        if k: out.append((side, k[0][0], k[0][1], k[1][0], k[1][1]))
    return tuple(out) or None

def hook_arms(t): return arms_from((("L", ARM_L_KEYS), ("R", ARM_R_KEYS)), t)

def hook_expr(t):
    if 0.45 <= t < 0.58: return "blink"
    if t < 1.0: return "neutral"
    if t < 1.55: return "surprised"
    if t < 2.1: return "glance_worry"
    return "embarrassed"

def rumble_amp(t, t0=T_RUM0, t1=T_RUM1, peak=1.0):
    if t < t0 or t >= t1: return 0.0
    u = (t - t0) / (t1 - t0); return peak * min(1.0, u / 0.15) * (1 - u) ** 0.6

def throb_at(t):
    if t < 3.0 or t >= T_FLASH: return 0.0
    u = t - 3.0; ph = 1.4 * u + 0.8 * u * u / 1.3
    return max(0.0, math.sin(2 * math.pi * ph)) ** 4 * min(1.0, u / 0.4)

def hook_throb_times():
    out, t, prev = [], 3.0, 0
    while t < T_FLASH:
        u = t - 3.0; ph = 1.4 * u + 0.8 * u * u / 1.3
        if int(ph + 0.75) > prev: out.append(round(t, 3)); prev = int(ph + 0.75)
        t += 0.002
    return out

def body_view(z, c, expr, et, s, tau_bg, arms=None, streak=0.0, rumble=0.0, jit=0, st=None):
    """avatar view (hook + ending). s = scan line (world y); s <= S0 -> dressed avatar only (frame-0 path)."""
    base = grid_world(z, c); v = View(z, c); T = v.T
    floaters(ImageDraw.Draw(base), T, z, tau_bg)
    cx, cy, sc = AV.anchor_from_cam(z, c)
    if s <= S0:
        lay = AV.avatar_layers(cx + jit, cy, sc, expr, 0.0, 0.0, et, "A", arms=arms)
        base.paste(lay.front, (0, 0), lay.front)
        if rumble > 0: AV.belly_rumble(ImageDraw.Draw(base), T, z, rumble, et)
        return compose(base, bd_body(tau_bg), grid=True)
    layx = AV.avatar_layers(cx, cy, sc, expr, 0.0, 1.0, et, "A", arms=arms)
    win = layx.window
    B0 = base.copy(); B0.paste(layx.back, (0, 0), layx.back)
    wy_row = (np.arange(LH) - LH / 2) / z + c[1]
    stages = {}
    if (wy_row < s - LAG_R).any():
        X = B0.copy(); d = ImageDraw.Draw(X); spine_bone(d, v)
        a = np.array(X); ribs_layer(a, v, win)
        stages['R'] = S2._masked(Image.fromarray(a), B0, win)
    if (wy_row < s - LAG_N).any():
        X = B0.copy(); gut_section(X, v, dict(st, only_neigh=True), win); stages['N'] = S2._masked(X, B0, win)
    if (wy_row < s - LAG_G).any():
        X = B0.copy(); gut_section(X, v, st, win); stages['G'] = S2._masked(X, B0, win)
    out = np.array(B0)
    rows = np.zeros(LH, int)
    for k, L in enumerate((LAG_R, LAG_N, LAG_G)): rows[wy_row < s - L] = k + 1
    for k, key in ((1, 'R'), (2, 'N'), (3, 'G')):
        sel = rows == k
        if sel.any() and key in stages: out[sel] = stages[key][sel]
    Xim = Image.fromarray(out); Xim.paste(layx.front, (0, 0), layx.front)
    if s < S1 + 40:
        Dim = base.copy()
        layd = AV.avatar_layers(cx, cy, sc, expr, 0.0, 0.0, et, "A", arms=arms)
        Dim.paste(layd.front, (0, 0), layd.front)
        al = np.clip((s - wy_row) / 10.0, 0, 1)[:, None]
        pick = SG.BAY < al
        o = np.array(Dim); xa = np.array(Xim); o[pick] = xa[pick]
        Xim = Image.fromarray(o)
        if S0 < s < S1 - 0.5:                                                  # scan line: 1 px cyan-white + soft glow
            ys = int(round((s - c[1]) * z + LH / 2))
            x0, x1 = max(0, int(T((50, 0))[0])), min(LW, int(T((220, 0))[0]))
            a = np.array(Xim).astype(float)
            for dy, k in ((-3, 0.12), (-2, 0.22), (-1, 0.4), (1, 0.4), (2, 0.22), (3, 0.12)):
                y = ys + dy
                if 0 <= y < LH: a[y, x0:x1] = a[y, x0:x1] * (1 - k) + np.array(hx('#4ad8e8')) * k
            if 0 <= ys < LH: a[ys, x0:x1] = hx('#e8ffff')
            Xim = Image.fromarray(a.astype(np.uint8))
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

def hook_state(t):
    s = S0 if t < T_SC0 else lerp(S0, S1, min(1.0, eio((t - T_SC0) / (T_SC1 - T_SC0)) * 0.4 + 0.6 * (t - T_SC0) / (T_SC1 - T_SC0)))
    streak = 0.0
    if t <= T_DV0: z, c = HOOK_Z, HOOK_C
    else:
        u = (t - T_DV0) / (T_FLASH - T_DV0)
        e = ease(min(1.0, u * 1.5))
        z = HOOK_Z + 5.0 * u ** 2; c = (lerp(HOOK_C[0], DIVE_TO[0], e), lerp(HOOK_C[1], DIVE_TO[1], e)); streak = max(0.0, u - 0.2) / 0.8
    return z, c, s, streak

def sc_hook(t):
    z, c, s, streak = hook_state(t)
    ra = rumble_amp(t)
    jit = (1 if int(t * 24) % 2 else -1) if T_RUM0 <= t < T_RUM0 + 0.45 else 0
    st = fed_state(t); st['throb'] = throb_at(t)
    return body_view(z, c, hook_expr(t), t, s, t, arms=hook_arms(t), streak=streak, rumble=ra, jit=jit, st=st)

# ============================== BEATS 9-10: zoom out, reverse scan, pat gag, back to frame 0 ==============================
def tau_end(t): return round((t - (TOTAL - 1 / FPS)) * FPS) / FPS        # == 0 on the last frame (== frame 0)

PAT_KEYS = [(42.62, (204, 262), (206, 326)), (42.8, (210, 258), (162, 291)), (42.92, (210, 258), (162, 285)),
            (43.04, (210, 258), (162, 291)), (43.16, (210, 258), (162, 285)), (43.28, (210, 258), (162, 291)),
            (43.6, (204, 262), (206, 326))]
T_GAG = 42.6

def out_state(t):
    lt = t - 40.0
    if lt < 0.6:                                   # quick pull-out, done before the caption so the face never sits under it
        e = eio(lt / 0.6); z = lerp(GV_Z, HOOK_Z, e); c = (135, 85 + 145 / z)    # head top pinned at canvas y 95
    else: z, c = HOOK_Z, HOOK_C
    if lt < 0.9: s = S1 + 40
    elif lt < 2.4: s = lerp(S1 + 40, S0, eio((lt - 0.9) / 1.5))
    else: s = S0
    if lt < 1.6: expr = "relieved"
    elif t < T_GAG: expr = "smile"
    elif t < T_GAG + 0.2: expr = "relieved"
    elif t < 43.75: expr = "smile"
    else: expr = "neutral"
    return z, c, s, expr

def sc_out(t):
    z, c, s, expr = out_state(t)
    arms = arms_from((("R", PAT_KEYS),), t) if t < 43.6 else None
    if arms: arms = tuple(a_ + (1,) for a_ in arms)                         # hand drawn over the pocket seam
    ra = rumble_amp(t, T_GAG, T_GAG + 0.4, 0.55)
    jit = (1 if int(t * 24) % 2 else -1) if T_GAG <= t < T_GAG + 0.2 else 0
    st = fed_state(t)
    return body_view(z, c, expr, t, s, tau_end(t), arms=arms, rumble=ra, jit=jit, st=st)

# ============================== compositor ==============================
def draw_lo(name, lt):
    t = lt + START[name]
    info = {}
    if name == "hook":
        if t < T_FLASH: return sc_hook(t), info
        im, v = sc_fed(t - 5.0); info['v'] = v
        im = compose(fade_top(im), SB.bd_tis(t), grid=False); draw_mini(im, "fed", 0.0); return im, info
    if name in ("out", "end"): return sc_out(t), info
    fn = dict(fed=sc_fed, empty=sc_empty, wave=sc_wave, wall=sc_wall, sound=sc_sound, truth=sc_truth, eat=sc_eat)[name]
    im, v = fn(lt)
    info['v'] = v
    im = compose(im if name == "wall" else fade_top(im), SB.bd_tis(t), grid=False)
    draw_mini(im, name, lt)
    draw_cameo(im, t)
    return im, info

def one(text, col, sz=LBIG): return [[(text, sz, col)]]

def label_set(name, lt, info):
    """labels as (alpha, draw(D)): each fades in after its scene's wipe and out before the scene ends (no ghosts at cuts)"""
    v = info.get('v')
    out = []
    i = next(k for k, s in enumerate(SCN) if s[0] == name)
    dur = SCN[i][2] - SCN[i][1]
    def add(t_on, *args, t_off=None):
        end = dur - 0.1 if t_off is None else t_off
        a = min(ease((lt - t_on) / 0.25), ease((end - lt) / 0.3))
        if a > 0.01: out.append((a, lambda D: lab(D, *args)))
    WT = (lambda q: v.T(q)) if v is not None else None
    stc, sic = hx('#ffc0b0'), hx('#ffb0a0')
    if name == "fed":
        add(0.6, one("STOMACH", stc), 330, 664, WT((181, 262)), stc)
        add(1.4, one("SMALL INTESTINE", sic), 420, 1500, WT((112, 336)), sic)
    elif name == "empty":
        add(1.1, one("GAS + FLUID", hx('#e0e4ec')), 330, 664, WT((171, 241)), hx('#e0e4ec'))
    elif name == "wave":
        tl = 13.0 + max(lt, 1.0)
        tgt = WT(gut_pt(wave_front4(tl) - 6))
        sm = [WT(gut_pt(wave_front4(min(17.45, max(13.6, tl + dt))) - 22)) for dt in (-0.5, -0.25, 0, 0.25, 0.5)]
        ax, ay = sum(q[0] for q in sm) / 5 * SC, sum(q[1] for q in sm) / 5 * SC
        bx = min(640.0, max(290.0, ax)); by = max(640.0, ay - 70 - 107)
        add(1.0, pl2("CLEANING WAVE", "MMC", G['waveH']), bx, by, tgt, G['waveH'])
    elif name == "wall":
        mc = hx('#ffb8bc')
        add(0.8, [[("GUT MUSCLE", LBIG, mc)], [("CIRCULAR LAYER", LBIG, mix(mc, P["dim"], 0.25))]], 360, 1500, (100, 352), mc)
        rx = wall_rings(lt)[0]
        tx = min(228.0, max(30.0, rx + 30))
        add(1.2, one("LEFTOVERS + GERMS", hx('#f0d890')), 480, 616, (tx, 244), hx('#f0d890'), t_off=4.6)
    elif name == "sound":
        add(0.6, one("STOMACH", stc), 330, 664, WT((181, 262)), stc)
        add(1.2, one("SMALL INTESTINE", sic), 420, 1500, WT((112, 336)), sic)
    elif name == "truth":
        add(4.1, [[("TIMER SIGNAL", LBIG, G['lime'])], [("MOTILIN", LSM, mix(G['lime'], G['limeH'], 0.3))]], 400, 1490,
            WT((105.5, 297)), G['lime'])
    elif name == "eat":
        add(1.4, one("FOOD = WAVE OFF", hx('#f0c890')), 360, 664, WT((174, 276)), hx('#f0c890'))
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
            l = max(0.0, min(LW - bw, (LW - bw) / 2 + 12)); tp = max(0.0, min(LH - bh, (LH - bh) / 2 - 10))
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

def ff_effect(big, lt):
    """time-skip: VHS-style fast-forward tracking bands for ~0.45 s"""
    u = lt / 0.45
    a = np.array(big)
    k = 1 - u
    for j in range(7):
        y0 = int((j * 293 + u * 2400) % H); h = 26 + (j * 17) % 40
        sh = int((24 + 18 * math.sin(j * 2.1)) * k) * (1 if j % 2 else -1)
        a[y0:y0 + h] = np.roll(a[y0:y0 + h], sh, axis=1)
        a[y0:y0 + 3] = (a[y0:y0 + 3] * (1 - 0.7 * k) + 255 * 0.7 * k).astype(np.uint8)
    return Image.fromarray(a)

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
            D.rectangle([0, yl + 4, W, yl + 7], fill=G['wave'])
            big = prev
    elif name in DISSOLVE_IN and lt < 0.33:                       # short, chunky (2x2 canvas px) dither dissolve
        pn, pa, pb = SCN[i - 1]
        prev = np.array(render_scene(i - 1, pb - pa + lt))
        u = ease(lt / 0.33)
        m = np.repeat(np.repeat(SG.BAYER4[(YY // 2) % 4, (XX // 2) % 4] < u, SC, 0), SC, 1)
        prev[m] = np.array(big)[m]
        big = Image.fromarray(prev)
    elif name in FF_IN and lt < 0.45:
        big = ff_effect(big, lt)
    D = ImageDraw.Draw(big); D.fontmode = "1"
    draw_hud(D, t)
    draw_meter(D, t)
    draw_captions(D, t)
    return big

# timing hooks for the audio script (global seconds)
def rumble_times(): return [T_RUM0, T_GAG]
def pat_times(): return [k[0] for k in PAT_KEYS if k[2] == (162, 291)]
def squeeze_times(): return [SQ0 + k * 0.55 for k in range(int((SQ1 - SQ0) / 0.55))]
def wave_ring_times(): return [13.7 + k * 0.42 for k in range(int((17.5 - 13.7) / 0.42) + 1)]
def sound_ring_times(): return [23.7 + k * 0.5 for k in range(10)] + [23.95 + k * 0.5 for k in range(9)]
def tick_times(): return [32.5 + k * 0.5 for k in range(7)]
