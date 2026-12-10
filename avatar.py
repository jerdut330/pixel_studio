"""avatar.py -- the channel's reusable pixel-art character (the "OC").

Front view, standing. World coordinates are the same as the gum/breath organ constants
(BODY_C = (135, 240) is the screen centre at zoom 1; front view: person's left = viewer's right),
so the scene's organs land in the right place inside the character.

Layering (organs stay owned by the scene):
    lay = avatar_layers(cx, cy, scale, expr, breath, xray, t, variant)
    im.paste(lay.back, (0, 0), lay.back)     # dark body fill + x-ray outline (under the organs)
    ...scene draws organs...
    im.paste(lay.front, (0, 0), lay.front)   # clothes / skin / face (fade with xray)
or simply  draw_avatar(im, ..., organs=lambda im: draw_my_organs(im)).

(cx, cy) = where world point (135, 240) lands on screen; scale = zoom. To follow a scene camera
cam(z, c, o) use  cx, cy, s = anchor_from_cam(z, c, o).
Everything is deterministic: same arguments -> same pixels (loops stay pixel-perfect).
"""
import math
from collections import namedtuple
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from lib import P, hx, mix, LW, LH

WW, WH = 270, 520                       # world sprite canvas (legs + shoes run past the 480 frame)
AX, AY = 135, 240                       # world anchor (= BODY_C of the gum/breath scenes)
BODY_FILL, BODY_LINE = hx('#161e2f'), hx('#6e82a7')       # same as the old faceless silhouette
SEAM = mix(BODY_LINE, BODY_FILL, 0.45)                     # ghost clothing seams in x-ray mode
YY, XX = np.mgrid[0:WH, 0:WW]

# ---------------- body geometry (identical to scenes_breath.torso(b)) ----------------
_TO = [(145, 170), (165, 176), (193, 183), (202, 194), (200, 214), (197, 244), (194, 284), (197, 318), (201, 340),
       (197, 390), (191, 450), (187, 500)]
_TI = [(143, 500), (141, 430), (139, 372), (135, 356)]
def chest_x(b): return 2 * b + 9 * max(0.0, b - 1)        # same chest swing as scenes_breath (b>1 = gasp)

def torso_poly(b=0.0):
    cx = chest_x(b)
    to = [(x + (cx if 195 <= y <= 300 else 0), y - (b if 176 <= y <= 194 else 0)) for x, y in _TO]
    return to + _TI + [(270 - x, y) for x, y in reversed(_TI[:-1])] + [(270 - x, y) for x, y in reversed(to)]

NECK_BOX = (128, 148, 142, 181)
HEAD_BOX = (111, 97, 159, 151)          # skull ellipse (48 wide); jaw polygon below
JAW = [(112, 126), (158, 126), (157, 137), (153, 146), (145, 153), (135, 157), (125, 153), (117, 146), (113, 137)]
ARM_R = [(181, 178), (194, 182), (203, 189), (208, 200), (210, 222), (211, 250), (212, 280), (213, 305), (213, 318),
         (201, 318), (200, 300), (199, 282), (199, 262), (199, 246), (201, 226), (203, 205), (200, 193), (190, 186)]
HAND_R = [(201, 316), (213, 316), (214, 323), (214, 331), (211, 337), (205, 338), (201, 335), (199, 327)]
EYE_X = (123, 143)                       # left column of the viewer's-left / viewer's-right eye (5 wide)
EYE_Y = 126
MOUTH = (135, 147)
ANCHORS = {"mouth": MOUTH, "nose": (135, 140), "eye_l": (126, 129), "eye_r": (144, 129), "head": (135, 124),
           "chin": (135, 156), "throat": (135, 160), "chest": (135, 210), "heart": (153, 215), "belly": (135, 290)}

def _mirror(pts): return [(270 - x, y) for x, y in pts]

# ---------------- posed arms (optional; added for 04 brain freeze -- arms=None keeps the original sprite) ----------------
SHOULDER = {"L": (74, 192), "R": (196, 192)}   # viewer's-left / viewer's-right shoulder joint
def _posed_arm(side, elbow, hand, dxa=0.0, dya=0.0):
    """two-bone sleeve (shoulder -> elbow -> wrist, 13 px wide) + hand blob; returns (sleeve, cuff, hand) masks"""
    sx, sy = SHOULDER[side]; sx += (-dxa if side == "L" else dxa); sy += dya
    ex, ey = elbow; hx_, hy_ = hand
    L = math.hypot(hx_ - ex, hy_ - ey) or 1.0
    wx, wy = hx_ - (hx_ - ex) / L * 8, hy_ - (hy_ - ey) / L * 8          # wrist 8 px before the hand centre
    m = Image.new("L", (WW, WH)); d = ImageDraw.Draw(m)
    d.line([(sx, sy), (ex, ey), (wx, wy)], fill=255, width=14, joint="curve")
    for x, y, r in ((sx, sy, 7), (ex, ey, 6.5)): d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    sleeve = np.array(m) > 0
    c = Image.new("L", (WW, WH)); ImageDraw.Draw(c).line([(wx - (hx_ - ex) / L * 6, wy - (hy_ - ey) / L * 6), (wx, wy)], fill=255, width=14)
    cuff = (np.array(c) > 0) & sleeve
    hand_m = _emask((hx_ - 6.5, hy_ - 7, hx_ + 6.5, hy_ + 7)) & ~sleeve
    return sleeve, cuff, hand_m

# 05 stomach growl: ready-made arm poses (world coords; elbows out-and-down, hands on the belly / pocket line)
POSE_HANDS_BELLY = (("L", 64, 248, 112, 292), ("R", 206, 248, 158, 292))
POSE_PAT_R = ("R", 206, 250, 158, 290)              # person's-left hand (viewer's right) resting on the belly; vary hand y to pat

def belly_rumble(d, T, z, amp, t, col=(243, 239, 230), centre=(135, 300)):
    """05: 'rumble' shake marks beside the belly (no pose change): 3 short stacked arcs per side, jittering with t.
    d = ImageDraw on the low-res canvas, T = world->screen, amp 0..1 (0 draws nothing)."""
    if amp <= 0: return
    cx, cy = centre
    j = 1 if (int(t * 30) % 2) else -1
    for sg in (-1, 1):
        for k in range(3):
            ox = cx + sg * (86 + 4 * k + (j if k == 1 else 0))
            y0, y1 = cy - 10 + 3 * k, cy + 4 - 3 * k
            x0, y0s = T((ox, y0)); x1, y1s = T((ox + sg * 2.5, (y0 + y1) / 2)); x2, y2s = T((ox, y1))
            c = tuple(int(15 + (v - 15) * amp * (1 - 0.25 * k)) for v in col)
            d.line([(x0, y0s), (x1, y1s), (x2, y2s)], fill=c, width=max(1, int(round(z))))

# ---------------- variants ----------------
def ramp(*hexes): return tuple(hx(h) for h in hexes)      # (outline, dark, base, light, highlight)
VARIANTS = {
    "A": dict(name="Teal hoodie", hair_style="tuft", top="hoodie",
              skin=ramp('#4a2630', '#c27a62', '#e6a483', '#f6c49f', '#ffe0c0'),
              hair=ramp('#141225', '#2a2640', '#3d3760', '#575083', '#7d76b0'),
              top_c=ramp('#0c2a31', '#1b525c', '#287a84', '#3aa0a4', '#79d6cc'),
              pants=ramp('#0d1018', '#1f2636', '#2c364c', '#3d4a66', '#56668a'),
              shoe=ramp('#2a2e3a', '#a8adb8', '#d8d6d0', '#f3efe6', '#ffffff'),
              sole=hx('#ffb347'), string=hx('#f3efe6'), iris=hx('#2fb3a8'), blush=hx('#e8707a')),
    "B": dict(name="Amber tee + curls", hair_style="curls", top="tee",
              skin=ramp('#2a1410', '#6e3a26', '#93553a', '#b2704c', '#d08e66'),
              hair=ramp('#0e080e', '#201228', '#341e3c', '#4e2e56', '#704a78'),
              top_c=ramp('#4a2a06', '#b46a12', '#e2982a', '#f6ba4a', '#ffdc8c'),
              pants=ramp('#0e1420', '#1f2e48', '#2b4064', '#3b5784', '#5274a6'),
              shoe=ramp('#0e1a1e', '#1f5a5c', '#2f8c88', '#4fbcb2', '#9ae6dc'),
              sole=hx('#f3efe6'), string=hx('#2f8c88'), iris=hx('#7a3c1c'), blush=hx('#d0505e')),
}

# ---------------- expressions ----------------
# eyes, brows, mouth, cheek puff (px), redness 0..1, sweat
EXPRESSIONS = {
    "neutral":   ("open", "flat", "smile", 0, 0.0, False),
    "blink":     ("closed", "flat", "smile", 0, 0.0, False),
    "inhale":    ("det", "det", "o_small", 1, 0.0, False),
    "hold":      ("squeeze", "tense", "press", 3, 0.7, True),
    "surprised": ("wide", "raised", "o", 0, 0.0, False),
    "gasp":      ("wide", "raised", "gasp", 0, 0.25, True),
    "relieved":  ("happy", "soft", "grin", 0, 0.15, False),
    "smile":     ("open", "soft", "grin", 0, 0.0, False),
    # added for 04 brain freeze (existing entries unchanged)
    "wince":     ("squeeze", "tense", "grit", 0, 0.0, False),
    "strain":    ("squeeze", "tense", "grit", 0, 0.0, True),
    "puzzled":   ("open", "raised", "press", 0, 0.0, False),
    "glance":    ("side", "flat", "smile", 0, 0.0, False),
    # added for 05 stomach growl (existing entries unchanged)
    "glance_worry": ("side", "raised", "press", 0, 0.15, False),     # eyes dart sideways: "did anyone hear that?"
    "embarrassed":  ("down", "soft", "wavy", 0, 0.45, False),         # looks down at the belly, blushing
    "bored":        ("det", "flat", "press", 0, 0.0, False),
    "curious":      ("open", "raised", "o_small", 0, 0.0, False),
}

def idle_blink(t, period=3.4, dur=0.13, phase=0.0):
    """True while an idle blink is on (deterministic in t). Use: expr = 'blink' if idle_blink(t) else expr"""
    return ((t + phase) % period) < dur

# ---------------- raster helpers ----------------
def _pmask(pts):
    m = Image.new("L", (WW, WH)); ImageDraw.Draw(m).polygon([(round(x), round(y)) for x, y in pts], fill=255)
    return np.array(m) > 0

def _emask(box):
    m = Image.new("L", (WW, WH)); ImageDraw.Draw(m).ellipse(box, fill=255); return np.array(m) > 0

def _erode(m):
    pm = np.pad(m, 1)
    return pm[1:-1, 1:-1] & pm[:-2, 1:-1] & pm[2:, 1:-1] & pm[1:-1, :-2] & pm[1:-1, 2:]

def _shift(m, dx, dy):
    out = np.zeros_like(m)
    h, w = m.shape
    xs0, xs1 = max(0, dx), min(w, w + dx); ys0, ys1 = max(0, dy), min(h, h + dy)
    out[ys0:ys1, xs0:xs1] = m[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
    return out

def _run_nx(m):
    """per-row, per-run x position normalised to -1..1 (cylinder shading that follows the silhouette)"""
    nx = np.zeros(m.shape, float)
    for y in np.flatnonzero(m.any(1)):
        xs = np.flatnonzero(m[y])
        br = np.flatnonzero(np.diff(xs) > 1)
        for s, e in zip(np.r_[0, br + 1], np.r_[br, len(xs) - 1]):
            x0, x1 = xs[s], xs[e]
            seg = xs[s:e + 1]
            nx[y, seg] = 0.0 if x1 == x0 else 2 * (seg - x0) / (x1 - x0) - 1
    return nx

CHK = ((XX + YY) % 2).astype(float)
def _tones(v):
    """value field -> ramp index 1 (dark) / 2 (base) / 3 (light): clean bands with a 1-2 px checker seam"""
    v = v + (CHK - 0.5) * 0.014
    return np.where(v < 0.3, 1, np.where(v < 0.72, 2, 3))

class _Canvas:
    def __init__(self):
        self.rgb = np.zeros((WH, WW, 3), np.uint8)
        self.pid = np.zeros((WH, WW), np.int16)
        self.ramps = {0: None}
        self.n = 0
    def paint(self, m, rmp, v):
        """paint mask m with ramp rmp using value field v; returns the part id (z-order = paint order)"""
        self.n += 1
        self.ramps[self.n] = rmp
        idx = _tones(np.broadcast_to(v, m.shape))
        cols = np.array(rmp, np.uint8)
        self.rgb[m] = cols[idx[m]]
        self.pid[m] = self.n
        return self.n
    def tone(self, m, rmp, k):
        self.rgb[m] = rmp[k]
    def outline(self):
        """1-px outlines: outer edge -> outline colour; edge over a lower part -> softened outline"""
        pid = self.pid
        pp = np.pad(pid, 1)
        nb = [pp[:-2, 1:-1], pp[2:, 1:-1], pp[1:-1, :-2], pp[1:-1, 2:]]
        outer = np.zeros(pid.shape, bool); inner = np.zeros(pid.shape, bool)
        for q in nb:
            outer |= (pid > 0) & (q == 0)
            inner |= (pid > 0) & (q > 0) & (q < pid)
        for k, rmp in self.ramps.items():
            if rmp is None: continue
            mk = pid == k
            self.rgb[mk & inner & ~outer] = mix(rmp[0], rmp[1], 0.25)
            self.rgb[mk & outer] = rmp[0]

def _stamp(rgb, x0, y0, rows, cmap, mirror=False):
    for j, row in enumerate(rows):
        if mirror: row = row[::-1]
        for i, ch in enumerate(row):
            c = cmap.get(ch)
            if c is not None and 0 <= y0 + j < WH and 0 <= x0 + i < WW: rgb[y0 + j, x0 + i] = c

def _pix(rgb, pts, col, ox=0, oy=0):
    for x, y in pts: rgb[int(y + oy), int(x + ox)] = col

# ---------------- face pieces (1x pixel maps; viewer's-left eye, mirrored for the other) ----------------
EYES = {
    "open":    [".KKK.", "KHHKK", "KHHKK", "KKKKK", "KKKIK", "KIIIK", ".KKK."],
    "wide":    [".KKK.", "KHHKK", "KHHKK", "KKKKK", "KKKKK", "KKKIK", "KIIIK", ".KKK."],
    "det":     [".....", "KKKKK", "KHKKK", "KKKKK", "KKKIK", "KIIIK", ".KKK."],
    "closed":  [".....", ".....", ".....", ".....", "KKKKK", ".K...", "....."],
    "happy":   [".....", ".....", ".KKK.", "K...K", ".....", ".....", "....."],
    "squeeze": [".....", "KK...", "..KK.", "....K", "..KK.", "KK...", "....."],
    "side":    [".KKK.", "KHKKK", "KHKKK", "KKKKK", "KIKKK", "IIIKK", ".KKK."],      # glance to the viewer's left
    "down":    [".....", ".....", "KKKKK", "KHKKK", "KKKKK", "KIIIK", ".KKK."],      # 05: lids half down, looking down
}
EYE_DY = {"wide": -1}
# brows: pixel offsets relative to (eye left column, EYE_Y), viewer's-left brow; mirrored for the other
BROWS = {
    "flat":   [(-1, -3), (0, -4), (1, -4), (2, -4), (3, -4), (4, -4), (5, -3), (1, -3), (2, -3), (3, -3)],
    "raised": [(-1, -6), (0, -7), (1, -8), (2, -8), (3, -8), (4, -7), (5, -7), (1, -7), (2, -7), (3, -7)],
    "det":    [(-1, -6), (0, -6), (1, -5), (2, -5), (3, -4), (4, -3), (5, -2), (0, -5), (2, -4), (4, -2)],
    "tense":  [(-1, -5), (0, -5), (1, -4), (2, -4), (3, -3), (4, -3), (5, -2), (6, -2), (1, -3), (3, -2)],
    "soft":   [(-1, -4), (0, -5), (1, -5), (2, -5), (3, -5), (4, -5), (5, -4), (1, -4), (2, -4), (3, -4)],
}
MOUTHS = {   # (dx, dy, rows) centred on MOUTH; M lip line, D mouth inside, W teeth, R tongue
    "smile":   (-3, -1, ["M.....M", ".MMMMM."]),
    "o_small": (-1, -1, [".M.", "MDM", ".M."]),
    "o":       (-2, -1, [".MM.", "MDDM", "MDDM", ".MM."]),
    "press":   (-3, 0, [".MMMMM.", "M.....M"]),
    "gasp":    (-4, -2, ["..MMMMM..", ".MWWWWWM.", "MDDDDDDDM", "MDDDDDDDM", "MDDRRRDDM", ".MDRRRDM.", "..MMMMM.."]),
    "grin":    (-4, -1, ["MMMMMMMMM", "MWWWWWWWM", ".MDDDDDM.", "..MRRRM..", "...MMM..."]),
    "grit":    (-4, -1, ["MMMMMMMMM", "MWWWWWWWM", "MWMWMWMWM", ".MMMMMMM."]),           # clenched teeth
    "wavy":    (-3, 0, [".M...M.", "M.MMM.M"]),                                            # 05: sheepish wobble
}

# ---------------- the build (world sprite, cached) ----------------
Sprite = namedtuple("Sprite", "rgb ghost body below win head seam gsil")

def _q(b, step=0.02): return round(round(float(b) / step) * step, 4)   # cache key; 0.02 breath = 0.04 px of chest

@lru_cache(maxsize=256)
def avatar_sprite(variant="A", expr="neutral", breath=0.0, t=0.0, arms=None):
    """world-space sprite (WH x WW). rgb = dressed look, ghost = x-ray look; masks:
       body (all avatar px), below (neck-down), win (x-ray window: torso+neck minus arms), head, seam
       arms: None (default hanging arms) or a tuple of (side "L"/"R", elbow_x, elbow_y, hand_x, hand_y[, front]) ints per
       posed arm; a posed arm is painted in front of the face (hand to forehead, holding a cone)."""
    V = VARIANTS[variant]
    sk, hr, tc, pn, sh = V['skin'], V['hair'], V['top_c'], V['pants'], V['shoe']
    eyes, brow, mouth, puff, red, sweat = EXPRESSIONS[expr]
    b = float(breath)
    cv = _Canvas()
    dxa, dya = chest_x(b), -b                                     # arms ride on the chest
    sh_up = int(round(b))                                         # collar rises with the shoulders

    tor = _pmask(torso_poly(b))
    hem = 336 if V['top'] == "hoodie" else 331
    neck = np.zeros((WH, WW), bool); x0, y0, x1, y1 = NECK_BOX; neck[y0:y1 + 1, x0:x1 + 1] = True
    arm_r = _pmask([(x + dxa, y + dya) for x, y in ARM_R]); arm_l = _pmask([(270 - x - dxa, y + dya) for x, y in ARM_R])
    hand_r = _pmask([(x + dxa, y + dya) for x, y in HAND_R]); hand_l = _pmask([(270 - x - dxa, y + dya) for x, y in HAND_R])
    posed = {}
    front_sides = set()                                           # 05: optional 6th value 1 = arm drawn over clothing seams
    for arm in (arms or ()):
        side, ex, ey, hx_, hy_ = arm[:5]
        if len(arm) > 5 and arm[5]: front_sides.add(side)
        posed[side] = _posed_arm(side, (ex, ey), (hx_, hy_), dxa, dya)
        if side == "L": arm_l = np.zeros_like(arm_l); hand_l = np.zeros_like(hand_l)
        else: arm_r = np.zeros_like(arm_r); hand_r = np.zeros_like(hand_r)
    arms, hands = arm_r | arm_l, hand_r | hand_l

    # --- legs + shoes ---
    legs = tor & (YY >= hem - 2)
    cv.paint(legs, pn, 0.55 - 0.42 * _run_nx(legs & (XX != 135)))
    shoes = np.zeros_like(tor)
    for lx in (105, 165):
        shoes |= _pmask([(lx - 25, 504), (lx - 23, 497), (lx - 14, 494), (lx + 14, 494), (lx + 23, 497), (lx + 25, 504),
                         (lx + 24, 509), (lx - 24, 509)])
    cv.paint(shoes, sh, 0.55 - 0.45 * _run_nx(shoes) + 0.3 * (YY < 499))
    # --- neck ---
    cv.paint(neck, sk, 0.55 - 0.45 * _run_nx(neck) - 0.6 * (YY < 160))
    # --- top (hoodie / tee) ---
    top = tor & (YY < hem)
    vt = 0.55 - 0.38 * _run_nx(top)
    cv.paint(top, tc, vt)
    # --- collar ---
    if V['top'] == "hoodie":
        hood = (_emask((110, 158 - sh_up, 160, 192 - sh_up)) & ~_emask((122, 156 - sh_up, 148, 185 - sh_up))
                & (YY >= 167 - sh_up))
        hole = _emask((122, 156 - sh_up, 148, 185 - sh_up)) & (YY >= 168) & ~neck
        cv.tone(hole & top, tc, 1)
        cv.paint(hood, tc, 0.62 - 0.5 * (XX - 135) / 25 + 0.25 * (YY < 176 - sh_up))
    else:
        coll = _emask((121, 163 - sh_up, 149, 184 - sh_up)) & ~_emask((124, 164 - sh_up, 146, 181 - sh_up)) & (YY >= 168 - sh_up)
        cv.paint(coll, tc, 0.18 + 0.0 * XX)
    # --- arms ---
    for am, hm in ((arm_l, hand_l), (arm_r, hand_r)):
        nxa = _run_nx(am)
        if V['top'] == "hoodie":
            cv.paint(am, tc, 0.6 - 0.45 * nxa)
        else:
            sleeve = am & (YY < 229 + dya)
            skin_arm = am & ~sleeve
            cv.paint(skin_arm, sk, 0.6 - 0.45 * _run_nx(skin_arm))
            cv.paint(sleeve, tc, 0.6 - 0.45 * _run_nx(sleeve))
        cv.paint(hm, sk, 0.6 - 0.45 * _run_nx(hm))
    # --- head: ears, back hair, face, front hair ---
    face = _emask(HEAD_BOX) | _pmask(JAW)
    if puff:
        face |= _emask((112 - puff, 131, 128, 150)) | _emask((142, 131, 158 + puff, 150))
    ears = _emask((108, 124, 114, 137)) | _emask((156, 124, 162, 137))
    hair_back, hair_front, curls = _hair(V['hair_style'])
    cv.paint(ears, sk, 0.5 - 0.3 * (XX > 135))
    if hair_back is not None: _paint_curls(cv, hair_back, curls[0], hr)
    nxf = _run_nx(face)
    vf = 0.5 + 0.28 * (nxf < -0.62) * (YY < 146) - 0.25 * (nxf > 0.7) - 0.25 * (nxf > 0.4) * (YY > 147)
    cv.paint(face, sk, vf)
    if V['hair_style'] == "curls":
        _paint_curls(cv, hair_front, curls[0], hr)
    else:
        nxr = _run_nx(hair_front)
        vh = (0.5 + 0.3 * ((nxr < -0.35) & (YY < 112)) - 0.3 * (nxr > 0.62) - 0.26 * (YY >= 114)
              - 0.26 * ((YY >= 111) & (nxr > 0.2)))
        cv.paint(hair_front, hr, vh)
        shine = hair_front & (np.abs(np.hypot(XX - 133, (YY - 113) * 1.25) - 15) < 0.9) & (XX < 141) & (YY < 104)
        cv.tone(shine & _erode(hair_front), hr, 4)
    hair = (hair_front | (hair_back if hair_back is not None else False))
    posed_m = np.zeros((WH, WW), bool)
    for side, (sl, cf, hm) in posed.items():                      # posed arms: in front of the head
        if V['top'] == "hoodie": cv.paint(sl, tc, 0.6 - 0.45 * _run_nx(sl))
        else:
            up = sl & ~cf & (np.hypot(XX - SHOULDER[side][0], YY - SHOULDER[side][1]) < 36)
            cv.paint(sl & ~up, sk, 0.6 - 0.45 * _run_nx(sl & ~up)); cv.paint(up, tc, 0.6 - 0.45 * _run_nx(up))
        cv.paint(hm, sk, 0.6 - 0.45 * _run_nx(hm))
        posed_m |= sl | hm
        arms = arms | sl; hands = hands | hm

    # occlusion shadows (before outlines)
    hs = (_shift(hair_front, 0, 1) | _shift(hair_front, 0, 2)) & face & ~hair_front
    cv.tone(hs, sk, 1)
    chin = (_shift(face, 0, 1) | _shift(face, 0, 2) | _shift(face, 0, 3)) & neck & ~face
    cv.tone(chin, sk, 1)
    for am in (arm_l, arm_r):                                    # torso shade next to the arms
        cv.tone((_shift(am, -1, 0) | _shift(am, 1, 0)) & top & ~arms, tc, 1)
    cv.outline()
    arm_px = cv.rgb.copy() if front_sides else None               # 05: arm pixels before pocket/seam details

    rgb = cv.rgb
    seam = np.zeros((WH, WW), bool)
    # --- clothing details ---
    if V['top'] == "hoodie":
        band = top & (YY >= hem - 8)
        rgb[band] = tc[1]; rgb[band & (XX % 3 == 0)] = mix(tc[1], tc[0], 0.5)
        rgb[band & (YY == hem - 8)] = tc[0]
        seam |= tor & (YY == hem - 8)
        for am in (arm_l, arm_r):
            cuff = am & (YY >= 309 + dya)
            rgb[cuff & _erode(am)] = tc[1]
            rgb[cuff & _erode(am) & (XX % 3 == 0)] = mix(tc[1], tc[0], 0.5)
            rgb[am & (YY == int(round(309 + dya)))] = tc[0]
            seam |= am & (YY == int(round(309 + dya)))
            elb = int(round(262 + dya))                           # elbow folds
            ys = np.flatnonzero(am[elb])
            if ys.size > 10: rgb[elb, ys[3]:ys[-4]] = tc[1]; rgb[elb + 1, ys[4]:ys[-5]] = tc[3]
        # kangaroo pocket
        pk = [(112, 292), (158, 292), (165, 320), (165, 330), (105, 330), (105, 320)]
        d = Image.new("L", (WW, WH)); dd = ImageDraw.Draw(d)
        dd.line(pk + [pk[0]], fill=255); pm = np.array(d) > 0
        rgb[pm & top] = tc[1]
        for sx, ex in ((112, 105), (158, 165)):                    # pocket openings: lit lip
            d2 = Image.new("L", (WW, WH)); ImageDraw.Draw(d2).line([(sx + (1 if sx < 135 else -1), 293), (ex + (1 if ex < 135 else -1), 320)], fill=255)
            rgb[(np.array(d2) > 0) & top] = tc[3]
        rgb[(YY == 293) & (XX > 113) & (XX < 157) & top] = tc[3]
        # drawstrings with aglets
        for sx, ln in ((130, 22), (140, 19)):
            y0 = 187 - sh_up
            for k in range(ln):
                xx = sx + (1 if (sx > 135 and k > 12) else (-1 if (sx < 135 and k > 14) else 0))
                rgb[y0 + k, xx] = V['string'] if k < ln - 3 else tc[4]
            rgb[y0 + ln - 3:y0 + ln, sx + (1 if sx > 135 else -1)] = tc[0]
        seam |= hood & ~_erode(hood)
    else:
        rgb[top & (YY == hem - 1)] = tc[1]; rgb[top & (YY == hem - 2)] = tc[3]
        seam |= tor & (YY == hem - 1)
        for am in (arm_l, arm_r):
            sy = int(round(228 + dya))
            row = am & (YY == sy)
            rgb[row] = tc[0]; rgb[am & (YY == sy - 1) & _erode(am)] = tc[1]
            seam |= row
        pk = (148, 203, 159, 214)                                  # chest pocket (person's left)
        rgb[pk[1]:pk[3] + 1, pk[0]:pk[2] + 1] = V['string']
        rgb[pk[1], pk[0]:pk[2] + 1] = mix(V['string'], (255, 255, 255), 0.35)
        rgb[pk[3], pk[0]:pk[2] + 1] = mix(V['string'], P['ink'], 0.4); rgb[pk[1]:pk[3] + 1, pk[2]] = mix(V['string'], P['ink'], 0.4)
        rgb[pk[1] + 2, pk[0] + 1:pk[2]] = mix(V['string'], P['ink'], 0.25)          # stitch row
        seam[pk[1]:pk[3] + 1, pk[0]] = seam[pk[1]:pk[3] + 1, pk[2]] = True
        seam[pk[1], pk[0]:pk[2] + 1] = seam[pk[3], pk[0]:pk[2] + 1] = True
        seam |= coll & ~_erode(coll)
    # pants: centre seam + waistband
    rgb[legs & (XX == 135) & (YY < 356)] = pn[0]
    rgb[legs & (YY == hem - 1 + (2 if V['top'] == 'tee' else 0))] = pn[1] if V['top'] == "tee" else rgb[legs & (YY == hem - 1)]
    # shoe soles
    rgb[shoes & (YY >= 506)] = V['sole']; rgb[shoes & (YY == 509)] = sh[0]
    # hands: thumb + finger hints
    for sg, hm in ((1, hand_r), (-1, hand_l)):
        if not hm.any(): continue                                 # posed side: no default finger hints
        bx = (203 if sg > 0 else 67) + int(round(dxa)) * sg
        by = int(round(320 + dya))
        for k in range(6): rgb[by + k, bx] = sk[1]
        fy = int(round(333 + dya)); fx = (207 if sg > 0 else 63) + int(round(dxa)) * sg
        rgb[fy:fy + 3, fx] = sk[1]

    for side in front_sides:                                      # 05: front arms cover the pocket line / seams
        sl, cf, hm = posed[side]; fm = sl | hm
        rgb[fm] = arm_px[fm]
    for side, (sl, cf, hm) in posed.items():                      # posed cuffs (hoodie rib knit) + crisp edge
        rgb[sl & ~_erode(sl) & ~hm] = (tc if V['top'] == "hoodie" else sk)[0]
        if V['top'] == "hoodie":
            ci = cf & _erode(sl)
            rgb[ci] = tc[1]; rgb[ci & (XX % 3 == 0)] = mix(tc[1], tc[0], 0.5)
    keep = rgb[posed_m].copy() if posed else None

    # --- face ---
    _face_details(rgb, V, eyes, brow, mouth, puff, red, sweat, t, face, hair_front, neck, ears)
    if posed: rgb[posed_m] = keep                                 # the posed arm stays in front of the face

    body = cv.pid > 0
    below = body & ~(face | ears | hair) & (YY >= 146)
    win = (tor | neck) & ~(arms | hands) & below
    head = body & ~below
    gsil = ((tor | neck | shoes) & below) | ((arms | hands) & below) | head
    ghost = _ghost(body, below, tor | neck | shoes, arms | hands, seam, head)
    return Sprite(rgb, ghost, body, below, win, head, seam & below, gsil)

def _hair(style):
    """returns (back mask or None, front mask, (back circles, front circles))"""
    if style == "tuft":
        pts = [(109, 133), (107, 121), (108, 110), (112, 101), (119, 95), (127, 92), (130, 85), (134, 91), (138, 83), (141, 92),
               (148, 94), (155, 99), (160, 106), (162, 116), (162, 126), (160, 134),
               (158, 125), (156, 117), (153, 120), (151, 112), (147, 117), (143, 110), (140, 116), (136, 108), (131, 115),
               (127, 111), (124, 117), (119, 112), (116, 120), (113, 116), (111, 125)]
        return None, _pmask(pts), None
    cloud = _emask((104, 89, 166, 133))
    bumps = []
    for k in range(18):                                       # scalloped outline (skip the bottom, hidden by the face)
        a = 2 * math.pi * k / 18
        if 0.35 * math.pi < a < 0.65 * math.pi: continue
        bumps.append((135 + math.cos(a) * 30, 111 + math.sin(a) * 21, 4 + (k % 2)))
    for cx, cy, r in bumps: cloud |= _emask((cx - r, cy - r, cx + r, cy + r))
    hairline = YY < 112 + 0.02 * (XX - 135) ** 2
    front = cloud & hairline
    for x in range(115, 157, 7):                              # curly fringe edge
        y = 112 + 0.02 * (x - 135) ** 2
        front |= _emask((x - 3, y - 3, x + 3, y + 2)) & cloud
    return cloud, front, (bumps, [])

def _curl_marks(cv, m, hr):
    inner = _erode(_erode(m))
    for j, y in enumerate(range(90, 132, 5)):
        for x in range(104 + (j % 2) * 3, 168, 6):
            pts = [(x + 1, y), (x, y + 1), (x + 1, y + 2)]
            if all(0 <= py < WH and inner[py, px] for px, py in pts):
                lit = tuple(cv.rgb[y, x]) == hr[3]
                for px, py in pts: cv.rgb[py, px] = hr[2] if lit else hr[1]

def _paint_curls(cv, m, circles, hr):
    """afro: one soft-shaded mass lit from the top-left, curl texture as small 'c' marks"""
    nxr = _run_nx(m)
    ny = (YY - 100) / 20.0
    lit = ((XX - 121) / 17.0) ** 2 + ((YY - 98) / 10.0) ** 2 < 1
    v = 0.5 + 0.3 * lit - 0.3 * ((nxr > 0.55) | ((YY > 124) & (nxr > -0.2)))
    cv.paint(m, hr, v)
    _curl_marks(cv, m, hr)
    inner = _erode(m)
    for cx, cy, r in circles:                                 # a dark scallop under each outline bump
        for ang in (40, 70, 100, 130):
            x = int(round(cx + math.cos(math.radians(ang)) * (r - 1))); y = int(round(cy + math.sin(math.radians(ang)) * (r - 1)))
            if 0 <= y < WH and 0 <= x < WW and inner[y, x]: cv.rgb[y, x] = hr[1]

def _face_details(rgb, V, eyes, brow, mouth, puff, red, sweat, t, face, hair, neck, ears):
    sk = V['skin']
    K = mix(P['ink'], V['hair'][1], 0.3)
    if red > 0:                                              # flush: skin warms toward red
        rc = hx('#e0404a')
        for m in (face, ears):
            sel = m & ~hair
            rgb[sel] = (rgb[sel] * (1 - 0.3 * red) + np.array(rc) * 0.3 * red).astype(np.uint8)
    # blush
    bc = mix(sk[2], V['blush'], 0.45 + 0.45 * red)
    bw = 3 + (1 if red > 0.3 else 0)
    for x0 in (121 - puff - (1 if bw == 4 else 0), 147 + puff):
        rgb[138:138 + (2 if red > 0.3 else 1), x0:x0 + bw] = bc
    # nose hint (lit from the left)
    rgb[139, 136] = sk[1]; rgb[140, 136] = sk[1]; rgb[141, 135] = sk[1]; rgb[139, 134] = sk[3]
    # eyes
    cmap = {"K": K, "H": P['white'], "I": V['iris'], "W": P['white']}
    rows = EYES[eyes]
    mir = eyes in ("squeeze", "closed")
    ey = EYE_Y + EYE_DY.get(eyes, 0)
    _stamp(rgb, EYE_X[0], ey, rows, cmap)
    _stamp(rgb, EYE_X[1], ey, rows, cmap, mirror=mir)
    if eyes in ("open", "det"):                              # outer lash flick
        rgb[EYE_Y + 1 + (1 if eyes == "det" else 0), EYE_X[0] - 1] = K
        rgb[EYE_Y + 1 + (1 if eyes == "det" else 0), EYE_X[1] + 5] = K
    # brows (hair-dark)
    bcol = V['hair'][0] if V['hair_style'] == "curls" else V['hair'][1]
    for dx, dy in BROWS[brow]:
        rgb[EYE_Y + dy, EYE_X[0] + dx] = bcol
        rgb[EYE_Y + dy, 270 - (EYE_X[0] + dx)] = bcol
    if brow == "tense":                                     # knit crease
        rgb[EYE_Y - 3, 135] = sk[1]; rgb[EYE_Y - 2, 135] = sk[1]
    # mouth
    lip = mix(sk[0], hx('#8a2a3a'), 0.55)
    mmap = {"M": lip, "D": hx('#3a1420'), "W": P['white'], "R": hx('#d0606a')}
    ox, oy, mrows = MOUTHS[mouth]
    _stamp(rgb, MOUTH[0] + ox, MOUTH[1] + oy, mrows, mmap)
    if puff:                                                # puffed cheeks catch light
        rgb[139:141, 116 - puff] = sk[3]
    if sweat:
        dy = int((t * 5.0) % 7)
        L, Wd = hx('#4aa3ec'), hx('#a8dcff')
        _stamp(rgb, 156, 112 + dy, [".L.", "LWL", "LLL", ".L."], {"L": L, "W": Wd})

def _ghost(body, below, g1, g2, seam, head):
    g = np.zeros((WH, WW, 3), np.uint8)
    g1 = g1 & below; g2 = g2 & below
    g[g1] = BODY_FILL; g[g1 & ~_erode(g1)] = BODY_LINE
    g[g2] = BODY_FILL; g[g2 & ~_erode(g2)] = BODY_LINE
    g[seam & g1 & _erode(g1)] = SEAM
    g[head] = BODY_FILL; g[head & ~_erode(head)] = BODY_LINE
    return g

# ---------------- screen layers ----------------
Layers = namedtuple("Layers", "back front window body T")

def anchor_from_cam(z, c, o=(LW / 2, LH / 2)):
    """scene camera cam(z, c, o) -> (cx, cy, scale) for draw_avatar"""
    return (AX - c[0]) * z + o[0], (AY - c[1]) * z + o[1], z

def world_to_screen(q, cx=AX, cy=AY, scale=1.0):
    return cx + (q[0] - AX) * scale, cy + (q[1] - AY) * scale

def avatar_layers(cx=AX, cy=AY, scale=1.0, expr="neutral", breath=0.0, xray=0.0, t=0.0, variant="A",
                  size=(LW, LH), xray_head=0.0, arms=None):
    """back (RGBA, under the organs), front (RGBA, over the organs), window (bool: where organs show),
    body (bool: avatar pixels), T (world->screen). arms: see avatar_sprite (None = default pose)."""
    if arms is not None: arms = tuple(tuple(int(round(v)) if not isinstance(v, str) else v for v in a) for a in arms) or None
    S = (avatar_sprite(variant, expr, _q(breath), _q(t) if EXPRESSIONS[expr][5] else 0.0) if arms is None else
         avatar_sprite(variant, expr, _q(breath), _q(t) if EXPRESSIONS[expr][5] else 0.0, arms))
    x = float(np.clip(xray, 0, 1)); xh = float(np.clip(xray_head, 0, 1))
    w, h = size
    xs = np.floor((np.arange(w) - cx) / scale + AX + 1e-6).astype(int)
    ys = np.floor((np.arange(h) - cy) / scale + AY + 1e-6).astype(int)
    okx = (xs >= 0) & (xs < WW); oky = (ys >= 0) & (ys < WH)
    xs_c, ys_c = np.clip(xs, 0, WW - 1), np.clip(ys, 0, WH - 1)
    ok = oky[:, None] & okx[None, :]
    take = lambda arr: arr[ys_c[:, None], xs_c[None, :]]
    rgb, gh = take(S.rgb), take(S.ghost)
    body, below, win, head, seam, gsil = (take(m) & ok for m in (S.body, S.below, S.win, S.head, S.seam, S.gsil))
    # front
    fa = np.zeros((h, w), float); fr = rgb.astype(float)
    out = below & ~win & gsil                                       # arms, hands, shoes: dress -> ghost silhouette
    fr[out] = rgb[out] * (1 - x) + gh[out] * x; fa[out] = 1.0
    fa[win | (below & ~gsil)] = 1 - x                               # torso window + collar bits outside it fade away
    sw = win & seam
    if x > 0:
        fr[sw] = rgb[sw] * (1 - x) + np.array(SEAM, float) * x
        fa[sw] = np.maximum(1 - x, 0.3 * x)
    fa[head] = 1 - xh
    fr = np.clip(fr, 0, 255)
    front = np.dstack([fr.astype(np.uint8), (fa * 255 + 0.5).astype(np.uint8)])
    # back: ghost fill + outline under the organs
    ba = ((below & gsil) | (head & (xh > 0))).astype(np.uint8) * 255
    back = np.dstack([gh, ba])
    T = lambda q: world_to_screen(q, cx, cy, scale)
    win_s = win | (head if xh > 0 else np.zeros_like(head))
    return Layers(Image.fromarray(back, "RGBA"), Image.fromarray(front, "RGBA"), win_s, body, T)

def draw_avatar(im, cx=AX, cy=AY, scale=1.0, expr="neutral", breath=0.0, xray=0.0, t=0.0, variant="A",
                organs=None, xray_head=0.0, arms=None):
    """draw the character onto im (RGB, low-res). organs(im) is called between the back and front layers."""
    lay = avatar_layers(cx, cy, scale, expr, breath, xray, t, variant, im.size, xray_head, arms)
    if xray > 0 or xray_head > 0 or organs is not None:
        im.paste(lay.back, (0, 0), lay.back)
        if organs is not None: organs(im)
    im.paste(lay.front, (0, 0), lay.front)
    return lay

# ---------------- mini-map icon (24 x 40) ----------------
MINI_W, MINI_H = 24, 40
MINI_K = 0.115                                                       # body scale (uniform); the head is drawn chibi-size
def mini_xy(wx, wy):
    """world point -> icon pixel (body: uniform 0.115 scale from the neck down; head region: enlarged face)"""
    if wy <= 156: return 11.5 + (wx - AX) * 0.22, 0.5 + (wy - 96) * 0.185
    return 11.5 + (wx - AX) * MINI_K, 11.6 + (wy - 156) * MINI_K

MINI_HEAD = {   # o outline, h/H hair, s/S skin, e eye, m mouth
    "A": ["......oo.o....", ".....ohhoho...", "....ohHHhhho..", "...ohHhhhhhho.", "...ohhhhhhhho.",
          "...ohshhshhho.", "...psssssssSp.", "...psesssseSp.", "...psssssssSp.", "....pssmmsSp..",
          ".....psssSp...", "......pSSp...."],
    "B": ["...oooooooo...", "..ohhHHhhhho..", ".ohHHhhhhhhho.", "ohHhhhhhhhhhho", "ohhhhhhhhhhhho",
          "ohhhsssssshhho", ".ohsssssssSho.", "..psesssseSp..", "..psssssssSp..", "...pssmmsSp...",
          "....psssSp....", ".....pSSp....."],
}
MINI_ORGANS = [   # (world polygon, colour) -- breath/gum organ layout, front view
    ([(118, 170), (94, 182), (83, 215), (84, 244), (112, 224), (129, 228), (129, 184)], '#5c4a76'),
    ([(152, 170), (176, 182), (187, 215), (189, 246), (162, 228), (143, 204), (142, 178)], '#5c4a76'),
    ([(86, 250), (112, 236), (140, 244), (150, 252), (120, 266), (94, 266)], '#6a3a2a'),
    ([(150, 248), (178, 238), (186, 256), (176, 278), (150, 282)], '#6a2a4a'),
    ([(134, 204), (156, 199), (165, 214), (163, 231), (140, 228)], '#c03040'),
]

@lru_cache(maxsize=16)
def _mini(variant, xray, organs):
    V = VARIANTS[variant]
    im = Image.new("RGB", (MINI_W, MINI_H), P['ink'])
    d = ImageDraw.Draw(im)
    tc, pn, sk = V['top_c'], V['pants'], V['skin']
    cl = lambda c: mix(c, BODY_FILL, xray)
    M = lambda pts: [mini_xy(x, y) for x, y in pts]
    hem = 336 if V['top'] == "hoodie" else 331
    tor = torso_poly(0)
    d.polygon(M(tor), fill=cl(pn[2]))
    top = [q for q in tor if q[1] < hem]
    half = len(top) // 2
    d.polygon(M(top[:half] + [(201, hem), (69, hem)] + top[half:]), fill=cl(tc[2]))
    for sg in (1, -1):                                                       # arms, 1 px clear of the torso
        x = 21 if sg > 0 else 1
        y0, y1 = round(mini_xy(0, 188)[1]), round(mini_xy(0, 316)[1])
        sl = y1 if V['top'] == "hoodie" else round(mini_xy(0, 228)[1])
        d.rectangle([x, y0, x + 1, y1], fill=cl(sk[2])); d.rectangle([x, y0, x + 1, sl], fill=cl(tc[2]))
        d.rectangle([x, y1 + 1, x + 1, y1 + 2], fill=mix(sk[2], BODY_LINE, xray))
        if xray > 0: d.rectangle([x, y0, x + 1, y1], fill=mix(cl(tc[2]), mix(BODY_FILL, BODY_LINE, 0.6), xray))
    if organs and xray > 0:
        for pts, c in MINI_ORGANS: d.polygon(M(pts), fill=mix(BODY_FILL, hx(c), xray))
        d.line(M([(82, 246), (110, 228), (135, 236), (162, 230), (190, 250)]), fill=mix(BODY_FILL, hx('#d088a8'), xray))
        d.line(M([(135, 158), (135, 200)]), fill=mix(BODY_FILL, hx('#8a9cb4'), xray))
    mi = Image.new("L", im.size); ImageDraw.Draw(mi).polygon(M(tor), fill=255)
    a = np.array(im); m = np.array(mi) > 0
    a[m & ~_erode(m)] = mix(tc[0], BODY_LINE, xray)                          # silhouette outline
    rows = MINI_HEAD[variant]; hr = V['hair']
    cmap = {"o": hr[0], "p": sk[0], "h": hr[2], "H": hr[3], "s": sk[2], "S": sk[1], "e": P['ink'], "m": mix(sk[0], hx('#a03a4a'), 0.5)}
    x0 = 12 - len(rows[0]) // 2
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in cmap: a[j, x0 + i] = cmap[ch]
    a[11:13, 10:14] = np.array(sk[1], np.uint8)                              # neck
    return Image.fromarray(a)

def mini_icon(variant="A", xray=1.0, organs=True):
    """24x40 'you are here' icon. xray=1 + organs=True: ghost body with lung/heart/diaphragm/liver/stomach hints;
    xray=0: dressed. The face always shows. Map world points onto it with mini_xy()."""
    return _mini(variant, round(float(xray), 2), bool(organs)).copy()

# ---------------- 06 knuckles (append-only; existing sprites unchanged) ----------------
EYES["wide_down"] = [".KKK.", "KKKKK", "KHHKK", "KKKKK", "KKKKK", "KKKKK", "KIIIK", ".KIK."]   # wide eyes, iris low: looks at the hands
EYE_DY["wide_down"] = -1
EXPRESSIONS.update({
    "look_hand": ("wide_down", "raised", "o", 0, 0.0, False),     # surprised, looking down at the hands
    "focused":   ("det", "det", "press", 0, 0.0, False),
    "tense":     ("det", "tense", "press", 0, 0.12, False),         # effort without sweat
})
# finger-pull pose (front view): person's right hand (viewer's left, drawn in front) grips the left hand's fingers at the chest
POSE_CRACK = (("R", 202, 252, 152, 226, 1), ("L", 68, 252, 134, 226, 1))

@lru_cache(maxsize=64)
def _limb_world(arms=None, breath=0.0):
    """world masks (arms, hands) for a pose (same geometry as avatar_sprite)"""
    b = float(breath); dxa, dya = chest_x(b), -b
    arm_r = _pmask([(x + dxa, y + dya) for x, y in ARM_R]); arm_l = _pmask([(270 - x - dxa, y + dya) for x, y in ARM_R])
    hand_r = _pmask([(x + dxa, y + dya) for x, y in HAND_R]); hand_l = _pmask([(270 - x - dxa, y + dya) for x, y in HAND_R])
    for arm in (arms or ()):
        side, ex, ey, hx_, hy_ = arm[:5]
        sl, cf, hm = _posed_arm(side, (ex, ey), (hx_, hy_), dxa, dya)
        if side == "L": arm_l, hand_l = sl, hm
        else: arm_r, hand_r = sl, hm
    return arm_r | arm_l, hand_r | hand_l

def limb_masks(cx=AX, cy=AY, scale=1.0, arms=None, breath=0.0, size=(LW, LH)):
    """screen bool masks (arms, hands) for draw_avatar's camera; for drawing arm/hand bones after the avatar (06)"""
    if arms is not None: arms = tuple(tuple(int(round(v)) if not isinstance(v, str) else v for v in a) for a in arms) or None
    am, hm = _limb_world(arms, _q(breath))
    w, h = size
    xs = np.clip(np.floor((np.arange(w) - cx) / scale + AX + 1e-6).astype(int), 0, WW - 1)
    ys = np.clip(np.floor((np.arange(h) - cy) / scale + AY + 1e-6).astype(int), 0, WH - 1)
    return am[ys[:, None], xs[None, :]], hm[ys[:, None], xs[None, :]]
