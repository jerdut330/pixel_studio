"""06 What is that pop? (even scientists argue), 45 s -- knuckle cracking: scenes, timeline, overlays, frame(t).
Copied from the 05 stomach growl structure. Reuses lib.py, avatar.py (variant A; 06 additions appended there),
scenes_gum / scenes_breath / scenes_breath2 / scenes_brainfreeze / scenes_stomachgrowl helpers (read-only).
Anatomy follows out/knuckles/anatomy_brief.md: front view, person's left = viewer's right; the zoomed hand is the avatar's
left hand (viewer's right). Three coordinate spaces:
  * avatar world (hook / ending), via View(z, c) + avatar.anchor_from_cam
  * HAND coords (scene-local palm-view x-ray, fingers down, thumb on the viewer's right; brief sec. 2b)
  * CUT coords (side cutaway of the index MCP joint; proximal up, dorsal LEFT, palmar RIGHT; brief sec. 2c/2d)
and the deepest close-up (beats 5 + 8) is drawn straight in canvas coords from pre-built layer textures."""
from lib import *
import scenes_gum as SG
import scenes_breath as SB
import scenes_breath2 as S2
import scenes_brainfreeze as BF
import scenes_stomachgrowl as GR
import avatar as AV
from scipy.ndimage import distance_transform_edt
from scenes_gum import YY, XX, compose, floaters, bd_body, BODY_FILL, BODY_LINE
from scenes_breath import erode, fade_top, BAYF
from scenes_breath2 import lab, grid_world
from scenes_brainfreeze import View, vor, shade4, tint, dimm, dith, cell_col, hsh, pl2, LBIG, LSM, _keys, fg_particles

TOTAL = 45.0
SCN = [("hook", 0.0, 5.0), ("hand", 5.0, 9.0), ("capsule", 9.0, 13.0), ("pull", 13.0, 17.5), ("pop", 17.5, 23.5),
       ("debate", 23.5, 28.0), ("wait", 28.0, 32.5), ("truth", 32.5, 38.0), ("out", 38.0, 44.0), ("end", 44.0, 45.0)]
WIPE_IN = {"capsule", "pull", "debate", "wait", "truth", "out"}   # slice wipes; hook->hand = flash; pull->pop = dither
DISSOLVE_IN = {"pop"}
WIPE = 0.5
START = {n: a for n, a, _ in SCN}
YEL = hx('#ffd84a')
smoothstep = GR.smoothstep
def bump(x, c, w): return np.exp(-((x - c) / w) ** 2)
def ramp(*h): return tuple(hx(c) for c in h)

K = {k: hx(v) for k, v in dict(
    bone='#e8dcc0', boneS='#bfae8a', boneO='#6a5f48', cart='#cfe6f0', cartL='#eaf6fb', caps='#b89a68', lining='#c4703c',
    fibro='#8a8278', ten='#b8a0a4', fluid='#e8c070', fluidD='#3a2c1c', dot='#d8eef8', dotD='#4a6070', core='#1a2028',
    rim='#e8f4ff', haze='#cfd8e3', ring='#cfe8f0', art='#e0404a', vein='#7a1c2a', nerve='#f0e0a8', lig='#c8aa78',
    star='#ffffff', tide='#8a7a5c', cellB='#a88cc0', cellN='#4a2a62', lac='#f4fbff').items()}
BONE_R = ramp('#6a5f48', '#bfae8a', '#d9c9a0', '#e8dcc0', '#f6ecd0')
CART_R = ramp('#7a98a8', '#b8d4e0', '#c8e0ec', '#dceef6', '#eaf6fb')
CAPS_R = ramp('#5a4a30', '#8a7048', '#a88a5c', '#b89a68', '#cdb282')
TEN_R = ramp('#5a4448', '#8a7074', '#a88c90', '#b8a0a4', '#d4c0c4')
FAT_R = ramp('#5a4a28', '#a08a48', '#bca060', '#c8b070', '#dcc890')
SKIN_R = ramp('#5a3a30', '#8a5a48', '#a8806a', '#bc947a', '#d0aa90')
AREO_R = ramp('#3a2226', '#6a3e40', '#7e4c4c', '#925c5a', '#a66c66')
VOL_R = ramp('#6a5a44', '#b0a080', '#c8b898', '#d8c8a8', '#e8dcc4')
MARROW_R = ramp('#5a4a30', '#a08850', '#b89a60', '#c8ac70', '#d8bc80')

# ============================== captions (global time, exactly the beat sheet) ==============================
CAPS = [(0.8, 4.4, ["That satisfying **pop.**", "What is it?"]),
        (5.2, 8.8, ["A knuckle is where", "two **bones** meet."]),
        (9.2, 12.8, ["A soft sleeve holds", "slippery **fluid.**"]),
        (13.2, 17.0, ["The fluid hides **gas,**", "like fizz in a soda."]),
        (17.7, 23.3, ["Bones pull apart, and a", "gas **pocket** forms."]),
        (23.7, 27.8, ["What makes the sound", "is **still debated.**"]),
        (28.2, 32.2, ["The gas **dissolves** back.", "Re-crack: about 20 min."]),
        (32.7, 37.9, ["Studies find **no link**", "to arthritis."]),
        (38.4, 43.9, ["Crack again? **Silence.**", "Wait for it."])]
CAP_GY = 196
CAP_MAXW = 1010

def _segs(s):
    return [(p, YEL if k % 2 else P['white']) for k, p in enumerate(s.split("**")) if p]

def cap_size(lines):
    for sz in (56, 48):
        if all(font(sz).getlength(l.replace("**", "")) <= CAP_MAXW for l in lines): return sz
    return 40

def draw_captions(D, t):
    if T_FLASH <= t < 4.4: return                                              # never over the full-white dive flash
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
STAGES = [(13.0, 23.5, "THE PULL", hx('#ffb07a')), (28.0, 32.5, "ABOUT 20 MIN LATER", hx('#b8c8e8')),
          (32.5, 38.0, "THE TRUTH", hx('#7de0a8'))]
INSIDE_C = hx('#a8d0dc')
BEATS = [b for _, b, _ in SCN[:9]]

def hud_alpha(t):
    if t < 5.0: return 0.0
    if t < 5.3: return ease((t - 5.0) / 0.3)
    if t >= 38.0: return max(0.0, 1 - ease((t - 38.0) / 0.9))
    return 1.0

def draw_hud(D, t):
    a = hud_alpha(t)
    if a <= 0.01: return
    x, y = 50, 30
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
        if st[2].startswith("ABOUT"):                                   # soft ticking clock (HUD only)
            cx_, cy_ = x + 50 + f.getlength(st[2]) + 34, y + 14
            D.ellipse([cx_ - 20, cy_ - 20, cx_ + 20, cy_ + 20], fill=P['ink'])
            D.ellipse([cx_ - 16, cy_ - 16, cx_ + 16, cy_ + 16], outline=col, width=4)
            ang = -math.pi / 2 + int((t - st[0]) / 0.5) * math.pi / 4
            D.line([cx_, cy_, cx_ + math.cos(ang) * 11, cy_ + math.sin(ang) * 11], fill=col, width=4)
            D.line([cx_, cy_, cx_, cy_ - 7], fill=col, width=4)
    cur = max(i for i, b in enumerate(BEATS) if b <= t)
    for i in range(len(BEATS)):
        dx = x + i * 26; dy = 76
        pc = next((s[3] for s in STAGES if s[0] <= BEATS[i] < s[1]), INSIDE_C)
        if i < cur: c, r = mix(P['bg'], pc, 0.75 * a), 6
        elif i == cur: c, r = mix(P['bg'], P['white'] if (t * 2) % 1 < 0.5 else pc, a), 8
        else: c, r = mix(P['bg'], hx('#3a4252'), a), 5
        D.rectangle([dx - r - 2, dy + 8 - r - 2, dx + r + 2, dy + 8 + r + 2], fill=P['ink'])
        D.rectangle([dx - r, dy + 8 - r, dx + r, dy + 8 + r], fill=c)

T_SNAP = 19.5
def gap_frac(t):
    """JOINT GAP meter (no numbers): low 2-3, rising 4, jump at the pop, high 6, falling 7, near zero 8"""
    if t < 5.0: return 0.0
    if t < 13.0: return 0.12 + 0.01 * math.sin(t * 3.0)
    if t < 17.5: return lerp(0.12, 0.42, ease((t - 13.4) / 3.6))
    if t < T_SNAP: return 0.42 + 0.03 * ease((t - 17.6) / 1.8) + (0.01 * math.sin(t * 60) if t > 18.6 else 0.0)
    if t < T_SNAP + 0.12: return lerp(0.45, 1.0, ease((t - T_SNAP) / 0.12))
    if t < T_SNAP + 0.6: return lerp(1.0, 0.92, ease((t - T_SNAP - 0.12) / 0.48))
    if t < 28.3: return 0.92
    if t < 31.4: return lerp(0.92, 0.12, eio((t - 28.3) / 3.1))
    if t < 32.5: return 0.12
    return lerp(0.12, 0.06, ease((t - 32.5) / 1.5))

GAP_C = hx('#9fe0f0')
def draw_meter(D, t):
    a = hud_alpha(t)
    if a <= 0.01: return
    x, y, w, h = 50, 136, 420, 34
    f = font(40); top = f.getbbox("G")[1]
    lc = mix(P['bg'], hx('#d8f4ff'), a)
    D.text((x, 104 - top), "JOINT GAP", font=f, fill=lc, stroke_width=4, stroke_fill=P['ink'])
    D.rectangle([x, y, x + w, y + h], fill=P['ink'], outline=mix(P['bg'], P['dim'], a), width=3)
    fr = gap_frac(t)
    hot = T_SNAP <= t < T_SNAP + 0.5
    c = mix(GAP_C, (255, 255, 255), 0.6 if hot else 0.0)
    fw = int((w - 12) * fr)
    if fw > 0:
        D.rectangle([x + 6, y + 6, x + 6 + fw, y + h - 6], fill=mix(P['bg'], c, a))
        D.rectangle([x + 6, y + 6, x + 6 + fw, y + 11], fill=mix(P['bg'], mix(c, (255, 255, 255), 0.4), a))
    for k in range(1, 4):
        D.line([x + w * k / 4, y + h - 8, x + w * k / 4, y + h - 4], fill=mix(P['bg'], P['dim'], a), width=2)
    gx = x + font(40).getlength("JOINT GAP") + 26                      # glyph: two bone ends with a gap that opens
    op = 4 + 10 * fr
    for sg in (-1, 1):
        yy = 120 + sg * (op / 2 + 7)
        D.rounded_rectangle([gx, yy - 6, gx + 30, yy + 6], 5, fill=mix(P['bg'], K['bone'], a), outline=P['ink'], width=2)
    D.line([gx + 38, 120 - op / 2 - 4, gx + 38, 120 + op / 2 + 4], fill=lc, width=3)
    for sg in (-1, 1):
        yy = 120 + sg * (op / 2 + 4)
        D.polygon([(gx + 33, yy - sg * 4), (gx + 43, yy - sg * 4), (gx + 38, yy + sg * 2)], fill=lc)

# ============================== mini-map (beats 2-8) ==============================
MINI_ICON = AV.mini_icon("A", 1.0, False)
MINI_POS = (6, 88)
MINI_HAND = (21, 31)            # icon px (top-left of the 2x2 VR-hand rectangle); brief F3: mark (21.5, 31.5)
GLOW = hx('#ffd070')

def draw_mini(im, name, lt):
    d = ImageDraw.Draw(im)
    x0, y0 = MINI_POS
    d.rectangle([x0 - 2, y0 - 2, x0 + AV.MINI_W + 1, y0 + AV.MINI_H + 1], fill=P['ink'], outline=BODY_LINE)
    im.paste(MINI_ICON, MINI_POS)
    px, py = x0 + MINI_HAND[0], y0 + MINI_HAND[1]
    cx, cy = px + 1.0, py + 1.0
    if name == "hand" and lt < 1.2:                               # the whole hand lit, then the knuckle marker
        d.rectangle([px, py - 1, px + 1, py + 2], fill=GLOW)
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], outline=GLOW)
        return
    per = 1.0
    r = 2 + int(((lt % per) / per) * 2)
    d.ellipse([cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1], outline=P['ink'])
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GLOW if r < 3 else mix(GLOW, P['ink'], 0.4))
    d.rectangle([px, py, px + 1, py + 1], fill=P['white'] if (lt % per) < per / 2 else GLOW)

# ============================== avatar cameo (beats 2-8, top-right) ==============================
for _e in ("neutral", "curious", "puzzled", "relieved", "focused"):
    _x = AV.EXPRESSIONS[_e]
    AV.EXPRESSIONS.setdefault(_e + "_blink", ("closed",) + _x[1:])           # runtime-only blink twins
CAMEO_BOX = (199, 82, 267, 148)
CAMEO_CROP = (102, 91)

def cameo_expr(t):
    if t < 9.0: e = "curious"
    elif t < 13.0: e = "focused"
    elif t < T_SNAP: e = "tense"
    elif t < 23.5: e = "surprised"
    elif t < 28.0: e = "puzzled"
    elif t < 32.5: e = "neutral"
    else: e = "relieved"
    if e in ("neutral", "curious", "puzzled", "relieved", "focused") and AV.idle_blink(t, 2.9, 0.14, 0.6): e += "_blink"
    return e

def cameo_alpha(t):
    if t < 5.5 or t >= 38.0: return 0.0
    return min(ease((t - 5.5) / 0.5), ease((38.0 - t) / 0.4))

def draw_cameo(im, t):
    a = cameo_alpha(t)
    if a <= 0: return
    e = cameo_expr(t)
    S = AV.avatar_sprite("A", e, 0.0, 0.0)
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

# ============================== shared drawing helpers ==============================
def vcell(d, X, Y, r, c):
    """red cell (biconcave hint): dark rim + lighter centre when big enough"""
    if r < 1.3:
        d.rectangle([X - 1, Y - 1, X, Y], fill=c); return
    d.ellipse([X - r, Y - r * 0.75, X + r, Y + r * 0.75], fill=mix(c, P['ink'], 0.35))
    d.ellipse([X - r + 1, Y - r * 0.75 + 1, X + r - 1, Y + r * 0.75 - 1], fill=c)
    if r >= 2.4: d.point((X, Y), mix(c, (255, 255, 255), 0.25))

def blend_over(a, b, m, k):
    if not m.any() or k <= 0: return
    a[m] = (a[m].astype(float) * (1 - k) + b[m].astype(float) * k).astype(np.uint8)

def rings_draw(a, rings, col=None, th=1.0, flat=1.0, clip=None):
    """rings: (screen centre, radius px, alpha). Thin ellipse outlines (ry = flat * r) with a soft outer halo."""
    col = np.array(col or K['ring'], float)
    for (cx, cy), r, al in rings:
        if al <= 0.01 or r <= 0: continue
        dd = np.abs(np.hypot(XX - cx, (YY - cy) / max(flat, 0.05)) - r)
        m = dd < th
        if clip is not None: m &= clip
        a[m] = (a[m] * (1 - al) + col * al).astype(np.uint8)
        m2 = (dd >= th) & (dd < th + 1.2)
        if clip is not None: m2 &= clip
        a[m2] = (a[m2] * (1 - 0.35 * al) + col * 0.35 * al).astype(np.uint8)

# ============================== HAND X-RAY (scene-local, palm view, fingers down; brief sec. 2b) ==============================
# (proximal, distal, shaft width, base radius, head radius)
H_BONES = [
    ((112, 190), (105, 256), 7.5, 5.0, 5.2), ((128, 187), (126, 247), 8.0, 5.4, 5.5), ((145, 186), (148, 241), 8.0, 5.6, 5.6),
    ((162, 188), (170, 247), 8.0, 5.6, 5.6), ((184, 196), (197, 229), 8.6, 5.4, 5.4),                     # metacarpals 5..1
    ((104, 266), (99.5, 296), 6.4, 4.6, 4.0), ((126, 257), (124, 293), 7.0, 4.8, 4.2), ((148, 251), (150, 290), 7.0, 4.8, 4.2),
    ((171, 257), (174, 292), 7.0, 4.8, 4.2), ((199, 238), (206, 262), 7.4, 5.0, 4.4),                     # proximal phalanges
    ((98.5, 302), (96.8, 320), 5.6, 4.0, 3.6), ((123.5, 299), (122.5, 323), 6.0, 4.2, 3.7),
    ((150.5, 296), (151.5, 324), 6.0, 4.2, 3.7), ((174.5, 298), (176, 319), 6.0, 4.2, 3.7),                # middle phalanges
    ((96.4, 326), (95.8, 338), 4.6, 3.6, 3.3), ((122.2, 329), (121.8, 344), 5.0, 3.8, 3.5),
    ((152, 330), (152.6, 348), 5.0, 3.8, 3.5), ((176.4, 325), (177.2, 340), 5.0, 3.8, 3.5), ((207.4, 268), (210.5, 287), 5.6, 4.0, 3.8),
    ((118, 20), (123, 147), 11.0, 6.0, 6.4), ((165, 20), (172, 146), 15.0, 8.0, 11.0)]                     # ulna, radius
H_CARP = [(178, 165, 8.5, 6.0), (158, 161, 7.5, 6.5), (139, 165, 7.0, 6.0), (126, 171, 4.2, 4.2),
          (192, 183, 6.5, 6.0), (175, 181, 6.0, 5.6), (155, 180, 7.5, 7.0), (133, 182, 7.0, 6.5)]
H_FINGERS = [[(105, 256), (99.5, 296), (96.8, 320), (95.8, 340)], [(126, 247), (124, 293), (122.5, 323), (121.8, 346)],
             [(148, 241), (150, 290), (151.5, 324), (152.6, 350)], [(170, 247), (174, 292), (176, 319), (177.2, 342)],
             [(197, 229), (206, 262), (210.5, 289)]]
H_MCP2 = (170.0, 252.0)
H_ART = [[(112, 0), (113, 100), (116, 160), (119, 196), (126, 207), (140, 213), (158, 213), (174, 207), (186, 197), (191, 182)],
         [(188, 0), (190, 100), (193, 150), (194, 168), (191, 182)],
         [(116, 208), (115, 250), (110, 262), (101, 300), (97, 338)], [(116, 208), (115, 250), (120, 262), (128, 300), (127, 342)],
         [(137, 212), (137, 246), (143, 256), (145, 300), (147, 348)], [(137, 212), (137, 246), (131, 256), (130, 300), (126, 340)],
         [(159, 212), (160, 246), (156, 256), (155, 300), (157, 350)], [(159, 212), (160, 246), (166, 258), (170, 300), (172, 342)],
         [(178, 205), (181, 250), (180, 262), (182, 300), (182, 340)], [(188, 196), (204, 226), (213, 250), (218, 270), (219, 288)]]

def _bone_field(HX, HY, p0, p1, w, rb, rh):
    (x0, y0), (x1, y1) = p0, p1
    dx_, dy_ = x1 - x0, y1 - y0; L = math.hypot(dx_, dy_)
    ux, uy = dx_ / L, dy_ / L
    s = (HX - x0) * ux + (HY - y0) * uy
    u = np.clip(s / L, 0, 1)
    n = (HX - x0) * uy - (HY - y0) * ux                          # signed: + toward the viewer's right for a downward bone
    d = np.hypot(HX - (x0 + u * dx_), HY - (y0 + u * dy_))
    r = w / 2 + (rb - w / 2) * np.exp(-((u * L) / (rb * 1.3)) ** 2) + (rh - w / 2) * np.exp(-(((1 - u) * L) / (rh * 1.3)) ** 2)
    return d < r, d, r, n, s, L, u

_HXC = {}
def hand_static(v):
    """x-ray hand for camera v (cached): ghost skin + muscle pads, bones (3-tone, cortex, cartilage slivers), tendons"""
    key = (round(v.z, 4), round(v.c[0], 3), round(v.c[1], 3))
    if key in _HXC: return _HXC[key]
    HX, HY = v.WX, v.WY; z = v.z
    a = np.empty((LH, LW, 3), np.uint8); a[:] = P['bg']
    # ghost skin: forearm + palm + fingers + thumb
    sk = (HX > 92) & (HX < 206) & (HY < 160)
    sk |= v.poly([(96, 150), (204, 150), (212, 190), (206, 214), (190, 236), (184, 262), (100, 274), (94, 230), (95, 180)])
    for f in H_FINGERS:
        for p0, p1 in zip(f, f[1:]):
            m, d, r, n, s, L, u = _bone_field(HX, HY, p0, p1, 16.5 if f[0][0] < 190 else 18.0, 8.6, 8.4)
            sk |= m
    dE = distance_transform_edt(sk) / z
    shade4(a, sk, ramp('#6e82a7', '#141c2c', '#182236', '#1c283e', '#223048'), 0.3 + 0.55 * np.clip(dE / 9, 0, 1), outline=False)
    a[sk & ~erode(sk)] = BODY_LINE
    a[sk & (dE > 0.9) & (dE < 1.6)] = mix(BODY_LINE, BODY_FILL, 0.6)
    for (cx, cy, rx, ry) in ((188, 214, 15, 22), (108, 214, 10, 25)):         # thenar / hypothenar pads (dim)
        pm = v.ell(cx, cy, rx, ry) & sk
        a[pm & (BAYF < 0.55)] = hx('#2a3450'); a[pm & (BAYF < 0.12)] = hx('#34405e')
    # flexor tendons (palm side, in front of the bones): pale grey-pink translucent bands + pulley marks
    ten = np.zeros((LH, LW), bool); pul = np.zeros((LH, LW), bool)
    for f in H_FINGERS[:4]:
        chain = [(148 + (f[0][0] - 148) * 0.35, 150)] + f
        for k, (p0, p1) in enumerate(zip(chain, chain[1:])):
            m, d, r, n, s, L, u = _bone_field(HX, HY, p0, p1, 3.2, 1.6, 1.6)
            ten |= m
            if k >= 1:
                pul |= (np.abs(s - 6) < 0.7) & (d < 3.2)
    bones = np.zeros((LH, LW), bool)
    for p0, p1, w, rb, rh in H_BONES:
        m, d, r, n, s, L, u = _bone_field(HX, HY, p0, p1, w, rb, rh)
        if not m.any(): continue
        rel = d / np.maximum(r, 0.5)
        vv = 0.62 - 0.38 * n / np.maximum(r, 0.5) + 0.22 * (rel > 0.72)
        mid = (u > 0.22) & (u < 0.78) & (rel < 0.42)
        vv = vv - 0.32 * mid
        shade4(a, m, BONE_R, vv, outline=False)
        if z >= 1.3:
            d1, gp, cid = vor(HX, HY, 1.6, p0[0])
            a[m & ~mid & (rel < 0.7) & (gp < 0.09)] = BONE_R[1]                   # trabecular speckle in the ends
        cap = m & ((s > L - 0.9) | (s < 0.9)) & (rel > 0.35)
        a[cap] = K['cart']; a[cap & (BAYF < 0.4)] = K['cartL']
        a[m & ~erode(m)] = BONE_R[0]
        bones |= m
    for cx, cy, rx, ry in H_CARP:
        m = v.ell(cx, cy, rx, ry)
        vv = 0.62 - 0.3 * (HX - cx) / rx - 0.15 * (HY - cy) / ry
        shade4(a, m, BONE_R, vv, outline=True)
        a[m & erode(m) & (np.hypot((HX - cx) / rx, (HY - cy) / ry) > 0.78) & (BAYF < 0.5)] = BONE_R[4]
        bones |= m
    tm = ten & sk
    tint(a, tm, hx('#b89aa0'), 0.32)
    tint(a, tm & ~erode(tm), hx('#d8bcc2'), 0.3)
    a[pul & sk & (BAYF < 0.6)] = hx('#c8b0b4')
    _HXC.clear(); _HXC[key] = (a, sk)
    return a, sk

H_ART_P = [GR.Tube(p, 6, 0.4) for p in H_ART]
def hand_xray(v, t, pulse=0.0):
    a0, sk = hand_static(v)
    a = a0.copy()
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for i, tb in enumerate(H_ART_P):                                          # arteries: arch + digitals, red cells flowing
        pts = [v.T(tuple(q)) for q in tb.P[::5]] + [v.T(tuple(tb.P[-1]))]
        d.line(pts, fill=hx('#5a1824'), width=max(1, int(round(1.6 * v.z))), joint="curve")
        d.line(pts, fill=hx('#a02a38'), width=max(1, int(round(0.8 * v.z))), joint="curve")
        n = max(2, int(tb.L / 16))
        for k in range(n):
            s = (k * tb.L / n + t * 26 + i * 7) % tb.L
            X, Y = v.T(tb.at(s)); vcell(d, X, Y, max(1.0, 0.75 * v.z), cell_col(0.55 + 0.45 * s / tb.L))
    a = np.array(im)
    a[~sk & (a != a0).any(2)] = a0[~sk & (a != a0).any(2)]                     # vessels stay inside the hand
    if pulse > 0:                                                             # index MCP: pulsing ring
        X, Y = v.T(H_MCP2)
        rr = (6.5 + 2.0 * math.sin(t * 7.0)) * v.z
        ring = np.abs(np.hypot(XX - X, YY - Y) - rr) < 1.0
        a[ring] = (a[ring] * (1 - 0.85 * pulse) + np.array(GLOW) * 0.85 * pulse).astype(np.uint8)
        gl = (np.hypot(XX - X, YY - Y) < rr - 1) & (BAYF < 0.25 * pulse)
        a[gl] = (a[gl] * 0.5 + np.array(hx('#fff0c0')) * 0.5).astype(np.uint8)
    return Image.fromarray(a)

# ============================== MCP SIDE CUTAWAY (CUT coords; brief sec. 2c/2d) ==============================
HEAD_C, HEAD_R = (118.0, 212.0), 34.0
CUP0, CUP_R = 207.5, 40.0                      # cup surface (phalanx base) at rest: y = CUP0 + sqrt(CUP_R^2 - dx^2)
def head_y(dx): return HEAD_C[1] + np.sqrt(np.clip(HEAD_R ** 2 - np.asarray(dx, float) ** 2, 0, None))
def cup_y(dx): return CUP0 + np.sqrt(np.clip(CUP_R ** 2 - np.asarray(dx, float) ** 2, 0, None))
REST_FILM = float(cup_y(0) - head_y(0))        # 1.5
def gap_c(g): return (float(head_y(0)) + float(cup_y(0)) + g) / 2

def geo(CX, CY, g):
    """joint geometry masks for arrays of cut coords (works for images and point lists)"""
    sp = smoothstep(196, 300, CY)
    SY = CY - g * sp
    dx = CX - 118.0
    head = dx ** 2 + (CY - 212) ** 2 < HEAD_R ** 2
    hwm = 20 + 14 * smoothstep(168, 212, CY)
    M = head | ((CY < 212) & (np.abs(dx) < hwm))
    PY = CY - g
    hwp = np.interp(PY, [0, 268, 320, 480], [29, 29, 19.5, 18])
    corner = 3.5 * np.clip(1 - (PY - 236) / 7, 0, 1)
    cupy = cup_y(dx)
    Ph = (PY >= cupy) & (np.abs(dx) < hwp - corner)
    xc = 84 - 8 * bump(SY, 238, 20)
    xp = 152 + 6 * bump(SY, 238, 20)
    env = (CX > xc) & (CX < xp) & (SY > 194) & (SY < 270)
    return dict(SY=SY, dx=dx, head=head, M=M, PY=PY, Ph=Ph, cupy=cupy, xc=xc, xp=xp, cav=env & ~M & ~Ph)

def fat_fill(a, m, X, Y, seed, k=1.0):
    if not m.any(): return
    d1, gp, cid = vor(X, Y, 4.6, seed)
    shade4(a, m, FAT_R, 0.42 + 0.4 * cid - 0.5 * np.clip(d1 - 0.5, 0, 1), outline=False)
    a[m & (gp < 0.075)] = hx('#7a6238')
    a[m & (d1 < 0.1) & (cid > 0.55)] = hx('#6a4a2a')

def tendon_fill(a, m, rel, Y, ten, hw):
    if not m.any(): return
    vv = 0.62 - 0.35 * (rel / np.maximum(hw, 1)) + 0.1 * np.sin(Y * 0.31)
    shade4(a, m, TEN_R, vv, outline=False)
    crimp = (1 - ten) * 0.7 * np.sin(Y * 0.8)
    a[m & (np.abs(((rel + crimp) % 2.2) - 1.1) < 0.22)] = TEN_R[1]
    a[m & ~erode(m)] = TEN_R[0]

def skin_fill(a, m, depth, Y, outer_left=True):
    if not m.any(): return
    vv = 0.35 + 0.5 * np.clip(depth / 9, 0, 1)
    shade4(a, m, SKIN_R, vv, outline=False)
    a[m & (depth < 2.2)] = hx('#d8b8a0')                      # epidermis
    a[m & (depth < 0.9)] = hx('#5a3a30')
    a[m & (np.abs(depth - 2.6) < 0.4) & (np.abs(np.sin(Y * 1.4)) < 0.5)] = hx('#c49a84')   # dermal papillae ridge

CUT_VESSELS = [  # (x, half width, kind, y0, y1, speed) in soft (SY) coords; kind a = artery (bright), v = vein (dark)
    (59.0, 2.3, 'v', -40, 520, -9.0), (211.0, 1.9, 'a', -40, 520, 14.0), (217.5, 2.5, 'v', -40, 520, -8.0),
    (91.0, 1.3, 'v', -40, 188, -7.0), (156.0, 1.4, 'a', -40, 190, 12.0), (148.0, 1.4, 'a', 285, 520, 12.0),
    (90.5, 1.2, 'v', 282, 520, -7.0)]

def cut_section(v, st):
    """the side cutaway into a canvas array. st: t, g (phalanx slide), ten (tension 0..1), lig, caps_hi, dots (list of
    cut points), pocket (w, h scale 0..1), pk_wob"""
    t, g, ten = st['t'], st['g'], st.get('ten', 0.0); z = v.z
    CX, CY = v.WX, v.WY
    G_ = geo(CX, CY, g); SY = G_['SY']; dx = G_['dx']
    a = np.empty((LH, LW, 3), np.uint8); a[:] = P['bg']
    xds = 46 - 1.6 * bump(SY, 246, 16)
    xso = 240 + 0.7 * np.sin(SY * 1.1)
    inside = (CX >= xds) & (CX <= xso)
    # loose areolar tissue everywhere (dimmest)
    vv = 0.5 + 0.25 * np.sin(CX * 0.7 + 2 * np.sin(SY * 0.23)) * np.sin(SY * 0.5)
    shade4(a, inside, AREO_R, vv, outline=False)
    a[inside & (np.abs(np.sin(CX * 0.9 + 1.7 * np.sin(SY * 0.21) + SY * 0.12)) < 0.07)] = AREO_R[1]
    soft = inside.copy()
    # dorsal: skin | fat | extensor tendon (+ hood over the joint)
    ec = 80 - 7 * bump(SY, 245, 45); ehw = 5 + 1.6 * bump(SY, 248, 22)
    fatD = inside & (CX >= xds + 8) & (CX < ec - ehw)
    fat_fill(a, fatD, CX, SY, 3.0)
    ext = inside & (np.abs(CX - ec) < ehw)
    tendon_fill(a, ext, CX - ec, SY, ten, ehw)
    skD = inside & (CX < xds + 8)
    skin_fill(a, skD, CX - xds, SY)
    crease = skD & (CX - xds < 3.5) & (np.abs(np.sin((SY - 246) * 0.55)) < 0.12) & (np.abs(SY - 246) < 14)
    a[crease & (BAYF < 1 - 0.85 * ten)] = hx('#6a4438')                         # knuckle creases flatten when pulled
    # palmar: FDP, FDS (+ sheath), A1 pulley, fat pad, skin
    fdp_c = 177 + 2 * bump(SY, 240, 40); fds_c = 192 + 2.6 * bump(SY, 240, 40)
    fdp = inside & (np.abs(CX - fdp_c) < 7); fds = inside & (np.abs(CX - fds_c) < 7)
    tendon_fill(a, fdp, CX - fdp_c, SY, ten, 7.0); tendon_fill(a, fds, CX - fds_c, SY, ten, 7.0)
    a[inside & (np.abs(CX - (fdp_c - 7.6)) < 0.55)] = hx('#d8b0b0')             # sheath lining
    pul = inside & (CX >= fds_c + 7) & (CX < fds_c + 11) & (SY > 228) & (SY < 272)
    fatP = inside & (CX >= fds_c + 7) & (CX < 224) & ~pul
    fat_fill(a, fatP, CX, SY, 5.0)
    shade4(a, pul, CAPS_R, 0.6 + 0.2 * np.sin(SY * 0.9), outline=False)
    a[pul & (np.abs(np.sin(SY * 1.3 + CX * 0.4)) < 0.15)] = CAPS_R[1]
    skP = inside & (CX >= 224)
    skin_fill(a, skP, xso - CX, SY)
    a[skP & (xso - CX < 1.0) & (np.sin(SY * 1.1) > 0.3)] = hx('#e8c8b0')       # fingerprint ridge ticks
    # nerve (cream, fascicles) beside the palmar vessels
    nv = inside & (np.abs(CX - 205.5) < 1.6)
    a[nv] = hx('#c8b888'); a[nv & (np.abs(np.sin(SY * 0.7)) < 0.35)] = K['nerve']
    # vessels (soft tissue only): wall + lumen, cells drawn later
    for x0, hw, kind, y0, y1, sp_ in CUT_VESSELS:
        vm = inside & (np.abs(CX - x0) < hw + 0.7) & (SY > y0) & (SY < y1)
        lm = vm & (np.abs(CX - x0) < hw)
        a[vm] = hx('#5a1018') if kind == 'a' else hx('#3a0a12')
        a[lm] = hx('#b02a38') if kind == 'a' else hx('#5a1622')
    dimm(a, soft, 0.66)
    # volar plate (palmar wall of the capsule), dorsal capsule (fibrous + synovial lining), cavity fluid
    M, Ph, cav, xc, xp = G_['M'], G_['Ph'], G_['cav'], G_['xc'], G_['xp']
    vpw = np.interp(SY, [196, 222, 240, 262, 272], [5, 7, 12, 12, 8])
    xpe = xp - 5 * smoothstep(256, 266, SY)
    vol = (CX >= xpe) & (CX < xp + vpw) & (SY > 196) & (SY < 274) & ~Ph & ~M
    shade4(a, vol, VOL_R, 0.6 + 0.25 * np.sin(SY * 0.17) - 0.15 * (CX - xp) / 12, outline=False)
    a[vol & (np.abs(np.sin(CX * 1.6 + SY * 0.8)) < 0.13)] = VOL_R[1]
    a[vol & (np.abs(np.sin(CX * 1.6 - SY * 0.8)) < 0.1)] = VOL_R[1]
    capD = (CX <= xc) & (CX > xc - 4.6) & (SY > 190) & (SY < 274)
    shade4(a, capD, CAPS_R, 0.62 + 0.15 * np.sin(SY * 0.2), outline=False)
    crimp = (1 - ten) * 0.9 * np.sin(SY * 0.7)
    a[capD & (np.abs(((CX - xc + crimp) % 1.6) - 0.8) < 0.22)] = CAPS_R[2]
    a[capD & (CX < xc - 3.6)] = K['fibro']
    lin = (capD & (CX > xc - 1.3)) | (vol & (CX < xpe + 1.3) & (SY < 266))
    fold = cav & ((CX < xc + 2.4 * bump(SY, 221, 4) + 2.2 * bump(SY, 259 + g * 0.5, 4)) |
                  (CX > xp - 2.2 * bump(SY, 221, 4) - 2.0 * bump(SY, 259 + g * 0.5, 4)))
    a[lin | fold] = K['lining']
    a[(lin | fold) & (BAYF < 0.25)] = hx('#e09060')
    if st.get('caps_hi', 0) > 0:
        tint(a, capD | vol | lin | fold, hx('#ffe0b0'), 0.35 * st['caps_hi'])
    # joint fluid (clear pale amber over the dark cavity)
    a[cav] = mix(K['fluidD'], K['fluid'], 0.64)
    a[cav & (BAYF < 0.25)] = mix(K['fluidD'], K['fluid'], 0.74)
    rip = np.abs(np.sin(SY * 1.1 + 0.7 * np.sin(CX * 0.22 + t * 1.5))) < 0.07
    a[cav & rip & (BAYF < 0.5)] = mix(K['fluid'], (255, 255, 255), 0.3)
    # bones (metacarpal fixed, phalanx slides with g)
    rr = np.hypot(dx, CY - 212)
    cosd = np.clip((CY - 212) / np.maximum(rr, 1e-3), -1, 1)
    cartH = G_['head'] & (rr > HEAD_R - 5.6 * (0.45 + 0.55 * cosd)) & (CY > 215)
    cupy = G_['cupy']; PY = G_['PY']
    cartC = Ph & (PY < cupy + 4.6 * (0.55 + 0.45 * np.clip(1 - (dx / 29) ** 2, 0, 1)))
    for bm, BY, seed in ((M & ~cartH, CY, 1.0), (Ph & ~cartC, PY, 2.0)):
        if not bm.any(): continue
        dE = distance_transform_edt(bm) / z
        d1, gp, cid = vor(CX, BY, 4.4, seed)
        shade4(a, bm, MARROW_R, 0.4 + 0.35 * cid - 0.25 * (d1 > 0.55), outline=False)
        a[bm & (d1 < 0.13) & (cid > 0.6)] = hx('#e0cc90')                     # marrow fat cells catch light
        dense = np.where(np.abs(BY - 250) > 70, 0.07, 0.17)
        st_ = bm & (gp < dense)
        a[st_] = BONE_R[3]; a[st_ & (BAYF < 0.35)] = BONE_R[2]
        cor = bm & (dE < 3.4)
        shade4(a, cor, BONE_R, 0.7 - 0.3 * dx / 34 - 0.15 * (dE / 3.4), outline=False)
        a[cor & (hsh(np.floor(CX * 1.2), np.floor(BY * 1.2), seed) > 0.95)] = BONE_R[1]   # osteocyte lacunae
        a[bm & ~erode(bm)] = BONE_R[0]
    for cm, BY in ((cartH, CY), (cartC, PY)):
        if not cm.any(): continue
        shade4(a, cm, CART_R, 0.62 + 0.2 * cosd * (1 if cm is cartH else 0) + 0.1 * np.sin(CX * 0.3), outline=False)
        if z >= 1.4:
            a[cm & (hsh(np.floor(CX / 2.6), np.floor(BY / 2.6), 4.0) > 0.88) & (BAYF < 0.6)] = hx('#9a86b0')  # chondrocytes
    a[cartH & ~np.roll(M, -1, axis=0)] = K['cartL']                          # gliding surfaces
    a[cartC & ~np.roll(Ph, 1, axis=0)] = K['cartL']
    a[(M & ~cartH) & np.roll(cartH, -1, axis=0)] = K['tide']                 # tide line under the cartilage
    a[(Ph & ~cartC) & np.roll(cartC, 1, axis=0)] = K['tide']
    return a, G_, inside

def cut_cells(im, v, st, inside):
    """red cells flowing in the soft-tissue vessels (vein up dark red, artery down bright red) + lining capillaries"""
    t, g = st['t'], st['g']; d = ImageDraw.Draw(im); z = v.z
    r = max(1.0, 1.1 * z)
    for i, (x0, hw, kind, y0, y1, sp_) in enumerate(CUT_VESSELS):
        L = y1 - y0; n = int(L / 11)
        for k in range(n):
            sy = y0 + ((k * L / n + t * sp_ + i * 13) % L)
            cy = sy + g * smoothstep(196, 300, sy + g * 0.6)
            X, Y = v.T((x0 + 0.5 * math.sin(k * 1.7 + t * 2), cy))
            if not (0 <= X < LW and 0 <= Y < LH): continue
            u = (sy - y0) / L
            c = cell_col(0.65 + 0.35 * (1 - u)) if kind == 'a' else mix(hx('#5a1420'), hx('#a02838'), 0.3 + 0.4 * u)
            vcell(d, X, Y, r, c)
    for k in range(7):                                                        # lining capillaries
        sy = 200 + k * 11 + 2 * math.sin(t * 3 + k)
        cy = sy + g * smoothstep(196, 300, sy)
        xc = 84 - 8 * math.exp(-((sy - 238) / 20) ** 2) - 2.2
        X, Y = v.T((xc, cy)); d.rectangle([X - 0.5, Y - 0.5, X + 0.5, Y + 0.5], fill=K['art'])

def cut_dots(a, v, pts, g, al=1.0):
    """dissolved gas: pale 2x2 specks (with a dark shadow pixel) where they sit in the fluid"""
    if not pts: return
    xs = np.array([p[0] for p in pts]); ys = np.array([p[1] for p in pts])
    ok = geo(xs, ys, g)['cav']
    for (x, y, *rest), o in zip(pts, ok):
        if not o: continue
        k = al * (rest[0] if rest else 1.0)
        if k <= 0.02: continue
        X, Y = v.T((x, y)); X, Y = int(X), int(Y)
        if not (1 <= X < LW - 2 and 1 <= Y < LH - 2): continue
        a[Y + 1:Y + 3, X + 1] = (a[Y + 1:Y + 3, X + 1] * (1 - 0.5 * k) + np.array(K['dotD']) * 0.5 * k).astype(np.uint8)
        a[Y:Y + 2, X:X + 2] = (a[Y:Y + 2, X:X + 2] * (1 - k) + np.array(K['dot']) * k).astype(np.uint8)

GAS_F, GAS_D, GAS_H = hx('#e2e8ee'), hx('#c8d0d8'), hx('#b4bec8')
def gas_fill(a, m, ny):
    """gas pocket look: pale white-grey fill, faint dither, soft grey haze toward the middle, bright 1-2 px rim,
    thin grey edge outside so it separates from the pale cartilage"""
    if not m.any(): return
    out = (np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)) & ~m
    a[out] = hx('#8a96a4')
    a[m] = GAS_F
    a[m & (BAYF < 0.28)] = GAS_D
    hz = m & (np.abs(ny) < 0.45) & (BAYF < 0.45)
    a[hz] = GAS_H
    in1 = m & ~erode(m)
    a[in1] = (255, 255, 255)
    a[m & erode(m) & ~erode(erode(m))] = K['rim']

def cut_pocket(a, v, G_, g, pw, ph, t):
    """gas pocket (cavity) in the middle of the gap: lens, dark core (MRI void), pale haze, bright rim"""
    if pw <= 0.02 or ph <= 0.02: return None
    CX, CY = v.WX, v.WY
    gc = gap_c(g)
    film = REST_FILM + g
    hw = 15.0 * pw * (1 + 0.05 * math.sin(t * 9.0))
    hh = max(0.6, film / 2 - 0.5) * ph * (1 - 0.04 * math.sin(t * 9.0 + 1))
    q = np.clip(1 - (G_['dx'] / hw) ** 2, 0, 1) ** 0.75
    m = (np.abs(G_['dx']) < hw) & (np.abs(CY - gc) < hh * q) & ~G_['M'] & ~G_['Ph']
    if not m.any(): return None
    gas_fill(a, m, (CY - gc) / max(hh, 0.5))
    X, Y = v.T((118 - hw * 0.35, gc - hh * 0.35))
    a[(np.abs(XX - X) < 1.5 * v.z) & (np.abs(YY - Y) < 0.6) & m] = (255, 255, 255)
    return m

def lig_ghost(im, v, g, al):
    """collateral + accessory collateral ligaments: dim cut-away ghost behind the slice (brief F5)"""
    if al <= 0.01: return
    lay = im.copy(); d = ImageDraw.Draw(lay)
    w = max(1, int(round(1.2 * v.z)))
    for k in range(5):
        p0 = (98 + k * 2.2, 206 + k * 2.5); p1 = (120 + k * 2.6, 262 + k * 1.6 + g)
        d.line([v.T(p0), v.T(((p0[0] + p1[0]) / 2 + 2, (p0[1] + p1[1]) / 2)), v.T(p1)], fill=K['lig'], width=w, joint="curve")
    for k in range(3):
        p0 = (104 + k * 2, 214 + k * 2); p1 = (150 + k * 1.5, 234 + k * 7 + g * 0.5)
        d.line([v.T(p0), v.T(p1)], fill=mix(K['lig'], P['ink'], 0.2), width=w)
    a = np.array(im); b = np.array(lay); m = (a != b).any(2)
    blend_over(a, b, m, 0.5 * al)
    im.paste(Image.fromarray(a))

# dissolved-gas dot field (cut coords) sampled inside the cavity at rest
_rr = random.Random(66)
GAS_DOTS = []
while len(GAS_DOTS) < 26:
    x, y = _rr.uniform(76, 160), _rr.uniform(194, 268)
    if geo(np.array([x]), np.array([y]), 0.0)['cav'][0]: GAS_DOTS.append((x, y, _rr.uniform(0, 6.28)))

def dots_at(t, g, gather=0.0, n=26, scatter=None):
    """dot positions: slow Brownian drift; gather 0..1 pulls them to the middle of the gap (low-pressure point)"""
    out = []
    gc = gap_c(g)
    film = REST_FILM + g
    for i, (x0, y0, ph) in enumerate(GAS_DOTS[:n]):
        x = x0 + 2.2 * math.sin(t * 0.9 + ph) + 1.2 * math.sin(t * 2.1 + 2 * ph)
        y = y0 + (g * 0.5 if y0 > 247 else 0) + 2.0 * math.cos(t * 0.8 + ph)
        k = ease(gather * 1.25 - (i % 5) * 0.06)
        tx = 118 + ((i * 7) % 23 - 11) * 1.1
        ty = gc + ((i * 5) % 7 - 3) * min(0.6, film * 0.09)
        out.append((lerp(x, tx, k), lerp(y, ty, k)))
    return out

# ============================== cut-view scenes ==============================
CUT_Z, CUT_C = 1.3, (143.0, 250.0)

def cut_frame(v, st, labels_off=False):
    a, G_, inside = cut_section(v, st)
    g, t = st['g'], st['t']
    cut_dots(a, v, st.get('dots', []), g, st.get('dot_a', 1.0))
    pm = cut_pocket(a, v, G_, g, *st.get('pocket', (0.0, 0.0)), t)
    if st.get('rings'): rings_draw(a, st['rings'], th=1.0, flat=0.62)
    im = Image.fromarray(a)
    cut_cells(im, v, st, inside)
    lig_ghost(im, v, g, st.get('lig', 0.0))
    return im, G_

def st_cut(t, **kw):
    s = dict(t=t, g=0.0, ten=0.0, lig=0.0, caps_hi=0.0, dots=[], pocket=(0.0, 0.0), rings=None, dot_a=1.0)
    s.update(kw); return s

T_XD0, T_XD1 = 7.0, 7.35                         # hand x-ray -> cutaway dither dissolve
def hand_cam(t):
    if t < 6.6: u = ease((t - 4.3) / 2.3); return 1.35 + 0.08 * u, (146.0 + 4 * u, 236.0 + 3 * u)
    u = eio((t - 6.6) / 0.45)
    z = math.exp(lerp(math.log(1.43), math.log(3.6), u))
    return z, (lerp(150.0, H_MCP2[0], u), lerp(239.0, H_MCP2[1], u))

def cut_cam_hand(t):
    u = eio((t - T_XD0) / 0.9)
    return lerp(2.4, CUT_Z, u), (lerp(118.0, CUT_C[0], u), lerp(250.0, CUT_C[1], u))

def sc_hand(lt):
    t = 5.0 + lt
    if t < T_XD1:
        z, c = hand_cam(t); v = View(z, c)
        im = hand_xray(v, t, pulse=ease((t - 5.4) / 0.4) * (1 - ease((t - 6.9) / 0.3)))
        im = compose(fade_top(im), bd_body(t), grid=False)
        if t < T_XD0: return im, v, "xray"
        z2, c2 = cut_cam_hand(t); v2 = View(z2, c2)
        im2, _ = cut_frame(v2, st_cut(t, dots=dots_at(t, 0.0)))
        im2 = compose(fade_top(im2), SB.bd_tis(t), grid=False)
        u = ease((t - T_XD0) / (T_XD1 - T_XD0))
        m = SG.BAYER4[(YY // 2) % 4, (XX // 2) % 4] < u
        a = np.array(im); a[m] = np.array(im2)[m]
        return Image.fromarray(a), v2, "cut"
    z2, c2 = cut_cam_hand(t); v2 = View(z2, c2)
    im2, _ = cut_frame(v2, st_cut(t, dots=dots_at(t, 0.0)))
    return compose(fade_top(im2), SB.bd_tis(t), grid=False), v2, "cut"

def sc_capsule(lt):
    t = 9.0 + lt
    v = View(CUT_Z + 0.08 * ease(lt / 4.0), (CUT_C[0] - 4 * ease(lt / 4.0), CUT_C[1]))
    hi = max(0.0, math.sin(math.pi * min(1.0, max(0.0, (t - 9.4) / 1.6))))
    st = st_cut(t, lig=ease((t - 9.7) / 0.8) * (1 - ease((t - 12.4) / 0.5) * 0.5), caps_hi=hi, dots=dots_at(t, 0.0))
    im, _ = cut_frame(v, st)
    fg_particles(im, t, hx('#e0c890'), xs=(0, 30), ys=(300, 470))
    return compose(fade_top(im), SB.bd_tis(t), grid=False), v

def pull_g(t):
    if t < 13.4: return 0.0
    g = 3.0 * eio(min(1.0, (t - 13.4) / 3.6))
    if t > 16.0: g += 0.35 * math.sin(t * 47) * ease((t - 16.0) / 0.6)        # faint tremble at the end
    return g

def pull_cam(t):
    u = eio((t - 13.0) / 4.5)
    return View(lerp(1.38, 1.75, u), (lerp(139.0, 122.0, u), lerp(250.0, 252.0, u)))

def sc_pull(lt):
    t = 13.0 + lt
    v = pull_cam(t); g = pull_g(t)
    st = st_cut(t, g=g, ten=ease((t - 13.4) / 3.4), lig=0.5 * (1 - ease(lt / 0.6)),
                dots=dots_at(t, g, gather=ease((t - 14.0) / 3.2)))
    im, _ = cut_frame(v, st)
    fg_particles(im, t, hx('#d8eef8'), xs=(0, 30), ys=(300, 470))
    return compose(fade_top(im), SB.bd_tis(t), grid=False), v

G_OPEN = 8.5                                     # after the pop: film 10 = 1.5 + 8.5 (about 2x the pre-crack film, F7)
DEB_V = (1.75, (122.0, 254.0))
def debate_rings(t, v, t0=23.7, t1=28.0, per=0.9, g=G_OPEN):
    X, Y = v.T((118.0, gap_c(g)))
    out = []
    for k in range(int((t1 - t0) / per) + 1):
        tk = t0 + k * per
        u = (t - tk) / 1.3
        if 0 <= u < 1:
            for j in range(2):
                uj = u - 0.14 * j
                if uj > 0: out.append(((X, Y), 6 + 120 * ease(uj) * 0.7 + 50 * uj, (0.85 - 0.75 * uj) * (1 - 0.3 * j)))
    return out

def sc_debate(lt):
    t = 23.5 + lt
    v = View(*DEB_V)
    st = st_cut(t, g=G_OPEN, ten=1.0, pocket=(1.0, 0.86), rings=debate_rings(t, v),
                dots=[p for p in dots_at(t, G_OPEN, gather=0.0)][:6], dot_a=0.6)
    im, _ = cut_frame(v, st)
    debate_icons(im, t)
    fg_particles(im, t, hx('#d8eef8'), xs=(0, 30), ys=(300, 470))
    return compose(fade_top(im), SB.bd_tis(t), grid=False), v

def debate_icons(im, t):
    """two soft symbols, no claims: 'forms' (dotted circle growing) vs 'partly collapses' (dotted circle shrinking)"""
    if t < 24.4: return
    a_in = ease((t - 24.4) / 0.4)
    d = ImageDraw.Draw(im)
    for k, (cx, cy) in enumerate(((64, 372), (150, 372))):
        if t < 24.4 + 0.5 * k: continue
        al = a_in * ease((t - 24.4 - 0.5 * k) / 0.4)
        R = 20
        d.ellipse([cx - R - 2, cy - R - 2, cx + R + 2, cy + R + 2], fill=P['ink'])
        d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=mix(P['ink'], hx('#1a2230'), al), outline=mix(P['ink'], hx('#4a5a70'), al))
        ph = ((t - 24.4 - 0.5 * k) % 2.0) / 2.0
        r = (3 + 11 * ease(ph * 1.4)) if k == 0 else (14 - 7 * ease(ph * 1.4))
        for j in range(16):                                                    # dotted outline
            ang = j * math.pi / 8 + t * 0.6
            x, y = cx + math.cos(ang) * r, cy + math.sin(ang) * r
            d.rectangle([x - 0.5, y - 0.5, x + 0.5, y + 0.5], fill=mix(P['ink'], K['rim'], al))
        if k == 0:                                                             # growing: small arrows outward
            for sg in (-1, 1):
                x = cx + sg * (r + 4)
                d.line([(x, cy), (x + sg * 3, cy)], fill=mix(P['ink'], K['ring'], al))
        else:                                                                  # partial collapse: faint original size
            for j in range(16):
                ang = j * math.pi / 8
                x, y = cx + math.cos(ang) * 14, cy + math.sin(ang) * 14
                if j % 2 == 0: d.point((x, y), mix(P['ink'], hx('#5a6a80'), al))
    al = ease((t - 25.0) / 0.4)
    if al > 0:                                                                 # '?' between the two symbols
        f = ImageFont.truetype(SILK, 16)
        d.text((102, 362), "?", font=f, fill=mix(P['ink'], YEL, al), stroke_width=1, stroke_fill=P['ink'])

def wait_g(t): return G_OPEN * (1 - eio((t - 28.4) / 3.0))
def wait_pocket(t):
    u = ease((t - 28.6) / 1.9)
    return (1 - u) * 1.0, (1 - u) * 0.86

def wait_scatter(t, v, g):
    """the pocket's haze breaks into faint dots that drift out into the fluid and fade (schematic, hedged)"""
    out = []
    if t < 29.3: return out
    gc = gap_c(g)
    for k in range(14):
        u = (t - 29.3 - (k % 4) * 0.12) / 2.6
        if u <= 0: continue
        ang = k * 2.399
        rx = 4 + 34 * ease(min(1.0, u)) * (0.5 + 0.5 * ((k * 7) % 5) / 4)
        x = 118 + math.cos(ang) * rx; y = gc + math.sin(ang) * min(rx * 0.25, 1.5 + g * 0.4)
        out.append((x, y, max(0.0, 1 - ease((u - 0.55) / 0.45))))
    return out

def sc_wait(lt):
    t = 28.0 + lt
    u = eio((t - 28.4) / 3.6)
    v = View(lerp(DEB_V[0], 1.45, u), (lerp(DEB_V[1][0], 130.0, u), lerp(DEB_V[1][1], 251.0, u)))
    g = wait_g(t)
    dots = [p for p in dots_at(t, g, gather=0.0)][:6] + wait_scatter(t, v, g)
    st = st_cut(t, g=g, ten=1 - ease((t - 28.4) / 3.0), pocket=wait_pocket(t), dots=dots, dot_a=0.8)
    im, _ = cut_frame(v, st)
    return compose(fade_top(im), SB.bd_tis(t), grid=False), v

# ============================== DEEPEST: cartilage close-up (beats 5 + 8, canvas coords) ==============================
DEPTH = 320
def make_stack(seed, sup, midz, deep):
    """layer texture in (depth from the joint surface, x): superficial / middle / deep cartilage with chondrocytes in
    lacunae, tidemark, calcified cartilage, subchondral plate (osteocytes, canals), cancellous bone + marrow fat"""
    rr = random.Random(seed)
    Dd, Xd = np.mgrid[0:DEPTH, 0:LW].astype(float)
    a = np.zeros((DEPTH, LW, 3), np.uint8)
    e1, e2, e3 = sup, sup + midz, sup + midz + deep
    tide = e3 + 1.3 * np.sin(Xd / 7 + seed) + 0.8 * np.sin(Xd / 2.7 + 2 * seed)
    calc = tide + 10 + 1.5 * np.sin(Xd / 11 + seed)
    plate = calc + 12 + 2.0 * np.sin(Xd / 17 + seed)
    bay = SG.BAYER4[Dd.astype(int) % 4, Xd.astype(int) % 4]
    # cartilage matrix (pale blue-white, slightly deeper tone with depth), zone seams dithered
    zc = [hx('#e4f2f8'), hx('#d0e4ee'), hx('#bed6e2')]
    z1 = np.where(Dd + (bay - 0.5) * 3 < e1, 0, np.where(Dd + (bay - 0.5) * 3 < e2, 1, 2))
    a[:] = np.array(zc, np.uint8)[z1]
    cart = Dd < tide
    sh = cart & (Dd < e1) & (np.abs((Dd % 3.0) - 1.5) < 0.4) & (bay < 0.5)
    a[sh] = mix(zc[0], hx('#a8c4d4'), 0.35)                                     # superficial fibres: parallel
    arc = cart & (Dd >= e1) & (Dd < e2) & (np.abs(np.sin(Xd / 8.5 + Dd / 5.5)) < 0.05)
    a[arc] = mix(zc[1], hx('#98b4c6'), 0.5)                                     # middle zone: oblique arcades
    vert = cart & (Dd >= e2) & (np.abs((Xd + 2 * np.sin(Dd / 9)) % 6.0 - 3) < 0.35) & (bay < 0.6)
    a[vert] = mix(zc[2], hx('#90aabc'), 0.45)                                   # deep zone: radial fibres
    a[Dd < 1.6] = K['cartL']; a[(Dd >= 1.6) & (Dd < 2.6)] = hx('#f6fcff')       # glossy gliding surface
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    def cell(x, y, rx, ry, body=K['cellB']):
        d.ellipse([x - rx - 1.2, y - ry - 1.2, x + rx + 1.2, y + ry + 1.2], fill=K['lac'])
        d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=body, outline=mix(body, K['cellN'], 0.45))
        d.ellipse([x - min(rx, 1.4) * 0.8, y - min(ry, 1.4) * 0.8, x + min(rx, 1.4) * 0.8, y + min(ry, 1.4) * 0.8], fill=K['cellN'])
    for row in (4.5, 9.5, 14.0):                                                # superficial: small flat cells
        if row > e1 - 2: continue
        x = rr.uniform(0, 8)
        while x < LW + 6:
            cell(x, row + rr.uniform(-0.6, 0.6), 3.0, 1.1, mix(K['cellB'], hx('#c8b8d8'), 0.3)); x += rr.uniform(10, 15)
    pts = []
    for _ in range(900):                                                        # middle: round cells, scattered
        x, y = rr.uniform(0, LW), rr.uniform(e1 + 3.5, e2 - 3)
        if all((x - px) ** 2 + (y - py) ** 2 > 13 ** 2 for px, py in pts): pts.append((x, y))
    for x, y in pts: cell(x, y, 2.3, 2.3)
    x = rr.uniform(2, 8)
    while x < LW + 6:                                                           # deep: ovals stacked in columns
        n = rr.choice((2, 3, 3, 4)); y0 = e2 + 5 + rr.uniform(0, 4)
        for k in range(n):
            y = y0 + k * 7.6
            if y > e3 - 4: break
            cell(x + rr.uniform(-0.5, 0.5), y, 2.4, 3.2, mix(K['cellB'], hx('#9a7cb4'), 0.3))
        x += rr.uniform(11, 16)
    a = np.array(im)
    # tidemark, calcified cartilage, subchondral plate, cancellous bone
    tm = (Dd >= tide) & (Dd < tide + 1.8)
    calm = (Dd >= tide + 1.8) & (Dd < calc)
    a[calm] = hx('#c8bca4'); a[calm & (bay < 0.2)] = hx('#b4a68c')
    a[calm & (hsh(np.floor(Xd / 1.5), np.floor(Dd / 1.5), seed) > 0.93)] = hx('#9a8a70')   # mineral granules
    pl = (Dd >= calc) & (Dd < plate)
    a[(Dd >= calc - 0.8) & (Dd < calc + 0.6)] = hx('#a8946e')                    # cement line
    shade_v = 0.6 + 0.2 * np.sin(Xd / 13 + Dd / 7)
    idx = np.clip(np.floor(shade_v * 4 + bay - 0.5), 0, 3).astype(int)
    a[pl] = np.array(BONE_R[1:5], np.uint8)[idx[pl]]
    a[pl & (np.abs(((Dd - calc) % 3.2) - 1.6) < 0.35) & (bay < 0.5)] = hx('#d4c49c')   # lamellae
    canc = Dd >= plate
    d1, gp, cid = vor(Xd, Dd * 1.15, 15.0, seed)
    strut = canc & (gp < 0.18 + 0.1 * (Dd < plate + 25))
    md1, mgp, mcid = vor(Xd, Dd, 4.4, seed + 7)
    mar = canc & ~strut
    vm = 0.45 + 0.35 * mcid - 0.6 * np.clip(md1 - 0.55, 0, 1)
    idx = np.clip(np.floor(vm * 4 + bay - 0.5), 0, 3).astype(int)
    a[mar] = np.array(ramp('#000000', '#c8a858', '#dcbe70', '#eacd88', '#f4dea4')[1:5], np.uint8)[idx[mar]]
    a[mar & (mgp < 0.07)] = hx('#a88848')                                        # fat-cell membranes
    a[mar & (md1 < 0.1) & (mcid > 0.7)] = hx('#7a5a30')                         # flattened nuclei
    sv = 0.62 + 0.3 * np.cos(gp * 9)
    idx = np.clip(np.floor(sv * 4 + bay - 0.5), 0, 3).astype(int)
    a[strut] = np.array(BONE_R[1:5], np.uint8)[idx[strut]]
    a[strut & ~erode(strut)] = BONE_R[1]
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for k in range(int(LW / 24)):                                               # osteons (canal + ring) in the plate
        x = 10 + k * 24 + rr.uniform(-5, 5); y = float(np.interp(x, np.arange(LW), (calc[0] + plate[0]) / 2)) + rr.uniform(-1.5, 1.5)
        d.ellipse([x - 4, y - 3.2, x + 4, y + 3.2], outline=hx('#c8b48a')); d.ellipse([x - 1.6, y - 1.3, x + 1.6, y + 1.3], fill=hx('#8a7454'))
    for _ in range(int(LW * 0.6)):                                              # osteocyte lacunae
        x = rr.uniform(0, LW); y0 = float(calc[0][int(min(LW - 1, x))]); y1 = float(plate[0][int(min(LW - 1, x))])
        y = rr.uniform(y0 + 2, max(y0 + 2.5, y1 - 1)); d.ellipse([x - 1.6, y - 0.7, x + 1.6, y + 0.7], fill=hx('#8a7a5c'))
    a = np.array(im)
    a[tm] = K['tide']; a[tm & (bay < 0.3)] = hx('#6a5a40')
    a[(Dd > plate + 90)] = (a[(Dd > plate + 90)] * 0.86).astype(np.uint8)
    return a

TOP_TEX = make_stack(3, 20, 34, 44)
BOT_TEX = make_stack(8, 16, 28, 36)
XS = np.arange(LW, dtype=float)
COL_L, COL_R = 38.0, 236.0

def make_cols():
    """left = dorsal capsule wall (extensor fibres | fibrous capsule | subsynovium: fat, vessels, nerve | lining);
    right = palmar: lining | volar plate | sheath + flexor tendon fibres"""
    a = np.zeros((LH, LW, 3), np.uint8)
    X, Y = XX.astype(float), YY.astype(float)
    bay = BAYF
    L = X < COL_L
    ten = L & (X < 9)
    a[ten] = np.array(TEN_R[1:5], np.uint8)[np.clip(np.floor((0.55 + 0.25 * np.sin(X * 1.3)) * 4 + bay - 0.5), 0, 3).astype(int)[ten]]
    a[ten & (np.abs(((X + 0.6 * np.sin(Y * 0.5)) % 2.0) - 1.0) < 0.25)] = TEN_R[1]
    fib = L & (X >= 9) & (X < 17)
    a[fib] = np.array(CAPS_R[1:5], np.uint8)[np.clip(np.floor((0.5 + 0.2 * np.sin(Y * 0.4)) * 4 + bay - 0.5), 0, 3).astype(int)[fib]]
    a[fib & (np.abs(((X + 0.9 * np.sin(Y * 0.6)) % 1.8) - 0.9) < 0.22)] = CAPS_R[1]
    a[L & (X >= 9) & (X < 10)] = K['fibro']
    sub = L & (X >= 17) & (X < COL_L - 3)
    vv = 0.55 + 0.25 * np.sin(X * 0.8 + 2 * np.sin(Y * 0.15)) * np.sin(Y * 0.4)
    a[sub] = np.array(ramp('#000000', '#a86a6a', '#c08080', '#d09490', '#e0aaa4')[1:5], np.uint8)[np.clip(np.floor(vv * 4 + bay - 0.5), 0, 3).astype(int)[sub]]
    d1, gp, cid = vor(X, Y, 3.4, 9.0)
    fc = sub & (cid > 0.62) & (d1 < 0.62)
    a[fc] = hx('#e8d49a'); a[fc & (d1 > 0.5)] = hx('#b89a58')                   # fat cells
    lin = L & (X >= COL_L - 3)
    a[lin] = K['lining']; a[lin & (X >= COL_L - 1)] = hx('#e09060')
    a[lin & (hsh(np.floor(X), np.floor(Y / 2.5), 1.0) > 0.6) & (X < COL_L - 1)] = hx('#6a2a3a')   # synoviocyte nuclei
    a[L & (np.abs(X - 33.0) < 0.9) & (np.abs(np.sin(Y * 0.5)) < 0.6)] = K['nerve']                # small nerve
    for x0, hw, c_w, c_l in ((21.5, 3.0, hx('#3a0a12'), hx('#5a1622')), (28.5, 2.0, hx('#5a1018'), hx('#b02a38'))):
        vm = L & (np.abs(X - x0) < hw + 0.8); a[vm] = c_w; a[L & (np.abs(X - x0) < hw)] = c_l
    R = X >= COL_R
    lin = R & (X < COL_R + 2.5)
    a[lin] = K['lining']; a[lin & (X < COL_R + 1)] = hx('#e09060')
    a[lin & (hsh(np.floor(X), np.floor(Y / 2.5), 2.0) > 0.6) & (X >= COL_R + 1)] = hx('#6a2a3a')
    vp = R & (X >= COL_R + 2.5) & (X < 258)
    a[vp] = np.array(VOL_R[1:5], np.uint8)[np.clip(np.floor((0.62 + 0.2 * np.sin(Y * 0.12)) * 4 + bay - 0.5), 0, 3).astype(int)[vp]]
    a[vp & (np.abs(np.sin(X * 1.6 + Y * 0.8)) < 0.12)] = VOL_R[1]
    a[vp & (np.abs(np.sin(X * 1.6 - Y * 0.8)) < 0.1)] = VOL_R[1]
    a[vp & (hsh(np.floor(X / 2), np.floor(Y / 4), 3.0) > 0.9)] = hx('#8a7a5c')                     # fibrocartilage cells
    a[R & (X >= 258) & (X < 260)] = hx('#d8b0b0')
    vm = R & (np.abs(X - 259.0) < 1.6); a[vm] = hx('#5a1018'); a[R & (np.abs(X - 259.0) < 0.9)] = hx('#b02a38')
    ft = R & (X >= 260.5)
    a[ft] = np.array(TEN_R[1:5], np.uint8)[np.clip(np.floor((0.6 + 0.2 * np.sin(X)) * 4 + bay - 0.5), 0, 3).astype(int)[ft]]
    a[ft & (np.abs(((X + 0.6 * np.sin(Y * 0.5)) % 2.2) - 1.1) < 0.25)] = TEN_R[1]
    return a, L | R
COLS, COLS_M = make_cols()

def closeup_h(t, name):
    """gap height at the centre (canvas px): thin film, holds under strain, snaps open at T_SNAP"""
    if name == "truth": return 4.0
    if t < T_SNAP: return 4.0 + 2.0 * ease((t - 17.6) / 1.8)
    u = (t - T_SNAP) / 0.1
    if u < 1: return lerp(6.0, 44.0, ease(u))
    return 40.0 + 4.0 * math.exp(-(t - T_SNAP - 0.1) * 5) * math.cos((t - T_SNAP - 0.1) * 22)

def closeup_shake(t, name):
    if name != "pop": return 0
    if 18.6 <= t < T_SNAP: return 1 if int(t * 30) % 2 else 0
    if T_SNAP <= t < T_SNAP + 0.3: return [2, -2, 1, -1, 1, 0, 0, 0, 0][min(8, int((t - T_SNAP) * 30))]
    return 0

def closeup(t, name):
    h = closeup_h(t, name); sh = closeup_shake(t, name)
    dxs = XS - 135
    yt = 250 - h / 2 - 0.0016 * dxs ** 2
    yb = 250 + h / 2 - 0.0013 * dxs ** 2
    Y = YY.astype(float)
    dT = yt[None, :] - Y; dB = Y - yb[None, :]
    a = np.empty((LH, LW, 3), np.uint8)
    top = dT > 0; bot = dB > 0
    it = np.clip(dT, 0, DEPTH - 1).astype(int); ib = np.clip(dB, 0, DEPTH - 1).astype(int)
    a[top] = TOP_TEX[it[top], XX[top]]
    a[bot] = BOT_TEX[ib[bot], XX[bot]]
    gap = ~top & ~bot
    # cartilage margins round off toward the capsule walls -> recesses of fluid at both ends
    dd = np.where(top, dT, np.where(bot, dB, 0.0))
    mL = COL_L + 13 * np.clip(1 - dd / 28, 0, 1) ** 2
    mR = COL_R - 13 * np.clip(1 - dd / 28, 0, 1) ** 2
    rec = (XX < mL) | (XX >= mR)
    fluid = gap | rec
    a[fluid] = mix(K['fluidD'], K['fluid'], 0.66)
    a[fluid & (BAYF < 0.25)] = mix(K['fluidD'], K['fluid'], 0.76)
    rip = np.abs(np.sin(YY * 0.55 + 0.8 * np.sin(XX * 0.09 + t * 1.4))) < 0.06
    a[fluid & rip & (BAYF < 0.6)] = mix(K['fluid'], (255, 255, 255), 0.35)
    edge = (top | bot) & ~rec & (dd < 1.0)
    a[fluid & (np.roll(edge, 1, 0) | np.roll(edge, -1, 0))] = mix(K['fluid'], (255, 255, 255), 0.25)   # meniscus glint
    # capsule columns (full height) + synovial folds poking into the gap ends
    a[COLS_M] = COLS[COLS_M]
    for cx, ln in ((COL_L, 9.0), (COL_R, -13.0)):
        fx = (XX - cx) / ln
        fm = (fx > 0) & (fx < 1) & (np.abs(Y - 250 + 1.5 * fx) < (2.0 + 0.04 * h) * np.sqrt(np.clip(1 - fx, 0, 1)))
        a[fm] = hx('#e8a890'); a[fm & ~erode(fm)] = K['lining']
    if sh: a = np.roll(a, sh, axis=1)
    return a, h, yt, yb, gap, fluid

def closeup_pocket(a, t, h):
    """lens-shaped gas pocket (dark core like the MRI void, pale haze, bright rim) + merging satellite bubbles"""
    if t < T_SNAP: return None
    u = ease((t - T_SNAP) / 0.12)
    wob = 1 + 0.035 * math.sin((t - T_SNAP) * 11)
    hw = 72 * u * wob; hh = max(1.0, (h / 2 - 2.5) * u) / wob
    dx = XX - 135.0
    q = np.clip(1 - (dx / max(hw, 1)) ** 2, 0, 1) ** 0.7
    m = (np.abs(dx) < hw) & (np.abs(YY - 250.0) < hh * q)
    gas_fill(a, m, (YY - 250.0) / max(hh, 1))
    a[m & (np.abs(XX - (135 - hw * 0.3)) < hw * 0.18) & (np.abs(YY - (250 - hh * 0.55)) < 0.8)] = (255, 255, 255)
    fl = 1 - (t - T_SNAP) / 0.1                                              # 2-3 frame white-hot pulse at the pocket
    if fl > 0:
        a[m] = (a[m] * (1 - fl) + 255 * fl).astype(np.uint8)
        bl = (np.hypot((XX - 135) / (hw + 18), (YY - 250) / (hh + 14)) < 1) & ~m & (BAYF < 0.7 * fl)
        a[bl] = (255, 255, 255)
    for k, (side, r0) in enumerate(((-1, 3.2), (1, 2.6), (-1, 2.0), (1, 3.0))):  # satellites drift in and merge
        s = (t - T_SNAP - 0.05 * k) / 0.8
        if s < 0 or s > 1: continue
        x = 135 + side * (hw + 14 - 14 * ease(s)) ; y = 250 + (k - 1.5) * 2.2 * (1 - s)
        bm = np.hypot(XX - x, YY - y) < r0 * (1 - 0.6 * ease(s))
        a[bm] = GAS_F; a[bm & ~erode(bm)] = (255, 255, 255)
    return m

def pop_fx(a, t):
    """snap: local white flash, flattened sideways rings, fluid ripples"""
    if t < T_SNAP: return
    u = t - T_SNAP
    if u < 0.25:
        k = (1 - u / 0.25) ** 1.5
        gl = np.exp(-(((XX - 135) / 120.0) ** 2 + ((YY - 250) / 70.0) ** 2))
        a[:] = (a * (1 - 0.8 * k * gl[:, :, None]) + 255 * 0.8 * k * gl[:, :, None]).astype(np.uint8)
    rings = []
    for j in range(3):
        s = (u - 0.1 * j) / 1.1
        if 0 <= s < 1: rings.append(((135, 250), 20 + 190 * ease(s), (0.95 - 0.85 * s)))
    if u > 2.4:                                                               # echo rings while the pocket holds
        s = ((u - 2.4) % 1.6) / 1.6
        rings.append(((135, 250), 30 + 150 * ease(s), 0.35 * (1 - s)))
    rings_draw(a, rings, th=1.2, flat=0.42)

def closeup_dots(a, t, h, name):
    """dissolved gas specks in the film/recesses; before the snap they crowd at the centre, then vanish into the pocket"""
    rr = random.Random(5)
    for k in range(30):
        bx = rr.uniform(10, 260); ph = rr.uniform(0, 6.28)
        if name == "pop":
            gk = ease((t - 17.8) / 1.6)
            x = lerp(bx, 135 + (bx - 135) * 0.25, gk) + 3 * math.sin(t * 1.3 + ph)
            if t >= T_SNAP and abs(x - 135) < 80: continue
            if t >= T_SNAP: x = x + (x - 135) * 0.3 * ease((t - T_SNAP) / 0.5)
        else:
            x = bx + 4 * math.sin(t * 0.7 + ph)
        dx = x - 135
        if x < COL_L + 2 or x > COL_R - 2: continue
        y = 250 - 0.00145 * dx ** 2 + (math.sin(t * 1.1 + ph) * 0.3) * h * 0.5
        X, Y = int(x), int(round(y))
        if 0 < Y < LH - 2:
            a[Y:Y + 2, X:X + 2] = K['dot']; a[Y + 2, X + 1] = K['dotD']

def cu_cells(im, t):
    """red cells in the capsule-wall vessels: vein (up, dark red), artery (down, bright red), sheath capillary"""
    d = ImageDraw.Draw(im)
    for k in range(22):
        y = (k * 23 - t * 26) % (LH + 20) - 10
        vcell(d, 21.5 + 0.6 * math.sin(k + t * 2), y, 2.4, mix(hx('#5a1420'), hx('#a02838'), 0.35 + 0.3 * math.sin(k)))
        y2 = (k * 24 + t * 44) % (LH + 20) - 10
        vcell(d, 28.5, y2, 1.7, cell_col(0.75 + 0.25 * math.sin(k * 1.3)))
        y3 = (k * 25 + t * 30 + 7) % (LH + 20) - 10
        d.rectangle([258.5, y3, 259.5, y3 + 1], fill=cell_col(0.8))

def sc_closeup(lt, name):
    t = START[name] + lt
    a, h, yt, yb, gap, fluid = closeup(t, name)
    if name == "pop": closeup_dots(a, t, h, name)
    elif name == "truth": closeup_dots(a, t, h, name)
    pm = closeup_pocket(a, t, h) if name == "pop" else None
    if name == "pop": pop_fx(a, t)
    if name == "truth":                                                     # glint sweeping along both smooth surfaces
        for t0, ys, sg in ((33.2, yt, -1), (35.2, yb, 1)):
            u = (t - t0) / 1.6
            if 0 <= u < 1:
                gx = 30 + 210 * ease(u)
                m = (np.abs(XX - gx) < 12) & (np.abs(YY - (ys[None, :] + sg * 1.5)) < 1.6)
                k = np.clip(1 - np.abs(XX - gx) / 12, 0, 1)[m] * 0.75
                a[m] = (a[m] * (1 - k[:, None]) + 255 * k[:, None]).astype(np.uint8)
        a = (a.astype(float) * 0.94 + np.array(hx('#ffe8c8')) * 0.06).astype(np.uint8)   # calm warm light
    im = Image.fromarray(a)
    cu_cells(im, t)
    a = np.array(im)
    dimm(a, YY >= 448, 0.75)
    a = (a * np.clip(0.5 + YY / 180.0, 0.5, 1.0)[:, :, None]).astype(np.uint8)          # top rows darker under the caption
    im = Image.fromarray(a)
    fg_particles(im, t, hx('#e8d8a8'), xs=(0, 26), ys=(300, 470))
    return im, None

# ============================== BEAT 1: hook (avatar, finger pull, pop, scan, dive) ==============================
HOOK_Z, HOOK_C = 1.0, (135.0, 230.0)
PUSH_Z, PUSH_C = 1.5, (135.0, 196.0)   # v2: closer so the drawn hands read
S0, S1 = 166.0, 372.0                      # scan line world y: under the chin .. below the hands
LAG_R, LAG_N, LAG_G, LAG_B = 6.0, 14.0, 22.0, 9.0
T_SC0, T_SC1, T_DV0, T_FLASH = 3.0, 4.0, 4.0, 4.3
T_POP = 1.15
DIVE_TO, DIVE_Z = (206.0, 327.0), 5.5
HANG_L, HANG_R = ((66, 258), (64, 318)), ((204, 258), (206, 318))
GRIP_L, GRIP_R = ((68, 252), (134, 226)), ((202, 252), (152, 226))
PULL_L = ((67, 253), (132, 227))   # v2: shorter pull so the held index finger isn't stretched
ARM_L_KEYS = [(0.40,) + HANG_L, (0.80,) + GRIP_L, (1.00,) + GRIP_L, (T_POP,) + PULL_L, (2.00,) + PULL_L, (2.85,) + HANG_L]
ARM_R_KEYS = [(0.40,) + HANG_R, (0.78,) + GRIP_R, (2.00,) + GRIP_R, (2.90,) + HANG_R]
T_GAG = 42.0
GAG_Z, GAG_CY = 1.45, 204.0
GAG_L_KEYS = [(41.45,) + HANG_L, (41.85,) + GRIP_L, (T_GAG,) + GRIP_L, (42.2,) + PULL_L, (42.9,) + PULL_L, (43.5,) + HANG_L]
GAG_R_KEYS = [(41.45,) + HANG_R, (41.83,) + GRIP_R, (42.9,) + GRIP_R, (43.55,) + HANG_R]

def crack_arms(t, kR, kL, tremble=(0.0, 0.0), shrug=0.0):
    out = []
    for side, keys in (("R", kR), ("L", kL)):                        # VL (person's right) gripping hand painted last = in front
        k = _keys(keys, t)
        if k:
            (ex, ey), (hx_, hy_) = k
            if side == "L" and tremble[0] <= t < tremble[1]: hx_ += 1 if int(t * 30) % 2 else -1
            out.append((side, ex, ey - shrug, hx_, hy_, 1))
    return tuple(out) or None

def cam_hook(t):
    if t < 0.2 or t >= 2.85: return HOOK_Z, HOOK_C
    u = eio((t - 0.2) / 0.6) if t < 2.1 else 1 - eio((t - 2.1) / 0.75)
    return lerp(HOOK_Z, PUSH_Z, u), (135.0, lerp(HOOK_C[1], PUSH_C[1], u))

def grip_overlay(im, v, arms, pop=0.0):
    """hook / gag: fingers on the posed hand blobs -- the VR (person's left) fingers held inside the VL hand's grip"""
    if not arms or len(arms) < 2: return
    R = next(a_ for a_ in arms if a_[0] == "R"); L = next(a_ for a_ in arms if a_[0] == "L")
    rx, ry = int(round(R[3])), int(round(R[4])); lx, ly = int(round(L[3])), int(round(L[4]))
    if ry > 236 or ly > 236 or rx - lx > 26: return
    T, z = v.T, v.z
    sk = AV.VARIANTS["A"]['skin']
    pre = np.array(im)
    d = ImageDraw.Draw(im)
    x0, x1 = lx + 2, rx - 5.0                     # VR fingers: from under the grip to the VR palm edge
    y0, y1 = ry - 4.0, ry + 2.5
    d.rectangle([T((x0, y0)), T((x1, y1))], fill=sk[2], outline=sk[0])
    for k in (1.6, 3.2, 4.8):
        d.line([T((x0 + 0.5, y0 + k)), T((x1 - 0.8, y0 + k))], fill=sk[1])
    d.line([T((x0 + 0.5, y0 + 0.6)), T((x1 - 0.8, y0 + 0.6))], fill=sk[3])
    a = np.array(im)
    lh = v.ell(lx, ly, 6.6, 7.1)                  # the gripping VL hand stays on top
    a[lh] = pre[lh]
    im.paste(Image.fromarray(a)); d = ImageDraw.Draw(im)
    for k in (-3, -1, 1, 3):                      # VL grip: finger gaps wrapping over the held fingers
        d.line([T((lx + 0.5, ly + k)), T((lx + 5.2, ly + k))], fill=sk[1])
    d.line([T((lx - 3, ly - 5.5)), T((lx + 3.5, ly - 5.5))], fill=sk[3], width=max(1, int(round(1.6 * z))))   # thumb on top
    d.line([T((lx - 3, ly - 4.4)), T((lx + 3.5, ly - 4.4))], fill=sk[1])
    for k in (-1.5, 0.5):                          # VR fingertips poking out on the far side of the grip
        d.rectangle([T((lx - 7.4, ly + k)), T((lx - 6.4, ly + k + 1.2))], fill=sk[2], outline=sk[0])
    for k in range(4):                             # VR knuckle row bumps where the fingers leave the palm
        X, Y = T((rx - 5.6, ry - 3.4 + k * 1.6)); d.point((X, Y), sk[3])
    if pop > 0:                                    # the pop: white star burst at the index-finger knuckle
        X, Y = T((rx - 5.8, ry - 3.0))
        R_ = (7 + 12 * (1 - pop)) * z
        for ang in range(0, 360, 90):
            c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            d.line([(X + c * 2 * z, Y + s_ * 2 * z), (X + c * R_, Y + s_ * R_)], fill=K['star'], width=max(1, int(round(1.4 * z))))
        for ang in (45, 135, 225, 315):
            c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            d.line([(X + c * 2 * z, Y + s_ * 2 * z), (X + c * R_ * 0.55, Y + s_ * R_ * 0.55)], fill=K['star'], width=1)
        d.ellipse([X - 2 * z, Y - 2 * z, X + 2 * z, Y + 2 * z], fill=K['star'])
        rr_ = (4 + 12 * (1 - pop)) * z
        d.ellipse([X - rr_, Y - rr_, X + rr_, Y + rr_], outline=mix(P['bg'], K['ring'], pop))

# ============================== v2: detailed hands (hook + gag), drawn at full output resolution ==============================
# Surface anatomy used (see out/knuckles_v2/hand_notes.md): palm ~ middle-finger length; segments shorten tip-ward (~3:2);
# knuckles (MCP) arc with the middle one furthest out; finger web ~ middle of the first segment; thumb tip ~ halfway along
# the index finger's first segment; nail = distal half of the last segment. Pose: the gripping fist holds only the INDEX
# finger (as in Kawchuk 2015, one finger pulled), so the other fingers and both thumbs stay in view.
LIBP = P
HS = AV.VARIANTS["A"]['skin']                     # 0 outline, 1 shadow, 2 base, 3 light, 4 highlight
TONES = [HS[1], mix(HS[1], HS[2], 0.5), HS[2], mix(HS[2], HS[3], 0.5), HS[3], mix(HS[3], HS[4], 0.5)]
NAIL, NAIL_SH, NAIL_TIP = hx('#f2c4b8'), hx('#d99a8c'), hx('#fff4ea')
HK = 1.3                                          # drawn hand scale (avatar hand blobs are ~13 x 14 world px)
_HJOB = None                                      # set by body_view, drawn by render_scene after the x4 upscale

class HView:
    """world coords for every OUTPUT pixel of a crop box (x0, y0, x1, y1) of the 1080x1920 frame"""
    def __init__(self, z, c, box):
        self.z, self.c, self.box = z, c, box
        x0, y0, x1, y1 = box
        X = (np.arange(x0, x1) + 0.5) / SC; Y = (np.arange(y0, y1) + 0.5) / SC
        self.WX = np.broadcast_to(((X - LW / 2) / z + c[0])[None, :], (y1 - y0, x1 - x0))
        self.WY = np.broadcast_to(((Y - LH / 2) / z + c[1])[:, None], (y1 - y0, x1 - x0))
        self.ew = max(2, int(round(z * 1.6)))      # outline thickness in output px
    def ell(self, cx, cy, rx, ry): return ((self.WX - cx) / rx) ** 2 + ((self.WY - cy) / ry) ** 2 < 1
    def T(self, q): return ((q[0] - self.c[0]) * self.z + LW / 2) * SC - self.box[0], ((q[1] - self.c[1]) * self.z + LH / 2) * SC - self.box[1]

def _segd(v, p0, p1):
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0; L2 = dx * dx + dy * dy or 1e-9
    u = np.clip(((v.WX - x0) * dx + (v.WY - y0) * dy) / L2, 0, 1)
    return np.hypot(v.WX - (x0 + u * dx), v.WY - (y0 + u * dy)), u

def _cap(v, p0, p1, r): return _segd(v, p0, p1)[0] <= r

def _rbox(v, x0, y0, x1, y1, r):
    dx = np.maximum(np.maximum(x0 + r - v.WX, 0), v.WX - (x1 - r)); dy = np.maximum(np.maximum(y0 + r - v.WY, 0), v.WY - (y1 - r))
    return np.hypot(dx, dy) <= r

def _edge(v, m, n=None):
    e = m
    for _ in range(n or v.ew): e = erode(e)
    return m & ~e

class _Paint:
    def __init__(self, a, keep): self.a, self.keep = a, keep
    def __call__(self, m, col):
        m = m & ~self.keep
        if m.any(): self.a[m] = col

def _shade(P, m, lit):
    """smooth banded shading: lit in [-1, 1] -> 6 skin tones"""
    q = np.clip(((lit + 1) / 2 * len(TONES)).astype(int), 0, len(TONES) - 1)
    for i, col in enumerate(TONES): P(m & (q == i), col)

def _seg_shade(v, p0, p1, r, light):
    d, u = _segd(v, p0, p1)
    (x0, y0), (x1, y1) = p0, p1; L = math.hypot(x1 - x0, y1 - y0) or 1e-9
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    if nx * light[0] + ny * light[1] < 0: nx, ny = -nx, -ny
    side = ((v.WX - x0) * nx + (v.WY - y0) * ny) / r          # -1 .. 1 across, + = lit
    return d <= r, u, side, L

def _phal(P, v, p0, p1, r0, r1, light, nail=False, crease_end=True):
    """one finger segment, tapering r0 -> r1, rounded ends, cylinder shading, nail on the distal half"""
    d, u = _segd(v, p0, p1); rr = r0 + (r1 - r0) * u
    m = d <= rr
    if not m.any(): return m
    (x0, y0), (x1, y1) = p0, p1; L = math.hypot(x1 - x0, y1 - y0) or 1e-9
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    if nx * light[0] + ny * light[1] < 0: nx, ny = -nx, -ny
    side = ((v.WX - x0) * nx + (v.WY - y0) * ny) / rr
    _shade(P, m, 0.15 + 0.85 * side - 0.25 * side ** 2)
    if nail:
        nm = m & (u > 0.42) & (np.abs(side) < 0.62)
        P(nm, NAIL); P(nm & (side < -0.25), NAIL_SH); P(nm & (u > 0.86), NAIL_TIP)
        P(_edge(v, nm, 1) & (u < 0.86), NAIL_SH)
    return m

def _finger3(P, v, pts, rs, light, nail=True):
    """3-segment finger from knuckle points pts[0..3], radii rs[0..3]; joint creases + knuckle highlights"""
    U = np.zeros(v.WX.shape, bool)
    for j in range(3):
        U |= _phal(P, v, pts[j], pts[j + 1], rs[j], rs[j + 1], light, nail=(nail and j == 2))
    for j in (1, 2):                                           # joint crease: short dark tick across the knuckle
        (x, y), r = pts[j], rs[j]
        P(v.ell(x, y, r * 0.95, r * 0.95) & ~v.ell(x - light[0] * 0.35 * r, y - light[1] * 0.35 * r, r * 0.95, r * 0.95), TONES[0])
        P(v.ell(x + light[0] * 0.3 * r, y + light[1] * 0.3 * r, r * 0.35, r * 0.3), TONES[5])
    return U

def _knuckle(P, v, x, y, r):
    P(v.ell(x, y, r, r * 0.85), TONES[4]); P(v.ell(x - 0.2 * r, y - 0.25 * r, r * 0.45, r * 0.38), HS[4])

def _chain(p0, steps, k):
    pts = [p0]
    for dx, dy in steps: pts.append((pts[-1][0] + dx * k, pts[-1][1] + dy * k))
    return pts

def held_hand(P, v, rx, ry, idx_tip, fy_idx):
    """person's left hand (viewer's right), back of the hand to the viewer, fingers to the viewer's left; the index finger
       runs straight into the fist (to idx_tip at height fy_idx), the other three hang relaxed and slightly curled"""
    k = HK; L_ = (-0.5, -1.0)
    def W(dx, dy): return (rx + dx * k, ry + dy * k)
    palm = _rbox(v, *W(-4.7, -4.1), *W(5.8, 3.6), 2.3 * k) | v.ell(*W(1.8, 1.5), 4.2 * k, 2.7 * k)
    lit = -((v.WY - ry) / (4.0 * k)) * 0.8 - ((v.WX - rx) / (9 * k)) * 0.2
    _shade(P, palm, lit)
    kn = [W(-4.6, -2.9), W(-5.0, -0.8), W(-4.7, 1.15), W(-4.0, 2.9)]
    for j in range(3):                                          # extensor tendons fanning toward the wrist
        P(_cap(v, (kn[j][0] + 1.5 * k, kn[j][1]), W(5.4, -0.4 + (j - 1) * 0.6), 0.28) & palm, TONES[4])
    U = palm.copy()
    # relaxed fingers (little -> middle), back view: proximal left, middle angled down-left, distal down, nails showing
    fingers = [(kn[3], [(-1.8, 0.6), (-1.0, 1.1), (-0.25, 1.0)], [0.98, 0.92, 0.86, 0.76]),
               (kn[2], [(-2.3, 0.5), (-1.3, 1.3), (-0.35, 1.2)], [1.10, 1.04, 0.96, 0.84]),
               (kn[1], [(-2.5, 0.35), (-1.5, 1.35), (-0.45, 1.25)], [1.14, 1.08, 1.0, 0.88])]
    for p0, steps, rs in fingers:
        U |= _finger3(P, v, _chain(p0, steps, k), [r * k for r in rs], L_)
    # index finger: straight into the fist, slightly tapering (tip hidden inside the grip)
    i0 = kn[0]
    U |= _phal(P, v, (i0[0] + 0.6 * k, i0[1]), (idx_tip, fy_idx), 1.15 * k, 1.02 * k, L_)
    P(v.ell(i0[0] - 3.1 * k, (i0[1] * 0.6 + fy_idx * 0.4), 0.5 * k, 0.9 * k) & U, TONES[1])   # PIP crease on the index
    for p, r in zip(kn, (1.0, 1.05, 0.98, 0.85)): _knuckle(P, v, p[0] + 0.5 * k, p[1] - 0.2 * k, r * k * 0.8)
    th = _chain(W(3.4, -2.8), [(-3.4, -1.3), (-2.6, -0.8)], k)   # thumb along the top, tip ~ index first segment
    U |= _phal(P, v, th[0], th[1], 1.45 * k, 1.25 * k, L_)
    U |= _phal(P, v, th[1], th[2], 1.25 * k, 1.05 * k, L_, nail=True)
    P(_edge(v, U), HS[0])

def grip_fist(P, v, fx, fy, wrist):
    """person's right hand (viewer's left) closed round the held index finger: four curled fingers wrap over the front
       (index nearest the held hand), tucked tips show their nails, thumb across the top, back of the hand to the wrist"""
    k = HK; L_ = (-0.7, -0.7)
    def W(dx, dy): return (fx + dx * k, fy + dy * k)
    back = _cap(v, W(-3.2, 0.2), wrist, 3.2 * k) | _rbox(v, *W(-5.6, -3.4), *W(-1.5, 3.4), 1.8 * k)
    _shade(P, back, -((v.WY - fy) / (4.0 * k)) * 0.7 - 0.25)
    U = back.copy()
    xs = [2.7, 0.9, -0.9, -2.55]; ws = [0.98, 1.0, 0.95, 0.85]; tops = [-3.6, -4.0, -3.8, -3.2]; bots = [3.5, 3.9, 3.6, 2.9]
    for j in (3, 2, 1, 0):                                      # little finger (far) first
        r = ws[j] * k
        top, bot = W(xs[j], tops[j]), W(xs[j] - 0.2, bots[j])
        mid = (top[0] - 0.15 * k, (top[1] + bot[1]) / 2)
        U |= _phal(P, v, top, mid, r * 1.02, r, L_)
        U |= _phal(P, v, mid, bot, r, r * 0.9, L_, nail=True)
        P(v.ell(mid[0], mid[1], r * 0.9, 0.22 * k), TONES[0])            # middle-joint crease
        _knuckle(P, v, top[0] - 0.1 * k, top[1] + 0.4 * k, r * 0.85)    # bent middle knuckle (PIP) on top
    th0, th1, th2 = W(-3.4, -4.3), W(0.9, -4.6), W(4.2, -3.9)
    U |= _phal(P, v, th0, th1, 1.4 * k, 1.25 * k, L_)
    U |= _phal(P, v, th1, th2, 1.25 * k, 1.05 * k, L_, nail=True)
    P(_edge(v, U), HS[0])

def relaxed_hand(P, v, side, ex, ey, hx_, hy_):
    """a posed hand in transit: back of the hand, fingers together and slightly curled, thumb on the upper side"""
    L = math.hypot(hx_ - ex, hy_ - ey) or 1.0
    dx, dy = (hx_ - ex) / L, (hy_ - ey) / L
    nx, ny = -dy, dx
    if ny > 0: nx, ny = -nx, -ny
    k = HK
    def W(a, b): return (hx_ + (dx * a + nx * b) * k, hy_ + (dy * a + ny * b) * k)
    up = ((v.WX - hx_) * nx + (v.WY - hy_) * ny) / (3.4 * k)
    palm = _cap(v, W(-3.0, 0.0), W(1.2, 0.0), 3.3 * k)
    _shade(P, palm, up * 0.8)
    U = palm.copy()
    for b, ln, r in ((-2.3, 3.6, 0.8), (-0.75, 4.4, 0.95), (0.8, 4.6, 1.0), (2.3, 4.2, 0.95)):
        U |= _finger3(P, v, [W(1.4, b), W(1.4 + ln * 0.5, b), W(1.4 + ln * 0.82, b - 0.1), W(1.4 + ln, b - 0.2)],
                      [r * k, r * k * 0.95, r * k * 0.88, r * k * 0.78], (nx, ny))
    U |= _phal(P, v, W(-1.4, 2.6), W(2.4, 4.0), 1.2 * k, 1.0 * k, (nx, ny), nail=True)
    P(_edge(v, U), HS[0])

def hands_clear(im, v, arms, bg):
    """canvas pass: remove the posed hand blobs (keep the sleeves) and queue the full-res hands"""
    global _HJOB
    if not arms: return
    cx, cy, sc = AV.anchor_from_cam(v.z, v.c)
    am, hm = AV.limb_masks(cx, cy, sc, arms)
    if bg is not None:
        a = np.array(im); clr = hm & ~am; a[clr] = bg[clr]; im.paste(Image.fromarray(a))
    _HJOB = (v.z, v.c, arms, am)

def pop_now(t): return 1 - (t - T_POP) / 0.25 if T_POP <= t < T_POP + 0.25 else 0.0

def hands_hires(big, job, pop=0.0):
    """draw the queued hands on the 1080x1920 frame"""
    z, c, arms, am = job
    xs = [a_[3] for a_ in arms]; ys = [a_[4] for a_ in arms]
    def S(wx, wy): return int(((wx - c[0]) * z + LW / 2) * SC), int(((wy - c[1]) * z + LH / 2) * SC)
    x0, y0 = S(min(xs) - 16 * HK, min(ys) - 14 * HK); x1, y1 = S(max(xs) + 12 * HK, max(ys) + 14 * HK)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 <= x0 or y1 <= y0: return
    v = HView(z, c, (x0, y0, x1, y1))
    keep = np.repeat(np.repeat(am, SC, 0), SC, 1)[y0:y1, x0:x1]
    a = np.array(big.crop((x0, y0, x1, y1)))
    Pn = _Paint(a, keep)
    R = next((a_ for a_ in arms if a_[0] == "R"), None); L = next((a_ for a_ in arms if a_[0] == "L"), None)
    grip = R is not None and L is not None and R[4] <= 236 and L[4] <= 236 and R[3] - L[3] <= 26
    if grip:
        rx, ry = R[3], R[4]
        fy = ry - 3.0 * HK + (L[4] - ry) * 0.3
        fx = rx - 16.6 - (GRIP_L[1][0] - L[3]) * 0.3                # fist sits a short index-finger length from the knuckle
        ex, ey = L[1], L[2]; Lr = math.hypot(L[3] - ex, L[4] - ey) or 1
        wrist = (L[3] - (L[3] - ex) / Lr * 8, L[4] - (L[4] - ey) / Lr * 8)
        held_hand(Pn, v, rx, ry, idx_tip=fx - 1.0 * HK, fy_idx=fy)
        grip_fist(Pn, v, fx, fy, wrist)
    else:
        for arm in arms: relaxed_hand(Pn, v, *arm[:5])
    big.paste(Image.fromarray(a), (x0, y0))
    if grip and pop > 0:                                           # pop star at the held index knuckle
        d = ImageDraw.Draw(big); zz = z * SC
        X, Y = S(rx - 4.0 * HK, ry - 3.2 * HK)
        R_ = (7 + 12 * (1 - pop)) * zz / 4 * 2.2
        w1 = max(2, int(round(1.4 * zz)))
        for ang in range(0, 360, 90):
            cc, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            d.line([(X + cc * 2 * zz, Y + s_ * 2 * zz), (X + cc * R_ * 2, Y + s_ * R_ * 2)], fill=K['star'], width=w1)
        for ang in (45, 135, 225, 315):
            cc, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            d.line([(X + cc * 2 * zz, Y + s_ * 2 * zz), (X + cc * R_, Y + s_ * R_)], fill=K['star'], width=max(1, w1 // 2))
        d.ellipse([X - 2 * zz, Y - 2 * zz, X + 2 * zz, Y + 2 * zz], fill=K['star'])
        rr_ = (4 + 12 * (1 - pop)) * zz
        d.ellipse([X - rr_, Y - rr_, X + rr_, Y + rr_], outline=mix(LIBP['bg'], K['ring'], pop), width=max(2, w1 // 2))

# arm + hand bones (VR arm, avatar world; brief sec. 1 table); the VL arm is the mirror (x -> 270 - x)
ARM_BONE_LINES = [([(199, 195), (204.5, 203), (206, 230), (206, 257)], 3.0),          # humerus (neck + shaft)
                  ([(204, 266), (204, 312)], 1.6), ([(208, 265), (208, 311)], 1.6),     # radius (thumb/body side), ulna
                  ([(202, 320), (201, 325)], 1.2), ([(205, 320), (205, 327)], 1.2), ([(207.5, 320), (207.5, 327)], 1.2),
                  ([(210, 320), (210, 327)], 1.2), ([(212, 320), (212.5, 326.5)], 1.2),   # metacarpals 1..5
                  ([(200.6, 326.6), (200, 331)], 1.0), ([(205, 328.6), (204.7, 337)], 1.0), ([(207.5, 328.6), (207.5, 338)], 1.0),
                  ([(210, 328.6), (210.4, 337)], 1.0), ([(212.5, 328), (213, 334.5)], 1.0)]  # phalanges
ARM_BONE_BLOBS = [(198, 194, 4.0, 4.0), (206, 262, 3.0, 2.4)] + \
                 [(x, y, 1.3, 1.2) for x, y in ((203, 315), (205.5, 315), (208, 315), (210.5, 315.5), (203.5, 318),
                                               (206, 318.5), (208.5, 318.5), (211, 318))]
KNUCKLES = [(205, 327), (207.5, 327), (210, 327), (212.4, 326.6)]
IDX_MCP = (205.0, 327.0)

def limb_bones(im, v, limb, reveal, throb=0.0, bright=1.0):
    """draw arm/hand bones after the avatar (brief F2), clipped to the arm/hand masks and the revealed rows"""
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
        for q in KNUCKLES:
            X, Y = T(M(q)); r = max(1.0, 1.0 * z)
            d.ellipse([X - r, Y - r, X + r, Y + r], fill=hx('#f6ecd0'))
    a = np.array(lay)
    m = limb & reveal[:, None] & (a != pre).any(2)
    out = pre.copy(); out[m] = (pre[m] * (1 - bright) + a[m] * bright).astype(np.uint8)
    if throb > 0:
        X, Y = T(IDX_MCP)
        rr = (2.5 + 2.0 * throb) * z
        ring = (np.abs(np.hypot(XX - X, YY - Y) - rr) < max(1.0, 0.6 * z))
        out[ring] = (out[ring] * (1 - 0.9 * throb) + np.array(GLOW) * 0.9 * throb).astype(np.uint8)
        core = np.hypot(XX - X, YY - Y) < max(1.2, 1.4 * z)
        out[core] = (out[core] * (1 - throb) + np.array(hx('#fff4d0')) * throb).astype(np.uint8)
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

def body_view(z, c, expr, et, s, tau_bg, arms=None, streak=0.0, st=None, pop=0.0, throb=0.0, bones_a=1.0):
    """avatar view (hook + ending). s = scan line (world y); s <= S0 -> dressed avatar only (frame-0 path)."""
    base = grid_world(z, c); v = View(z, c); T = v.T
    floaters(ImageDraw.Draw(base), T, z, tau_bg)
    cx, cy, sc = AV.anchor_from_cam(z, c)
    if s <= S0:
        lay = AV.avatar_layers(cx, cy, sc, expr, 0.0, 0.0, et, "A", arms=arms)
        bg = None
        if arms:                                       # v2: what is behind the hand blobs (torso without posed arms)
            B = base.copy(); l0 = AV.avatar_layers(cx, cy, sc, expr, 0.0, 0.0, et, "A", arms=None)
            B.paste(l0.front, (0, 0), l0.front); bg = np.array(B)
        base.paste(lay.front, (0, 0), lay.front)
        hands_clear(base, v, arms, bg)
        return compose(base, bd_body(tau_bg), grid=True)
    layx = AV.avatar_layers(cx, cy, sc, expr, 0.0, 1.0, et, "A", arms=arms)
    win = layx.window
    B0 = base.copy(); B0.paste(layx.back, (0, 0), layx.back)
    wy_row = (np.arange(LH) - LH / 2) / z + c[1]
    stages = {}
    if (wy_row < s - LAG_R).any():
        X = B0.copy(); d = ImageDraw.Draw(X); GR.spine_bone(d, v)
        a = np.array(X); GR.ribs_layer(a, v, win)
        stages['R'] = S2._masked(Image.fromarray(a), B0, win)
    if (wy_row < s - LAG_N).any():
        X = B0.copy(); GR.gut_section(X, v, dict(st, only_neigh=True), win); stages['N'] = S2._masked(X, B0, win)
    if (wy_row < s - LAG_G).any():
        X = B0.copy(); GR.gut_section(X, v, st, win)
        a = np.array(X); dimm(a, win, 0.8); stages['G'] = S2._masked(Image.fromarray(a), B0, win)
    out = np.array(B0)
    rows = np.zeros(LH, int)
    for k, L in enumerate((LAG_R, LAG_N, LAG_G)): rows[wy_row < s - L] = k + 1
    for k, key in ((1, 'R'), (2, 'N'), (3, 'G')):
        sel = rows == k
        if sel.any() and key in stages: out[sel] = stages[key][sel]
    Xim = Image.fromarray(out); Xim.paste(layx.front, (0, 0), layx.front)
    am, hm = AV.limb_masks(cx, cy, sc, arms)
    limb_bones(Xim, v, am | hm, wy_row < s - LAG_B, throb, bones_a)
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

def hook_expr(t):
    if t < 0.8: return "neutral"
    if t < T_POP: return "tense"
    if t < T_POP + 0.12: return "surprised"
    if t < 2.0: return "look_hand"
    return "curious"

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
    arms = crack_arms(t, ARM_R_KEYS, ARM_L_KEYS, tremble=(1.0, T_POP))
    pop = 1 - (t - T_POP) / 0.25 if T_POP <= t < T_POP + 0.25 else 0.0
    st = GR.fed_state(t)
    return body_view(z, c, hook_expr(t), t, s, t, arms=arms, streak=streak, st=st, pop=pop, throb=throb_at(t))

# ============================== BEATS 9-10: zoom out, reverse scan, silent re-crack gag, back to frame 0 ==============================
def tau_end(t): return round((t - (TOTAL - 1 / FPS)) * FPS) / FPS        # == 0 on the last frame (== frame 0)

def out_state(t):
    lt = t - 38.0
    if lt < 0.38:                                  # fast pull-out from the hand, done before the caption (38.4 s)
        e = eio(lt / 0.38)
        z = math.exp(lerp(math.log(4.5), 0.0, e)); c = (lerp(DIVE_TO[0], HOOK_C[0], e), lerp(DIVE_TO[1], HOOK_C[1], e))
    else: z, c = HOOK_Z, HOOK_C
    if 41.35 <= t < 43.6:                          # v2: gentle push-in on the gag so the drawn hands read; exact HOOK by 43.6
        u = eio((t - 41.35) / 0.5) if t < 43.0 else 1 - eio((t - 43.0) / 0.6)
        z, c = lerp(HOOK_Z, GAG_Z, u), (135.0, lerp(HOOK_C[1], GAG_CY, u))
    if lt < 0.9: s = S1 + 40
    elif lt < 2.5: s = lerp(S1 + 40, S0, eio((lt - 0.9) / 1.6))
    else: s = S0
    if lt < 1.5: expr = "relieved"
    elif t < 41.6: expr = "smile"
    elif t < T_GAG + 0.25: expr = "focused"
    elif t < 42.5: expr = "tense"
    elif t < 43.2: expr = "puzzled"
    elif t < 43.75: expr = "smile"
    else: expr = "neutral"
    return z, c, s, expr

def shrug_at(t): return 3.0 * math.sin(math.pi * min(1.0, max(0.0, (t - 42.5) / 0.4))) if 42.5 <= t < 42.9 else 0.0

def sc_out(t):
    z, c, s, expr = out_state(t)
    arms = crack_arms(t, GAG_R_KEYS, GAG_L_KEYS, tremble=(T_GAG, 42.2), shrug=shrug_at(t)) if t < 43.6 else None
    st = GR.fed_state(t)
    return body_view(z, c, expr, t, s, tau_end(t), arms=arms, st=st)

# ============================== compositor ==============================
def draw_lo(name, lt):
    t = lt + START[name]
    info = {}
    if name == "hook":
        if t < T_FLASH: return sc_hook(t), info
        im, v, kind = sc_hand(t - 5.0); info['v'] = v; info['kind'] = kind
        draw_mini(im, "hand", 0.0); return im, info
    if name in ("out", "end"): return sc_out(t), info
    if name == "hand":
        im, v, kind = sc_hand(lt); info['kind'] = kind
    elif name in ("pop", "truth"):
        im, v = sc_closeup(lt, name)
    else:
        im, v = dict(capsule=sc_capsule, pull=sc_pull, debate=sc_debate, wait=sc_wait)[name](lt)
    info['v'] = v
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
    t = START[name] + lt
    def add(t_on, t_off, *args, fade=0.25):
        a = min(ease((lt - t_on) / 0.25), ease((t_off - lt) / fade))
        if a > 0.01: out.append((a, lambda D: lab(D, *args)))
    WT = (lambda q: v.T(q)) if v is not None else None
    kc, bc = hx('#ffe0a0'), hx('#f6ecd0')
    if name == "hand":
        if info.get('kind') == "xray":
            mx, my = WT(H_MCP2)
            add(0.45, 1.72, pl2("KNUCKLE JOINT", "MCP", kc), mx * SC - 60, my * SC + 70, WT(H_MCP2), kc, fade=0.12)
            add(0.7, 1.72, one("BONE", bc), 112, 960, WT((108, 222)), bc, fade=0.12)
        else:
            gc = gap_c(0.0)
            add(2.5, dur - 0.2, [[("KNUCKLE JOINT", LSM, kc)], [("MCP", LSM, mix(kc, P['dim'], 0.3))]], 830, 700, WT((154.5, 238)), kc)
            add(2.7, dur - 0.2, one("BONE", bc), 330, 640, WT((112, 176)), bc)
    elif name == "capsule":
        fc = hx('#ffd27a')
        add(0.9, dur - 0.2, pl2("JOINT FLUID", "SYNOVIAL", fc), 800, 700, WT((154.5, 238)), fc)
    elif name == "pull":
        gcol = hx('#d8eef8')
        g = pull_g(t)
        add(1.4, dur - 0.2, pl2("GAS", "DISSOLVED", gcol), 800, 700, WT((154.5, 238 + g * 0.4)), gcol)
    elif name == "pop":
        cc = hx('#cfe6f0')
        hh_ = closeup_h(t, "pop")
        add(0.6, dur - 0.2, one("CARTILAGE", cc), 400, 430, (80, 250 - hh_ / 2 - 0.0016 * 55 ** 2 - 68), cc)
        pc = hx('#e8f4ff')
        add(T_SNAP - 17.5 + 0.45, dur - 0.2, pl2("GAS POCKET", "CAVITY", pc), 540, 1190, (135, 258), pc)
    elif name == "wait":
        gcol = hx('#d8eef8')
        add(1.4, dur - 0.2, pl2("GAS", "DISSOLVES BACK", gcol), 790, 700, WT((154.5, 238 + wait_g(t) * 0.4)), gcol)
    return out

def render_scene(i, lt):
    name = SCN[i][0]
    t = SCN[i][1] + lt
    global _HJOB
    _HJOB = None
    im, info = draw_lo(name, lt)
    job, _HJOB = _HJOB, None
    big = None
    if name == "hook" and t >= T_FLASH:
        st_ = (t - T_FLASH) / 0.35
        if st_ < 1:
            z = lerp(1.6, 1.0, 1 - (1 - st_) ** 2)
            bw, bh = LW / z, LH / z
            l = max(0.0, min(LW - bw, (LW - bw) / 2 + 12)); tp = max(0.0, min(LH - bh, (LH - bh) / 2 - 10))
            big = im.resize((W, H), Image.NEAREST, box=(l, tp, l + bw, tp + bh))
    if big is None: big = im.resize((W, H), Image.NEAREST)
    if job is not None: hands_hires(big, job, pop_now(t))         # v2: full-resolution hands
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
    if name == "pop" and T_SNAP <= t < T_SNAP + 0.1:                          # 2-3 frame white pop flash
        big = Image.blend(big, Image.new("RGB", big.size, (255, 255, 255)), 0.55 * (1 - (t - T_SNAP) / 0.1))
    return big

def which(t):
    for i, (n, a, b) in enumerate(SCN):
        if a <= t < b: return i
    return len(SCN) - 1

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
            D.rectangle([0, yl + 4, W, yl + 7], fill=K['ring'])
            big = prev
    elif name in DISSOLVE_IN and lt < 0.4:                        # chunky (2x2 canvas px) ordered-dither dissolve
        pn, pa, pb = SCN[i - 1]
        prev = np.array(render_scene(i - 1, pb - pa + lt))
        u = ease(lt / 0.4)
        m = np.repeat(np.repeat(SG.BAYER4[(YY // 2) % 4, (XX // 2) % 4] < u, SC, 0), SC, 1)
        prev[m] = np.array(big)[m]
        big = Image.fromarray(prev)
    D = ImageDraw.Draw(big); D.fontmode = "1"
    draw_hud(D, t)
    draw_meter(D, t)
    draw_captions(D, t)
    return big

# timing hooks for the audio script (global seconds)
def wipe_times(): return [START[n] for n in WIPE_IN]
def debate_ring_times(): return [23.7 + k * 0.9 for k in range(5)]
def tick_times(): return [28.0 + k * 0.5 for k in range(9)]
