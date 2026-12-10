"""07 Sunburn, B version (A/B storywriter test), 45 s: scenes, timeline, overlays, frame(t).
Copied from scenes_sunburn.py (A). Fair A/B: A's scene drawing is reused unchanged and re-timed to B's beat sheet
(out/sunburn_B/beat_sheet.md) through a per-scene piecewise-linear time map (B time -> A time, `amap`). Only the story,
captions and pacing differ, plus the owner-approved visuals: tank top + board shorts (runtime sprite variant "T",
avatar.py untouched), a visible pixel sun in the hook and the ending, the hook caption on frame 0 and the last frame, a
"STEP n/3" chip, and a tank-top twist shot (red arm with the tan line at the strap).
Anatomy: out/sunburn_B/anatomy_brief.md (OWNER DECISION: TANK TOP) on top of A's out/sunburn/anatomy_brief.md.
Front view, person's left = viewer's right; the zoomed arm is the avatar's left forearm (viewer's right)."""
import platform as _platform
def _no_wmi(*a): raise OSError("WMI query skipped")
_platform._wmi_query = _no_wmi      # this machine's WMI service hangs; scipy's import asks it for the CPU arch (process-local)
from lib import *
import scenes_stomachgrowl as GR
import avatar as AV
from scipy.ndimage import distance_transform_edt
from functools import lru_cache
from kit import (YY, XX, BAY, BAYER4, FLOATS, compose, floaters, erode, fade_top, BAYF, put_inset, lab, grid_world, _masked,
                 View, shade4, tint, dimm, cell_col, hsh, pl2, LBIG, LSM, _keys, fg_particles)
from scenes_gum import bd_body, BODY_FILL, BODY_LINE       # body outline: still in the old file until body.py

TOTAL = 45.0
# B timeline (global B seconds)
SCN = [("hook", 0.0, 5.0), ("rays", 5.0, 12.5), ("dna", 12.5, 17.0), ("selfdestruct", 17.0, 21.5), ("alarm", 21.5, 29.0),
       ("twist", 29.0, 33.0), ("peel", 33.0, 37.0), ("end", 37.0, 44.0), ("settle", 44.0, 45.0)]
# A timeline: the reused scene functions below still run on A's clock (their constants are A seconds)
SCN_A = [("hook", 0.0, 5.0), ("rays", 5.0, 11.5), ("dna", 11.5, 16.0), ("selfdestruct", 16.0, 21.0), ("alarm", 21.0, 28.0),
         ("twist", 28.0, 32.5), ("peel", 32.5, 36.5), ("end", 36.5, 44.0), ("settle", 44.0, 45.0)]
WIPE_IN = {"selfdestruct", "alarm", "twist", "peel", "end"}     # slice wipes; hook->rays = flash; rays->dna = dither
DISSOLVE_IN = {"dna"}
WIPE = 0.5
START = {n: a for n, a, _ in SCN_A}             # A clock (used inside the reused A scene code)
START_B = {n: a for n, a, _ in SCN}
# B time -> A time per scene: piecewise linear knots (tB, tA), extrapolated with the end slopes (wipes / dither render the
# previous scene a little past its end). hook / end / settle run natively on B time (identity).
TMAP = {"rays": [(5.0, 5.0), (6.6, 6.5), (11.55, 11.0), (12.5, 11.5)],
        "dna": [(12.5, 11.5), (14.6, 13.3), (17.0, 16.0)],
        "selfdestruct": [(17.0, 16.0), (21.5, 21.0)],
        "alarm": [(21.5, 21.0), (29.0, 28.0)],
        "twist": [(29.0, 28.0), (33.0, 32.5)],
        "peel": [(33.0, 32.5), (37.0, 36.5)]}

def _pw(knots, x, inv=False):
    ks = [(b, a) for a, b in knots] if inv else knots
    for (x0, y0), (x1, y1) in zip(ks, ks[1:]):
        if x <= x1 or (x1, y1) == ks[-1]:
            if x < ks[0][0]: (x0, y0), (x1, y1) = ks[0], ks[1]
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)

def amap(name, tB):
    """B global time -> A global time for the reused scene drawing"""
    return _pw(TMAP[name], tB) if name in TMAP else tB

def bmap(name, tA):
    """A global time -> B global time (audio cue placement)"""
    return _pw(TMAP[name], tA, inv=True) if name in TMAP else tA
YEL = hx('#ffd84a')
smoothstep = GR.smoothstep
def ramp(*h): return tuple(hx(c) for c in h)
def bump(x, c, w): return np.exp(-((x - c) / w) ** 2)

# ============================== palette (brief sec. 10) ==============================
K = {k: hx(v) for k, v in dict(
    bone='#e8dcc0', boneS='#bfae8a', boneO='#6a5f48', uvb='#9a6bff', uva='#6a4fb0', photon='#c4a8ff',
    warm='#ffb060', alarm='#ffd84a', repair='#7fe0c8', art='#e0404a', artD='#a8283a', vein='#7a1c2a', bright='#ff6a5a',
    nerve='#f0e0a8', nerveD='#c8b888', duct='#e9c98a', ductD='#b08a50', foll='#f6dfc8', hair='#6a4a34', mel='#8a6a4a',
    melArm='#a98458', melano='#5a3a24', cap='#6a4328', redwash='#e2554e', flake='#f3ead8', flakeU='#c9b89a',
    dimer='#ff6a3a', dimerM='#ff9a4a', dimerC='#ffd08a', sbN='#2a1038', sbNR='#5a3a78', wbc='#ece6e0', wbcN='#8a6a86',
    ring='#ffe8c0').items()}
BONE_R = ramp('#6a5f48', '#bfae8a', '#d9c9a0', '#e8dcc0', '#f6ecd0')
CORN_R = ramp('#b48a76', '#c9a38c', '#e3c3ab', '#ecd0ba', '#f3dcc8')
GRAN_R = ramp('#a86e66', '#c98c80', '#dca394', '#e9b7a6', '#f3c9b8')
SPIN_R = ramp('#b8706c', '#d08a84', '#e39a8f', '#f2b3a2', '#f8c8b8')
BAS_R = ramp('#9a5450', '#b25f58', '#cf7c6e', '#e8977f', '#efab93')
NUC_R = ramp('#4a3254', '#654670', '#7a5884', '#8f6a9a', '#a888b0')
SB_R = ramp('#a03a6a', '#d44a86', '#ff6fa8', '#ff8cba', '#ffb0d0')
DERM_R = ramp('#7a3038', '#a94f50', '#c4685e', '#d07a6a', '#d9826f')
COLL_R = ramp('#a8605a', '#d0907e', '#e0a894', '#ecbca8', '#f0c4b0')
FAT_R = ramp('#5a4a28', '#a08a48', '#bca060', '#c8b070', '#dcc890')
TC = AV.VARIANTS["A"]['top_c']; SK = AV.VARIANTS["A"]['skin']

# runtime-only expressions (avatar.py untouched; same trick as 06's blink twins)
AV.EXPRESSIONS.setdefault("dozy", ("closed", "soft", "smile", 0, 0.0, False))
AV.EXPRESSIONS.setdefault("worried", ("open", "raised", "wavy", 0, 0.55, False))
AV.EXPRESSIONS.setdefault("strained_red", ("squeeze", "tense", "grit", 0, 0.5, False))
AV.EXPRESSIONS.setdefault("ahha", ("wide", "raised", "o", 0, 0.3, False))
AV.EXPRESSIONS.setdefault("smug", ("det", "raised", "smile", 0, 0.0, False))
for _e in ("neutral", "curious", "puzzled", "relieved", "worried"):
    _x = AV.EXPRESSIONS[_e]
    AV.EXPRESSIONS.setdefault(_e + "_blink", ("closed",) + _x[1:])

# ============================== B outfit: teal tank top + board shorts (runtime variant "T"; avatar.py untouched) ==============================
# Built from avatar.py's existing `top="tee"` path, then a post-pass on the cached world sprite: tee sleeves + collar ->
# bare skin, the top cut to a tank (straps on the inner half of each shoulder, scoop neckline, armholes), pants -> sky
# blue board shorts with a hem at world y 380 and bare shins below. All skin uses exactly the skin ramp, so skin_red()
# reddens it and the cloth edges stay crisp (the tan line).
TANK = "T"
AV.VARIANTS[TANK] = dict(AV.VARIANTS["A"], top="tee", name="Teal tank + board shorts")
SHORTS = ramp('#1d3f66', '#2d5f95', '#3f82c4', '#6aa8e0', '#9cc8f0')
SHORTS_HEM = 380
_TANK_R = [(135, 190), (141, 188), (146, 183), (149, 176), (150, 168), (155, 168), (156, 180), (159, 190), (166, 200),
           (178, 208), (192, 214), (200, 220), (206, 226), (206, 345), (135, 345)]
TANK_POLY = _TANK_R + [(270 - x, y) for x, y in reversed(_TANK_R[:-1])][:-1]
_orig_sprite = AV.avatar_sprite

def _swap_ramp(rgb, m, src, dst):
    """recolour pixels of mask m that use ramp src (incl. the softened inner outline) to the matching ramp dst entries"""
    pairs = [(src[k], dst[k]) for k in range(5)] + [(mix(src[0], src[1], 0.25), mix(dst[0], dst[1], 0.25))]
    sub = rgb[m]
    out = sub.copy()
    for a, b in pairs:
        out[(sub == np.array(a, np.uint8)).all(-1)] = b
    rgb[m] = out

def _nbr_any(m):
    pm = np.pad(m, 1)
    return pm[:-2, 1:-1] | pm[2:, 1:-1] | pm[1:-1, :-2] | pm[1:-1, 2:]

@lru_cache(maxsize=48)
def _sprite_b(variant="A", expr="neutral", breath=0.0, t=0.0, arms=None):
    if variant != TANK: return _orig_sprite(variant, expr, breath, t, arms) if arms is not None else _orig_sprite(variant, expr, breath, t)
    S = _orig_sprite(TANK, expr, breath, t, arms) if arms is not None else _orig_sprite(TANK, expr, breath, t)
    rgb = S.rgb.copy()
    YYw, XXw = AV.YY, AV.XX
    sk, tc = SK, TC
    hem = 331
    tor = AV._pmask(AV.torso_poly(0.0))
    neck = np.zeros_like(tor); x0, y0, x1, y1 = AV.NECK_BOX; neck[y0:y1 + 1, x0:x1 + 1] = True
    coll = AV._emask((121, 163, 149, 184)) & ~AV._emask((124, 164, 146, 181)) & (YYw >= 168)
    face = AV._emask(AV.HEAD_BOX) | AV._pmask(AV.JAW)
    limbs_a, limbs_h = AV._limb_world(arms, 0.0)
    limbs = limbs_a | limbs_h
    tank = tor & AV._pmask(TANK_POLY) & (YYw < hem)
    top = tor & (YYw < hem)
    # --- bare chest / shoulders / collar area -> skin (same cylinder shading as the tee had)
    R = ((top | coll | (neck & (YYw >= 168))) & ~tank & ~limbs & ~face) & S.body
    vt = np.where(neck, 0.55 - 0.45 * AV._run_nx(neck), 0.55 - 0.38 * AV._run_nx(top))
    idx = AV._tones(vt)
    rgb[R] = np.array(sk, np.uint8)[idx[R]]
    body = S.body
    sil = R & _nbr_any(~body)
    rgb[sil] = sk[0]
    rgb[R & ~sil & _nbr_any(limbs & ~(neck | face))] = sk[1]                  # soft shade where the arms lie on the chest
    # --- tank: remove the tee's chest pocket, crisp dark edge along straps / neckline / armholes
    pk = tank & (XXw >= 147) & (XXw <= 160) & (YYw >= 202) & (YYw <= 215)
    vtt = 0.55 - 0.38 * AV._run_nx(top)
    rgb[pk] = np.array(tc, np.uint8)[AV._tones(vtt)[pk]]
    edge = tank & _nbr_any(R)
    rgb[edge] = tc[0]
    # --- default (hanging) arms: tee sleeve -> skin; erase the sleeve hem rows
    if arms is None:
        _swap_ramp(rgb, limbs_a, tc, sk)
        for yy in (227, 228):
            row = limbs_a[yy] & limbs_a[226]
            rgb[yy, row] = rgb[226, row]
        wr = limbs_h & AV._erode(limbs_a | limbs_h) & (rgb == np.array(mix(sk[0], sk[1], 0.25), np.uint8)).all(-1)
        rgb[wr] = sk[1]                                                    # wrist: soft crease, not a dark band
    else:
        posed = {}
        for arm in arms:
            side, ex, ey, hx_, hy_ = arm[:5]
            posed[side] = AV._posed_arm(side, (ex, ey), (hx_, hy_), 0.0, 0.0)
        default_sides = {"L", "R"} - set(posed)
        if default_sides:                                                  # the other arm still hangs: swap its sleeve
            dm = np.zeros_like(tor)
            for sd in default_sides:
                dm |= AV._pmask(AV.ARM_R) if sd == "R" else AV._pmask(AV._mirror(AV.ARM_R))
            _swap_ramp(rgb, dm, tc, sk)
            for yy in (227, 228):
                row = dm[yy] & dm[226]
                rgb[yy, row] = rgb[226, row]
        order = [a[0] for a in arms]
        limb_u = {}
        for arm in arms:                                                   # bare arm = sleeve + wrist + hand, one shape
            side, ex, ey, hx_, hy_ = arm[:5]
            sl, cf, hm = posed[side]
            L = math.hypot(hx_ - ex, hy_ - ey) or 1.0
            wx, wy = hx_ - (hx_ - ex) / L * 8, hy_ - (hy_ - ey) / L * 8
            mm = Image.new("L", (AV.WW, AV.WH)); ImageDraw.Draw(mm).line([(wx, wy), (hx_, hy_)], fill=255, width=11)
            limb_u[side] = sl | hm | (np.array(mm) > 0)
        for i, side in enumerate(order):                                   # repaint posed arms as bare skin, in order
            U = limb_u[side]
            later = np.zeros_like(tor)
            for s2 in order[i + 1:]: later |= limb_u[s2]
            vv = 0.6 - 0.45 * AV._run_nx(U)
            paint_m = U & ~later
            rgb[paint_m] = np.array(sk, np.uint8)[AV._tones(vv)[paint_m]]
            rgb[paint_m & ~AV._erode(U)] = sk[0]
    # --- board shorts + bare shins
    shoes = np.zeros_like(tor)
    for lx in (105, 165):
        shoes |= AV._pmask([(lx - 25, 504), (lx - 23, 497), (lx - 14, 494), (lx + 14, 494), (lx + 23, 497), (lx + 25, 504),
                            (lx + 24, 509), (lx - 24, 509)])
    legs = tor & (YYw >= hem - 2) & ~shoes
    nxl = AV._run_nx(tor & (YYw >= hem - 2) & (XXw != 135))
    sh_m = legs & (YYw < SHORTS_HEM)
    shin = legs & (YYw >= SHORTS_HEM)
    rgb[sh_m] = np.array(SHORTS, np.uint8)[AV._tones(0.55 - 0.42 * nxl)[sh_m]]
    rgb[shin] = np.array(sk, np.uint8)[AV._tones(0.6 - 0.45 * nxl)[shin]]
    lsil = legs & _nbr_any(~body)
    rgb[lsil & sh_m] = SHORTS[0]; rgb[lsil & shin] = sk[0]
    rgb[sh_m & (XXw == 135) & (YYw < 356)] = SHORTS[0]                       # centre seam
    rgb[sh_m & (YYw == hem + 1)] = SHORTS[1]                                # waistband
    rgb[sh_m & (YYw == SHORTS_HEM - 1)] = SHORTS[0]                          # hem: dark row + light row above
    rgb[sh_m & (YYw == SHORTS_HEM - 2) & ~lsil] = SHORTS[3]
    rgb[shin & _nbr_any(shoes)] = sk[1]
    extra = np.zeros_like(tor)
    if arms is not None:
        for U in limb_u.values(): extra |= U & ~S.body                    # the filled wrist joins the sprite masks
    if extra.any():
        gh = S.ghost.copy(); gh[extra] = AV.BODY_FILL
        return S._replace(rgb=rgb, body=S.body | extra, below=S.below | extra, gsil=S.gsil | extra, ghost=gh)
    return S._replace(rgb=rgb)

AV.avatar_sprite = _sprite_b                                                 # runtime only (this process)

def mini_icon_b():
    """A's dressed 24x40 icon with bare arms (tank) and board shorts over bare shins"""
    a = np.array(AV.mini_icon("A", 0.0, False))
    V = AV.VARIANTS["A"]
    for x in (1, 2, 21, 22):
        col = a[:, x]
        m = (col == np.array(V['top_c'][2], np.uint8)).all(-1)
        col[m] = V['skin'][2]
    ys = round(AV.mini_xy(0, SHORTS_HEM)[1])
    pm = (a == np.array(V['pants'][2], np.uint8)).all(-1)
    yy = np.arange(a.shape[0])[:, None] + np.zeros((1, a.shape[1]), int)
    a[pm & (yy < ys)] = SHORTS[2]; a[pm & (yy >= ys)] = V['skin'][2]
    return Image.fromarray(a)

# ============================== captions (global time, exactly the beat sheet) ==============================
H1 = ["Sunburn isn't **heat** damage.", "So what is it?"]
# B captions (global B time). A caption that spans a wipe/dither holds through it and the next one starts right after the
# wipe ends (never fades in over it). H1 is at full opacity on frame 0 (no fade-in) and pops back in at 43.7 (3 frames)
# so the last frame shows the same caption pixels.
CAPS = [(0.0, 3.6, H1),
        (5.3, 8.8, ["You feel **fine** now.", "Hours later, you're red."]),
        (9.0, 12.9, ["**Step 1** of 3: invisible rays", "reach your skin cells."]),
        (12.95, 17.0, ["**Step 2:** one ray glues", "two DNA letters together."]),
        (17.5, 21.5, ["Can't be repaired?", "Some cells **self-destruct.**"]),
        (22.0, 25.5, ["**Step 3:** hurt cells ring", "an alarm. Vessels widen."]),
        (25.5, 29.0, ["Blood floods in.", "That's the **red.**"]),
        (29.5, 33.0, ["It wasn't **heat.**", "The alarm takes **hours.**"]),
        (33.5, 37.0, ["So the top layer **peels,**", "fresh skin below."]),
        (40.2, 43.7, ["Skin alarms are slow.", "**Hats** aren't."]),
        (43.7, TOTAL + 1.0, H1)]
CAP_GY = 196
WIPE_ENDS = {17.0, 21.5, 29.0, 33.0, 37.0}         # captions ending at a slice wipe fade out 0.15 s before it starts
CAP_MAXW = 1010
T_FLASH = 4.4

def _segs(s):
    return [(p, YEL if k % 2 else P['white']) for k, p in enumerate(s.split("**")) if p]

def cap_size(lines):
    for sz in (56, 48):
        if all(font(sz).getlength(l.replace("**", "")) <= CAP_MAXW for l in lines): return sz
    return 40

def draw_captions(D, t):
    if T_FLASH <= t < T_FLASH + 0.15: return                                  # never over the white dive flash
    for t0, t1, lines in CAPS:
        if t0 <= t < t1:
            if t0 == 0.0: a = ease((t1 - t) / 0.2)                            # H1 on frame 0: already there
            elif t1 > TOTAL: a = min(1.0, (t - t0) * FPS / 3.0)               # loop pop-in over 3 frames
            elif t1 in WIPE_ENDS: a = min(ease((t - t0) / 0.15), ease((t1 - 0.15 - t) / 0.15))   # gone before the wipe
            else: a = min(ease((t - t0) / 0.15), ease((t1 - t) / 0.2))
            a = min(1.0, a)
            sz = cap_size(lines); f = font(sz); top = f.getbbox("A")[1]; ch = f.getbbox("A")[3] - top
            for k, s in enumerate(lines):
                y = CAP_GY + k * (ch + 22) - top
                segs = _segs(s); w = sum(f.getlength(p) for p, _ in segs); x = W / 2 - w / 2
                for p, col in segs:
                    c = mix(P['bg'], col, a) if a < 1 else col
                    D.text((x, y), p, font=f, fill=c, stroke_width=7, stroke_fill=P['ink'])
                    x += f.getlength(p)

# ============================== stage HUD + progress dots + SKIN ALARM meter ==============================
STAGES = [(5.0, 17.0, "SUN", hx('#ffd27a')), (17.0, 29.0, "HOURS LATER", hx('#ff9a70')),
          (29.0, 33.0, "NEXT DAY", hx('#ff6a60')), (33.0, 37.0, "DAYS LATER", hx('#f0c0a0'))]
INSIDE_C = hx('#ffd27a')
BEATS = [b for _, b, _ in SCN[:8]]

def hud_alpha(t):
    if t < 5.0: return 0.0
    if t < 5.3: return ease((t - 5.0) / 0.3)
    if t >= 37.0: return max(0.0, 1 - ease((t - 37.0) / 0.9))
    return 1.0

def draw_hud(D, t):
    a = hud_alpha(t)
    if a <= 0.01: return
    x, y = 50, 30
    st = next((s for s in STAGES if s[0] <= t < s[1]), None)
    if st is None and t >= 37.0: st = STAGES[-1]
    if st is not None:
        col = st[3]
        if t - st[0] < 0.5: col = mix(P['white'], col, ease((t - st[0]) / 0.5))
        col = mix(P['bg'], col, a)
        for ox in (0, 20):
            D.polygon([(x + ox - 2, y - 3), (x + ox + 18, y + 14), (x + ox - 2, y + 31)], fill=P['ink'])
            D.polygon([(x + ox, y), (x + ox + 15, y + 14), (x + ox, y + 28)], fill=col)
        f = font(48); top = f.getbbox(st[2])[1]
        D.text((x + 50, y - top), st[2], font=f, fill=col, stroke_width=4, stroke_fill=P['ink'])
        if st[2] == "SUN":                                              # small sun glyph after the word
            cx_, cy_ = x + 50 + f.getlength(st[2]) + 36, y + 14
            for k in range(8):
                ang = k * math.pi / 4 + t * 0.6
                D.line([cx_ + math.cos(ang) * 15, cy_ + math.sin(ang) * 15, cx_ + math.cos(ang) * 22, cy_ + math.sin(ang) * 22],
                       fill=col, width=4)
            D.ellipse([cx_ - 11, cy_ - 11, cx_ + 11, cy_ + 11], fill=col, outline=P['ink'], width=3)
    cur = max(i for i, b in enumerate(BEATS) if b <= t)
    for i in range(len(BEATS)):
        dx = x + i * 26; dy = 76
        pc = next((s[3] for s in STAGES if s[0] <= BEATS[i] < s[1]), INSIDE_C)
        if i < cur: c, r = mix(P['bg'], pc, 0.75 * a), 6
        elif i == cur: c, r = mix(P['bg'], P['white'] if (t * 2) % 1 < 0.5 else pc, a), 8
        else: c, r = mix(P['bg'], hx('#3a4252'), a), 5
        D.rectangle([dx - r - 2, dy + 8 - r - 2, dx + r + 2, dy + 8 + r + 2], fill=P['ink'])
        D.rectangle([dx - r, dy + 8 - r, dx + r, dy + 8 + r], fill=c)

T_HIT = 13.3                    # A clock (dna scene)
T_HIT_B = 14.6                  # the same hit on the B clock (TMAP["dna"] knot)
def alarm_frac(t):
    """SKIN ALARM (no numbers; B clock): off in 2, tick in 3, rising 4, peak 5-6, falling 7, near zero 8"""
    if t < T_HIT_B + 0.1: return 0.0
    if t < 17.0: return 0.1 * ease((t - T_HIT_B - 0.1) / 0.5)
    if t < 21.5: return lerp(0.1, 0.5, ease((t - 17.3) / 4.0))
    if t < 26.0: return lerp(0.5, 0.96, ease((t - 21.7) / 4.2))
    if t < 33.1: return 0.96 + 0.015 * math.sin(t * 7)
    if t < 37.0: return lerp(0.96, 0.3, ease((t - 33.1) / 3.6))
    return lerp(0.3, 0.05, ease((t - 37.0) / 0.8))

def meter_alpha(t):
    """B beat sheet: meter off in beat 2; on from the DNA scene (after its dither) until the HUD fades"""
    if t < 12.9: return 0.0
    return min(hud_alpha(t), ease((t - 12.9) / 0.3))

STEPS = [(5.3, 12.5, 1), (12.9, 17.0, 2), (22.0, 29.0, 3)]   # "STEP n/3" chip (beats 2, 3, 5), starts after wipes
def draw_step(D, t):
    st = next((s for s in STEPS if s[0] <= t < s[1]), None)
    if st is None: return
    a = min(ease((t - st[0]) / 0.25), ease((st[1] - t) / 0.25))
    if a <= 0.01: return
    txt = f"STEP {st[2]}/3"
    f = font(40); top = f.getbbox(txt)[1]; w = f.getlength(txt)
    x, y = STEP_XY
    col = mix(P['bg'], YEL, a)
    D.rectangle([x, y, x + w + 96, y + 52], fill=P['ink'], outline=mix(P['bg'], mix(YEL, P['ink'], 0.35), a), width=3)
    D.text((x + 14, y + 26 - (f.getbbox(txt)[3] - top) / 2 - top), txt, font=f, fill=col)
    for k in range(3):                                              # three pips, filled up to n
        px = x + w + 26 + k * 22; c = col if k < st[2] else mix(P['bg'], hx('#3a4252'), a)
        D.rectangle([px - 2, y + 16, px + 14, y + 36], fill=P['ink'])
        D.rectangle([px, y + 18, px + 12, y + 34], fill=c)
STEP_XY = (600, 20)            # in the stage-HUD row, right of the stage word (under the mini-map it crowded the labels)

def draw_meter(D, t):
    a = meter_alpha(t)
    if a <= 0.01: return
    x, y, w, h = 50, 136, 420, 34
    f = font(40); top = f.getbbox("S")[1]
    lc = mix(P['bg'], hx('#fff0c8'), a)
    D.text((x, 104 - top), "SKIN ALARM", font=f, fill=lc, stroke_width=4, stroke_fill=P['ink'])
    D.rectangle([x, y, x + w, y + h], fill=P['ink'], outline=mix(P['bg'], P['dim'], a), width=3)
    fr = alarm_frac(t)
    fw = int((w - 12) * fr)
    if fw > 0:
        c = mix(YEL, hx('#ff5a4a'), min(1.0, fr * 1.1))
        D.rectangle([x + 6, y + 6, x + 6 + fw, y + h - 6], fill=mix(P['bg'], c, a))
        D.rectangle([x + 6, y + 6, x + 6 + fw, y + 11], fill=mix(P['bg'], mix(c, (255, 255, 255), 0.4), a))
    for k in range(1, 4):
        D.line([x + w * k / 4, y + h - 8, x + w * k / 4, y + h - 4], fill=mix(P['bg'], P['dim'], a), width=2)
    # bell glyph: swings when the alarm is high
    gx = x + font(40).getlength("SKIN ALARM") + 40; gy = 118
    sw = 0.0 if fr < 0.2 else 0.35 * fr * math.sin(t * 18)
    ca, sa = math.cos(sw), math.sin(sw)
    def R(px, py): return (gx + px * ca - py * sa, gy + px * sa + py * ca)
    bell = [R(-15, 12), R(-11, 4), R(-10, -6), R(-5, -12), R(5, -12), R(10, -6), R(11, 4), R(15, 12)]
    bc = mix(P['bg'], mix(hx('#e8d8a8'), YEL, min(1.0, fr * 1.4)), a)
    D.polygon(bell, fill=bc, outline=P['ink'], width=3)
    cx_, cy_ = R(0, 16); D.ellipse([cx_ - 4, cy_ - 4, cx_ + 4, cy_ + 4], fill=bc, outline=P['ink'], width=2)
    if fr > 0.45:
        for sg in (-1, 1):
            k = 0.5 + 0.5 * math.sin(t * 9)
            D.arc([gx - 26 - 4 * k, gy - 18, gx + 26 + 4 * k, gy + 18], 300 if sg > 0 else 200, 340 if sg > 0 else 240,
                  fill=mix(P['bg'], YEL, a * k), width=3)

# ============================== mini-map (beats 2-7): body -> forearm -> skin ==============================
MINI_ICON = mini_icon_b()
MINI_POS = (6, 88)
MK = (21.5, 26.5)               # brief sec. 0: VR forearm marker
GLOW = hx('#ffd070')
T_CUT = 6.5                     # forearm x-ray -> skin cutaway (A clock)
T_CUT_B = 6.6                   # the same cut on the B clock

def draw_mini(im, t):
    d = ImageDraw.Draw(im)
    x0, y0 = MINI_POS
    d.rectangle([x0 - 2, y0 - 2, x0 + AV.MINI_W + 1, y0 + AV.MINI_H + 1], fill=P['ink'], outline=BODY_LINE)
    im.paste(MINI_ICON, MINI_POS)
    cx, cy = x0 + MK[0], y0 + MK[1]
    if t < 5.6:                                                    # step 1: the whole forearm lit
        if (t * 4) % 1 < 0.7: d.rectangle([x0 + 21, y0 + 24, x0 + 22, y0 + 29], fill=GLOW)
        return
    r = 2 + int(((t % 1.0)) * 2)                                   # step 2: dot + ring on the forearm
    d.ellipse([cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1], outline=P['ink'])
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GLOW if r < 3 else mix(GLOW, P['ink'], 0.4))
    d.rectangle([cx - 0.5, cy - 0.5, cx + 0.5, cy + 0.5], fill=P['white'] if (t % 1.0) < 0.5 else GLOW)
    if t >= T_CUT_B:                                               # step 3: zoom bubble with the skin layers
        bx, by = x0 + AV.MINI_W + 5, y0 + 8
        d.line([cx + 2, cy, bx - 1, by + 7], fill=GLOW)
        d.rectangle([bx - 1, by - 1, bx + 14, by + 14], fill=P['ink'], outline=GLOW)
        rd = red_at(t)
        derm = mix(hx('#d9826f'), K['redwash'], rd)
        for yy, c in ((0, hx('#f3dcc8')), (1, hx('#f3dcc8')), (2, hx('#f2b3a2')), (3, hx('#f2b3a2')), (4, hx('#e39a8f')),
                      (5, hx('#cf7c6e'))):
            d.line([bx, by + yy, bx + 13, by + yy], fill=c)
        d.rectangle([bx, by + 6, bx + 13, by + 13], fill=derm)
        for k in range(3):
            px = bx + 2 + k * 5
            d.line([px, by + 6, px, by + 11], fill=mix(K['artD'], K['bright'], rd))
        d.point((bx + 4, by + 5), mix(hx('#cf7c6e'), derm, 0.5)); d.point((bx + 9, by + 5), mix(hx('#cf7c6e'), derm, 0.5))

# ============================== avatar cameo (beats 2-7, top-right) ==============================
CAMEO_BOX = (199, 82, 267, 148)
CAMEO_CROP = (102, 91)

def cameo_expr(t):
    """B clock: dozy -> puzzled -> tense (hours later) -> worried + red cheeks (alarm) -> strained -> ah-ha -> relieved"""
    if t < 8.6: e = "dozy"
    elif t < 17.0: e = "puzzled"
    elif t < 21.5: e = "tense"
    elif t < 29.0: e = "worried"
    elif t < 30.4: e = "strained_red"
    elif t < 31.7: e = "ahha"
    else: e = "relieved"
    if e in ("puzzled", "relieved", "worried") and AV.idle_blink(t, 2.9, 0.14, 0.6): e += "_blink"
    return e

def cameo_alpha(t):
    if t < 5.5 or t >= 37.0: return 0.0
    return min(ease((t - 5.5) / 0.5), ease((37.0 - t) / 0.3))

def draw_cameo(im, t):
    a = cameo_alpha(t)
    if a <= 0: return
    e = cameo_expr(t)
    S = AV.avatar_sprite(TANK, e, 0.0, 0.0)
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
    if e.startswith("dozy"):                                              # a faint warm sun patch on the dozing face
        pa = np.array(pim).astype(float)
        g = np.clip(1 - np.hypot(gx, gy) / 60.0, 0, 1)[:, :, None] * 0.18
        pa = pa * (1 - g) + np.array(K['warm']) * g
        pim = Image.fromarray(pa.astype(np.uint8))
    base = im.crop((x0 - 1, y0 - 1, x1 + 1, y1 + 1))
    fr = base.copy(); fd = ImageDraw.Draw(fr); fd.rounded_rectangle([0, 0, w + 1, h + 1], 8, fill=P['ink'])
    fr.paste(pim, (1, 1), m)
    im.paste(Image.blend(base, fr, a), (x0 - 1, y0 - 1))

# ============================== shared helpers ==============================
def vcell(d, X, Y, r, c):
    """red cell (biconcave hint): dark rim + lighter centre when big enough"""
    if r < 1.3:
        d.rectangle([X - 1, Y - 1, X, Y], fill=c); return
    d.ellipse([X - r, Y - r * 0.75, X + r, Y + r * 0.75], fill=mix(c, P['ink'], 0.2))
    if r * 0.75 > 1.2: d.ellipse([X - r + 1, Y - r * 0.75 + 1, X + r - 1, Y + r * 0.75 - 1], fill=c)
    if r >= 2.4: d.point((X - 1, Y - 1), mix(c, (255, 255, 255), 0.35))

def blend_px(a, m, col, k):
    if k <= 0 or not m.any(): return
    a[m] = (a[m].astype(float) * (1 - k) + np.array(col, float) * k).astype(np.uint8)

def vor2(gx, gy, seed, jit=0.75):
    """cellular noise in cell units: (d1, d2-d1, seed ix, seed iy, offset x, offset y from the seed)"""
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

def seed_pt(ix, iy, seed, jit=0.75):
    return ix + 0.5 + jit * (float(hsh(ix, iy, seed)) - 0.5), iy + 0.5 + jit * (float(hsh(ix, iy, seed + 3.1)) - 0.5)

def tone_idx(v):
    return np.clip(np.floor(v * 4 + BAYF - 0.5), 0, 3).astype(np.int8)

def paint(a, m, rmp, v):
    if not m.any(): return
    v = np.broadcast_to(v, m.shape)
    a[m] = np.array(rmp[1:5], np.uint8)[tone_idx(v)[m]]

GRID_A = np.array(grid_bg())

# ============================== SKIN geometry (SKIN coords; brief sec. 2b) ==============================
PAP = 22.0; PAP0 = 5.0
def surf(X): return 170.0 + 0.6 * np.sin(np.asarray(X) * 0.31) + 0.4 * np.sin(np.asarray(X) * 0.83)
def yd(X):
    b = ((1 + np.cos(2 * np.pi * (np.asarray(X, float) - PAP0) / PAP)) / 2) ** 3
    return 214.0 - 11.0 * b
Y_CORN, Y_GRAN = 177.5, 185.0
def zz_break(X):
    u = (np.asarray(X) / 5.0) % 2.0
    return 384.0 + 2.2 * (np.abs(u - 1.0) * 2 - 1)
PAPS = [PAP0 + PAP * k for k in range(-1, 15)]
LOOP_TIP, LOOP_BASE = 207.5, 233.0
def plexus_y(X): return 233.0 + 1.5 * np.sin(np.asarray(X) / 17.0)
SPIN_SX, SPIN_SY, SPIN_SEED = 9.5, 7.2, 21.0

def spin_seeds(x0=-30, x1=300):
    out = []
    for ix in range(int(x0 // SPIN_SX) - 1, int(x1 // SPIN_SX) + 2):
        for iy in range(0, 3):
            px_, py_ = seed_pt(ix, iy, SPIN_SEED)
            X, Y = px_ * SPIN_SX, Y_GRAN + py_ * SPIN_SY
            if 186.5 < Y < float(yd(X)) - 10.5: out.append((ix, iy, X, Y))
    return out
SEEDS = spin_seeds()

def _pick(cands, n, gap):
    out = []
    for c in cands:
        if all(abs(c[2] - o[2]) > gap or abs(c[3] - o[3]) > 6 for o in out): out.append(c)
        if len(out) >= n: break
    return out
_cand = sorted(SEEDS, key=lambda s: -float(hsh(s[0], s[1], 77.0)))
SB_IN = _pick([s for s in _cand if 104 < s[2] < 166 and 189 < s[3] < 202], 4, 15)
SB_OUT = _pick([s for s in _cand if (40 < s[2] < 92 or 182 < s[2] < 232)], 3, 18)
SB_IN.sort(key=lambda s: s[2])
SB_T = [18.1, 18.5, 18.9, 19.3]
SB_CELLS = [(s[0], s[1], s[2], s[3], SB_T[i]) for i, s in enumerate([SB_IN[1], SB_IN[0], SB_IN[2], SB_IN[3]] if len(SB_IN) == 4 else SB_IN)] + \
           [(s[0], s[1], s[2], s[3], 18.4 + 0.4 * i) for i, s in enumerate(SB_OUT)]
MAIN = min(SEEDS, key=lambda s: (s[2] - 128) ** 2 + (s[3] - 194) ** 2)        # the beat-3 cell (not a sunburn cell)
if any(MAIN[:2] == c[:2] for c in SB_CELLS):
    MAIN = min([s for s in SEEDS if all(s[:2] != c[:2] for c in SB_CELLS)], key=lambda s: (s[2] - 128) ** 2 + (s[3] - 194) ** 2)
NUC_OFF = (0.0, -0.15)                                     # nucleus centre relative to the seed (world units)
MAIN_NUC = (MAIN[2] + NUC_OFF[0], MAIN[3] + NUC_OFF[1])

def sb_progress(t):
    return {(c[0], c[1]): ease((t - c[4]) / 1.2) for c in SB_CELLS}

MEL_ARMS = ((-9, -13), (-3, -19), (4, -18), (10, -11))
MEL_X = [PAP0 + PAP * k + PAP / 2 for k in (1, 5, 9)]     # melanocytes sit in the basal valleys
ALARM_SRC = sorted(SEEDS, key=lambda s: float(hsh(s[0], s[1], 5.5)))[:34]
_hot = min([s for s in SEEDS if 118 < s[2] < 150 and all(s[:2] != c[:2] for c in SB_CELLS)], key=lambda s: s[3])
ALARM_HOT = (_hot[2], _hot[3])                              # labelled emitter: sends a tight cluster of dots
ALARM_SRC = [s for s in ALARM_SRC if s[:2] != _hot[:2]] + [_hot] * 3

# ============================== SKIN renderer (per pixel, any zoom) ==============================
_SKC = {}
def skin_static(v, fresh=None):
    """static tissue for camera v: returns dict(base array, masks, spinous fields). fresh = list of x ranges where the
    old surface layer is replaced by a thin new one (beat 7: under the peeling flakes)."""
    key = (round(v.z, 4), round(v.c[0], 3), round(v.c[1], 3), tuple(fresh or ()))
    if key in _SKC: return _SKC[key]
    X, Y = v.WX, v.WY; z = v.z
    a = np.empty((LH, LW, 3), np.uint8); a[:] = P['bg']
    ys = surf(X); ydx = yd(X)
    corn = (Y >= ys) & (Y < Y_CORN)
    gran = (Y >= Y_CORN) & (Y < Y_GRAN)
    bas = (Y >= ydx - 8) & (Y < ydx)
    spin = (Y >= Y_GRAN) & (Y < ydx - 8)
    zb = zz_break(X)
    derm = (Y >= ydx) & (Y < zb - 1.1)
    gap = (Y >= zb - 1.1) & (Y < zb + 4.0)
    fat = Y >= zb + 4.0
    # ---- dermis: ground tone, papillary (fine loose collagen) vs reticular (woven bundles), fibroblasts, elastic
    u = np.clip((Y - ydx) / 170.0, 0, 1)
    pap = derm & (Y < ydx + 20)
    vD = 0.82 - 0.55 * u + 0.07 * np.sin(X * 0.21 + 2 * np.sin(Y * 0.07)) * np.sin(Y * 0.3) + 0.08 * pap
    paint(a, derm, DERM_R, vD)
    fine = pap & (np.abs(np.sin(X * 0.9 + 3 * np.sin(Y * 0.25) + Y * 0.4)) < 0.09)
    blend_px(a, fine, COLL_R[4], 0.45)
    ret = derm & ~pap
    blk = ((np.floor(X / 16) + np.floor(Y / 11)) % 2) == 0
    hb = np.abs(np.sin(Y * 0.62 + 1.4 * np.sin(X * 0.09) + 0.5 * np.sin(X * 0.7)))
    ob = np.abs(np.sin((X * 0.45 - Y * 0.35) * 0.9 + 2 * np.sin(Y * 0.08) + 0.5 * np.sin((X + Y) * 0.6)))
    bv = np.where(blk, hb, ob)
    bund = ret & (bv < 0.32)
    paint(a, bund, COLL_R, 0.25 + 0.75 * (0.32 - bv) / 0.32 - 0.25 * u)
    sh = ret & (bv >= 0.32) & (bv < 0.42) & np.where(blk, np.cos(Y * 0.62 + 1.4 * np.sin(X * 0.09)) > 0, True)
    blend_px(a, sh, DERM_R[0], 0.35)
    el = derm & (np.abs(np.sin(X * 0.21 + Y * 0.07 + 2 * np.sin(Y * 0.05))) < 0.025)
    a[el] = mix(DERM_R[0], DERM_R[1], 0.5)
    d1, gp, kx, ky, rx, ry = vor2(X / 8.0, Y / 6.0, 41.0)
    fb = derm & ((rx * 8 / 1.7) ** 2 + (ry * 6 / 0.65) ** 2 < 1) & (hsh(kx, ky, 4.0) > 0.45)
    blend_px(a, fb, hx('#8a3a44'), 0.6)
    # ---- break cue (dermis not to scale) + fat
    a[gap] = P['bg']
    a[(np.abs(Y - zb) < 0.45 + 0.4 / z) | (np.abs(Y - (zb + 3.0)) < 0.45 + 0.4 / z)] = hx('#e8b8a0')
    d1, gp, kx, ky, rx, ry = vor2(X / 9.0, Y / 8.0, 51.0)
    cid = hsh(kx, ky, 2.0)
    paint(a, fat, FAT_R, 0.45 + 0.35 * cid - 0.6 * np.clip(d1 - 0.5, 0, 1) - 0.25 * (rx + ry))
    a[fat & (gp < max(0.05, 0.7 / (8 * z)))] = hx('#7a6238')
    # ---- basal row (one row of tall columnar cells on the wavy boundary)
    hgt = ydx - Y
    gxb = X / 6.0 + 0.12 * np.sin(hgt * 0.7 + X * 0.1)
    ixb = np.floor(gxb); frb = gxb - ixb
    bwrx = (frb - 0.5) * 6.0; bwry = 4.0 - hgt
    vB = 0.62 - 0.55 * (bwrx / 3.0 + bwry / 4.0) * 0.5 + 0.12 * (hsh(ixb, 7.0, 11.0) - 0.5)
    paint(a, bas, BAS_R, vB)
    thb = max(0.035, 0.8 / (6 * z))
    a[bas & (np.abs(frb - 0.5) > 0.5 - thb)] = BAS_R[0]
    bnuc = bas & ((bwrx / 1.7) ** 2 + ((bwry + 0.3) / 2.5) ** 2 < 1)
    paint(a, bnuc, NUC_R, 0.45 - 0.4 * (bwrx / 1.7 + (bwry + 0.3) / 2.5) * 0.5)
    gq1, _, gqx, gqy, _, _ = vor2(X / 0.9, Y / 0.9, 81.0)
    gran_dot = (gq1 < (0.3 if z >= 2 else 0.45)) & (hsh(gqx, gqy, 1.0) > 0.35)
    bcap = bas & ~bnuc & ((bwrx / 2.4) ** 2 + ((bwry + 1.6) / 2.2) ** 2 < 1) & (bwry < -1.4) & gran_dot
    blend_px(a, bcap, K['cap'], 0.8)
    # ---- spinous layer: polygon cells, domed shading lit from the top-left, spines (desmosomes) on the borders
    gx, gy = X / SPIN_SX, (Y - Y_GRAN) / SPIN_SY
    d1, gp, kx, ky, rx, ry = vor2(gx, gy, SPIN_SEED)
    wrx, wry = rx * SPIN_SX, ry * SPIN_SY
    vS = 0.66 - 0.32 * (wrx / 4.75 + wry / 3.6) - 0.22 * np.clip(d1 - 0.36, 0, 1) / 0.2 + 0.08 * (hsh(kx, ky, 9.0) - 0.5)
    paint(a, spin, SPIN_R, vS)
    ths = max(0.022, 0.75 / (SPIN_SX * z))
    sedge = spin & (gp < ths)
    a[sedge] = SPIN_R[0]
    if z >= 2.5:                                            # spines: light bridges crossing the cell borders
        sp = sedge & (np.sin((X + Y) * 4.2) > 0.55)
        a[sp] = hx('#f6d4c6')
    nucm = ((wrx - NUC_OFF[0]) / 2.0) ** 2 + ((wry - NUC_OFF[1]) / 1.55) ** 2
    snuc = spin & (nucm < 1)
    paint(a, snuc, NUC_R, 0.62 - 0.55 * ((wrx - NUC_OFF[0]) / 2.0 + (wry - NUC_OFF[1]) / 1.55) * 0.5 + 0.18 * (nucm < 0.5))
    a[snuc & (nucm > 0.82) & (wrx + wry > 0.4)] = NUC_R[0]
    if z >= 3.0:
        c1, _, ckx, cky, _, _ = vor2(X / 0.6, Y / 0.6, 91.0)
        chrom = snuc & (c1 < 0.3) & (hsh(ckx, cky, 6.0) > 0.45)
        a[chrom] = NUC_R[1]
        nl = snuc & (np.hypot(wrx - 0.5, wry - 0.2) < 0.35)
        a[nl] = NUC_R[0]
    capm = ((wrx + 0.35) / 2.6) ** 2 + ((wry + 0.5) / 2.15) ** 2
    scap = spin & ~snuc & (capm < 1) & (wrx + 0.8 * wry < -0.9) & gran_dot
    blend_px(a, scap, K['cap'], 0.75)
    if z >= 7.0:                                            # close-up: keratin filament bundles + mitochondria
        fil = spin & ~snuc & (np.abs(np.sin(wrx * 3.2 + 2.2 * np.sin(wry * 1.4) + wry * 0.8)) < 0.06) & (d1 < 0.46)
        blend_px(a, fil, hx('#fbe0d4'), 0.5)
        m1, mg, mkx, mky, mrx, mry = vor2(X / 1.6, Y / 1.2, 61.0)
        mito = spin & ~snuc & ~scap & ((mrx * 1.6 / 0.55) ** 2 + (mry * 1.2 / 0.26) ** 2 < 1) & (hsh(mkx, mky, 3.0) > 0.72) & (d1 < 0.42)
        a[mito] = hx('#d98a7a'); a[mito & ((mrx * 1.6 / 0.55) ** 2 + (mry * 1.2 / 0.26) ** 2 < 0.35)] = hx('#e8a090')
    # ---- granular layer: 2 rows of flat cells, flat nuclei, keratohyalin granules
    g1, ggp, gkx, gky, grx, gry = vor2(X / 14.0, (Y - Y_CORN) / 3.75, 31.0, jit=0.6)
    gwrx, gwry = grx * 14.0, gry * 3.75
    paint(a, gran, GRAN_R, 0.62 - 0.3 * (gwrx / 7 + gwry / 1.9) + 0.1 * (hsh(gkx, gky, 9.0) - 0.5))
    a[gran & (ggp < max(0.03, 0.75 / (5 * z)))] = GRAN_R[0]
    gnuc = gran & ((gwrx / 2.5) ** 2 + (gwry / 0.95) ** 2 < 1)
    a[gnuc] = hx('#6a4a6e'); a[gnuc & (gwry < -0.3)] = hx('#86638a')
    kh = gran & ~gnuc & (hsh(np.floor(X * 1.7), np.floor(Y * 1.7), 7.0) > 0.86)
    a[kh] = hx('#8a4a52')
    # ---- stratum corneum: flat dead scales stacked like bricks, no nuclei (or a thin fresh layer under a flake)
    rr_ = (Y - ys) / 1.85; row = np.floor(rr_); fr_ = rr_ - row
    bx = (X + 7.3 * row + 4 * hsh(row, 2.0, 3.0)) / 15.0; bi = np.floor(bx); fb_ = bx - bi
    vC = 0.72 - 0.12 * row + 0.2 * (hsh(bi, row, 1.0) - 0.5) - 0.25 * (fr_ - 0.5)
    paint(a, corn, CORN_R, vC)
    a[corn & ((fr_ < max(0.12, 0.5 / (1.85 * z))) | (fb_ < max(0.02, 0.6 / (15 * z))))] = CORN_R[0]
    if fresh:
        fm = np.zeros_like(corn)
        for x0, x1 in fresh: fm |= (X >= x0) & (X < x1)
        fm &= corn
        sky = fm & (Y < ys + 3.0)                                 # the lifted top scales leave open sky ...
        a[sky] = P['bg']
        nl = fm & (Y >= ys + 3.0) & (Y < ys + 3.0 + 0.6 / z + 0.3)
        a[nl] = hx('#fff0e6')                                     # ... over the fresh, still-attached rows
    im = Image.fromarray(a)
    if z < 7: _skin_extras(im, v, derm)
    a = np.array(im)
    S = dict(base=a, X=X, Y=Y, derm=derm, epi=corn | gran | spin | bas, spin=spin, gran=gran, bas=bas, corn=corn,
             kx=kx, ky=ky, wrx=wrx, wry=wry, d1=d1, gp=gp, ys=ys, ydx=ydx)
    if len(_SKC) > 3: _SKC.clear()
    _SKC[key] = S
    return S

def _tube_pts(v, pts, step=0.6):
    return [v.T(q) for q in densify(pts, step)]

def _skin_extras(im, v, derm):
    """static neighbours: hair follicles + oil gland + arrector muscle, coiled sweat duct, nerve with free endings,
    melanocytes (body + dendrites), upper vascular plexus, deep artery/vein pair with feeders"""
    d = ImageDraw.Draw(im); z = v.z; T = v.T
    W_ = lambda w: max(1, int(round(w * z)))
    # deep vessel pair + feeders (dark red / red, never blue) -- cells flow in skin_dynamic
    for x0 in (58.0, 162.0, 252.0):
        pts = _tube_pts(v, [(x0, 236), (x0 + 4, 290), (x0 - 2, 338)])
        d.line(pts, fill=K['vein'], width=W_(2.2), joint="curve"); d.line(pts, fill=K['artD'], width=W_(1.2), joint="curve")
    for yy, rad, cw, cl in ((338.0, 2.4, hx('#6a1420'), K['art']), (346.5, 3.4, hx('#3a0a12'), K['vein'])):
        pts = [T((x, yy + 1.2 * math.sin(x / 23.0))) for x in np.arange(-40, 320, 2.0)]
        d.line(pts, fill=cw, width=W_(2 * rad + 0.8)); d.line(pts, fill=cl, width=W_(2 * rad - 0.4))
        if z >= 1.0: d.line([(x, y - rad * z * 0.45) for x, y in pts], fill=mix(cl, (255, 255, 255), 0.25), width=1)
    # upper plexus
    pts = [T((x, float(plexus_y(x)))) for x in np.arange(-40, 320, 1.5)]
    d.line(pts, fill=K['vein'], width=W_(3.4)); d.line(pts, fill=K['artD'], width=W_(2.2))
    # nerve trunk + free endings rising to the basal row (forks)
    pts = [T((x, 300 + 4 * math.sin(x / 31.0))) for x in np.arange(-40, 320, 1.5)]
    d.line(pts, fill=K['nerveD'], width=W_(3.4)); d.line(pts, fill=K['nerve'], width=W_(2.2))
    if z >= 1.0:
        for x, y in pts[::3]: d.point((x, y), K['nerveD'])
    for xn in (96.0, 141.0, 207.0, 251.0):
        ytop = float(yd(xn)) - 2.5
        path = [(xn, 300 + 4 * math.sin(xn / 31.0)), (xn + 5, 270), (xn - 2, 240), (xn + 1, ytop + 6)]
        pp = _tube_pts(v, smooth_path(path, 6).pts)
        d.line(pp, fill=K['nerve'], width=W_(0.8), joint="curve")
        for dx_ in (-2.4, 2.4):
            d.line([T((xn + 1, ytop + 6)), T((xn + 1 + dx_ * 0.5, ytop + 3)), T((xn + 1 + dx_, ytop))], fill=K['nerve'], width=W_(0.6))
            X_, Y_ = T((xn + 1 + dx_, ytop)); r = max(0.6, 0.5 * z)
            d.ellipse([X_ - r, Y_ - r, X_ + r, Y_ + r], fill=hx('#fff4c8'))
    # sweat duct: pore at the surface, corkscrew through the epidermis, wavy duct, coiled gland deep in the dermis
    xs0 = 186.0
    ep = [(xs0 + 2.2 * math.sin(k * 1.05), 170.5 + k * 1.5) for k in range(30)]
    dm = [(xs0 + 1.5 * math.sin(yy / 9.0) - (yy - 215) * 0.04, yy) for yy in np.arange(215, 352, 2.0)]
    coil = [(173 + 8 * math.cos(a_) + 2.5 * math.cos(a_ * 3.1), 362 + 6 * math.sin(a_) + 2 * math.sin(a_ * 2.3)) for a_ in np.arange(0, 6 * math.pi, 0.25)]
    for seg in (ep, dm, coil):
        pp = _tube_pts(v, seg)
        d.line(pp, fill=K['ductD'], width=W_(3.0), joint="curve"); d.line(pp, fill=K['duct'], width=W_(2.0), joint="curve")
        if z >= 2.0: d.line(pp, fill=hx('#fff0c8'), width=1)
    X_, Y_ = T((xs0, 170.2)); d.rectangle([X_ - z, Y_ - 0.5, X_ + z, Y_ + max(1, z)], fill=hx('#5a3a30'))
    # hair follicles (slanted), hair shaft out through the surface, oil gland lobes, arrector pili muscle
    for (sx, sy), (bx, by), gl_side in (((66.0, 170.0), (50.0, 292.0), 1), ((240.0, 170.0), (226.0, 290.0), 1)):
        dx_, dy_ = bx - sx, by - sy; L = math.hypot(dx_, dy_); ux, uy = dx_ / L, dy_ / L
        sheath = _tube_pts(v, [(sx, sy - 1), (bx, by)])
        d.line(sheath, fill=hx('#b89078'), width=W_(13.0)); d.line(sheath, fill=hx('#e8cbb2'), width=W_(11.5))
        d.line(sheath, fill=K['foll'], width=W_(8.5)); d.line(sheath, fill=hx('#e0b89c'), width=W_(5.0))
        X_, Y_ = T((bx, by)); r = 8.0 * z
        d.ellipse([X_ - r, Y_ - r * 0.85, X_ + r, Y_ + r * 0.85], fill=hx('#d8b090'), outline=hx('#a8806a'))
        d.ellipse([X_ - r * 0.45, Y_ - r * 0.1, X_ + r * 0.45, Y_ + r * 0.75], fill=hx('#c0605a'))     # dermal papilla
        shaft = _tube_pts(v, [(sx - ux * 17, sy - uy * 17), (bx - ux * 4, by - uy * 4)])
        d.line(shaft, fill=hx('#3a2418'), width=W_(3.2)); d.line(shaft, fill=K['hair'], width=W_(2.2))
        if z >= 1.0: d.line([(x - 0.4 * z, y) for x, y in shaft], fill=hx('#9a7454'), width=1)
        gx_, gy_ = sx + ux * 62 + 11 * gl_side, sy + uy * 62
        for ox, oy, rr in ((0, 0, 4.6), (4.5, 3.5, 4.0), (-1, 6.5, 4.2), (5, -3.5, 3.4)):
            X_, Y_ = T((gx_ + ox, gy_ + oy)); r = rr * z
            d.ellipse([X_ - r, Y_ - r, X_ + r, Y_ + r], fill=hx('#c8a058'), outline=hx('#9a7a3a'))
            d.ellipse([X_ - r * 0.8, Y_ - r * 0.8, X_ + r * 0.6, Y_ + r * 0.6], fill=K['duct'])
            if z >= 1.2:
                for j in range(5):
                    ang = j * 1.3 + ox
                    d.point((X_ + math.cos(ang) * r * 0.45, Y_ + math.sin(ang) * r * 0.45), hx('#a8803a'))
        ap = _tube_pts(v, [(sx + ux * 92 + 5, sy + uy * 92), (sx + ux * 92 + 24, 226)])
        d.line(ap, fill=hx('#8a3a40'), width=W_(3.0)); d.line(ap, fill=hx('#b05a5a'), width=W_(2.0))
    # melanocytes in the basal valleys: body + 4 dendrites reaching up between keratinocytes
    wo = max(2, min(4, int(round(1.1 * z)))); wi = max(1, wo - 2)
    for xm in MEL_X:
        ym = float(yd(xm)) - 2.5
        for ex_, ey_ in MEL_ARMS:
            pts = smooth_path([(xm, ym), (xm + ex_ * 0.45, ym + ey_ * 0.5 - 1), (xm + ex_, ym + ey_)], 5).pts
            pp = _tube_pts(v, pts, 0.4)
            d.line(pp, fill=hx('#6a4a32'), width=wo, joint="curve"); d.line(pp, fill=K['melArm'], width=wi, joint="curve")
            for fx, fy in ((-2.2, -2.6), (2.0, -2.4)):                   # small fork at each tip
                q = [T((xm + ex_, ym + ey_)), T((xm + ex_ + fx, ym + ey_ + fy))]
                d.line(q, fill=K['melArm'], width=wi)
        X_, Y_ = T((xm, ym)); rx_, ry_ = 3.2 * z, 1.9 * z
        d.ellipse([X_ - rx_, Y_ - ry_, X_ + rx_, Y_ + ry_], fill=K['mel'], outline=hx('#5a3a24'))
        d.ellipse([X_ - rx_ * 0.7, Y_ - ry_ * 0.7, X_ + rx_ * 0.2, Y_ + ry_ * 0.1], fill=hx('#a8845c'))
        d.ellipse([X_ - rx_ * 0.1, Y_ - ry_ * 0.35, X_ + rx_ * 0.55, Y_ + ry_ * 0.45], fill=hx('#9a7a7a'))

def loop_path(xp, w):
    s = 0.9 + 0.55 * w
    top = LOOP_TIP + s
    pts = [(xp - s, LOOP_BASE)] + [(xp - s, yy) for yy in np.arange(LOOP_BASE - 2, top, -2.0)]
    pts += [(xp - s * math.cos(a_), top - s * math.sin(a_)) for a_ in np.linspace(0, math.pi, 9)]
    pts += [(xp + s, yy) for yy in np.arange(top, LOOP_BASE + 0.1, 2.0)]
    return Path(densify(pts, 0.5))

def skin_dynamic(S, v, st):
    """per-frame layers on the static tissue: sunburn cells, red wash, capillary loops widening with red cells, deep
    vessel cells, white cells, alarm signals, melanosomes, UV rays, warm sky"""
    t, z = st['t'], v.z
    a = S['base'].copy()
    X, Y = S['X'], S['Y']
    # sunburn cells: the cell's own polygon shrinks in place (~62 %), glassy bright pink with a top-left sheen,
    # small dark dense nucleus pushed off-centre, a gap opens around it; neighbours keep their size
    sbp = st.get('sb') or {}
    fade_sb = st.get('sb_fade', 0.0)
    if sbp:
        key = S['kx'] * 1000 + S['ky']
        for (ix, iy), p in sbp.items():
            if p <= 0: continue
            m = S['spin'] & (key == ix * 1000 + iy)
            if not m.any(): continue
            wrx, wry, gpm = S['wrx'][m], S['wry'][m], S['gp'][m]
            inset = 0.3 * p
            inside = gpm > inset
            ring = inside & (gpm < inset + max(0.04, 0.7 / (SPIN_SX * z)))
            vv = 0.62 - 0.3 * (wrx / 4.0 + wry / 3.0) + 0.25 * np.clip(gpm - inset, 0, 0.4)
            idx = np.clip(np.floor(vv * 4 + BAYF[m] - 0.5), 0, 3).astype(int)
            sbc = np.array(SB_R[1:5], float)[idx]
            sheen = inside & (np.abs(wrx + wry + 2.2) < 0.45) & (gpm > inset + 0.08)
            sbc[sheen] = np.array(SB_R[4], float)
            cur = a[m].astype(float)
            col = cur * (1 - p) + sbc * p
            gapc = np.array(mix(SPIN_R[0], hx('#6a3a42'), 0.7), float)
            col[~inside] = cur[~inside] * (1 - p) + gapc * p
            col[ring] = cur[ring] * (1 - p) + np.array(SB_R[0], float) * p
            sc_ = 1 - 0.4 * p                                            # dense, lumpy, off-centre (two lobes)
            nd = np.minimum(np.hypot(wrx + 0.9, wry + 0.5) / (1.15 * sc_ + 0.5 * (1 - p)),
                            np.hypot(wrx - 0.1, wry + 1.0) / (0.85 * sc_ + 0.5 * (1 - p)))
            nm = inside & (nd < 1)
            nc = np.where((nd > 0.7)[:, None], np.array(K['sbNR'], float), np.array(K['sbN'], float))
            col[nm] = cur[nm] * (1 - p) + nc[nm] * p
            if fade_sb > 0: col = col * (1 - fade_sb) + cur * fade_sb
            a[m] = np.clip(col, 0, 255).astype(np.uint8)
    # red wash: dermis warms toward red, a faint tint over the basal row; epidermis keeps its pink
    red = st.get('red', 0.0)
    if red > 0:
        blend_px(a, S['derm'], K['redwash'], 0.55 * red)
        blend_px(a, S['derm'] & (S['Y'] < S['ydx'] + 24), hx('#ff4a40'), 0.18 * red)
        blend_px(a, S['bas'] & (BAYF < 0.5), K['redwash'], 0.25 * red)
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    w = 0.9 + 2.1 * st.get('widen', 0.0)
    flow = st.get('flow', 0.0)
    rcell = max(1.0, 0.95 * z)
    # capillary loops (dermal papillae only; clipped to the dermis)
    lay = im.copy(); dl = ImageDraw.Draw(lay)
    cA = mix(hx('#b83040'), hx('#ff6a5a'), st.get('widen', 0.0)); cD = mix(hx('#8a2232'), hx('#ff4a48'), 0.8 * st.get('widen', 0.0))
    X0 = v.c[0] - (LW / 2) / z - 8; X1 = v.c[0] + (LW / 2) / z + 8
    for i, xp in enumerate(PAPS):
        if not (X0 < xp < X1): continue
        P_ = loop_path(xp, w)
        pts = [v.T(q) for q in P_.pts]
        n = len(pts); hlf = n // 2
        dl.line(pts, fill=K['vein'], width=max(1, int(round((w + 0.9) * z))), joint="curve")
        dl.line(pts[:hlf + 1], fill=cA, width=max(1, int(round(w * z))), joint="curve")
        dl.line(pts[hlf:], fill=cD, width=max(1, int(round(w * z))), joint="curve")
        if w * z >= 3: dl.line([(x - 0.3 * w * z, y) for x, y in pts[:hlf - 4]], fill=mix(cA, (255, 255, 255), 0.25), width=1)
        nc = int(round(1 + 10 * flow))
        sp = 12 + 30 * flow
        for k in range(nc):
            s_ = (k * P_.L / nc + t * sp + i * 5.3) % P_.L
            Xc, Yc = v.T(P_.at(s_))
            vcell(dl, Xc, Yc, rcell, mix(K['bright'], hx('#8a2030'), s_ / P_.L))
    la = np.array(lay); base_a = np.array(im)
    mm = S['derm'] & (la != base_a).any(2)
    base_a[mm] = la[mm]
    im = Image.fromarray(base_a); d = ImageDraw.Draw(im)
    # cells in the plexus + deep pair
    for yfun, sp, c0, c1, r_ in ((lambda x: float(plexus_y(x)), 14 + 14 * flow, K['artD'], K['bright'], rcell),
                                 (lambda x: 338.0 + 1.2 * math.sin(x / 23.0), 26.0, K['art'], K['bright'], rcell * 1.2),
                                 (lambda x: 346.5 + 1.2 * math.sin(x / 23.0), -12.0, hx('#5a1420'), hx('#a02838'), rcell * 1.3)):
        for k in range(46):
            x = (k * 8.3 + t * sp) % 380 - 40
            if not (X0 < x < X1): continue
            Xc, Yc = v.T((x, yfun(x) + 0.5 * math.sin(k * 1.7)))
            vcell(d, Xc, Yc, r_, mix(c0, c1, 0.5 + 0.5 * math.sin(k * 1.3)))
    # white cells (no caption): squeeze out of loops and creep up, stay in the dermis
    wb = st.get('wbc', 0.0)
    if wb > 0:
        for j, xp in enumerate(PAPS[3:10:2]):
            tj = st.get('wbc_t0', 24.6) + 0.6 * j
            u = (t - tj) / 3.0
            if u < 0: continue
            u = min(1.0, u)
            x = xp + 3.4 + 1.5 * u; y = 226 - 7 * ease(u)
            Xc, Yc = v.T((x, y)); r = 2.6 * z * (0.6 + 0.4 * ease(u * 3))
            c = mix(P['bg'], K['wbc'], wb)
            d.ellipse([Xc - r, Yc - r * 0.9, Xc + r, Yc + r * 0.9], fill=c, outline=mix(P['bg'], hx('#b8a8a0'), wb))
            for ox, oy in ((-0.35, -0.1), (0.1, 0.25), (0.35, -0.15)):
                rr = max(0.6, r * 0.28)
                d.ellipse([Xc + ox * r - rr, Yc + oy * r - rr, Xc + ox * r + rr, Yc + oy * r + rr], fill=mix(P['bg'], K['wbcN'], wb))
    # melanosomes travelling up the melanocyte arms
    for xm in MEL_X:
        ym = float(yd(xm)) - 2.5
        for j, (ex_, ey_) in enumerate(MEL_ARMS):
            u = ((t * 0.35 + j * 0.27 + xm * 0.01) % 1.0)
            Xc, Yc = v.T((xm + ex_ * u, ym + ey_ * u))
            r = max(0.5, 0.45 * z)
            d.ellipse([Xc - r, Yc - r, Xc + r, Yc + r], fill=K['melano'])
    # alarm signals: yellow dots from many hurt cells, drifting DOWN to the capillary walls (flash + fade)
    al = st.get('alarm', 0.0)
    if al > 0:
        arr = np.array(im)
        t0a = st.get('alarm_t0', 21.1)
        for k, (ix, iy, Xs, Ys) in enumerate(ALARM_SRC):
            xp = min(PAPS, key=lambda q: abs(q - Xs)); side = -1 if Xs < xp else 1
            for n in range(4):
                te = t0a + ((k * 0.37) % 1.6) + 1.6 * (math.floor((t - t0a - (k * 0.37) % 1.6) / 1.6) - n)
                u = (t - te) / 3.4
                if u < 0 or u > 1.12 or te < t0a - 0.01: continue
                ue = min(1.0, u)
                x = lerp(Xs, xp + side * (1.6 + 0.36 * w + 0.8), ease(ue)) + 1.4 * math.sin(ue * 7 + k)
                y = lerp(Ys, 217.0 + 2.5 * ((k + n) % 3), ue ** 0.85)
                Xc, Yc = v.T((x, y))
                kk = al * (1.0 if u < 1 else max(0.0, 1 - (u - 1) / 0.12))
                if u > 0.94:
                    rr = (u - 0.94) * 60 * z * 0.25 + 1.5
                    ring = np.abs(np.hypot(XX - Xc, YY - Yc) - rr) < 0.8
                    arr[ring] = (arr[ring] * (1 - 0.6 * kk) + np.array(K['ring']) * 0.6 * kk).astype(np.uint8)
                rg = max(2.0, 1.1 * z)
                gm = np.hypot(XX - Xc, YY - Yc) < rg + 1.2
                arr[gm] = (arr[gm] * (1 - 0.35 * kk) + np.array(K['alarm']) * 0.35 * kk).astype(np.uint8)
                cm = np.hypot(XX - Xc, YY - Yc) < rg * 0.7
                arr[cm] = (arr[cm] * (1 - kk) + np.array(hx('#fff4b0')) * kk).astype(np.uint8)
        im = Image.fromarray(arr); d = ImageDraw.Draw(im)
    # warm light in the sky (decoration only, never inside the skin)
    if st.get('warm', 0.0) > 0:
        arr = np.array(im)
        sky = Y < S['ys'] - 0.5
        g = np.clip(1 - np.hypot(XX - 10, YY - 60) / 260.0, 0, 1) * 0.16 * st['warm']
        arr[sky] = (arr[sky] * (1 - g[sky, None]) + np.array(K['warm']) * g[sky, None]).astype(np.uint8)
        im = Image.fromarray(arr)
    if st.get('uv', 0.0) > 0: uv_rays(im, v, st)
    return im

UVB = [(52.0, 174.5), (82.0, 180.0), (108.0, 176.0), (136.0, 193.0), (160.0, 209.0), (122.0, 186.0)]
UVA = [(94.0, 300.0), (150.0, 292.0)]
UV_DIR = (0.26, 0.966)
def uv_rays(im, v, st):
    """invisible-light rays as a violet bundle from the top-left: UVB stops in the epidermis (nothing violet below 215),
    UVA fainter and thinner into the upper dermis; photon dots slide along and flash where absorbed"""
    t, z = st['t'], v.z; k = st['uv']; t0 = st.get('uv_t0', 6.9)
    a = np.array(im).astype(float)
    lay = Image.new("L", (LW, LH)); dl = ImageDraw.Draw(lay)
    core = Image.new("L", (LW, LH)); dc = ImageDraw.Draw(core)
    spd = 60.0 / z
    top = v.c[1] - (LH / 2) / z
    for j, (xe, ye) in enumerate(UVB + UVA):
        isA = j >= len(UVB)
        L = (ye - top) / UV_DIR[1] + 4
        grown = min(L, max(0.0, (t - t0 - 0.12 * j) * spd * 5.0))
        if grown <= 0: continue
        s0 = (xe - UV_DIR[0] * L, ye - UV_DIR[1] * L)
        e = (s0[0] + UV_DIR[0] * grown, s0[1] + UV_DIR[1] * grown)
        if isA:
            n = 12
            for q in range(n):
                f0, f1 = q / n, (q + 1) / n
                if f0 * L > grown: break
                p0 = (s0[0] + UV_DIR[0] * L * f0, s0[1] + UV_DIR[1] * L * f0)
                p1 = (s0[0] + UV_DIR[0] * min(grown, L * f1), s0[1] + UV_DIR[1] * min(grown, L * f1))
                fade = 1.0 if p0[1] < 215 else max(0.0, 1 - (p0[1] - 215) / (ye - 215))
                dl.line([v.T(p0), v.T(p1)], fill=int(110 * fade), width=2)
        else:
            dl.line([v.T(s0), v.T(e)], fill=120, width=5)
            dl.line([v.T(s0), v.T(e)], fill=170, width=3)
            dc.line([v.T(s0), v.T(e)], fill=200, width=1)
    m1 = np.array(lay) / 255.0 * k; m2 = np.array(core) / 255.0 * k
    a = a * (1 - m1[:, :, None]) + np.array(K['uvb']) * m1[:, :, None]
    a = a * (1 - m2[:, :, None]) + np.array(K['photon']) * m2[:, :, None]
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    d = ImageDraw.Draw(im)
    for j, (xe, ye) in enumerate(UVB + UVA):
        isA = j >= len(UVB)
        L = (ye - top) / UV_DIR[1] + 4
        s0 = (xe - UV_DIR[0] * L, ye - UV_DIR[1] * L)
        for q in range(3):
            ts = t0 + 0.6 + 0.12 * j + q * 0.55
            if t < ts: continue
            s = ((t - ts) * spd) % (L + 40 / z)
            if s > L + 10 / z: continue
            if s <= L:
                X_, Y_ = v.T((s0[0] + UV_DIR[0] * s, s0[1] + UV_DIR[1] * s))
                c = mix(P['bg'], K['photon'] if not isA else K['uva'], k)
                d.rectangle([X_ - 1, Y_ - 1, X_ + (1 if not isA else 0), Y_ + (1 if not isA else 0)], fill=c)
            elif not isA:
                X_, Y_ = v.T((xe, ye)); r = 1 + (s - L) * z * 0.3
                d.ellipse([X_ - r, Y_ - r, X_ + r, Y_ + r], outline=mix(P['bg'], hx('#e8dcff'), k))

def skin_frame(v, st, fresh=None):
    S = skin_static(v, fresh)
    return skin_dynamic(S, v, st), S

def skin_compose(im, dimf=1.0):
    a = np.array(fade_top(im))
    if dimf < 1:
        m = (a != np.array(P['bg'], np.uint8)).any(2)
        dimm(a, m, dimf)
    return compose(Image.fromarray(a), GRID_A, grid=True)

def st_skin(t, **kw):
    s = dict(t=t, red=0.0, widen=0.0, flow=0.0, sb=None, alarm=0.0, uv=0.0, warm=0.0, wbc=0.0)
    s.update(kw); return s

# ============================== FOREARM (scene-local, avatar world coords; x-ray + dressed/rolled sleeve) ==============================
def _bone_field(HX, HY, p0, p1, w, rb, rh):
    (x0, y0), (x1, y1) = p0, p1
    dx_, dy_ = x1 - x0, y1 - y0; L = math.hypot(dx_, dy_)
    ux, uy = dx_ / L, dy_ / L
    s = (HX - x0) * ux + (HY - y0) * uy
    u = np.clip(s / L, 0, 1)
    n = (HX - x0) * uy - (HY - y0) * ux
    d = np.hypot(HX - (x0 + u * dx_), HY - (y0 + u * dy_))
    r = w / 2 + (rb - w / 2) * np.exp(-((u * L) / (rb * 1.3)) ** 2) + (rh - w / 2) * np.exp(-(((1 - u) * L) / (rh * 1.3)) ** 2)
    return d < r, d, r, n, s, L, u

FA_BONES = [((199.0, 196.0), (206.0, 257.0), 3.0, 2.4, 2.6),      # humerus
            ((204.0, 266.0), (204.0, 313.0), 1.4, 0.9, 1.9),      # radius: thin at the elbow, broad at the wrist
            ((208.2, 264.5), (208.2, 312.0), 1.5, 2.0, 1.1)]      # ulna: broad at the elbow, thin at the wrist
SLICE_Y = 284.0

def forearm_xray(v, t, slice_a=0.0):
    """x-ray forearm: ghost skin with a pink skin rim, dim muscle bellies, shaded humerus/radius/ulna, red vessels
    with flowing cells, glowing slice line (where the camera cuts the skin)"""
    WX, WY = v.WX, v.WY; z = v.z
    a = np.empty((LH, LW, 3), np.uint8); a[:] = P['bg']
    tor = v.poly(AV.torso_poly(0.0))
    arm = v.poly(AV.ARM_R) | v.poly(AV.HAND_R)
    tor &= ~arm
    dT = distance_transform_edt(tor) / z
    shade4(a, tor, ramp('#6e82a7', '#121a28', '#151e2e', '#182234', '#1c283c'), 0.3 + 0.4 * np.clip(dT / 12, 0, 1), outline=False)
    a[tor & ~erode(tor)] = mix(BODY_LINE, P['bg'], 0.35)
    for k in range(5):                                                 # lower ribs, dim bone colour
        yy = 214 + k * 11
        rm = tor & (np.abs(WY - (yy + 0.004 * (WX - 135) ** 2 * 0.6)) < 1.0)
        blend_px(a, rm, BONE_R[1], 0.3)
    dE = distance_transform_edt(arm) / z
    shade4(a, arm, ramp('#6e82a7', '#141c2c', '#182236', '#1c283e', '#223048'), 0.3 + 0.55 * np.clip(dE / 6, 0, 1), outline=False)
    for cx, cy, rx, ry in ((203.2, 287.0, 3.6, 21.0), (209.6, 289.0, 2.9, 19.0), (205.5, 228.0, 4.5, 24.0)):
        mm = v.ell(cx, cy, rx, ry) & arm
        shade4(a, mm, ramp('#000000', '#3a2228', '#462a30', '#523238', '#5e3a40'), 0.5 - 0.3 * (WX - cx) / rx, outline=False)
        a[mm & (np.abs(np.sin(WX * 2.2 + WY * 0.15)) < 0.12)] = hx('#2e1a20')
    skin = arm & (dE < 1.25)
    a[skin] = hx('#d08a7e'); a[skin & (dE < 0.55)] = hx('#f2b3a2'); a[skin & (dE > 0.95) & (BAYF < 0.5)] = hx('#a8605a')
    a[arm & ~erode(arm)] = hx('#f8d0c0')
    for p0, p1, w, rb, rh in FA_BONES:
        m, d, r, n, s, L, u = _bone_field(WX, WY, p0, p1, w, rb, rh)
        m &= arm
        if not m.any(): continue
        rel = d / np.maximum(r, 0.3)
        vv = 0.62 - 0.38 * n / np.maximum(r, 0.3) + 0.2 * (rel > 0.7)
        mid = (u > 0.2) & (u < 0.8) & (rel < 0.4)
        shade4(a, m, BONE_R, vv - 0.3 * mid, outline=False)
        a[m & ~erode(m)] = BONE_R[0]
    for cx, cy, rx, ry in ((206.0, 261.5, 3.2, 2.4), (198.5, 194.5, 4.0, 4.0), (209.2, 311.5, 1.2, 1.0)):
        m = v.ell(cx, cy, rx, ry) & arm
        shade4(a, m, BONE_R, 0.65 - 0.3 * (WX - cx) / rx - 0.15 * (WY - cy) / ry, outline=True)
    gap = arm & (np.abs(WX - 206.1) < 0.35) & (WY > 268) & (WY < 309) & (BAYF < 0.5)
    a[gap] = hx('#7a6e56')
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for xv, col, sp in ((201.6, hx('#a02a38'), 22.0), (211.6, hx('#5a1622'), -12.0)):
        pts = [v.T((xv + 0.3 * math.sin(y / 9.0), y)) for y in np.arange(250, 322, 1.0)]
        d.line(pts, fill=hx('#3a0a12'), width=max(1, int(round(1.3 * z)))); d.line(pts, fill=col, width=max(1, int(round(0.8 * z))))
        for k in range(14):
            y = 250 + (k * 5.1 + t * sp) % 72
            X_, Y_ = v.T((xv + 0.3 * math.sin(y / 9.0), y)); vcell(d, X_, Y_, max(1.0, 0.45 * z), cell_col(0.7 + 0.3 * math.sin(k)))
    a = np.array(im); a0 = a.copy()
    a[~arm & (a != a0).any(2)] = a0[~arm & (a != a0).any(2)]
    if slice_a > 0:
        Y0 = v.T((0, SLICE_Y))[1]
        for dy, k in ((-2, 0.15), (-1, 0.35), (0, 1.0), (1, 0.35), (2, 0.15)):
            y = int(round(Y0 + dy))
            if 0 <= y < LH:
                row = arm[y]
                sh_ = 0.5 + 0.5 * np.sin((XX[y] - t * 90) * 0.12)
                kk = (k * slice_a * (0.7 + 0.3 * sh_))[row]
                a[y, row] = (a[y, row] * (1 - kk[:, None]) + np.array(hx('#fff4c8') if dy == 0 else GLOW) * kk[:, None]).astype(np.uint8)
    return Image.fromarray(a), arm

HAND_FINE = [(200.4, 313.5), (213.2, 313.5), (214.4, 320.0), (214.6, 327.0), (214.2, 336.0), (213.2, 341.0),
             (211.4, 342.6), (208.6, 343.2), (205.6, 343.0), (202.8, 341.8), (202.2, 336.0), (201.8, 333.0),
             (199.6, 332.4), (198.0, 328.0), (198.6, 322.0), (200.0, 318.0)]       # relaxed hand, back view, thumb body-side
def forearm_dressed(v, t, red=0.0, heat=0.0, slash=0.0, kink=0.0):
    """twist: the sleeve pushed up (rolled teal cuff at y 262-267), bare forearm + hand with a red wash and mottling;
    warm 'heat' wash flicks on, gets slashed out and drains; the DNA kink glows underneath"""
    WX, WY = v.WX, v.WY; z = v.z
    a = np.empty((LH, LW, 3), np.uint8); a[:] = P['bg']
    tor = v.poly(AV.torso_poly(0.0))
    arm = v.poly(AV.ARM_R) & (WY < 316.5); hand = v.poly(smooth_path(HAND_FINE + HAND_FINE[:2], 5).pts) & ~arm
    tor &= ~(arm | hand)
    shade4(a, tor, TC, 0.55 - 0.35 * np.clip((WX - 182) / 16, -1, 1) - 0.25 * (WX > 194), outline=False)
    a[tor & ~erode(tor)] = TC[0]
    pk = tor & (np.abs(WY - (293 + (WX - 158) * 3.86)) < 0.6) & (WY > 292) & (WY < 320)
    a[pk] = TC[1]
    nx = AV._run_nx(arm | hand)
    sleeve = arm & (WY < 262)
    shade4(a, sleeve, TC, 0.6 - 0.45 * nx, outline=False)
    a[sleeve & (np.abs(WY - 246) < 0.5)] = TC[1]
    roll = v.poly([(198.0, 260.5), (214.0, 260.5), (214.8, 263.5), (214.0, 268.0), (198.0, 268.0), (197.2, 263.5)])
    nxr = AV._run_nx(roll)
    shade4(a, roll, TC, 0.62 - 0.45 * nxr - 0.25 * (WY > 266), outline=True)
    a[roll & (np.abs(((WX * 1.4) % 2.0) - 1.0) < 0.22) & (WY < 266)] = TC[1]
    a[roll & (np.abs(WY - 264.2) < 0.35)] = TC[3]
    skin = (arm & (WY >= 268)) | hand
    vv = 0.58 - 0.45 * nx + 0.05 * np.sin(WY * 0.4)
    shade4(a, skin, SK, vv, outline=False)
    a[skin & (np.abs(WY - 268.6) < 0.5)] = SK[1]                      # shadow under the rolled cuff
    a[hand & (np.abs(WY - 317.0) < 0.35) & (WX > 201)] = SK[1]          # wrist crease
    for fx in (204.6, 207.7, 210.8):                                    # finger gaps
        a[hand & (np.abs(WX - fx + 0.04 * (WY - 331)) < 0.28) & (WY > 331)] = SK[1]
    a[hand & (np.abs(WY - (328.5 + 0.12 * (WX - 206))) < 0.35) & (WX > 202.5)] = SK[3]   # knuckle row catches light
    thumb = hand & (WX < 202.0) & (WY > 319)
    a[thumb & (np.abs(WX - 201.6) < 0.3)] = SK[1]
    for fx in (203.1, 206.1, 209.2, 212.2):                             # fingertips: light nail hint
        a[hand & (np.abs(WX - fx) < 0.7) & (WY > 340.3) & (WY < 341.3)] = SK[4]
    if red > 0:
        blend_px(a, skin, K['redwash'], 0.38 * red)
        mot = skin & (hsh(np.floor(WX * 0.9), np.floor(WY * 0.6), 3.0) > 0.8) & (BAYF < 0.6)
        blend_px(a, mot, hx('#b02a34'), 0.3 * red)
        blend_px(a, skin & (nx < -0.4) & (BAYF < 0.4), hx('#ffb0a0'), 0.25)      # highlight keeps the form
    out = (arm | hand) & ~erode(arm | hand)
    a[out & skin] = SK[0]; a[out & ~skin] = TC[0]
    if heat > 0:
        hm = skin & (BAYF < 0.85)
        blend_px(a, hm, K['warm'], 0.32 * heat)
        im = Image.fromarray(a); d = ImageDraw.Draw(im)
        for k in range(4):                                             # rising heat-shimmer lines
            pts = [v.T((200.5 + k * 3.6 + 0.9 * math.sin(yy * 0.5 + t * 8 + k), yy)) for yy in np.arange(306 - ((t * 9 + k * 7) % 12), 270, -1.0)]
            d.line(pts, fill=mix(P['bg'], hx('#ffd090'), heat), width=max(1, int(round(0.5 * z))))
        a = np.array(im)
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    if slash > 0:
        p0, p1 = (196.5, 302.0), (216.0, 271.0)
        e = (lerp(p0[0], p1[0], slash), lerp(p0[1], p1[1], slash))
        d.line([v.T(p0), v.T(e)], fill=P['ink'], width=max(3, int(round(1.3 * z))))
        d.line([v.T(p0), v.T(e)], fill=(255, 255, 255), width=max(2, int(round(0.7 * z))))
    if kink > 0:
        X_, Y_ = v.T((206.0, 282.0))
        rr = (3.6 + 0.6 * math.sin(t * 5)) * z
        d.ellipse([X_ - rr, Y_ - rr, X_ + rr, Y_ + rr], outline=mix(P['bg'], K['photon'], kink), width=max(1, int(round(0.4 * z))))
        for j in range(9):
            ang = j * 2.4 + t * 0.8; rad = (0.6 + 1.6 * ((j * 0.37) % 1)) * z
            x, y = X_ + math.cos(ang) * rad, Y_ + math.sin(ang) * rad
            r = max(1.0, 0.45 * z)
            d.ellipse([x - r, y - r, x + r, y + r], fill=mix(P['bg'], K['dimerM'] if j % 2 else K['dimer'], kink))
        d.ellipse([X_ - 0.5 * z, Y_ - 0.5 * z, X_ + 0.5 * z, Y_ + 0.5 * z], fill=mix(P['bg'], K['dimerC'], kink))
    return im

# ============================== DNA helix (screen space; brief sec. 3b/3c) ==============================
STR_A = ramp('#4a5468', '#a6b4c8', '#d2dcea', '#eef3fa', '#ffffff')
STR_B = ramp('#3e4860', '#8294b4', '#a8b8d2', '#cbd6e8', '#e8eef8')
BASES = {"A": ramp('#6a4428', '#c07e48', '#e09456', '#f0a35e', '#f8c890'),
         "T": ramp('#6a6028', '#c8b45a', '#e0cc6a', '#f2e07a', '#faf0b0'),
         "G": ramp('#2a5a40', '#5aa880', '#6cc094', '#7fd8a8', '#b0ecca'),
         "C": ramp('#6a3040', '#c06878', '#d87a8a', '#f08a9a', '#f8b8c4')}
DIMER_R = ramp('#7a2a10', '#ff6a3a', '#ff7a40', '#ff9a4a', '#ffd08a')
PAIR = {"A": "T", "T": "A", "G": "C", "C": "G"}
SEQ = "GATCCAGTACGTTGACCATGGA"
K0 = 9                                                   # rungs K0, K0+1: two T letters stacked on strand A

def helix(im, cx, top, H, R, ph, t, rung=7.0, pitch=None, dimer=0.0, kink=0.0, lump_glow=0.0, scale=1.0):
    """vertical double helix: back strand segments, base-pair rungs, front segments; 3-4 tone strands with a
    highlight; dimer = 0..1 fuse of two neighbouring T letters on strand A; kink = 0..1 bend above the dimer"""
    pitch = pitch or H / 3.0
    d = ImageDraw.Draw(im)
    yk = top + 4 * scale + (K0 + 0.5) * rung
    th = math.radians(16)
    def pos(y, sgn):
        phi = 2 * math.pi * (y - top) / pitch + ph
        x = cx + sgn * R * math.sin(phi)
        dep = sgn * math.cos(phi)
        if kink > 0 and y < yk:
            x += kink * (4 * scale + (yk - y) * math.tan(th))
        return x, dep
    segs = []
    for sgn, rmp in ((1, STR_A), (-1, STR_B)):
        y = top
        while y < top + H:
            y1 = min(top + H, y + 1.5)
            x0, d0 = pos(y, sgn); x1_, _ = pos(y1, sgn)
            segs.append((d0, (x0, y), (x1_, y1), rmp))
            y = y1
    sw = max(2, int(round(3 * scale)))
    def draw_seg(sg):
        dep, p0, p1, rmp = sg
        tone = 2 + (1 if dep > 0.35 else 0) - (1 if dep < -0.35 else 0)
        c = rmp[tone] if dep > -0.5 else mix(rmp[1], P['ink'], 0.25)
        d.line([p0, p1], fill=rmp[0], width=sw + 2)
        d.line([p0, p1], fill=c, width=sw)
        if dep > 0.3 and sw >= 3: d.line([(p0[0] - 1, p0[1]), (p1[0] - 1, p1[1])], fill=rmp[4], width=1)
    for sg in segs:
        if sg[0] < 0: draw_seg(sg)
    n = int((H - 6 * scale) / rung)
    lump = None
    for k in range(n):
        y = top + 4 * scale + k * rung
        xa, da = pos(y, 1); xb, db = pos(y, -1)
        b = SEQ[k % len(SEQ)]
        if k in (K0, K0 + 1): b = "T"
        pb = PAIR[b]
        mx = (xa + xb) / 2
        hh = max(1.0, 1.6 * scale)
        def bar(x0, x1, rmp, yy):
            l, r = min(x0, x1), max(x0, x1)
            if r - l < 2.5: l, r = (l + r) / 2 - 1.25, (l + r) / 2 + 1.25
            d.rectangle([l, yy - hh - 1, r, yy + hh + 1], fill=rmp[0])
            d.rectangle([l + 1, yy - hh, r - 1, yy + hh], fill=rmp[2])
            d.line([(l + 1, yy - hh), (r - 1, yy - hh)], fill=rmp[3])
            if hh >= 1.5: d.line([(l + 1, yy + hh), (r - 1, yy + hh)], fill=rmp[1])
        bar(mx, xb, BASES[pb], y)
        if k in (K0, K0 + 1) and dimer > 0:
            shift = (rung * 0.32) * ease(dimer) * (1 if k == K0 else -1)
            col = BASES["T"]
            if dimer < 1:
                c3 = tuple(mix(c, mm, ease(dimer)) for c, mm in zip(col, DIMER_R))
                bar(xa, mx, c3, y + shift)
            if k == K0: lump = (xa, mx, y + shift)
            continue
        bar(xa, mx, BASES[b], y)
    if dimer >= 0.6 and lump is not None:                                  # the fused lump on strand A
        xa, mx, y0 = lump
        y1 = top + 4 * scale + (K0 + 1) * rung - (rung * 0.32) * ease(dimer)
        l = min(xa, mx) - 1; r = l + max(5 * scale, abs(mx - xa) * 0.75)
        k_ = ease((dimer - 0.6) / 0.4)
        tt, bb = y0 - 2.2 * scale, y1 + 2.2 * scale
        if lump_glow > 0:
            gr = 9 * scale
            gl = Image.new("L", im.size); ImageDraw.Draw(gl).ellipse([l - gr, tt - gr, r + gr, bb + gr], fill=int(255 * 0.3 * lump_glow))
            arr = np.array(im).astype(float); g = np.array(gl)[:, :, None] / 255.0
            arr = arr * (1 - g) + np.array(K['dimer']) * g
            im.paste(Image.fromarray(arr.astype(np.uint8))); d = ImageDraw.Draw(im)
        d.rounded_rectangle([l - 1, tt - 1, r + 1, bb + 1], 2, fill=mix(P['ink'], hx('#5a1a08'), k_))
        d.rounded_rectangle([l, tt, r, bb], 2, fill=mix(BASES["T"][2], K['dimer'], k_))
        d.rectangle([l + 1, tt + 1, r - 2, tt + 2], fill=mix(BASES["T"][3], K['dimerM'], k_))
        d.rectangle([l + 1, (tt + bb) / 2 - 1, l + 2, (tt + bb) / 2], fill=mix(BASES["T"][2], K['dimerC'], k_))
        cy_ = (tt + bb) / 2; cx_ = (l + r) / 2
        sq = max(1.0, 1.0 * scale)
        d.rectangle([cx_ - sq, cy_ - sq, cx_ + sq, cy_ + sq], outline=mix(BASES["T"][0], hx('#3a1208'), k_))
    for sg in segs:
        if sg[0] >= 0: draw_seg(sg)
    return (lump[0], (lump[2] + top + 4 * scale + (K0 + 1) * rung) / 2) if lump else None

PH_HIT = None
def helix_phase(t, top=178.0, pitch=140.0 / 3, rung=7.0):
    """slow turn before the hit; at the hit strand A's T pair sits at the sun-facing (left) side, front-ish; then still"""
    yk = top + 4 + (K0 + 0.5) * rung
    target = -math.pi / 2 + 0.35
    ph_hit = target - 2 * math.pi * (yk - top) / pitch
    if t < T_HIT: return ph_hit - 0.35 * (T_HIT - t)
    return ph_hit + 0.02 * math.sin((t - T_HIT) * 2.0)

# ============================== camera schedules ==============================
HOOK_Z, HOOK_C = 1.0, (135.0, 230.0)
PUSH_Z, PUSH_C = 1.22, (135.0, 202.0)
S0, S1 = 166.0, 392.0                  # B: scan runs past the shorts hem (380) so the shorts peel too
LAG_R, LAG_N, LAG_G, LAG_B = 6.0, 14.0, 22.0, 9.0
T_SC0, T_SC1, T_DV0 = 3.0, 4.0, 4.0
DIVE_TO, DIVE_Z = (206.0, 272.0), 5.5
CUT_Z, CUT_C = 1.2, (135.0, 228.0)
DEEP_Z, DEEP_C = 2.5, (135.0, 207.0)
EPI_Z, EPI_C = 3.5, (135.0, 200.0)
PEEL_Z, PEEL_C = 2.6, (135.0, 197.0)
TW_Z, TW_C = 3.2, (204.0, 280.0)

def logz(a, b, u): return math.exp(lerp(math.log(a), math.log(b), u))

def rays_cam(t):
    """forearm x-ray (until T_CUT) then the skin cutaway; after 11.0 the camera dives toward the beat-3 cell"""
    if t < T_CUT + 0.5:
        u = eio((t - 5.0) / 1.5)
        return "fa", logz(DIVE_Z, 8.5, u), (206.0, lerp(DIVE_TO[1], SLICE_Y, u))
    return "skin", None, None

def cut_cam(t):
    if t < 7.4:
        u = eio((t - 6.2) / 1.2)
        return logz(1.7, CUT_Z, u), (135.0, lerp(214.0, CUT_C[1], u))
    if t < 11.0: return CUT_Z, CUT_C
    u = eio((t - 11.0) / 0.95)
    return logz(CUT_Z, 6.0, u), (lerp(CUT_C[0], MAIN_NUC[0], u), lerp(CUT_C[1], MAIN_NUC[1], u))

def dna_cam(t):
    u = ease((t - 11.5) / 1.7)
    return logz(11.0, 15.0, u), MAIN_NUC

# ============================== beat scenes (skin) ==============================
def uv_amt(t):
    if t < 6.6: return 0.0
    return min(1.0, (t - 6.6) / 0.3) * (1 - ease((t - 11.0) / 0.5))

def sc_rays(lt):
    t = 5.0 + lt
    if t < T_CUT:
        _, z, c = rays_cam(t); v = View(z, c)
        im, arm = forearm_xray(v, t, slice_a=ease((t - 5.25) / 0.4))
        return compose(fade_top(im), GRID_A, grid=True), v, "fa"
    z, c = cut_cam(t); v = View(z, c)
    im, S = skin_frame(v, st_skin(t, uv=uv_amt(t), warm=1.0 - ease((t - 10.8) / 0.6), flow=0.0))
    im = skin_compose(im)
    if t < T_CUT + 0.4:                                                      # chunky dither: forearm -> cutaway
        _, z2, c2 = rays_cam(t); v2 = View(z2, c2)
        im2, _ = forearm_xray(v2, t, slice_a=1.0)
        im2 = compose(fade_top(im2), GRID_A, grid=True)
        u = ease((t - T_CUT) / 0.4)
        m = BAYER4[(YY // 2) % 4, (XX // 2) % 4] < u
        a = np.array(im2); a[m] = np.array(im)[m]
        im = Image.fromarray(a)
    if 7.5 < t < 11.0: fg_particles(im, t, K['photon'], xs=(0, 24), ys=(300, 470))
    return im, v, "skin"

NUC_WIN = (135.0, 250.0, 96.0, 98.0)
def nuc_window(t, v):
    """the nucleus opens: its outline grows from the cell's nucleus to a big window (screen)"""
    cx, cy, rx, ry = NUC_WIN
    X_, Y_ = v.T(MAIN_NUC)
    u = eio((t - 12.3) / 0.65)
    nrx, nry = 2.0 * v.z, 1.55 * v.z
    return lerp(X_, cx, u), lerp(Y_, cy, u), lerp(nrx, rx, u), lerp(nry, ry, u), u

_NUC_TEX = None
def nuc_tex():
    global _NUC_TEX
    if _NUC_TEX is None:
        Xf, Yf = XX.astype(float), YY.astype(float)
        a = np.empty((LH, LW, 3), np.uint8)
        d1, gp, kx, ky, rx, ry = vor2(Xf / 9.0, Yf / 9.0, 71.0)
        v_ = 0.45 + 0.25 * np.sin(Xf * 0.13 + 2 * np.sin(Yf * 0.07)) * np.sin(Yf * 0.11)
        paint(a, np.ones((LH, LW), bool), ramp('#000000', '#3e2c46', '#46324e', '#4e3858', '#584062'), v_)
        a[(d1 < 0.22) & (hsh(kx, ky, 2.0) > 0.4)] = hx('#5e4468')
        a[(np.abs(np.sin(Xf * 0.35 + 3 * np.sin(Yf * 0.06))) < 0.05) & (BAYF < 0.5)] = hx('#6a4c74')
        _NUC_TEX = a
    return _NUC_TEX

def draw_nucleus_window(im, t, v):
    cx, cy, rx, ry, u = nuc_window(t, v)
    if u <= 0: return u
    m = ((XX - cx) / rx) ** 2 + ((YY - cy) / ry) ** 2 < 1
    a = np.array(im)
    a[m] = nuc_tex()[m]
    cd1, _, ckx, cky, _, _ = vor2(XX / 5.0, YY / 5.0, 93.0)
    chrom = m & (cd1 < 0.42 * (1 - u) + 0.05) & (hsh(ckx, cky, 8.0) > 0.3)
    a[chrom] = hx('#6a4c74')
    rim = m & ~(((XX - cx) / (rx - 2.5)) ** 2 + ((YY - cy) / (ry - 2.5)) ** 2 < 1)
    a[rim] = hx('#a888b0')
    ang = np.arctan2((YY - cy) / ry, (XX - cx) / rx)
    pores = rim & (np.abs(((ang * 12 / math.pi) % 2.0) - 1.0) < 0.16)
    a[pores] = hx('#4a3254')
    out = (((XX - cx) / (rx + 1.3)) ** 2 + ((YY - cy) / (ry + 1.3)) ** 2 < 1) & ~m
    a[out] = P['ink']
    im.paste(Image.fromarray(a))
    return u

def sc_dna(lt):
    t = 11.5 + lt
    z, c = dna_cam(t); v = View(z, c)
    S = skin_static(v)
    a = S['base'].copy()
    key = S['kx'] * 1000 + S['ky']
    main = S['spin'] & (key == MAIN[0] * 1000 + MAIN[1])
    dimm(a, ~main, 0.6)
    im = skin_compose(Image.fromarray(a))
    d = ImageDraw.Draw(im)
    for k in range(5):                                                       # dim rays reaching the sun-side rim
        u = ((t * 0.7 + k * 0.21) % 1.0)
        x0 = 10 + k * 22; y0 = 112
        d.line([(x0 + 30 * max(0, u - 0.25), y0 + 110 * max(0, u - 0.25)), (x0 + 30 * u, y0 + 110 * u)],
               fill=mix(P['bg'], K['photon'], 0.7 * (1 - u)), width=2)
    u = draw_nucleus_window(im, t, v)
    if u > 0.3:
        al = ease((u - 0.3) / 0.7)
        ph = helix_phase(t)
        dim_ = ease((t - T_HIT) / 0.4)
        kink = ease((t - 13.7) / 0.3)
        lay = im.copy()
        lp = helix(lay, 146.0, 178.0, 140.0, 23.0, ph, t, rung=7.0, pitch=140.0 / 3, dimer=dim_, kink=kink,
                   lump_glow=(0.6 + 0.4 * math.sin(t * 3.0)) * ease((t - 13.8) / 0.4))
        cx, cy, rx, ry, _ = nuc_window(t, v)
        m = ((XX - cx) / (rx - 3)) ** 2 + ((YY - cy) / (ry - 3)) ** 2 < 1
        a = np.array(im); b = np.array(lay)
        a[m] = (a[m] * (1 - al) + b[m] * al).astype(np.uint8)
        im = Image.fromarray(a); d = ImageDraw.Draw(im)
        if lp is not None:
            if 13.0 <= t < T_HIT:                                          # the photon flies in from the top-left
                f = ease((t - 13.0) / (T_HIT - 13.0))
                x = lerp(40, lp[0], f); y = lerp(150, lp[1], f)
                for r, c in ((6, mix(P['bg'], K['uvb'], 0.5)), (3, K['photon']), (1, (255, 255, 255))):
                    d.ellipse([x - r, y - r, x + r, y + r], fill=c)
                d.line([(lerp(40, lp[0], max(0, f - 0.3)), lerp(150, lp[1], max(0, f - 0.3))), (x, y)], fill=K['uvb'], width=1)
            if T_HIT <= t < T_HIT + 0.08:                                  # 2-frame white flash at the hit
                r = 12
                d.ellipse([lp[0] - r, lp[1] - r, lp[0] + r, lp[1] + r], fill=(255, 255, 255))
            if 13.8 < t < 14.4:                                            # a second photon misses (harmless)
                f = (t - 13.8) / 0.6
                x, y = lerp(30, 120, f), lerp(160, 360, f)
                d.ellipse([x - 1.5, y - 1.5, x + 1.5, y + 1.5], fill=mix(P['bg'], K['photon'], 0.6 * (1 - f)))
    return im, v

def sc_selfdestruct(lt):
    t = 16.0 + lt
    v = View(EPI_Z, EPI_C)
    st = st_skin(t, sb=sb_progress(t), flow=0.0)
    im, S = skin_frame(v, st)
    d = ImageDraw.Draw(im)
    for c in SB_CELLS[:4]:                                                   # hollow pop: small pink ring per cell
        u = (t - c[4] - 1.2) / 0.35
        if 0 <= u < 1:
            X_, Y_ = v.T((c[2], c[3])); r = 4 + 14 * ease(u)
            d.ellipse([X_ - r, Y_ - r, X_ + r, Y_ + r], outline=mix(P['bg'], SB_R[3], 1 - u), width=2)
    repair_inset(im, t, v)
    if t > 16.4: fg_particles(im, t, K['repair'], xs=(0, 22), ys=(300, 470))
    return skin_compose(im), v

INSET = (66, 352, 44)
T_IN0, T_IN1 = 16.35, 17.85
def repair_inset(im, t, v):
    """magnifier on the first sunburn cell's nucleus: repair-crew dots swarm the glued letters, pile on, jostle,
    some drift off (give up); then the inset closes and the cell shrinks"""
    if not (T_IN0 <= t < T_IN1 + 0.3): return
    p = ease((t - T_IN0) / 0.25) * (1 - ease((t - T_IN1) / 0.3))
    if p <= 0.02: return
    cx, cy, r = INSET
    c0 = SB_CELLS[0]
    tx, ty = v.T((c0[2], c0[3]))
    d = ImageDraw.Draw(im)
    ang = math.atan2(ty - cy, tx - cx)
    d.line([(cx + math.cos(ang) * r * p, cy + math.sin(ang) * r * p), (tx, ty)], fill=P['ink'], width=3)
    d.line([(cx + math.cos(ang) * r * p, cy + math.sin(ang) * r * p), (tx, ty)], fill=K['repair'], width=1)
    d.ellipse([tx - 4, ty - 4, tx + 4, ty + 4], outline=K['repair'])
    S_ = 2 * r + 1
    sub = Image.fromarray(nuc_tex()[150:150 + S_, 60:60 + S_].copy())
    ph = helix_phase(T_HIT + 0.5, top=4.0, pitch=36.0, rung=5.4)
    lp = helix(sub, r + 3, 4.0, S_ - 8, 10.0, ph, t, rung=5.4, pitch=36.0, dimer=1.0, kink=1.0, lump_glow=0.5, scale=0.7)
    if lp is not None:
        sd = ImageDraw.Draw(sub)
        lx, ly = lp
        for k in range(11):
            u = ease((t - 16.55 - 0.05 * k) / 0.6)
            a0 = k * 2.1
            sx, sy = r + math.cos(a0) * r * 1.1, r + math.sin(a0) * r * 1.1
            tx_, ty_ = lx + 3 * math.cos(a0 * 1.7), ly + 3.5 * math.sin(a0 * 1.3)
            x, y = lerp(sx, tx_, u), lerp(sy, ty_, u)
            if t > 17.0: x += (1 if int(t * 30 + k) % 2 else -1)
            if k % 3 == 0 and t > 17.25:                                    # gives up: drifts away and fades
                g = ease((t - 17.25 - 0.08 * k) / 0.5)
                x += g * 14 * math.cos(a0 + 0.5); y += g * 14 * math.sin(a0 + 0.5)
                if g > 0.9: continue
            rr = 1.6
            sd.ellipse([x - rr - 0.6, y - rr - 0.6, x + rr + 0.6, y + rr + 0.6], fill=hx('#2a5a50'))
            sd.ellipse([x - rr, y - rr, x + rr, y + rr], fill=K['repair'])
            sd.point((x - 0.6, y - 0.6), hx('#d8fff4'))
    put_inset(im, sub, cx, cy, r, K['repair'], p)

def sc_alarm(lt):
    t = 21.0 + lt
    v = View(DEEP_Z, DEEP_C)
    wid = ease((t - 22.4) / 3.0)
    st = st_skin(t, sb={(c[0], c[1]): 1.0 for c in SB_CELLS}, red=ease((t - 22.6) / 3.6), widen=wid,
                 flow=wid, alarm=ease((t - 21.1) / 0.4), wbc=ease((t - 24.5) / 0.6), wbc_t0=24.6)
    im, S = skin_frame(v, st)
    fg_particles(im, t, K['alarm'], xs=(0, 22), ys=(300, 470))
    a = np.array(skin_compose(im, dimf=0.93))
    a = (a * np.clip(0.55 + YY / 300.0, 0.55, 1.0)[:, :, None]).astype(np.uint8)       # top rows darker under the caption
    return Image.fromarray(a), v

TW_Z_B, TW_C_B = 5.0, (207.5, 312.0)            # B review: pushed in on the forearm + hand (strap line drops out)
ARM_WX, ARM_CX = 1.45, 206.5                      # scene-local arm drawn 1.45x wider about its centre line            # B: pulled back to show the shoulder strap (tan line) + whole arm + hand

def _dil(m):
    pm = np.pad(m, 1)
    return m | pm[:-2, 1:-1] | pm[2:, 1:-1] | pm[1:-1, :-2] | pm[1:-1, 2:]

def forearm_tank(v, t, red=0.0, heat=0.0, slash=0.0, kink=0.0, expr="neutral"):
    """B twist (replaces A's rolled-sleeve forearm): scene-local smooth shoulder, upper arm, forearm and hand at z ~2 with
    the tank strap / armhole as a crisp tan line; red wash + mottling on all bare skin; heat wash flicks on, is slashed
    out and drains; the DNA kink glows mid-forearm. The head (top-left, under the caption fade) is the sprite."""
    WX, WY = v.WX, v.WY; z = v.z
    a = np.empty((LH, LW, 3), np.uint8); a[:] = P['bg']
    tor = v.poly(AV.torso_poly(0.0))
    neck = (WX >= 128) & (WX < 143) & (WY >= 148) & (WY < 182)
    wa = lambda q: (ARM_CX + (q[0] - ARM_CX) * ARM_WX, q[1])            # B review: arm drawn wider (fills the frame)
    arm = v.poly([wa(q) for q in AV.ARM_R]) & (WY < 316.5)
    hand = v.poly([wa(q) for q in smooth_path(HAND_FINE + HAND_FINE[:2], 5).pts]) & ~arm
    tank = tor & v.poly(TANK_POLY) & (WY < 331) & ~(arm | hand)
    shorts = tor & (WY >= 331) & ~(arm | hand)
    chest = ((tor & (WY < 331)) | neck) & ~tank & ~(arm | hand)
    body = tor | neck | arm | hand
    # head: the sprite (chunky, only above the neck, mostly under the caption fade)
    cx, cy, sc = AV.anchor_from_cam(z, v.c)
    lay = AV.avatar_layers(cx, cy, sc, expr, 0.0, 0.0, 0.0, TANK)
    h0 = Image.fromarray(a.copy()); h0.paste(lay.front, (0, 0), lay.front); skin_red(h0, red)
    hm_ = lay.body & ~body & (WY < 160)
    a[hm_] = np.array(h0)[hm_]
    vt = 0.58 - 0.38 * np.clip((WX - 135) / 64, -1, 1) - 0.2 * (WX > 192)
    shade4(a, chest & ~neck, SK, vt + 0.05, outline=False)
    shade4(a, neck & chest, SK, 0.55 - 0.45 * np.clip((WX - 135) / 7, -1, 1), outline=False)
    shade4(a, tank, TC, vt, outline=False)
    a[tank & (np.abs(WY - 330.0) < 0.5)] = TC[1]; a[tank & (np.abs(WY - 329.0) < 0.5)] = TC[3]
    shade4(a, shorts, SHORTS, vt, outline=False)
    a[shorts & (np.abs(WY - 332.0) < 0.5)] = SHORTS[1]
    nx = AV._run_nx(arm | hand)
    WX = np.where(arm | hand, ARM_CX + (WX - ARM_CX) / ARM_WX, WX)       # arm details in unscaled arm coords
    vv = 0.58 - 0.45 * nx + 0.05 * np.sin(WY * 0.4)
    skin_l = arm | hand
    shade4(a, skin_l, SK, vv, outline=False)
    a[arm & (np.abs(WY - 262.0) < 0.35) & (nx > -0.5) & (nx < 0.3)] = SK[1]          # elbow crease
    a[arm & (np.abs(WY - 205.0 - 0.25 * (WX - 200)) < 0.35) & (nx > 0.1) & (nx < 0.8)] = SK[1]   # deltoid hint
    a[hand & (np.abs(WY - 317.0) < 0.35) & (WX > 201)] = SK[1]                      # wrist crease
    for fx in (204.6, 207.7, 210.8):                                                # finger gaps
        a[hand & (np.abs(WX - fx + 0.04 * (WY - 331)) < 0.28) & (WY > 331)] = SK[1]
    a[hand & (np.abs(WY - (328.5 + 0.12 * (WX - 206))) < 0.35) & (WX > 202.5)] = SK[3]
    thumb = hand & (WX < 202.0) & (WY > 319)
    a[thumb & (np.abs(WX - 201.6) < 0.3)] = SK[1]
    for fx in (203.1, 206.1, 209.2, 212.2):
        a[hand & (np.abs(WX - fx) < 0.7) & (WY > 340.3) & (WY < 341.3)] = SK[4]
    skin = chest | skin_l
    if red > 0:
        blend_px(a, skin, hx('#cc3434'), 0.82 * red)                     # saturated sunburn red (= dermis red, beat 5)
        m1, _, mkx, mky, _, _ = vor2(WX / 1.6, WY / 1.6, 17.0)           # world-scaled blotches (no screen-grid blocks)
        mot = skin & (m1 < 0.38) & (hsh(mkx, mky, 3.0) > 0.55) & (BAYF < 0.75)
        blend_px(a, mot, hx('#9a1e2c'), 0.45 * red)
        blend_px(a, skin_l & (nx < -0.4) & (BAYF < 0.4), hx('#ff8a7a'), 0.3)      # highlight keeps the form
    # outlines: silhouette by material; arm edge over the torso (soft above the armpit); crisp strap / armhole edge
    sil = body & ~erode(body)
    a[sil & skin] = SK[0]; a[sil & tank] = TC[0]; a[sil & shorts] = SHORTS[0]
    ae = skin_l & ~erode(skin_l) & ~sil
    a[ae & (WY >= 214)] = SK[0]
    a[ae & (WY >= 199) & (WY < 214)] = mix(SK[0], SK[1], 0.5)
    a[tank & _dil(chest)] = TC[0]
    a[(tank | chest) & _dil(shorts) & ~shorts] = TC[0]
    dimm(a, tank | shorts, 0.4)                                         # cloth stays dimmer than the red arm (subject)
    if heat > 0:
        hm = skin & (BAYF < 0.85)
        blend_px(a, hm, K['warm'], 0.32 * heat)
        im = Image.fromarray(a); d = ImageDraw.Draw(im)
        for k in range(4):                                             # rising heat-shimmer lines
            pts = [v.T(wa((200.5 + k * 3.6 + 0.9 * math.sin(yy * 0.5 + t * 8 + k), yy))) for yy in np.arange(306 - ((t * 9 + k * 7) % 12), 262, -1.0)]
            d.line(pts, fill=mix(P['bg'], hx('#ffd090'), heat), width=max(1, int(round(0.4 * z))))
        a = np.array(im)
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    if slash > 0:
        p0, p1 = wa((196.0, 322.0)), wa((214.0, 292.0))                 # big slash across the arm, clear of the cameo
        e = (lerp(p0[0], p1[0], slash), lerp(p0[1], p1[1], slash))
        d.line([v.T(p0), v.T(e)], fill=P['ink'], width=max(4, int(round(2.0 * z))))
        d.line([v.T(p0), v.T(e)], fill=(255, 255, 255), width=max(2, int(round(1.1 * z))))
    if kink > 0:
        X_, Y_ = v.T(wa((206.0, 300.0)))
        gl = Image.new("L", im.size); ImageDraw.Draw(gl).ellipse([X_ - 9 * z, Y_ - 9 * z, X_ + 9 * z, Y_ + 9 * z], fill=int(110 * kink))
        arr = np.array(im).astype(float); g = (np.array(gl) / 255.0 * (BAYF < 0.7))[:, :, None]
        arr = arr * (1 - g) + np.array(K['dimerM']) * g                  # soft orange glow under the skin
        im.paste(Image.fromarray(arr.astype(np.uint8))); d = ImageDraw.Draw(im)
        rr = (6.0 + 0.8 * math.sin(t * 5)) * z
        d.ellipse([X_ - rr, Y_ - rr, X_ + rr, Y_ + rr], outline=mix(P['bg'], K['photon'], kink), width=max(2, int(round(0.8 * z))))
        for j in range(9):
            ang = j * 2.4 + t * 0.8; rad = (1.0 + 3.0 * ((j * 0.37) % 1)) * z
            x, y = X_ + math.cos(ang) * rad, Y_ + math.sin(ang) * rad
            r = max(1.0, 0.9 * z)
            d.ellipse([x - r, y - r, x + r, y + r], fill=mix(P['bg'], K['dimerM'] if j % 2 else K['dimer'], kink))
        d.ellipse([X_ - 1.1 * z, Y_ - 1.1 * z, X_ + 1.1 * z, Y_ + 1.1 * z], fill=mix(P['bg'], K['dimerC'], kink))
    return im

def sc_twist(lt):
    """A clock inside (heat 28.7, slash 29.4, kink 30.3); B camera + tank-top arm"""
    t = 28.0 + lt
    u = eio(lt / 4.5)
    v = View(lerp(TW_Z_B, TW_Z_B * 1.06, u), TW_C_B)
    heat = ease((t - 28.7) / 0.25) * (1 - ease((t - 29.8) / 0.8))
    slash = ease((t - 29.4) / 0.22) * (1 - ease((t - 30.2) / 0.5))
    im = forearm_tank(v, t, red=0.95, heat=heat, slash=slash, kink=ease((t - 30.3) / 0.5), expr=cameo_expr(bmap("twist", t)))
    return compose(fade_top(im), GRID_A, grid=True), v

FLAKE_T = 3.0                                              # flake = top ~3 units of the stratum corneum
FLAKES = [(104.0, 124.0, 33.0), (128.0, 148.0, 33.6), (152.0, 170.0, 34.2)]
def sc_peel(lt):
    t = 32.5 + lt
    v = View(PEEL_Z, PEEL_C)
    wid = 1 - ease((t - 32.8) / 2.6)
    st = st_skin(t, sb={(c[0], c[1]): 1.0 for c in SB_CELLS}, sb_fade=0.65 * ease((t - 33.0) / 2.5),
                 red=0.95 - 0.8 * ease((t - 32.6) / 3.0), widen=wid, flow=wid, wbc=1 - ease((t - 32.5) / 1.2), wbc_t0=10.0)
    fr = tuple((f[0], f[1]) for f in FLAKES)
    im, S = skin_frame(v, st, fresh=fr)
    S_old = skin_static(v)
    peel_flakes(im, v, S_old, t)
    fg_particles(im, t, K['flake'], xs=(0, 22), ys=(300, 470))
    return skin_compose(im), v

def peel_flakes(im, v, S, t):
    """flakes = stratum corneum + ~2 units (7-10 px at the 2b scale, never the whole epidermis): the free edge lifts
    first, then the sheet curls up (constant-curvature arc) and drifts away; pale cream, translucent, bright rim,
    darker underside. Before a flake starts, the original surface pixels are shown unchanged."""
    base = S['base']
    a = np.array(im).astype(float)
    band = (S['Y'] >= S['ys'] - 0.3) & (S['Y'] < S['ys'] + 3.0)
    for x0, x1, ts in FLAKES:
        p = (t - ts) / 2.2
        X0 = int(round(v.T((x0, 0))[0])); X1 = int(round(v.T((x1, 0))[0]))
        X0, X1 = max(0, X0), min(LW, X1)
        if p <= 0:
            cols = slice(X0, X1)
            m = band[:, cols]
            sub = a[:, cols]; sub[m] = base[:, cols][m]; a[:, cols] = sub
            continue
        tops = np.array([np.flatnonzero(band[:, c])[0] if band[:, c].any() else 0 for c in range(X0, X1)])
        thick = int(np.median([band[:, c].sum() for c in range(X0, X1)]))
        L = X1 - X0
        ph1 = ease(p / 0.3); dr = ease((p - 0.25) / 0.75)
        curl = 0.4 * ph1 + 0.9 * dr
        ss = np.arange(0, L, 0.5)
        th = curl * (ss / L) ** 1.5
        xs = X0 + np.concatenate([[0], np.cumsum(np.cos(th[:-1]) * 0.5)]) + dr * 6
        yt = tops[0] - np.concatenate([[0], np.cumsum(np.sin(th[:-1]) * 0.5)]) - dr * 10 - 2.5 * ph1 * (ss / L) ** 2
        jj = np.arange(0, thick, 0.5)
        SS, JJ = np.meshgrid(np.arange(len(ss)), jj, indexing="ij")
        PX = xs[SS] + JJ * np.sin(th[SS]); PY = yt[SS] + JJ * np.cos(th[SS])
        ci = np.clip((ss[SS]).astype(int), 0, L - 1)
        sy = np.clip(tops[ci] + JJ.astype(int), 0, LH - 1)
        src = base[sy, X0 + ci].astype(float)
        tk = 0.85 * ease(p / 0.25)
        col = src * (1 - tk) + np.array(K['flake'], float) * tk
        col[JJ < 1.0] = col[JJ < 1.0] * (1 - 0.8 * tk) + 255 * 0.8 * tk
        col[JJ >= thick - 1.0] = col[JJ >= thick - 1.0] * (1 - tk) + np.array(K['flakeU'], float) * tk
        alpha = 1 - 0.1 * ease(p / 0.25)
        keep = 1 - ease((dr - 0.6) / 0.4)                      # fade by dithering away, never by darkening
        if keep <= 0.02: continue
        xi = np.round(PX).astype(int); yi = np.round(PY).astype(int)
        ok = (xi >= 0) & (xi < LW) & (yi >= 0) & (yi < LH)
        lay = a.copy(); hit = np.zeros((LH, LW), bool)
        lay[yi[ok], xi[ok]] = col[ok]; hit[yi[ok], xi[ok]] = True
        hit &= BAYF < keep
        a[hit] = a[hit] * (1 - alpha) + lay[hit] * alpha
    for k in range(8):                                                       # tiny specks
        u = (t - 33.6 - k * 0.27) / 2.2
        if 0 < u < 1:
            Xc, Yc = v.T((106 + k * 8, 171.0))
            x = Xc + u * 14 + 5 * math.sin(u * 9 + k); y = Yc - u * 26
            xi, yi = int(x), int(y)
            if 0 <= xi < LW - 1 and 0 <= yi < LH - 1:
                a[yi:yi + 2, xi:xi + 2] = a[yi:yi + 2, xi:xi + 2] * 0.3 + np.array(K['flake']) * 0.7
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))

# ============================== BEAT 1 + 8: the avatar ==============================
HANG_L, HANG_R = ((66, 258), (64, 318)), ((204, 258), (206, 318))
PAT_R, PAT_L = ((202, 252), (132, 226)), ((90, 258), (160, 238))   # VR forearm across the chest, VL hand pats it
# B: keys ~0.2 s earlier than A so the arms are down by 2.75 s (brief flag 8); pats 1.75-2.15, shrug 2.45-2.75
ARM_R_KEYS = [(1.42,) + HANG_R, (1.70,) + PAT_R, (2.15,) + PAT_R, (2.45,) + HANG_R, (2.75,) + HANG_R]
ARM_L_KEYS = [(1.48,) + HANG_L, (1.75,) + PAT_L, (2.15,) + PAT_L, (2.45,) + HANG_L, (2.75,) + HANG_L]
PAT_T0, PAT_HITS = 1.75, (1.95, 2.15)
HAT_HOLD, HAT_TIP, HAT_FLICK = ((204, 150), (160, 108)), ((204, 152), (160, 110)), ((208, 140), (188, 92))
HAT_KEYS = [(40.5,) + HANG_R, (40.95,) + HAT_HOLD, (41.45,) + HAT_HOLD, (41.62,) + HAT_TIP, (41.8,) + HAT_HOLD,
            (42.95,) + HAT_HOLD, (43.1,) + HAT_FLICK, (43.55,) + HANG_R]

def hook_arms(t):
    out = []
    for side, keys in (("R", ARM_R_KEYS), ("L", ARM_L_KEYS)):            # VL (person's right) patting hand in front
        k = _keys(keys, t)
        if k:
            (ex, ey), (hx_, hy_) = k
            if side == "L" and PAT_T0 <= t < PAT_T0 + 0.4: hy_ -= 2 * abs(math.sin(math.pi * (t - PAT_T0) / 0.2))
            sh = 3 * math.sin(math.pi * min(1.0, max(0.0, (t - 2.45) / 0.3))) if 2.45 <= t < 2.75 else 0.0
            out.append((side, ex, ey - sh, hx_, hy_ - sh, 1))
    return tuple(out) or None

HAT_DT = 0.3                                   # B: the hat gag runs 0.3 s earlier than A (hands down by ~43.25)
def hat_arms(t):
    k = _keys(HAT_KEYS, t + HAT_DT)
    if not k: return None
    (ex, ey), (hx_, hy_) = k
    return (("R", ex, ey, hx_, hy_, 1),)

def hat_state(t):
    """(brim centre world, tilt deg, scale) or None; the hat is always in the hand or on the head"""
    t = t + HAT_DT
    if t < 40.5 or t >= 43.5: return None
    if t < 40.85: return None
    if t < 40.95:
        return (135.0, 101.0 - 8 * (1 - ease((t - 40.85) / 0.1))), 0.0, ease((t - 40.85) / 0.06)
    if t < 43.0:
        sq = 1.0 * math.sin(math.pi * min(1.0, (t - 40.95) / 0.15)) if t < 41.1 else 0.0
        tilt = 4.0 * math.sin(math.pi * min(1.0, max(0.0, (t - 41.45) / 0.35))) if 41.45 <= t < 41.8 else 0.0
        return (135.0, 101.0 + sq), tilt, 1.0
    u = (t - 43.0) / 0.45
    return (lerp(135, 320, ease(u) * 0.3 + 0.7 * u), 101 + 16 * ease(u) - 3 * math.sin(math.pi * min(1.0, u * 1.3))), 10 * u, 1.0

def draw_hat(im, v, st):
    (cx, cy), tilt, sc = st
    if sc <= 0.02: return
    T = v.T; ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    def P_(px, py): return T((cx + (px * ca - py * sa) * sc, cy + (px * sa + py * ca) * sc))
    d = ImageDraw.Draw(im)
    brim = [P_(39 * math.cos(a_), 6 * math.sin(a_)) for a_ in np.linspace(0, 2 * math.pi, 40)]
    d.polygon(brim, fill=hx('#c9a24f'), outline=hx('#6a5430'))
    top = [P_(37 * math.cos(a_), 5 * math.sin(a_) - 1) for a_ in np.linspace(math.pi, 2 * math.pi, 20)]
    d.line(top, fill=hx('#e8c878'), width=max(1, int(round(v.z))))
    lip = [P_(39 * math.cos(a_), 6 * math.sin(a_)) for a_ in np.linspace(0.15, math.pi - 0.15, 20)]
    d.line(lip, fill=hx('#9a7a38'), width=1)
    crown = [P_(-17, -2), P_(-16, -10), P_(-12.5, -14.5), P_(-5, -16.5), P_(5, -16.5), P_(12.5, -14.5), P_(16, -10), P_(17, -2)]
    d.polygon(crown, fill=hx('#e0bc68'), outline=hx('#6a5430'))
    d.polygon([P_(4, -16), P_(12, -14), P_(15.5, -10), P_(16.5, -3), P_(10, -3)], fill=hx('#c9a24f'))
    d.polygon([P_(-14, -12), P_(-8, -15.5), P_(-6, -14), P_(-11, -10)], fill=hx('#f4dc98'))
    band = [P_(-17, -2), P_(17, -2), P_(16.7, -5), P_(-16.7, -5)]
    d.polygon(band, fill=hx('#c0504a'), outline=hx('#7a2a28'))
    for k in range(-14, 16, 4):                                             # straw weave ticks
        d.line([P_(k, -6.5), P_(k + 1.5, -9.5)], fill=hx('#b89040'))
        d.line([P_(k - 18, 1.5), P_(k - 16, 3.5)], fill=hx('#b89040'))
        d.line([P_(k + 18, 1.5), P_(k + 20, 3.5)], fill=hx('#b89040'))

ARM_BONE_LINES = [([(199, 195), (204.5, 203), (206, 230), (206, 257)], 3.0),
                  ([(204, 266), (204, 312)], 1.6), ([(208, 265), (208, 311)], 1.6),
                  ([(202, 320), (201, 325)], 1.2), ([(205, 320), (205, 327)], 1.2), ([(207.5, 320), (207.5, 327)], 1.2),
                  ([(210, 320), (210, 327)], 1.2), ([(212, 320), (212.5, 326.5)], 1.2),
                  ([(200.6, 326.6), (200, 331)], 1.0), ([(205, 328.6), (204.7, 337)], 1.0), ([(207.5, 328.6), (207.5, 338)], 1.0),
                  ([(210, 328.6), (210.4, 337)], 1.0), ([(212.5, 328), (213, 334.5)], 1.0)]
ARM_BONE_BLOBS = [(198, 194, 4.0, 4.0), (206, 262, 3.0, 2.4)] + \
                 [(x, y, 1.3, 1.2) for x, y in ((203, 315), (205.5, 315), (208, 315), (210.5, 315.5), (203.5, 318),
                                               (206, 318.5), (208.5, 318.5), (211, 318))]
FA_MID = (206.0, 288.0)

def limb_bones(im, v, limb, reveal, throb=0.0, bright=1.0):
    """arm/hand bones after the avatar (06 F2), clipped to the arm masks and revealed rows; throb lights the VR forearm"""
    pre = np.array(im)
    lay = im.copy(); d = ImageDraw.Draw(lay); T, z = v.T, v.z
    for mir in (False, True):
        M = (lambda q: (270 - q[0], q[1])) if mir else (lambda q: q)
        for pts, w in ARM_BONE_LINES:
            P_ = [T(M(q)) for q in pts]
            ww = w * z
            if ww >= 2.6: d.line(P_, fill=K['boneO'], width=int(round(ww)) + 2, joint="curve")
            d.line(P_, fill=K['bone'], width=max(1, int(round(ww))), joint="curve")
            if ww >= 3.0: d.line([(x - ww * 0.25, y) for x, y in P_], fill=hx('#f6ecd0'), width=max(1, int(round(ww * 0.3))))
            if ww >= 4.0: d.line([(x + ww * 0.3, y) for x, y in P_], fill=K['boneS'], width=max(1, int(round(ww * 0.25))))
        for x, y, rx, ry in ARM_BONE_BLOBS:
            X, Y = T(M((x, y)))
            d.ellipse([X - rx * z, Y - ry * z, X + rx * z, Y + ry * z], fill=K['bone'], outline=K['boneO'] if rx * z >= 3 else None)
    a = np.array(lay)
    m = limb & reveal[:, None] & (a != pre).any(2)
    out = pre.copy(); out[m] = (pre[m] * (1 - bright) + a[m] * bright).astype(np.uint8)
    if throb > 0:
        X, Y = T(FA_MID)
        fa = m & (np.abs(XX - X) < 8 * z) & (np.abs(YY - Y) < 26 * z)
        out[fa] = (out[fa] * (1 - 0.5 * throb) + 255 * 0.5 * throb).astype(np.uint8)
        e = np.hypot((XX - X) / (9 * z + 3 * throb * z), (YY - Y) / (27 * z + 3 * throb * z))
        ring = np.abs(e - 1) < 0.06
        out[ring] = (out[ring] * (1 - 0.9 * throb) + np.array(GLOW) * 0.9 * throb).astype(np.uint8)
    im.paste(Image.fromarray(out))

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

SKIN_COLS = np.array([SK[1], SK[2], SK[3], SK[4], mix(SK[2], AV.VARIANTS["A"]['blush'], 0.45),
                      SK[0], mix(SK[0], SK[1], 0.25)], np.int16)        # B: + outline tones (bare arms / shins, brief sec. 1)
def skin_red(im, k):
    """red wash on the bare skin only (face, nose, neck, hands); 0 = untouched"""
    if k <= 0: return
    a = np.array(im)
    m = np.zeros((LH, LW), bool)
    ai = a.astype(np.int16)
    for c in SKIN_COLS: m |= (np.abs(ai - c).sum(2) == 0)
    blend_px(a, m, hx('#e0404a'), 0.38 * k)
    im.paste(Image.fromarray(a))

def sun_glow(im, k, keep=None):
    """B: warm wash on the background only (keep = avatar pixels left untouched); k <= 0.6 -> alpha <= 0.15"""
    if k <= 0: return
    a = np.array(im).astype(float)
    g = np.clip(1 - np.hypot(XX + 30, YY + 30) / 330.0, 0, 1) ** 1.3 * 0.25 * k
    if keep is not None: g = g * ~keep
    a = a * (1 - g[:, :, None]) + np.array(K['warm']) * g[:, :, None]
    im.paste(Image.fromarray(a.astype(np.uint8)))

# ---- B: the visible pixel sun (top-left, between the caption band and the head; decoration only, never in the skin)
SUN_XY = (40, 134)
SUN_PER = 1.5                                         # shimmer period (divides 45 s); phase from t (hook) / tau_end (end)
SUN_DISC, SUN_CORE, SUN_RAY, SUN_RAY2 = hx('#ffd966'), hx('#fff0a8'), hx('#ffe08a'), hx('#fff4c4')
SUN_HALO = (np.abs(np.hypot(XX - SUN_XY[0], YY - SUN_XY[1]) - 12.5) < 2.5) & (BAYF < 0.5)

def draw_sun(im, k, tau):
    if k <= 0.003: return
    ph = (round(tau * FPS) % round(SUN_PER * FPS)) / (SUN_PER * FPS)
    lay = im.copy(); a = np.array(lay)
    a[SUN_HALO] = (a[SUN_HALO] * 0.78 + np.array(SUN_DISC) * 0.22).astype(np.uint8)
    lay = Image.fromarray(a); d = ImageDraw.Draw(lay)
    cx, cy = SUN_XY
    for j in range(8):
        ang = j * math.pi / 4 - math.pi / 8 * 0
        s_ = math.sin(2 * math.pi * (ph + j / 8.0))
        L = 7 + int(round(1.0 * s_))
        r0 = 12
        x0, y0 = cx + math.cos(ang) * r0, cy + math.sin(ang) * r0
        x1, y1 = cx + math.cos(ang) * (r0 + L), cy + math.sin(ang) * (r0 + L)
        d.line([(round(x0), round(y0)), (round(x1), round(y1))], fill=SUN_RAY2 if s_ > 0.5 else SUN_RAY, width=2)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=SUN_DISC)
    d.ellipse([cx - 7, cy - 7, cx + 5, cy + 5], fill=SUN_CORE)
    d.rectangle([cx - 4, cy - 5, cx - 2, cy - 4], fill=(255, 255, 255))
    if k >= 0.999: im.paste(lay)
    else: im.paste(Image.blend(im, lay, k))

def sun_at(t):
    """strength: full 0-2.8 s, fades for the scan; returns faintly at 40.0 and is back to full by 43.5 (== frame 0)"""
    if t < 2.8: return 1.0
    if t < 3.2: return 1 - ease((t - 2.8) / 0.4)
    if t < 40.0: return 0.0
    if t < 41.0: return 0.45 * ease((t - 40.0) / 1.0)
    if t < 43.5: return lerp(0.45, 1.0, ease((t - 41.0) / 2.5))
    return 1.0

def pat_ticks(im, v, sway, t):
    """two tiny tap ticks above the patting hand at each hit (skin-on-skin pat needs the extra cue)"""
    for th in PAT_HITS:
        if th <= t < th + 0.12:
            d = ImageDraw.Draw(im)
            X, Y = v.T((160.0, 229.0)); X += sway[0]; Y += sway[1]
            for dx0, dy0, dx1, dy1 in ((-5, -1, -8, -4), (0, -3, 0, -7), (5, -1, 8, -4)):
                d.line([(X + dx0, Y + dy0), (X + dx1, Y + dy1)], fill=hx('#fff4e0'))
def floaters_b(d, T, z, tau):
    """scenes_gum.floaters minus the cell icon that sits where the B sun is (same phases for the others)"""
    for i, (fx, fy, kind, r) in enumerate(FLOATS):
        if i == 0: continue
        x, y = T((fx + math.sin(tau * 0.5 + i * 1.7) * 3, fy + math.cos(tau * 0.4 + i) * 4))
        if kind == 0:
            R = r * z
            d.ellipse([x - R, y - R * 0.85, x + R, y + R * 0.85], fill=hx('#132430'), outline=hx('#2c5868'), width=max(1, int(z)))
            d.ellipse([x - R * 0.35 + 1, y - R * 0.3, x + R * 0.35 + 1, y + R * 0.3], fill=hx('#24485a'))
        else:
            rot = tau * 0.3 + i
            at = [(x + math.cos(rot + k * 2.1) * 6 * z, y + math.sin(rot + k * 2.1) * 6 * z) for k in range(3)]
            for ax, ay in at: d.line([x, y, ax, ay], fill=hx('#2a4a5a'), width=max(1, int(z)))
            for ax, ay in at + [(x, y)]:
                rr_ = 2 * z
                d.ellipse([ax - rr_, ay - rr_, ax + rr_, ay + rr_], fill=hx('#3a6476'))

def body_view(z, c, expr, et, s, tau_bg, arms=None, streak=0.0, st=None, throb=0.0, sway=(0, 0), glow=0.0, red=0.0, hat=None,
              sun=0.0, t=0.0):
    """avatar view (hook + ending). s = scan line (world y); s <= S0 -> dressed avatar only (frame-0 path).
    B: tank-top variant, warm glow on the background only, the pixel sun (phase from tau_bg), pat tap ticks."""
    base = grid_world(z, c); v = View(z, c); T = v.T
    floaters_b(ImageDraw.Draw(base), T, z, tau_bg)
    cx, cy, sc = AV.anchor_from_cam(z, c)
    cx += sway[0]; cy += sway[1]
    def post(img):
        skin_red(img, red)
        if hat is not None: draw_hat(img, v, hat)
    def finish(img, body):
        out = compose(img, bd_body(tau_bg), grid=True)
        sun_glow(out, glow, keep=body)
        draw_sun(out, sun, tau_bg)
        pat_ticks(out, v, sway, t)
        return out
    if s <= S0:
        lay = AV.avatar_layers(cx, cy, sc, expr, 0.0, 0.0, et, TANK, arms=arms)
        base.paste(lay.front, (0, 0), lay.front)
        post(base)
        return finish(base, lay.body)
    layx = AV.avatar_layers(cx, cy, sc, expr, 0.0, 1.0, et, TANK, arms=arms)
    win = layx.window
    B0 = base.copy(); B0.paste(layx.back, (0, 0), layx.back)
    wy_row = (np.arange(LH) - LH / 2) / z + c[1]
    stages = {}
    if (wy_row < s - LAG_R).any():
        Xi = B0.copy(); d = ImageDraw.Draw(Xi); GR.spine_bone(d, v)
        a = np.array(Xi); GR.ribs_layer(a, v, win)
        stages['R'] = _masked(Image.fromarray(a), B0, win)
    if (wy_row < s - LAG_N).any():
        Xi = B0.copy(); GR.gut_section(Xi, v, dict(st, only_neigh=True), win); stages['N'] = _masked(Xi, B0, win)
    if (wy_row < s - LAG_G).any():
        Xi = B0.copy(); GR.gut_section(Xi, v, st, win)
        a = np.array(Xi); dimm(a, win, 0.8); stages['G'] = _masked(Image.fromarray(a), B0, win)
    out = np.array(B0)
    rows = np.zeros(LH, int)
    for k, L in enumerate((LAG_R, LAG_N, LAG_G)): rows[wy_row < s - L] = k + 1
    for k, key in ((1, 'R'), (2, 'N'), (3, 'G')):
        sel = rows == k
        if sel.any() and key in stages: out[sel] = stages[key][sel]
    Xim = Image.fromarray(out); Xim.paste(layx.front, (0, 0), layx.front)
    am, hm = AV.limb_masks(cx, cy, sc, arms)
    limb_bones(Xim, v, am | hm, wy_row < s - LAG_B, throb)
    if s < S1 + 40:
        Dim = base.copy()
        layd = AV.avatar_layers(cx, cy, sc, expr, 0.0, 0.0, et, TANK, arms=arms)
        Dim.paste(layd.front, (0, 0), layd.front)
        al = np.clip((s - wy_row) / 10.0, 0, 1)[:, None]
        pick = BAY < al
        o = np.array(Dim); xa = np.array(Xim); o[pick] = xa[pick]
        Xim = Image.fromarray(o)
        if S0 < s < S1 - 0.5:
            ys = int(round((s - c[1]) * z + LH / 2))
            x0, x1 = max(0, int(T((50, 0))[0])), min(LW, int(T((220, 0))[0]))
            a = np.array(Xim).astype(float)
            for dy, k in ((-3, 0.12), (-2, 0.22), (-1, 0.4), (1, 0.4), (2, 0.22), (3, 0.12)):
                y = ys + dy
                if 0 <= y < LH: a[y, x0:x1] = a[y, x0:x1] * (1 - k) + np.array(hx('#4ad8e8')) * k
            if 0 <= ys < LH: a[ys, x0:x1] = hx('#e8ffff')
            Xim = Image.fromarray(a.astype(np.uint8))
    post(Xim)
    if streak > 0:
        d = ImageDraw.Draw(Xim)
        for i in range(28):
            ang = i * 2.399
            r = (20 + (i * 37) % 90 + streak * 300) % 240 + 24
            ln = 4 + 26 * streak
            x0, y0 = LW / 2 + math.cos(ang) * r, LH / 2 + math.sin(ang) * r * 1.4
            x1, y1 = LW / 2 + math.cos(ang) * (r + ln), LH / 2 + math.sin(ang) * (r + ln) * 1.4
            d.line([x0, y0, x1, y1], fill=mix(P['bg'], P['white'], 0.25 + 0.5 * streak))
    return finish(Xim, layx.body)

def hook_expr(t):
    if t < 0.4: return "neutral"
    if t < 1.4: return "dozy"
    if t < 1.58: return "surprised"
    if t < 2.9: return "smile"
    return "curious"

def cam_hook(t):
    if t < 0.3 or t >= 3.0: return HOOK_Z, HOOK_C
    u = eio((t - 0.3) / 0.8) if t < 2.5 else 1 - eio((t - 2.5) / 0.5)
    return lerp(HOOK_Z, PUSH_Z, u), (135.0, lerp(HOOK_C[1], PUSH_C[1], u))

def glow_at(t):
    """B: background-only warm wash, peak 0.6 (alpha <= 0.15, brief flag 6); 0 on frame 0"""
    if t < 0.4 or t >= 2.8: return 0.0
    if t < 0.8: return 0.6 * ease((t - 0.4) / 0.4)
    if t < 1.4: return 0.6
    return 0.6 * (1 - ease((t - 1.4) / 1.35))

def sway_at(t):
    if not (0.45 <= t < 1.4): return (0, 0)
    return (int(round(1.2 * math.sin(2 * math.pi * (t - 0.45) / 1.15))), -1)

def hook_state(t):
    s = S0 if t < T_SC0 else lerp(S0, S1, min(1.0, eio((t - T_SC0) / (T_SC1 - T_SC0)) * 0.4 + 0.6 * (t - T_SC0) / (T_SC1 - T_SC0)))
    streak = 0.0
    if t <= T_DV0: z, c = cam_hook(t)
    else:
        u = (t - T_DV0) / (T_FLASH - T_DV0)
        e = ease(min(1.0, u * 1.5))
        z = HOOK_Z + (DIVE_Z - HOOK_Z) * u ** 2; c = (lerp(HOOK_C[0], DIVE_TO[0], e), lerp(HOOK_C[1], DIVE_TO[1], e))
        streak = max(0.0, u - 0.2) / 0.8
    return z, c, s, streak

def sc_hook(t):
    z, c, s, streak = hook_state(t)
    return body_view(z, c, hook_expr(t), t, s, t, arms=hook_arms(t), streak=streak, st=GR.fed_state(t),
                     throb=throb_at(t), sway=sway_at(t), glow=glow_at(t), sun=sun_at(t), t=t)

def tau_end(t): return round((t - (TOTAL - 1 / FPS)) * FPS) / FPS        # == 0 on the last frame (== frame 0)

def out_state(t):
    lt = t - 37.0
    if lt < 0.42:
        e = eio(lt / 0.42)
        z = math.exp(lerp(math.log(DIVE_Z), 0.0, e)); c = (lerp(DIVE_TO[0], HOOK_C[0], e), lerp(DIVE_TO[1], HOOK_C[1], e))
    else: z, c = HOOK_Z, HOOK_C
    if lt < 0.4: s = S1 + 40
    elif lt < 2.2: s = lerp(S1 + 40, S0, eio((lt - 0.4) / 1.8))
    else: s = S0
    if t < 39.2: expr = "relieved"
    elif t < 40.2: expr = "smile"
    elif t < 40.9: expr = "curious"
    elif t < 42.7: expr = "smug"
    elif t < 43.45: expr = "smile"
    else: expr = "neutral"
    return z, c, s, expr

def red_at(t):
    """B clock (mini-map bubble): follows the re-timed alarm and peel scenes"""
    if t < 21.5: return 0.0
    if t < 29.0: return 0.95 * ease((amap("alarm", t) - 22.6) / 3.6)
    if t < 33.0: return 0.95
    if t < 37.0: return 0.95 - 0.8 * ease((amap("peel", t) - 32.6) / 3.0)
    return 0.0

def end_red(t): return 0.55 * (1 - ease((t - 37.0) / 3.0)) if t < 40.0 else 0.0

def end_glow(t):
    if t < 40.7 or t >= 43.0: return 0.0
    return 0.6 * ease((t - 40.7) / 0.4) * (1 - ease((t - 42.7) / 0.3))

def sc_out(t):
    z, c, s, expr = out_state(t)
    arms = hat_arms(t) if t < 43.6 else None
    hs = hat_state(t)
    return body_view(z, c, expr, t, s, tau_end(t), arms=arms, st=GR.fed_state(t), red=end_red(t), hat=hs, glow=end_glow(t),
                     sun=sun_at(t), t=t)

# ============================== compositor ==============================
def draw_lo(name, lt, tB):
    """lt = scene-local time on the A clock (reused scene drawing); tB = global B time (mini-map, cameo)"""
    t = lt + START[name]
    info = {}
    if name == "hook":
        if t < T_FLASH: return sc_hook(t), info
        v = View(DIVE_Z, DIVE_TO)
        im, _ = forearm_xray(v, t)
        im = compose(fade_top(im), GRID_A, grid=True)
        info['v'] = v; draw_mini(im, tB); return im, info
    if name in ("end", "settle"): return sc_out(t), info
    if name == "rays":
        im, v, kind = sc_rays(lt); info['kind'] = kind
    elif name == "dna": im, v = sc_dna(lt)
    elif name == "selfdestruct": im, v = sc_selfdestruct(lt)
    elif name == "alarm": im, v = sc_alarm(lt)
    elif name == "twist": im, v = sc_twist(lt)
    elif name == "peel": im, v = sc_peel(lt)
    info['v'] = v
    draw_mini(im, tB)
    draw_cameo(im, tB)
    return im, info

def one(text, col, sz=LBIG): return [[(text, sz, col)]]

def label_set(name, lt, info):
    """labels as (alpha, draw(D)): each fades in after its scene's wipe and out before its object leaves"""
    v = info.get('v')
    out = []
    t = START[name] + lt
    def add(t_on, t_off, *args, fade=0.25, **kw):
        a = min(ease((t - t_on) / 0.25), ease((t_off - t) / fade))
        if a > 0.01: out.append((a, lambda D: lab(D, *args, **kw)))
    WT = (lambda q: v.T(q)) if v is not None else None
    if name == "rays" and info.get('kind') == "skin":
        uc = hx('#d8c4ff')
        add(7.6, 10.9, one("UV LIGHT", uc), 620, 420, WT((92.0 - 0.26 * 25, 140.0 - 0.966 * 25)), uc)          # B review: plates in the dark sky
        kc = hx('#ffd8c8')
        add(8.6, 10.9, pl2("SKIN CELLS", "KERATINOCYTES", kc), 300, 560, WT((104.0, 210.0)), kc)
    elif name == "dna":
        cc = hx('#e6eefa'); dc = hx('#ffb080')
        add(12.95, 15.8, one("DNA", cc), 560, 452, (167.0, 189.5), cc, src=(640, 530))
        add(14.1, 15.8, pl2("GLUED LETTERS", "THYMINE DIMER", dc), 420, 1418, (123.6, 248.5), dc,
            src=(462, 1406), via=[(462, 994)])
    elif name == "selfdestruct":
        sc_ = hx('#ff9fc4')
        c0, c2 = SB_CELLS[0], SB_CELLS[2]
        c1 = SB_CELLS[1]                                                    # B review: plate in the sky, shallow cell
        add(19.15, 20.85, one("SUNBURN CELL", sc_), 470, 430, WT((c1[2], c1[3] + 2)), sc_)
        add(19.55, 20.85, [[("SELF-DESTRUCT", LSM, sc_)], [("APOPTOSIS", LSM, mix(sc_, P['dim'], 0.3))]], 650, 1300, WT((c2[2], c2[3] + 2)), sc_)
    elif name == "alarm":
        yc = YEL; rc = hx('#ff8a7a')
        add(21.7, 27.8, one("ALARM SIGNALS", yc, LSM), 480, 470, WT((ALARM_HOT[0], ALARM_HOT[1] + 1.0)), yc)
        add(22.9, 27.8, pl2("BLOOD VESSELS", "CAPILLARIES", rc), 360, 1380, WT((PAPS[5] - 2.2, 224.0)), rc)
    elif name == "peel":
        fc = hx('#fff4e0')
        add(33.5, 36.25, pl2("PEELING", "SHEDDING", fc), 420, 452, WT((119.0, 168.0)), fc)
    return out

def render_scene(i, ltB):
    """ltB = local time on the B clock; the scene content runs on A's clock through amap"""
    name = SCN[i][0]
    tB = SCN[i][1] + ltB
    t = amap(name, tB)
    lt = t - START[name]
    im, info = draw_lo(name, lt, tB)
    big = None
    if name == "hook" and t >= T_FLASH:
        st_ = (t - T_FLASH) / 0.35
        if st_ < 1:
            z = lerp(1.6, 1.0, 1 - (1 - st_) ** 2)
            bw, bh = LW / z, LH / z
            l = max(0.0, min(LW - bw, (LW - bw) / 2)); tp = max(0.0, min(LH - bh, (LH - bh) / 2))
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

def frame(t):
    if AV.avatar_sprite.cache_info().currsize > 40: AV.avatar_sprite.cache_clear(); _orig_sprite.cache_clear()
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
            D.rectangle([0, yl + 4, W, yl + 7], fill=hx('#ffd8a0'))
            big = prev
    elif name in DISSOLVE_IN and lt < 0.4:
        pn, pa, pb = SCN[i - 1]
        prev = np.array(render_scene(i - 1, pb - pa + lt))
        u = ease(lt / 0.4)
        m = np.repeat(np.repeat(BAYER4[(YY // 2) % 4, (XX // 2) % 4] < u, SC, 0), SC, 1)
        prev[m] = np.array(big)[m]
        big = Image.fromarray(prev)
    D = ImageDraw.Draw(big); D.fontmode = "1"
    draw_hud(D, t)
    draw_meter(D, t)
    draw_step(D, t)
    draw_captions(D, t)
    return big

# timing hooks for the audio script (global seconds)
def wipe_times(): return [START_B[n] for n in WIPE_IN]
def sb_pop_times(): return [bmap("selfdestruct", c[4] + 1.2) for c in SB_CELLS[:4]]
def flake_times(): return [bmap("peel", f[2]) for f in FLAKES]
