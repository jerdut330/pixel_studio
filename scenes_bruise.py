"""08 Bruise (why a bruise goes green), 45 s: scenes, timeline, overlays, frame(t).
Copied from the 07 trio (scenes_sunburn.py). Caption / hook-on-frame-0 / STEP chip / loop pop-in code from
scenes_sunburn_b.py (not its amap time map). Anatomy: out/bruise/anatomy_brief.md (front view, person's left = viewer's
right; the bumped shin is the avatar's LEFT = viewer's right, bruise centre world (172, 452)).
avatar.py / lib.py untouched: the shorts + bare shins outfit, the lifted foot, the extra expressions and the side-eye are
runtime-only (this process), like 07 B's tank top. Shared drawing helpers come from kit.py, including the new any-zoom
tissue renderer (kit.Cells / speckle / bands, added for this video).
Coordinate spaces:
  * avatar world (hook / ending / leg x-ray), View(z, c) + avatar.anchor_from_cam. The hook / end camera (z 0.75) draws the
    avatar at z 1 and downsamples 4:3 with outline priority (brief flag 3), see lay_at().
  * SH coords: side cutaway of the shin skin at the bruise (brief sec. 2): surface y 140, epidermis to ~164, dermis to 262,
    thin fat to 338, periosteum to 345, tibia below. Overview camera View(1, (135, 250)).
  * MC coords: inside one clean-up cell (beats 5-6): cytoplasm edge to edge, membrane on the right, capillary outside.
  * screen space: twist / clock props, surface inset, labels."""
import platform as _platform
def _no_wmi(*a): raise OSError("WMI query skipped")
_platform._wmi_query = _no_wmi      # this machine's WMI service hangs; scipy's import asks it for the CPU arch (process-local)
from lib import *
import scenes_stomachgrowl as GR
import avatar as AV
from collections import namedtuple
from functools import lru_cache
from scipy.ndimage import distance_transform_edt
from kit import (YY, XX, BAY, BAYER4, compose, floaters, erode, fade_top, BAYF, lab, grid_world, _masked, View, shade4,
                 dimm, hsh, pl2, LBIG, LSM, _keys, fg_particles, vor2, tone_idx, paint, blend_px, Cells, speckle)
from scenes_gum import bd_body, BODY_FILL, BODY_LINE       # body outline: still in the old file until body.py

TOTAL = 45.0
SCN = [("hook", 0.0, 5.0), ("leak", 5.0, 12.5), ("burst", 12.5, 17.0), ("crew", 17.0, 21.0), ("snip", 21.0, 25.0),
       ("yellow", 25.0, 29.0), ("twist", 29.0, 33.0), ("clock", 33.0, 37.5), ("end", 37.5, 44.0), ("settle", 44.0, 45.0)]
WIPE_IN = {"burst", "crew", "yellow", "twist", "clock", "end"}     # slice wipes; hook->leak = flash; crew->snip = dither
DISSOLVE_IN = {"snip"}
WIPE, DISS = 0.5, 0.4
START = {n: a for n, a, _ in SCN}
YEL = hx('#ffd84a')
def ramp(*h): return tuple(hx(c) for c in h)
def logz(a, b, u): return math.exp(lerp(math.log(a), math.log(b), u))
def sstep(e0, e1, x): x = np.clip((np.asarray(x, float) - e0) / (e1 - e0), 0, 1); return x * x * (3 - 2 * x)
def wrap(a): return (a + np.pi) % (2 * np.pi) - np.pi

# ============================== palette (brief sec. 12) ==============================
K = {k: hx(v) for k, v in dict(
    rbcH='#ff8a7a', rbcB='#ff6a5a', rbc='#e0404a', rbcD='#a8283a', rbcK='#7a1c2a', dye='#ff4a3a', dyeO='#8a3a2a',
    dyeO2='#6a3024', wallR='#e8a090', wallL='#a8283a', wallN='#8a4a50', plasma='#d98478', plug='#f0d8a0',
    nerve='#f0e0a8', nerveD='#c8b888', duct='#e9c98a', ductD='#b08a50', foll='#f6dfc8', hair='#6a4a34',
    sept='#e6c9a0', septD='#b89a70', mac='#f3e2c0', macN='#b59470', macND='#8a6a48', macDot='#6a4a30',
    vesR='#f9ecd0', vesE='#c9a878', iron='#d9a640', ironM='#b8862a', ironD='#6a4a18', enz='#d9a640', enzE='#a87a20',
    enz2='#e8b04a', fe='#4a3a3a', feS='#a09a9c', glow='#ffd070', skinT='#e6a483', table='#c8905a', tableF='#a86c3e',
    tableS='#7a4a2a', tableE='#4a2a18', star='#fff4c8', mark='#c9404a', markR='#e08070').items()}
BONE_R = ramp('#6a5f48', '#bfae8a', '#d9c9a0', '#e8dcc0', '#f6ecd0')
CORN_R = ramp('#b48a76', '#c9a38c', '#e3c3ab', '#ecd0ba', '#f3dcc8')
GRAN_R = ramp('#a86e66', '#c98c80', '#dca394', '#e9b7a6', '#f3c9b8')
SPIN_R = ramp('#b06a66', '#c97d78', '#e39a8f', '#f2b3a2', '#f8c8b8')
BAS_R = ramp('#9a5450', '#b25f58', '#c97d78', '#e39a8f', '#efab93')
NUC_R = ramp('#4a2a38', '#6a3a4c', '#80485c', '#94586c', '#a87080')          # warm plum (never violet)
DERM_R = ramp('#7a3038', '#a94f50', '#c4685e', '#d07a6a', '#d9826f')
COLL_R = ramp('#a8605a', '#d0907e', '#e0a894', '#ecbca8', '#f0c4b0')
FAT_R = ramp('#a88a48', '#c8b070', '#d8c480', '#e8d898', '#f4e8b8')
PERI_R = ramp('#8a7a5a', '#c8b090', '#d8c4a4', '#e6d6b8', '#f0e4cc')
MAC_R = ramp('#a98458', '#d9bd8c', '#e9d3a8', '#f3e2c0', '#fff2d6')
CYT_R = ramp('#a98458', '#cdb184', '#dcc49a', '#e6d2ac', '#efdfbc')          # deepest-scene cytoplasm (a step dimmer)
MITO_R = ramp('#8a5a38', '#b87a50', '#cf8f60', '#d9a070', '#ecc090')
HAEM_R = ramp('#7a1c2a', '#a8283a', '#e0404a', '#ff6a5a', '#ff9a8a')
GREEN_R = ramp('#1d5a2a', '#2f8a3a', '#5fd05a', '#a8f08a', '#d8ffc8')
YELL_R = ramp('#7a5a08', '#a87a10', '#f2b01e', '#ffd84a', '#fff0a0')
GLOB_R = ramp('#6a1824', '#a8283a', '#c83444', '#e0404a', '#ff6a5a')
TC = AV.VARIANTS["A"]['top_c']; SK = AV.VARIANTS["A"]['skin']; PN = AV.VARIANTS["A"]['pants']
GRID_A = np.array(grid_bg())

# ============================== runtime expressions (brief flag 6; avatar.py untouched) ==============================
AV.EXPRESSIONS.setdefault("worried", ("open", "raised", "press", 0, 0.1, False))
AV.EXPRESSIONS.setdefault("hopeful", ("open", "soft", "smile", 0, 0.0, False))
AV.EXPRESSIONS.setdefault("ah_ha", ("open", "raised", "grin", 0, 0.0, False))
AV.EXPRESSIONS.setdefault("shrug", ("open", "raised", "press", 0, 0.0, False))
AV.EXPRESSIONS.setdefault("stern", ("det", "tense", "press", 0, 0.0, False))
AV.EYES.setdefault("side_r", [row[::-1] for row in AV.EYES["side"]])        # pupils to the viewer's RIGHT (the table)
AV.EXPRESSIONS.setdefault("glance_r", ("side_r", "flat", "smile", 0, 0.0, False))
for _e in ("neutral", "worried", "hopeful", "curious", "puzzled", "shrug", "relieved", "smile"):
    _x = AV.EXPRESSIONS[_e]
    AV.EXPRESSIONS.setdefault(_e + "_blink", ("closed",) + _x[1:])

# ============================== outfit: hoodie + shorts with bare shins (brief flag 2, sec. 1a) ==============================
# Runtime sprite post-pass on avatar.py's cached world sprite (variant A): the pants stay as shorts down to y 404 (hem band
# 401-404), bare skin below (1 px narrower than the hem = the shorts' leg opening, 2 px narrower at the ankle), shin crest
# highlight, kneecap hint. Variant "SL" = the same with the VR lower leg lifted (the hop, brief flag 5).
for _v in ("S", "SL"): AV.VARIANTS[_v] = dict(AV.VARIANTS["A"], name="Teal hoodie + shorts")
SHORTS_HEM = 404
LIFT = (6, -18)                                     # lifted VR lower leg (below y 428): 6 px to the viewer's right, 18 up
_orig_sprite = AV.avatar_sprite

def _nbr_any(m):
    pm = np.pad(m, 1)
    return pm[:-2, 1:-1] | pm[2:, 1:-1] | pm[1:-1, :-2] | pm[1:-1, 2:]

def _herode(m):
    pm = np.pad(m, ((0, 0), (1, 1)))
    return m & pm[:, :-2] & pm[:, 2:]

def _shift_nd(arr, dx, dy):
    out = np.zeros_like(arr)
    h, w = arr.shape[:2]
    xs0, xs1 = max(0, dx), min(w, w + dx); ys0, ys1 = max(0, dy), min(h, h + dy)
    out[ys0:ys1, xs0:xs1] = arr[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
    return out

def _shoes_w():
    m = np.zeros((AV.WH, AV.WW), bool)
    for lx in (105, 165):
        m |= AV._pmask([(lx - 25, 504), (lx - 23, 497), (lx - 14, 494), (lx + 14, 494), (lx + 23, 497), (lx + 25, 504),
                        (lx + 24, 509), (lx - 24, 509)])
    return m
SHOES_W = _shoes_w()
TOR_W = AV._pmask(AV.torso_poly(0.0))

@lru_cache(maxsize=48)
def _sprite_s(variant="A", expr="neutral", breath=0.0, t=0.0, arms=None):
    if variant not in ("S", "SL"):
        return _orig_sprite(variant, expr, breath, t, arms) if arms is not None else _orig_sprite(variant, expr, breath, t)
    S = _orig_sprite("A", expr, breath, t, arms) if arms is not None else _orig_sprite("A", expr, breath, t)
    rgb = S.rgb.copy(); body = S.body.copy(); below = S.below.copy(); win = S.win.copy(); gsil = S.gsil.copy()
    ghost = S.ghost.copy(); seam = S.seam.copy()
    Yw, Xw = AV.YY, AV.XX
    legs = TOR_W & (Yw >= SHORTS_HEM) & ~SHOES_W
    k1 = _herode(legs); k2 = _herode(k1)
    keep = np.where(Yw >= SHORTS_HEM + 1, k1, legs)
    keep = np.where(Yw >= 489, k2, keep)
    rm = legs & ~keep
    skin = keep & (Yw >= SHORTS_HEM + 1)
    nx = AV._run_nx(skin)
    v = 0.6 - 0.45 * nx
    rgb[skin] = np.array(SK, np.uint8)[AV._tones(v)[skin]]
    vr = Xw > 135
    crest = skin & np.where(vr, (nx > -0.16) & (nx < -0.02), (nx > 0.02) & (nx < 0.16)) & (Yw >= 424) & (Yw <= 486)
    rgb[crest] = SK[3]
    for kx in (166, 104):                                           # kneecap: small highlight + a shade line under it
        rgb[413:416, kx - 1:kx + 1] = SK[4]
        rgb[418, kx - 3:kx + 4] = SK[1]
    for kx in (180, 90):                                            # two tiny hair dots per shin
        rgb[440, kx] = SK[1]; rgb[462, kx - 4] = SK[1]
    body &= ~rm; below &= ~rm; win &= ~rm; gsil &= ~rm; ghost[rm] = 0; seam &= ~rm
    sil = skin & _nbr_any(~body)
    rgb[sil] = SK[0]
    rgb[skin & ~sil & _nbr_any(SHOES_W)] = SK[1]
    hem = TOR_W & (Yw >= 401) & (Yw <= SHORTS_HEM) & ~_nbr_any(~body)
    rgb[hem & (Yw == 401)] = PN[3]; rgb[hem & (Yw > 401)] = PN[1]
    ghost[gsil & _nbr_any(rm) & (Yw >= SHORTS_HEM)] = BODY_LINE
    if variant == "SL":                                             # hop: the VR lower leg bends back at the knee:
        y0, y1, yn = 420, 509, 509 + LIFT[1]                        # rows 420-509 squash into 420-491 (foreshortened
        x0 = 136                                                    # shin, foot 18 px up), swinging out up to 6 px
        out = []
        for arr in (rgb, body, below, win, gsil, ghost, seam):
            o = arr.copy(); o[y0:y1 + 1, x0:] = 0
            for yd in range(y0, yn + 1):
                ys_ = int(round(y0 + (yd - y0) * (y1 - y0) / (yn - y0)))
                dxi = int(round(LIFT[0] * (yd - y0) / (yn - y0)))
                o[yd, x0 + dxi:] = arr[ys_, x0:AV.WW - dxi]
            out.append(o)
        rgb, body, below, win, gsil, ghost, seam = out
        crease = body & (Yw == 424) & (Xw > 142) & (Xw < 192) & ~_nbr_any(~body)
        rgb[crease] = SK[1]                                         # knee crease where the shin folds back
    return S._replace(rgb=rgb, body=body, below=below, win=win, gsil=gsil, ghost=ghost, seam=seam)

AV.avatar_sprite = _sprite_s                                         # runtime only (this process)

# ---- z < 1: draw the avatar at z * 4/3 (>= 1) on a 360 x 640 canvas, downsample 4:3 keeping outlines (brief flag 3) ----
Lay = namedtuple("Lay", "back front window body T")
def _ds_axis(arrs, pr):
    g = pr.shape[0] // 4
    c = pr[2:4 * g:4] > pr[1:4 * g:4]
    outs = []
    for x in arrs + [pr]:
        cc = c.reshape(c.shape + (1,) * (x.ndim - c.ndim))
        o = np.empty((3 * g,) + x.shape[1:], x.dtype)
        o[0::3] = x[0:4 * g:4]; o[1::3] = np.where(cc, x[2:4 * g:4], x[1:4 * g:4]); o[2::3] = x[3:4 * g:4]
        outs.append(o)
    return outs[:-1], outs[-1]

def ds43(arrs, pr):
    arrs, pr = _ds_axis(arrs, pr)
    arrs, pr = _ds_axis([np.swapaxes(x, 0, 1) for x in arrs], pr.T)
    return [np.swapaxes(x, 0, 1) for x in arrs]

def _prio(rgba):
    lum = rgba[..., :3].astype(float) @ np.array([0.3, 0.59, 0.11])
    return np.where(rgba[..., 3] > 0, 1000.0 - lum, -1.0)

GH_MAP = [(BODY_FILL, hx('#2a1618')), (BODY_LINE, hx('#b08070')), (AV.SEAM, mix(hx('#b08070'), hx('#2a1618'), 0.45))]
def _warm(L):
    """x-ray ghost recoloured warm (dark maroon fill, warm line): no navy inside the body"""
    out = []
    for im in (L.back, L.front):
        a = np.array(im); rgb = a[..., :3]
        for src, dst in GH_MAP:
            m = (rgb == np.array(src, np.uint8)).all(-1); rgb[m] = dst
        out.append(Image.fromarray(a, "RGBA"))
    return L._replace(back=out[0], front=out[1])

def lay_at(cx, cy, sc, expr, xray, t, variant, arms):
    if xray > 0: return _warm(_lay_at(cx, cy, sc, expr, xray, t, variant, arms))
    return _lay_at(cx, cy, sc, expr, xray, t, variant, arms)

def _lay_at(cx, cy, sc, expr, xray, t, variant, arms):
    if sc >= 0.999: return AV.avatar_layers(cx, cy, sc, expr, 0.0, xray, t, variant, arms=arms)
    k = 4.0 / 3.0
    L = AV.avatar_layers(cx * k, cy * k, sc * k, expr, 0.0, xray, t, variant, size=(LW * 4 // 3, LH * 4 // 3), arms=arms)
    fr, bk = np.array(L.front), np.array(L.back)
    f2, w2, b2 = ds43([fr, L.window, L.body], _prio(fr))
    (bk2,) = ds43([bk], _prio(bk))
    return Lay(Image.fromarray(bk2, "RGBA"), Image.fromarray(f2, "RGBA"), w2, b2, lambda q: AV.world_to_screen(q, cx, cy, sc))

# ============================== captions (global time, exactly the beat sheet) ==============================
H1 = ["Your blood is red.", "So why is a bruise **green?**"]
# H1 is at full opacity on frame 0 (no fade-in) and pops back in at 43.7 (3 frames), so the last frame shows the same caption
# pixels. A caption before a slice wipe is gone 0.05 s before the wipe starts; the next one fades in once the wipe line has
# passed the caption band (wipe start + 0.2 s). Across the crew->snip dither the caption holds and the next starts after it.
CAPS = [(0.0, 4.2, H1),
        (5.3, 8.85, ["**Step 1** of 3: you bump it.", "Tiny blood vessels crack."]),
        (8.95, 12.45, ["There's no cut to leave by,", "so your blood **pools.**"]),
        (12.9, 16.95, ["But outside a vessel, red", "cells **burst.** Dye spills out."]),
        (17.4, 21.35, ["**Step 2:** clean-up cells rush", "in and swallow the mess."]),
        (21.45, 24.95, ["**Step 3:** they snip your red", "dye. Out comes **green.**"]),
        (25.4, 28.95, ["Snip again: **yellow.**", "Then it's carried away."]),
        (29.4, 32.95, ["Nothing green was added.", "It's your red, **taken apart.**"]),
        (33.4, 37.45, ["Same green, different ages.", "Colour's no reliable **clock.**"]),
        (40.2, 43.7, ["Red, green, yellow, gone.", "Your blood's been **busy.**"]),
        (43.7, TOTAL + 1.0, H1)]
CAP_GY = 196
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
            else: a = min(ease((t - t0) / 0.15), ease((t1 - t) / 0.12))
            a = min(1.0, a)
            sz = cap_size(lines); f = font(sz); top = f.getbbox("A")[1]; ch = f.getbbox("A")[3] - top
            for k, s in enumerate(lines):
                y = CAP_GY + k * (ch + 22) - top
                segs = _segs(s); w = sum(f.getlength(p) for p, _ in segs); x = W / 2 - w / 2
                for p, col in segs:
                    c = mix(P['bg'], col, a) if a < 1 else col
                    D.text((x, y), p, font=f, fill=c, stroke_width=7, stroke_fill=P['ink'])
                    x += f.getlength(p)

# ============================== stage HUD + progress dots + STEP chip + TRAPPED BLOOD meter ==============================
STAGES = [(5.0, 12.5, "RIGHT NOW", hx('#ff7a6a')), (12.5, 17.0, "SOON AFTER", hx('#ffa070')),
          (17.0, 21.0, "NEXT DAYS", hx('#f0dca8')), (21.0, 33.0, "DAYS LATER", hx('#c8e070')),
          (37.6, 41.0, "WITHIN 2 WEEKS", hx('#ffd84a'))]                    # clock beat: no stage word (no clock!)
BEATS = [b for _, b, _ in SCN[:9]]

def hud_alpha(t):
    if t < 5.0: return 0.0
    if t < 5.3: return ease((t - 5.0) / 0.3)
    if t >= 39.0: return max(0.0, 1 - ease((t - 39.0) / 0.8))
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
    cur = max(i for i, b in enumerate(BEATS) if b <= t)
    for i in range(len(BEATS)):
        dx = x + i * 26; dy = 76
        pc = next((s[3] for s in STAGES if s[0] <= BEATS[i] + 0.1 < s[1]), hx('#c8e070'))
        if i < cur: c, r = mix(P['bg'], pc, 0.75 * a), 6
        elif i == cur: c, r = mix(P['bg'], P['white'] if (t * 2) % 1 < 0.5 else pc, a), 8
        else: c, r = mix(P['bg'], hx('#3a4252'), a), 5
        D.rectangle([dx - r - 2, dy + 8 - r - 2, dx + r + 2, dy + 8 + r + 2], fill=P['ink'])
        D.rectangle([dx - r, dy + 8 - r, dx + r, dy + 8 + r], fill=c)

STEPS = [(5.3, 12.45, 1), (17.4, 21.45, 2), (21.45, 28.95, 3)]   # "STEP n/3" chip: leak, crew, snip + yellow
STEP_XY = (640, 20)            # in the stage-HUD row (07 B: under the mini-map it crowded the labels)
def draw_step(D, t):
    st = next((s for s in STEPS if s[0] <= t < s[1]), None)
    if st is None: return
    a_in = 1.0 if st[0] == 21.45 else ease((t - st[0]) / 0.25)        # 2/3 -> 3/3 switches with the caption, no fade
    a_out = 1.0 if st[1] == 21.45 else ease((st[1] - t) / 0.25)
    a = min(a_in, a_out)
    if a <= 0.01: return
    txt = f"STEP {st[2]}/3"
    f = font(40); top = f.getbbox(txt)[1]; w = f.getlength(txt)
    x, y = STEP_XY
    col = mix(P['bg'], YEL, a)
    D.rectangle([x, y, x + w + 96, y + 52], fill=P['ink'], outline=mix(P['bg'], mix(YEL, P['ink'], 0.35), a), width=3)
    D.text((x + 14, y + 26 - (f.getbbox(txt)[3] - top) / 2 - top), txt, font=f, fill=col)
    for k in range(3):
        px = x + w + 26 + k * 22; c = col if k < st[2] else mix(P['bg'], hx('#3a4252'), a)
        D.rectangle([px - 2, y + 16, px + 14, y + 36], fill=P['ink'])
        D.rectangle([px, y + 18, px + 12, y + 34], fill=c)

def blood_frac(t):
    """TRAPPED BLOOD (no numbers): rises 5.3-15, peaks 15-17, falls 17-29, off from 29"""
    if t < 6.8: return 0.0
    if t < 15.0: return 0.95 * ease((t - 6.8) / 8.2) ** 0.8
    if t < 17.0: return 0.95 + 0.02 * math.sin(t * 6)
    return lerp(0.95, 0.06, ease((t - 17.0) / 12.0))

def meter_alpha(t):
    if t < 5.3: return 0.0
    if t < 29.0: return ease((t - 5.3) / 0.3)
    return max(0.0, 1 - ease((t - 29.0) / 0.4))

def draw_meter(D, t):
    a = meter_alpha(t)
    if a <= 0.01: return
    x, y, w, h = 50, 136, 420, 34
    f = font(40); top = f.getbbox("T")[1]
    D.text((x, 104 - top), "TRAPPED BLOOD", font=f, fill=mix(P['bg'], hx('#ffd0c8'), a), stroke_width=4, stroke_fill=P['ink'])
    D.rectangle([x, y, x + w, y + h], fill=P['ink'], outline=mix(P['bg'], P['dim'], a), width=3)
    fr = blood_frac(t)
    fw = int((w - 12) * fr)
    if fw > 0:
        c = mix(hx('#7a1c2a'), hx('#c9303e'), min(1.0, fr * 1.05))
        D.rectangle([x + 6, y + 6, x + 6 + fw, y + h - 6], fill=mix(P['bg'], c, a))
        D.rectangle([x + 6, y + 6, x + 6 + fw, y + 11], fill=mix(P['bg'], mix(c, (255, 255, 255), 0.3), a))
    for k in range(1, 4):
        D.line([x + w * k / 4, y + h - 8, x + w * k / 4, y + h - 4], fill=mix(P['bg'], P['dim'], a), width=2)
    gx = x + w + 34; gy = y + 16                                          # blood-drop glyph, wobbles at the peak
    sw = 0.0 if fr < 0.8 else 2.5 * math.sin(t * 14)
    dc = mix(P['bg'], mix(hx('#a8283a'), hx('#e0404a'), fr), a)
    D.polygon([(gx + sw, gy - 22), (gx + 13, gy + 2), (gx + 10, gy + 12), (gx, gy + 16), (gx - 10, gy + 12), (gx - 13, gy + 2)],
              fill=dc, outline=P['ink'], width=3)
    D.rectangle([gx - 6, gy + 1, gx - 3, gy + 6], fill=mix(P['bg'], hx('#ff9a8a'), a))

# ============================== mini-map: taller icon with shins (brief flag 4) ==============================
MINI_W, MINI_H = 24, 54
def _mini_tall():
    V = AV.VARIANTS["A"]; tc, pn, sk = V['top_c'], V['pants'], V['skin']
    im = Image.new("RGB", (MINI_W, MINI_H), P['ink']); d = ImageDraw.Draw(im)
    M = lambda pts: [AV.mini_xy(x, y) for x, y in pts]
    tor = AV.torso_poly(0); hem = 336
    d.polygon(M(tor), fill=pn[2])
    top = [q for q in tor if q[1] < hem]; half = len(top) // 2
    d.polygon(M(top[:half] + [(201, hem), (69, hem)] + top[half:]), fill=tc[2])
    for sg in (1, -1):
        x = 21 if sg > 0 else 1
        y0, y1 = round(AV.mini_xy(0, 188)[1]), round(AV.mini_xy(0, 316)[1])
        d.rectangle([x, y0, x + 1, y1], fill=tc[2]); d.rectangle([x, y1 + 1, x + 1, y1 + 2], fill=sk[2])
    mi = Image.new("L", im.size); ImageDraw.Draw(mi).polygon(M(tor), fill=255)
    a = np.array(im); m = np.array(mi) > 0
    yy = np.arange(MINI_H)[:, None] + np.zeros((1, MINI_W), int)
    sy = AV.mini_xy(0, SHORTS_HEM + 1)[1]
    shin = m & (yy >= int(math.ceil(sy)))
    a[shin] = sk[2]; a[shin & (np.arange(MINI_W)[None, :] % 12 < 3)] = sk[3]
    a[m & ~erode_s(m)] = tc[0]
    a[shin & ~erode_s(m)] = sk[0]
    for x0, x1 in ((5, 11), (12, 18)):                                     # shoes
        a[50:52, x0:x1 + 1] = hx('#d8d6d0'); a[52, x0:x1 + 1] = hx('#ffb347')
    rows = AV.MINI_HEAD["A"]; hr = V['hair']
    cmap = {"o": hr[0], "p": sk[0], "h": hr[2], "H": hr[3], "s": sk[2], "S": sk[1], "e": P['ink'], "m": mix(sk[0], hx('#a03a4a'), 0.5)}
    x0 = 12 - len(rows[0]) // 2
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in cmap: a[j, x0 + i] = cmap[ch]
    a[11:13, 10:14] = np.array(sk[1], np.uint8)
    return Image.fromarray(a)

def erode_s(m):
    pm = np.pad(m, 1)
    return pm[1:-1, 1:-1] & pm[:-2, 1:-1] & pm[2:, 1:-1] & pm[1:-1, :-2] & pm[1:-1, 2:]

MINI_ICON = _mini_tall()
MINI_POS = (6, 88)
MK = (15.5, 45.5)               # brief sec. 0: VR shin marker on the taller icon
GLOW = K['glow']

def draw_mini(im, t):
    d = ImageDraw.Draw(im)
    x0, y0 = MINI_POS
    d.rectangle([x0 - 2, y0 - 2, x0 + MINI_W + 1, y0 + MINI_H + 1], fill=P['ink'], outline=BODY_LINE)
    im.paste(MINI_ICON, MINI_POS)
    cx, cy = x0 + MK[0], y0 + MK[1]
    if t < 5.6:                                                    # first: the whole VR shin lit
        if (t * 4) % 1 < 0.7: d.rectangle([x0 + 13, y0 + 41, x0 + 17, y0 + 49], outline=GLOW)
        return
    r = 2 + int(((t % 1.0)) * 2)
    d.ellipse([cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1], outline=P['ink'])
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GLOW if r < 3 else mix(GLOW, P['ink'], 0.4))
    d.rectangle([cx - 0.5, cy - 0.5, cx + 0.5, cy + 0.5], fill=P['white'] if (t % 1.0) < 0.5 else GLOW)

# ============================== avatar cameo (inside scenes, top-right) ==============================
CAMEO_BOX = (199, 82, 267, 148)
CAMEO_CROP = (102, 91)

def cameo_expr(t):
    """brief sec. 11: wince -> worried -> strain (burst) -> hopeful (crew) -> curious (green) -> ah-ha -> shrug -> smile"""
    if t < 9.0: e = "wince"
    elif t < 12.5: e = "worried"
    elif t < 17.0: e = "strain"
    elif t < 21.0: e = "hopeful"
    elif t < 32.0: e = "curious"
    elif t < 33.0: e = "ah_ha"
    elif t < 36.3: e = "puzzled"
    else: e = "shrug"
    if e in ("worried", "hopeful", "curious", "puzzled") and AV.idle_blink(t, 2.9, 0.14, 0.6): e += "_blink"
    return e

def cameo_alpha(t):
    if t < 5.5 or t >= 37.5: return 0.0
    return min(ease((t - 5.5) / 0.5), ease((37.5 - t) / 0.3))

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
    if e == "shrug":                                                   # shoulders up: the collar rides 2 px higher
        sh = min(1.0, (t - 36.3) / 0.15) * (1 - max(0.0, min(1.0, (t - 37.0) / 0.2)))
        k = int(round(2 * sh))
        if k: por[h - 40:h - k] = por[h - 40 + k:h].copy()
    bg = np.array(P['bg'], float)
    por = (bg + (por.astype(float) - bg) * 0.9).astype(np.uint8)
    m = Image.new("L", (w, h)); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 7, fill=255)
    pim = Image.fromarray(por)
    d = ImageDraw.Draw(pim); d.rounded_rectangle([0, 0, w - 1, h - 1], 7, outline=mix(BODY_LINE, P['bg'], 0.15))
    if e.startswith("strain"):                                         # a sweat drop slides down
        dy = int((t * 6) % 10)
        d.ellipse([54, 30 + dy, 57, 34 + dy], fill=hx('#a8dcff'), outline=hx('#4aa3ec'))
    base = im.crop((x0 - 1, y0 - 1, x1 + 1, y1 + 1))
    fr = base.copy(); fd = ImageDraw.Draw(fr); fd.rounded_rectangle([0, 0, w + 1, h + 1], 8, fill=P['ink'])
    fr.paste(pim, (1, 1), m)
    im.paste(Image.blend(base, fr, a), (x0 - 1, y0 - 1))

# ============================== bruise colours on the skin (brief sec. 7) ==============================
# (start time, centre, rim, opacity, size, clear-centre). Each change sweeps in from the rim (centre changes last);
# muted olive green on skin (never emerald), red-purple fresh (never blue).
BRUISE_KEYS = [(0.0, '#e6a483', '#e6a483', 0.0, 0.7, 0.0),
               (6.9, '#cc5a56', '#e08070', 0.55, 0.78, 0.0),
               (10.3, '#8c2a40', '#a83a52', 0.95, 1.0, 0.0),
               (15.2, '#6e2a2e', '#8a5a30', 1.0, 1.12, 0.0),
               (19.8, '#6a3a40', '#8a8a48', 1.0, 1.18, 0.0),
               (23.6, '#7f9e48', '#98b05a', 0.95, 1.25, 0.0),
               (27.5, '#d9b850', '#e8cc6a', 0.88, 1.3, 0.45),
               (29.0, '#e6bc8f', '#e8c49a', 0.55, 1.3, 0.7)]
B_TR = 1.1

def _bk(i):
    k = BRUISE_KEYS[i]; return hx(k[1]), hx(k[2]), k[3], k[4], k[5]

def bruise_rgba(rn, t, fixed=None):
    """per-pixel bruise colour (H x W x 3 float) and opacity for normalised radius rn (1 = bruise edge at size 1)"""
    if fixed is not None:
        c0, c1, al, sz, cl = fixed
        return _bruise_one(rn / sz, c0, c1, al, cl)
    i = max(k for k, kk in enumerate(BRUISE_KEYS) if kk[0] <= t)
    cur = _bk(i)
    u = (t - BRUISE_KEYS[i][0]) / B_TR
    sz = cur[3] if (u >= 1 or i == 0) else lerp(_bk(i - 1)[3], cur[3], ease(u))
    rr = rn / sz
    col, al = _bruise_one(rr, cur[0], cur[1], cur[2], cur[4])
    if u < 1 and i > 0:
        pc, pal = _bruise_one(rr, *_bk(i - 1)[:3], _bk(i - 1)[4])
        new = rr > 1.15 - u * 1.4                                       # front moves from the rim inward
        col = np.where(new[..., None], col, pc); al = np.where(new, al, pal)
    return col, al

def _bruise_one(rr, c0, c1, al, clear):
    k = sstep(0.35, 1.0, rr)[..., None]
    col = np.array(c0, float) * (1 - k) + np.array(c1, float) * k
    a = al * (1 - sstep(0.8, 1.06, rr))
    if clear > 0: a = a * (1 - clear * (1 - sstep(0.15, 0.75, rr)))
    return col, a

def bruise_shape(XS, YS, cx, cy, rx, ry, seed=0.0):
    th = np.arctan2(YS - cy, XS - cx)
    q = np.hypot((XS - cx) / rx, (YS - cy) / ry)
    return q / (1 + 0.1 * np.sin(3 * th + 1.0 + seed) + 0.07 * np.sin(5 * th + 2.0 + seed * 2) + 0.04 * np.sin(9 * th + seed))

def skin_block(w, h, crest=0.4, seed=0.0):
    """front-view shin skin (w x h): cylinder light from the left, a crest highlight strip, tiny hair dots; 4-tone dither"""
    gy, gx = np.mgrid[0:h, 0:w]
    u = gx / max(1, w - 1)
    v = 0.78 - 0.62 * u + 0.05 * np.sin(gy * 0.07 + seed)
    a = np.empty((h, w, 3), np.uint8)
    idx = np.clip(np.floor(v * 4 + BAYER4[gy % 4, gx % 4] - 0.5), 0, 3).astype(int)
    a[:] = np.array([SK[1], SK[2], SK[3], SK[4]], np.uint8)[idx]
    cr = np.abs(u - crest) < 0.035
    a[cr] = mix(SK[3], SK[4], 0.4)
    hd = (hsh(np.floor(gx / 3.0), np.floor(gy / 4.0), seed + 4.0) > 0.93)
    a[hd & (gx % 3 == 1) & (gy % 4 == 1)] = SK[1]
    return a

def paint_bruise(a, XS, YS, cx, cy, rx, ry, t, seed=0.0, fixed=None):
    rn = bruise_shape(XS, YS, cx, cy, rx, ry, seed)
    col, al = bruise_rgba(rn, t, fixed)
    gy, gx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    th = BAYER4[gy % 4, gx % 4]
    solid = al > 0.85
    dith_ = (al > 0.02) & ~solid & (th < al)
    m = solid | dith_
    k = np.where(solid, al, 0.85)[..., None]
    out = a.astype(float)
    out = np.where(m[..., None], out * (1 - k) + col * k, out)
    grain = m & (hsh(np.floor(gx / 2.0), np.floor(gy / 2.0), seed + 9.0) > 0.8)
    out[grain] = out[grain] * 0.92
    a[:] = np.clip(out, 0, 255).astype(np.uint8)

INSET = (6, 318, 80)            # surface inset (left, above canvas y 400): what you see from outside
def inset_alpha(t):
    if t < 5.3 or t >= 29.2: return 0.0
    return min(ease((t - 5.3) / 0.4), ease((29.2 - t) / 0.3))

def draw_inset(im, t):
    al = inset_alpha(t)
    if al <= 0: return
    x0, y0, s = INSET
    a = skin_block(s, s, 0.38, 1.0)
    gy, gx = np.mgrid[0:s, 0:s].astype(float)
    paint_bruise(a, gx, gy, s * 0.52, s * 0.5, s * 0.24, s * 0.32, t, 0.6)
    pim = Image.fromarray(a)
    d = ImageDraw.Draw(pim); d.rectangle([0, 0, s - 1, s - 1], outline=P['ink'], width=1)
    d.rectangle([1, 1, s - 2, s - 2], outline=hx('#e8c8a8'), width=1)
    base = im.crop((x0 - 2, y0 - 2, x0 + s + 2, y0 + s + 2))
    fr = base.copy(); ImageDraw.Draw(fr).rectangle([0, 0, s + 3, s + 3], fill=P['ink'])
    fr.paste(pim, (2, 2))
    im.paste(Image.blend(base, fr, al) if al < 1 else fr, (x0 - 2, y0 - 2))

def draw_inset_title(D, t):
    al = inset_alpha(t)
    if al <= 0: return
    x0, y0, s = INSET
    f = font(40); s_ = "ON YOUR SKIN"
    top = f.getbbox(s_)[1]
    D.text(((x0 - 1) * SC, (y0 - 3) * SC - 40 - top), s_, font=f, fill=mix(P['bg'], hx('#f6dcc0'), al), stroke_width=5,
           stroke_fill=P['ink'])

# ============================== shared drawing ==============================
def vcell(d, X, Y, r, c):
    if r < 1.3:
        d.rectangle([X - 1, Y - 1, X, Y], fill=c); return
    d.ellipse([X - r, Y - r * 0.75, X + r, Y + r * 0.75], fill=mix(c, P['ink'], 0.2))
    if r * 0.75 > 1.2: d.ellipse([X - r + 1, Y - r * 0.75 + 1, X + r - 1, Y + r * 0.75 - 1], fill=c)
    if r >= 2.4: d.point((X - 1, Y - 1), mix(c, (255, 255, 255), 0.35))

def rbc_draw(d, X, Y, r, shade=0.0, swell=0.0, sq=1.0):
    """red blood cell at canvas (X, Y), radius r px: biconcave disc (dark rim, red body, darker dimple, top-left rim
    highlight); shade darkens (pooled blood ages), swell 0..1 = rounding into a ball before it bursts"""
    if r < 2.2:
        vcell(d, X, Y, r, mix(K['rbc'], K['rbcK'], shade)); return
    body = mix(mix(K['rbc'], hx('#e8806a'), swell), K['rbcK'], shade * 0.7)
    edge = mix(K['rbcK'], hx('#5a1018'), shade)
    rx, ry = r * (1 + 0.15 * swell), r * (0.92 + 0.2 * swell) * sq
    ry = max(ry, 1.2)
    d.ellipse([X - rx, Y - ry, X + rx, Y + ry], fill=edge)
    if ry >= 1.6: d.ellipse([X - rx + 1, Y - ry + 1, X + rx - 1, Y + ry - 1], fill=body)
    else: d.line([X - rx + 1, Y, X + rx - 1, Y], fill=body)
    if r >= 3.5:
        d.arc([X - rx + 1, Y - ry + 1, X + rx - 1, Y + ry - 1], 190, 280, fill=mix(K['rbcH'], body, shade + 0.3 * swell),
              width=max(1, int(r / 5)))
        k = 0.42 * (1 - swell)
        if k > 0.08:
            d.ellipse([X - rx * k + 0.6, Y - ry * k + 0.6, X + rx * k + 0.6, Y + ry * k + 0.6], fill=mix(mix(K['rbcD'], body, swell), K['rbcK'], shade * 0.5))
    elif r >= 2.6:
        d.point((X - 1, Y - 1), mix(K['rbcH'], body, shade))

def dye_speck(d, X, Y, c, s=1.0):
    """haemoglobin speck: a small bright dot with a darker lower-right rim (2 px, 3 px when zoomed in)"""
    X, Y = int(X), int(Y)
    if s >= 3.0:                                                        # big speck (the labelled cloud, pushed in)
        d.rectangle([X - 2, Y - 2, X + 2, Y + 2], fill=mix(c, P['ink'], 0.45)); d.rectangle([X - 2, Y - 2, X + 1, Y + 1], fill=c)
        d.rectangle([X - 2, Y - 2, X - 1, Y - 1], fill=mix(c, (255, 255, 255), 0.4))
    elif s >= 1.5:
        d.rectangle([X - 1, Y - 1, X + 1, Y + 1], fill=mix(c, P['ink'], 0.4)); d.rectangle([X - 1, Y - 1, X, Y], fill=c)
        d.point((X - 1, Y - 1), mix(c, (255, 255, 255), 0.35))
    else:
        d.rectangle([X, Y, X + 1, Y + 1], fill=mix(c, P['ink'], 0.4)); d.point((X, Y), c)

# ============================== SH coords: the shin cutaway (brief sec. 2) ==============================
SURF = 140.0
PAPW, PAP0 = 20.0, 8.0
def sh_surf(X): return SURF + 0.5 * np.sin(np.asarray(X) * 0.31) + 0.35 * np.sin(np.asarray(X) * 0.83)
def sh_yd(X):
    b = ((1 + np.cos(2 * np.pi * (np.asarray(X, float) - PAP0) / PAPW)) / 2) ** 3
    return 165.0 - 7.0 * b
Y_CORN, Y_GRAN = 145.0, 149.5
def cap_y(X): return 257.0 + 1.5 * np.sin(np.asarray(X, float) / 23.0)
CAP_R = 4.2                                                    # capillary half-width (wall ~1)
def fat_top(X): return 263.0 + 1.4 * np.sin(np.asarray(X, float) / 17.0)
def peri_top(X): return 338.0 + 1.2 * np.sin(np.asarray(X, float) / 29.0)
PAPS = [PAP0 + PAPW * k for k in range(-1, 16)]
LOOP_TOP, LOOP_BASE = 160.0, 182.0
def plexus_y(X): return 182.0 + 1.2 * np.sin(np.asarray(X) / 17.0)
CRACK_X = 150.0
CRACK = (CRACK_X, float(cap_y(CRACK_X)) + CAP_R)
T_HIT_SH, T_CRACK, T_SEAL = 6.6, 7.3, 12.5

def sh_ripple(X, Y, t):
    if not (T_HIT_SH <= t < T_HIT_SH + 0.45): return None
    u = t - T_HIT_SH
    A = 5.0 * math.sin(2 * math.pi * u / 0.3) * math.exp(-u * 7)
    return A * np.sin(np.pi * np.clip((Y - 136) / 230, 0, 1)) * (1 + 0.25 * np.sin(X * 0.05))

_SHC = {}
def sh_static(v, rip=None):
    """static shin tissue for camera v (any zoom): epidermis strata, dermis (papillary/reticular collagen, fibroblasts,
    elastic fibres, nerve, follicle, sweat coil, vessels), fat lobules (adipocytes with signet nuclei, septa with vessels),
    periosteum (fibrous + cambium), cortical tibia (osteons with lamellae, canals, lacunae)"""
    key = (round(v.z, 4), round(v.c[0], 3), round(v.c[1], 3))
    if rip is None and key in _SHC: return _SHC[key]
    X = v.WX; Y = v.WY if rip is None else v.WY + rip; z = v.z
    a = np.empty((LH, LW, 3), np.uint8); a[:] = P['bg']
    ys = sh_surf(X); ydx = sh_yd(X); ft = fat_top(X); pt = peri_top(X); bt = pt + 7.0
    corn = (Y >= ys) & (Y < Y_CORN); gran = (Y >= Y_CORN) & (Y < Y_GRAN)
    bas = (Y >= ydx - 5) & (Y < ydx); spin = (Y >= Y_GRAN) & (Y < ydx - 5)
    derm = (Y >= ydx) & (Y < ft); fat = (Y >= ft) & (Y < pt); peri = (Y >= pt) & (Y < bt); bone = Y >= bt
    # ---- dermis: papillary (fine loose collagen) vs reticular (woven bundles), fibroblasts, elastic fibres
    u = np.clip((Y - ydx) / 100.0, 0, 1)
    pap = derm & (Y < ydx + 16)
    vD = 0.82 - 0.5 * u + 0.07 * np.sin(X * 0.21 + 2 * np.sin(Y * 0.07)) * np.sin(Y * 0.3) + 0.08 * pap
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
    blend_px(a, ret & (bv >= 0.32) & (bv < 0.42), DERM_R[0], 0.35)
    el = derm & (np.abs(np.sin(X * 0.21 + Y * 0.07 + 2 * np.sin(Y * 0.05))) < 0.025)
    a[el] = mix(DERM_R[0], DERM_R[1], 0.5)
    fbc = Cells(X, Y, z, (9.0, 7.0), seed=41.0)
    fb = derm & ((fbc.rx / 1.9) ** 2 + (fbc.ry / 0.7) ** 2 < 1) & (fbc.h > 0.45)
    blend_px(a, fb, hx('#8a3a44'), 0.6)
    # ---- fat: adipocytes (any-zoom Cells: domed pale lipid, thin wall, flattened signet nucleus) + lobule septa
    fc = Cells(X, Y, z, (17.0, 14.0), seed=51.0)
    ins = fat & fc.inside(0.045)
    vF = fc.dome(light=(-0.6, -0.5), k=0.24, base=0.7, rim=0.32, var=0.1, inset=0.045)
    paint(a, ins, FAT_R, vF)
    a[fat & ~ins] = FAT_R[0]
    ang = np.arctan2(fc.ny, fc.nx); tha = fc.h * 6.283
    sig = fat & (fc.gap > 0.045) & (fc.gap < 0.045 + max(0.05, 1.3 / (14 * z))) & (np.cos(ang - tha) > 0.88)
    a[sig] = hx('#7a5a30')
    gl = ins & (((fc.nx + 0.38) / 0.16) ** 2 + ((fc.ny + 0.42) / 0.1) ** 2 < 1)
    a[gl] = hx('#fff8dc')
    lc = Cells(X, Y, z, (70.0, 46.0), seed=57.0)
    sw = max(1.7 / 46.0, 1.0 / (46.0 * z))
    sep = fat & (lc.gap < sw)
    a[sep] = K['sept']; a[sep & (lc.gap < sw * 0.35)] = K['septD']
    sv = sep & (np.abs(lc.gap - sw * 0.55) < max(0.004, 0.45 / (46.0 * z))) & (lc.h > 0.4)
    a[sv] = K['rbcD']
    # ---- periosteum: fibrous outer layer (wavy fibres) + cambium (a row of small cells); then the tibia cortex
    pf = peri & (Y < pt + 3.6)
    paint(a, pf, PERI_R, 0.55 + 0.2 * np.sin(X * 0.5 + 3 * np.sin(Y * 0.9) + Y * 1.3))
    a[pf & (np.abs(np.sin(X * 0.45 + 2.5 * np.sin(Y * 0.8) + Y * 1.7)) < 0.12)] = PERI_R[4]
    cam_ = peri & ~pf
    cc = Cells(X, Y, z, (4.5, 3.2), seed=63.0)
    cc.paint(a, cam_, PERI_R, base=0.5, k=0.25, rim=0.2, border_px=0.8)
    nm, q, _, _ = cc.nucleus(r=(0.45, 0.35))
    a[cam_ & nm] = hx('#9a7a5a')
    a[(Y >= pt) & (Y < pt + max(0.5, 1.0 / z))] = PERI_R[0]
    oc = Cells(X, Y, z, (24.0, 19.0), seed=61.0, jit=0.6)
    rr_ = np.hypot(oc.rx, oc.ry)
    vb = 0.62 + 0.18 * (-0.5 * oc.nx - 0.4 * oc.ny) + 0.06 * (oc.h - 0.5)
    paint(a, bone, BONE_R, vb)
    ost = bone & (oc.d1 < 0.46)
    lam = ost & (np.sin(rr_ * 2.4) > (0.72 if z < 2 else 0.6))
    a[lam] = BONE_R[2]
    inter = bone & ~ost & (np.abs(np.sin(Y * 1.3 + 0.8 * np.sin(X * 0.2))) < 0.18)
    a[inter] = BONE_R[2]
    a[bone & oc.border(0.8)] = hx('#b4a27e')
    lac = bone & speckle(X, Y, 2.8, 66.0, 0.4, 0.17) & (rr_ > 2.2)
    a[lac] = hx('#8a7a5a')
    can = bone & (rr_ < 1.7)
    a[can] = hx('#7a4a3a'); a[bone & (rr_ < 0.8)] = hx('#c9404a')
    dimm(a, bone, 0.86)
    # ---- epidermis: corneum bricks, granular flat cells, spinous polygon cells (Cells), basal columnar row
    gxb = X / 5.0
    ixb = np.floor(gxb); frb = gxb - ixb; hgt = ydx - Y
    vB = 0.62 - 0.25 * (frb - 0.5) - 0.12 * (hgt / 5.0) + 0.12 * (hsh(ixb, 7.0, 11.0) - 0.5)
    paint(a, bas, BAS_R, vB)
    a[bas & (np.abs(frb - 0.5) > 0.5 - max(0.04, 0.8 / (5 * z)))] = BAS_R[0]
    bnuc = bas & (((frb - 0.5) * 5.0 / 1.4) ** 2 + ((hgt - 2.2) / 1.6) ** 2 < 1)
    a[bnuc] = NUC_R[2]; a[bnuc & (frb < 0.5)] = NUC_R[3]
    sc = Cells(X, Y, z, (7.0, 5.2), seed=21.0)
    sc.paint(a, spin, SPIN_R, base=0.64, k=0.3, rim=0.22, border_px=0.8)
    snm, sq_, sdx, sdy = sc.nucleus(off=(-0.15, -0.1), r=(0.42, 0.34), lump=0.18)
    sn = spin & snm
    paint(a, sn, NUC_R, 0.62 - 0.4 * (sdx + sdy) - 0.2 * sq_)
    if z >= 3:
        chrom = sn & speckle(X, Y, 0.7, 91.0, 0.45, 0.28)
        a[chrom] = NUC_R[1]
    g1, ggp, gkx, gky, grx, gry = vor2(X / 12.0, (Y - Y_CORN) / 2.25, 31.0, jit=0.6)
    gwrx, gwry = grx * 12.0, gry * 2.25
    paint(a, gran, GRAN_R, 0.62 - 0.3 * (gwrx / 6 + gwry / 1.1) + 0.1 * (hsh(gkx, gky, 9.0) - 0.5))
    a[gran & (ggp < max(0.03, 0.75 / (4.5 * z)))] = GRAN_R[0]
    a[gran & speckle(X, Y, 1.1, 71.0, 0.3, 0.25)] = hx('#8a4a52')
    rr2 = (Y - ys) / 1.25; row = np.floor(rr2); fr_ = rr2 - row
    bx = (X + 7.3 * row + 4 * hsh(row, 2.0, 3.0)) / 14.0; bi = np.floor(bx); fb_ = bx - bi
    paint(a, corn, CORN_R, 0.72 - 0.08 * row + 0.2 * (hsh(bi, row, 1.0) - 0.5) - 0.25 * (fr_ - 0.5))
    a[corn & ((fr_ < max(0.14, 0.5 / (1.25 * z))) | (fb_ < max(0.02, 0.6 / (14 * z))))] = CORN_R[0]
    im = Image.fromarray(a)
    _sh_extras(im, v, derm, fat)
    a = np.array(im)
    S = dict(base=a, X=X, Y=Y, derm=derm, fat=fat, epi=corn | gran | spin | bas, bone=bone, peri=peri, ydx=ydx, ft=ft,
             fgap=fc.gap, ys=ys)
    if rip is None:
        if len(_SHC) > 3: _SHC.clear()
        _SHC[key] = S
    return S

def _tube_pts(v, pts, step=0.6):
    return [v.T(q) for q in densify(pts, step)]

def _sh_extras(im, v, derm, fat):
    """static neighbours: hair follicle + oil gland, coiled sweat gland, pain nerve with free endings, superficial plexus,
    deep arteriole / venule pair (cells flow in sh_dynamic)"""
    d = ImageDraw.Draw(im); z = v.z; T = v.T
    W_ = lambda w: max(1, int(round(w * z)))
    a0 = np.array(im)
    lay = im.copy(); dl = ImageDraw.Draw(lay)
    pts = [T((x, float(plexus_y(x)))) for x in np.arange(-60, 340, 1.5)]
    dl.line(pts, fill=K['rbcK'], width=W_(3.0)); dl.line(pts, fill=K['rbcD'], width=W_(1.9))
    for yy, rad, cw, cl in ((236.0, 2.2, hx('#6a1420'), K['rbc']), (244.5, 2.8, hx('#3a0a12'), K['rbcK'])):
        pts = [T((x, yy + 1.2 * math.sin(x / 23.0))) for x in np.arange(-60, 340, 2.0)]
        dl.line(pts, fill=cw, width=W_(2 * rad + 0.8)); dl.line(pts, fill=cl, width=W_(2 * rad - 0.4))
        if z >= 1.0: dl.line([(x, y - rad * z * 0.45) for x, y in pts], fill=mix(cl, (255, 255, 255), 0.25), width=1)
    pts = [T((x, 214 + 4 * math.sin(x / 31.0))) for x in np.arange(-60, 340, 1.5)]
    dl.line(pts, fill=K['nerveD'], width=W_(2.8)); dl.line(pts, fill=K['nerve'], width=W_(1.8))
    for xn in (72.0, 132.0, 196.0):
        ytop = float(sh_yd(xn)) - 2.0
        path = [(xn, 214 + 4 * math.sin(xn / 31.0)), (xn + 4, 196), (xn - 2, 178), (xn + 1, ytop + 4)]
        pp = _tube_pts(v, smooth_path(path, 6).pts)
        dl.line(pp, fill=K['nerve'], width=W_(0.7), joint="curve")
        for dx_ in (-2.2, 2.2):
            dl.line([T((xn + 1, ytop + 4)), T((xn + 1 + dx_ * 0.5, ytop + 2)), T((xn + 1 + dx_, ytop))], fill=K['nerve'], width=W_(0.5))
    xs0 = 232.0                                                            # sweat duct + coil
    ep = [(xs0 + 2.0 * math.sin(k * 1.05), 140.5 + k * 1.4) for k in range(18)]
    dm = [(xs0 + 1.5 * math.sin(yy / 9.0) - (yy - 165) * 0.05, yy) for yy in np.arange(165, 232, 2.0)]
    coil = [(226 + 7 * math.cos(a_) + 2.2 * math.cos(a_ * 3.1), 238 + 5 * math.sin(a_) + 1.8 * math.sin(a_ * 2.3)) for a_ in np.arange(0, 6 * math.pi, 0.25)]
    for seg in (ep, dm, coil):
        pp = _tube_pts(v, seg)
        dl.line(pp, fill=K['ductD'], width=W_(2.6), joint="curve"); dl.line(pp, fill=K['duct'], width=W_(1.7), joint="curve")
    sx, sy, bx, by = 40.0, 140.0, 22.0, 236.0                               # hair follicle, oil gland
    dx_, dy_ = bx - sx, by - sy; L = math.hypot(dx_, dy_); ux, uy = dx_ / L, dy_ / L
    sheath = _tube_pts(v, [(sx, sy - 1), (bx, by)])
    dl.line(sheath, fill=hx('#b89078'), width=W_(11.0)); dl.line(sheath, fill=hx('#e8cbb2'), width=W_(9.5))
    dl.line(sheath, fill=K['foll'], width=W_(7.0)); dl.line(sheath, fill=hx('#e0b89c'), width=W_(4.0))
    X_, Y_ = T((bx, by)); r = 6.5 * z
    dl.ellipse([X_ - r, Y_ - r * 0.85, X_ + r, Y_ + r * 0.85], fill=hx('#d8b090'), outline=hx('#a8806a'))
    dl.ellipse([X_ - r * 0.45, Y_ - r * 0.1, X_ + r * 0.45, Y_ + r * 0.75], fill=hx('#c0605a'))
    shaft = _tube_pts(v, [(sx - ux * 14, sy - uy * 14), (bx - ux * 3, by - uy * 3)])
    dl.line(shaft, fill=hx('#3a2418'), width=W_(2.6)); dl.line(shaft, fill=K['hair'], width=W_(1.8))
    gx_, gy_ = sx + ux * 44 + 9, sy + uy * 44
    for ox, oy, rr in ((0, 0, 4.0), (4.0, 3.0, 3.4), (-1, 5.5, 3.6)):
        X_, Y_ = T((gx_ + ox, gy_ + oy)); r = rr * z
        dl.ellipse([X_ - r, Y_ - r, X_ + r, Y_ + r], fill=hx('#c8a058'), outline=hx('#9a7a3a'))
        dl.ellipse([X_ - r * 0.8, Y_ - r * 0.8, X_ + r * 0.6, Y_ + r * 0.6], fill=K['duct'])
    la = np.array(lay)
    mm = (derm | fat) & (la != a0).any(2)
    a0[mm] = la[mm]
    im.paste(Image.fromarray(a0))

def loop_path(xp, w=1.0):
    s = 1.1 * w
    top = LOOP_TOP + s
    pts = [(xp - s, LOOP_BASE)] + [(xp - s, yy) for yy in np.arange(LOOP_BASE - 2, top, -2.0)]
    pts += [(xp - s * math.cos(a_), top - s * math.sin(a_)) for a_ in np.linspace(0, math.pi, 9)]
    pts += [(xp + s, yy) for yy in np.arange(top, LOOP_BASE + 0.1, 2.0)]
    return Path(densify(pts, 0.5))

# ---- the pooled blood (brief: thin fat + lower dermis, along the septa, a flat sheet over the periosteum; ragged) ----
PUD_E = [(149.0, 268.0, 15.0, 7.0), (154.0, 287.0, 17.0, 13.0), (159.0, 311.0, 21.0, 13.0), (158.0, 333.0, 34.0, 5.5),
         (143.0, 254.0, 11.0, 3.8), (171.0, 300.0, 9.0, 12.0)]
def pud_q(X, Y):
    X = np.asarray(X, float); Y = np.asarray(Y, float)
    q = np.full(np.broadcast(X, Y).shape, 9.0)
    for cx, cy, rx, ry in PUD_E: q = np.minimum(q, np.hypot((X - cx) / rx, (Y - cy) / ry))
    return q * (1 + 0.16 * np.sin(X * 0.37 + Y * 0.21) + 0.09 * np.sin(X * 0.9 - Y * 0.6))

def pud_grow(t):
    if t < 7.8: return 0.0
    if t < 17.0: return 1.05 * ease((t - 7.8) / 3.8)
    return 1.05 - 0.3 * ease((t - 17.5) / 3.5)

def _gen_pud():
    rr = random.Random(8)
    out = []
    tries = 0
    while len(out) < 150 and tries < 20000:
        tries += 1
        x, y = rr.uniform(108, 205), rr.uniform(248, 342)
        q = float(pud_q(x, y))
        if q > 0.97: continue
        if y < float(cap_y(x)) + CAP_R + 1.5 and y > float(cap_y(x)) - CAP_R - 1.5: continue
        if y > float(peri_top(x)) - 1.0: continue
        if any(math.hypot(x - o[0], y - o[1]) < 3.6 for o in out): continue
        out.append((x, y, q, rr.uniform(0, 6.28), rr.random()))
    return out
PUD = _gen_pud()                                                     # (x, y, q, phase, hash)

def pud_arrive(c): return 8.15 + 3.4 * c[2]

def _nearest(px, py, excl=()):
    return min((i for i in range(len(PUD)) if i not in excl), key=lambda i: (PUD[i][0] - px) ** 2 + (PUD[i][1] - py) ** 2)
BURSTS = []
for _px, _py, _ts in ((172.0, 297.0, 13.15), (178.0, 310.0, 14.25), (163.0, 312.0, 14.85), (175.0, 287.0, 15.45),
                      (166.0, 322.0, 15.9)):
    BURSTS.append((_nearest(_px, _py, [b[0] for b in BURSTS]), _ts))
BURST_IDX = {b[0]: b[1] for b in BURSTS}
SWELL = 0.55
def burst_state(i, t):
    """(swell 0..1, popped?) for puddle cell i"""
    ts = BURST_IDX.get(i)
    if ts is None: return 0.0, False
    if t < ts: return 0.0, False
    if t < ts + SWELL: return ease((t - ts) / SWELL), False
    return 1.0, True

# background bursts (unlabelled) through the crew beat: the dye cloud that the clean-up cells sip
for _k, _i in enumerate(sorted(range(len(PUD)), key=lambda i: hsh(i, 3.0, 5.0))[:18]):
    if _i not in BURST_IDX: BURST_IDX[_i] = 15.4 + 0.22 * _k

def dye_cloud(i, t):
    """speck clusters of burst cell i: list of (x, y) world + colour; spreads ~8 world units, then drifts and ages"""
    ts = BURST_IDX[i] + SWELL
    u = t - ts
    if u < 0: return [], None
    x0, y0 = PUD[i][0], PUD[i][1]
    rr = random.Random(100 + i)
    pts = []
    big = 1.5 if i == BURSTS[0][0] else 1.0
    for k in range(8 if big == 1.0 else 11):
        ang = rr.uniform(0, 6.283); dist = rr.uniform(3.0, 8.5) * big
        e = ease(min(1.0, u / 0.8))
        cx = x0 + math.cos(ang) * dist * e + 0.6 * math.sin(t * 0.8 + k)
        cy = y0 + math.sin(ang) * dist * e + 0.5 * math.cos(t * 0.7 + k * 1.3)
        for j in range(rr.randint(3, 5)):
            pts.append((cx + rr.uniform(-1.1, 1.1), cy + rr.uniform(-1.1, 1.1), k))
    age = ease((u - (1.3 if big > 1 else 0.6)) / 1.5)
    col = mix(mix(K['dye'], K['dyeO'], age), K['dyeO2'], max(0.0, age - 0.5))
    return pts, col

# ---- clean-up cells (beat 4): enter through the wall (dumbbell), grow ruffles, crawl, swallow, fill up ----
MACS = [dict(x0=147.0, ent=(17.2, 18.45), path=[(18.45, (147.0, 270.0)), (19.1, (148.0, 281.0)), (21.0, (147.0, 284.0))],
             R=6.3, seed=1.0, eat=(19.2, (146.0, 291.0)), sip=19.9),
        dict(x0=161.0, ent=(18.55, 19.75), path=[(19.75, (161.0, 271.0)), (20.3, (167.0, 290.0)), (21.0, (169.0, 294.0))],
             R=6.0, seed=2.3, eat=(20.35, (167.0, 299.0)), sip=20.5),
        dict(x0=None, ent=None, path=[(16.0, (121.0, 300.0)), (19.2, (131.0, 305.0)), (21.0, (133.0, 306.0))],
             R=6.1, seed=3.7, eat=(19.4, (138.0, 309.0)), sip=20.0)]
for _m in MACS: _m['eat_i'] = None
_taken = set(BURST_IDX)
for _m in MACS:
    _m['eat_i'] = _nearest(*_m['eat'][1], excl=_taken); _taken.add(_m['eat_i'])
EATEN = {m['eat_i']: m for m in MACS}

def mac_pos(m, t):
    P_ = m['path']
    if t <= P_[0][0]: return P_[0][1]
    for (t0, p0), (t1, p1) in zip(P_, P_[1:]):
        if t0 <= t <= t1:
            u = eio((t - t0) / (t1 - t0)); return (lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u))
    return P_[-1][1]

def draw_macro(a, v, cx, cy, R, t, seed, grow=1.0, reach=None, stuffed=0.0, vac=(), squeeze=None, lobed=False):
    """clean-up cell at world (cx, cy), radius R: ruffled edge with short pseudopods and an optional long one, domed
    warm-cream shading (never lilac), off-centre bean nucleus, vesicles (fill dark red as it eats, gold iron granules later)"""
    z = v.z
    X0, Y0 = v.T((cx - R * 2.6, cy - R * 2.6)); X1, Y1 = v.T((cx + R * 2.6, cy + R * 2.6))
    x0, x1 = max(0, int(X0)), min(LW, int(X1) + 1); y0, y1 = max(0, int(Y0)), min(LH, int(Y1) + 1)
    if x1 <= x0 or y1 <= y0: return
    WX, WY = v.WX[y0:y1, x0:x1], v.WY[y0:y1, x0:x1]
    sub = a[y0:y1, x0:x1]
    dx, dy = WX - cx, WY - cy
    r = np.hypot(dx, dy); th = np.arctan2(dy, dx)
    ph = seed * 1.7
    if squeeze is not None:                                            # dumbbell through the vessel wall
        f, wy = squeeze
        ri, ro = R * math.sqrt(max(0.05, 1 - f)), R * math.sqrt(max(0.05, f))
        ci, co = wy - ri * 0.75, wy + ro * 0.75
        ins = (np.hypot(dx, WY - ci) < ri) | (np.hypot(dx, WY - co) < ro) | ((np.abs(dx) < R * 0.32) & (WY > ci) & (WY < co))
        s = np.clip(np.minimum(np.hypot(dx, WY - ci) / max(ri, 0.1), np.hypot(dx, WY - co) / max(ro, 0.1)), 0, 1.2)
        Rt = None
    else:
        Rt = R * (1 + grow * (0.07 * np.sin(5 * th + ph + 1.1 * t) + 0.05 * np.sin(9 * th + 2 * ph - 1.7 * t)
                              + 0.035 * np.sin(14 * th + ph * 3 + 2.4 * t)))
        for k in range(6):
            thk = ph * 2.3 + k * 1.05 + 0.2 * math.sin(t * 0.7 + k)
            Lk = grow * R * (0.1 + 0.12 * (0.5 + 0.5 * math.sin(t * 1.3 + k * 2.1)))
            Rt = Rt + Lk * np.exp(-(wrap(th - thk) / 0.32) ** 2)
        if reach is not None:                                           # a broad, short lobe (a thin tail read as a speech bubble)
            ang, L = reach
            Rt = Rt + 0.55 * L * np.exp(-(wrap(th - ang) / 0.5) ** 2)
        ins = r < Rt
        s = r / Rt
    if not ins.any(): return
    vv = 0.62 - 0.3 * (dx * 0.6 + dy * 0.5) / (R * 1.2) + 0.12 * (1 - np.clip(s, 0, 1) ** 2) - 0.3 * np.clip((s - 0.84) / 0.16, 0, 1)
    paint(sub, ins, MAC_R, vv, (y0, x0))
    edge = ins & ~erode_s(ins)
    sub[edge] = MAC_R[0]
    if Rt is not None:
        ruf = ins & (s > 0.7) & (s < 0.86) & (np.sin(th * 16 + ph + t * 1.5) > 0.86)
        sub[ruf] = MAC_R[4]
    nr = R * (0.55 if lobed else 0.42)
    nox, noy = cx + math.cos(ph) * R * 0.25, cy + math.sin(ph) * R * 0.22
    if squeeze is not None:                                             # nucleus rides in the lower (outside) lobe
        nox, noy = cx + R * 0.12, co + ro * 0.15
    ux, uy = WX - nox, WY - noy
    ca, sa = math.cos(ph + 1.2), math.sin(ph + 1.2)
    px_, py_ = ux * ca + uy * sa, -ux * sa + uy * ca
    bean = ((px_ / nr) ** 2 + (py_ / (nr * 0.7)) ** 2 < 1) & ~(np.hypot(px_, py_ - nr * 0.78) < nr * 0.48) & ins
    if lobed: bean &= ~(np.hypot(px_ - nr * 0.1, py_ + nr * 0.85) < nr * 0.35)
    paint(sub, bean, ramp('#6a4a30', '#8a6a48', '#a08058', '#b59470', '#c8a880'), 0.62 - 0.4 * (ux * 0.6 + uy * 0.5) / nr, (y0, x0))
    sub[bean & ~erode_s(bean)] = K['macND']
    dots = bean & (np.hypot(px_ + nr * 0.3, py_ - nr * 0.05) < max(0.35, 0.6 / z) + 0.15 * nr * 0.2)
    sub[dots] = K['macDot']
    nves = 0 if (squeeze is not None or grow < 0.6) else 3              # no dots on round / squeezing cells (read as faces)
    for j in range(nves):                                               # vesicles: an uneven row on the far side from the
        aj = ph + math.pi + (j - 1) * 0.55 + 0.05 * math.sin(0.4 * t)   # nucleus (never two-above-one)
        rad = R * (0.62, 0.38, 0.55)[j]
        vx, vy = cx + math.cos(aj) * rad, cy + math.sin(aj) * rad
        rv = R * (0.13, 0.1, 0.16)[j]
        dv = np.hypot(WX - vx, WY - vy)
        vin = (dv < rv) & ins & ~bean
        fill = mix(hx('#f6ead0'), K['rbcD'] if j % 2 == 0 else K['rbcK'], min(1.0, stuffed * (1.3 - 0.25 * j)))
        sub[vin] = fill
        sub[vin & (dv > rv - max(0.5, 0.9 / z))] = K['vesE']
        sub[vin & (WX - vx < -rv * 0.3) & (WY - vy < -rv * 0.3) & (dv > rv * 0.45)] = K['vesR'] if stuffed < 0.5 else mix(K['rbcD'], K['rbcH'], 0.5)
    for vx_, vy_, rv in vac:                                            # swallowed red cells in clear round vacuoles
        vx, vy = cx + vx_, cy + vy_
        dv = np.hypot(WX - vx, WY - vy)
        vin = (dv < rv) & ins
        sub[vin] = hx('#f6ead0')
        sub[vin & (dv > rv - max(0.5, 1.0 / z))] = K['vesE']
        cin = vin & (dv < rv * 0.68)
        paint(sub, cin, HAEM_R, 0.5 - 0.4 * ((WX - vx) * 0.6 + (WY - vy) * 0.5) / rv, (y0, x0))
        sub[cin & (dv < rv * 0.25)] = K['rbcD']
    if stuffed > 0.6:
        gr = ins & ~bean & speckle(WX, WY, 1.4, 77.0 + seed, 0.35 * (stuffed - 0.6) / 0.4, 0.24) & (s < 0.8)
        sub[gr] = K['ironM']

# ============================== SH dynamic layers ==============================
def sh_dynamic(S, v, st):
    """per-frame layers on the static tissue: loop + plexus flow, the boundary capillary (crack, flash, seal), the pooled
    blood (fluid + cells, aging darker), burst cells and dye clouds, clean-up cells, the 'lid' rim"""
    t, z = st['t'], v.z
    a = S['base'].copy()
    X, Y = S['X'], S['Y']
    X0 = v.c[0] - (LW / 2) / z - 8; X1 = v.c[0] + (LW / 2) / z + 8
    rcell = max(1.0, 0.95 * z)
    # ---- capillary loops in the papillae + superficial plexus cells (clipped to the dermis)
    im = Image.fromarray(a); lay = im.copy(); dl = ImageDraw.Draw(lay)
    for i, xp in enumerate(PAPS):
        if not (X0 < xp < X1): continue
        P_ = loop_path(xp)
        pts = [v.T(q) for q in P_.pts]; hlf = len(pts) // 2
        dl.line(pts, fill=K['rbcK'], width=max(1, int(round(2.0 * z))), joint="curve")
        dl.line(pts[:hlf + 1], fill=hx('#b83040'), width=max(1, int(round(1.1 * z))), joint="curve")
        dl.line(pts[hlf:], fill=hx('#8a2232'), width=max(1, int(round(1.1 * z))), joint="curve")
        for k in range(3):
            s_ = (k * P_.L / 3 + t * 14 + i * 5.3) % P_.L
            Xc, Yc = v.T(P_.at(s_)); vcell(dl, Xc, Yc, rcell * 0.9, mix(K['rbcB'], hx('#8a2030'), s_ / P_.L))
    for k in range(52):
        x = (k * 8.1 + t * 16) % 400 - 60
        if not (X0 < x < X1): continue
        Xc, Yc = v.T((x, float(plexus_y(x)) + 0.4 * math.sin(k * 1.7))); vcell(dl, Xc, Yc, rcell * 0.9, mix(K['rbcD'], K['rbcB'], 0.5 + 0.5 * math.sin(k * 1.3)))
    for yfun, sp, c0, c1, r_ in ((lambda x: 236.0 + 1.2 * math.sin(x / 23.0), 24.0, K['rbc'], K['rbcB'], rcell),
                                 (lambda x: 244.5 + 1.2 * math.sin(x / 23.0), -11.0, hx('#5a1420'), hx('#a02838'), rcell * 1.15)):
        for k in range(48):
            x = (k * 8.3 + t * sp) % 400 - 60
            if not (X0 < x < X1): continue
            Xc, Yc = v.T((x, yfun(x) + 0.4 * math.sin(k * 1.7))); vcell(dl, Xc, Yc, r_, mix(c0, c1, 0.5 + 0.5 * math.sin(k * 1.3)))
    la = np.array(lay); mm = S['derm'] & (la != a).any(2); a[mm] = la[mm]
    # ---- the boundary capillary: wall rim + endothelial nuclei, plasma, red cells in single file; the crack
    cy_ = cap_y(X); dd = Y - cy_; ad = np.abs(dd)
    tube = (ad < CAP_R) & (Y > S['ydx'] + 2)
    wt = max(0.5, 0.9 / z) + 0.45
    lumen = tube & (ad < CAP_R - wt)
    wall = tube & ~lumen
    crack = st.get('crack', 0.0)
    notch = (np.abs(X - CRACK_X) < (2.6 + 0.9 * np.sin(Y * 3.1) ** 2) * crack) & (dd > -0.3) & tube & (ad > CAP_R - wt - 0.6)
    a[lumen] = mix(K['plasma'], P['bg'], 0.15)
    a[wall] = K['wallR']; a[tube & (ad > CAP_R - max(0.45, 0.7 / z))] = K['wallL']
    en = wall & (dd < 0) & ((((X + 9) % 18.0) - 9) ** 2 / 9.0 + (dd + CAP_R - 1.1) ** 2 / 0.5 < 1)
    a[en] = K['wallN']
    if crack > 0:
        fl = st.get('crack_flash', 0.0)
        if fl > 0:
            a[notch] = (255, 255, 255)
            ring = (np.hypot(X - CRACK_X, (Y - CRACK[1]) * 1.4) - (3.5 + 6 * fl)) ** 2 < 0.6
            a[ring] = (255, 255, 255)
        else:
            a[notch] = hx('#3a1218') if st.get('seal', 0.0) <= 0 else mix(hx('#3a1218'), K['plug'], st['seal'])
    for gx_, gw in st.get('gaps', ()):                                  # the wall parts where a cell squeezes out
        if gw > 0.2:
            gm = (np.abs(X - gx_) < gw) & tube & (dd > 0) & ~lumen
            a[gm] = mix(K['plasma'], P['bg'], 0.15)
            a[tube & (dd > 0) & (np.abs(np.abs(X - gx_) - gw) < max(0.45, 0.8 / z))] = K['wallL']
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    lay = im.copy(); dl = ImageDraw.Draw(lay)
    rw = 1.85                                                           # red cell radius in world units (4 world across)
    for k in range(60):
        x = (k * 9.0 + t * 20.0) % 420 - 60
        if not (X0 < x < X1): continue
        Xc, Yc = v.T((x, float(cap_y(x)) + 0.35 * math.sin(k * 2.1)))
        rbc_draw(dl, Xc, Yc, rw * z, sq=0.8 if z > 2.5 else 1.0)
    for mx in st.get('mono_in', ()):                                     # pale cells rolling along the inner wall
        Xc, Yc = v.T((mx, float(cap_y(mx)) + 0.8)); r = 2.9 * z
        dl.ellipse([Xc - r, Yc - r, Xc + r, Yc + r], fill=hx('#efe0c0'), outline=K['macND'])
        dl.ellipse([Xc - r * 0.5, Yc - r * 0.3, Xc + r * 0.3, Yc + r * 0.45], fill=K['macN'])
    la = np.array(lay); a = np.array(im)
    mm = lumen & (la != a).any(2); a[mm] = la[mm]
    # ---- pooled blood: fluid (ragged, ages darker) between the fat cells / along the septa / over the periosteum
    g = st.get('pool', 0.0)
    if g > 0:
        q = pud_q(X, Y)
        age = st.get('age', 0.0)
        widen = np.clip((g - q) * 1.4, 0, 0.35)
        fatm = S['fat'] & (S['fgap'] > 0.045 + widen)
        reg = (q < g) & ~tube & (Y > S['ydx'] + 6) & ~S['bone'] & ~S['peri'] & ~fatm
        ed = reg & (q > g - 0.12)
        core = mix(K['rbcK'], hx('#4a1018'), age)
        mid = mix(K['rbcD'], hx('#6a2024'), age)
        k_ = np.clip((g - q) / 0.35, 0, 1)
        col = np.where((k_ > 0.55)[..., None], np.array(core, float), np.array(mid, float))
        a[reg] = (a[reg] * 0.25 + col[reg] * 0.75).astype(np.uint8)
        blend_px(a, ed, mix(K['mark'], K['rbcD'], age), 0.6)
        blend_px(a, S['fat'] & (q < g) & ~reg & (S['fgap'] < 0.16 + widen), hx('#b04a40'), 0.35)    # fat cell rims stained
        st['_pool_m'] = reg | (S['fat'] & (q < g))
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    # ---- red cells: leaving through the crack (squeezed), then settling in the pool; burst / swallowed states
    if st.get('cells', True) and t >= 7.6:
        lay = im.copy(); dl = ImageDraw.Draw(lay)
        clip = st.get('_pool_m')
        shade = st.get('age', 0.0)
        for i, c in enumerate(PUD):
            ta = pud_arrive(c)
            if t < ta - 0.8: continue
            x, y = c[0], c[1]
            sq = 1.0; inflight = False
            if t < ta:
                u = ease((t - (ta - 0.8)) / 0.8)
                x = lerp(CRACK[0], c[0], u); y = lerp(CRACK[1] - 2.0, c[1], u)
                sq = 0.55 if u < 0.15 else 1.0; inflight = True
            if i in EATEN:
                m = EATEN[i]; te = m['eat'][0]
                if t >= te + 0.6: continue
                if t >= te:
                    mx, my = mac_pos(m, t); u = ease((t - te) / 0.6)
                    x, y = lerp(x, mx + 0.3 * m['R'], u), lerp(y, my + 0.2 * m['R'], u)
            sw, popped = burst_state(i, t)
            if popped: continue
            if st.get('thin', False) and c[4] < 0.5 and i not in EATEN:      # crew: the pool thins out (eaten / burst)
                tv = 17.7 + 3.0 * c[4] / 0.5
                if t >= tv + 0.3: continue
                if t >= tv: sw = -ease((t - tv) / 0.3)
            x += 0.35 * math.sin(t * 0.9 + c[3]); y += 0.3 * math.cos(t * 0.8 + c[3])
            if not (X0 < x < X1): continue
            Xc, Yc = v.T((x, y))
            r = rw * z * (1 + (1.6 if i == BURSTS[0][0] else 0.55) * sw) if sw >= 0 else rw * z * (1 + sw)
            if r < 2.2: vcell(dl, Xc, Yc, r, mix(K['rbc'], K['rbcK'], shade * (0.4 + 0.4 * c[4])))
            else: rbc_draw(dl, Xc, Yc, r, shade=shade * (0.3 + 0.5 * c[4]), swell=max(0.0, sw), sq=sq * (0.85 + 0.15 * c[4]))
        la = np.array(lay); a = np.array(im)
        ch = (la != a).any(2)
        if clip is not None and st.get('clip_cells', False): ch &= clip | (Y < S['ft'])
        a[ch] = la[ch]
        im = Image.fromarray(a); d = ImageDraw.Draw(im)
    # ---- bursts: membrane gives out at one point (ghost ring with a gap), bright-red dye specks spread, then age
    if st.get('bursts', False):
        arr = np.array(im)
        for i, ts in BURSTS:                                            # the dye spills out as a bright haze, then ages
            u = t - ts - SWELL
            if u < 0: continue
            Xc, Yc = v.T((PUD[i][0], PUD[i][1]))
            R = (4.5 + 8.5 * ease(min(1.0, u / 0.9))) * z * (1.35 if i == BURSTS[0][0] else 1.0)
            age = ease((u - 1.3) / 1.5)
            col = np.array(mix(hx('#ff5a48'), hx('#9a4030'), age), float)
            rr = np.hypot(XX - Xc, YY - Yc) / R
            m = (rr < 1) & (BAYF < 0.85 * (1 - rr ** 1.6))
            arr[m] = (arr[m] * 0.45 + col * 0.55).astype(np.uint8)
        im = Image.fromarray(arr); d = ImageDraw.Draw(im)
        for i, ts in BURST_IDX.items():
            u = t - ts - SWELL
            if u < 0: continue
            x0, y0 = PUD[i][0], PUD[i][1]
            Xc, Yc = v.T((x0, y0))
            if u < 0.9 and ts < 16.0:
                main = i == BURSTS[0][0]
                r = rw * z * (2.6 if main else 1.4) * (1 + 0.3 * ease(u / 0.2))
                lay = im.copy(); dl = ImageDraw.Draw(lay)
                gap0 = (PUD[i][3] * 57) % 360
                dl.arc([Xc - r, Yc - r, Xc + r, Yc + r], gap0 + 40, gap0 + 330, fill=hx('#ffd8c8'), width=max(1, int(z * 0.45)))
                if main and u < 0.35:                                   # the pop: a bright shock ring flying out
                    R2 = r * (1.2 + 2.2 * ease(u / 0.35))
                    dl.ellipse([Xc - R2, Yc - R2, Xc + R2, Yc + R2], outline=(255, 250, 235), width=2)
                if u < 2.0 / FPS: dl.ellipse([Xc - r * 0.8, Yc - r * 0.8, Xc + r * 0.8, Yc + r * 0.8], fill=(255, 240, 225))
                la = np.array(lay); ia = np.array(im)
                ch = (la != ia).any(2) & (BAYF < 1 - ease(u / 0.9))
                ia[ch] = la[ch]; im = Image.fromarray(ia); d = ImageDraw.Draw(im)
            pts, col = dye_cloud(i, t)
            if col is None: continue
            eaten = 0.0
            for m in MACS:
                if t > m['sip']: eaten = max(eaten, ease((t - m['sip']) / 1.0))
            for j, (px_, py_, k) in enumerate(pts):
                if eaten > 0 and (k + i) % 3 != 0 and hsh(i, j, 3.0) < eaten: continue
                Xs, Ys = v.T((px_, py_))
                if 0 <= Xs < LW and 0 <= Ys < LH: dye_speck(d, Xs, Ys, col, s=(0.85 if i == BURSTS[0][0] else 0.5) * z)
    # ---- clean-up cells
    a = np.array(im)
    for m in st.get('macs', ()):
        draw_macro(a, v, *m['args'], **m['kw'])
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    # ---- sealed lid: a bright rim along the underside of the epidermis (nothing crosses it)
    lid = st.get('lid', 0.0)
    if lid > 0:
        pts = [v.T((x, float(sh_yd(x)) + 0.6)) for x in np.arange(X0, X1, 0.8)]
        d.line(pts, fill=mix(P['bg'], hx('#fff0d8'), lid), width=max(1, int(round(0.5 * z))))
    hit = st.get('hit', 0.0)
    if hit > 0:                                                        # the bump lands on the surface
        Xc, Yc = v.T((CRACK_X + 6, SURF - 1)); r = 10 + 40 * (1 - hit)
        d.arc([Xc - r, Yc - r * 0.5, Xc + r, Yc + r * 0.5], 180, 360, fill=mix(P['bg'], (255, 255, 255), hit), width=2)
    return im

def sh_frame(v, st):
    rip = sh_ripple(v.WX, v.WY, st['t'])
    S = sh_static(v, rip)
    return sh_dynamic(S, v, st), S

def sh_compose(im, dimf=1.0):
    a = np.array(fade_top(im))
    if dimf < 1:
        m = (a != np.array(P['bg'], np.uint8)).any(2)
        dimm(a, m, dimf)
    return compose(Image.fromarray(a), GRID_A, grid=True)

# ============================== leg bones / muscles / vessels (avatar world; brief sec. 1d table) ==============================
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

LEG_BONES = [((176.0, 358.0), (167.0, 419.0), 8.0, 6.0, 7.5),      # femur shaft (slants in to the knee), condyles
             ((166.5, 428.0), (163.5, 486.0), 8.5, 9.0, 7.0),      # tibia: broad plateau, shaft just under the skin
             ((181.0, 428.0), (181.5, 489.0), 3.8, 3.0, 3.4)]      # fibula: thin, on the outer side
def leg_parts(a, v, legm, t, bright=1.0, muscle=0.7):
    """VR + VL leg (mirror x -> 270-x): calf bulges (behind), tibialis anterior, thigh muscle, vessels, femur head,
    femur, patella, tibia (anterior border just under the skin), fibula (outer, thinner, lower ankle knob)"""
    if not legm.any(): return
    WX, WY = v.WX, v.WY; z = v.z
    for mir in (False, True):
        HX = WX if not mir else 270.0 - WX
        side = legm & (HX >= 135.0)
        if not side.any(): continue
        th = side & (WY > 352) & (WY < 422) & (np.abs(HX - 168) < 20)
        shade4(a, th, ramp('#2a1014', '#4a1e22', '#5a2428', '#6a2a2e', '#7a3234'), 0.5 - 0.3 * (HX - 168) / 20, outline=False)
        for cx_ in (150.0, 184.0):
            cm = side & ((((HX - cx_) / 7.0) ** 2 + ((WY - 443) / 19.0) ** 2) < 1)
            shade4(a, cm, ramp('#200c10', '#3a181c', '#462024', '#52282a', '#5e3032'), 0.5 - 0.3 * (HX - cx_) / 7, outline=False)
        ta = side & (HX > 169) & (HX < 180) & (WY > 432) & (WY < 480 + 4 * np.cos((HX - 174) / 4))
        shade4(a, ta, ramp('#3a1416', '#6a2a2e', '#7a3234', '#8a3a3a', '#a84a46'), 0.55 - 0.35 * (HX - 174) / 5, outline=False)
        a[ta & (np.abs(np.sin(WY * 0.9 + HX * 0.3)) < 0.12)] = hx('#5a2226')
        tend = side & (np.abs(HX - (176 - (WY - 478) * 0.5)) < 0.8) & (WY > 476) & (WY < 494)
        a[tend] = hx('#d9c7a8')
        dimm(a, th | ta | tend | side & (np.hypot(HX - 150, WY - 443) < 20), muscle)
        for p0, p1, w, rb, rh in LEG_BONES:
            m, dd, r, n, s, L, u = _bone_field(HX, WY, p0, p1, w, rb, rh)
            m &= side
            if not m.any(): continue
            nn = n if not mir else -n
            vv = 0.62 - 0.38 * nn / np.maximum(r, 0.3) + 0.15 * (dd / np.maximum(r, 0.3) > 0.7)
            mid = (u > 0.2) & (u < 0.8) & (dd / np.maximum(r, 0.3) < 0.35)
            shade4(a, m, BONE_R, vv - 0.25 * mid, outline=False)
            a[m & ~erode(m)] = BONE_R[0]
            if bright < 1: dimm(a, m, bright)
        for cx_, cy_, rx, ry in ((172.0, 346.0, 6.5, 6.5), (167.0, 413.0, 5.0, 5.2), (160.0, 488.0, 4.0, 3.2), (181.5, 490.5, 2.6, 2.6)):
            m = side & (((HX - cx_) / rx) ** 2 + ((WY - cy_) / ry) ** 2 < 1)
            shade4(a, m, BONE_R, 0.68 - 0.3 * (HX - cx_) / rx * (1 if not mir else -1) - 0.15 * (WY - cy_) / ry, outline=True)
            if bright < 1: dimm(a, m, bright)
        crest = side & (np.abs(HX - (166.6 - (WY - 428) * 0.05)) < max(0.45, 0.6 / z)) & (WY > 432) & (WY < 480)
        a[crest] = BONE_R[4]
        for pts, col, wv in (([(172.0, 428.0), (172.5, 486.0)], hx('#a8283a'), 0.9), ([(155.0, 350.0), (160.0, 415.0)], hx('#a8283a'), 1.2),
                             ([(152.5, 352.0), (157.0, 416.0)], hx('#6a1824'), 1.0)):
            (x0_, y0_), (x1_, y1_) = pts
            uu = np.clip((WY - y0_) / (y1_ - y0_), 0, 1)
            vm = side & (np.abs(HX - (x0_ + (x1_ - x0_) * uu)) < max(0.5, wv * 0.5)) & (WY > y0_) & (WY < y1_)
            a[vm] = col

LEG_VR = [(197.0, 390.0), (191.0, 450.0), (187.0, 500.0), (143.0, 500.0), (141.0, 430.0), (139.0, 372.0), (135.0, 356.0)]
def leg_xray(v, t, slice_a=0.0, mark=1.0):
    """scene-local x-ray of the bumped shin (dive close-up, 4.4-6.2 s): ghost skin with a pink skin rim, calf bulges,
    tibialis anterior, femur end + kneecap, tibia, fibula, the anterior tibial artery with flowing cells, the mark ring"""
    WX, WY = v.WX, v.WY; z = v.z
    a = np.empty((LH, LW, 3), np.uint8); a[:] = P['bg']
    tor = v.poly(AV.torso_poly(0.0)) & (WY > 330)
    shoes = v.poly([(140, 504), (142, 497), (151, 494), (179, 494), (188, 497), (190, 504), (189, 509), (141, 509)])
    legs = tor & ~shoes
    dE = distance_transform_edt(legs) / z
    shade4(a, legs, ramp('#b08070', '#24130f', '#2c1814', '#341d18', '#3e231c'), 0.3 + 0.55 * np.clip(dE / 8, 0, 1), outline=False)
    shade4(a, shoes, ramp('#2a2420', '#2a201c', '#322620', '#3a2c26', '#44342c'), 0.5, outline=False)
    a[shoes & ~erode(shoes)] = hx('#8a6a5a')
    leg_parts(a, v, legs & (WY > 340), t, bright=1.0, muscle=0.85)
    skin = legs & (dE < 1.25)
    a[skin] = hx('#d08a7e'); a[skin & (dE < 0.55)] = hx('#f2b3a2'); a[skin & (dE > 0.95) & (BAYF < 0.5)] = hx('#a8605a')
    a[legs & ~erode(legs)] = hx('#f8d0c0')
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for k in range(10):
        y = 428 + (k * 6.1 + t * 22) % 58
        X_, Y_ = v.T((172.0 + (y - 428) * 0.009, y)); vcell(d, X_, Y_, max(1.0, 0.45 * z), mix(K['rbcD'], K['rbcB'], 0.5 + 0.5 * math.sin(k)))
    if mark > 0:
        X_, Y_ = v.T((172.0, 452.0)); rx, ry = 5.5 * z, 7.5 * z
        p = 0.5 + 0.5 * math.sin(t * 9)
        for k in range(18):
            a0 = k * 20 + t * 40
            d.arc([X_ - rx, Y_ - ry, X_ + rx, Y_ + ry], a0, a0 + 11, fill=mix(P['bg'], GLOW, mark * (0.7 + 0.3 * p)), width=max(1, int(z * 0.35)))
    if slice_a > 0:
        a = np.array(im)
        Y0 = v.T((0, 452.0))[1]
        for dy, k in ((-2, 0.15), (-1, 0.35), (0, 1.0), (1, 0.35), (2, 0.15)):
            y = int(round(Y0 + dy))
            if 0 <= y < LH:
                row = legs[y]
                sh_ = 0.5 + 0.5 * np.sin((XX[y] - t * 90) * 0.12)
                kk = (k * slice_a * (0.7 + 0.3 * sh_))[row]
                a[y, row] = (a[y, row] * (1 - kk[:, None]) + np.array(hx('#fff4c8') if dy == 0 else GLOW) * kk[:, None]).astype(np.uint8)
        im = Image.fromarray(a)
    return im

# ============================== MC coords: inside one clean-up cell (beats 5-6, the deepest scene) ==============================
MC_CELL = (-125.0, 260.0, 372.0)                         # the cell outline circle (cx, cy, r): membrane on the right
MC_CAP_X, MC_CAP_R = 262.0, 7.5                         # capillary just outside the membrane (14-15 px wide)
VES_MAIN = (138.0, 238.0, 70.0)
VESICLES = [(58.0, 136.0, 27.0, "rbc"), (64.0, 372.0, 31.0, "rbc"), (186.0, 396.0, 24.0, "rem"), (176.0, 128.0, 17.0, None),
            (122.0, 418.0, 19.0, "iron"), (14.0, 444.0, 26.0, None), (205.0, 330.0, 14.0, None), (95.0, 66.0, 22.0, "rbc"),
            (224.0, 205.0, 11.0, None)]
NUC_MC = (6.0, 262.0, 44.0, 34.0)
STORE = (102.0, 290.0, 8.5)                              # iron store ball (ferritin) inside the vesicle, lower left
def mc_membrane_x(Y): return MC_CELL[0] + np.sqrt(np.maximum(MC_CELL[2] ** 2 - (np.asarray(Y, float) - MC_CELL[1]) ** 2, 0))

def _gen_mito():
    rr = random.Random(21); out = []
    tries = 0
    while len(out) < 22 and tries < 4000:
        tries += 1
        x, y = rr.uniform(-20, 250), rr.uniform(20, 480)
        if x > float(mc_membrane_x(y)) - 10: continue
        if math.hypot(x - VES_MAIN[0], y - VES_MAIN[1]) < VES_MAIN[2] + 9: continue
        if any(math.hypot(x - vx, y - vy) < r + 8 for vx, vy, r, _ in VESICLES): continue
        if ((x - NUC_MC[0]) / (NUC_MC[2] + 8)) ** 2 + ((y - NUC_MC[1]) / (NUC_MC[3] + 8)) ** 2 < 1: continue
        if any(math.hypot(x - o[0], y - o[1]) < 17 for o in out): continue
        out.append((x, y, rr.uniform(0, math.pi), rr.uniform(5.0, 7.5)))
    return out
MITO = _gen_mito()

_MCC = {}
def mc_static(v):
    """cytoplasm edge to edge (any zoom): streaming ground, world-scaled granules, cytoskeleton fibres, rough ER around the
    nucleus with ribosome dots, Golgi stack, mitochondria with cristae, lysosomes, vesicles (swallowed red cells, digested
    remnants, gold iron granules), the off-centre bean nucleus (envelope, pores, chromatin, nucleolus), the membrane, and
    outside it the tissue gap + a capillary wall"""
    key = (round(v.z, 4), round(v.c[0], 2), round(v.c[1], 2))
    if key in _MCC: return _MCC[key]
    X, Y = v.WX, v.WY; z = v.z
    a = np.empty((LH, LW, 3), np.uint8); a[:] = P['bg']
    mx = mc_membrane_x(Y)
    cell = X < mx
    outside = ~cell
    # ---- outside: interstitial gap (pale pink fluid + collagen), capillary wall + lumen (cells flow in mc_dynamic)
    paint(a, outside, ramp('#7a3a3a', '#9a5a50', '#b07060', '#c08070', '#cc9080'), 0.5 + 0.15 * np.sin(X * 0.2 + 2 * np.sin(Y * 0.05)))
    a[outside & (np.abs(np.sin(X * 0.35 - Y * 0.12 + 2 * np.sin(Y * 0.04))) < 0.07)] = hx('#d8a490')
    capd = np.abs(X - (MC_CAP_X + 3 * np.sin(Y / 40.0)))
    capw = outside & (capd < MC_CAP_R + 1.6)
    a[capw] = K['wallR']; a[outside & (np.abs(capd - (MC_CAP_R + 1.6)) < max(0.5, 0.8 / z))] = K['wallL']
    a[outside & (capd < MC_CAP_R)] = K['plasma']
    a[outside & (capd > MC_CAP_R + 1.8) & (capd < MC_CAP_R + 3.0) & (np.abs(((Y + 12) % 36.0) - 18) < 5)] = K['wallN']
    # ---- cytoplasm ground (a step dimmer than the molecules), streaming texture, granules, fibres
    vg = 0.55 + 0.14 * np.sin(X * 0.045 + 1.7 * np.sin(Y * 0.031)) * np.sin(Y * 0.052 + 0.6) + 0.06 * np.sin((X + Y) * 0.11)
    paint(a, cell, CYT_R, vg)
    gr = cell & speckle(X, Y, 3.2, 101.0, 0.55, 0.2)
    a[gr] = mix(CYT_R[1], CYT_R[2], 0.5)
    gr2 = cell & speckle(X, Y, 1.6, 103.0, 0.35, 0.22)
    a[gr2] = CYT_R[1]
    fib = cell & (np.abs(np.sin(X * 0.09 + 3.0 * np.sin(Y * 0.021) + Y * 0.035)) < 0.018)
    a[fib] = CYT_R[4]
    # ---- rough ER: concentric membrane arcs around the nucleus, studded with ribosomes
    ncx, ncy, nrx, nry = NUC_MC
    rn = np.hypot((X - ncx) / nrx, (Y - ncy) / nry)
    er = cell & (rn > 1.15) & (rn < 2.2) & (np.abs(((rn - 1.15) * 7.0) % 1.0 - 0.5) < 0.12 + 0.05 / z) & \
         (np.sin(np.arctan2(Y - ncy, X - ncx) * 3 + 0.5) > -0.3)
    a[er] = hx('#c4a070')
    rib = cell & (rn > 1.12) & (rn < 2.25) & speckle(X, Y, 1.5, 107.0, 0.45, 0.24) & \
          (np.abs(((rn - 1.15) * 7.0) % 1.0 - 0.5) < 0.3)
    a[rib] = hx('#9a7448')
    # ---- Golgi: a stack of curved flat sacs
    for k in range(5):
        gm = cell & (np.abs(np.hypot(X - 70.0, Y - 300.0) - (22 + 3.2 * k)) < 1.0 + 0.3 / z) & (np.abs(np.arctan2(Y - 300.0, X - 70.0) - 0.3) < 0.55)
        a[gm] = hx('#e8c890') if k % 2 == 0 else hx('#c8a468')
    # ---- mitochondria: capsules with a double membrane and cristae
    for mx_, my_, ang, L in MITO:
        ca, sa = math.cos(ang), math.sin(ang)
        ux = (X - mx_) * ca + (Y - my_) * sa; uy = -(X - mx_) * sa + (Y - my_) * ca
        cap = (np.maximum(np.abs(ux) - L, 0) ** 2 + uy ** 2) < 3.2 ** 2
        mm = cell & cap
        if not mm.any(): continue
        paint(a, mm, MITO_R, 0.62 - 0.3 * uy / 3.2 - 0.1 * ux / L)
        a[mm & ~erode(mm)] = MITO_R[0]
        cr = mm & (np.abs(np.sin(ux * 1.3)) < 0.22) & (np.abs(uy) < 2.2)
        a[cr] = MITO_R[1]
    # ---- lysosomes: small dark granular bodies
    for lx, ly in ((182.0, 170.0), (40.0, 210.0), (196.0, 300.0), (30.0, 330.0), (150.0, 352.0), (222.0, 255.0), (110.0, 140.0)):
        dl_ = np.hypot(X - lx, Y - ly)
        lm = cell & (dl_ < 4.6)
        paint(a, lm, ramp('#6a4a30', '#8a6a48', '#a08058', '#b59470', '#c8a880'), 0.6 - 0.35 * ((X - lx) + (Y - ly)) / 6)
        a[lm & speckle(X, Y, 1.2, 111.0, 0.5, 0.3)] = hx('#6a4a30')
    # ---- vesicles: rims, pale fluid; contents
    for vx, vy, r, kind in VESICLES + [(VES_MAIN[0], VES_MAIN[1], VES_MAIN[2], "main")]:
        dv = np.hypot(X - vx, Y - vy)
        vm = cell & (dv < r)
        if not vm.any(): continue
        paint(a, vm, ramp('#c9a878', '#e9d8b4', '#f0e2c4', '#f4e8cc', '#f8eed8'), 0.6 - 0.25 * ((X - vx) + (Y - vy)) / r)
        a[vm & (dv > r - max(1.0, 1.8 / z) - 0.6)] = K['vesE']
        a[vm & (dv > r - max(0.6, 1.0 / z) - 1.6) & (dv < r - 1.0) & ((X - vx) + (Y - vy) < -r * 0.5)] = K['vesR']
        if kind == "rbc":                                               # a swallowed red cell, edges starting to crumble
            rc = r * 0.68
            cm = vm & (dv < rc * (1 + 0.06 * np.sin(np.arctan2(Y - vy, X - vx) * 7)))
            paint(a, cm, HAEM_R, 0.42 - 0.32 * ((X - vx) * 0.6 + (Y - vy) * 0.5) / rc)
            a[cm & (dv < rc * 0.42)] = mix(K['rbcD'], K['rbcK'], 0.4)
            a[cm & ~erode(cm)] = K['rbcK']
            crumbs = vm & ~cm & (dv < rc * 1.25) & speckle(X, Y, 2.2, 113.0, 0.55, 0.3)
            a[crumbs] = K['rbcD']
        elif kind == "rem":
            a[vm & speckle(X, Y, 2.4, 117.0, 0.6, 0.32)] = hx('#8a3a2a')
            a[vm & speckle(X, Y, 3.1, 119.0, 0.4, 0.3)] = K['ironM']
        elif kind == "iron":                                            # hemosiderin: coarse golden-brown granules
            a[vm & speckle(X, Y, 2.6, 121.0, 0.8, 0.36)] = K['ironM']
            a[vm & speckle(X, Y, 2.6, 121.0, 0.8, 0.18)] = K['iron']
    # ---- the nucleus: off-centre bean, envelope + pores, chromatin, nucleolus (behind everything else)
    th = np.arctan2(Y - ncy, X - ncx)
    nm = (rn * (1 + 0.04 * np.sin(th * 5 + 1)) < 1) & ~(np.hypot(X - (ncx + 40), Y - (ncy + 4)) < 15)
    paint(a, nm, ramp('#5a3a28', '#7a5a40', '#8a6a48', '#9a7a58', '#b59470'), 0.6 - 0.3 * ((X - ncx) / nrx * 0.6 + (Y - ncy) / nry * 0.5))
    a[nm & speckle(X, Y, 2.0, 123.0, 0.55, 0.3)] = hx('#6a4a30')
    a[nm & speckle(X, Y, 0.9, 125.0, 0.3, 0.3)] = hx('#7a5a40')
    nl = nm & (np.hypot(X - (ncx - 8), Y - (ncy + 6)) < 9 * (1 + 0.15 * np.sin(th * 4)))
    a[nl] = hx('#5a3a28'); a[nl & speckle(X, Y, 1.0, 127.0, 0.5, 0.3)] = hx('#4a2e20')
    env = nm & ~erode(nm) | (nm & (rn > 0.93))
    a[env] = hx('#6a4a30')
    pores = env & (np.abs(((th * 10 / math.pi) % 2.0) - 1.0) < 0.14)
    a[pores] = CYT_R[4]
    # ---- the membrane: double line, light outer leaflet, small surface ruffles
    md = mx - X
    mem = (np.abs(md) < max(1.2, 1.6 / z))
    a[mem] = MAC_R[0]
    a[(md > 0) & (md < max(1.2, 1.6 / z) + max(0.6, 1.0 / z)) & ~mem] = MAC_R[4]
    dimm(a, cell & ~mem, 0.9)
    S = dict(base=a, X=X, Y=Y, cell=cell)
    if len(_MCC) > 3: _MCC.clear()
    _MCC[key] = S
    return S

# ---- molecules (screen space, any scale): haem ring -> opened green chain -> bent yellow strip ----
def _mol_ramp(col_t):
    """0 = red haem, 1 = green biliverdin, 2 = yellow bilirubin (ramp per tone)"""
    if col_t <= 1: return tuple(mix(a_, b_, ease(col_t)) for a_, b_ in zip(HAEM_R, GREEN_R))
    return tuple(mix(a_, b_, ease(col_t - 1)) for a_, b_ in zip(GREEN_R, YELL_R))

def ring_geom(cx, cy, s, open_u=0.0, bend=0.0, rot=0.0):
    """centres of the 4 small rings: closed = corners of a square (bridges L/B/R, the top bridge is where it opens);
    open_u 0..1 spreads them into an open chain (same spacing); bend tweaks the middle bridge (yellow)"""
    dl = math.radians(lerp(90.0, 40.0, ease(open_u)))
    chord = 22.0 * s
    rho = chord / (2 * math.sin(dl / 2))
    base = math.pi / 2
    angs = [base + 1.5 * dl, base + 0.5 * dl, base - 0.5 * dl, base - 1.5 * dl]
    cyy = cy - (rho - 15.6 * s) * 0.9
    pts = [(cx + rho * math.cos(a_), cyy + rho * math.sin(a_)) for a_ in angs]
    if bend > 0:
        mxp = ((pts[1][0] + pts[2][0]) / 2, (pts[1][1] + pts[2][1]) / 2)
        out = []
        for k, (x, y) in enumerate(pts):
            sg = -1 if k < 2 else 1
            an = sg * math.radians(14) * bend
            ca_, sa_ = math.cos(an), math.sin(an)
            dx, dy = x - mxp[0], y - mxp[1]
            out.append((mxp[0] + dx * ca_ - dy * sa_, mxp[1] + dx * sa_ + dy * ca_ - 3 * s * bend))
        pts = out
    if rot:
        ca_, sa_ = math.cos(rot), math.sin(rot)
        pts = [(cx + (x - cx) * ca_ - (y - cy) * sa_, cy + (x - cx) * sa_ + (y - cy) * ca_) for x, y in pts]
    return pts

def draw_mol(d, cx, cy, s, open_u=0.0, col_t=0.0, iron=1.0, bend=0.0, rot=0.0, cut=0.0, alpha=1.0, glow=0.0):
    """haem: 4 small five-sided rings linked in a square around a dark iron dot (4 thin bonds), two acid tails; 4 tones,
    lit from the top-left. cut = the snipped top bridge flashing."""
    R = _mol_ramp(col_t)
    R = tuple(mix(P['bg'], c, alpha) for c in R) if alpha < 1 else R
    pts = ring_geom(cx, cy, s, open_u, bend, rot)
    w = max(2, int(round(3.2 * s)))
    if glow > 0:
        for (x, y) in pts:
            r = 9 * s * (1 + 0.3 * glow)
            d.ellipse([x - r, y - r, x + r, y + r], fill=mix(P['bg'], R[2], 0.25 * glow * alpha))
    links = [(0, 1), (1, 2), (2, 3)] + ([(3, 0)] if open_u <= 0.02 else [])
    for i, j in links:                                                  # bridges: dark outline, mid, top highlight
        (x0, y0), (x1, y1) = pts[i], pts[j]
        d.line([x0, y0, x1, y1], fill=R[0], width=w + 2)
    for i, j in links:
        (x0, y0), (x1, y1) = pts[i], pts[j]
        d.line([x0, y0, x1, y1], fill=R[2], width=w)
        d.line([x0, y0 - w * 0.3, x1, y1 - w * 0.3], fill=R[3], width=1)
    for k in (0, 3):                                                    # acid tails (zigzag) from the two bottom rings
        x, y = pts[k]
        sg = -1 if k == 0 else 1
        zz = [(x, y), (x + sg * 3 * s, y + 7 * s), (x - sg * 1 * s, y + 12 * s), (x + sg * 2 * s, y + 17 * s)]
        if open_u > 0.02: zz = [(x, y), (x + sg * 6 * s, y + 5 * s), (x + sg * 6 * s, y + 11 * s), (x + sg * 10 * s, y + 14 * s)]
        d.line(zz, fill=R[0], width=max(2, int(2.4 * s)) + 1, joint="curve"); d.line(zz, fill=R[1], width=max(1, int(1.6 * s)), joint="curve")
    if iron > 0 and open_u <= 0.02:
        for (x, y) in pts: d.line([cx, cy, x, y], fill=mix(R[0], hx('#4a3a3a'), 0.5), width=max(1, int(s)))
    for (x, y) in pts:                                                  # the 4 pyrrole rings
        r = 6.2 * s
        pent = [(x + r * math.cos(math.radians(-90 + 72 * k)), y + r * math.sin(math.radians(-90 + 72 * k))) for k in range(5)]
        d.polygon(pent, fill=R[1], outline=R[0])
        inner = [(x + 0.72 * r * math.cos(math.radians(-90 + 72 * k)) - 0.5 * s, y + 0.72 * r * math.sin(math.radians(-90 + 72 * k)) - 0.5 * s) for k in range(5)]
        d.polygon(inner, fill=R[2])
        d.line([pent[4], pent[0], pent[1]], fill=R[3], width=max(1, int(s)))
        hr = 2.0 * s
        d.ellipse([x - hr + 0.6 * s, y - hr + 0.6 * s, x + hr + 0.6 * s, y + hr + 0.6 * s], fill=R[0])
        d.point((x - 2.4 * s, y - 2.4 * s), R[4])
    if iron > 0 and open_u <= 0.02:
        r = 3.4 * s * iron
        d.ellipse([cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1], fill=P['ink'])
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=K['fe'])
        d.ellipse([cx - r * 0.6, cy - r * 0.6, cx - r * 0.1, cy - r * 0.1], fill=K['feS'])
    if cut > 0:
        (x0, y0), (x1, y1) = pts[3], pts[0]
        mx_, my_ = (x0 + x1) / 2, (y0 + y1) / 2
        r = (4 + 8 * cut) * s
        d.ellipse([mx_ - r, my_ - r, mx_ + r, my_ + r], outline=mix(P['bg'], (255, 255, 255), 1 - cut), width=max(1, int(s)))
    return pts

def mol_anchor(cx, cy, s, open_u=0.0, bend=0.0, rot=0.0):
    """screen point on the molecule for a label leader: the lower edge of its lowest ring (exactly on the drawing)"""
    x, y = max(ring_geom(cx, cy, s, open_u, bend, rot), key=lambda q: q[1])
    return (x, y + 4.5 * s)

def draw_enzyme(d, cx, cy, s, face=0.0, mouth=1.0, col=None, alpha=1.0):
    """the cutting enzyme: a round 'bite' shape, no face; mouth 0..1 = how far the notch is open (faces angle `face`)"""
    c = col or K['enz']
    base = mix(P['bg'], c, alpha); edge = mix(P['bg'], K['enzE'], alpha)
    hi = mix(P['bg'], mix(c, (255, 255, 255), 0.4), alpha); sh = mix(P['bg'], mix(c, K['enzE'], 0.5), alpha)
    r = 11 * s
    half = math.radians(32 * mouth) + 0.02
    pts = [(cx, cy)] + [(cx + r * math.cos(face + half + (2 * math.pi - 2 * half) * k / 28),
                         cy + r * math.sin(face + half + (2 * math.pi - 2 * half) * k / 28)) for k in range(29)]
    d.polygon(pts, fill=edge)
    r2 = r - max(1.0, 1.2 * s)
    pts2 = [(cx + 0.8 * math.cos(face), cy + 0.8 * math.sin(face))] + \
           [(cx + r2 * math.cos(face + half + 0.05 + (2 * math.pi - 2 * half - 0.1) * k / 28),
             cy + r2 * math.sin(face + half + 0.05 + (2 * math.pi - 2 * half - 0.1) * k / 28)) for k in range(29)]
    d.polygon(pts2, fill=base)
    d.arc([cx - r2 * 0.75, cy - r2 * 0.75, cx + r2 * 0.75, cy + r2 * 0.75], 200, 260, fill=hi, width=max(1, int(1.6 * s)))
    d.arc([cx - r2 * 0.85, cy - r2 * 0.85, cx + r2 * 0.85, cy + r2 * 0.85], 20, 110, fill=sh, width=max(1, int(1.6 * s)))

def draw_store(d, cx, cy, r, glint=0.0):
    """iron store ball (ferritin): a golden-brown shell of small subunit bumps around a dark core"""
    d.ellipse([cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1], fill=K['ironD'])
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=K['ironM'])
    d.ellipse([cx - r * 0.75, cy - r * 0.75, cx + r * 0.55, cy + r * 0.55], fill=K['iron'])
    for k in range(10):
        an = k * 0.628
        x, y = cx + math.cos(an) * r * 0.8, cy + math.sin(an) * r * 0.8
        br = max(1.0, r * 0.2)
        d.ellipse([x - br, y - br, x + br, y + br], fill=K['ironD'] if (math.cos(an) + math.sin(an)) > 0.4 else mix(K['iron'], (255, 255, 255), 0.3))
    if glint > 0:
        d.ellipse([cx - r * 0.5, cy - r * 0.6, cx - r * 0.1, cy - r * 0.2], fill=mix(K['iron'], (255, 255, 255), 0.6 * glint + 0.2))

def draw_globin(a_img, cx, cy, s, seed, alpha=1.0):
    """globin ball: a curled tube (helix segments) in 4 red tones"""
    d = ImageDraw.Draw(a_img)
    rr = random.Random(seed)
    R = GLOB_R if alpha >= 1 else tuple(mix(P['bg'], c, alpha) for c in GLOB_R)
    r = 16 * s
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=R[0])
    d.ellipse([cx - r + 1.5 * s, cy - r + 1.5 * s, cx + r - 1.5 * s, cy + r - 1.5 * s], fill=R[1])
    pts = []
    an = rr.uniform(0, 6.28)
    x, y = cx + r * 0.5 * math.cos(an), cy + r * 0.5 * math.sin(an)
    for k in range(9):
        pts.append((x, y))
        an += rr.uniform(1.6, 2.6)
        x = cx + r * 0.62 * math.cos(an) * rr.uniform(0.4, 1.0); y = cy + r * 0.62 * math.sin(an) * rr.uniform(0.4, 1.0)
    tube_w = max(2, int(5.2 * s))
    d.line(pts, fill=R[0], width=tube_w + 2, joint="curve")
    d.line(pts, fill=R[3], width=tube_w, joint="curve")
    d.line([(px - 1, py - 1) for px, py in pts], fill=R[4], width=max(1, int(1.4 * s)), joint="curve")

# ---- snip / yellow choreography (MC coords) ----
RINGS = [dict(c=(140.0, 236.0), hb=(140.0, 236.0), cut=22.85, main=True, rot=0.0),
         dict(c=(103.0, 203.0), hb=(122.0, 222.0), cut=23.6, rot=-0.5),
         dict(c=(178.0, 205.0), hb=(156.0, 222.0), cut=23.95, rot=0.45),
         dict(c=(170.0, 279.0), hb=(156.0, 252.0), cut=24.3, rot=0.25)]
GLOBINS = [(122.0, 222.0, -1, -1), (156.0, 222.0, 1, -1), (122.0, 252.0, -1, 1), (156.0, 252.0, 1, 1)]
T_APART = 21.8
def ring_state(R_, t):
    """(centre, open_u, col_t, iron, cut flash) of a haem ring in MC coords at time t (snip beat)"""
    u = ease((t - T_APART) / 0.6)
    cx = lerp(R_['hb'][0], R_['c'][0], u) + 1.5 * math.sin(t * 0.9 + R_['c'][0]); cy = lerp(R_['hb'][1], R_['c'][1], u) + 1.5 * math.cos(t * 0.8 + R_['c'][1])
    tc = R_['cut']
    op = ease((t - tc - 0.15) / 0.5); col = ease((t - tc - 0.3) / 0.4)
    iron = 1.0 if t < tc + 0.1 else 0.0
    cut = max(0.0, 1 - (t - tc) / 0.25) if t >= tc else 0.0
    return (cx, cy), op, col, iron, cut

def enzyme_state(R_, t, idx):
    """approach the ring's top bridge, bite (0.2 s), back off. Returns (x, y, face, mouth) in MC coords or None"""
    tc = R_['cut']
    if t < tc - 0.7 or t > tc + 0.9: return None
    (cx, cy), *_ = ring_state(R_, t)
    tx, ty = cx, cy - 17
    sx, sy = cx + (34 if idx % 2 == 0 else -34), cy - 40
    if t < tc: u = ease((t - (tc - 0.7)) / 0.7); x, y = lerp(sx, tx, u), lerp(sy, ty, u)
    else: u = ease((t - tc - 0.25) / 0.65); x, y = lerp(tx, sx + (20 if idx % 2 == 0 else -20), u), lerp(ty, sy - 10, u)
    face = math.atan2(ty - y, tx - x) if abs(ty - y) + abs(tx - x) > 1 else math.atan2(cy - ty, cx - tx)
    mouth = 1.0 if t < tc - 0.05 else (max(0.0, 1 - (t - tc + 0.05) / 0.1) if t < tc + 0.05 else min(1.0, (t - tc - 0.05) / 0.15))
    return (x, y, face, mouth)

def iron_dot(t):
    """the iron dot dropped from the main ring rolls into the store ball"""
    R_ = RINGS[0]; tc = R_['cut'] + 0.1
    if t < tc: return None
    (cx, cy), *_ = ring_state(R_, tc)
    u = (t - tc) / 0.55
    if u >= 1: return None
    e = ease(u)
    return (lerp(cx, STORE[0], e), lerp(cy, STORE[1], e) - 10 * math.sin(math.pi * e))

YSTRIPS = [dict(c=(205.0, 186.0), rot=-0.35, t=25.35), dict(c=(196.0, 248.0), rot=0.15, t=25.65),
           dict(c=(208.0, 306.0), rot=0.4, t=25.95), dict(c=(206.0, 352.0), rot=-0.2, t=26.25)]

def mc_cam(t):
    if t < 25.0:
        u = ease((t - 21.0) / 1.2)
        return logz(1.35, 1.0, u), (lerp(132.0, 135.0, u), lerp(246.0, 240.0, u) + 2 * math.sin(t * 0.4))
    u = eio((t - 25.0) / 1.4)
    return lerp(1.0, 1.08, u), (lerp(175.0, 215.0, u), 250.0)

def mc_dynamic(S, v, t):
    """molecules + flow: globin cluster, haem rings, enzymes, iron, green chains, yellow strips leaving the cell, red
    cells and yellow dots in the capillary; sparkles"""
    a = S['base'].copy()
    im = Image.fromarray(a); d = ImageDraw.Draw(im); T = v.T; z = v.z
    # capillary flow (outside the membrane): red cells single file, yellow dots in the plasma gaps between them
    lay = im.copy(); dl = ImageDraw.Draw(lay)
    sp = 26.0
    for k in range(26):
        y = 520 - ((k * 21.0 + t * sp) % 560)
        x = MC_CAP_X + 3 * math.sin(y / 40.0)
        X_, Y_ = T((x, y)); rbc_draw(dl, X_, Y_, 3.4 * z, sq=0.75)
    ydots = []
    if t >= 26.6:
        for k in range(26):
            y = 520 - ((k * 21.0 + 10.5 + t * sp) % 560)
            born = 26.75 + 0.035 * ((k * 7) % 26)
            if t < born: continue
            x = MC_CAP_X + 3 * math.sin(y / 40.0) + (1.6 if k % 2 else -1.6)
            ydots.append((x, y, k))
    for x, y, k in ydots:
        X_, Y_ = T((x, y)); r = max(1.6, 1.5 * z)
        dl.ellipse([X_ - r - 1, Y_ - r - 1, X_ + r + 1, Y_ + r + 1], fill=YELL_R[0])
        dl.ellipse([X_ - r, Y_ - r, X_ + r, Y_ + r], fill=YELL_R[3])
        dl.point((X_ - 1, Y_ - 1), YELL_R[4])
    la = np.array(lay); capm = (np.abs(S['X'] - (MC_CAP_X + 3 * np.sin(S['Y'] / 40.0))) < MC_CAP_R) & ~S['cell']
    aa = np.array(im); aa[capm] = la[capm]; im = Image.fromarray(aa); d = ImageDraw.Draw(im)
    s = z
    if t < 25.0:
        # the store ball
        X_, Y_ = T(STORE[:2]); grow = 1.0 + 0.12 * ease((t - RINGS[0]['cut'] - 0.6) / 0.3)
        draw_store(d, X_, Y_, STORE[2] * z * grow, glint=max(0.0, 1 - abs(t - RINGS[0]['cut'] - 0.7) / 0.3))
        # globin balls: tight cluster, then drift apart toward the vesicle edge and fade (digested)
        for j, (gx, gy, sx_, sy_) in enumerate(GLOBINS):
            u = ease((t - T_APART) / 1.0)
            x = gx + sx_ * 44 * u + 1.2 * math.sin(t * 1.1 + j); y = gy + sy_ * 40 * u + 1.2 * math.cos(t * 0.9 + j)
            al = 1.0 - ease((t - T_APART - 0.35) / 0.75)
            if al <= 0.02: continue
            X_, Y_ = T((x, y))
            lay = im.copy(); draw_globin(lay, X_, Y_, s * (1 - 0.45 * u), 40 + j)
            la = np.array(lay); ia = np.array(im); ch = (la != ia).any(2) & (BAYF < al)     # fade = dither away, never darken
            ia[ch] = la[ch]; im = Image.fromarray(ia); d = ImageDraw.Draw(im)
            if t < T_APART + 0.2:                                       # the haem disc sits in each globin's pocket
                hx_, hy_ = T((gx + sx_ * 5, gy + sy_ * 5))
                r = 5 * s
                d.ellipse([hx_ - r, hy_ - r, hx_ + r, hy_ + r], fill=hx('#f2b070'), outline=K['rbcK'])
                d.ellipse([hx_ - r * 0.45, hy_ - r * 0.45, hx_ + r * 0.45, hy_ + r * 0.45], fill=K['mark'])
        if t >= T_APART:
            for i, R_ in enumerate(RINGS):
                (cx, cy), op, col, iron, cut = ring_state(R_, t)
                al = ease((t - T_APART) / 0.3)
                X_, Y_ = T((cx, cy))
                spark = 0.5 + 0.5 * math.sin(t * 8 + i) if col > 0.9 else 0.0
                draw_mol(d, X_, Y_, s * (0.95 if not R_.get('main') else 1.25), open_u=op, col_t=col, iron=iron, rot=R_['rot'] * op,
                         cut=cut, alpha=1.0, glow=0.0)
                if col > 0.9:
                    for k in range(3):
                        an = t * 2 + k * 2.1 + i
                        px, py = X_ + math.cos(an) * 24 * s, Y_ + math.sin(an) * 18 * s
                        if (t * 6 + k + i) % 1 < 0.5: d.line([px - 2, py, px + 2, py], fill=GREEN_R[4]); d.line([px, py - 2, px, py + 2], fill=GREEN_R[4])
            for i, R_ in enumerate(RINGS):
                es = enzyme_state(R_, t, i)
                if es:
                    x, y, face, mouth = es; X_, Y_ = T((x, y)); draw_enzyme(d, X_, Y_, s, face, mouth)
            fe = iron_dot(t)
            if fe:
                X_, Y_ = T(fe); r = 3.4 * s
                d.ellipse([X_ - r - 1, Y_ - r - 1, X_ + r + 1, Y_ + r + 1], fill=P['ink'])
                d.ellipse([X_ - r, Y_ - r, X_ + r, Y_ + r], fill=K['fe'])
                d.ellipse([X_ - r * 0.6, Y_ - r * 0.6, X_ - r * 0.1, Y_ - r * 0.1], fill=K['feS'])
    else:
        for i, Y_s in enumerate(YSTRIPS):
            tb = Y_s['t']
            bend = ease((t - tb - 0.1) / 0.35); colt = 1.0 + ease((t - tb - 0.15) / 0.35)
            cx, cy = Y_s['c']
            tl = 26.3 + 0.35 * i                                             # leave: drift to the membrane, bud out, cross
            if t > tl:
                u = (t - tl) / 1.6
                mxm = float(mc_membrane_x(cy))
                if u < 0.45: cx = lerp(cx, mxm - 4, ease(u / 0.45))
                elif u < 1.0: cx = lerp(mxm - 4, MC_CAP_X - MC_CAP_R - 1, ease((u - 0.45) / 0.55)); cy -= 6 * (u - 0.45)
                else: continue
            X_, Y_ = T((cx + 1.2 * math.sin(t + i), cy))
            if t > tl and (t - tl) / 1.6 > 0.3:                              # a small bubble carries it out
                r = 16 * s
                d.ellipse([X_ - r, Y_ - r * 0.8, X_ + r, Y_ + r * 0.8], fill=hx('#f8eed8'), outline=MAC_R[0])
                d.arc([X_ - r + 2, Y_ - r * 0.8 + 2, X_ + r - 2, Y_ + r * 0.8 - 2], 200, 280, fill=(255, 255, 255))
                sc_ = 0.55
            else: sc_ = 0.8
            draw_mol(d, X_, Y_, s * sc_, open_u=1.0, col_t=colt, iron=0.0, bend=bend, rot=Y_s['rot'] * (1 - 0.6 * bend))
            if t < tb + 0.9 and t > tb - 0.6:
                if t < tb: u = ease((t - (tb - 0.6)) / 0.6); ex, ey = lerp(cx - 40, cx, u), lerp(cy + 26, cy + 9, u)
                else: u = ease((t - tb - 0.25) / 0.6); ex, ey = lerp(cx, cx - 46, u), lerp(cy + 9, cy + 30, u)
                mouth = 1.0 if t < tb - 0.05 else (max(0.0, 1 - (t - tb + 0.05) / 0.1) if t < tb + 0.05 else min(1.0, (t - tb - 0.05) / 0.15))
                EX, EY = T((ex, ey)); draw_enzyme(d, EX, EY, s * 0.85, math.atan2(cy - ey, cx - ex), mouth, col=K['enz2'])
    return im, ydots

# ============================== camera schedules (avatar views) ==============================
HOOK_Z, HOOK_C = 0.75, (135.0, 276.0)
S0, S1 = 166.0, 500.0
LAG_R, LAG_N, LAG_G, LAG_B = 6.0, 14.0, 22.0, 9.0
T_SC0, T_SC1, T_DV0 = 2.85, 3.95, 4.0
DIVE_TO, DIVE_Z = (172.0, 452.0), 5.5
CUT0_Z, CUT0_C = 1.0, (135.0, 232.0)
CRK_Z, CRK_C = 2.0, (146.0, 262.0)
PUSH_Z, PUSH_C = 1.55, (150.0, 214.0)
BURST_Z, BURST_C = 3.6, (168.0, 294.0)
BURST_Z2, BURST_OFF = 4.8, (5.0, 4.0)          # pushed in: the bursting cell sits left of centre, bare fat on its right
CREW_Z, CREW_C = 2.9, (146.0, 289.0)
CREW_LAB = (300, 760)
BURST_LAB = ((800, 660), (720, 1300))

def leak_cam(t):
    """settle on the overview, take the hit, push in on the crack (big enough to read), then back to show the lid + pool"""
    if t < 6.8:
        u = eio((t - 5.8) / 1.0); return logz(1.45, CUT0_Z, u), (CUT0_C[0], lerp(215.0, CUT0_C[1], u))
    if t < 6.95: return CUT0_Z, CUT0_C
    if t < 9.0:
        u = eio((t - 6.95) / 0.55); return logz(CUT0_Z, CRK_Z, u), (lerp(CUT0_C[0], CRK_C[0], u), lerp(CUT0_C[1], CRK_C[1], u))
    u = eio((t - 9.0) / 1.2)
    return logz(CRK_Z, PUSH_Z, u), (lerp(CRK_C[0], PUSH_C[0], u), lerp(CRK_C[1], PUSH_C[1], u))

def crew_cam(t):
    if t < 20.55: return CREW_Z, (CREW_C[0], CREW_C[1] + 0.5 * math.sin(t))
    u = (t - 20.55) / 0.45
    m = MACS[0]; mx, my = mac_pos(m, t)
    return logz(CREW_Z, 9.0, ease(u) ** 1.3), (lerp(CREW_C[0], mx, ease(u)), lerp(CREW_C[1], my, ease(u)))

# ============================== beat scenes ==============================
def mac_list(t, appear=1.0):
    """clean-up cells for the crew beat (args for draw_macro); swallowed red cells become vacuoles"""
    out = []
    for m in MACS:
        R = m['R']
        mx, my = mac_pos(m, t)
        kw = dict(grow=1.0, stuffed=ease((t - m['sip']) / 1.0), vac=(), reach=None, lobed=False)
        if m['ent'] is not None:
            e0, e1 = m['ent']
            if t < e0: continue
            wy = float(cap_y(m['x0'])) + CAP_R
            if t < e1:
                f = ease((t - e0) / (e1 - e0))
                kw.update(squeeze=(f, wy), grow=0.0, lobed=True); mx, my = m['x0'], wy
                R = R * 0.9
            else:
                g = ease((t - e1) / 0.8)
                R = R * (0.9 + 0.1 * g); kw['grow'] = g; kw['lobed'] = g < 0.5
        te, (ex, ey) = m['eat']
        if te - 0.9 < t < te + 0.3:
            ang = math.atan2(ey - my, ex - mx); L = R * 0.9 * math.sin(math.pi * min(1.0, (t - te + 0.9) / 1.2))
            kw['reach'] = (ang, max(0.0, L))
        if t >= te + 0.6: kw['vac'] = ((0.3 * R, 0.2 * R, 0.42 * R),)
        out.append(dict(args=(mx, my, R, t, m['seed']), kw=kw))
    return out

def st_sh(t, **kw):
    s = dict(t=t, crack=0.0, crack_flash=0.0, seal=0.0, pool=0.0, age=0.0, cells=True, bursts=False, macs=(), lid=0.0, hit=0.0)
    s.update(kw); return s

def sc_leak(lt):
    t = 5.0 + lt
    if t < 5.8:                                                        # still on the leg x-ray: zoom + glowing cut line
        u = eio((t - 5.0) / 0.8)
        v = View(logz(DIVE_Z, 9.0, u), DIVE_TO)
        im = leg_xray(v, t, slice_a=ease((t - 5.15) / 0.4))
        return compose(fade_top(im), GRID_A, grid=True), v, "leg"
    z, c = leak_cam(t); v = View(z, c)
    crack = 1.0 if t >= T_CRACK else 0.0
    st = st_sh(t, crack=crack, crack_flash=(1.0 if t < T_CRACK + 2.0 / FPS else 0.5) if T_CRACK <= t < T_CRACK + 4.0 / FPS else 0.0,
               pool=pud_grow(t), age=0.25 * ease((t - 10.5) / 2.0), lid=ease((t - 9.6) / 0.5) * 0.9,
               hit=max(0.0, 1 - (t - T_HIT_SH) / 0.35) if t >= T_HIT_SH else 0.0, clip_cells=False)
    im, S = sh_frame(v, st)
    if 7.4 < t: fg_particles(im, t, hx('#c84040'), xs=(0, 22), ys=(300, 470))
    im = sh_compose(im)
    if t < 6.2:                                                        # chunky dither: leg x-ray -> cutaway
        u2 = eio((t - 5.0) / 0.8)
        v2 = View(9.0, DIVE_TO)
        im2 = compose(fade_top(leg_xray(v2, t, slice_a=1.0)), GRID_A, grid=True)
        u = ease((t - 5.8) / 0.4)
        m = BAYER4[(YY // 2) % 4, (XX // 2) % 4] < u
        a = np.array(im2); a[m] = np.array(im)[m]
        im = Image.fromarray(a)
    return im, v, "cut"

def sc_burst(lt):
    t = 12.5 + lt
    i0 = BURSTS[0][0]
    pu = eio((t - 12.95) / 1.0)                                          # push in on the first burst and hold
    v = View(logz(BURST_Z, BURST_Z2, pu), (lerp(BURST_C[0], PUD[i0][0] + BURST_OFF[0], pu), lerp(BURST_C[1], PUD[i0][1] + BURST_OFF[1], pu)))
    mono = [lerp(125.0, 139.0, ease((t - 16.0) / 1.0)), lerp(178.0, 164.0, ease((t - 16.2) / 1.0))] if t > 16.0 else []
    st = st_sh(t, crack=1.0, seal=ease((t - 12.5) / 1.5), pool=pud_grow(t), age=0.5 + 0.3 * ease((t - 14.0) / 3.0),
               bursts=True, mono_in=mono)
    im, S = sh_frame(v, st)
    sp = ease((t - 12.95) / 0.3) * (1 - ease((t - 15.3) / 0.5))           # spotlight: the first burst reads on a phone
    if sp > 0:
        X_, Y_ = v.T((PUD[i0][0], PUD[i0][1]))
        a = np.array(im); rr = np.hypot(XX - X_, YY - Y_)
        k = 1 - 0.6 * sp * np.clip((rr - 42 - 30 * ease((t - 13.7) / 0.8)) / 24, 0, 1)
        a = (a * k[:, :, None]).astype(np.uint8); im = Image.fromarray(a)
    fg_particles(im, t, hx('#c84040'), xs=(0, 22), ys=(300, 470))
    return sh_compose(im, 0.96), v

def sc_crew(lt):
    t = 17.0 + lt
    z, c = crew_cam(t); v = View(z, c)
    gaps = [(m['x0'], 2.6 * math.sin(math.pi * min(1.0, max(0.0, (t - m['ent'][0] + 0.15) / (m['ent'][1] - m['ent'][0] + 0.5)))))
            for m in MACS if m['ent'] and m['ent'][0] - 0.15 <= t < m['ent'][1] + 0.35]
    st = st_sh(t, crack=1.0, seal=1.0, pool=pud_grow(t), age=0.8 + 0.2 * ease((t - 17.0) / 4.0), bursts=True, macs=mac_list(t), thin=True,
               gaps=gaps)
    im, S = sh_frame(v, st)
    fg_particles(im, t, hx('#c84040'), xs=(0, 22), ys=(300, 470))
    return sh_compose(im, 0.96), v

def sc_snip(lt):
    t = 21.0 + lt
    z, c = mc_cam(t); v = View(z, c)
    S = mc_static(v)
    im, yd_ = mc_dynamic(S, v, t)
    fg_particles(im, t, hx('#e8d0a0'), xs=(0, 22), ys=(300, 470))
    a = np.array(sh_compose(im, 0.98))
    a = (a * np.clip(0.6 + YY / 300.0, 0.6, 1.0)[:, :, None]).astype(np.uint8)
    im = Image.fromarray(a)
    if t < 21.0 + DISS:                                                 # dither in from the crew zoom
        prev = sc_crew(20.999 - 17.0 + (t - 21.0) * 0.0)[0]
        u = ease((t - 21.0) / DISS)
        m = BAYER4[(YY // 2) % 4, (XX // 2) % 4] < u
        b = np.array(prev); b[m] = np.array(im)[m]; im = Image.fromarray(b)
    return im, v, yd_

def sc_yellow(lt):
    t = 25.0 + lt
    z, c = mc_cam(t); v = View(z, c)
    S = mc_static(v)
    im, yd_ = mc_dynamic(S, v, t)
    fg_particles(im, t, hx('#ffe080'), xs=(0, 22), ys=(300, 470))
    a = np.array(sh_compose(im, 0.98))
    a = (a * np.clip(0.6 + YY / 300.0, 0.6, 1.0)[:, :, None]).astype(np.uint8)
    return Image.fromarray(a), v, yd_

# ---- twist: outside shin, paint can slashed, the three dyes ----
SHIN_BOX = (36, 150, 118, 400)                     # x0, y0, x1, y1 (canvas)
def shin_outline():
    x0, y0, x1, y1 = SHIN_BOX
    ys = np.arange(y0, y1)
    u = (ys - y0) / (y1 - y0)
    left = x0 + 6 * u + 3 * np.sin(u * math.pi) * 0.5
    right = x1 - 18 * u + 8 * np.sin(np.clip(u * 1.6, 0, 1) * math.pi) * (u < 0.62)
    return ys, left, right

def draw_shin_out(im, t, bruise_fixed):
    a = np.array(im)
    ys, L, R = shin_outline()
    x0, y0, x1, y1 = SHIN_BOX
    w = x1 - x0 + 12; h = y1 - y0
    blk = skin_block(w, h, 0.36, 2.0)
    gy, gx = np.mgrid[0:h, 0:w].astype(float)
    m = (gx + x0 - 2 >= L[:, None]) & (gx + x0 - 2 <= R[:, None])
    gyx, gxx = gy + y0, gx + x0 - 2
    paint_bruise(blk, gxx, gyx, 86.0, 268.0, 24.0, 32.0, t, 1.7, fixed=bruise_fixed)
    nxm = np.zeros_like(m, float)
    for j in range(h):
        xs = np.flatnonzero(m[j])
        if xs.size: nxm[j, xs] = (xs - xs[0]) / max(1, xs[-1] - xs[0])
    shade = m & (nxm > 0.86)
    blk[shade] = (blk[shade] * 0.84).astype(np.uint8)
    hi = m & (nxm > 0.08) & (nxm < 0.16)
    blk[hi] = np.minimum(255, blk[hi].astype(int) + 14).astype(np.uint8)
    edge = m & ~erode_s(m)
    blk[edge] = SK[0]
    sub = a[y0:y1, x0 - 2:x0 - 2 + w]
    sub[m] = blk[m]
    a[y0:y0 + 3, x0 - 2:x0 - 2 + w][m[:3]] = PN[1]                         # the shorts hem at the top
    return Image.fromarray(a)

def draw_can(d, cx, cy, s=1.0, alpha=1.0):
    """grey pixel paint can with a green label and a green drip (the 'added paint' that never was)"""
    c = lambda h_: mix(P['bg'], hx(h_), alpha)
    w, h = 20 * s, 24 * s
    d.rectangle([cx - w - 1, cy - h - 1, cx + w + 1, cy + h + 1], fill=c('#2a2e36'))
    d.rectangle([cx - w, cy - h, cx + w, cy + h], fill=c('#8a92a0'))
    d.rectangle([cx - w, cy - h, cx - w + 6 * s, cy + h], fill=c('#c0c8d4'))
    d.rectangle([cx + w - 6 * s, cy - h, cx + w, cy + h], fill=c('#5a6270'))
    d.ellipse([cx - w, cy - h - 5 * s, cx + w, cy - h + 5 * s], fill=c('#c0c8d4'), outline=c('#5a6270'))
    d.rectangle([cx - w + 2, cy - 7 * s, cx + w - 2, cy + 10 * s], fill=c('#4fb04a'))
    d.rectangle([cx - w + 2, cy - 7 * s, cx + w - 2, cy - 5 * s], fill=c('#8ae07a'))
    d.rectangle([cx - 3 * s, cy - h - 2 * s, cx + 2 * s, cy - h + 9 * s], fill=c('#4fb04a'))
    d.ellipse([cx - 3.5 * s, cy - h + 7 * s, cx + 2.5 * s, cy - h + 12 * s], fill=c('#4fb04a'))
    d.arc([cx - w + 4, cy - h - 14 * s, cx + w - 4, cy - h + 4 * s], 200, 340, fill=c('#5a6270'), width=max(1, int(2 * s)))

CHIPS = [(194, 206, 0.0), (194, 284, 1.0), (194, 362, 2.0)]
def sc_twist(lt):
    t = 29.0 + lt
    im = grid_world(1.0, (135.0, 240.0))
    im = draw_shin_out(im, t, (hx('#d9b850'), hx('#98b05a'), 0.92, 1.0, 0.25))
    d = ImageDraw.Draw(im)
    if 29.55 <= t < 30.8:                                              # paint can slides in, gets slashed, dithers away
        u = ease((t - 29.55) / 0.35)
        cx = lerp(300, 194, u); cy = 268
        al = 1 - ease((t - 30.35) / 0.4)
        draw_can(d, cx, cy, 1.0, al)
        sl = ease((t - 29.95) / 0.2) * (1 - ease((t - 30.45) / 0.3))
        if sl > 0:
            p0, p1 = (166, 306), (224, 228)
            e = (lerp(p0[0], p1[0], sl), lerp(p0[1], p1[1], sl))
            d.line([p0, e], fill=P['ink'], width=5); d.line([p0, e], fill=(255, 255, 255), width=2)
    for k, (cx, cy, ct) in enumerate(CHIPS):
        u = ease((t - 30.6 - 0.45 * k) / 0.3)
        if u <= 0: continue
        x0, y0, x1, y1 = cx - 34, cy - 30, cx + 34, cy + 30
        sc_ = 0.6 + 0.4 * u
        d.rounded_rectangle([cx - 34 * sc_, cy - 30 * sc_, cx + 34 * sc_, cy + 30 * sc_], 6, fill=P['ink'],
                            outline=_mol_ramp(ct)[2], width=2)
        if u > 0.6:
            draw_mol(d, cx, cy - 2, 0.72, open_u=0.0 if ct == 0 else 1.0, col_t=ct, iron=1.0 if ct == 0 else 0.0,
                     bend=1.0 if ct == 2 else 0.0)
        if k > 0:
            ay = cy - 40
            d.polygon([(cx - 6, ay - 4), (cx + 6, ay - 4), (cx, ay + 4)], fill=mix(P['bg'], P['white'], u))
    if t > 30.6:                                                       # a soft link from the bruise to the chips
        k = ease((t - 30.6) / 0.4)
        for j in range(10):
            x = lerp(124, 156, j / 9); y = 268
            if j % 2 == 0: d.point((x, y), mix(P['bg'], hx('#e8cc6a'), k))
    return compose(fade_top(im), GRID_A, grid=True)

# ---- clock: same green, different ages ----
PATCHES = [(22, 262, 104), (146, 262, 104)]          # x0, y0, size (left: x 28-104 .. right: 148-224 wide 76)
def sc_clock(lt):
    t = 33.0 + lt
    im = grid_world(1.0, (135.0, 240.0))
    a = np.array(im)
    for k, (x0, y0, s) in enumerate(PATCHES):
        w, h = 88, 104
        blk = skin_block(w, h, 0.4, 3.0 + k)
        gy, gx = np.mgrid[0:h, 0:w].astype(float)
        paint_bruise(blk, gx, gy, w * 0.5, h * 0.5, 19.0, 25.0, t, 2.2 + 1.3 * k,
                     fixed=(hx('#7f9e48'), hx('#98b05a'), 0.93, 1.1, 0.0))
        m = np.ones((h, w), bool)
        mm = Image.new("L", (w, h)); ImageDraw.Draw(mm).rounded_rectangle([0, 0, w - 1, h - 1], 8, fill=255)
        m = np.array(mm) > 0
        blk[m & ~erode_s(m)] = SK[0]
        a[y0:y0 + h, x0:x0 + w][m] = blk[m]
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    cx, cy, r = 135, 198, 40                                           # pixel clock with a "?"
    d.ellipse([cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2], fill=P['ink'])
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=hx('#c0c8d4'))
    d.ellipse([cx - r + 3, cy - r + 3, cx + r - 3, cy + r - 3], fill=hx('#161e2f'))
    for k in range(12):
        an = k * math.pi / 6
        d.point((cx + math.cos(an) * (r - 6), cy + math.sin(an) * (r - 6)), hx('#c0c8d4'))
    wild = ease((t - 35.0) / 0.3)
    ang = -math.pi / 2 + (t - 33.0) * (0.6 + 9.0 * wild) + 2.2 * wild * math.sin(t * 7)
    d.line([cx, cy, cx + math.cos(ang) * (r - 9), cy + math.sin(ang) * (r - 9)], fill=hx('#ffd84a'), width=2)
    d.line([cx, cy, cx + math.cos(ang * 0.2) * (r - 14), cy + math.sin(ang * 0.2) * (r - 14)], fill=hx('#c0c8d4'), width=2)
    d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=P['white'])
    d.rectangle([cx - 6, cy - r - 7, cx + 6, cy - r - 3], fill=hx('#c0c8d4'), outline=P['ink'])
    return compose(fade_top(im), GRID_A, grid=True)

def clock_q(D, t):
    """the pulsing '?' in the clock face (full res, crisp)"""
    if not (33.0 <= t < 37.5): return
    p = 1.0 + (0.18 * (0.5 + 0.5 * math.sin(t * 9)) if t > 35.0 else 0.0)
    f = font(int(round(104 * p / 8)) * 8)
    s = "?"; w = f.getlength(s); bb = f.getbbox(s)
    cx, cy = 135 * SC, 198 * SC + 6
    D.text((cx - w / 2, cy - (bb[1] + bb[3]) / 2), s, font=f, fill=YEL, stroke_width=4, stroke_fill=P['ink'])

# ============================== BEAT 1 + 9: the avatar (hook / end) ==============================
HANG_L, HANG_R = ((66, 258), (64, 318)), ((204, 258), (206, 318))
OUT_R, OUT_L = ((214, 262), (224, 300)), ((56, 262), (46, 300))         # brief flag 1: arms out, flapping (hop)
ARM_R_KEYS = [(1.32,) + HANG_R, (1.46,) + OUT_R, (2.12,) + OUT_R, (2.3,) + HANG_R, (2.4,) + HANG_R]
ARM_L_KEYS = [(1.32,) + HANG_L, (1.46,) + OUT_L, (2.12,) + OUT_L, (2.3,) + HANG_L, (2.4,) + HANG_L]
WAG_R = ((222, 250), (226, 205))                                       # brief flag 7: finger wag (elbow out, hand up)
WAG_KEYS = [(41.2,) + HANG_R, (41.55,) + WAG_R, (42.85,) + WAG_R, (43.25,) + HANG_R, (43.4,) + HANG_R]
T_WAG0, T_WAG1 = 41.6, 42.6

def hook_arms(t):
    out = []
    for side, keys in (("R", ARM_R_KEYS), ("L", ARM_L_KEYS)):
        k = _keys(keys, t)
        if k:
            (ex, ey), (hx_, hy_) = k
            if 1.46 <= t < 2.12:
                f = 3 * math.sin(2 * math.pi * 6.0 * (t - 1.46)) * (1 if side == "R" else -1)
                hy_ += f; ey += f * 0.5
            out.append((side, ex, ey, hx_, hy_, 0))
    return tuple(out) or None

def wag_dx(t):
    if not (T_WAG0 <= t < T_WAG1): return 0.0
    return 3.0 * math.sin(2 * math.pi * 4.0 * (t - T_WAG0))

def end_arms(t):
    k = _keys(WAG_KEYS, t)
    if not k: return None
    (ex, ey), (hx_, hy_) = k
    return (("R", ex + wag_dx(t) * 0.4, ey, hx_ + wag_dx(t), hy_, 0),)

def side_dx(t):
    """sidestep to the table (+14 world px), then a step back after the hop"""
    if t < 0.4: return 0.0
    if t < 0.85: return 14.0 * ease((t - 0.4) / 0.45)
    if t < 2.3: return 14.0
    if t < 2.75: return 14.0 * (1 - ease((t - 2.3) / 0.45))
    return 0.0

def hop_dy(t):
    for a_, b_ in ((0.47, 0.54), (0.72, 0.79), (2.37, 2.44), (2.6, 2.67)):
        if a_ <= t < b_: return -1.34
    if 1.42 <= t < 2.18:
        return -6.0 * abs(math.sin(math.pi * (t - 1.42) / 0.38))
    return 0.0

def hook_expr(t):
    if t < 1.0: return "neutral"
    if t < 1.42: return "wince"
    if t < 1.72: return "surprised"
    if t < 2.2: return "wince"
    if t < 2.85: return "worried"
    return "worried_blink" if AV.idle_blink(t, 3.4, 0.12, 0.2) and t < 3.6 else "worried"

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

TABLE = dict(x0=204.0, x1=266.0, top=445.0, front=(448.0, 456.0), legs=((206.0, 212.0), (258.0, 264.0)), shelf=486.0, floor=509.0)
def draw_table(im, v, jolt=0.0):
    """low wooden coffee table at the viewer's right (drawn before the avatar): lit top strip, front face, square legs,
    under-shelf; warm wood (brief sec. 1b)"""
    d = ImageDraw.Draw(im); T = v.T; z = v.z
    j = jolt
    x0, x1 = TABLE['x0'] + j, TABLE['x1'] + j
    for lx0, lx1 in TABLE['legs']:
        P0, P1 = T((lx0 + j, TABLE['front'][1])), T((lx1 + j, TABLE['floor']))
        d.rectangle([P0[0], P0[1], P1[0], P1[1]], fill=K['tableF'], outline=K['tableE'])
        d.line([T((lx1 + j - 1.5, TABLE['front'][1] + 1)), T((lx1 + j - 1.5, TABLE['floor'] - 1))], fill=K['tableS'], width=max(1, int(z)))
    P0, P1 = T((x0 + 3, TABLE['shelf'] - 1.5)), T((x1 - 3, TABLE['shelf'] + 1.5))
    d.rectangle([P0[0], P0[1], P1[0], P1[1]], fill=K['tableS'], outline=K['tableE'])
    P0, P1 = T((x0, TABLE['front'][0])), T((x1, TABLE['front'][1]))
    d.rectangle([P0[0], P0[1], P1[0], P1[1]], fill=K['tableF'], outline=K['tableE'])
    d.line([T((x0 + 1, TABLE['front'][1] - 1.5)), T((x1 - 1, TABLE['front'][1] - 1.5))], fill=K['tableS'], width=max(1, int(z)))
    P0, P1 = T((x0 - 1, TABLE['top'])), T((x1 + 1, TABLE['front'][0]))
    d.rectangle([P0[0], P0[1], P1[0], P1[1]], fill=K['table'], outline=K['tableE'])
    d.line([T((x0, TABLE['top'] + 0.8)), T((x1, TABLE['top'] + 0.8))], fill=mix(K['table'], (255, 255, 255), 0.3), width=1)
    for gx in (222.0, 241.0):                                          # wood grain
        d.line([T((gx + j, TABLE['front'][0] + 2)), T((gx + 6 + j, TABLE['front'][0] + 2))], fill=K['tableS'], width=1)

def draw_shadow(im, v, k=1.0, dx=0.0):
    if k <= 0: return
    a = np.array(im)
    cx, cy = v.T((136.0 + dx, 509.0))
    rx, ry = 62 * v.z * (0.75 + 0.25 * k), 3.2 * v.z
    m = ((XX - cx) / rx) ** 2 + ((YY - cy) / ry) ** 2 < 1
    a[m] = (a[m] * 0.5 + np.array(hx('#0a0d13')) * 0.5).astype(np.uint8)
    im.paste(Image.fromarray(a))

def draw_star(d, X, Y, r, k):
    """impact star: bright yellow-white at full colour; it fades by shrinking, never by darkening"""
    if k <= 0: return
    rs = r * (0.55 + 0.45 * k)
    for sc_, col in ((1.0, P['ink']), (0.86, YEL), (0.5, (255, 248, 220))):
        pts = []
        for i in range(16):
            an = i * math.pi / 8 + 0.2
            rr = rs * sc_ * (1.0 if i % 2 == 0 else 0.45)
            pts.append((X + math.cos(an) * rr, Y + math.sin(an) * rr))
        d.polygon(pts, fill=col)
    for i in range(4):                                                   # little speed ticks
        an = i * math.pi / 2 + 0.6
        d.line([X + math.cos(an) * rs * 1.15, Y + math.sin(an) * rs * 1.15, X + math.cos(an) * rs * 1.5,
                Y + math.sin(an) * rs * 1.5], fill=(255, 248, 220), width=1)

def draw_mark(im, v, cx, cy, k, rows=None):
    """the fresh red mark on the shin (brief 1c: 10 x 14 world, #c9404a centre, #e08070 rim, alpha 0.9)"""
    if k <= 0: return
    a = np.array(im)
    q = np.hypot((v.WX - cx) / 7.5, (v.WY - cy) / 10.5) * (1 + 0.08 * np.sin(np.arctan2(v.WY - cy, v.WX - cx) * 3))
    m = q < 1
    if rows is not None: m &= rows[:, None]
    col = np.where((q < 0.6)[..., None], np.array(K['mark'], float), np.array(K['markR'], float))
    al = 0.9 * k * np.where(q > 0.8, 0.6, 1.0)
    a[m] = (a[m] * (1 - al[m, None]) + col[m] * al[m, None]).astype(np.uint8)
    im.paste(Image.fromarray(a))

ARM_BONE_LINES = [([(199, 195), (204.5, 203), (206, 230), (206, 257)], 3.0), ([(204, 266), (204, 312)], 1.6), ([(208, 265), (208, 311)], 1.6)]
def limb_bones(im, v, limb, reveal, bright=0.75):
    pre = np.array(im)
    lay = im.copy(); d = ImageDraw.Draw(lay); T, z = v.T, v.z
    for mir in (False, True):
        M = (lambda q: (270 - q[0], q[1])) if mir else (lambda q: q)
        for pts, w in ARM_BONE_LINES:
            P_ = [T(M(q)) for q in pts]
            ww = w * z
            if ww >= 2.6: d.line(P_, fill=BONE_R[0], width=int(round(ww)) + 2, joint="curve")
            d.line(P_, fill=BONE_R[3], width=max(1, int(round(ww))), joint="curve")
    a = np.array(lay)
    m = limb & reveal[:, None] & (a != pre).any(2)
    out = pre.copy(); out[m] = (pre[m] * (1 - bright) + a[m] * bright).astype(np.uint8)
    im.paste(Image.fromarray(out))

def body_view(z, c, expr, et, s, tau_bg, arms=None, streak=0.0, st=None, throb=0.0, dx=0.0, dy=0.0, variant="S",
              mark=0.0, star=0.0, jolt=0.0, shadow=1.0, xmark=0.0):
    """avatar view (hook + ending). s = scan line (world y); s <= S0 -> dressed avatar only (the frame-0 path)."""
    base = grid_world(z, c); v = View(z, c); T = v.T
    floaters(ImageDraw.Draw(base), T, z, tau_bg)
    draw_shadow(base, v, shadow, dx)
    draw_table(base, v, jolt)
    cx, cy, sc = AV.anchor_from_cam(z, c)
    cx += dx * z; cy += dy * z
    lift = variant == "SL"
    mx_, my_ = 172.0 + dx + (LIFT[0] if lift else 0), 452.0 + dy + (LIFT[1] if lift else 0)
    def post(img, rows=None):
        if mark > 0: draw_mark(img, v, mx_, my_, mark, rows)
        if star > 0:
            X_, Y_ = T((205.0, 452.0)); draw_star(ImageDraw.Draw(img), X_, Y_, 22 * z / 0.75, star)
    if s <= S0:
        lay = lay_at(cx, cy, sc, expr, 0.0, et, variant, arms)
        base.paste(lay.front, (0, 0), lay.front)
        post(base)
        return compose(base, bd_body(tau_bg), grid=True)
    layx = lay_at(cx, cy, sc, expr, 1.0, et, variant, arms)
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
        a = np.array(Xi); dimm(a, win, 0.8)
        leg_parts(a, v, win & (v.WY > 340), st['t'], bright=1.0, muscle=0.75)
        stages['G'] = _masked(Image.fromarray(a), B0, win)
    out = np.array(B0)
    rows = np.zeros(LH, int)
    for k, L in enumerate((LAG_R, LAG_N, LAG_G)): rows[wy_row < s - L] = k + 1
    for k, key in ((1, 'R'), (2, 'N'), (3, 'G')):
        sel = rows == k
        if sel.any() and key in stages: out[sel] = stages[key][sel]
    Xim = Image.fromarray(out); Xim.paste(layx.front, (0, 0), layx.front)
    am, hm = AV.limb_masks(cx, cy, sc, arms)
    limb_bones(Xim, v, am | hm, wy_row < s - LAG_B)
    if throb > 0:                                                      # the bumped shin throbs with the heartbeat
        a = np.array(Xim)
        X_, Y_ = T((166.0 + dx, 455.0 + dy))
        e = np.hypot((XX - X_) / (9 * z + 2 * throb * z), (YY - Y_) / (28 * z + 3 * throb * z))
        ring = (np.abs(e - 1) < 0.07) & (wy_row < s - LAG_G)[:, None]
        a[ring] = (a[ring] * (1 - 0.9 * throb) + np.array(GLOW) * 0.9 * throb).astype(np.uint8)
        Xim = Image.fromarray(a)
    if xmark > 0:
        d = ImageDraw.Draw(Xim); X_, Y_ = T((mx_, my_)); rx, ry = 6 * z, 8 * z
        rv = (wy_row < s - LAG_G)
        if 0 <= int(Y_) < LH and rv[int(Y_)]:
            for k in range(12):
                a0 = k * 30 + et * 60
                d.arc([X_ - rx, Y_ - ry, X_ + rx, Y_ + ry], a0, a0 + 16, fill=mix(P['bg'], GLOW, xmark), width=max(1, int(z * 0.6)))
    if s < S1 + 40:
        Dim = base.copy()
        layd = lay_at(cx, cy, sc, expr, 0.0, et, variant, arms)
        Dim.paste(layd.front, (0, 0), layd.front)
        post(Dim)
        al = np.clip((s - wy_row) / 10.0, 0, 1)[:, None]
        pick = BAY < al
        o = np.array(Dim); xa = np.array(Xim); o[pick] = xa[pick]
        Xim = Image.fromarray(o)
        if S0 < s < S1 - 0.5:
            ys = int(round((s - c[1]) * z + LH / 2))
            x0, x1 = max(0, int(T((50, 0))[0])), min(LW, int(T((220, 0))[0]))
            a = np.array(Xim).astype(float)
            for dy_, k in ((-3, 0.12), (-2, 0.22), (-1, 0.4), (1, 0.4), (2, 0.22), (3, 0.12)):
                y = ys + dy_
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
        z = HOOK_Z + (DIVE_Z - HOOK_Z) * u ** 2; c = (lerp(HOOK_C[0], DIVE_TO[0], e), lerp(HOOK_C[1], DIVE_TO[1], e))
        streak = max(0.0, u - 0.2) / 0.8
    return z, c, s, streak

def sc_hook(t):
    z, c, s, streak = hook_state(t)
    lift = 1.42 <= t < 2.18
    jolt = (4.0, 2.7, -1.3, 0.7, 0.0)[int((t - 1.0) * FPS)] if 1.0 <= t < 1.0 + 5 / FPS else 0.0   # ~3 canvas px kick
    return body_view(z, c, hook_expr(t), t, s, t, arms=hook_arms(t), streak=streak, st=GR.fed_state(t), throb=throb_at(t),
                     dx=side_dx(t), dy=hop_dy(t), variant="SL" if lift else "S", mark=ease((t - 2.18) / 0.15),
                     star=max(0.0, 1 - (t - 1.0) / 0.35) if t >= 1.0 else 0.0, jolt=jolt,
                     shadow=1.0 - 0.5 * min(1.0, -hop_dy(t) / 6.0) if lift else 1.0, xmark=ease((t - 3.8) / 0.2))

def tau_end(t): return round((t - (TOTAL - 1 / FPS)) * FPS) / FPS        # == 0 on the last frame (== frame 0)

def out_state(t):
    lt = t - 37.5
    if lt < 0.7:
        e = eio(lt / 0.7)
        z = math.exp(lerp(math.log(DIVE_Z), math.log(HOOK_Z), e)); c = (lerp(DIVE_TO[0], HOOK_C[0], e), lerp(DIVE_TO[1], HOOK_C[1], e))
    else: z, c = HOOK_Z, HOOK_C
    if lt < 0.7: s = S1 + 40
    elif lt < 2.3: s = lerp(S1 + 40, S0, eio((lt - 0.7) / 1.6))
    else: s = S0
    if t < 39.8: expr = "hopeful"
    elif t < 40.6: expr = "relieved"
    elif t < 41.45: expr = "glance_r"
    elif t < 43.0: expr = "stern"
    elif t < 43.6: expr = "smile"
    else: expr = "neutral"
    return z, c, s, expr

def sc_out(t):
    z, c, s, expr = out_state(t)
    arms = end_arms(t) if t < 43.5 else None
    return body_view(z, c, expr, t, s, tau_end(t), arms=arms, st=GR.fed_state(t))

def finger_full(D, t):
    """the wagging index finger, drawn at full resolution on the VR hand (06 v2 trick for close-up hands)"""
    k = _keys(WAG_KEYS, t)
    if not k or t >= 43.5: return
    (ex, ey), (hx_, hy_) = k
    if abs(hy_ - WAG_R[1][1]) > 6: return
    v = View(HOOK_Z, HOOK_C)
    cx, cy, sc = AV.anchor_from_cam(HOOK_Z, HOOK_C)
    X, Y = AV.world_to_screen((hx_ + wag_dx(t), hy_), cx, cy, sc)
    X, Y = X * SC, Y * SC
    tilt = 0.18 + 0.12 * (wag_dx(t) / 3.0)
    L, w = 30, 9
    bx, by = X + 2, Y - 14
    tx, ty = bx + math.sin(tilt) * L, by - math.cos(tilt) * L
    D.line([bx, by, tx, ty], fill=SK[0], width=w + 6)
    D.line([bx, by, tx, ty], fill=SK[2], width=w)
    D.line([bx - 2, by, tx - 2, ty], fill=SK[3], width=3)
    D.ellipse([tx - w / 2 - 3, ty - w / 2 - 3, tx + w / 2 + 3, ty + w / 2 + 3], fill=SK[0])
    D.ellipse([tx - w / 2, ty - w / 2, tx + w / 2, ty + w / 2], fill=SK[2])
    D.line([tx + w / 2 - 1, ty, bx + w / 2 - 1, by], fill=SK[1], width=2)

# ============================== compositor ==============================
def draw_lo(name, lt):
    t = lt + START[name]
    info = {}
    if name == "hook":
        if t < T_FLASH: return sc_hook(t), info
        v = View(DIVE_Z, DIVE_TO)
        im = compose(fade_top(leg_xray(v, t)), GRID_A, grid=True)
        info['v'] = v; draw_mini(im, t); return im, info
    if name in ("end", "settle"):
        return sc_out(t), info
    if name == "leak": im, v, kind = sc_leak(lt); info['kind'] = kind
    elif name == "burst": im, v = sc_burst(lt)
    elif name == "crew": im, v = sc_crew(lt)
    elif name == "snip": im, v, yd_ = sc_snip(lt); info['yd'] = yd_
    elif name == "yellow": im, v, yd_ = sc_yellow(lt); info['yd'] = yd_
    elif name == "twist": im = sc_twist(lt); v = None
    elif name == "clock": im = sc_clock(lt); v = None
    info['v'] = v
    if t < 29.2:
        draw_inset(im, t)
        draw_mini(im, t)
    draw_cameo(im, t)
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
    if name == "leak" and info.get('kind') == "cut":
        cc = hx('#ffb0a0')
        if t < 9.0: add(7.6, 8.85, pl2("BLOOD VESSEL", "CAPILLARY", cc), 330, 700, WT((122.0, float(cap_y(122.0)) - CAP_R + 0.3)), cc)
        rc = hx('#ff8a7a')
        tgt = PUD[_nearest(141.0, 272.0)]
        add(10.0, 12.3, pl2("RED CELLS", "ERYTHROCYTES", rc), 320, 1060, WT((tgt[0], tgt[1])), rc)
    elif name == "burst":
        bc = hx('#ffb0a0'); i0 = BURSTS[0][0]
        sw, _ = burst_state(i0, min(t, 13.69))
        rr_ = 1.85 * (1 + 1.6 * sw)
        add(13.45, 14.6, one("BURST RED CELL", bc, LSM), BURST_LAB[0][0], BURST_LAB[0][1], WT((PUD[i0][0] + rr_ * 0.6, PUD[i0][1] - rr_ * 0.8)), bc)
        dc = hx('#ff8a6a')
        pts, _ = dye_cloud(i0, t)
        if pts:
            tgt = max(pts, key=lambda q: q[0] + 0.6 * q[1])                # a speck on the cloud's lower-right edge
            add(14.75, 16.8, pl2("RED DYE", "HAEMOGLOBIN", dc), BURST_LAB[1][0], BURST_LAB[1][1], WT((tgt[0], tgt[1])), dc)
    elif name == "crew":
        mc = hx('#fff2d6')
        if t < 20.5:
            m = MACS[2]; mx, my = mac_pos(m, t)
            add(18.75, 20.4, pl2("CLEAN-UP CELL", "MACROPHAGE", mc), CREW_LAB[0], CREW_LAB[1], WT((mx - 0.5, my - m['R'] * 0.9)), mc)
    elif name == "snip":
        rc = hx('#ff8a7a'); gc = hx('#a8f08a')
        R_ = RINGS[0]
        (cx, cy), op, col, iron, cut = ring_state(R_, t)
        X_, Y_ = v.T((cx, cy)); sc_ = v.z * 1.25
        add(22.0, 23.15, pl2("RED DYE", "HAEM", rc), 600, 1292, mol_anchor(X_, Y_, sc_, op, 0.0, R_['rot'] * op), rc)
        add(23.55, 24.85, pl2("GREEN DYE", "BILIVERDIN", gc), 600, 1292, mol_anchor(X_, Y_, sc_, op, 0.0, R_['rot'] * op), gc)
    elif name == "yellow":
        yc = YEL
        Y_s = YSTRIPS[1]
        if t < 26.6:
            bend = ease((t - Y_s['t'] - 0.1) / 0.35)
            X_, Y_ = v.T((Y_s['c'][0] + 1.2 * math.sin(t + 1), Y_s['c'][1]))
            add(25.75, 26.55, pl2("YELLOW DYE", "BILIRUBIN", yc), 330, 1040,
                mol_anchor(X_, Y_, v.z * 0.8, 1.0, bend, Y_s['rot'] * (1 - 0.6 * bend)), yc)
        yd_ = info.get('yd') or []
        trk = [p for p in yd_ if p[2] == 6]
        if trk:
            x, y, _ = trk[0]
            if 150 < y < 260:
                add(27.45, 28.85, one("CARRIED AWAY", yc, LSM), 380, 640, v.T((x, y)), yc, fade=0.2)
    elif name == "clock":
        nc = hx('#f6dcc0')
        sw = t >= 35.45
        a_on = 33.9 if not sw else 35.6
        a_off = 35.3 if not sw else 37.3
        L1, L2 = ("NEWER", "OLDER") if not sw else ("OLDER", "NEWER")
        add(a_on, a_off, [[(L1, LSM, nc)], [("BRUISE", LSM, mix(nc, P['dim'], 0.3))]], 264, 1486, (66.0, 342.0), nc)
        add(a_on + 0.15, a_off, [[(L2, LSM, nc)], [("BRUISE", LSM, mix(nc, P['dim'], 0.3))]], 760, 1486, (190.0, 342.0), nc)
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
            l = max(0.0, min(LW - bw, (LW - bw) / 2)); tp = max(0.0, min(LH - bh, (LH - bh) / 2))
            big = im.resize((W, H), Image.NEAREST, box=(l, tp, l + bw, tp + bh))
    if big is None: big = im.resize((W, H), Image.NEAREST)
    if name == "end": finger_full(ImageDraw.Draw(big), t)
    if name == "clock":
        D = ImageDraw.Draw(big); D.fontmode = "1"; clock_q(D, t)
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
    D = ImageDraw.Draw(big); D.fontmode = "1"
    draw_hud(D, t)
    draw_meter(D, t)
    draw_step(D, t)
    draw_inset_title(D, t)
    draw_captions(D, t)
    return big

# timing hooks for the audio script (global seconds)
def wipe_times(): return [START[n] for n in WIPE_IN]
def burst_times(): return sorted(ts + SWELL for _, ts in BURSTS)
def snip_times(): return [R_['cut'] for R_ in RINGS]
def tweak_times(): return [y['t'] for y in YSTRIPS]
