"""09 Sweat has no smell, 45 s: scenes, timeline, overlays, frame(t).
Copied from the 08 trio (scenes_bruise.py): caption / hook-on-frame-0 / chip / loop pop-in code, WMI patch, body_view idea.
Anatomy: out/sweat/anatomy_brief.md (front view, person's left = viewer's right; the raised arm is the avatar's LEFT arm,
side "R" in avatar.py). avatar.py / lib.py untouched: head tilt, shrug, lean, open hand, the bare-skin scan layer, the armpit
hollow with its hairs and the extra expressions are runtime-only (this process). kit.py gained cell_interior() (new name only).
Coordinate spaces:
  * avatar world (hook / end), View(z, c) + avatar.anchor_from_cam.
  * AX: vertical cut through armpit skin (brief sec. 2): surface y 128, epidermis to 150, dermis to 262, fat below. Cooling
    (eccrine) coil (92, 242) with its own pore; hair follicle opening at x 215; armpit (apocrine) coil (323, 268).
  * SF: side close-up of the skin surface + one hair, where the bacteria live (beats 4, 8 exit, 9).
  * DR: inside one droplet of thick sweat (beat 5).    * BC: inside one bacterium (beats 6-8), drawn by kit.cell_interior.
  * screen space: molecules and enzymes (drawn far too big on purpose, brief answer 3), chips, labels."""
import platform as _platform
def _no_wmi(*a): raise OSError("WMI query skipped")
_platform._wmi_query = _no_wmi      # this machine's WMI service hangs; scipy's import asks it for the CPU arch (process-local)
from lib import *
import os
import scenes_stomachgrowl as GR
import scenes_breath2 as B2                                # rib / lung / heart polygons only, until body.py exists
import avatar as AV
from functools import lru_cache
from kit import (YY, XX, BAY, BAYER4, compose, erode, fade_top, BAYF, lab, grid_world, _masked, View, shade4, dimm, hsh,
                 pl2, LBIG, LSM, fg_particles, vor2, paint, blend_px, Cells, speckle, cell_interior)
from scenes_gum import bd_body, BODY_FILL, BODY_LINE       # body outline: still in the old file until body.py

TOTAL = 45.0
SCN = [("hook", 0.0, 4.6), ("cool", 4.6, 8.6), ("thick", 8.6, 12.6), ("crowd", 12.6, 16.6), ("wrapped", 16.6, 20.6),
       ("gate", 20.6, 24.6), ("snip", 24.6, 28.6), ("free", 28.6, 32.6), ("twist", 32.6, 36.4), ("end", 36.4, 44.0),
       ("settle", 44.0, 45.0)]
WIPE_IN = {"cool", "thick", "crowd", "wrapped", "snip", "free", "twist", "end"}   # slice wipes; wrapped->gate = dither dive
WIPE, DISS = 0.5, 0.4
START = {n: a for n, a, _ in SCN}
YEL = hx('#ffd84a')
ALT = os.environ.get("SWEAT_ALT") == "1"      # unused first wording for the `wrapped` scene only (out/sweat_alt.mp4); default = the "secret" caption the owner chose
def ramp(*h): return tuple(hx(c) for c in h)
def logz(a, b, u): return math.exp(lerp(math.log(a), math.log(b), u))
def sstep(e0, e1, x): x = np.clip((np.asarray(x, float) - e0) / (e1 - e0), 0, 1); return x * x * (3 - 2 * x)
def lerp2(p, q, u): return (lerp(p[0], q[0], u), lerp(p[1], q[1], u))
def keyed(keys, t):
    """[(t, v0, v1, ...)] -> eased tuple"""
    if t <= keys[0][0]: return keys[0][1:]
    for k0, k1 in zip(keys, keys[1:]):
        if t < k1[0]:
            u = ease((t - k0[0]) / (k1[0] - k0[0])); return tuple(lerp(a, b, u) for a, b in zip(k0[1:], k1[1:]))
    return keys[-1][1:]
def cam_keys(keys, t):
    """[(t, z, cx, cy)] -> (z, (cx, cy)); zoom eased in log space"""
    lz, cx, cy = keyed([(k[0], math.log(k[1]), k[2], k[3]) for k in keys], t)
    return math.exp(lz), (cx, cy)

# ============================== palette (brief sec. 10) ==============================
SKIN_R = ramp('#4a2630', '#c27a62', '#e6a483', '#f6c49f', '#ffe0c0')
CORN_R = ramp('#a8806a', '#c9a38c', '#d8b8a0', '#ecd0b8', '#f6e2d0')
GRAN_R = ramp('#a05a56', '#c08078', '#d4988c', '#e6b0a0', '#f2c6b6')
SPIN_R = ramp('#a85f5c', '#c97d78', '#e39a8f', '#f2b3a2', '#f8c8b8')
BAS_R = ramp('#8e4a48', '#a85a54', '#c97d78', '#dc9488', '#efab9a')
NUC_R = ramp('#4a2a30', '#6a3a44', '#804a52', '#945a60', '#a87276')          # warm plum (never violet)
DERM_R = ramp('#7a3038', '#a94f50', '#c4685e', '#d07a6a', '#d9826f')
COLL_R = ramp('#a8605a', '#d0907e', '#e0a894', '#ecbca8', '#f0c4b0')
FAT_R = ramp('#a88a48', '#c8b070', '#d8c480', '#e8d898', '#f4e8b8')
ECC_R = ramp('#6a3a30', '#b08a68', '#d0ac88', '#e8c9a8', '#f6e2c8')
APO_R = ramp('#6a4a28', '#b89060', '#d8b480', '#f2d6a8', '#fff0c8')
SWT_R = ramp('#5a98a8', '#a8e0f0', '#c0ecf8', '#d8f4ff', '#ffffff')
CRM_R = ramp('#a88a5c', '#d8c090', '#f3e2c0', '#fff4d6', '#fffdf2')
HAIR_R = ramp('#1a100c', '#2e201a', '#3a2a22', '#5a4034', '#7a5a48')
OIL_R = ramp('#8a6a34', '#d8b868', '#e6c87a', '#f0d890', '#fff0b8')
COC_R = ramp('#0f4a48', '#1f8a7a', '#35b08e', '#4fd0a0', '#a8f0b0')
ROD_R = ramp('#0f4650', '#1f8078', '#3aa890', '#6ad8b0', '#b8f6d0')
CYT_R = ramp('#0c2a2c', '#123a3c', '#174448', '#1d4f52', '#245e5e')
RIB1_R = ramp('#123e40', '#3a8a86', '#4fa8a0', '#6cc0b4', '#8fd8c8')
RIB2_R = ramp('#10383a', '#2f726e', '#3f8e88', '#52a69c', '#74c2b4')
CURL_R = ramp('#4a4410', '#7a7018', '#b8aa28', '#e0d050', '#fff6a0')
SULF_R = ramp('#a87a10', '#d09a1c', '#ffd23a', '#ffe070', '#fff2a0')
CYS_R = ramp('#7a3a68', '#a8508c', '#d878b8', '#ec9cd0', '#ffd0ec')
GLY_R = ramp('#9a5a88', '#c884b0', '#f0b0d8', '#f8cce6', '#ffffff')
PEP_R = ramp('#6a4010', '#b8702a', '#e89a40', '#ffc878', '#ffe8b8')
LYA_R = ramp('#5a1a30', '#a83a60', '#e0608a', '#ff9ab8', '#ffd0de')
GAT_R = ramp('#1a2060', '#4a5ab0', '#7a8ae0', '#a8b4ff', '#d4dcff')
GATB_R = ramp('#1a2060', '#3c4a98', '#6a78cc', '#94a2f2', '#c4ccff')
BONE_R = ramp('#6a5f48', '#bfae8a', '#d9c9a0', '#e8dcc0', '#f6ecd0')
GLOWC, PLP = hx('#ffd070'), hx('#f0e8ff')
ART, RBC = hx('#a8283a'), hx('#e0404a')
TC = AV.VARIANTS["A"]['top_c']; SK = AV.VARIANTS["A"]['skin']; HA = AV.VARIANTS["A"]['hair']
GRID_A = np.array(grid_bg())

# ============================== runtime expressions (avatar.py untouched) ==============================
AV.EYES.setdefault("side_r", [row[::-1] for row in AV.EYES["side"]])        # pupils to the viewer's RIGHT (the armpit)
for _k, _v in dict(ah_ha=("open", "raised", "grin", 0, 0.0, False), alert=("wide", "flat", "press", 0, 0.0, False),
                   sniff=("side_r", "det", "o_small", 0, 0.0, False), glance_r=("side_r", "flat", "smile", 0, 0.0, False),
                   fond_r=("side_r", "soft", "grin", 0, 0.0, False), shrug=("open", "raised", "press", 0, 0.0, False),
                   puzzled2=("side_r", "raised", "press", 0, 0.0, False), yuck=("squeeze", "tense", "wavy", 0, 0.12, False)).items():
    AV.EXPRESSIONS.setdefault(_k, _v)
for _e in ("puzzled", "puzzled2", "alert", "curious", "relieved", "smile", "ah_ha"):
    AV.EXPRESSIONS.setdefault(_e + "_blink", ("closed",) + AV.EXPRESSIONS[_e][1:])

# ============================== runtime avatar pose layer ==============================
# variant string "A;tilt;shrug;lean;hand": tilt = whole-head shift, 0.4 px per unit (+ = toward the viewer's right, the
# raised arm; the neck leans with it), shrug = shoulders + arms up by n px while the head stays, lean = whole upper body sheared n px to the viewer's LEFT at
# head height, hand = 1 opens the raised hand (fingers). Plain "A" + arms None is avatar.py's own sprite, untouched (frame 0).
_orig_sprite = AV.avatar_sprite
HEM = 336
FOREARM = [(252, 184), (236, 128)]
def pose_key(tilt=0, shrug=0, lean=0, hand=0):
    k = tuple(int(round(x)) for x in (tilt, shrug, lean, hand))
    return "A" if k == (0, 0, 0, 0) else "A;%d;%d;%d;%d" % k

def _shift_rows(arr, dx):
    """row y moves right by dx[y]"""
    h, w = arr.shape[:2]
    src = np.arange(w)[None, :] - np.asarray(dx)[:, None]
    ok = (src >= 0) & (src < w)
    o = arr[np.arange(h)[:, None], np.clip(src, 0, w - 1)].copy(); o[~ok] = 0
    return o

def _shift_cols(arr, dy):
    h, w = arr.shape[:2]
    src = np.arange(h)[:, None] - np.asarray(dy)[None, :]
    ok = (src >= 0) & (src < h)
    o = arr[np.clip(src, 0, h - 1), np.arange(w)[None, :]].copy(); o[~ok] = 0
    return o

def _edge(m): return m & ~AV._erode(m)

def _fingers(hx_, hy_, ex, ey):
    """open hand: palm blob stays, 4 fingers fan out along the forearm direction, thumb toward the head"""
    L = math.hypot(hx_ - ex, hy_ - ey) or 1.0; ux, uy = (hx_ - ex) / L, (hy_ - ey) / L; px_, py_ = -uy, ux
    im = Image.new("L", (AV.WW, AV.WH)); d = ImageDraw.Draw(im)
    for k, (o, ln) in enumerate(((-5.0, 11.5), (-1.7, 14.0), (1.7, 13.5), (5.0, 10.5))):
        b = (hx_ + px_ * o * 0.85, hy_ + py_ * o * 0.85)
        e = (hx_ + px_ * o * 1.65 + ux * ln, hy_ + py_ * o * 1.65 + uy * ln)
        d.line([b, e], fill=255, width=4); d.ellipse([e[0] - 1.6, e[1] - 1.6, e[0] + 1.6, e[1] + 1.6], fill=255)
    sg = -1 if px_ > 0 else 1
    e = (hx_ + sg * px_ * 11.5 + ux * 3.5, hy_ + sg * py_ * 11.5 + uy * 3.5)
    d.line([(hx_ + sg * px_ * 4, hy_ + sg * py_ * 4), e], fill=255, width=4); d.ellipse([e[0] - 1.5, e[1] - 1.5, e[0] + 1.5, e[1] + 1.5], fill=255)
    return np.array(im) > 0

def _far(side): return (side, 420 if side == "R" else -150, 192, 480 if side == "R" else -210, 192, 0)
_Yw, _Xw = AV.YY, AV.XX
_TORW = AV._pmask(AV.torso_poly(0.0))

def limb_field(arm):
    """one tapered arm (shoulder r 10 -> elbow 7.6 -> wrist 6.4): masks (sleeve, hand, cuff) + light value 0..1 (lit from the
    top-left across each bone, so the arm keeps its form in any pose)"""
    side, ex, ey, hx_, hy_ = arm[:5]
    sx, sy = AV.SHOULDER[side]; sx += -1.5 if side == "R" else 1.5
    L = math.hypot(hx_ - ex, hy_ - ey) or 1.0; ux, uy = (hx_ - ex) / L, (hy_ - ey) / L
    wx, wy = hx_ - ux * 7.5, hy_ - uy * 7.5
    m = np.zeros(_Xw.shape, bool); v = np.full(_Xw.shape, 0.5); best = np.full(_Xw.shape, 9.0); cuff = np.zeros(_Xw.shape, bool)
    for (x0, y0, r0), (x1, y1, r1) in (((sx, sy, 10.0), (ex, ey, 7.6)), ((ex, ey, 7.6), (wx, wy, 6.4))):
        dx, dy = x1 - x0, y1 - y0; LL = dx * dx + dy * dy or 1.0
        u = np.clip(((_Xw - x0) * dx + (_Yw - y0) * dy) / LL, 0, 1)
        ox, oy = _Xw - (x0 + u * dx), _Yw - (y0 + u * dy); r = r0 + (r1 - r0) * u
        q = np.hypot(ox, oy) / r; c = (q < 1) & (q < best); best = np.where(q < best, q, best)
        m |= q < 1; v = np.where(c, 0.5 - 0.42 * (0.5 * ox + 0.86 * oy) / r, v)
        if r1 == 6.4: cuff = (q < 1) & (u * math.sqrt(LL) > math.sqrt(LL) - 5.5)
    hand = AV._emask((hx_ - 6.5, hy_ - 7, hx_ + 6.5, hy_ + 7)) & ~m
    vh = 0.5 - 0.42 * (0.5 * (_Xw - hx_) + 0.86 * (_Yw - hy_)) / 7.0
    return m, hand, cuff, np.where(hand, vh, v)

@lru_cache(maxsize=96)
def _sprite_p(variant="A", expr="neutral", breath=0.0, t=0.0, arms=None):
    if ";" not in variant and arms is None: return _orig_sprite(variant, expr, breath, t)
    tilt, shrug, lean, hand = (int(x) for x in variant.split(";")[1:]) if ";" in variant else (0, 0, 0, 0)
    far = tuple(_far(a[0]) for a in arms) if arms is not None else None
    S = _orig_sprite("A", expr, breath, t, far) if arms is not None else _orig_sprite("A", expr, breath, t)
    rgb, ghost = S.rgb.copy(), S.ghost.copy()
    body, below, win, head, seam, gsil = (m.copy() for m in (S.body, S.below, S.win, S.head, S.seam, S.gsil))
    if arms is not None:
        # avatar.py's 14-px tube arm leaves a round cap on the chest and a straight armhole: erase it and repaint shoulder,
        # sleeve, cuff, wrist and hand as ONE tapered shape that grows out of the torso (07 / 06 lessons)
        top = _TORW & (_Yw < HEM); vt = 0.55 - 0.38 * AV._run_nx(top)
        for a_ in arms:
            stub = np.hypot(_Xw - AV.SHOULDER[a_[0]][0], _Yw - AV.SHOULDER[a_[0]][1]) < 26
            stub &= (_Xw > 176) if a_[0] == "R" else (_Xw < 94)
            out_ = ((_Xw > 203) if a_[0] == "R" else (_Xw < 67)) & (_Yw > 176) & (_Yw < 208) & ~_TORW
            for m in (body, below, win, gsil, seam): m[out_] = False
            rgb[out_] = 0; ghost[out_] = 0
            fix = stub & top
            rgb[fix] = np.array(TC, np.uint8)[AV._tones(vt)[fix]]; rgb[fix & _edge(top)] = TC[0]
            body |= fix; below |= fix; win |= fix; gsil |= fix; ghost[fix] = BODY_FILL; ghost[fix & _edge(_TORW)] = BODY_LINE
        for a_ in arms:
            side = a_[0]; am, hm, cuff, v = limb_field(a_)
            fg = np.zeros_like(hm)
            if hand and side == "R": fg = _fingers(a_[3], a_[4], a_[1], a_[2]) & ~am
            full = hm | fg; am &= ~head
            k = sstep(184, 203, _Xw) if side == "R" else sstep(86, 67, _Xw)
            vv = np.where(_TORW, vt * (1 - k) + v * k, v)
            up = a_[2] < 214                                              # arm raised: no armhole line across the shoulder
            rgb[am] = np.array(TC, np.uint8)[AV._tones(vv)[am]]
            ci = cuff & am; rgb[ci] = TC[1]; rgb[ci & ((_Xw + _Yw) % 3 == 0)] = mix(TC[1], TC[0], 0.5)
            rgb[ci & AV._shift(am & ~cuff, 0, -1 if a_[4] < a_[2] else 1) & ~_edge(am)] = TC[0]
            rgb[full] = np.array(SK, np.uint8)[AV._tones(v)[full]]
            un = am | full | body
            ed = (am | full) & ((_edge(un)) | (_edge(am) & ~_TORW) | (_edge(full) & ~am))
            if not up: ed |= _edge(am) & (_Yw > 208)
            rgb[ed & am] = TC[0]; rgb[ed & full] = SK[0]
            inside = am & _TORW & ~ed & _edge(_TORW); rgb[inside] = np.array(TC, np.uint8)[AV._tones(vv)[inside]]
            if up:                                                        # cloth folds at the armpit, soft shoulder seam
                im = Image.fromarray(rgb); d = ImageDraw.Draw(im); X_ = (lambda x: x) if side == "R" else (lambda x: 270 - x)
                d.line([(X_(202), 201), (X_(196), 205), (X_(189), 206)], fill=TC[0]); d.line([(X_(201), 204), (X_(196), 209)], fill=TC[0])
                d.line([(X_(190), 184), (X_(192), 191), (X_(191), 198)], fill=TC[1])
                rgb = np.array(im)
            pm = am | full
            body |= pm; below |= pm; gsil |= pm; win &= ~pm; head &= ~pm; seam &= ~pm
            ghost[pm] = BODY_FILL; ghost[pm & _edge(body)] = BODY_LINE
    hdx, hdy = int(round(tilt * 0.4)), (2 if tilt > 4 else (-1 if tilt < -4 else 0))      # the head moves as one piece: no shear, clean face
    x0, _, x1, _ = AV.NECK_BOX
    lo = [rgb.copy(), ghost.copy(), below.copy(), win.copy(), seam.copy(), gsil.copy()]
    lo[0][~below] = 0
    nk = np.zeros_like(body); nk[140:167, x0:x1 + 1] = True; nk &= below
    if hdx or shrug:
        lo[0][nk] = 0
        for m in (lo[2], lo[3], lo[5]): m[nk] = False
        for y in range(146, 167):                                          # the neck leans from the collar up to the jaw (always joined)
            o = int(round(hdx * (167 - y) / 15.0)) if y > 152 else hdx
            sl = slice(x0 + o, x1 + o + 1)
            lo[0][y, sl] = S.rgb[166, x0:x1 + 1] if y >= 160 + hdy + shrug else SK[1]
            lo[0][y, x0 + o] = lo[0][y, x1 + o] = SK[0]
            lo[1][y, sl] = BODY_FILL; lo[1][y, x0 + o] = lo[1][y, x1 + o] = BODY_LINE
            for m in (lo[2], lo[3], lo[5]): m[y, sl] = True
    if shrug:
        src = np.arange(AV.WH); src[:322] = np.minimum(np.arange(322) + shrug, 321)
        lo = [x[src] for x in lo]
    hi = [rgb.copy(), head.copy()]; hi[0][~head] = 0
    if hdx or hdy: hi = [AV._shift(hi[1], hdx, hdy) if x.ndim == 2 else _shift_rows(_shift_cols(x, np.full(AV.WW, hdy)), np.full(AV.WH, hdx)) for x in hi]
    rgb, ghost, below, win, seam, gsil = lo
    head = hi[1]; rgb[head] = hi[0][head]
    below &= ~head; win &= ~head; gsil |= head; body = below | head
    ghost[head] = BODY_FILL; ghost[_edge(head)] = BODY_LINE
    out = [rgb, ghost, body, below, win, head, seam, gsil]
    if lean:
        yy = np.arange(AV.WH); dx = -np.round(lean * np.clip(HEM - yy, 0, None) / 246.0).astype(int)
        out = [_shift_rows(x, dx) for x in out]
    return AV.Sprite(*out)
AV.avatar_sprite = _sprite_p                                            # runtime only (this process)

def wpt(q, shrug=0.0, lean=0.0):
    """avatar world point -> where the posed sprite draws it"""
    x, y = q
    if y < 322: y -= shrug
    return (x - lean * max(0.0, HEM - y) / 246.0, y)

# ---- warm x-ray ghost (no navy inside the body: 08 lesson) ----
GH_MAP = [(BODY_FILL, hx('#2a1618')), (BODY_LINE, hx('#b08070')), (AV.SEAM, mix(hx('#b08070'), hx('#2a1618'), 0.45))]
def _warm(L):
    out = []
    for im in (L.back, L.front):
        a = np.array(im); rgb = a[..., :3]
        for src, dst in GH_MAP:
            m = (rgb == np.array(src, np.uint8)).all(-1); rgb[m] = dst
        out.append(Image.fromarray(a, "RGBA"))
    return L._replace(back=out[0], front=out[1])

# ---- arm poses ----
ARM_W = (252.0, 184.0, 236.0, 128.0)                                    # brief sec. 1: high-elbow "W" pose
SHO = AV.SHOULDER["R"]
def _polar(p, q): return math.atan2(q[1] - p[1], q[0] - p[0]), math.hypot(q[0] - p[0], q[1] - p[1])
_HA = ((204.0, 258.0), (206.0, 318.0))                                  # hanging
def arm_pose(u, wave=0.0):
    """u 0 = hanging, 1 = W pose: the arm swings out and up about the shoulder, then the elbow folds the hand up (the forearm
    is foreshortened while it swings past the viewer, so it never leaves the frame)"""
    a0, l0 = _polar(SHO, _HA[0]); a1, l1 = _polar(SHO, ARM_W[:2])
    b0, m0 = _polar(_HA[0], _HA[1]); b1, m1 = _polar(ARM_W[:2], ARM_W[2:])
    u1 = ease(min(1.0, u * 1.15)); u2 = ease(max(0.0, (u - 0.1) / 0.9))
    a, l = lerp(a0, a1, u1), lerp(l0, l1, u1)
    b, m = lerp(b0, b1, u2) + wave, lerp(m0, m1, u2) * (1 - 0.84 * math.sin(math.pi * u2) ** 1.5)
    ex, ey = SHO[0] + l * math.cos(a), SHO[1] + l * math.sin(a)
    return (("R", ex, ey, ex + m * math.cos(b), ey + m * math.sin(b), 0),)
ARM_L_SHRUG = ("L", 58, 246, 43, 284, 0)                                 # shrug: the free hand turns out
def arm_l(u): return ("L", lerp(66, ARM_L_SHRUG[1], u), lerp(258, ARM_L_SHRUG[2], u), lerp(64, ARM_L_SHRUG[3], u), lerp(318, ARM_L_SHRUG[4], u), 0)

# ---- the bare-skin scan layer: hoodie peeled, plain skin, armpit hollow with a few hairs (brief sec. 1) ----
APEX = (201.0, 199.0); PIT = (207.0, 203.0)
@lru_cache(maxsize=4)
def skin_sprite(arms):
    """world rgb + mask of the bare upper body in this pose (torso, neck, arms one seamless shape), hollow + hairs drawn in"""
    tor = _TORW & (_Yw < HEM)
    neck = np.zeros_like(tor); x0, y0, x1, y1 = AV.NECK_BOX; neck[y0:y1 + 1, x0:x1 + 1] = True
    v = 0.60 - 0.30 * AV._run_nx(tor | neck)
    allm = tor | neck
    da = AV._pmask([(x, y) for x, y in AV.ARM_R]) | AV._pmask(AV.HAND_R); dl = da[:, ::-1]; dl = np.roll(dl, 1, axis=1)
    sides = {a_[0] for a_ in arms}
    for sd, m in (("R", da), ("L", dl)):
        if sd not in sides: allm = allm | m; v = np.where(m & ~tor, 0.6 - 0.42 * AV._run_nx(m), v)
    for a_ in arms:
        am, hm, _, va = limb_field(a_); m = am | hm
        k = sstep(184, 203, _Xw) if a_[0] == "R" else sstep(86, 67, _Xw)
        v = np.where(m, np.where(tor, v * (1 - k) + va * k, va), v); allm = allm | m
    web = AV._pmask([(194, 190), (231, 189), (229, 194), (219, 198), (212, 202.5), (206.5, 209), (202, 219), (199, 230), (193, 230)])
    v = np.where(web & ~allm, 0.5, v); allm = allm | web
    d = np.hypot((_Xw - APEX[0] - 3) / 1.15, _Yw - APEX[1] - 3)
    v = np.where(allm & (d < 13) & (_Yw > 193), np.minimum(v, 0.16 + d / 21.0), v)            # the hollow: shaded toward the apex
    cv = AV._Canvas(); cv.paint(allm, SK, v); cv.outline()
    im = Image.fromarray(cv.rgb); dr = ImageDraw.Draw(im)
    dr.line([(203, 197), (209, 194.5), (217, 193), (226, 191)], fill=SK[3])                  # lit arm-side fold
    dr.line([(198, 199), (194, 206), (193, 215)], fill=SK[1])                                 # chest-side fold
    dr.line([(188, 183), (191, 189), (190, 196)], fill=SK[1])                                 # deltoid edge
    for sg in (1, -1): dr.line([(135 + sg * 6, 181), (135 + sg * 22, 180), (135 + sg * 40, 184)], fill=SK[1])     # collar bones
    return np.array(im), allm

def _pit_hairs():
    rr = random.Random(5); out = []
    for k in range(19):                                                   # short curly hairs along the fold (world coords)
        f = (k - 9) / 9.0; x, y = PIT[0] - 2 + f * 6.5 + rr.uniform(-1.3, 1.3), PIT[1] - 2.0 - f * 4.0 + rr.uniform(-2.0, 2.0)
        an = 1.0 + rr.uniform(-0.7, 0.7); L = rr.uniform(3.0, 5.2); bd = rr.uniform(0.4, 1.0) * rr.choice((-1, 1))
        out.append(([(x + L * w * math.cos(an + bd * w), y + L * w * math.sin(an + bd * w)) for w in np.linspace(0, 1, 7)], k % 4))
    return out
PIT_HAIRS = _pit_hairs()
def draw_pit_hairs(o, v, m):
    lay = Image.fromarray(o); d = ImageDraw.Draw(lay); w = max(1, int(round(v.z * 0.30)))
    for pts, k in PIT_HAIRS:
        P_ = v.P(pts)
        if v.z > 2.5: d.line([(x + w * 0.6, y + w * 0.6) for x, y in P_], fill=SK[1], width=w, joint="curve")
        d.line(P_, fill=hx('#5a4034') if k == 0 else hx('#3a2a22') if k < 3 else hx('#2a1c16'), width=w, joint="curve")
    b = np.array(lay); o[m] = b[m]

# ============================== captions (global time, exactly the beat sheet) ==============================
H1 = ["Fresh sweat has no smell.", "So who made the **stink?**"]
CAPS = [(0.0, 3.72, H1),                                                  # gone before the dive pushes the face and sun under it
        (4.9, 8.5, ["**Suspect 1** of 3: cooling sweat.", "Mostly water. No smell."]),
        (8.9, 12.5, ["**Suspect 2** of 3: thick armpit", "sweat. No smell either."]),          # line break rebalanced
        (12.9, 16.5, ["But your skin has tenants.", "**Suspect 3** of 3: bacteria."]),
        (16.9, 20.5, ["Thick sweat hides a **secret.**", "Who can open it?"] if not ALT else
                     ["The thick sweat hides wrapped", "smells. Who can unwrap them?"]),
        (20.9, 24.5, ["**Step 1** of 3: a bacterium", "pulls one package in."]),
        (24.9, 28.5, ["**Step 2:** an enzyme snips off", "one end of the tag."]),
        (28.9, 32.5, ["**Step 3:** a second enzyme", "pops the smell **free.**"]),
        (32.9, 36.3, ["The smell came **wrapped up.**", "Bacteria unwrapped it."]),
        (38.9, 43.7, ["Blame the tiny **tenants,**", "not the sweat."]),
        (43.7, TOTAL + 1.0, H1)]
CAP_GY = 196
CAP_MAXW = 1010
T_FLASH = 4.2

def _segs(s): return [(p, YEL if k % 2 else P['white']) for k, p in enumerate(s.split("**")) if p]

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
            else: a = min(ease((t - t0) / 0.15), ease((t1 - t) / 0.12))
            a = min(1.0, a)
            if a < 0.06: return
            sz = cap_size(lines); f = font(sz); top = f.getbbox("A")[1]; ch = f.getbbox("A")[3] - top
            for k, s in enumerate(lines):
                y = CAP_GY + k * (ch + 22) - top
                segs = _segs(s); w = sum(f.getlength(p) for p, _ in segs); x = W / 2 - w / 2
                for p, col in segs:
                    c = mix(P['bg'], col, a) if a < 1 else col
                    D.text((x, y), p, font=f, fill=c, stroke_width=7, stroke_fill=P['ink'])
                    x += f.getlength(p)

# ============================== stage HUD + progress dots + SMELL meter ==============================
STAGES = [(4.6, 12.6, "FRESH SWEAT", hx('#a8e4f0')), (12.6, 20.6, "ON THE SKIN", hx('#f0c8a0')),
          (20.6, 30.6, "INSIDE A BACTERIUM", hx('#7be0b0')), (30.6, 32.6, "ON THE SKIN", hx('#f0c8a0')),
          (32.6, 36.9, "THE STINK", hx('#e0d050'))]
BEATS = [b for _, b, _ in SCN[:9]]
def hud_alpha(t):
    if t < 4.6: return 0.0
    if t >= 36.4: return max(0.0, 1 - ease((t - 36.4) / 0.4))
    return ease((t - 4.6) / 0.3)

def draw_hud(D, t):
    a = hud_alpha(t)
    if a <= 0.01: return
    x, y = 50, 22
    st = next((s for s in STAGES if s[0] <= t < s[1]), None)
    if st is not None:
        col = st[3]
        if t - st[0] < 0.5: col = mix(P['white'], col, ease((t - st[0]) / 0.5))
        col = mix(P['bg'], col, a)
        for ox in (0, 20):
            D.polygon([(x + ox - 2, y - 3), (x + ox + 18, y + 14), (x + ox - 2, y + 31)], fill=P['ink'])
            D.polygon([(x + ox, y), (x + ox + 15, y + 14), (x + ox, y + 28)], fill=col)
        f = font(48); top = f.getbbox(st[2])[1]
        D.text((x + 50, y - top), st[2], font=f, fill=col, stroke_width=4, stroke_fill=P['ink'])
    cur = max(i for i, b in enumerate(BEATS) if b <= t)
    for i in range(len(BEATS)):
        dx = x + 4 + i * 30; dy = 64
        pc = next((s[3] for s in STAGES if s[0] <= BEATS[i] + 0.1 < s[1]), hx('#a8e4f0'))
        if i < cur: c, r = mix(P['bg'], pc, 0.75 * a), 7
        elif i == cur: c, r = mix(P['bg'], P['white'] if (t * 2) % 1 < 0.5 else pc, a), 10
        else: c, r = mix(P['bg'], hx('#4a5468'), a), 6
        D.rectangle([dx - r - 2, dy + 8 - r - 2, dx + r + 2, dy + 8 + r + 2], fill=P['ink'])
        D.rectangle([dx - r, dy + 8 - r, dx + r, dy + 8 + r], fill=c)

def smell_frac(t):
    """SMELL (no numbers): visibly EMPTY until the second enzyme works (beat 8), climbs to 32.6, peaks in the twist"""
    if t < 29.25: return 0.0
    if t < 32.6: return 0.72 * ease((t - 29.25) / 3.35)
    if t < 34.4: return lerp(0.72, 1.0, ease((t - 32.6) / 1.8))
    return 0.975 + 0.025 * math.sin(t * 9)

def draw_meter(D, t):
    a = hud_alpha(t)
    if a <= 0.01: return
    x, y, w, h = 50, 134, 420, 36
    f = font(48); top = f.getbbox("S")[1]
    sm = hx('#ece07a')
    D.text((x, 94 - top), "SMELL", font=f, fill=mix(P['bg'], sm, a), stroke_width=4, stroke_fill=P['ink'])
    ping = 0.0                                                            # "no smell" / "still empty": the empty trough blinks twice
    for t0 in (7.2, 11.6, 19.0, 27.3):
        if t0 <= t < t0 + 1.0: ping = 0.5 - 0.5 * math.cos((t - t0) * 4 * math.pi)
    D.rectangle([x, y, x + w, y + h], fill=P['ink'], outline=mix(P['bg'], mix(P['dim'], P['white'], ping), a), width=3 + (ping > 0.5))
    fr = smell_frac(t); fw = int((w - 12) * fr)
    if fw > 0:
        c = mix(hx('#a89c28'), hx('#d8cc40'), min(1.0, fr * 1.3))
        D.rectangle([x + 6, y + 6, x + 6 + fw, y + h - 6], fill=mix(P['bg'], c, a))
        D.rectangle([x + 6, y + 6, x + 6 + fw, y + 11], fill=mix(P['bg'], mix(c, (255, 255, 255), 0.4), a))
    for k in range(1, 4): D.line([x + w * k / 4, y + h - 10, x + w * k / 4, y + h - 4], fill=mix(P['bg'], P['dim'], a), width=3)
    gx = x + w + 20; gy = y + 18                                          # curl glyph: grey while empty, mustard once it smells
    gc = mix(P['bg'], hx('#4a5060') if fr <= 0.02 else hx('#e0d050'), a)
    wob = math.sin(t * 12) * 2 if fr > 0.6 else 0
    pts = [(gx + k * 4, gy + 9 * math.sin(k * 1.05 + (t * 5 if fr > 0.02 else 0)) + wob) for k in range(11)]
    D.line(pts, fill=P['ink'], width=13, joint="curve"); D.line(pts, fill=gc, width=6, joint="curve")

# ============================== mini-map: dressed icon, avatar's left armpit (brief sec. 9) ==============================
MINI_ICON = AV.mini_icon("A", 0.0, False)
MINI_POS = (6, 88); MK = (19.5, 16.8)
def draw_mini(im, t):
    d = ImageDraw.Draw(im); x0, y0 = MINI_POS
    d.rectangle([x0 - 2, y0 - 2, x0 + AV.MINI_W + 1, y0 + AV.MINI_H + 1], fill=P['ink'], outline=hx('#b08070'))
    im.paste(MINI_ICON, MINI_POS)
    cx, cy = x0 + MK[0], y0 + MK[1]
    if t < 5.4:                                                           # first: the whole armpit area lit
        if (t * 4) % 1 < 0.7: d.rectangle([x0 + 17, y0 + 12, x0 + 23, y0 + 21], outline=GLOWC)
        return
    r = 2 + int((t % 1.0) * 2)
    d.ellipse([cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1], outline=P['ink'])
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GLOWC if r < 3 else mix(GLOWC, P['ink'], 0.4))
    d.rectangle([cx - 0.5, cy - 0.5, cx + 0.5, cy + 0.5], fill=P['white'] if (t % 1.0) < 0.5 else GLOWC)

# ============================== avatar cameo (inside scenes, top-right) ==============================
CAMEO_BOX = (199, 82, 267, 148)
CAMEO_CROP = (102, 91)
CAMEO_KEYS = [(4.9, "neutral"), (7.0, "puzzled"), (11.0, "puzzled2"), (15.0, "alert"), (17.2, "curious"), (29.4, "surprised"), (34.4, "ah_ha")]
def cameo_expr(t):
    e = [k for k in CAMEO_KEYS if k[0] <= max(t, 4.9)][-1][1]
    if e in ("neutral", "puzzled", "puzzled2", "curious", "alert", "ah_ha") and AV.idle_blink(t, 2.9, 0.14, 0.6):
        e = "blink" if e == "neutral" else e + "_blink"
    return e

def cameo_alpha(t):
    if t < 4.9 or t >= 36.4: return 0.0
    return min(ease((t - 4.9) / 0.4), ease((36.4 - t) / 0.25))

def draw_cameo(im, t):
    a = cameo_alpha(t)
    if a <= 0: return
    tilt = 0
    if 11.0 <= t < 12.6: tilt = 6 * ease((t - 11.0) / 0.3)                 # "more puzzled": the head tips
    if 19.8 <= t < 24.4: tilt = -5 * ease((t - 19.8) / 0.3) * (1 - ease((t - 24.0) / 0.4))
    S = AV.avatar_sprite(pose_key(tilt), cameo_expr(t), 0.0, 0.0)
    x0, y0, x1, y1 = CAMEO_BOX; w, h = x1 - x0, y1 - y0; cx, cy = CAMEO_CROP
    bob = -1 if (29.4 <= t < 29.6 or 34.4 <= t < 34.6) else 0               # a tiny start on the two reveals
    por = np.empty((h, w, 3), np.uint8); por[:] = hx('#1a1a20')
    gy, gx = np.mgrid[0:h, 0:w]
    por[((gx + cx) % 10 == 0) | ((gy + cy) % 10 == 0)] = hx('#232229')
    cy -= bob
    rgb = S.rgb[cy:cy + h, cx:cx + w]; body = S.body[cy:cy + h, cx:cx + w]
    por[body] = rgb[body]
    bg = np.array(P['bg'], float); por = (bg + (por.astype(float) - bg) * 0.9).astype(np.uint8)
    m = Image.new("L", (w, h)); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 7, fill=255)
    pim = Image.fromarray(por)
    d = ImageDraw.Draw(pim); d.rounded_rectangle([0, 0, w - 1, h - 1], 7, outline=hx('#9a7868'))
    base = im.crop((x0 - 1, y0 - 1, x1 + 1, y1 + 1))
    fr = base.copy(); fd = ImageDraw.Draw(fr); fd.rounded_rectangle([0, 0, w + 1, h + 1], 8, fill=P['ink'])
    fr.paste(pim, (1, 1), m)
    im.paste(Image.blend(base, fr, a), (x0 - 1, y0 - 1))

# ============================== molecules (screen space; brief sec. 4) ==============================
# curl -- S -- Cys -- Gly. The yellow sulphur dot hangs on a side spur of the curl in EVERY stage; Gly (end bead) leaves first,
# then the curl leaves with its sulphur and the Cys bead stays behind.
def pkg_geom(cx, cy, s, rot=0.0, ph=0.0):
    """screen points: curl polyline, spur foot, S, Cys, Gly (all stages share this geometry; labels and enzymes aim at it)"""
    ca, sa = math.cos(rot), math.sin(rot)
    T = lambda q: (cx + s * (q[0] * ca - q[1] * sa), cy + s * (q[0] * sa + q[1] * ca))
    yc = -7.0
    wave = lambda x: yc + 3.1 * math.sin(x * 0.56 + 1.9 + 0.5 * math.sin(ph))
    xs = 2.8
    foot = (xs, wave(xs))
    return dict(curl=[T((x, wave(x))) for x in np.arange(-14, 14.1, 0.5)], foot=T(foot), S=T((xs, foot[1] + 6.2)),
                cys=T((xs + 1.6, foot[1] + 12.0)), gly=T((xs + 5.0, foot[1] + 17.0)), tip=T((-14, wave(-14))), top=T((-8.0, wave(-8.0))))

def _ball(d, x, y, r, R):
    r1 = r + max(1.0, r * 0.22)
    d.ellipse([x - r1 - 1, y - r1 - 1, x + r1 + 1, y + r1 + 1], fill=P['ink'])
    d.ellipse([x - r1, y - r1, x + r1, y + r1], fill=R[0]); d.ellipse([x - r, y - r, x + r, y + r], fill=R[1])
    d.ellipse([x - r, y - r, x + r * 0.62, y + r * 0.62], fill=R[2])
    if r >= 4: d.ellipse([x - r * 0.72, y - r * 0.72, x + r * 0.18, y + r * 0.18], fill=R[3])
    q = max(0.5, r * 0.2); d.ellipse([x - r * 0.42 - q, y - r * 0.42 - q, x - r * 0.42 + q, y - r * 0.42 + q], fill=R[4])

def draw_pkg(d, g, s, cys=True, gly=True, waves=0.0, t=0.0, cys_r=1.0, ol=0):
    """draw the molecule from pkg_geom g. waves 0..1 = smell lines rising off a FREE curl (never on a wrapped one)"""
    w = max(2, int(round(2.3 * s)))
    if waves > 0.02:                                                      # three wavy puff lines above the curl
        for k in range(3):
            i = (8, 26, 46)[k]; x0, y0 = g['curl'][i]
            L = (9 + 3 * (k == 1)) * s * waves; n = 9
            lift = 5.0 * s + 2.0 * s * ((t * 1.4 + k * 0.33) % 1.0)
            pts = [(x0 + 1.7 * s * math.sin(j * 1.25 + t * 6 + k), y0 - lift - L * j / n) for j in range(n + 1)]
            d.line(pts, fill=CURL_R[0], width=max(2, int(round(1.1 * s))) + 2, joint="curve")
            d.line(pts, fill=CURL_R[4], width=max(1, int(round(1.1 * s))), joint="curve")
    r2 = lambda p, q, f: (lerp(p[0], q[0], f), lerp(p[1], q[1], f))
    d.line(g['curl'], fill=P['ink'], width=w + 4 + 2 * ol, joint="curve"); d.line([g['foot'], g['S']], fill=P['ink'], width=w + 4 + 2 * ol)
    for p in (g['curl'][0], g['curl'][-1]): q = w / 2 + 1.5 + ol; d.ellipse([p[0] - q, p[1] - q, p[0] + q, p[1] + q], fill=P['ink'])
    d.line(g['curl'], fill=CURL_R[0], width=w + 2, joint="curve"); d.line([g['foot'], g['S']], fill=CURL_R[0], width=w + 2)
    for q, c in ((w / 2 + 0.6, CURL_R[0]), (w / 2 - 0.4, CURL_R[3])):
        for p in (g['curl'][0], g['curl'][-1]): d.ellipse([p[0] - q, p[1] - q, p[0] + q, p[1] + q], fill=c)
    d.line(g['curl'], fill=CURL_R[3], width=w, joint="curve"); d.line([g['foot'], g['S']], fill=CURL_R[2], width=max(2, w - 1))
    if w >= 3:
        d.line([(x, y + w * 0.32) for x, y in g['curl']], fill=CURL_R[2], width=max(1, w // 3), joint="curve")
        d.line([(x, y - w * 0.30) for x, y in g['curl']], fill=CURL_R[4], width=max(1, w // 4), joint="curve")
    if gly: _ball(d, *g['gly'], 2.5 * s, GLY_R)
    if cys: _ball(d, *g['cys'], 3.5 * s * cys_r, CYS_R)
    _ball(d, *g['S'], 2.7 * s, SULF_R)

def pkg_at(d, cx, cy, s, rot=0.0, ph=0.0, **kw):
    g = pkg_geom(cx, cy, s, rot, ph); draw_pkg(d, g, s, **kw); return g

def free_curl(im, x, y, s, t, seed=0.0, k=1.0, waves=1.0):
    """a freed curl (keeps its sulphur dot); fades by ordered dither + shrinking, never toward the background colour"""
    if k <= 0.03 or s < 0.15: return
    ss = s * (0.7 + 0.3 * k)
    lay = im.copy(); d = ImageDraw.Draw(lay)
    pkg_at(d, x, y + 3 * ss, ss, rot=0.16 * math.sin(t * 2.1 + seed), ph=t * 5 + seed, cys=False, gly=False, waves=waves, t=t + seed)
    if k >= 0.97: im.paste(lay); return
    r = int(34 * ss) + 4; bx = (max(0, int(x) - r), max(0, int(y) - r), min(LW, int(x) + r), min(LH, int(y) + r))
    if bx[2] <= bx[0] or bx[3] <= bx[1]: return
    a, b = np.array(im), np.array(lay); sl = (slice(bx[1], bx[3]), slice(bx[0], bx[2]))
    ch = (a[sl] != b[sl]).any(2) & (BAYF[sl] < k); sub = a[sl]; sub[ch] = b[sl][ch]; a[sl] = sub
    im.paste(Image.fromarray(a))

def _rotpts(pts, an, s, cx, cy):
    ca, sa = math.cos(an), math.sin(an)
    return [(cx + s * (x * ca - y * sa), cy + s * (x * sa + y * ca)) for x, y in pts]

# ---- enzyme 1: the clamp (dipeptidase): two unequal jaws on a hinge, two tiny metal dots deep in the cleft ----
JAW_U = [(-15, -1), (-14.5, -7.5), (-9, -12.5), (-1, -14), (7, -12), (13, -8), (15.5, -3.5), (14, -0.6), (10, -2.2), (4, -4.6), (-3, -5), (-8, -2.5)]
JAW_L = [(-15, 1), (-15.5, 8), (-10, 13.5), (-2, 15), (5, 12.5), (10.5, 8.5), (13, 4), (11.5, 0.8), (7.5, 2.4), (2, 4.4), (-4, 4.6), (-8.5, 2.2)]
def draw_clamp(d, cx, cy, s, face=0.0, op=1.0):
    """(cx, cy) = centre of the bite; mouth opens toward angle `face`; op 0 closed .. 1 open"""
    ha = -0.07 + 0.42 * op
    hx0 = (-12.0, 0.0)
    def place(pts, sg):
        an = sg * ha; ca, sa = math.cos(an), math.sin(an)
        q = [(hx0[0] + (x - hx0[0]) * ca - (y - hx0[1]) * sa - 6.0, (x - hx0[0]) * sa + (y - hx0[1]) * ca) for x, y in pts]
        return _rotpts(q, face, s, cx, cy)
    for pts, sg in ((JAW_L, 1), (JAW_U, -1)):
        poly = place(pts, sg)
        d.line(poly + [poly[0]], fill=P['ink'], width=max(2, int(2 * s)), joint="curve")
        d.polygon(poly, fill=PEP_R[0])
        c = (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))
        ins = lambda f, ox=0.0, oy=0.0: [(c[0] + (x - c[0]) * f + ox * s, c[1] + (y - c[1]) * f + oy * s) for x, y in poly]
        d.polygon(ins(0.86), fill=PEP_R[1]); d.polygon(ins(0.78, -0.7, -0.9), fill=PEP_R[2])
        mid = [(x * 0.8 - 1.0, y * 0.6 + (-8.6 if sg < 0 else 9.2)) for x, y in ((-9, 0), (-4, -0.6), (1, -0.6), (6, 0.4), (10, 2.0 if sg < 0 else -2.0))]
        for k in range(4):                                               # helix stripes
            a_, b_ = mid[k], mid[k + 1]
            q = place([(a_[0] + 1.2, a_[1] - 2.6), (b_[0] - 1.2, b_[1] + 2.4)], sg)
            d.line(q, fill=PEP_R[3], width=max(1, int(1.5 * s)))
        hi = place([(x * 0.82, y * 0.84) for x, y in (pts[1:5] if sg < 0 else pts[8:11])], sg)
        d.line(hi, fill=PEP_R[4] if sg < 0 else PEP_R[3], width=max(1, int(0.9 * s)), joint="curve")
    hp = _rotpts([(-18.5, 0)], face, s, cx, cy)[0]; r = 3.1 * s
    d.ellipse([hp[0] - r, hp[1] - r, hp[0] + r, hp[1] + r], fill=PEP_R[1], outline=PEP_R[0])
    for k in (-0.9, 0.9):                                                 # the two metal ions at the hinge end of the cleft
        x, y = hp[0] + k * s, hp[1] - k * 0.5 * s; q = 0.55 * s; d.rectangle([x - q, y - q, x + q, y + q], fill=hx('#fff6e0'))

def clamp_back(cx, cy, s, face):
    """leader target: the hinge end of the clamp (from the same geometry)"""
    return _rotpts([(-18.5, 0)], face, s, cx, cy)[0]

# ---- enzyme 2: the lyase: two-fold dimer; each lobe has a bite in its rim holding a pale glowing helper dot ----
LYA_POCK = (-9.5, -9.0)
def draw_lyase(d, cx, cy, s, rot=0.0, glow=0.5):
    for sg in (-1, 1):                                                    # far lobe, then the working lobe
        L = lambda x, y: _rotpts([(x * -sg, y * -sg)], rot, s, cx, cy)[0]
        out = []
        for k in range(30):
            an = k * 2 * math.pi / 30
            r = 9.6 * (1 + 0.07 * math.sin(3 * an + 0.6) + 0.05 * math.sin(5 * an + 2))
            q = (-4.8 + 1.12 * r * math.cos(an), -2.6 + 0.95 * r * math.sin(an))
            dd = math.hypot(q[0] - LYA_POCK[0] - 0.5, q[1] - LYA_POCK[1] - 0.5)
            if dd < 5.0:                                                  # the pocket: a bite out of the rim
                f = (5.0 - dd) / 5.0; q = (q[0] + 5.2 * f, q[1] + 4.6 * f)
            out.append(q)
        poly = [L(*q) for q in out]
        d.line(poly + [poly[0]], fill=P['ink'], width=max(2, int(2 * s)), joint="curve"); d.polygon(poly, fill=LYA_R[0])
        c = L(-4.2, -2.0)
        ins = lambda f, ox=0.0, oy=0.0: [(c[0] + (x - c[0]) * f + ox * s, c[1] + (y - c[1]) * f + oy * s) for x, y in poly]
        d.polygon(ins(0.87), fill=LYA_R[1]); d.polygon(ins(0.78, -0.6, -0.8), fill=LYA_R[2])
        for k in range(5):                                               # coiled-ribbon texture
            a_, b_ = L(-11 + 3.1 * k, 3.6 - 0.5 * (k % 2)), L(-9.4 + 3.1 * k, -1.6 + 0.6 * (k % 2))
            d.line([a_, b_], fill=LYA_R[3] if k % 2 == 0 else LYA_R[1], width=max(1, int(1.4 * s)))
        px_, py_ = L(LYA_POCK[0] + 2.2, LYA_POCK[1] + 2.0)
        g = glow if sg > 0 else glow * 0.5
        for rr, col in ((4.6 + 2.0 * g, mix(LYA_R[1], PLP, 0.30 + 0.35 * g)), (3.0 + 0.8 * g, mix(LYA_R[3], PLP, 0.7)), (1.8, (255, 255, 255))):
            R = rr * s * (1.0 if sg > 0 else 0.7); q = R * 0.34            # a four-point glint in the bite, never a round "eye"
            d.polygon([(px_, py_ - R), (px_ + q, py_ - q), (px_ + R, py_), (px_ + q, py_ + q), (px_, py_ + R), (px_ - q, py_ + q), (px_ - R, py_), (px_ - q, py_ - q)], fill=col)

def lyase_pocket(cx, cy, s, rot):
    return _rotpts([(LYA_POCK[0] - 0.5, LYA_POCK[1] - 0.5)], rot, s, cx, cy)[0]
def lyase_edge(cx, cy, s, rot): return _rotpts([(14.5, 5.0)], rot, s, cx, cy)[0]

def spark(d, x, y, r, k, col=(255, 255, 255)):
    """cut / pop flash: a star that fades by shrinking"""
    if k <= 0: return
    for rr, c in ((r * (0.5 + 0.5 * k), P['ink']), (r * (0.42 + 0.42 * k), YEL), (r * 0.5 * k, col)):
        d.polygon([(x + rr * (1.0 if i % 2 == 0 else 0.36) * math.cos(i * math.pi / 6 + 0.26), y + rr * (1.0 if i % 2 == 0 else 0.36) * math.sin(i * math.pi / 6 + 0.26)) for i in range(12)], fill=c)

def drop_shape(d, x, y, r, col=SWT_R):
    """a clear sweat drop: pale body, bright rim"""
    d.polygon([(x, y - 1.9 * r), (x - 0.8 * r, y - 0.4 * r), (x + 0.8 * r, y - 0.4 * r)], fill=col[0])
    d.ellipse([x - r, y - r, x + r, y + r], fill=col[0])
    q = r - 1
    if q > 0.4:
        d.polygon([(x, y - 1.9 * r + 2), (x - 0.7 * q, y - 0.4 * q), (x + 0.7 * q, y - 0.4 * q)], fill=col[2])
        d.ellipse([x - q, y - q, x + q, y + q], fill=col[1]); d.ellipse([x - q, y - q, x + q * 0.5, y + q * 0.5], fill=col[3])
        d.point((x - q * 0.4, y - q * 0.4), col[4])

# ============================== BEAT 1 + 10: the avatar (hook / end) ==============================
HOOK_Z, HOOK_C = 1.0, (135.0, 230.0)
SCAN_Z, SCAN_C = 1.4, (163.0, 192.0)                    # pushed in while the scan shows the bare hollow
DIVE_TO, DIVE_Z = (206.0, 204.0), 8.0
S0, S1 = 116.0, 372.0                                   # scan line (world y): above the raised hand .. below the frame's torso
T_SC0, T_SC1, T_DV0 = 2.6, 3.8, 3.86
LAG_S = 13.0                                            # skin shows this far behind the scan line, then ribs, then organs
SUN = (193.0, 94.0)                                     # static topic sun, top-right under the caption band, clear of the hand
FLOATS_ = [(36, 140, 0, 9), (24, 262, 1, 0), (34, 366, 0, 8), (243, 262, 0, 6), (236, 352, 1, 0), (46, 92, 1, 0)]

def draw_floats(d, T, z, tau):
    """slow background icons (sweat drops, cells): house backdrop, kept clear of the sun, the hand and the caption"""
    for i, (fx, fy, kind, r) in enumerate(FLOATS_):
        x, y = T((fx + math.sin(tau * 0.5 + i * 1.7) * 3, fy + math.cos(tau * 0.4 + i) * 4))
        if kind == 0:
            R = r * z * 0.8
            d.polygon([(x, y - 1.7 * R), (x - 0.75 * R, y - 0.3 * R), (x + 0.75 * R, y - 0.3 * R)], fill=hx('#24485a'))
            d.ellipse([x - R, y - R, x + R, y + R], fill=hx('#132430'), outline=hx('#2c5868'), width=max(1, int(z)))
            d.arc([x - R * 0.6, y - R * 0.6, x + R * 0.6, y + R * 0.6], 180, 260, fill=hx('#3a6476'), width=max(1, int(z)))
        else:
            rot = tau * 0.3 + i
            at = [(x + math.cos(rot + k * 2.1) * 6 * z, y + math.sin(rot + k * 2.1) * 6 * z) for k in range(3)]
            for ax, ay in at: d.line([x, y, ax, ay], fill=hx('#2a4a5a'), width=max(1, int(z)))
            for ax, ay in at + [(x, y)]: d.ellipse([ax - 2 * z, ay - 2 * z, ax + 2 * z, ay + 2 * z], fill=hx('#3a6476'))

def draw_sun(im, v, pulse=0.0):
    d = ImageDraw.Draw(im); x, y = v.T(SUN); z = v.z
    if not (-40 * z < x < LW + 40 * z and -40 * z < y < LH + 40 * z): return
    r = 10.0 * z
    for k in range(12):
        an = k * math.pi / 6; r0, r1 = r + 3.0 * z, r + (6.5 if k % 2 == 0 else 5.0) * z + 4.5 * z * pulse
        c0 = (x + math.cos(an) * r0, y + math.sin(an) * r0); c1 = (x + math.cos(an) * r1, y + math.sin(an) * r1)
        d.line([c0, c1], fill=hx('#e08a2a'), width=max(2, int(2.0 * z)) + 1); d.line([c0, c1], fill=hx('#ffc84a'), width=max(1, int(2.0 * z)) - (z < 1.5))
    d.ellipse([x - r - 1, y - r - 1, x + r + 1, y + r + 1], fill=hx('#b8641e')); d.ellipse([x - r, y - r, x + r, y + r], fill=hx('#f0a032'))
    d.ellipse([x - r, y - r, x + r * 0.72, y + r * 0.72], fill=hx('#ffc84a')); d.ellipse([x - r * 0.7, y - r * 0.7, x + r * 0.2, y + r * 0.2], fill=hx('#ffe48a'))

def _rib_overlay(im, v):
    """clavicles, ribs, cartilage and sternum in dim ivory, drawn after the heart"""
    z = v.z; lw = max(1, int(round(1.5 * z))); T = v.T
    base = np.array(im); lay = im.copy(); d = ImageDraw.Draw(lay)
    R = B2.rib_lines2(0.0)
    for pts in B2.STERN2: d.polygon([T(q) for q in pts], fill=BONE_R[2], outline=BONE_R[0])
    for sg in (1, -1):
        cl = [T((135 + sg * 5, 179)), T((135 + sg * 26, 176)), T((135 + sg * 52, 183 if sg > 0 else 184))]
        d.line([(x, y + lw) for x, y in cl], fill=BONE_R[0], width=lw); d.line(cl, fill=BONE_R[3], width=lw + 1)
        for i in range(8):
            pts = R[(sg, i)]; c1 = lerp2(pts[0], pts[1], 0.55)
            d.line([T(pts[0]), T(c1)], fill=BONE_R[1], width=lw)
            b = [T(c1)] + [T(q) for q in pts[1:]]
            d.line([(x, y + lw) for x, y in b], fill=BONE_R[0], width=lw); d.line(b, fill=BONE_R[3], width=lw)
            d.line([(x, y - 0.5 * lw) for x, y in b], fill=BONE_R[4], width=1)
    la = np.array(lay); m = (la != base).any(2); out = base.copy()
    out[m] = (base[m] * 0.42 + la[m] * 0.58).astype(np.uint8); im.paste(Image.fromarray(out))

def _unblue(a, win):
    """older organ layers (02-05) use slate / violet tones: swap red and blue wherever blue wins -> warm brown / rose"""
    b = a[win]; sel = b[:, 2] > b[:, 0]; b[sel] = b[sel][:, ::-1]; a[win] = b

def organs_layer(B0, v, win, t, hb, stage):
    """stage 1 = ribs over the warm chest wall; stage 2 = lungs, throbbing heart, liver, stomach, gut, ribs on top"""
    Xi = B0.copy()
    if stage == 1:
        a = np.array(Xi); d1, gap, _, _, _, _ = vor2(v.WX / 7.0, v.WY / 2.6, 12.0)
        shade4(a, win, ramp('#2a1210', '#4a1e20', '#5e282a', '#6e3232', '#7e3c3a'), 0.55 - 0.004 * (v.WY - 200) + 0.2 * (gap - 0.3), outline=False)
        a[win & (gap < 0.08)] = hx('#3e181a')
        Xi = Image.fromarray(a); GR.spine_bone(ImageDraw.Draw(Xi), v); _rib_overlay(Xi, v)
        return _masked(Xi, B0, win)
    GR.gut_section(Xi, v, GR.fed_state(t), win)
    a = np.array(Xi); _unblue(a, win)
    cur = [(p[0], p[1]) for p in GR.DIAPH]
    lung = np.zeros(win.shape, bool)
    for pts, cx in ((B2.LUNG_R2, 106), (B2.LUNG_L2, 168)): lung |= v.poly([B2.lung_tf(p, 0.0, cx) for p in pts])
    lung &= win & (v.WY < np.interp(v.WX, [p[0] for p in cur], [p[1] for p in cur]) - 1)
    c = Cells(v.WX, v.WY, v.z, (5.5, 5.0), seed=14.0)                     # lungs: warm rose, alveolar cells, branching airways kept
    keep = a.copy()
    shade4(a, lung, ramp('#5a2826', '#8a4a46', '#a86058', '#c07a70', '#d8988a'), c.dome(base=0.5, k=0.26, rim=0.2) - 0.3 * np.abs(v.WX - 135) / 70 + 0.1, outline=True)
    air = lung & (keep.astype(int).sum(2) > 215); a[air] = hx('#e0b4a0')
    dimm(a, lung, 0.85); dimm(a, win & (v.WY > 236), 0.92)
    Xi = Image.fromarray(a); B2.heart2(Xi, v.T, v.z, 0.0, hb)
    a = np.array(Xi); _unblue(a, win)
    hm = (np.hypot((v.WX - 147) / 22.0, (v.WY - 214) / 22.0) < 1) & win     # the heart is the brightest thing in the chest
    q = a[hm].astype(float); a[hm] = np.clip(q * np.array([1.45, 1.12, 1.05]) + 8, 0, 255).astype(np.uint8)
    Xi = Image.fromarray(a); _rib_overlay(Xi, v)
    return _masked(Xi, B0, win)

def arm_bones(im, v, arms, mask):
    """humerus + forearm (ulna / radius) inside the arms: bright ivory, brief sec. 1"""
    pre = np.array(im); lay = im.copy(); d = ImageDraw.Draw(lay); T, z = v.T, v.z
    def bone(pts, w):
        P_ = [T(q) for q in pts]; ww = max(1, int(round(w * z)))
        d.line(P_, fill=BONE_R[0], width=ww + 2, joint="curve"); d.line(P_, fill=BONE_R[3], width=ww, joint="curve")
        d.line([(x - 0.2 * ww, y - 0.28 * ww) for x, y in P_], fill=BONE_R[4], width=max(1, ww // 3))
    def knob(q, r):
        X, Y = T(q); r *= z
        d.ellipse([X - r - 1, Y - r - 1, X + r + 1, Y + r + 1], fill=BONE_R[0]); d.ellipse([X - r, Y - r, X + r, Y + r], fill=BONE_R[3])
        d.ellipse([X - r * 0.7, Y - r * 0.7, X + r * 0.1, Y + r * 0.1], fill=BONE_R[4])
    sides = {a[0]: a for a in (arms or ())}
    for side in ("L", "R"):
        if side in sides:
            _, ex, ey, hx_, hy_ = sides[side][:5]; sh = AV.SHOULDER[side]
        else:
            sg = 1 if side == "R" else -1; sh, (ex, ey), (hx_, hy_) = (135 + sg * 66, 196), (135 + sg * 71, 258), (135 + sg * 72, 318)
        L = math.hypot(hx_ - ex, hy_ - ey); ux, uy = (hx_ - ex) / L, (hy_ - ey) / L
        wr = (hx_ - ux * 9, hy_ - uy * 9)
        for o in (-1.9, 1.9): bone([(ex - uy * o * 1.2, ey + ux * o * 1.2), (wr[0] - uy * o, wr[1] + ux * o)], 1.9)
        bone([sh, (ex, ey)], 4.2); knob(sh, 4.6); knob((ex, ey), 3.8)
    a = np.array(lay); m = mask & (a != pre).any(2); pre[m] = a[m]; im.paste(Image.fromarray(pre))

def sprite_take(v, cx, cy, sc, arr):
    xs = np.clip(np.floor((np.arange(LW) - cx) / sc + AV.AX + 1e-6).astype(int), 0, AV.WW - 1)
    ys = np.clip(np.floor((np.arange(LH) - cy) / sc + AV.AY + 1e-6).astype(int), 0, AV.WH - 1)
    return arr[ys[:, None], xs[None, :]]

def body_view(z, c, expr, s, tau, t, arms=None, variant="A", hb=1.0, streak=0.0, pulse=0.0, ring=0.0, post=None):
    """avatar view (hook + end). s = scan line (world y); s <= S0 -> the dressed avatar only (the frame-0 path)."""
    v = View(z, c); base = grid_world(z, c)
    draw_floats(ImageDraw.Draw(base), v.T, z, tau); draw_sun(base, v, pulse)
    cx, cy, sc = AV.anchor_from_cam(z, c)
    if arms is not None: arms = tuple(tuple(int(round(q)) if not isinstance(q, str) else q for q in a) for a in arms)
    lay = AV.avatar_layers(cx, cy, sc, expr, 0.0, 0.0, t, variant, arms=arms)
    Dim = base.copy(); Dim.paste(lay.front, (0, 0), lay.front)
    if s > S0:
        WX, WY = v.WX, v.WY
        layx = _warm(AV.avatar_layers(cx, cy, sc, expr, 0.0, 1.0, t, variant, arms=arms))
        win = layx.window
        B0 = base.copy(); B0.paste(layx.back, (0, 0), layx.back)
        # per-pixel reveal depth: how far the scan line has passed this pixel. Around the raised armpit the skin stays longer
        # (the hollow itself is never x-rayed: the camera dives into that skin).
        pit = np.hypot((WX - 209) / 1.25, WY - 204)
        dep = s - WY
        lag = LAG_S + 26.0 * (1 - sstep(16, 34, pit)) + 400.0 * (pit < 15)
        sel1 = win & (dep > lag) & (dep <= lag + 17); sel2 = win & (dep > lag + 17)
        out = np.array(B0)
        if sel1.any(): out[sel1] = np.array(organs_layer(B0, v, win, t, hb, 1))[sel1]
        if sel2.any(): out[sel2] = np.array(organs_layer(B0, v, win, t, hb, 2))[sel2]
        Xim = Image.fromarray(out); Xim.paste(layx.front, (0, 0), layx.front)
        S_ = AV.avatar_sprite("A", expr, 0.0, 0.0, arms) if arms is not None else AV.avatar_sprite("A", expr, 0.0, 0.0)
        limb = sprite_take(v, cx, cy, sc, S_.gsil & ~S_.win & ~S_.head & (AV.YY < 345)) & ~win
        arm_bones(Xim, v, arms, limb)
        xa = np.array(Xim)
        srgb, sm = skin_sprite(arms or ())
        S2 = AV.avatar_sprite(variant, expr, 0.0, 0.0, arms) if arms is not None else AV.avatar_sprite(variant, expr, 0.0, 0.0)
        sk_m = sprite_take(v, cx, cy, sc, sm & ~S2.head); sk_c = sprite_take(v, cx, cy, sc, srgb)
        o = np.array(Dim)
        th = BAY * 8.0                                                    # dithered seams between the layers
        showS = sk_m & (dep > th); o[showS] = sk_c[showS]
        showX = (dep > lag + th) & (lay.body | sk_m) & ~sprite_take(v, cx, cy, sc, S2.head)
        o[showX] = xa[showX]
        draw_pit_hairs(o, v, showS & ~showX)
        if ring > 0:                                                      # the target: a dashed ring around the bare hollow
            rr = np.abs(pit - 16.5); an = np.arctan2(WY - 204, WX - 209) / (2 * math.pi) * 14 + t * 1.6
            rm = (rr < max(0.6, 0.7 / z)) & ((an % 1.0) < 0.62) & (dep > 24) & (BAYF < ring)
            o[rm] = GLOWC
        if s < S1 - 1:
            ys = int(round((s - c[1]) * z + LH / 2)); x0, x1 = max(0, int(v.T((44, 0))[0])), min(LW, int(v.T((264, 0))[0]))
            f = o.astype(float)
            for dy_, k in ((-3, 0.12), (-2, 0.22), (-1, 0.4), (1, 0.4), (2, 0.22), (3, 0.12)):
                y = ys + dy_
                if 0 <= y < LH: f[y, x0:x1] = f[y, x0:x1] * (1 - k) + np.array(hx('#4ad8e8')) * k
            o = f.astype(np.uint8)
            if 0 <= ys < LH: o[ys, x0:x1] = hx('#e8ffff')
        Dim = Image.fromarray(o)
    if post is not None: post(Dim, v)
    if streak > 0:
        d = ImageDraw.Draw(Dim)
        for i in range(28):
            ang = i * 2.399; r = (20 + (i * 37) % 90 + streak * 300) % 240 + 24; ln = 4 + 26 * streak
            d.line([LW / 2 + math.cos(ang) * r, LH / 2 + math.sin(ang) * r * 1.4, LW / 2 + math.cos(ang) * (r + ln), LH / 2 + math.sin(ang) * (r + ln) * 1.4],
                   fill=mix(hx('#c27a62'), P['white'], 0.25 + 0.5 * streak))
    return compose(Dim, bd_body(tau), grid=True)

# ---- hook choreography ----
def throb_at(t):
    if t < 3.2 or t >= T_FLASH: return 0.0
    u = t - 3.2; ph = 1.8 * u + 0.8 * u * u
    return max(0.0, math.sin(2 * math.pi * ph)) ** 3
def hook_throb_times():
    out, t, prev = [], 3.2, 0
    while t < T_FLASH:
        u = t - 3.2; ph = 1.8 * u + 0.8 * u * u
        if int(ph + 0.75) > prev: out.append(round(t, 3)); prev = int(ph + 0.75)
        t += 0.002
    return out

def scan_s(t):
    """hand and arm -> pause with the bare hollow in view -> chest, organs, down out of the frame"""
    if t <= T_SC0: return S0
    return keyed([(T_SC0, S0), (3.0, 222.0), (3.4, 234.0), (T_SC1, S1)], t)[0]

def hook_expr(t):
    if t < 0.75: return "neutral"
    if t < 1.15: return "puzzled"
    if t < 1.7: return "sniff"
    if t < 2.45: return "wince"
    if t < 2.9: return "yuck"
    return "puzzled2"

def hook_tilt(t):
    return keyed([(1.0, 0.0), (1.25, 14.0), (1.66, 15.0), (1.8, -11.0), (2.5, -8.0), (2.95, 0.0)], t)[0]

PUFFS1 = [(1.68, 0.0, 1.0), (1.93, 1.3, 0.85), (2.18, 2.6, 1.0), (2.45, 4.1, 0.8)]
def draw_puffs(im, v, t, puffs, src=(214.0, 208.0), size=1.12, life=1.1):
    """mustard curls puffing out of the hollow, up past the arm toward the face"""
    for t0, ph, k in puffs:
        u = (t - t0) / life
        if not (0 <= u < 1): continue
        e = 1 - (1 - u) ** 2
        tx, ty = 180.0 + 9 * math.sin(ph * 2.3), 140.0 + 12 * math.sin(ph * 1.7 + 1)
        x = lerp(src[0], tx, e) + 12 * math.sin(math.pi * e) + 2.0 * math.sin(t * 5 + ph); y = lerp(src[1], ty, e) + 7 * math.sin(math.pi * e)
        X_, Y_ = v.T((x, y))
        free_curl(im, X_, Y_, v.z * size * k * (0.55 + 0.45 * min(1.0, u * 4)), t, ph, k=min(1.0, u * 8 + 0.3) * (1 - ease((u - 0.72) / 0.28)))

def sniff_dashes(im, v, t, t0, t1):
    if not (t0 <= t < t1): return
    d = ImageDraw.Draw(im)
    for k in range(3):
        u = ((t - t0) * 2.6 + k * 0.33) % 1.0
        p = lambda f: v.T((lerp(200, 165, f), lerp(197 - 6 * k, 157 - 4 * k, f) - 9 * math.sin(math.pi * f)))
        pts = [p(min(1.0, u * 0.8 + j * 0.045)) for j in range(5)]
        d.line(pts, fill=P['ink'], width=3, joint="curve"); d.line(pts, fill=hx('#e8eefc'), width=1 if v.z < 1.3 else 2, joint="curve")

def sc_hook(t):
    if t < 2.5: z, c = HOOK_Z, HOOK_C
    else:
        u = ease((t - 2.5) / 0.6); z, c = logz(HOOK_Z, SCAN_Z, u), lerp2(HOOK_C, SCAN_C, u)
    streak = 0.0
    if t > T_DV0:
        u = (t - T_DV0) / (T_FLASH - T_DV0); e = ease(min(1.0, u * 1.4))
        z = logz(SCAN_Z, DIVE_Z, u ** 1.6); c = lerp2(SCAN_C, DIVE_TO, e); streak = max(0.0, u - 0.2) / 0.8
    arms = arm_pose((t - 0.7) / 0.5) if t >= 0.7 else None
    def post(im, v):
        if 0.35 <= t < 1.3:                                              # a sweat drop forms at the temple and slides off
            u = t - 0.35; r = 3.2 * ease(u / 0.35); dy = 16 * max(0.0, u - 0.4) ** 1.6
            if u < 0.85: X_, Y_ = v.T((157.5, 118.0 + dy)); drop_shape(ImageDraw.Draw(im), X_, Y_, r * v.z)
        sniff_dashes(im, v, t, 1.2, 1.68); draw_puffs(im, v, t, PUFFS1)
    return body_view(z, c, hook_expr(t), scan_s(t), t, t, arms, pose_key(hook_tilt(t)), hb=1.0 + 0.12 * throb_at(t), streak=streak,
                     pulse=math.sin(math.pi * min(1.0, max(0.0, (t - 0.35) / 0.45))), ring=ease((t - 3.25) / 0.2), post=post)

# ---- end choreography ----
def tau_end(t): return round((t - (TOTAL - 1 / FPS)) * FPS) / FPS        # == 0 on the last frame (== frame 0)
GAG_Z, GAG_C = 1.22, (149.0, 202.0)
T_WAVE0, T_WAVE1, T_PUFF = 40.45, 41.4, 41.42
def end_cam(t):
    if t < 37.2:
        e = eio((t - 36.4) / 0.8); return logz(6.5, 1.0, e), lerp2(DIVE_TO, HOOK_C, ease((t - 36.4) / 0.7))
    u = ease((t - 39.1) / 0.5) * (1 - ease((t - 42.35) / 0.55))
    return logz(HOOK_Z, GAG_Z, u), lerp2(HOOK_C, GAG_C, u)

def end_scan(t):
    if t < 36.75: return S1
    if t >= 38.6: return S0
    return keyed([(36.75, S1), (37.55, 232.0), (37.95, 222.0), (38.6, S0)], t)[0]

def end_expr(t):
    if t < 38.5: return "ah_ha"
    if t < 39.5: return "relieved"
    if t < 39.85: return "sniff"
    if t < 40.5: return "shrug"
    if t < T_PUFF + 0.12: return "fond_r"
    if t < 42.45: return "yuck"
    if t < 43.3: return "smile"
    return "neutral"

def sc_end(t):
    z, c = end_cam(t)
    tilt = keyed([(39.4, 0.0), (39.6, 13.0), (39.8, 13.0), (39.95, -5.0), (40.42, -5.0), (40.6, 7.0), (41.45, 7.0), (41.62, -9.0), (42.4, -7.0), (42.9, 0.0)], t)[0]
    shrug = keyed([(39.82, 0.0), (39.96, 7.0), (40.42, 7.0), (40.58, 0.0)], t)[0]
    lean = keyed([(T_PUFF + 0.08, 0.0), (T_PUFF + 0.28, 17.0), (42.3, 15.0), (42.85, 0.0)], t)[0]
    wave = 0.0; hand = 0
    if T_WAVE0 - 0.1 <= t < T_WAVE1 + 0.25:
        hand = 1; env = ease((t - T_WAVE0 + 0.1) / 0.15) * (1 - ease((t - T_WAVE1) / 0.2))
        wave = -env * (0.20 + 0.24 * math.sin(2 * math.pi * 3.6 * (t - T_WAVE0)))            # the forearm rocks toward the armpit
    arms = arm_pose(1.0 - ease((t - 42.5) / 0.75) if t > 42.5 else 1.0, wave)
    if t >= 43.25: arms = None                                            # brief flag 12: back to the default sprite arm
    sl = keyed([(39.8, 0.0), (39.97, 1.0), (40.42, 1.0), (40.62, 0.0)], t)[0]
    if arms is not None and sl > 0.02: arms = arms + (arm_l(sl),)
    def post(im, v):
        sniff_dashes(im, v, t, 39.45, 39.85)
        if hand and arms is not None:                                     # little motion arcs beside the waving hand
            hx_, hy_ = arms[0][3], arms[0][4]; X_, Y_ = v.T((hx_, hy_)); d = ImageDraw.Draw(im)
            for k, sg in enumerate((-1, 1)):
                if (t * 7.2 + k * 0.5) % 1.0 < 0.6:
                    R = 23 * v.z; a0 = -100 + sg * 62
                    d.arc([X_ - R, Y_ - R, X_ + R, Y_ + R], a0 - 16, a0 + 16, fill=hx('#f3efe6'), width=2)
        if T_PUFF <= t < 42.75:                                           # one last curl puffs back
            u = (t - T_PUFF) / 1.3; e = 1 - (1 - min(1.0, u)) ** 2
            X_, Y_ = v.T((lerp(213, 181, e) + 8 * math.sin(math.pi * e), lerp(207, 150, e)))
            free_curl(im, X_, Y_, v.z * 1.05 * (0.5 + 0.5 * min(1.0, u * 5)), t, 0.4, k=min(1.0, u * 8 + 0.3) * (1 - ease((u - 0.72) / 0.28)))
    return body_view(z, c, end_expr(t), end_scan(t), tau_end(t), t, arms, pose_key(tilt, shrug, lean, hand),
                     hb=1.0 + 0.1 * max(0.0, math.sin(2 * math.pi * 1.2 * t)) ** 4, ring=1 - ease((t - 36.9) / 0.4), post=post)

# ============================== air above the skin (shared backdrop of AX / SF) ==============================
def air_back(v, t, hairs, dark=1.0):
    """warm dusk air: dithered gradient + soft bokeh + a few out-of-focus hairs (never bare grid)"""
    a = np.empty((LH, LW, 3), np.uint8)
    g = np.clip((YY - 60) / 260.0, 0, 1) + 0.12 * np.sin(XX * 0.03 + 1.0)
    paint(a, np.ones((LH, LW), bool), ramp('#0c0e12', '#12110f', '#1c1612', '#281c16', '#34241b'), np.clip(g, 0, 1) * 0.9)
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for x0, y0, x1, y1, w in hairs:
        d.line([v.T((x0, y0)), v.T((x1, y1))], fill=hx('#1a1210'), width=max(3, int(w * v.z)) + 3)
        d.line([v.T((x0, y0)), v.T((x1, y1))], fill=hx('#2c1e19'), width=max(3, int(w * v.z)))
    rr = random.Random(4)
    for i in range(22):
        x, y, r = rr.uniform(0, LW), rr.uniform(70, LH), rr.choice((1, 2, 3, 5))
        y = 60 + (y - 60 - t * (3 + r)) % (LH - 60); x += 4 * math.sin(t * 0.5 + i)
        c = hx('#4a3524')
        if r == 1: d.point((x, y), c)
        else:
            m = (np.hypot(XX - x, YY - y) < r) & (BAYF < 0.5); b = np.array(im); b[m] = c; im = Image.fromarray(b); d = ImageDraw.Draw(im)
    return np.array(im)

# ============================== AX: the armpit skin cutaway (beats 2-3; brief sec. 2) ==============================
AX_S = 128.0                                                            # skin surface
F0 = 215.0; FB = (279.0, 258.0)                                        # follicle opening, bulb centre (slant ~26 deg)
FU = ((FB[0] - F0) / math.hypot(FB[0] - F0, FB[1] - AX_S), (FB[1] - AX_S) / math.hypot(FB[0] - F0, FB[1] - AX_S))
FL = math.hypot(FB[0] - F0, FB[1] - AX_S)
F2, FB2 = 14.0, (50.0, 236.0)                                           # a second, smaller follicle at the left edge
def ax_surf(X): X = np.asarray(X, float); return AX_S + 0.7 * np.sin(X * 0.11) + 0.4 * np.sin(X * 0.37 + 1)
def ax_yd(X):
    X = np.asarray(X, float)
    return 150.0 + 3.6 * np.sin(X * 2 * np.pi / 19.0 + 0.6 * np.sin(X * 0.07)) + 1.0 * np.sin(X * 0.83)      # rete ridges
def ax_fat(X): X = np.asarray(X, float); return 262.0 + 3.0 * np.sin(X / 19.0) + 1.6 * np.sin(X / 7.3 + 1)
PORE = (95.0, float(ax_surf(95.0)))

def fol_fields(X, Y, x0=F0, u=FU, L=FL):
    """along-axis s (0 at the skin surface) and signed distance n from the axis (+ = viewer's right) of a slanted follicle"""
    dx, dy = X - x0, Y - AX_S
    return dx * u[0] + dy * u[1], dx * u[1] - dy * u[0]
def fol_pt(s, n): return (F0 + s * FU[0] + n * FU[1], AX_S + s * FU[1] - n * FU[0])
def fol_half(s):
    """outer half-width of the follicle: funnel at the top (infundibulum), sheath, bulb"""
    s = np.asarray(s, float)
    return 7.6 + 5.5 * np.exp(-np.clip(s, 0, None) / 15.0) + 2.2 * np.exp(-((s - FL) / 11.0) ** 2) - 0.8 * np.exp(-((s - FL + 26) / 14.0) ** 2)

# ---- glands: a coil is one long path, drawn in short overlapping pieces so the loops cross over and under each other ----
def _coil(c, R, turns, a0, seed, squash=0.92, n=26):
    """tangled ball: blind end inside, leaves at the top (angle -90)"""
    pts = []; N = int(turns * n)
    for k in range(N + 1):
        f = k / N; a = a0 - 2 * math.pi * turns * (1 - f) - 0.0
        r = R * (0.62 + 0.30 * math.sin(2.37 * 2 * math.pi * turns * f + seed) + 0.08 * math.sin(5.1 * f * 2 * math.pi + seed))
        r = lerp(r, R * 0.9, ease((f - 0.94) / 0.06))
        pts.append((c[0] + r * math.cos(a) + 0.14 * R * math.sin(a * 1.6 + seed), c[1] + squash * r * math.sin(a) + 0.12 * R * math.cos(a * 1.3 + seed)))
    return pts
ECC_C, ECC_R0 = (92.0, 243.0), 13.5
_ec = _coil(ECC_C, ECC_R0, 4.3, -math.pi / 2, 0.7)
_ecd = [(93.0, 228.0), (95.5, 224.0), (91.0, 220.0), (94.5, 215.5), (92.5, 208.0), (91.5, 190.0), (94.0, 170.0), (95.0, 157.0)]
_ecs = [(95.0 + 2.7 * math.sin((154.0 - y) * 2 * math.pi / 5.6), y) for y in np.arange(154.0, AX_S + 2.0, -0.7)] + [(95.0, AX_S + 0.5)]
ECC = Path(densify(_ec + smooth_path(_ecd, 8).pts + _ecs, 1.2))
ECC_COIL_L = Path(_ec).L
APO_C, APO_R0 = (322.0, 268.0), 26.0
_ac = _coil(APO_C, APO_R0, 3.9, -math.pi / 2 - 0.25, 2.1, 0.95, 30)
APO_IN = fol_pt(35.0, 5.0)                                              # duct mouth in the funnel wall, above the oil gland
_acd = [(317.0, 238.0), (314.0, 222.0), (305.0, 205.0), (296.0, 188.0), (282.0, 172.0), (264.0, 163.5), (fol_pt(34.0, 15.0)), APO_IN]
APO = Path(densify(_ac + smooth_path(_acd, 8).pts, 1.5))
APO_COIL_L = Path(_ac).L

def draw_gland(im, v, path, coil_l, wc, wd, lc, ld, R, fluid, front, t, squeeze=0.0, wrap=False, bg=None):
    """coil + duct: wall (outline, 3 tones, lit top-left), lumen, fluid column up to arc length `front` with riding specks.
    wc/wd = outer width of coil/duct, lc/ld = lumen widths (world units)"""
    d = ImageDraw.Draw(im); z = v.z; pts = path.pts
    S = np.r_[0, np.cumsum(path.seg)]
    P_ = [v.T(q) for q in pts]; n = len(pts); step = 5
    W_ = lambda w: max(1, int(round(w * z)))
    def width(s, a, b): return lerp(a, b, ease((s - coil_l + 6) / 14.0))
    for i in range(0, n - 1, step):
        j = min(n - 1, i + step + 1); seg = P_[i:j + 1]; s = S[i]
        sq = 1 + squeeze * 0.13 * math.sin(s * 0.16 - t * 7.5) * (s < coil_l)
        w = width(s, wc, wd) * sq; l = width(s, lc, ld) * (2 - sq)
        d.line(seg, fill=bg or R[0], width=W_(w + 2.4 / z + 1.0), joint="curve")
        d.line(seg, fill=R[0], width=W_(w + 1.6 / z), joint="curve"); d.line(seg, fill=R[1], width=W_(w), joint="curve")
        o = w * z * 0.12
        d.line([(x - o, y - o) for x, y in seg], fill=R[2], width=W_(w * 0.74), joint="curve")
        d.line([(x - 2 * o, y - 2 * o) for x, y in seg], fill=R[3], width=W_(w * 0.4), joint="curve")
        if wrap and s < coil_l and (i // step) % 2 == 0:                  # spiral of squeezing cells around the armpit gland
            (xa, ya), (xb, yb) = P_[i], P_[min(n - 1, i + 2)]; L = math.hypot(xb - xa, yb - ya) or 1; h = w * z * 0.46
            nx, ny = -(yb - ya) / L, (xb - xa) / L; tx, ty = (xb - xa) / L * h * 0.6, (yb - ya) / L * h * 0.6
            d.line([(xa + nx * h - tx, ya + ny * h - ty), (xa - nx * h + tx, ya - ny * h + ty)], fill=hx('#b88a58'), width=max(1, int(0.7 * z)))
        d.line(seg, fill=mix(R[0], R[1], 0.25), width=W_(l + 1.0 / z), joint="curve")
        full = s < front
        d.line(seg, fill=fluid[1] if full else mix(R[0], P['ink'], 0.35), width=W_(l), joint="curve")
        if full and l * z >= 2.5: d.line([(x - l * z * 0.16, y - l * z * 0.16) for x, y in seg], fill=fluid[3], width=max(1, int(l * z * 0.4)), joint="curve")
        if wrap and l * z >= 4 and s < coil_l:                            # domed cells bulge into the wide tube (scalloped rim)
            for k in range(i, j, 2):
                x, y = P_[k]; x1, y1 = P_[min(n - 1, k + 1)]; L = math.hypot(x1 - x, y1 - y) or 1; nx, ny = -(y1 - y) / L, (x1 - x) / L
                for sg in (-1, 1):
                    q = (x + sg * nx * l * z * 0.5, y + sg * ny * l * z * 0.5); r = 0.62 * z
                    d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=R[4])
    sp = 12.0 if wrap else 9.0                                          # specks / cream lumps riding in the column
    k0 = 0
    while k0 * sp < front:
        s = k0 * sp + (t * (7.0 if wrap else 14.0)) % sp; k0 += 1
        if s > front - 1: continue
        x, y = v.T(path.at(s)); r = max(0.6, (0.9 if wrap else 0.42) * z)
        d.ellipse([x - r, y - r, x + r, y + r], fill=fluid[4])

_AXC = {}
def ax_static(v):
    """static armpit skin for camera v (any zoom): scaly corneum, granular, spinous and basal cells with rete ridges, papillary
    capillary loops, woven collagen, vessels, nerve, fat lobules with septa, two follicles with sheaths, oil glands, arrector"""
    key = (round(v.z, 4), round(v.c[0], 2), round(v.c[1], 2))
    if key in _AXC: return _AXC[key]
    X, Y, z = v.WX, v.WY, v.z
    a = np.empty((LH, LW, 3), np.uint8); a[:] = P['bg']
    ys, yd, yf = ax_surf(X), ax_yd(X), ax_fat(X)
    corn = (Y >= ys) & (Y < 134); gran = (Y >= 134) & (Y < 138); bas = (Y >= yd - 4.6) & (Y < yd); spin = (Y >= 138) & (Y < yd - 4.6)
    derm = (Y >= yd) & (Y < yf); fat = Y >= yf; skin = Y >= ys
    u = np.clip((Y - yd) / 110.0, 0, 1); pap = derm & (Y < yd + 14)
    paint(a, derm, DERM_R, 0.84 - 0.5 * u + 0.07 * np.sin(X * 0.21 + 2 * np.sin(Y * 0.07)) * np.sin(Y * 0.3) + 0.08 * pap)
    blend_px(a, pap & (np.abs(np.sin(X * 0.9 + 3 * np.sin(Y * 0.25) + Y * 0.4)) < 0.09), COLL_R[4], 0.45)
    ret = derm & ~pap                                                    # reticular dermis: collagen bundles woven both ways
    wv = np.sin(X * 0.055 + 1.3 * np.sin(Y * 0.041)) * np.sin(Y * 0.085 + 1.1 * np.sin(X * 0.033)) > 0
    b1 = np.abs(np.sin(Y * 0.55 + 1.6 * np.sin(X * 0.07) + 0.4 * np.sin(X * 0.6)))
    b2 = np.abs(np.sin((X * 0.42 - Y * 0.4) * 0.85 + 1.8 * np.sin(Y * 0.07) + 0.4 * np.sin((X + Y) * 0.6)))
    bv = np.where(wv, b1, b2); bund = ret & (bv < 0.34)
    paint(a, bund, COLL_R, 0.22 + 0.7 * (0.34 - bv) / 0.34 - 0.25 * u)
    blend_px(a, ret & (bv >= 0.34) & (bv < 0.45), DERM_R[0], 0.35)
    fbc = Cells(X, Y, z, (10.0, 7.5), seed=41.0)
    blend_px(a, derm & ((fbc.rx / 2.0) ** 2 + (fbc.ry / 0.75) ** 2 < 1) & (fbc.h > 0.5), hx('#8a3a44'), 0.6)     # fibroblasts
    # ---- fat: two sizes of lobule septa around adipocytes with flattened rim nuclei
    fc = Cells(X, Y, z, (19.0, 16.0), seed=53.0)
    ins = fat & fc.inside(0.05)
    paint(a, ins, FAT_R, fc.dome(light=(-0.6, -0.5), k=0.24, base=0.66, rim=0.34, var=0.12, inset=0.05)); a[fat & ~ins] = FAT_R[0]
    ang = np.arctan2(fc.ny, fc.nx); sig = fat & (fc.gap > 0.05) & (fc.gap < 0.05 + max(0.05, 1.3 / (16 * z))) & (np.cos(ang - fc.h * 6.283) > 0.88)
    a[sig] = hx('#7a5a30')
    a[ins & (((fc.nx + 0.38) / 0.17) ** 2 + ((fc.ny + 0.42) / 0.1) ** 2 < 1)] = hx('#fff8dc')
    lc = Cells(X, Y, z, (74.0, 50.0), seed=57.0); sw = max(2.0 / 50.0, 1.0 / (50.0 * z)); sep = fat & (lc.gap < sw)
    a[sep] = hx('#e6c9a0'); a[sep & (lc.gap < sw * 0.35)] = hx('#b89a70'); a[sep & (np.abs(lc.gap - sw * 0.6) < max(0.004, 0.5 / (50 * z))) & (lc.h > 0.4)] = ART
    # ---- living epidermis
    ixb = np.floor(X / 4.6); frb = X / 4.6 - ixb; hgt = yd - Y
    paint(a, bas, BAS_R, 0.62 - 0.25 * (frb - 0.5) - 0.12 * hgt / 4.6 + 0.12 * (hsh(ixb, 7.0, 11.0) - 0.5))
    a[bas & (np.abs(frb - 0.5) > 0.5 - max(0.04, 0.8 / (4.6 * z)))] = BAS_R[0]
    bn = bas & (((frb - 0.46) * 4.6 / 1.3) ** 2 + ((hgt - 2.1) / 1.5) ** 2 < 1); a[bn] = NUC_R[2]; a[bn & (frb < 0.46)] = NUC_R[3]
    mel = bas & (hgt > 3.0) & speckle(X, Y, 1.0, 73.0, 0.5, 0.3); a[mel] = hx('#7a4636')                        # pigment caps
    sc = Cells(X, Y, z, (6.4, 4.8), seed=21.0); sc.paint(a, spin, SPIN_R, base=0.64, k=0.3, rim=0.22, border_px=0.8)
    nm, q_, dx_, dy_ = sc.nucleus(off=(-0.15, -0.1), r=(0.40, 0.32), lump=0.2); nm &= spin
    paint(a, nm, NUC_R, 0.62 - 0.4 * (dx_ + dy_) - 0.2 * q_)
    if z >= 2: a[nm & speckle(X, Y, 0.7, 91.0, 0.45, 0.28)] = NUC_R[1]
    _, gg, gk, gy_, gr, gs = vor2(X / 11.0, (Y - 134) / 2.0, 31.0, 0.6)
    paint(a, gran, GRAN_R, 0.62 - 0.3 * (gr * 2 + gs * 1.8) + 0.1 * (hsh(gk, gy_, 9.0) - 0.5)); a[gran & (gg < max(0.03, 0.75 / (4 * z)))] = GRAN_R[0]
    a[gran & speckle(X, Y, 1.1, 71.0, 0.35, 0.26)] = hx('#8a4a52')
    rr2 = (Y - ys) / 1.25; row = np.floor(rr2); fr_ = rr2 - row; bx = (X + 7.3 * row + 4 * hsh(row, 2.0, 3.0)) / 13.0; bi = np.floor(bx); fb_ = bx - bi
    paint(a, corn, CORN_R, 0.74 - 0.08 * row + 0.2 * (hsh(bi, row, 1.0) - 0.5) - 0.25 * (fr_ - 0.5))
    a[corn & ((fr_ < max(0.14, 0.5 / (1.25 * z))) | (fb_ < max(0.02, 0.6 / (13 * z))))] = CORN_R[0]
    for (gx, gy), r in ((ECC_C, 19.0), (APO_C, 37.0)):                   # connective tissue + capillaries wrapped around each coil
        q = np.hypot((X - gx) / r, (Y - gy) / (r * 0.94)) * (1 + 0.05 * np.sin(5 * np.arctan2(Y - gy, X - gx)))
        m = (Y > yd + 8) & (q < 1) & (BAYF < np.clip((1 - q) * 5, 0, 1)); paint(a, m, ramp('#4e1c24', '#7a3038', '#94444a', '#a85652', '#b86660'), 0.6 - 0.35 * q)
        a[m & (np.abs(np.sin(q * 15 + 1.5 * np.sin(np.arctan2(Y - gy, X - gx) * 4))) < 0.16)] = hx('#c47a6c')
        a[m & (np.abs(q - 0.93 + 0.03 * np.sin(9 * np.arctan2(Y - gy, X - gx))) < 0.7 / r)] = RBC
    im = Image.fromarray(a); _ax_extras(im, v)
    b = np.array(im); a = np.where(skin[..., None], b, a)
    # ---- follicles (drawn per pixel so the sheaths keep their layers at any zoom); a few lifting scales on the surface
    for x0, fb, big in ((F2, FB2, 0.8), (F0, FB, 1.0)):
        L = math.hypot(fb[0] - x0, fb[1] - AX_S); uu = ((fb[0] - x0) / L, (fb[1] - AX_S) / L)
        s, n = fol_fields(X, Y, x0, uu); hw = fol_half(s * FL / L) * big; q = np.abs(n) / hw
        cap = np.hypot(s - L, n) / (10.2 * big)                          # rounded bulb
        fm = skin & (((s > -2) & (s < L) & (q < 1)) | (cap < 1)); core = np.where(s < L, q, cap)
        lit = 0.6 - 0.3 * n / hw
        paint(a, fm, ramp('#8a5040', '#d8a88e', '#e6b89c', '#f6dcc8', '#fff0e2'), lit)
        a[fm & (np.abs(core - 0.62) < np.maximum(0.05, 0.5 / (hw * z)))] = hx('#c08a72')                     # outer | inner root sheath
        a[fm & (core < 0.60) & (np.abs(np.sin(s * 1.1 + np.abs(n) * 0.9)) < 0.22)] = hx('#e0ae92')     # inner sheath cells
        a[fm & (core > 0.66) & (np.abs(np.sin(s * 0.9)) < 0.16)] = hx('#cf9c84')
        a[fm & ~erode(fm)] = hx('#8a5040')
        lum = fm & (s < 34 * L / FL) & (q < 0.74 - 0.35 * np.clip(s / 34, 0, 1)); a[lum] = hx('#5a2e28')     # open funnel around the shaft
        pp = np.hypot((s - L - 4.5 * big) / (3.8 * big), n / (3.0 * big)); a[pp < 1] = hx('#c8605a'); a[pp < 0.45] = ART    # papilla
        mtx = fm & (s > L - 10 * big) & (pp >= 1) & (core < 0.7) & speckle(X, Y, 1.5, 83.0, 0.6, 0.3); a[mtx] = hx('#6a4434')
        hwid = 2.9 * big
        bend = np.where(s < 0, 0.0011 * s * s, 0.0)                       # the hair leaves the skin bending outward (viewer's left)
        hn = n + bend * 1.6; hm = (np.abs(hn) < hwid * np.clip((L - s) / 5 + 0.6, 0.55, 1)) & (s < L - 1) & (s > -190)
        paint(a, hm, HAIR_R, 0.55 - 0.5 * hn / hwid); a[hm & (np.abs(hn + 0.3 * hwid) < max(0.35, 0.6 / z))] = HAIR_R[4]
        a[hm & (np.abs(np.abs(hn) - hwid) < max(0.3, 0.7 / z))] = HAIR_R[0]
        a[hm & (np.abs(np.sin(s * 0.8 + hn * 0.25)) < 0.12) & (s < 4)] = HAIR_R[1]
    S = dict(base=a, X=X, Y=Y, skin=skin)
    if len(_AXC) > 2: _AXC.clear()
    _AXC[key] = S
    return S

def _ax_extras(im, v):
    """vessels, loops, nerve twig, arrector muscles, oil glands (behind the follicles)"""
    d = ImageDraw.Draw(im); z = v.z; T = v.T; W_ = lambda w: max(1, int(round(w * z)))
    def ln(pts, w, c0, c1, w2=0.6):
        q = [T(p) for p in pts]; d.line(q, fill=c0, width=W_(w) + 1, joint="curve"); d.line(q, fill=c1, width=W_(w * w2 + 0.2), joint="curve")
    xs = np.arange(-40, 440, 3.0)
    for x in np.arange(-38, 440, 19.0):                                   # capillary loops: one per papilla
        xp = x + 4.2; top = float(ax_yd(xp)) + 3.0
        ln([(xp - 1.7, 176), (xp - 1.6, top + 4), (xp, top), (xp + 1.6, top + 4), (xp + 1.7, 176)], 1.1, hx('#8a2434'), hx('#d8505a'))
    ln([(x, 177 + 1.5 * math.sin(x / 17.0)) for x in xs], 2.6, hx('#6a1420'), ART)                                # superficial plexus
    ln([(x, 254 + 3 * math.sin(x / 31.0)) for x in xs], 4.0, hx('#5a1018'), RBC); ln([(x, 248 + 3 * math.sin(x / 31.0 + 0.4)) for x in xs], 3.4, hx('#3a0a12'), hx('#7a1c2a'))
    for x in (60.0, 150.0, 188.0, 372.0): ln([(x, 250), (x + 5, 225), (x - 3, 200), (x + 2, 178)], 1.8, hx('#6a1420'), ART)
    nv = [(x, 203 + 5 * math.sin(x / 37.0)) for x in xs]; ln(nv, 2.6, hx('#b8a070'), hx('#f0e0a8'))                # nerve twig
    for x in (40.0, 160.0, 345.0): ln([(x, 203 + 5 * math.sin(x / 37.0)), (x + 5, 186), (x - 1, 168), (x + 1, float(ax_yd(x)) + 2)], 1.0, hx('#b8a070'), hx('#f0e0a8'))
    for p0, p1, k in ((fol_pt(82, -8), (206.0, 157.0), 1.0), ((34.0, 200.0), (-6.0, 158.0), 0.8)):               # arrector pili
        for j in range(5):
            o = (j - 2) * 1.7 * k; mx, my = (p0[0] + p1[0]) / 2 + o * 1.5, (p0[1] + p1[1]) / 2 + 4 + o * 1.5
            pts = smooth_path([p0, (mx, my), (p1[0] + o * 1.3, p1[1])], 8).pts
            d.line([T(q) for q in pts], fill=hx('#8a3a3a') if j % 2 else hx('#a84a46'), width=W_(1.9 * k))
    for (gx, gy), k in (((268.0, 196.0), 1.0), ((47.0, 182.0), 0.62)):                                              # oil glands: grape bunches
        for ox, oy, r in ((-8, -4, 5.0), (-2, 3, 6.2), (4, -5, 5.6), (7, 4, 5.8), (1, 10, 5.0)):
            X_, Y_ = T((gx + ox * k, gy + oy * k)); r *= k * z
            d.ellipse([X_ - r - 1, Y_ - r - 1, X_ + r + 1, Y_ + r + 1], fill=OIL_R[0]); d.ellipse([X_ - r, Y_ - r, X_ + r, Y_ + r], fill=OIL_R[1])
            d.ellipse([X_ - r, Y_ - r, X_ + r * 0.6, Y_ + r * 0.6], fill=OIL_R[3])
            for j in range(4):
                an = j * 1.7 + ox; q = 0.9 * k * z; c = (X_ + math.cos(an) * r * 0.5, Y_ + math.sin(an) * r * 0.5)
                d.ellipse([c[0] - q, c[1] - q, c[0] + q, c[1] + q], fill=OIL_R[4] if j % 2 else OIL_R[2])
    ln([(262, 189), fol_pt(54, 7)], 4.0, OIL_R[0], OIL_R[3]); ln([(43, 178), (30, 172)], 2.6, OIL_R[0], OIL_R[3])

AX_HAIRS = [(60, 140, 10, -60, 9), (150, 135, 110, -60, 13), (330, 140, 270, -80, 12), (385, 140, 350, -80, 16)]
def ax_flow(im, v, t):
    """red cells in the deep vessel pair"""
    d = ImageDraw.Draw(im); z = v.z
    for k in range(44):
        x = -40 + (k * 11.0 + t * 16) % 480; X_, Y_ = v.T((x, 254 + 3 * math.sin(x / 31.0))); r = 1.25 * z
        if -5 < X_ < LW + 5: d.ellipse([X_ - r, Y_ - r * 0.7, X_ + r, Y_ + r * 0.7], fill=hx('#ff8a7a') if k % 3 == 0 else hx('#f0606a'))

def ecc_front(t):
    """cooling sweat: a continuous column that advances in pulses (0.8 s apart), through the corkscrew to the pore at 7.0"""
    L = ECC.L; u = (t - 5.1) / 1.9
    if u <= 0: return 0.30 * L
    f = min(1.0, u); k = f * 2.4; i = math.floor(k); f = (i + ease(k - i)) / 2.4
    return L * lerp(0.30, 1.0, min(1.0, f))

def cool_cam(t): return cam_keys([(4.9, 1.2, 120.0, 226.0), (5.8, 1.55, 112.0, 207.0), (6.35, 1.6, 112.0, 203.0), (7.0, 2.5, 106.0, 148.0)], t)
def bead(d, v, x, y, r):
    """a clear drop sitting on the skin: dome with a bright rim"""
    X_, Y_ = v.T((x, y)); r *= v.z
    if r < 1: return
    for k, (q, c) in enumerate(((1.0, hx('#4a8898')), (0.90, SWT_R[1]), (0.78, SWT_R[2]))):
        o = -0.07 * r * k; d.pieslice([X_ - r * q + o, Y_ - r * q + o * 2, X_ + r * q + o, Y_ + r * q + o * 2], 180, 360, fill=c)
    d.rectangle([X_ - r + 1, Y_ - 1, X_ + r - 1, Y_ + 1], fill=SWT_R[1])
    d.arc([X_ - r * 0.72, Y_ - r * 0.78, X_ + r * 0.72, Y_ + r * 0.6], 195, 262, fill=(255, 255, 255), width=max(1, int(r * 0.12)))
    d.arc([X_ - r * 0.8, Y_ - r * 0.8, X_ + r * 0.8, Y_ + r * 0.6], 310, 350, fill=SWT_R[3], width=max(1, int(r * 0.08)))

def ax_frame(v, t):
    S = ax_static(v); im = Image.fromarray(S['base'].copy()); ax_flow(im, v, t)
    pre = np.array(im)
    draw_gland(im, v, APO, APO_COIL_L, 9.6, 5.2, 5.2, 2.4, APO_R, CRM_R, apo_front(t), t, squeeze=1.0, wrap=True, bg=hx('#7a3038'))
    draw_gland(im, v, ECC, ECC_COIL_L, 4.4, 3.2, 2.0, 1.2, ECC_R, SWT_R, ecc_front(t), t, squeeze=0.5, bg=hx('#7a3038'))
    return im, S

def apo_front(t):
    """thick sweat: cream column squeezed along, in the duct mouth at 10.2"""
    L = APO.L; u = (t - 9.0) / 1.25
    if u <= 0: return 0.35 * L
    f = min(1.0, u); k = f * 2.0; i = math.floor(k); f = (i + ease(k - i)) / 2.0
    return L * lerp(0.35, 1.0, f)

def finish_ax(im, v, t, S, hairs):
    a = np.array(im); em = (a == np.array(P['bg'], np.uint8)).all(2); a[em] = air_back(v, t, hairs)[em]
    a = np.array(fade_top(Image.fromarray(a)))
    return compose(Image.fromarray(a), air_back(v, t, hairs), grid=False)

def sc_cool(t):
    z, c = cool_cam(t); v = View(z, c); im, S = ax_frame(v, t); d = ImageDraw.Draw(im)
    X_, Y_ = v.T(PORE); r = 1.8 * z
    d.ellipse([X_ - r, Y_ - r * 0.5, X_ + r, Y_ + r * 0.7], fill=hx('#7a3a30')); d.ellipse([X_ - r * 0.6, Y_ - r * 0.3, X_ + r * 0.6, Y_ + r * 0.5], fill=SWT_R[2] if t > 6.95 else hx('#4a2420'))
    if t > 6.95:                                                          # beads into a drop, rolls 3 px, a second one joins
        g1 = ease((t - 6.95) / 0.75); roll = ease((t - 7.75) / 0.35); g2 = ease((t - 7.85) / 0.5); mrg = ease((t - 8.25) / 0.2)
        x1 = PORE[0] + 8.5 * roll; r1 = 7.0 * g1 * (1 + 0.04 * math.sin(t * 9)) + 1.6 * mrg
        if g2 > 0 and mrg < 1: bead(d, v, lerp(PORE[0], x1, mrg), PORE[1] + 0.6, 4.6 * g2 * (1 - 0.6 * mrg))
        bead(d, v, x1, PORE[1] + 0.8, r1)
    fg_particles(im, t, hx('#bfeaf6'), xs=(0, 22), ys=(300, 470))
    return finish_ax(im, v, t, S, AX_HAIRS), v

def thick_cam(t): return cam_keys([(8.9, 1.28, 280.0, 216.0), (10.05, 1.34, 283.0, 214.0), (10.85, 2.2, 244.0, 158.0)], t)
def sc_thick(t):
    z, c = thick_cam(t); v = View(z, c); im, S = ax_frame(v, t); d = ImageDraw.Draw(im)
    if t > 10.2:                                                          # cream turns in at the funnel and creeps up beside the hair
        up = 34.0 * (1 - ease((t - 10.25) / 0.85)); a = np.array(im)
        s, n = fol_fields(S['X'], S['Y']); hw = fol_half(s)
        edge = up + 1.6 * np.sin(n * 0.9 + t * 3)
        m = S['skin'] & (s > edge - 1) & (s < 37) & (np.abs(n) < hw * (0.74 - 0.35 * np.clip(s / 34, 0, 1))) & (np.abs(n) > 2.9)
        paint(a, m, CRM_R, 0.52 - 0.012 * s + 0.12 * np.sin(s * 0.8 + t * 5) - 0.25 * n / hw); a[m & (np.abs(s - edge) < 1.2)] = CRM_R[4]
        w = ease((t - 11.0) / 0.9)                                        # wells up over the rim
        if w > 0:
            sf = ax_surf(S['X']); h = (6.5 * w) * np.clip(1 - ((S['X'] - F0 + 1) / (9 + 13 * w)) ** 2, 0, 1) ** 0.6
            m = (S['Y'] < sf + 1) & (S['Y'] > sf - h) & (np.abs(n + 0.0018 * np.minimum(s, 0) ** 2) > 2.9)
            paint(a, m, CRM_R, 0.30 + 0.42 * (sf - S['Y']) / np.maximum(h, 0.5) - 0.02 * (S['X'] - F0)); a[m & ~erode(m)] = CRM_R[1]
            a[m & (np.abs(S['Y'] - sf + h) < 1.6 / z)] = CRM_R[4]
        im = Image.fromarray(a)
    fg_particles(im, t, hx('#f3e2c0'), xs=(0, 22), ys=(300, 470))
    return finish_ax(im, v, t, S, AX_HAIRS), v

# ============================== SF: the skin surface + one hair, where the bacteria live (beats 4, 8 exit, 9; brief sec. 6) ==============================
SF_S = 318.0
HB = (163.0, 400.0); HU = (-0.232, -0.9727)                             # hair axis: base point (in the follicle) and direction (up, leaning left)
HW = 20.0                                                              # hair half-width
def sf_hair(X, Y):
    """(s up the hair from HB, n = signed distance from the axis, + = viewer's right)"""
    dx, dy = np.asarray(X, float) - HB[0], np.asarray(Y, float) - HB[1]
    return dx * HU[0] + dy * HU[1], -dx * HU[1] + dy * HU[0]
def hair_pt(s, n): return (HB[0] + s * HU[0] - n * HU[1], HB[1] + s * HU[1] + n * HU[0])
HX = hair_pt((HB[1] - SF_S) / 0.9727, 0.0)[0]                           # where the axis crosses the skin surface (~143)
def sf_surf(X):
    X = np.asarray(X, float)
    dip = 9.0 * np.exp(-((np.abs(X - HX) - 22.0) / 10.0) ** 2)            # the skin dips into the follicle mouth beside the hair
    return SF_S + 2.2 * np.sin(X * 0.043 + 0.8) + 1.1 * np.sin(X * 0.13) + dip

BALL_R = 5.0
def _gen_cluster(cx, n, seed, rows=(5, 4, 3)):
    """grape-like heap sitting on the surface: base row, then balls in the gaps above"""
    rr = random.Random(seed); out = []; w = rows[0]; y0 = 0; k = 0
    for j, m in enumerate(rows):
        for i in range(m):
            if k >= n: break
            x = cx + (i - (m - 1) / 2) * 9.3 + rr.uniform(-0.9, 0.9); r = BALL_R * rr.uniform(0.88, 1.08)
            out.append([x, float(sf_surf(x)) - r * 0.82 - j * 8.0 + rr.uniform(-0.7, 0.7), r, rr.random()]); k += 1
    return out
MAIN_X = 198.0
CLUSTERS = [_gen_cluster(MAIN_X, 11, 3, (5, 4, 2)), _gen_cluster(94.0, 8, 5, (4, 3, 1)), _gen_cluster(43.0, 5, 6, (3, 2)), _gen_cluster(247.0, 5, 8, (3, 2)),
            _gen_cluster(8.0, 4, 9, (3, 1)), _gen_cluster(-30.0, 6, 10, (4, 2)), _gen_cluster(292.0, 7, 12, (4, 3))]
HAIR_B = [[*hair_pt(s_, n_), BALL_R * r_, h_] for s_, n_, r_, h_ in ((124, 15, 1.0, .2), (133, 18, .95, .5), (126, 23, 1.0, .7), (178, -17, 1.0, .3), (187, -15, .95, .6),
          (183, -23, 1.0, .1), (192, -22, .9, .8), (232, 14, .95, .4), (241, 16, 1.0, .9), (112, -19, 1.0, .35), (105, -16, .95, .75), (103, -24, .9, .15))]
BALLS = [b for c in CLUSTERS for b in c] + HAIR_B                       # [x, y, r, hash]
MAIN_I = 6                                                              # the ball the camera pulls out of (second row of the main cluster)
def _rod(x, y, an, L, r0, r1, h): return [x, y, an, L, r0, r1, h]
_hr = lambda s, n, da, L, r0, r1, h: _rod(*hair_pt(s, n), math.atan2(HU[1], HU[0]) + da, L, r0, r1, h)
RODS = [_hr(163, 9, 0.5, 15, 4.0, 4.9, .3), _hr(172, 17, -0.42, 14, 4.4, 3.8, .6), _hr(206, 2, 0.95, 16, 4.0, 4.8, .2), _hr(214, 12, 0.1, 14, 4.6, 3.9, .7),
        _hr(146, -8, -0.6, 14, 3.9, 4.7, .5), _hr(224, -12, 0.35, 15, 4.5, 3.9, .9), _hr(146, 22, 0.15, 13, 4.0, 4.6, .4),
        _rod(69.0, float(sf_surf(69.0)) - 4.0, -0.12, 15, 4.0, 4.9, .35), _rod(66.0, float(sf_surf(66)) - 10.5, 0.55, 14, 4.6, 3.9, .65),
        _rod(222.0, float(sf_surf(222.0)) - 4.0, 0.08, 15, 4.8, 4.0, .45), _rod(21.0, float(sf_surf(21.0)) - 4.2, 0.1, 14, 4.0, 4.6, .55), _rod(268.0, float(sf_surf(268.0)) - 4.2, -0.1, 15, 4.0, 4.8, .15)]

def _win(X0, Y0, R):
    x0, x1 = max(0, int(X0 - R - 3)), min(LW, int(X0 + R + 4)); y0, y1 = max(0, int(Y0 - R - 3)), min(LH, int(Y0 + R + 4))
    return (slice(y0, y1), slice(x0, x1)) if x1 > x0 and y1 > y0 else None

def _tone(v_, sl): return np.clip(np.floor(v_ * 4 + BAYF[sl] - 0.5), 0, 3).astype(int)

def draw_ball(a, X0, Y0, R, h, pinch=0.0, glow=0.0):
    """coccus: a smooth ball with a finely bumpy skin (SEM), 4 tones, off-centre sheen, no dark centre dot. pinch 0..1 = a ring
    groove deepens into a figure-8 (dividing pair)"""
    ax = h * 6.283; ca, sa = math.cos(ax), math.sin(ax); sp = 0.42 * pinch * R; r = R * (1 - 0.12 * pinch)
    sl = _win(X0, Y0, R * 1.5)
    if sl is None: return
    gx, gy = XX[sl] - X0, YY[sl] - Y0; u, w = gx * ca + gy * sa, -gx * sa + gy * ca
    q1, q2 = np.hypot(u - sp, w) / r, np.hypot(u + sp, w) / r; q = np.minimum(q1, q2); m = q < 1
    nx, ny = gx - np.where(q1 < q2, sp, -sp) * ca, gy - np.where(q1 < q2, sp, -sp) * sa
    v_ = 0.66 - 0.46 * (0.6 * nx + 0.75 * ny) / r - 0.18 * np.clip(q - 0.72, 0, 1) / 0.28
    if R > 9:                                                            # bumps + sticky threads once big enough
        d1, g_, kx, ky, _, _ = vor2(gx / (R * 0.17) + h * 50, gy / (R * 0.17), 7.0); v_ = v_ + 0.14 * (0.45 - d1)
    sub = a[sl]; cols = np.array(COC_R[1:5], np.uint8)
    out = (q < 1 + 1.6 / R) & ~m; sub[out] = P['ink']
    sub[m] = cols[_tone(v_, sl)[m]]
    sub[m & (q > 1 - max(0.1, 1.05 / r))] = COC_R[0]
    if pinch > 0.15: sub[m & (np.abs(u) < max(0.6, 0.05 * R)) & (np.abs(q1 - q2) < 0.4)] = COC_R[0]
    hl = np.hypot((nx + 0.36 * r) / 0.26, (ny + 0.42 * r) / 0.17) < r; sub[m & hl & (q < 0.8)] = hx('#e4ffe6')
    if glow > 0: sub[m] = np.clip(sub[m] * (1 + 0.35 * glow) + 14 * glow, 0, 255).astype(np.uint8)
    a[sl] = sub

def draw_rod(a, X0, Y0, an, L, r0, r1, h, glow=0.0):
    """club-shaped rod: capsule wider at one end, faint split ring, same light"""
    ca, sa = math.cos(an), math.sin(an); sl = _win(X0, Y0, L / 2 + max(r0, r1) * 1.2)
    if sl is None: return
    gx, gy = XX[sl] - X0, YY[sl] - Y0; u, w = gx * ca + gy * sa, -gx * sa + gy * ca
    w = w + 0.10 * L * ((u / (L / 2)) ** 2 - 0.4) * (1 if h > 0.5 else -1)   # slight bend
    h2 = L / 2 - 0.5 * (r0 + r1) / 2; uu = np.clip(u, -h2, h2); rr = r0 + (r1 - r0) * (uu + h2) / (2 * h2)
    q = np.hypot(u - uu, w) / rr; m = q < 1
    v_ = 0.68 - 0.5 * (0.5 * ((u - uu) * ca - w * sa) + 0.86 * ((u - uu) * sa + w * ca)) / rr - 0.15 * np.clip(q - 0.7, 0, 1) / 0.3
    if r0 > 8: d1, *_ = vor2(u / (r0 * 0.28) + h * 50, w / (r0 * 0.28), 9.0); v_ = v_ + 0.12 * (0.45 - d1)
    sub = a[sl]; R = rr; sub[(q < 1 + 1.6 / R) & ~m] = P['ink']
    sub[m] = np.array(ROD_R[1:5], np.uint8)[_tone(v_, sl)[m]]; sub[m & (q > 1 - np.maximum(0.1, 1.05 / R))] = ROD_R[0]
    ring = (h - 0.5) * 0.5 * L; sub[m & (np.abs(u - ring) < max(0.5, 0.05 * r0)) & (q < 0.85)] = ROD_R[1]
    if glow > 0: sub[m] = np.clip(sub[m] * (1 + 0.35 * glow) + 14 * glow, 0, 255).astype(np.uint8)
    a[sl] = sub

_SFC = {}
def sf_static(v):
    """scaly skin surface in side view (stacked corneocyte plates, granular cells, living cells down to the dermis) and one hair
    trunk with roof-tile cuticle scales, edge to edge"""
    key = (round(v.z, 4), round(v.c[0], 2), round(v.c[1], 2))
    if key in _SFC: return _SFC[key]
    X, Y, z = v.WX, v.WY, v.z
    a = np.empty((LH, LW, 3), np.uint8); a[:] = P['bg']
    ys = sf_surf(X); D_ = Y - ys; s, n = sf_hair(X, Y)
    gap = 5.0 + 4.0 * np.exp(-np.clip(D_, 0, None) / 16.0)                # the follicle mouth: a cleft around the hair
    cleft = (np.abs(n) < HW + gap) & (D_ > 0); hair = np.abs(n + 0.0) < HW * (1 + 0.02 * np.sin(s * 0.63))
    skin = (D_ >= 0) & ~cleft
    dm = 112.0 + 7.0 * np.sin(X * 0.11) + 3 * np.sin(X * 0.31)
    corn = skin & (D_ < 38); gran = skin & (D_ >= 38) & (D_ < 56); liv = skin & (D_ >= 56) & (D_ < dm); derm = skin & (D_ >= dm)
    # corneum: flat overlapping plates (one plate is clearly bigger than a bacterium), a few curling up at the surface
    h = 6.4; r_ = D_ / h + 0.10 * np.sin(X * 0.06); row = np.floor(r_); fy = r_ - row
    bx = (X + 21.0 * row + 13 * hsh(row, 2.0, 3.0)) / 46.0; bi = np.floor(bx); fx = bx - bi; hh = hsh(bi, row, 1.0)
    paint(a, corn, CORN_R, 0.80 - 0.05 * row + 0.22 * (hh - 0.5) - 0.42 * (fy - 0.35) - 0.10 * np.abs(fx - 0.4))
    a[corn & (np.abs(np.sin(X * 0.9 + 5 * hh)) < 0.06) & (np.abs(fy - 0.5) < 0.3)] = CORN_R[1]
    a[corn & ((fy < max(0.11, 0.7 / (h * z))) | (fx < max(0.012, 0.7 / (46 * z))))] = CORN_R[0]
    a[corn & (fy > max(0.11, 0.7 / (h * z))) & (fy < max(0.11, 0.7 / (h * z)) + max(0.12, 0.8 / (h * z))) & (row < 4)] = CORN_R[4]
    gc = Cells(X, Y, z, (30.0, 7.0), seed=31.0); gc.paint(a, gran, GRAN_R, base=0.6, k=0.24, rim=0.25)
    a[gran & speckle(X, Y, 2.3, 71.0, 0.45, 0.28) & (gc.gap > 0.1)] = hx('#8a4a52')
    lv = Cells(X, Y, z, (21.0, 16.0), seed=22.0); lv.paint(a, liv, SPIN_R, base=0.58, k=0.3, rim=0.26, border_px=1.0)
    pr = liv & (lv.gap < 0.16) & (np.abs(np.sin((lv.rx - lv.ry) * 1.9)) < 0.3) & (lv.gap > 0.05); a[pr] = SPIN_R[1]         # spiny bridges between cells
    nm, q_, dx_, dy_ = lv.nucleus(off=(-0.16, -0.1), r=(0.36, 0.30), lump=0.22); nm &= liv
    paint(a, nm, NUC_R, 0.62 - 0.4 * (dx_ + dy_) - 0.2 * q_); a[nm & speckle(X, Y, 1.7, 91.0, 0.5, 0.28)] = NUC_R[1]
    paint(a, derm, DERM_R, 0.6 + 0.1 * np.sin(X * 0.2) - 0.004 * (D_ - 112)); a[derm & (np.abs(np.sin(Y * 0.35 + 1.5 * np.sin(X * 0.06))) < 0.2)] = COLL_R[1]
    cp = derm & (np.abs(D_ - dm - 16 - 3 * np.sin(X * 0.09)) < 4.5); a[cp] = ART; a[cp & (np.abs(D_ - dm - 16 - 3 * np.sin(X * 0.09)) < 3.0)] = RBC
    # cleft around the hair: shadowed sheath wall
    paint(a, cleft, ramp('#3a1c18', '#5a2e28', '#7a4438', '#96604e', '#b07a64'), 0.62 - 0.012 * np.clip(D_, 0, 60) - 0.02 * np.abs(n - 0))
    # hair: cylinder light + overlapping cuticle scales pointing up and out
    e = n / HW; ph = (s - 5.0 * np.sqrt(np.clip(1 - e * e, 0, 1)) + 1.5 * np.sin(n * 0.5 + 2.0 * np.floor(s / 10.0))) / 10.0; ri = np.floor(ph); fr = ph - ri
    paint(a, hair, HAIR_R, 0.62 - 0.42 * (e + 0.35) ** 2 - 0.18 * (e > 0.45) + 0.26 * (fr - 0.45) + 0.1 * (hsh(ri, np.floor(n / 9.0 + ri * 0.4), 4.0) - 0.5))
    a[hair & (fr > 1 - max(0.08, 0.9 / (10 * z)))] = HAIR_R[4]; a[hair & (fr < max(0.07, 0.8 / (10 * z)))] = HAIR_R[0]
    a[hair & (np.abs(np.abs(n) - HW) < max(0.8, 1.0 / z))] = HAIR_R[0]
    S = dict(base=a, X=X, Y=Y, ys=ys, D=D_, s=s, n=n, hair=hair, air=~hair & (D_ < 0), cleft=cleft)
    if len(_SFC) > 2: _SFC.clear()
    _SFC[key] = S
    return S

SF_HAIRS = [(70, 340, 10, 40, 15), (262, 330, 214, 30, 19), (300, 330, 290, 40, 12), (-10, 330, -60, 60, 16)]
def cream_prof(t):
    """thick sweat: wells up beside the hair (collar on the hair), then slides down the hair and out over the skin onto the clusters"""
    up = ease((t - 12.7) / 1.0); dn = ease((t - 14.75) / 1.5)
    return dict(col=lerp(0.0, 62.0, up) * (1 - 0.72 * dn), half=lerp(24.0, 33.0, up) + 98.0 * dn, hgt=lerp(2.0, 15.0, up) + 6.0 * dn, dn=dn)

def cream_mask(S, c, t):
    X, Y, n = S['X'], S['Y'], S['n']
    off = np.abs(X - HX - 2); prof = np.clip(1 - (off / c['half']) ** 4, 0, 1) ** 0.5
    hg = c['hgt'] * prof * (1 + 0.10 * np.sin(X * 0.16 + t * 1.5) + 0.06 * np.sin(X * 0.37))
    film = (S['D'] > -hg) & (S['D'] < 0.8) & (off < c['half'])
    ht = -S['D'] - hg * 0.7                                              # collar hugging the hair, thinner toward the top
    w = np.clip(1 - ht / np.maximum(c['col'], 1.0), 0, 1)
    col = (np.abs(n) < HW + 8.5 * w ** 0.7 + 1.0 * np.sin(S['s'] * 0.3 + t)) & (ht > -4) & (ht < c['col'] + 2.5 * np.sin(n * 0.4 + 1)) & (S['D'] < 2)
    fill = S['cleft'] & ~S['hair'] & (S['D'] < 46)
    return film, col, fill, hg

def sf_frame(v, t, cream=None, light=1.0, pool=None, pinch=0.0, glow=0.0, pulse=None, bact=1.0):
    """surface scene: backdrop + tissue + hair, cream under / over the bacteria, light (0..1) with an optional bright pool"""
    S = sf_static(v); a = S['base'].copy(); z = v.z
    bk = air_back(v, t, SF_HAIRS); a[S['air']] = bk[S['air']]
    film = col = None
    if cream is not None:
        film, col, fill, hg = cream_mask(S, cream, t)
        vv = 0.46 - 0.30 * S['D'] / 26.0 * -1 * 0.6 - 0.05 * np.abs(S['n']) / 10 + 0.08 * np.sin(S['X'] * 0.2 + t * 2) * np.sin(S['Y'] * 0.25)
        paint(a, fill, CRM_R, 0.34 - 0.008 * np.clip(S['D'], 0, 40)); m = (film | col) & ~S['hair']; paint(a, m, CRM_R, np.clip(vv, 0.1, 0.8))
        hm = col & S['hair']; blend_px(a, hm, CRM_R[2], 0.72); a[hm & (np.abs(S['n'] + 11) < 1.6)] = CRM_R[4]
        un = film | col; a[un & ~erode(un) & (S['D'] < -0.5)] = CRM_R[4]
        a[un & speckle(S['X'], S['Y'] + t * 1.5, 5.0, 133.0, 0.45, 0.22)] = CRM_R[4]
    # thin sticky threads between neighbouring balls (their slime), then rods, then balls back to front
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for i, (x, y, r, h) in enumerate(BALLS):
        for j in range(i + 1, min(i + 6, len(BALLS))):
            x2, y2 = BALLS[j][:2]
            if math.hypot(x - x2, y - y2) < 13.5: d.line([v.T((x, y - 1)), v.T((x2, y2 + 2))], fill=hx('#5fbf98'), width=max(1, int(z * 0.6)))
    a = np.array(im); pre = a.copy()
    for x, y, an, L, r0, r1, h in RODS:
        X0, Y0 = v.T((x, y)); draw_rod(a, X0, Y0, an, L * z, r0 * z, r1 * z, h, glow)
    for i in sorted(range(len(BALLS)), key=lambda k: -BALLS[k][1] if k < len(BALLS) - len(HAIR_B) else 0):
        x, y, r, h = BALLS[i]; X0, Y0 = v.T((x, y)); R = r * z
        if -R * 2 < X0 < LW + R * 2 and -R * 2 < Y0 < LH + R * 2:
            near = math.exp(-((x - HX) / 70.0) ** 2) if i < len(BALLS) - len(HAIR_B) else 0.0
            pk = pinch * (1.0 if (near > 0.35 and i % 2 == 0 and i != MAIN_I) else 0.0)
            draw_ball(a, X0, Y0, R * (1 + (pulse(i) if pulse else 0.0)), h, pk, glow)
    ballm = (a != pre).any(2)
    if bact < 1.0:                                                       # unlit tenants: dim silhouettes (light only, they never move)
        a[ballm] = (a[ballm] * bact).astype(np.uint8)
    if cream is not None:                                                # the cream washes over them: a see-through film, bright upper edge
        over = film & (cream['dn'] > 0.02) & ((S['D'] > -hg * 0.62) | (BAYF < 0.25)) & ~S['hair']
        blend_px(a, over, CRM_R[2], 0.42); edge_ = film & ~S['hair'] & (np.abs(S['D'] + hg) < 1.3 / z ** 0.5) & (BAYF < 2.2 - 0.6 * z) & ~ballm; a[edge_] = CRM_R[4]
    a[~S['air']] = (a[~S['air']] * 1.0).astype(np.uint8)
    if light < 1.0 or pool is not None:
        k = np.full((LH, LW), light)
        if pool is not None:
            (px_, py_), pr, pa = pool; X0, Y0 = v.T((px_, py_)); q = np.hypot((XX - X0) / 1.1, YY - Y0) / (pr * z)
            k = np.maximum(k, light + (1 - light) * pa * np.clip(1.5 - q, 0, 1))
        k = np.floor(k * 12 + BAYF) / 12
        a = (a * np.clip(k, 0, 1)[..., None]).astype(np.uint8)
    return Image.fromarray(a), S

def finish_sf(im, v, t):
    """caption rows dither into the dusk backdrop; slight vignette"""
    a = np.array(fade_top(im)); em = (a == np.array(P['bg'], np.uint8)).all(2)
    bk = (air_back(v, t, SF_HAIRS) * 0.55).astype(np.uint8); a[em] = bk[em]
    return compose(Image.fromarray(a), bk, grid=False)

def crowd_cam(t): return cam_keys([(12.9, 1.02, 140.0, 262.0), (13.9, 1.1, 142.0, 266.0), (14.8, 1.42, 160.0, 271.0), (16.6, 1.55, 166.0, 279.0)], t)
def crowd_light(t):
    """dim -> flicker (light only, nobody moves) -> lights up at 14.0"""
    if t < 13.3: return 0.45, 0.30
    if t < 14.0: k = (0.0, 0.8, 0.15, 0.0, 1.0, 0.3, 0.05, 0.7)[int((t - 13.3) * 11) % 8]; return 0.45 + 0.2 * k, 0.30 + 0.65 * k
    k = ease((t - 14.0) / 0.35); return lerp(0.5, 1.0, k), lerp(0.4, 1.0, k)
def sc_crowd(t):
    z, c = crowd_cam(t); v = View(z, c)
    im, S = sf_frame(v, t, cream_prof(t), crowd_light(t)[0], None, bact=crowd_light(t)[1], pinch=ease((t - 15.2) / 1.1), glow=max(0.0, 1 - abs(t - 14.35) / 0.4) if t > 14 else 0.0)
    fg_particles(im, t, hx('#f3e2c0'), xs=(0, 22), ys=(300, 470))
    return finish_sf(im, v, t), v

# ============================== DR: one droplet of thick sweat touching a bacterium (beat 5) ==============================
DR_C, DR_R = (112.0, 236.0), 150.0
DR_B = (292.0, 318.0, 96.0)                                            # the round bacterium (x, y, r)
DR_MAIN = (112.0, 226.0)
DR_MOLS = [(46, 196, 0.5), (74, 300, -0.7), (166, 182, 2.6), (150, 296, 0.9), (30, 262, 2.0), (108, 356, 0.2), (180, 356, 2.9), (70, 148, 1.4), (14, 330, 0.8), (128, 140, -0.4)]
DRM_R = ramp('#4a3a28', '#78654a', '#978262', '#b7a27c', '#d2bf98')

DRC_R = ramp('#b09262', '#cdb384', '#e0cb9e', '#f0dfba', '#faf0d8')      # the droplet itself: beat 3's cream

def big_coccus(a, X0, Y0, R, t, h=0.3):
    """a bacterium filling the frame from outside: ball light, bumpy skin, the wall's mesh wrapped over it, fuzzy threads"""
    q = np.hypot(XX - X0, YY - Y0) / R; m = q < 1
    th = np.arctan2(YY - Y0, XX - X0); rim = 1 + 0.022 * np.abs(np.sin(th * 46 + 2 * np.sin(th * 9))) + 0.014 * np.sin(th * 23)
    fz = (q >= 1) & (q < rim + 0.012) & (BAYF < 0.7); a[fz] = hx('#8fe8b8')
    a[(q >= 1) & (q < 1 + 1.4 / R)] = COC_R[0]
    nx, ny = (XX - X0) / R, (YY - Y0) / R; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 1e-4, 1))
    lo, la = np.arctan2(nx, nz), np.arcsin(np.clip(ny, -1, 1))
    d1, g_, kx, ky, _, _ = vor2(lo * 9 + 5 * h, la * 9, 7.0)
    v_ = 0.42 - 0.50 * (0.6 * nx + 0.72 * ny) - 0.34 * np.clip(q - 0.66, 0, 1) / 0.34 + 0.20 * (0.45 - d1)
    paint(a, m, ramp('#0f4a48', '#17665c', '#2a947e', '#45bd94', '#8ee6a6'), v_)
    k = 0.085; f1 = np.abs(((lo + la) / k) % 1.0 - 0.5); f2 = np.abs(((lo - la) / k) % 1.0 - 0.5); lw = max(0.07, 0.55 / (k * R))
    blend_px(a, m & (f2 < lw) & (q < 0.97), COC_R[1], 0.55); blend_px(a, m & (f1 < lw) & (q < 0.97), COC_R[4], 0.38)
    nd = m & (np.hypot(f1, f2) < lw * 1.9) & (q < 0.95); blend_px(a, nd, hx('#d8ffe0'), 0.5)
    sh = np.hypot((nx + 0.36) / 0.17, (ny + 0.50) / 0.075) < 1; blend_px(a, m & sh & (BAYF < 0.6), hx('#e4ffe6'), 0.5)

def wrapped_cam(t): return cam_keys([(16.85, 0.92, 138.0, 246.0), (17.5, 1.5, 116.0, 246.0), (19.1, 1.58, 118.0, 248.0), (19.95, 1.55, 188.0, 280.0), (20.35, 1.75, 205.0, 288.0), (20.75, 3.2, 262.0, 300.0)], t)
def sc_wrapped(t):
    z, c = wrapped_cam(t); v = View(z, c); X, Y = v.WX, v.WY
    a = air_back(v, t, SF_HAIRS)
    qd = np.hypot(X - DR_C[0], Y - DR_C[1]) / DR_R; th = np.arctan2(Y - DR_C[1], X - DR_C[0]); qd = qd * (1 + 0.012 * np.sin(5 * th + t) + 0.01 * np.sin(3 * th - t * 0.7))
    dm = qd < 1
    paint(a, dm, DRC_R, 0.46 - 0.20 * (X - DR_C[0] + Y - DR_C[1]) / DR_R + 0.13 * np.sin(X * 0.05 + 2 * np.sin(Y * 0.04 + t * 0.3)) * np.sin(Y * 0.06 + t * 0.2))
    g = Cells(X + 2 * np.sin(Y * 0.05 + t * 0.6), Y + t * 1.5, z, (30.0, 30.0), seed=141.0, jit=0.9)               # oily globules in the cream
    gr = 4.0 + 8.0 * g.h; rr = np.hypot(g.rx, g.ry); gm = dm & (rr < gr) & (g.gap > 0.03)
    paint(a, gm, ramp('#a88a5c', '#e2cd9e', '#f0e0bc', '#faf0d8', '#fffaec'), 0.55 - 0.35 * (g.rx + g.ry) / gr - 0.1 * (rr / gr))
    a[gm & (rr > gr - 1.0 / z)] = hx('#b89a6a'); a[gm & (np.hypot(g.rx + gr * 0.4, g.ry + gr * 0.42) < gr * 0.16)] = hx('#ffffff')
    a[dm & speckle(X, Y + t * 2, 4.2, 143.0, 0.5, 0.15)] = hx('#c8ac78'); a[dm & speckle(X - t, Y, 9.0, 145.0, 0.35, 0.10)] = hx('#fffaec')
    rimw = 1 - 2.2 / DR_R; a[dm & (qd > rimw)] = CRM_R[3]; a[dm & (qd > rimw - 0.02) & (qd <= rimw) & (np.sin(th + 2.4) > 0.2)] = CRM_R[2]
    Xb, Yb = v.T(DR_B[:2]); grow = 1.0; big_coccus(a, Xb, Yb, DR_B[2] * z * grow, t)
    im = Image.fromarray(a)
    if t < 18.6:                                                          # first look: the main molecule is bright, the cream around it steps back
        pass
    d = ImageDraw.Draw(im)
    for i, (x, y, rot) in enumerate(DR_MOLS):
        x += 3 * math.sin(t * 0.5 + i * 1.9); y += 3 * math.cos(t * 0.42 + i)
        X_, Y_ = v.T((x, y))
        if math.hypot(X_ - Xb, Y_ - Yb) < DR_B[2] * z + 16: continue
        k = min(1.0, max(0.0, (Y_ - 104) / 14.0)) * (0.0 if (Y_ < 166 and X_ > 180) or (Y_ < 148 and X_ < 46) else 1.0)      # out of the caption, cameo, mini-map
        if k > 0.25: pkg_at(d, X_, Y_, 0.66 * z * k, rot + 0.15 * math.sin(t * 0.7 + i), t * 1.2 + i, ol=1)
    g_ = wrapped_main(v, t); draw_pkg(d, g_, g_['s'], ol=2)
    fg_particles(im, t, hx('#f3e2c0'), xs=(0, 22), ys=(300, 470))
    return finish_dr(im), v

def wrapped_main(v, t):
    """the labelled molecule; from 19.1 it drifts toward the bacterium's wall"""
    u = ease((t - 19.0) / 1.3); x, y = lerp(DR_MAIN[0], 188.0, u), lerp(DR_MAIN[1], 262.0, u)
    X_, Y_ = v.T((x + 1.5 * math.sin(t * 0.8), y + 1.5 * math.cos(t * 0.7))); s_ = min(1.5, 1.45 * v.z / 1.5) * (1 + 0.04 * math.sin(t * 2))
    s_ *= 1.35
    g = pkg_geom(X_, Y_, s_, 0.12 * math.sin(t * 0.9) - 0.1, t * 1.2); g['s'] = s_; return g

def finish_dr(im):
    a = np.array(im); a = (a * np.clip(0.30 + (YY - 50) / 75.0, 0.30, 0.94)[..., None]).astype(np.uint8); a = np.array(fade_top(Image.fromarray(a))); return compose(Image.fromarray(a), np.zeros((LH, LW, 3), np.uint8) + np.array(hx('#0c0d10'), np.uint8), grid=False)

# ============================== BC: inside one Staphylococcus cell, edge to edge (beats 6-8; brief sec. 5) ==============================
BC_C, BC_R = (135.0, 310.0), 200.0                                     # true-ish scale: wall 16, membrane 3, ribosome ~7, DNA ~1/3 of the width
BC_WALL, BC_MEM = 16.0, 3.0
def bc_depth(X, Y):
    dx, dy = X - BC_C[0], Y - BC_C[1]
    return BC_R - np.hypot(dx, dy), (np.arctan2(dy, dx) + math.pi / 2) * BC_R
def bc_pt(s, dep):
    an = s / BC_R - math.pi / 2; r = BC_R - dep; return (BC_C[0] + r * math.cos(an), BC_C[1] + r * math.sin(an))

NUC_C = (150.0, 335.0)                                                  # the DNA tangle (nucleoid): membrane-free, about 1/3 of the cell
def nucleoid_q(X, Y):
    th = np.arctan2(Y - NUC_C[1], X - NUC_C[0])
    return np.hypot((X - NUC_C[0]) / 66.0, (Y - NUC_C[1]) / 48.0) / (1 + 0.16 * np.sin(3 * th + 0.8) + 0.08 * np.sin(5 * th + 2))
def _gen_dna():
    """one long scribbled loop, folded all over the nucleoid (even filling, no empty centre: that read as an eye)"""
    rr = random.Random(12); out = []
    for k in range(4):
        pts = []; x, y = NUC_C
        while len(pts) < 22:
            c = [(NUC_C[0] + rr.uniform(-62, 62), NUC_C[1] + rr.uniform(-46, 46)) for _ in range(6)]
            c = [p for p in c if nucleoid_q(p[0], p[1]) < 0.9 and 12 < math.hypot(p[0] - x, p[1] - y) < 42]
            if c: x, y = c[0]; pts.append((x, y))
        out.append([tuple(p) for p in densify(smooth_path(pts, 10).pts, 1.1)])
    return out
DNA = _gen_dna()

def bc_outside(a, m, v, dep, s):
    """outside the cell: thick sweat (dim cream) with globules and the neighbouring bacteria of the heap"""
    X, Y, z = v.WX, v.WY, v.z
    paint(a, m, DRM_R, 0.42 + 0.14 * np.sin(X * 0.04 + 2 * np.sin(Y * 0.05)))
    a[m & speckle(X, Y, 7.0, 151.0, 0.5, 0.2)] = hx('#b8a27a'); a[m & speckle(X, Y, 5.0, 153.0, 0.4, 0.14)] = hx('#d2bf98')
    for x, y, r in ((-92.0, 60.0, 150.0), (372.0, 92.0, 140.0), (135.0, -150.0, 170.0), (-250.0, 420.0, 190.0), (520.0, 400.0, 190.0), (135.0, 720.0, 200.0)):
        q = np.hypot(X - x, Y - y) / r; mm = m & (q < 1)
        if mm.any():
            d1, *_ = vor2(X / 17.0, Y / 17.0, 7.0); paint(a, mm, COC_R, 0.42 - 0.34 * ((X - x) * 0.6 + (Y - y) * 0.75) / r - 0.3 * np.clip(q - 0.75, 0, 1) / 0.25 + 0.14 * (0.45 - d1))
            a[mm & (q > 1 - 2.0 / r)] = COC_R[0]
            dimm(a, mm, 0.62)

def _poly_chain(a, v, cyt):
    """short chains of ribosomes reading one message strand (polysomes), and two idle proteins: filler between the dots"""
    im = Image.fromarray(a); d = ImageDraw.Draw(im); z = v.z
    for x0, y0, an, n in ((52, 232, 0.5, 5), (206, 214, 2.3, 4), (46, 372, -0.5, 5), (232, 300, 1.7, 4), (112, 196, 0.1, 4), (100, 440, 0.2, 5), (214, 430, -0.4, 5)):
        pts = [(x0 + 9.6 * k * math.cos(an + 0.16 * k), y0 + 9.6 * k * math.sin(an + 0.16 * k)) for k in range(n)]
        d.line([v.T(p) for p in [(pts[0][0] - 9 * math.cos(an - 0.5), pts[0][1] - 9 * math.sin(an - 0.5))] + pts], fill=hx('#d8a878'), width=max(1, int(z * 0.7)), joint="curve")
        for k, p in enumerate(pts):
            X_, Y_ = v.T(p); r = 3.1 * z
            d.ellipse([X_ - r - 1, Y_ - r - 1, X_ + r + 1, Y_ + r + 1], fill=RIB1_R[0]); d.ellipse([X_ - r, Y_ - r, X_ + r, Y_ + r], fill=RIB1_R[2])
            d.ellipse([X_ - r, Y_ - r, X_ + r * 0.4, Y_ + r * 0.4], fill=RIB1_R[3]); q = r * 0.3; d.ellipse([X_ - r * 0.5 - q, Y_ - r * 0.5 - q, X_ - r * 0.5 + q, Y_ - r * 0.5 + q], fill=RIB1_R[4])
            if z > 1.6: d.ellipse([X_ + r * 0.1, Y_ + r * 0.2, X_ + r * 0.9, Y_ + r * 0.95], fill=RIB1_R[1])
    a[:] = np.array(im)

def bact_spec(t):
    """kit.cell_interior parameters of a round Gram-positive bacterium (no nucleus, no organelles, no outer membrane)"""
    return dict(depth=bc_depth, outside=bc_outside,
                envelope=[dict(kind="fuzz", w=5.0, cols=(hx('#8fe8b8'), hx('#5fcfa8'))),
                          dict(kind="mesh", w=BC_WALL, k=5.2, hole=hx('#14524c'), strand=hx('#2f8f7c'), light=hx('#5fcfa8'), node=hx('#b8ffd8'), edge=hx('#0f4a48')),
                          dict(kind="bilayer", w=BC_MEM, pitch=1.15, head=hx('#a8f0d0'), shade=hx('#5fbf98'), tail=hx('#d8c880'), gap=hx('#0f3a38'))],
                cytoplasm=dict(ramp=CYT_R, base=0.5, sway=0.16),
                specks=[dict(size=2.6, seed=161.0, density=0.5, rad=0.2, col=hx('#2c6a68')), dict(size=4.4, seed=163.0, density=0.35, rad=0.16, col=hx('#4a8a84'))],
                nucleoid=dict(q=nucleoid_q, fill=ramp('#1d4f52', '#24564e', '#2e6452', '#3a7458', '#4a8460'), strands=DNA, cols=(hx('#3e5c34'), hx('#a8c870'), hx('#d8f0a0')), w=0.75, amp=1.5, pitch=9.0),
                ribosomes=dict(size=7.8, r=3.2, seed=171.0, density=0.92, ramps=[RIB1_R, RIB2_R, RIB2_R], drift=(1.4 * math.sin(t * 0.9), 1.2 * math.cos(t * 0.75)),
                               thin=lambda X, Y: np.where(nucleoid_q(X, Y) < 0.95, 0.16, 1.0)),
                bodies=[_poly_chain])

# ---- the gate (transporter): two lobes rocking in the membrane only. state -1 = open outward, 0 = shut, +1 = open inward ----
GATE_S = -22.0; GATE_HH = 6.6; GATE_DEP = BC_WALL + GATE_HH + 0.9      # lobes start at the membrane's outer face: nothing sticks into the mesh wall
GATE = bc_pt(GATE_S, GATE_DEP)
def draw_gate(d, v, state, lit=0.0):
    an = GATE_S / BC_R; z = v.z
    def W(x, y):                                                         # local (along the membrane, inward) -> canvas
        ca, sa = math.cos(an), math.sin(an); return v.T((GATE[0] + x * ca - y * sa, GATE[1] + x * sa + y * ca))
    for sg, R in ((-1, GAT_R), (1, GATB_R)):
        tilt = -state * 0.27 * sg                                        # rock about the membrane plane
        ct, st = math.cos(tilt), math.sin(tilt); off = sg * (4.6 + 0.9 * abs(state))
        Q = lambda x, y: W(off + x * ct - y * st, x * st + y * ct)
        out = []
        for k in range(28):
            th = k * 2 * math.pi / 28; cx_, sy_ = math.cos(th), math.sin(th)
            x = 3.9 * (abs(cx_) ** 0.75) * (1 if cx_ > 0 else -1); y = GATE_HH * (abs(sy_) ** 0.8) * (1 if sy_ > 0 else -1)
            if x * sg < 0: x *= 0.82                                      # the faces that meet are flatter
            out.append(Q(x * (1 + 0.05 * math.sin(5 * th)), y * (1 + 0.04 * math.sin(4 * th + sg))))
        d.line(out + [out[0]], fill=P['ink'], width=max(2, int(0.9 * z)), joint="curve"); d.polygon(out, fill=R[0])
        c = Q(0, 0); ins = lambda f, o=0.0: [(c[0] + (x - c[0]) * f - o, c[1] + (y - c[1]) * f - o) for x, y in out]
        d.polygon(ins(0.86), fill=R[1]); d.polygon(ins(0.74, 0.25 * z), fill=R[2])
        for j, hxo in enumerate((-2.0, 0.0, 2.0)):                       # helix bundle: parallel rods with slanted turns
            p0, p1 = Q(hxo, -4.9 + 0.6 * (j % 2)), Q(hxo + 0.25 * sg, 4.9 - 0.6 * (j % 2))
            d.line([p0, p1], fill=R[3] if j != 2 else R[1], width=max(1, int(1.15 * z)))
            if z > 2:
                for k in range(5):
                    y = -4.0 + 2.0 * k; d.line([Q(hxo - 0.6, y + 0.5), Q(hxo + 0.6, y - 0.5)], fill=R[1] if j != 2 else R[0], width=max(1, int(0.3 * z)))
        if lit > 0: d.line(ins(0.95)[14:26], fill=R[4], width=max(1, int(0.5 * z)), joint="curve")
    return W(4.6 + 4.2, 3.5)                                              # leader target: the right lobe's outer face

def proton(d, x, y, r):
    d.ellipse([x - r - 1, y - r - 1, x + r + 1, y + r + 1], fill=P['ink']); d.ellipse([x - r, y - r, x + r, y + r], fill=SWT_R[2])
    q = max(1, int(r * 0.3)); d.line([x - r * 0.55, y, x + r * 0.55, y], fill=hx('#2a6a80'), width=q); d.line([x, y - r * 0.55, x, y + r * 0.55], fill=hx('#2a6a80'), width=q)

def gate_cam(t): return cam_keys([(20.6, 1.18, 135.0, 250.0), (21.1, 1.0, 135.0, 240.0), (21.8, 1.0, 135.0, 240.0), (22.3, 3.3, 115.0, 133.0), (23.5, 3.3, 115.0, 135.0), (24.4, 2.9, 117.0, 150.0)], t)
def gate_state(t):
    """never open at both ends: outward open -> shut around the package -> inward open -> shut"""
    return keyed([(21.9, 0.0), (22.15, -1.0), (22.6, -1.0), (22.8, 0.0), (22.95, 0.0), (23.2, 1.0), (24.0, 1.0), (24.35, 0.0)], t)[0]
def pkg_path(t):
    """(arc position, depth) of the package: through the wall's mesh, into the gate, out of its inner mouth, free"""
    return keyed([(20.6, -14.0, -22.0), (21.85, -19.0, -9.0), (22.25, GATE_S, 8.0), (22.6, GATE_S, 21.5), (23.05, GATE_S, 23.5), (23.65, GATE_S - 1.0, 40.0), (24.6, GATE_S + 9.0, 54.0)], t)
def sc_gate(t):
    z, c = gate_cam(t); v = View(z, c); R_ = cell_interior(v, bact_spec(t)); a = R_['base']
    deep = np.clip((YY - 60) / 160.0, 0.62, 1.0); a = (a * deep[..., None]).astype(np.uint8)
    im = Image.fromarray(a); d = ImageDraw.Draw(im); k = ease((t - 21.2) / 0.6)
    for i in range(7):                                                    # other packages waiting outside + sour-side protons drifting in the mesh
        s_, dep = -70 + 24 * i + 2 * math.sin(t * 0.6 + i), -13.0 - 5 * math.sin(i * 2.1) + 1.2 * math.sin(t * 0.8 + i * 2)
        X_, Y_ = v.T(bc_pt(s_, dep))
        if abs(s_ - GATE_S) > 9 and 52 < X_ < 182:                        # never half hidden by the mini-map or the cameo
            pkg_at(d, X_, Y_, 0.55 + 0.17 * z, i * 1.7, t + i)
    if z > 1.6:
        for i in range(9):
            s_ = GATE_S - 34 + 8.4 * i + 1.6 * math.sin(t * 1.3 + i * 2.2); dep = 3.0 + 4.5 * math.sin(i * 1.9 + t * 0.35)
            if abs(s_ - GATE_S) < 5: continue
            X_, Y_ = v.T(bc_pt(s_, dep)); proton(d, X_, Y_, 0.75 * z)
    st = gate_state(t); draw_gate(d, v, st, lit=1.0 if 22.6 < t < 23.5 else 0.0)
    s_, dep = pkg_path(t); X_, Y_ = v.T(bc_pt(s_, dep)); sz = 0.55 + 0.17 * z
    in_gate = 22.2 < t < 23.5; turn = keyed([(21.7, 0.2), (22.15, math.pi / 2), (23.3, math.pi / 2), (24.0, 0.1)], t)[0]
    sz *= keyed([(21.8, 1.2), (22.2, 0.95), (23.2, 0.95), (23.85, 1.6)], t)[0]
    pu = keyed([(21.2, GATE_S + 9, 2.0), (22.1, GATE_S + 4, 5.0), (22.5, GATE_S + 1.4, 17.0), (23.05, GATE_S + 1.4, 19.0), (23.6, GATE_S + 8, 33.0), (24.6, GATE_S + 18, 40.0)], t)
    if z > 1.6: q = v.T(bc_pt(*pu)); proton(d, q[0], q[1], 0.85 * z)
    pkg_at(d, X_, Y_, sz, turn, t * 1.2)
    if in_gate and abs(st) < 0.75:                                        # the near faces close over the package while the gate is shut
        pre = np.array(im); lay = im.copy(); draw_gate(ImageDraw.Draw(lay), v, st, 1.0); b = np.array(lay)
        rr = np.hypot(XX - X_, YY - Y_); m = (b != pre).any(2) & (BAYF < 0.55 * (1 - abs(st) / 0.75)); pre[m] = b[m]; im = Image.fromarray(pre)
    fg_particles(im, t, hx('#7be0c0'), xs=(0, 22), ys=(300, 470))
    im = compose(fade_top(im), np.zeros((LH, LW, 3), np.uint8) + np.array(hx('#08100f'), np.uint8), grid=False)
    if t < 20.6 + DISS:                                                   # dither dive through the wall
        prev = np.array(sc_wrapped(min(t, 20.95))[0]); m = BAYER4[(YY // 2) % 4, (XX // 2) % 4] < ease((t - 20.6) / DISS)
        prev[m] = np.array(im)[m]; im = Image.fromarray(prev)
    return im, v

# ---- inside the cytoplasm: the two enzymes (beats 7-8) ----
MP = (124.0, 243.0)                                                     # where the package floats (BC world)
def in_cam(t): return cam_keys([(24.6, 1.75, 132.0, 246.0), (25.6, 2.15, 130.0, 251.0), (28.6, 2.25, 129.0, 252.0)], t)
CL_S, LY_S = 1.22, 1.25                                                  # enzyme scale per zoom unit
CL_FACE = math.atan2(-0.50, -0.87)                                      # the clamp comes in from the lower right
T_GRAB, T_SNIP = 25.4, 26.2
T_KNOCK, T_FREE = 29.2, 29.8

def main_mol(v, t):
    """geometry of the package in the snip / free scenes (screen space, same function for drawing, enzymes and labels)"""
    X_, Y_ = v.T((MP[0] + 1.2 * math.sin(t * 0.8), MP[1] + 1.2 * math.cos(t * 0.7))); s_ = v.z * 1.4
    rot = 0.06 * math.sin(t * 0.9)
    if 27.1 <= t < 28.4:                                                  # struggle: the curl tugs at its last bead
        k = math.sin(math.pi * min(1.0, (t - 27.1) / 1.2)); rot += 0.30 * k * math.sin(t * 15); X_ += 2.0 * k * math.sin(t * 21)
    if T_GRAB <= t < T_SNIP: X_ += 1.0 * math.sin(t * 40) * ease((t - 25.9) / 0.3)
    g = pkg_geom(X_, Y_, s_, rot, t * 1.2); g['s'] = s_; return g

def clamp_state(v, t):
    """(x, y, scale, opening): drifts in, closes on the END bead, snips, opens, backs off"""
    g = main_mol(v, min(t, T_SNIP)); gx, gy = g['gly']; s_ = CL_S * v.z
    out = (gx + 150 * v.z / 2, gy + 70 * v.z / 2)
    u = ease((t - 24.5) / (T_GRAB - 24.5)) if t < T_SNIP + 0.1 else 1 - ease((t - T_SNIP - 0.1) / 1.0)
    x, y = lerp(out[0], gx, u), lerp(out[1], gy, u)
    op = keyed([(24.6, 0.85), (25.1, 1.0), (T_GRAB, 0.34), (T_SNIP - 0.12, 0.40), (T_SNIP, 0.0), (T_SNIP + 0.12, 0.0), (T_SNIP + 0.45, 0.95)], t)[0]
    return x, y, s_, op

def lyase_state(v, t):
    """(x, y, scale, rot): looms in from the lower left, its pocket ends exactly on the Cys bead"""
    g = main_mol(v, t if t < T_KNOCK else T_KNOCK); s_ = LY_S * v.z; rot = 2.05
    tx, ty = g['cys']; px_, py_ = lyase_pocket(0, 0, s_, rot)             # offset of the working pocket
    ax, ay = tx - px_, ty - py_
    if t < 28.6: u = 0.62 * ease((t - 27.55) / 1.0)
    else: u = lerp(0.62, 1.0, ease((t - 28.6) / 0.55))
    x, y = lerp(-84.0, ax, u), lerp(392.0, ay, u)
    if t >= T_KNOCK: k = math.exp(-(t - T_KNOCK) * 7); x -= 5 * k * math.sin((t - T_KNOCK) * 30)
    return x, y, s_, rot

def in_base(v, t):
    R_ = cell_interior(v, bact_spec(t)); a = R_['base'].astype(float)
    q = np.hypot((XX - 128) / 120.0, (YY - 245) / 150.0)                  # ribosomes step back around the action (subject stays brightest)
    k = 0.92 - 0.30 * np.clip(1.15 - q, 0, 1) - 0.22 * np.clip((120 - YY) / 80.0, 0, 1)
    return Image.fromarray((a * k[..., None]).astype(np.uint8))

def finish_bc(im): return compose(fade_top(im), np.zeros((LH, LW, 3), np.uint8) + np.array(hx('#08100f'), np.uint8), grid=False)

def sc_snip(t):
    z, c = in_cam(t); v = View(z, c); im = in_base(v, t); d = ImageDraw.Draw(im)
    g = main_mol(v, t); s_ = g['s']; x, y, cs, op = clamp_state(v, t)
    draw_clamp(d, x, y, cs, CL_FACE, op)
    draw_pkg(d, g, s_, gly=t < T_SNIP)
    if t >= T_SNIP:                                                       # the end bead drops away and shrinks
        u = (t - T_SNIP) / 0.95; gx, gy = main_mol(v, T_SNIP)['gly']
        if u < 1: _ball(d, gx + 20 * u * z / 2 - 6, gy + (10 * u + 74 * u * u) * z / 2, 2.5 * s_ * (1 - 0.85 * ease((u - 0.45) / 0.55)), GLY_R)
        a_, b_ = g['cys'], main_mol(v, T_SNIP)['gly']; m_ = lerp2(a_, b_, 0.55); spark(d, m_[0], m_[1], 17 * z / 2, 1 - (t - T_SNIP) / 0.35)
    if t > 27.5:
        lx, ly, ls, lr = lyase_state(v, t); draw_lyase(d, lx, ly, ls, lr, 0.5 + 0.5 * math.sin(t * 7))
    fg_particles(im, t, hx('#7be0c0'), xs=(0, 22), ys=(300, 470))
    return finish_bc(im), v

# ---- beat 8: knocked loose, out through the wall, back to the surface ----
def free_cam(t):
    """inside -> follow the curl up through membrane and wall -> pull back until the whole cell fits"""
    return cam_keys([(28.6, 2.25, 129.0, 252.0), (29.8, 2.25, 129.0, 250.0), (30.35, 1.8, 131.0, 152.0), (30.75, 1.3, 134.0, 184.0), (31.2, 0.62, 135.0, 262.0)], t)
T_SF0, T_SF1 = 30.9, 31.2                                             # dither: cut-open cell -> the same round cell in its heap
MAIN_B = BALLS[MAIN_I]
def sf_exit_cam(t):
    """matches the size and place of the BC cell at the dither, then pulls out to the crowd"""
    zb, cb = free_cam(t); vb = View(zb, cb); X_, Y_ = vb.T(BC_C); z0 = zb * BC_R / MAIN_B[2]
    u = ease((t - 31.0) / 0.68); z = logz(z0, 1.62, u)
    tx, ty = lerp2((X_, Y_), (158.0, 282.0), u)                           # canvas position of the main ball
    return z, (MAIN_B[0] - (tx - LW / 2) / z, MAIN_B[1] - (ty - LH / 2) / z)

def free_curl_pos(v, t):
    """canvas position + scale of the freed curl (screen space from the moment it is loose)"""
    g = main_mol(View(*free_cam(28.9)), T_KNOCK); s0 = g['s']
    x0, y0 = LW / 2 + (MP[0] - 129.0) * 2.25, LH / 2 + (MP[1] - 250.0) * 2.25
    x, y, s_ = keyed([(T_KNOCK, 0.0, 0.0, 1.0), (T_FREE, 16.0, -28.0, 1.06), (30.35, 34.0, -36.0, 0.86), (30.8, 30.0, -94.0, 0.74), (31.3, 22.0, -88.0, 0.62), (32.3, 18.0, -98.0, 0.56), (33.1, 18.0, -120.0, 0.5)], t)
    return x0 + x + 2.5 * math.sin(t * 2.2), y0 + y, s0 * s_

POPS = [(9, 31.6), (16, 31.72), (2, 31.84), (20, 31.95), (8, 32.06), (30, 32.17), (13, 32.28), (0, 32.4)]         # neighbours join in (ball index, time)
def pop_curls(im, v, t, pops, s0=1.0, life=1.7, rise=80.0, ymin=112.0, glow=False):
    """curls puffing off bacteria: burst ring, rise, sway, dither out before the caption band"""
    d = ImageDraw.Draw(im)
    for k, (i, t0) in enumerate(pops):
        u = (t - t0) / life
        if not (0 <= u < 1): continue
        if i >= 1000: r_ = RODS[i - 1000]; src = (r_[0], r_[1] - r_[4]); br = r_[4]
        else: b = BALLS[i]; src = (b[0], b[1] - b[2] * 0.8); br = b[2]
        X_, Y_ = v.T(src)
        if u < 0.14:
            R = br * v.z * (1.1 + 1.6 * u / 0.14); d = ImageDraw.Draw(im); d.ellipse([X_ - R, Y_ - R, X_ + R, Y_ + R], outline=CURL_R[4], width=2)
        e = 1 - (1 - u) ** 1.7; y = Y_ - 12 - rise * e; x = X_ + 9 * math.sin(k * 2.1) * e + 4 * math.sin(t * 2.4 + k)
        kf = min(1.0, u * 7) * (1 - ease((u - 0.68) / 0.32)) * min(1.0, max(0.0, (y - ymin) / 22.0))
        if glow: glow_puff(im, x, y - 6, 26 * s0 / 2.0 * v.z / 1.5 * min(1.0, 0.4 + u * 4), kf)
        free_curl(im, x, y, s0 * v.z / 1.5 * (0.6 + 0.5 * min(1.0, u * 4)), t, k * 1.3, k=kf)

def sc_free(t):
    def inside(t):
        z, c = free_cam(t); v = View(z, c); im = in_base(v, t) if t < 30.2 else Image.fromarray((cell_interior(v, bact_spec(t))['base'] * 0.92).astype(np.uint8))
        d = ImageDraw.Draw(im); g = main_mol(v, min(t, T_KNOCK)); s_ = g['s']
        if t > 29.9:                                                      # the gate is still there in the membrane as the curl leaves elsewhere
            draw_gate(d, v, 0.0)
        lx, ly, ls, lr = lyase_state(v, t); fl = max(0.0, 1 - abs(t - T_KNOCK) / 0.35)
        if t < T_KNOCK: draw_pkg(d, g, s_, gly=False); draw_lyase(d, lx, ly, ls, lr, min(1.4, 0.5 + 0.5 * math.sin(t * 7) + fl))
        elif z > 0.9:
            draw_lyase(d, lx, ly, ls, lr, min(1.4, 0.4 + fl))
            cx_, cy_ = lyase_pocket(lx, ly, ls, lr); u = (t - T_KNOCK) / 1.1
            if u < 0.35: _ball(d, cx_, cy_, 3.5 * s_, CYS_R)              # the bead stays behind with the enzyme and crumbles
            elif u < 1:
                for k in range(3):
                    an = k * 2.1 + 0.6; w = ease((u - 0.35) / 0.65); r = 1.7 * s_ * (1 - 0.9 * w)
                    _ball(d, cx_ + math.cos(an) * (3 + 13 * w) * s_, cy_ + math.sin(an) * (3 + 13 * w) * s_, max(0.6, r), CYS_R)
            if t < T_KNOCK + 0.4: q = main_mol(View(*free_cam(T_KNOCK)), T_KNOCK); m_ = lerp2(q['S'], q['cys'], 0.5); spark(d, m_[0], m_[1], 36, 1 - (t - T_KNOCK) / 0.4)
        return im, v
    if t < T_SF1: im, v = inside(t)
    if t >= T_SF0:
        z, c = sf_exit_cam(t); v2 = View(z, c); im2, S = sf_frame(v2, t, cream_prof(17.0), 1.0, pinch=1.0)
        if t < T_SF1:
            a = np.array(im); m = BAYER4[(YY // 2) % 4, (XX // 2) % 4] < ease((t - T_SF0) / (T_SF1 - T_SF0)); a[m] = np.array(im2)[m]; im = Image.fromarray(a)
        else: im = im2; pop_curls(im, v2, t, POPS, s0=1.5)
        v = v2
    if t >= T_KNOCK:
        x, y, s_ = free_curl_pos(v, t); free_curl(im, x, y, s_, t, 0.0, k=1 - ease((t - 32.5) / 0.6), waves=ease((t - T_KNOCK - 0.1) / 0.4))
    fg_particles(im, t, hx('#7be0c0') if t < 31 else hx('#e0d050'), xs=(0, 22), ys=(300, 470))
    if t < T_SF0: return finish_bc(im), v
    return finish_sf(im, v, t), v

# ---- beat 9: the twist ----
TW_ROD = [1006, 1009, 1000, 1011, 1004, 1009, 1001, 1005, 1007, 1002]           # rods (hair + skin), in an order that spreads them out
TW_COC = [14, 8, 17, 26, 3, 16, 9, 25, 12, 0]
def _tw_pops():
    """one puff at a time, rod / coccus in turn, big enough to read on a phone"""
    out = []
    for k in range(20): out.append(((TW_ROD[(k // 2) % len(TW_ROD)] if k % 2 else TW_COC[(k // 2) % len(TW_COC)]), 32.45 + k * 0.165))
    return out
TWP = _tw_pops()
CH_W, CH_F = (140.0, 183.0), (207.0, 183.0); CH_HW, CH_HH = 28.0, 30.0      # cards in the empty air right of the hair (off the rods)
T_C1, T_C2 = 33.95, 34.25
def twist_cam(t): return cam_keys([(32.9, 1.35, 183.0, 252.0), (36.4, 1.25, 185.0, 246.0)], t)
def glow_puff(im, x, y, r, k):
    """a soft dithered mustard haze behind a puff: brighter, never darker than the tissue"""
    a = np.array(im); q = np.hypot(XX - x, (YY - y) * 1.1) / r; m = (q < 1) & (BAYF < 0.42 * k * (1 - q * q)); a[m] = hx('#c8bc48'); im.paste(Image.fromarray(a))

def sc_twist(t):
    z, c = twist_cam(t); v = View(z, c)
    im, S = sf_frame(v, t, cream_prof(17.0), 1.0, pinch=1.0, glow=0.35, pulse=lambda i: 0.05 * max(0.0, math.sin(t * 7 + i * 1.9)))
    up = ease((t - 35.4) / 0.9)
    pop_curls(im, v, t, TWP, s0=2.1, life=1.55, rise=96.0 + 50 * up, glow=True)
    im = finish_sf(im, v, t)
    for k, ((cx, cy), t0) in enumerate(((CH_W, T_C1), (CH_F, T_C2))):
        u = ease((t - t0) / 0.28) * (1 - ease((t - 36.0) / 0.25))
        if u <= 0.02: continue
        d = ImageDraw.Draw(im); w, h = CH_HW * (0.6 + 0.4 * u), CH_HH * (0.6 + 0.4 * u)
        d.rounded_rectangle([cx - w - 2, cy - h - 2, cx + w + 2, cy + h + 2], 8, fill=P['ink'])
        d.rounded_rectangle([cx - w, cy - h, cx + w, cy + h], 7, fill=hx('#15201f') if k else hx('#211b14'), outline=CURL_R[3] if k else CYS_R[2], width=2)
        if u < 0.5: continue
        if k == 0: pkg_at(d, cx - 1, cy - 3, 1.42 * u, 0.05 * math.sin(t * 1.2), t * 1.1)
        else: free_curl(im, cx - 1, cy + 11, 1.42 * u, t, 0.0, waves=1.0)
    u = ease((t - T_C2) / 0.25) * (1 - ease((t - 36.0) / 0.25))             # wrapped -> freed
    if u > 0.5:
        x, y = (CH_W[0] + CH_F[0]) / 2 + 0.8 * math.sin(t * 6), CH_W[1]; d = ImageDraw.Draw(im)
        d.polygon([(x - 6, y - 10), (x + 7, y), (x - 6, y + 10)], fill=P['ink']); d.polygon([(x - 4, y - 7), (x + 4, y), (x - 4, y + 7)], fill=P['white'])
    fg_particles(im, t, hx('#e0d050'), xs=(0, 22), ys=(320, 470))
    return im, v

# ============================== compositor ==============================
def skin_macro(t):
    """0.4 s after the flash: bare armpit skin from very close (furrow cells, pores, a few leaning hairs)"""
    u = t - T_FLASH; v = View(logz(1.5, 1.15, ease(u / 0.5)), (135.0, 250.0)); X, Y, z = v.WX, v.WY, v.z
    a = np.empty((LH, LW, 3), np.uint8); c = Cells(X, Y, z, (30.0, 24.0), seed=77.0)
    q = np.hypot((X - 120) / 190.0, (Y - 230) / 260.0); paint(a, np.ones((LH, LW), bool), SKIN_R, c.dome(base=0.72, k=0.2, rim=0.34, var=0.1) - 0.25 * q)
    f2 = Cells(X, Y, z, (11.0, 9.0), seed=79.0); blend_px(a, f2.gap < 0.07, SKIN_R[1], 0.35); a[c.border(1.2)] = mix(SKIN_R[1], SKIN_R[0], 0.2)
    im = Image.fromarray(a); d = ImageDraw.Draw(im); rr = random.Random(8)
    for k in range(13):
        x, y = rr.uniform(0, 270), rr.uniform(120, 470)
        if k % 3 == 0: X_, Y_ = v.T((x, y)); d.ellipse([X_ - 3, Y_ - 2, X_ + 3, Y_ + 2], fill=SKIN_R[0]); continue       # a pore
        L = rr.uniform(60, 110); pts = [v.T((x - L * 0.55 * w - 12 * math.sin(w * 2.4), y - L * w)) for w in np.linspace(0, 1, 12)]
        X_, Y_ = pts[0]; d.ellipse([X_ - 8, Y_ - 5, X_ + 8, Y_ + 5], fill=SKIN_R[1]); d.ellipse([X_ - 5, Y_ - 3, X_ + 5, Y_ + 3], fill=SKIN_R[0])
        d.line(pts, fill=HAIR_R[0], width=7, joint="curve"); d.line(pts, fill=HAIR_R[3], width=4, joint="curve"); d.line([(p[0] - 1, p[1]) for p in pts], fill=HAIR_R[4], width=1)
    return compose(fade_top(im), bd_body(t), grid=False)

SCF = dict(cool=sc_cool, thick=sc_thick, crowd=sc_crowd, wrapped=sc_wrapped, gate=sc_gate, snip=sc_snip, free=sc_free, twist=sc_twist)
def draw_lo(name, t):
    if name == "hook":
        if t < T_FLASH: return sc_hook(t), None
        im = skin_macro(t); draw_mini(im, t); return im, None
    if name in ("end", "settle"): return sc_end(t), None
    im, v = SCF[name](t)
    draw_mini(im, t); draw_cameo(im, t)
    return im, v

def one(text, col, sz=LBIG): return [[(text, sz, col)]]
def label_set(name, t, v):
    """labels as (alpha, draw(D)); leaders end on points from the same geometry functions that draw the targets"""
    out = []
    def add(t_on, t_off, lines, tx, ty, tgt, col):
        a = min(ease((t - t_on) / 0.22), ease((t_off - t) / 0.2))
        if a > 0.01: out.append((a, lambda D: lab(D, lines, tx, ty, tgt, col)))
    if name == "cool":
        c = hx('#c8f0fa')
        if t < 6.5: add(5.2, 6.36, pl2("COOLING GLAND", "ECCRINE", c), 700, 1400, v.T((ECC_C[0] + 10, ECC_C[1] + 11)), c)
        add(7.25, 8.5, one("PORE", c), 236, 620, v.T((PORE[0] - 1.8, PORE[1])), c)
    elif name == "thick":
        c = hx('#fff0c8')
        if t < 10.3: add(9.0, 10.06, pl2("ARMPIT GLAND", "APOCRINE", c), 640, 1462, v.T((APO_C[0] - 4, APO_C[1] + APO_R0 * 0.95)), c)
        c = hx('#f6dcc8'); add(11.0, 12.5, pl2("HAIR ROOT", "FOLLICLE", c), 264, 1390, v.T(fol_pt(88.0, -float(fol_half(88.0)) + 0.5)), c)
    elif name == "crowd":
        r_ = RODS[6]; c = hx('#b8f6d0')
        add(14.35, 16.45, pl2("ROD", "CORYNEBACTERIUM", c), 742, 640, v.T((r_[0] + 3.5, r_[1])), c)
        b = BALLS[3]; c2 = hx('#a8f0b0')
        add(14.6, 16.45, pl2("ROUND", "STAPHYLOCOCCUS", c2), 700, 1400, v.T((b[0], b[1] + b[2] * 0.7)), c2)
    elif name == "wrapped":
        c = hx('#ffd0ec'); g = wrapped_main(v, t)
        add(17.45, 19.15, pl2("SEALED PACKAGE" if not ALT else "WRAPPED SMELL", "ODOURLESS PRECURSOR", c), 500, 1270, g['gly'], c)
    elif name == "gate":
        c = hx('#a8f0d0')
        if t < 22.1: add(20.95, 22.02, pl2("BACTERIUM", "STAPHYLOCOCCUS HOMINIS", c), 478, 668, v.T(bc_pt(14.0, 9.0)), c)
        c = hx('#c8d0ff')
        an = GATE_S / BC_R; q = (GATE[0] + 8.2 * math.cos(an) - 3.5 * math.sin(an), GATE[1] + 8.2 * math.sin(an) + 3.5 * math.cos(an))
        add(22.4, 23.6, pl2("GATE", "TRANSPORTER", c), 728, 1300, v.T(q), c)
    elif name == "snip":
        c = PEP_R[3]; x, y, cs, op = clamp_state(v, t)
        add(25.05, 26.65, pl2("ENZYME", "PEPTIDASE", c), 730, 1340, clamp_back(x, y, cs, CL_FACE), c)
    elif name == "free":
        c = hx('#f0e27a')
        if t > 31.5: x, y, s_ = free_curl_pos(v, t); add(31.52, 32.6, pl2("FREED SMELL", "3M3SH", c), 752, 640, (x + 13.5 * s_, y - 3 * s_), c)
    elif name == "twist":
        for (cx, cy), t0, w1, c in ((CH_W, T_C1, "WRAPPED", hx('#ffd0ec')), (CH_F, T_C2, "FREED", hx('#f0e27a'))):      # both cards, plates clear of the borders
            add(t0 + 0.1, 36.05, [[(w1, LSM, c)], [("SMELL", LSM, c)]], cx * SC, int((cy + CH_HH + 2) * SC) + 30, None, c)
    return out

def render_scene(i, t):
    name = SCN[i][0]; im, v = draw_lo(name, t); big = None
    if name == "hook" and t >= T_FLASH:
        st_ = (t - T_FLASH) / 0.35
        if st_ < 1:
            z = lerp(1.6, 1.0, 1 - (1 - st_) ** 2); bw, bh = LW / z, LH / z
            l = max(0.0, min(LW - bw, (LW - bw) / 2)); tp = max(0.0, min(LH - bh, (LH - bh) / 2))
            big = im.resize((W, H), Image.NEAREST, box=(l, tp, l + bw, tp + bh))
    if big is None: big = im.resize((W, H), Image.NEAREST)
    for a_, draw in label_set(name, t, v):
        if a_ >= 0.999: D = ImageDraw.Draw(big); D.fontmode = "1"; draw(D)
        else:
            lay = big.copy(); D = ImageDraw.Draw(lay); D.fontmode = "1"; draw(D); big = Image.blend(big, lay, a_)
    if name == "hook" and t >= T_FLASH:
        n = int((t - T_FLASH) * FPS + 1e-6); fl = 1.0 if n <= 1 else max(0.0, 1.0 - n / 10.0) ** 1.5
        if fl > 0: big = Image.blend(big, Image.new("RGB", big.size, (255, 255, 255)), fl)
    return big

def which(t):
    for i, (n, a, b) in enumerate(SCN):
        if a <= t < b: return i
    return len(SCN) - 1

def frame(t):
    if AV.avatar_sprite.cache_info().currsize > 80: AV.avatar_sprite.cache_clear(); _orig_sprite.cache_clear()
    i = which(t); name, a, b = SCN[i]; lt = t - a
    big = render_scene(i, t)
    if name in WIPE_IN and lt < WIPE:
        yl = int(eio(lt / WIPE) * LH) * SC
        if yl < H - 40:
            prev = render_scene(i - 1, t)                                 # the old scene keeps running under the wipe
            prev.paste(big.crop((0, 0, W, yl)), (0, 0)); D = ImageDraw.Draw(prev)
            D.rectangle([0, yl - 4, W, yl + 3], fill=P['white']); D.rectangle([0, yl + 4, W, yl + 7], fill=hx('#ffd8a0')); big = prev
    D = ImageDraw.Draw(big); D.fontmode = "1"
    draw_hud(D, t); draw_meter(D, t); draw_captions(D, t)
    return big

# timing hooks for the audio script (global seconds)
def wipe_times(): return [START[n] for n in SCF if n in WIPE_IN] + [START["end"]]
def pop_times(): return sorted([p[1] for p in POPS] + [p[1] for p in TWP if p[1] > 32.6])
