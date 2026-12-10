"""Holding your breath v2 (45 s) -- scenes, timeline, overlays, frame(t).
Structure follows scenes_breath.py / scenes_gum.py. Read-only reuse of lib.py, avatar.py (variant A), scenes_gum.py and
scenes_breath.py (nothing there is changed). Anatomy follows out/breath_v2/anatomy_brief.md (+ v1 brief):
front view, person's left = viewer's right; organs in avatar world coords pushed through the avatar camera."""
from lib import *
import scenes_gum as SG
import scenes_breath as SB
import avatar as AV
from scenes_gum import (BAYER4, YY, XX, compose, bd_body, floaters, hud_line, vessel_path, rbc_dim, CAP_SZ,
                        LIVER_PTS, GUT_STOM, SPINE, SPLEEN, DIAPH, TRACH, LIV, BODY_FILL, BODY_LINE)
from scenes_breath import (B, dot, o2dot, co2dot, hdot, rbc_s, rbc_big, cam, cam_inv, erode, put_inset, pmask, emask,
                           ramp_of, shade, vgrad, rib_x, diaph_be, diaph_curve, diaph_y, LUNG_RAMP, FISS_R, FISS_L,
                           BR_TREE, draw_diaph, fade_top, dim_layer, bd_lung, bd_tis, bd_brain, AL_C, cell3_col,
                           mag_content, MAG_R, glottis_img, hw_pons, hw_med, PONS_P, MED_P, MID_P, ART_P, CBR, CBL,
                           arteries, pv_at, H_RA, H_RV, H_LV, H_LAU, H_RAU, H_IVG, H_AVG, AORTA, AO_BR, SVC, PT, PT_BR)
from kit import _masked, grid_world, lab   # moved to kit.py

TOTAL = 45.0
SCN = [("hook", 0.0, 5.0), ("alveolus", 5.0, 10.0), ("acid", 10.0, 15.0), ("brain", 15.0, 20.0), ("sensor", 20.0, 25.0),
       ("rhythm", 25.0, 32.0), ("twitch", 32.0, 36.0), ("gasp", 36.0, 40.0), ("out", 40.0, 44.0), ("end", 44.0, 45.0)]
WIPE_IN = {"acid", "brain", "twitch", "out"}        # slice-wipes; hook->alveolus = flash, brain->sensor->rhythm = zoom
WIPE = 0.5
BIG, SM = 48, 40                                    # label sizes (multiples of 8 -> whole Silkscreen pixels)
MINI_POS = (6, 42)
ORANGE, BELL = hx('#ff9a30'), hx('#ffb347')
GLOW = hx('#ffd070')

# ============================== captions (global time) ==============================
HLC = {"breath": P['amber'], "oxygen": B['o2'], "dipped": P['amber'], "gone": B['o2'], "make": hx('#9fd8c8'),
       "acid": B['hp'], "brain fluid": hx('#8ac0c8'), "smoke alarm": BELL, "left": B['o2'], "never stops": P['green'],
       "hold it back": hx('#ff9a50'), "diaphragm": hx('#f0a0c0'), "shut door": hx('#e0c8c0'), "Alarm": P['amber'],
       "empty": B['o2']}
CAPS = [(0.3, 3.8, 0, "Hold your **breath**."), (2.0, 3.8, 1, "Out of **oxygen**?"),
        (5.0, 10.0, 0, "Oxygen **dipped**,"), (5.0, 10.0, 1, "not **gone**."),
        (10.0, 15.0, 0, "Your cells **make** CO2."), (10.0, 15.0, 1, "In blood it turns **acid**."),
        (15.0, 20.0, 0, "CO2 slips into **brain fluid**"), (15.0, 20.0, 1, "and turns to **acid** there."),
        (20.0, 25.0, 0, "It's a **smoke alarm**:"), (20.0, 25.0, 1, "rings with air **left**."),
        (25.3, 28.9, 0, "Your brain **never stops**"), (25.3, 28.9, 1, "the breathing beat."),
        (28.9, 32.5, 0.5, "You only **hold it back**."),
        (32.5, 36.0, 0, "Your **diaphragm** twitches"), (32.5, 36.0, 1, "against a **shut door**."),
        (36.0, 40.0, 0, "You gasp while"), (36.0, 40.0, 1, "oxygen is **left**."),
        (40.0, 43.5, 0.5, "**Alarm**, not **empty**.")]
CAP_Y0, CAP_LH = 219, 62                            # slot 0 top (full res); slot 1 = +62

def cap_line(D, s, y, alpha):
    f = font(CAP_SZ)
    segs, hl = [], False
    for k, part in enumerate(s.split("**")):
        if part: segs.append((part, HLC.get(part.strip(" .,:?"), P['amber']) if k % 2 else P['white']))
    w = sum(f.getlength(p) for p, _ in segs)
    x = W / 2 - w / 2
    for p, col in segs:
        c = mix(P['bg'], col, alpha) if alpha < 1 else col
        D.text((x, y), p, font=f, fill=c, stroke_width=6, stroke_fill=P['ink'])
        x += f.getlength(p)

def draw_captions(D, t):
    for t0, t1, slot, s in CAPS:
        if t0 <= t < t1:
            a = ease((t - t0) / 0.15) if t0 > 0 else 1.0
            if t1 in (43.5, 3.8): a = min(a, ease((t1 - t) / 0.2))          # fades: end of beat 9 / before the dive
            cap_line(D, s, CAP_Y0 + slot * CAP_LH, a)

HUD_SZ2 = 48
def hud2(D, s, col=None, x=50, y=104):
    col = col or P['white']
    for ox in (0, 20):
        D.polygon([(x + ox - 2, y - 3), (x + ox + 18, y + 14), (x + ox - 2, y + 31)], fill=P['ink'])
        D.polygon([(x + ox, y), (x + ox + 15, y + 14), (x + ox, y + 28)], fill=col)
    f = font(HUD_SZ2); top = f.getbbox(s)[1]
    D.text((x + 50, y - top), s, font=f, fill=col, stroke_width=4, stroke_fill=P['ink'])

def draw_hud(D, t):
    if 10.0 <= t < 32.0: hud2(D, "EASY PHASE")
    elif 32.0 <= t < 40.0: hud2(D, "STRUGGLE PHASE", P['amber'] if 32.0 <= t < 32.6 else None)
    elif 40.0 <= t < 41.5:
        a = 1 - ease((t - 40.5) / 1.0)
        if a > 0.02: hud2(D, "STRUGGLE PHASE", mix(P['bg'], P['white'], a))

# ============================== labels (full res) ==============================

def pl(plain, sci, col, sci_col=None):
    """one line: plain word (48) + science word (40, dimmer)"""
    return [[(plain, BIG, col), (sci.upper(), SM, sci_col or mix(col, P['dim'], 0.3))]]

# ============================== mini-map ==============================
MINI_ICON = AV.mini_icon("A", 1.0, True)
def mini_px(wx, wy):
    mx, my = AV.mini_xy(wx, wy); return int(math.floor(mx - 0.5)), int(math.floor(my - 0.5))
MARK = {"alveolus": (104, 210), "acid": (112, 345), "brain": (135, 137), "sensor": (135, 137), "rhythm": (135, 141),
        "glottis": (135, 165), "diaph": (135, 232)}

def draw_mini(im, name, lt):
    d = ImageDraw.Draw(im)
    x0, y0 = MINI_POS
    d.rectangle([x0 - 2, y0 - 2, x0 + AV.MINI_W + 1, y0 + AV.MINI_H + 1], fill=P['ink'], outline=BODY_LINE)
    im.paste(MINI_ICON, MINI_POS)
    k = name
    if name == "twitch": k = "glottis" if lt < 1.5 else "diaph"
    if name == "gasp": k = "glottis" if lt < 0.8 else "diaph"
    if name == "hook": k = "alveolus"
    mx, my = mini_px(*MARK[k]); px, py = x0 + mx, y0 + my
    per = 0.5 if name == "sensor" else 1.0
    on = (lt % per) < per / 2
    if name in ("brain", "sensor", "rhythm"):                      # on the mini face: bright ring + dot, pulsing
        r = 3 + int(((lt % per) / per) * 3)
        d.ellipse([px + 0.5 - r - 1, py + 0.5 - r - 1, px + 1.5 + r, py + 1.5 + r], outline=P['ink'])
        d.ellipse([px + 0.5 - r, py + 0.5 - r, px + 0.5 + r, py + 0.5 + r], outline=GLOW if r < 5 else mix(GLOW, P['ink'], 0.4))
        d.rectangle([px - 1, py - 1, px + 2, py + 2], fill=P['ink']); d.rectangle([px, py, px + 1, py + 1], fill=P['white'] if on else GLOW)
        return
    if on:
        d.rectangle([px - 1, py - 1, px + 2, py + 2], fill=P['ink']); d.rectangle([px, py, px + 1, py + 1], fill=GLOW)
    else:
        d.rectangle([px, py, px + 1, py + 1], fill=hx('#7a5a20'))

# ============================== AVATAR BODY: organs in avatar world coords ==============================
RIB_ENV2 = [(178, 10), (182, 36), (188, 48), (198, 56), (212, 60), (244, 58), (262, 57)]     # N2: skin margin at the bottom
def renv(y, b):
    return float(np.interp(y, [p[0] for p in RIB_ENV2], [p[1] for p in RIB_ENV2])) + rib_x(b)

def _ly(y): return 173 + (y - 168) * 27 / 32 if y < 200 else y              # S3: lung apex 168 -> 173
LUNG_R2 = [(x, _ly(y)) for x, y in SG.LUNG_R]
LUNG_L2 = [(x, _ly(y)) for x, y in SB.LUNG_LT_B]
def lung_tf(p, b, cx):
    return (cx + (p[0] - cx) * (1 + 0.03 * b + 0.06 * max(0.0, b - 1)), 173 + (p[1] - 173) * (1 + 0.16 * diaph_be(b)))

def paint_lungs2(im, T, z, b, cur, WX, WY, bright=0.0):
    lw = max(1, int(round(z)))
    env = [(135 + renv(y, b) - 3, y) for y in range(172, 272, 2)] + [(135 - renv(y, b) + 3, y) for y in range(270, 171, -2)]
    em = pmask(im.size, [T(q) for q in env])
    am = pmask(im.size, [T(q) for q in cur] + [T((cur[-1][0], 120)), T((cur[0][0], 120))])
    a = np.array(im)
    q = max(1, round(z / 1.5))
    h = np.abs(np.modf(np.sin(np.floor(WX * q) * 12.9898 + np.floor(WY * q) * 78.233) * 43758.5453)[0])
    med = np.clip(1 - np.abs(WX - 135) / 60, 0, 1)
    ramp = tuple(mix(c, hx('#8a78b0'), 0.3 * bright) for c in LUNG_RAMP)
    for pts, cx, fis in ((LUNG_R2, 106, FISS_R), (LUNG_L2, 168, FISS_L)):
        m = pmask(im.size, [T(lung_tf(p, b, cx)) for p in pts]) & em & am
        if not m.any(): continue
        shade(a, m, ramp, vgrad(m, 0.95, 0.25) + 0.25 * med - 0.1)
        inner = erode(m)
        a[inner & (h > 0.9)] = mix(hx('#3c3150'), hx('#6a5a8a'), bright)        # alveolar speckle
        a[inner & (h < 0.06)] = hx('#18131f')
        lm = Image.new("L", im.size); ld = ImageDraw.Draw(lm)
        for br in BR_TREE[cx]: ld.line([T(lung_tf(p, b, cx)) for p in br], fill=255, width=lw)
        a[(np.array(lm) > 0) & inner] = hx('#4a586c')                           # bronchial tree
        fm = Image.new("L", im.size); fd = ImageDraw.Draw(fm)
        for p0, p1 in fis: fd.line([T(lung_tf(p0, b, cx)), T(lung_tf(p1, b, cx))], fill=255, width=lw + (1 if z >= 1.5 else 0))
        f_ = (np.array(fm) > 0) & m
        a[f_] = hx('#7a68a0')                                                   # lobe fissures
        f2 = np.zeros_like(f_); f2[1:] = f_[:-1]
        a[f2 & m & ~f_] = hx('#0c0910')
    im.paste(Image.fromarray(a))

def abdo2(im, T, z, b, tw):
    """spleen (behind, N1), stomach (viewer's right) over its front, liver (viewer's left, across the midline)"""
    lw = max(1, int(round(z)))
    sh = lambda pts, dy: [(x_, y_ + dy) for x_, y_ in pts]
    dl = 10 * diaph_be(b) + tw; ds = 8 * diaph_be(b) + tw
    a = np.array(im)
    msp = emask(im.size, [T((180, 246 + ds)), T((190, 262 + ds))])
    shade(a, msp, ramp_of(SPLEEN), vgrad(msp))
    ms = pmask(im.size, [T(q) for q in sh(GUT_STOM.pts, ds)])
    shade(a, ms, ramp_of(hx('#2e1c2e')), vgrad(ms, 0.95, 0.2))
    ml = pmask(im.size, [T(q) for q in sh(LIVER_PTS, dl)])
    shade(a, ml, ramp_of(LIV), vgrad(ml, 1.05, 0.1))
    im.paste(Image.fromarray(a)); d = ImageDraw.Draw(im)
    for row in ([(150, 262), (162, 258), (176, 262)], [(148, 270), (164, 268), (178, 271)], [(152, 277), (166, 276)]):
        d.line([T((x, y + ds)) for x, y in row], fill=hx('#1e121c'), width=lw)
    d.ellipse([T((161, 240 + ds)), T((171, 246 + ds))], fill=hx('#3a2c40'))                       # fundus gas bubble
    d.line([T((130, 232 + dl)), T((126, 246 + dl)), T((124, 258 + dl))], fill=hx('#241410'), width=lw)
    d.ellipse([T((107, 259 + dl)), T((115, 265 + dl))], fill=hx('#2e2e1c'), outline=hx('#1e1e12'))

def spine2(d, T, z):
    for yy in range(146, 172, 6):                                   # cervical spine (dim, behind the trachea)
        d.rectangle([T((131, yy)), T((139, yy + 4))], fill=mix(SPINE, BODY_FILL, 0.35))
    for yy in range(172, 356, 8):
        d.rectangle([T((132, yy)), T((138, yy + 5))], fill=SPINE)
        d.line([T((132, yy)), T((138, yy))], fill=hx('#2e3a52'), width=1)

def airway2(d, T, z, glottis_lines=True):
    """S1: thyroid shield y 159-170, glottis (135,165), cricoid 171-173, trachea 173 -> carina (135,198)"""
    lw = max(1, int(round(z)))
    w4 = max(2, int(round(4 * z)))
    d.line([T((135, 172)), T((135, 198))], fill=hx('#2e3a4a'), width=w4 + 2)
    d.line([T((135, 172)), T((135, 198))], fill=TRACH, width=w4)
    for y in np.arange(175, 197, 2.5): d.line([T((133.2, y)), T((136.8, y))], fill=hx('#6e82a0'), width=1)
    for pts, w in (([(135, 198), (126, 205), (118, 212)], 2.6), ([(135, 198), (146, 205), (154, 214)], 2.2)):
        ww = max(1, int(round(w * z)))
        d.line([T(q) for q in pts], fill=hx('#2e3a4a'), width=ww + 2)
        d.line([T(q) for q in pts], fill=TRACH, width=ww)
    d.polygon([T(q) for q in [(130, 159), (140, 159), (139, 166), (135, 170), (131, 166)]], fill=hx('#5e7088'), outline=hx('#8a9cb4'))
    d.line([T((133, 159)), T((135, 161)), T((137, 159))], fill=hx('#2e3a4a'), width=lw)          # thyroid notch
    d.line([T((131, 171.5)), T((139, 171.5))], fill=hx('#aab8cc'), width=max(1, int(round(1.6 * z))))   # cricoid
    if glottis_lines:
        d.line([T((133, 165)), T((135, 168))], fill=hx('#e0d0c8'), width=1)
        d.line([T((137, 165)), T((135, 168))], fill=hx('#e0d0c8'), width=1)

def rib_lines2(b, jit=0.0):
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
STERN2 = [[(130, 178), (140, 178), (139, 191), (131, 191)], [(131, 192), (139, 192), (139.5, 221), (130.5, 221)],
          [(132, 222), (138, 222), (135, 229)]]                     # N3: sternal angle at 191/192

def _blend_drawn(im, draw_fn, alpha):
    base = np.array(im)
    lay = im.copy(); draw_fn(ImageDraw.Draw(lay))
    la = np.array(lay); m = (la != base).any(2)
    out = base.copy(); out[m] = (base[m] * (1 - alpha) + la[m] * alpha).astype(np.uint8)
    im.paste(Image.fromarray(out))

def ribs_overlay(im, T, z, b, jit=0.0, ic=None, a_rib=0.55, a_ic=0.4):
    """S4: ribs, cartilage, sternum, clavicles and intercostals drawn AFTER the heart as a dim overlay"""
    lw = max(1, int(round(z)))
    R = rib_lines2(b, jit); ic = ic or B['icost']
    def icost(d):
        if z < 1.25: return
        for sg in (1, -1):
            for i in range(7):
                p1, p2 = Path(R[(sg, i)]), Path(R[(sg, i + 1)])
                for f in np.arange(0.3, 0.97, 0.085):
                    x1, y1 = p1.at(p1.L * f); _, y2 = p2.at(p2.L * f)
                    d.line([T((x1, y1 + 1.5)), T((x1 - sg * 2.2, y2 - 1.5))], fill=ic, width=lw)
    def bones(d):
        for pts in STERN2:
            d.polygon([T(q) for q in pts], fill=mix(RIB_B, BODY_FILL, 0.35), outline=RIB_HI)
        for sg in (1, -1):
            cl = [T((135 + sg * 5, 178 - b)), T((135 + sg * 26, 176 - b)), T((135 + sg * 52, 184 - b))]
            d.line([(x, y + lw) for x, y in cl], fill=RIB_SH, width=lw); d.line(cl, fill=RIB_B, width=lw + (1 if z >= 1.5 else 0))
            for i in range(8):
                pts = R[(sg, i)]
                c1 = (lerp(pts[0][0], pts[1][0], 0.55), lerp(pts[0][1], pts[1][1], 0.55))
                d.line([T(pts[0]), T(c1)], fill=CART, width=lw)
                bone = [T(c1)] + [T(q) for q in pts[1:]]
                d.line([(x, y + lw) for x, y in bone], fill=RIB_SH, width=lw)
                d.line(bone, fill=RIB_B, width=lw)
                if z >= 1.5: d.line([(x, y - 0.5 * lw) for x, y in bone], fill=RIB_HI, width=1)
    _blend_drawn(im, icost, a_ic)
    _blend_drawn(im, bones, a_rib)

def heart2(im, T, z, b, hb):
    """S2: HEART_DX = 0 (x 127-167); RA viewer's left, LV + apex viewer's right"""
    lw = max(1, int(round(z)))
    H = lambda pts, dx=0: [T((147 + dx + (x - 147) * 1.1 * hb, 215 + (y - 215) * 1.1 * hb + 3 * min(b, 1.0) + 2 * max(0.0, b - 1))) for x, y in pts]
    d = ImageDraw.Draw(im)
    d.polygon(H(SVC), fill=hx('#4e1a2c'), outline=hx('#2e0e1a'))
    for br in AO_BR: d.line(H(br, 2), fill=hx('#7a1e2c'), width=max(1, int(round(2 * z))))
    ao = H(AORTA[:2]) + H(AORTA[2:], 2)
    d.line(ao, fill=hx('#5a141e'), width=max(2, int(round(5 * z))), joint='curve')
    d.line(ao, fill=hx('#a02a38'), width=max(1, int(round(3.4 * z))), joint='curve')
    d.line([(x - 0.8 * z, y - 0.8 * z) for x, y in ao], fill=hx('#c85060'), width=1)
    a = np.array(im)
    for pts, base, dv in ((H_LV, hx('#561a28'), -0.1), (H_RV, hx('#68222f'), 0.05), (H_RA, hx('#702a3a'), 0.0),
                          (H_LAU, hx('#7a3040'), 0.1), (H_RAU, hx('#7a3040'), 0.1)):
        m = pmask(im.size, H(pts))
        shade(a, m, ramp_of(base), vgrad(m, 1.0, 0.25) + dv)
    im.paste(Image.fromarray(a)); d = ImageDraw.Draw(im)
    for g in (H_IVG, H_AVG):
        if z >= 1.5: d.line(H(g), fill=hx('#8a6a3a'), width=max(1, int(round(1.6 * z))))
        d.line(H(g), fill=hx('#c03848'), width=1)
    pt = H(PT)
    d.line(pt, fill=hx('#3e1222'), width=max(2, int(round(4.6 * z)))); d.line(pt, fill=hx('#7a2a44'), width=max(1, int(round(3.2 * z))))
    for br in PT_BR: d.line(H(br), fill=hx('#6a2440'), width=max(1, int(round(2 * z))))

def heart_hb(phase, amp=0.09): return 1 + amp * max(0.0, math.sin(2 * math.pi * phase)) ** 6

# ---- the body view: grid + avatar + organs (scan reveal per row) ----
S0, S1 = 156.0, 344.0                     # scan line world y: start (neck under the chin) .. end (under the hem band)
LAG = (8, 20, 32)                          # ribs, lungs, heart/diaphragm/liver lag the line (v2 brief sec 2)
S_ALL = 9999.0



def body_view(z, c, b, expr, et, s, hb, tau_bg, tw=0.0, jit=0.0, dimf=None, lung_bright=0.0, glottis_lines=True,
              post=None, streak=0.0, contracting=False):
    """returns low-res RGB frame. s = scan line (world y); s <= S0 -> dressed avatar only (frame-0 path)."""
    base = grid_world(z, c); T = cam(z, c)
    floaters(ImageDraw.Draw(base), T, z, tau_bg)
    cx, cy, sc = AV.anchor_from_cam(z, c)
    if s <= S0:
        lay = AV.avatar_layers(cx, cy, sc, expr, b, 0.0, et, "A")
        base.paste(lay.front, (0, 0), lay.front)
        return compose(base, bd_body(tau_bg), grid=True)
    WX, WY = cam_inv(z, c)
    layx = AV.avatar_layers(cx, cy, sc, expr, b, 1.0, et, "A")
    win = layx.window
    B0 = base.copy(); B0.paste(layx.back, (0, 0), layx.back)
    wy_row = (np.arange(LH) - LH / 2) / z + c[1]
    need_R, need_LR, need_F = (bool((wy_row < s - L).any()) for L in LAG)
    stages = {}
    if need_R:
        R = B0.copy(); ribs_overlay(R, T, z, b, jit); stages['R'] = _masked(R, B0, win)
    if need_LR:
        X = B0.copy(); d = ImageDraw.Draw(X)
        spine2(d, T, z); airway2(d, T, z, glottis_lines)
        cur = diaph_curve(b, tw)
        paint_lungs2(X, T, z, b, cur, WX, WY, lung_bright)
        LRi = X.copy(); ribs_overlay(LRi, T, z, b, jit); stages['LR'] = _masked(LRi, B0, win)
        if need_F:
            abdo2(X, T, z, b, tw)
            d = ImageDraw.Draw(X)
            dcol = B['dia2'] if contracting else DIAPH
            draw_diaph(d, T, z, cur, dcol, mix(B['tendon'], DIAPH, 0.45))
            heart2(X, T, z, b, hb)
            ribs_overlay(X, T, z, b, jit, B['icost2'] if contracting else B['icost'])
            if dimf is not None:
                a = np.array(X); bf = np.array(BODY_FILL, float)
                a[win] = (bf + (a[win].astype(float) - bf) * dimf).astype(np.uint8)
                X = Image.fromarray(a); d = ImageDraw.Draw(X)
                draw_diaph(d, T, z, cur, B['dia2'] if contracting else hx('#8a5470'), B['tendon'], glow=min(1.0, tw))
            stages['F'] = _masked(X, B0, win)
    out = np.array(B0)
    rows = np.zeros(LH, int)
    for k, (L, key) in enumerate(zip(LAG, ('R', 'LR', 'F'))):
        rows[wy_row < s - L] = k + 1
    for k, key in ((1, 'R'), (2, 'LR'), (3, 'F')):
        sel = rows == k
        if sel.any() and key in stages: out[sel] = stages[key][sel]
    Xim = Image.fromarray(out); Xim.paste(layx.front, (0, 0), layx.front)
    if post is not None: post(Xim, T)
    if s < S_ALL:
        Dim = base.copy()
        layd = AV.avatar_layers(cx, cy, sc, expr, b, 0.0, et, "A")
        Dim.paste(layd.front, (0, 0), layd.front)
        al = np.clip((s - wy_row) / 12.0, 0, 1)[:, None]
        pick = SG.BAY < al
        o = np.array(Dim); xa = np.array(Xim); o[pick] = xa[pick]
        Xim = Image.fromarray(o)
        if S0 < s < S1 - 0.5:                                       # scan line: 1 px cyan-white + soft glow
            ys = int(round((s - c[1]) * z + LH / 2))
            xa0, xa1 = T((58, 0))[0], T((212, 0))[0]
            a = np.array(Xim).astype(float)
            for dy, k in ((-3, 0.12), (-2, 0.22), (-1, 0.4), (1, 0.4), (2, 0.22), (3, 0.12)):
                y = ys + dy
                if 0 <= y < LH:
                    x0, x1 = max(0, int(xa0)), min(LW, int(xa1))
                    a[y, x0:x1] = a[y, x0:x1] * (1 - k) + np.array(hx('#4ad8e8')) * k
            if 0 <= ys < LH: a[ys, max(0, int(xa0)):min(LW, int(xa1))] = hx('#e8ffff')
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

# ============================== BEAT 1: hook (avatar, scan, heartbeat, dive) ==============================
T_BLINK, T_IN0, T_IN1, T_SC0, T_SC1, T_DV0, T_FLASH = 0.033, 0.4, 1.1, 1.25, 3.55, 3.8, 4.2
DIVE_TO = (100, 220)                     # viewer's-left lung, lower lobe (above the right dome)
HOOK_C = (135, 230)                      # N5: avatar 10 px lower so the hair clears the caption

def hook_phase(t):
    """heart phase (beats): rate builds 1.2 -> 1.9 Hz over 2.0-4.2 s"""
    if t < 2.0: return 1.2 * t
    u = min(t, 4.2) - 2.0
    p = 1.2 * 2.0 + 1.2 * u + 0.7 * u * u / (2 * 2.2)
    if t > 4.2: p += 1.9 * (t - 4.2)
    return p

def heart_times(t0, t1, phase):
    out, k = [], 0
    tt = np.arange(t0, t1, 0.001); ph = np.array([phase(x) for x in tt])
    for k0 in range(int(ph[0]) - 1, int(ph[-1]) + 2):
        idx = np.flatnonzero((ph[:-1] < k0 + 0.25) & (ph[1:] >= k0 + 0.25))
        if idx.size: out.append(float(tt[idx[0]]) - 0.03)
    return out

def hook_state(t):
    if t < T_IN0: expr = "blink" if T_BLINK <= t < T_BLINK + 0.14 else "neutral"; b = 0.0
    elif t < T_IN1: expr = "inhale"; b = eio((t - T_IN0) / (T_IN1 - T_IN0))
    else: expr = "hold"; b = 1.0
    s = S0 if t < T_SC0 else lerp(S0, S1, eio((t - T_SC0) / (T_SC1 - T_SC0)) * 0.3 + 0.7 * min(1.0, (t - T_SC0) / (T_SC1 - T_SC0)))
    streak = 0.0
    if t <= T_DV0: z, c = 1.0, HOOK_C
    else:                                                       # one fast punch-in into the viewer's-left lung
        u = (t - T_DV0) / (T_FLASH - T_DV0)
        e = ease(min(1.0, u * 1.6))
        z = 1.0 + 6.0 * u ** 2.2; c = (lerp(HOOK_C[0], DIVE_TO[0], e), lerp(HOOK_C[1], DIVE_TO[1], e)); streak = max(0.0, u - 0.2) / 0.8
    return z, c, b, expr, s, streak

def sc_hook(t):
    z, c, b, expr, s, streak = hook_state(t)
    return body_view(z, c, b, expr, t, s, heart_hb(hook_phase(t)), t, streak=streak)

def scan_on(t): return T_SC0 <= t < T_SC1

# ============================== BEAT 2: alveolus (v1 scene, medium detail) ==============================
def o2_frac(name, lt):
    if name == "alveolus": return lerp(0.92, 0.62, ease(lt / 5.0))
    return 0.62

# ============================== BEAT 3: tissue capillary + tissue cell ==============================
capx_y = SB.capx_y
TC = (64, 172); TRX, TRY = 27, 23                          # tissue cell 54 x 46, top membrane 8 px under the wall
MAG_C2 = (158, 300); LENS_T2 = (180, 140)
MITO = [(TC[0] + 13, TC[1] - 11), (TC[0] - 15, TC[1] - 8), (TC[0] + 14, TC[1] + 10), (TC[0] - 6, TC[1] + 15)]
NUC = (TC[0] - 4, TC[1] + 2)
DIM_CELLS2 = [(250, 186, 22), (-4, 300, 20), (34, 412, 24), (246, 438, 20), (140, 456, 22), (262, 318, 14)]

def cell_poly(cx, cy, rx, ry, k=0.07, n=28, seed=1):
    return [(cx + math.cos(2 * math.pi * i / n) * rx * (1 + k * math.sin(3 * i * 2 * math.pi / n + seed)),
             cy + math.sin(2 * math.pi * i / n) * ry * (1 + k * math.cos(2 * i * 2 * math.pi / n + seed))) for i in range(n)]

def make_acid_bg2():
    im = Image.new("RGB", (LW, LH), P['bg']); d = ImageDraw.Draw(im)
    for k in range(9):                                                 # thin collagen fibres
        y0 = 210 + k * 32
        d.line([(0, y0), (90, y0 + 14), (180, y0 - 6), (270, y0 + 10)], fill=hx('#22161d'))
    for x, y, r in DIM_CELLS2:                                         # neighbouring tissue cells (dim, partly cropped)
        d.polygon(cell_poly(x, y, r, r * 0.86, seed=x), fill=hx('#1e1a26'), outline=hx('#352e44'))
        d.ellipse([x - r * 0.33, y - r * 0.28, x + r * 0.33, y + r * 0.28], fill=hx('#16131e'), outline=hx('#2a2436'))
        for k in range(3):
            a = k * 2.1 + x; mx, my = x + math.cos(a) * r * 0.6, y + math.sin(a) * r * 0.55
            d.rounded_rectangle([mx - 3, my - 1, mx + 3, my + 1], 1, fill=hx('#3a2a22'))
    # interstitial fluid: 8 px dim teal under the capillary
    for x_ in range(-10, 280):
        y_ = capx_y(x_) + 15
        d.line([(x_, y_), (x_, y_ + 8)], fill=hx('#12242c'))
        if (x_ * 7) % 11 == 0: d.point((x_, y_ + 2 + (x_ % 5)), hx('#1c3640'))
    # the CO2-source tissue cell
    x, y = TC
    poly = cell_poly(x, y, TRX, TRY, 0.05, seed=2)
    d.polygon([(px, py) for px, py in cell_poly(x, y, TRX + 1, TRY + 1, 0.05, seed=2)], fill=P['ink'])
    d.polygon(poly, fill=hx('#2c2638'), outline=hx('#5a4e70'))
    d.arc([x - TRX + 2, y - TRY + 2, x + TRX - 2, y + TRY - 2], 195, 270, fill=hx('#7a6c94'))          # lit membrane
    d.arc([x - TRX + 2, y - TRY + 2, x + TRX - 2, y + TRY - 2], 20, 80, fill=hx('#221c2c'))
    for k in range(3):                                                 # rough ER arcs around the nucleus
        d.arc([NUC[0] - 13 - k * 3, NUC[1] - 12 - k * 3, NUC[0] + 13 + k * 3, NUC[1] + 12 + k * 3], 120, 220, fill=hx('#3e3450'))
    rr = random.Random(6)
    for i in range(26):                                                # cytoplasm texture
        px, py = x + rr.uniform(-22, 22), y + rr.uniform(-18, 18)
        if ((px - x) / TRX) ** 2 + ((py - y) / TRY) ** 2 < 0.8: d.point((px, py), hx('#3a3248'))
    nx, ny = NUC
    d.ellipse([nx - 8, ny - 8, nx + 8, ny + 8], fill=hx('#3a3250'))                                # nucleus, lighter rim
    d.ellipse([nx - 7, ny - 7, nx + 7, ny + 7], fill=hx('#1c1828'))
    d.arc([nx - 7, ny - 7, nx + 7, ny + 7], 200, 260, fill=hx('#4a4068'))
    d.ellipse([nx - 2, ny - 1, nx + 2, ny + 3], fill=hx('#3e3458'))                                # nucleolus
    for k in range(3):                                                 # Golgi stack
        d.arc([nx + 6, ny + 6 + k * 2, nx + 18, ny + 12 + k * 2], 200, 340, fill=hx('#5a4a6a'))
    for mx, my in MITO:                                                # bean mitochondria with a cristae line
        d.rounded_rectangle([mx - 4.5, my - 2.5, mx + 4.5, my + 2.5], 2, fill=hx('#8a5a30'), outline=hx('#4a2e18'))
        d.line([mx - 2, my, mx - 1, my - 1, mx + 1, my + 1, mx + 2, my], fill=hx('#c08850'))
    # capillary (single-cell thin wall) + endothelial nucleus bump on the lower wall at x ~40
    SB.tube(d, SB.CAPX, 26, hx('#6a2a34'), hx('#3a1218'))
    for x_ in range(-10, 280, 2):
        y_ = capx_y(x_)
        d.point((x_, y_ - 13), hx('#a04050')); d.point((x_, y_ + 13), hx('#a04050'))
    for x_ in (40, 118, 196, 262):
        y_ = capx_y(x_) + 12
        d.ellipse([x_ - 5, y_ - 1.5, x_ + 5, y_ + 1], fill=hx('#7a3442'), outline=hx('#4a1a26'))
    for x_ in (84, 168, 236):
        y_ = capx_y(x_) - 12
        d.ellipse([x_ - 5, y_ - 1, x_ + 5, y_ + 1.5], fill=hx('#5a1a28'))
    return im
ACID_BG2 = make_acid_bg2()

def acid_events(lt):
    """CO2 leaves the mitochondria -> membrane -> gap -> capillary wall -> plasma -> into red cells (flow right);
    O2 the other way, 1 per 3"""
    out = []
    for k in range(int(lt / 0.16) - 16, int(lt / 0.16) + 1):
        t0 = k * 0.16; a = lt - t0
        if a < 0 or a > 2.4: continue
        mx, my = MITO[k % 4]
        ex = TC[0] - 18 + ((k * 13) % 37)                     # exit point along the top membrane
        ey = TC[1] - TRY * math.sqrt(max(0.0, 1 - ((ex - TC[0]) / TRX) ** 2)) + 1
        wy = capx_y(ex) + 13
        if k % 3 == 2:                                       # O2: plasma -> cell -> mitochondrion
            if a < 0.5: u = ease(a / 0.5); out.append(("o2", ex + 6, lerp(capx_y(ex) + 5, wy + 2, u)))
            elif a < 0.9: u = ease((a - 0.5) / 0.4); out.append(("o2", ex + 6, lerp(wy + 2, ey + 3, u)))
            elif a < 1.4: u = ease((a - 0.9) / 0.5); out.append(("o2", lerp(ex + 6, mx, u), lerp(ey + 3, my, u)))
            continue
        if a < 0.5: u = ease(a / 0.5); out.append(("co2", lerp(mx, ex, u), lerp(my, ey, u)))
        elif a < 0.8: u = ease((a - 0.5) / 0.3); out.append(("co2", ex, lerp(ey, wy + 1, u)))
        elif a < 1.0: u = ease((a - 0.8) / 0.2); out.append(("co2", ex, lerp(wy + 1, capx_y(ex) + 6, u)))
        elif a < 2.2: out.append(("co2", ex + (a - 1.0) * 26, capx_y(ex + (a - 1.0) * 26) + 6 - (a - 1.0) * 3))
    return out

def sc_acid2(lt, im):
    im.paste(ACID_BG2); d = ImageDraw.Draw(im)
    vessel_path(d, [(-10, 236), (34, 252), (60, 300), (44, 370), (-10, 430)], 6, lt + 8, 26, 9)
    vessel_path(d, [(284, 228), (252, 262), (262, 360), (236, 404), (284, 470)], 6, lt + 8, 26, 9)
    vessel_path(d, [(-10, 476), (100, 470), (200, 480), (284, 472)], 5, lt + 8, 30, 10)
    col = cell3_col(lt)
    for i in range(14):
        x = (i * 22 + lt * 24) % 308 - 18
        rbc_big(d, x, capx_y(x) + math.sin(i * 1.7) * 3, 16, col, 0.5 + 0.5 * math.sin(i * 2.3 + lt))
    for kind, x, y in acid_events(lt):
        (o2dot if kind == "o2" else co2dot)(d, x, y)
    cx, cy = MAG_C2
    d.line([LENS_T2, (cx - MAG_R * 0.55, cy - MAG_R * 0.84)], fill=hx('#6a6070'))
    d.line([LENS_T2, (cx + MAG_R * 0.6, cy - MAG_R * 0.8)], fill=hx('#6a6070'))
    d.ellipse([LENS_T2[0] - 9, LENS_T2[1] - 22, LENS_T2[0] + 9, LENS_T2[1] - 4], outline=hx('#8a8090'))
    put_inset(im, mag_content(lt), cx, cy, MAG_R, hx('#b8a8b4'))

H_TARGET = (MAG_C2[0] + 10, MAG_C2[1] + 16)

# ============================== BEATS 4-6: brainstem, acid sensors, rhythm ==============================
PATCH2 = [(122, 254), (148, 254)]
CAPU = [(114, 284), (114, 272), (122, 267), (135, 266), (148, 267), (156, 272), (156, 284)]
CAPU_P = Path(densify(SB.smooth_path(CAPU, 6).pts, 0.5))
CAPU_STUB = [[(114, 284), (117, 289), (120, 292)], [(156, 284), (153, 289), (150, 292)]]
GHOST = [(124, 298), (146, 298)]
GH_OFF = [(0, 0), (-3, -3), (3, -3), (-4, 2), (4, 2), (0, 4)]

def brain_draw2(im, T, z, c, o):
    """v1 brain_draw with v2 pyramids (from y 270) + a dim pial vessel net (more detail)"""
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
    a[erode(hem) & (np.abs(f) < 0.18)] = hx('#1e161c')
    a[(emask(im.size, E(20, 36, 250, 268))) & (np.abs(WX - 135) <= 0.8)] = hx('#120c10')
    pial = np.abs(np.sin(WX / 13.0 + 2.2 * np.sin(WY / 17.0)) * np.sin(WY / 11.0 + 1.7 * np.sin(WX / 15.0))) < 0.035
    a[erode(hem) & pial] = hx('#4a1e28')                                               # pial vessels (dim)
    cb = emask(im.size, E(34, 250, 128, 350)) | emask(im.size, E(142, 250, 236, 350))
    shade(a, cb, CBL, vgrad(cb, 0.85, 0.3))
    a[erode(cb) & (np.abs(np.sin(WY / 2.4 + 0.6 * np.sin(WX / 11))) < 0.28)] = hx('#24141c')
    tm = emask(im.size, E(29, 138, 101, 264)) | emask(im.size, E(169, 138, 241, 264))
    f2 = np.sin(WY / 4.6 + 1.3 * np.sin(WX / 10))
    shade(a, tm, (hx('#120c10'),) + CBR[1:], vgrad(tm, 0.95, 0.3) + 0.12 * f2)
    a[erode(tm) & (np.abs(f2) < 0.2)] = hx('#1e161c')
    a[erode(tm) & pial] = hx('#4a1e28')
    im.paste(Image.fromarray(a)); d = ImageDraw.Draw(im)
    d.line([T((122, 108)), T((148, 124))], fill=hx('#6a6050'), width=lw)
    d.line([T((148, 108)), T((122, 124))], fill=hx('#6a6050'), width=lw)
    d.line([T((135, 116)), T((135, 112))], fill=hx('#8a7060'), width=lw)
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
    for sg in (1, -1): d.line([T((135 + sg * 6, 184)), T((135 + sg * 16, 134))], fill=B['stemL'], width=lw)
    d.line([T((135, 142)), T((135, 184))], fill=B['stemL'], width=lw)
    for y in range(190, 244, 5):
        w = hw_pons(y) - 4
        d.line([T((135 - w, y)), T((135 + w, y))], fill=mix(B['pons'], B['stemL'], 0.45), width=1)
    for x in (127, 143):                                                                  # pyramids from y 270 (v2)
        d.line([T((x, 270)), T((x, 306))], fill=B['medL'], width=lw)
        d.line([T((x + (2 if x < 135 else -2), 272)), T((x + (2 if x < 135 else -2), 304))], fill=mix(B['med'], B['stemL'], 0.4), width=1)
    d.line([T((135, 268)), T((135, 520))], fill=B['stemL'], width=lw)
    for y in range(322, 520, 14):
        for sg in (1, -1): d.line([T((135 + sg * 14, y)), T((135 + sg * 22, y + 4))], fill=hx('#8a7060'), width=lw)
    for sg in (1, -1):
        s_ = -sg
        for (x0, y0), (x1, y1) in (((135 + s_ * 29, 280), (135 + s_ * 38, 281)), ((135 + s_ * 29, 284), (135 + s_ * 39, 289)),
                                   ((135 + s_ * 27, 248), (135 + s_ * 36, 246)), ((135 + s_ * 27, 251), (135 + s_ * 37, 253)),
                                   ((135 + s_ * 42, 212), (135 + s_ * 52, 209))):
            d.line([T((x0, y0)), T((x1, y1))], fill=B['cream'], width=lw)

PINGS4 = []
_t = 0.7
while _t < 5.0: PINGS4.append(round(_t, 3)); _t += lerp(1.1, 0.8, _t / 5.0)
PINGS5 = []
_t = 0.35
while _t < 5.0: PINGS5.append(round(_t, 3)); _t += lerp(0.72, 0.34, _t / 5.0)
ALL_PINGS = [15.0 + p for p in PINGS4] + [20.0 + p for p in PINGS5]

def _h_events():
    rr = random.Random(23); out = []
    for k, p in enumerate(ALL_PINGS):
        side = k % 2
        px, py = PATCH2[side]
        x0 = px + rr.uniform(-6, 8) * (1 if side == 0 else -1)
        hx_, hy_ = px + rr.uniform(-6, 6), rr.uniform(258.6, 261.4)
        out.append((p, side, (x0, 264.5), (x0 + rr.uniform(-2, 2), 261.5), (hx_, hy_)))
    return out
H_EV = _h_events()

def sensors2(d, T, z, t, pv, cells_t):
    """brain-fluid pool, U capillary below the patch pair, CO2 crossing its upper wall, H+ made in the pool"""
    lw = max(1, int(round(z)))
    pool = [(112, 259), (117, 256), (135, 255.5), (153, 256), (158, 259), (158, 266), (112, 266)]
    d.polygon([T(q) for q in pool], fill=hx('#2f6470'), outline=hx('#5aa0ac'))
    for i in range(14):
        x = 116 + (i * 37) % 39 + math.sin(t * 0.7 + i) * 0.8; y = 258.5 + (i * 13) % 5
        X, Y = T((x, y)); d.point((X, Y), hx('#6ab4c0'))
    for stub in CAPU_STUB:
        SB.tube(d, [T(q) for q in densify(stub, 0.5)], max(2, 3.0 * z), hx('#6a2a34'), hx('#4a1420'))
    pts = [T(q) for q in CAPU_P.pts]
    SB.tube(d, pts, max(2, 3.6 * z), hx('#6a2a34'), hx('#4a1420'))
    for i in range(2):
        s = (i * CAPU_P.L / 2 + cells_t * 9) % CAPU_P.L
        X, Y = T(CAPU_P.at(s)); rbc_s(d, X, Y, B['rbcE'])
    for side, (px, py) in enumerate(PATCH2):
        h = 2 + 2.5 * pv
        d.ellipse([T((px - 5.5 - h, py - 3.5 - h)), T((px + 5.5 + h, py + 3.5 + h))], fill=mix(hx('#3a2a20'), ORANGE, 0.35 + 0.6 * pv))
        d.ellipse([T((px - 5.5, py - 3.5)), T((px + 5.5, py + 3.5))], fill=mix(hx('#c89040'), GLOW, 0.5 + 0.5 * pv))
        d.ellipse([T((px - 2.5, py - 2)), T((px + 1, py))], fill=mix(GLOW, P['white'], 0.4 + 0.5 * pv))
    s_ = max(4, int(round(z * 2.0)))                               # >= 4 canvas px = 16 px at 1080 wide
    CO2W, HPY = hx('#eef2f8'), hx('#ffe23a')
    for p, side, c0, c1, hp in H_EV:
        a = t - p
        if -0.9 <= a < -0.45:                                       # CO2 crosses the upper wall into the pool
            u = ease((a + 0.9) / 0.45); X, Y = T((lerp(c0[0], c1[0], u), lerp(c0[1], c1[1], u)))
            dot(d, X - s_ / 2, Y - s_ / 2, CO2W, s_)
        elif -0.45 <= a < -0.38:                                    # + water -> acid flash
            X, Y = T(c1); d.rectangle([X - s_ / 2 - 1, Y - s_ / 2 - 1, X + s_ / 2 + 1, Y + s_ / 2 + 1], fill=P['white'])
        elif -0.38 <= a < 0:                                        # H+ forms (pop ring) and drifts to the patch side
            u = ease((a + 0.38) / 0.38); X, Y = T((lerp(c1[0], hp[0], u), lerp(c1[1], hp[1], u)))
            r = s_ / 2 + 1 + 5 * u
            d.ellipse([X - r, Y - r, X + r, Y + r], outline=mix(HPY, P['ink'], u))
            dot(d, X - s_ / 2, Y - s_ / 2, HPY, s_)
        elif 0 <= a < 2.6:
            X, Y = T((hp[0] + 0.4 * math.sin(t * 3 + p), hp[1])); dot(d, X - s_ / 2, Y - s_ / 2, HPY, s_)

def bell_icon(d, x, y, s, ring, col=BELL):
    """outline-only bell (annotation, not tissue), centre (x, y), scale s (px per bell px)"""
    q = lambda u, v: (x + u * s, y + v * s)
    d.line([q(-1, -5), q(1, -5)], fill=col, width=max(1, int(s)))
    d.ellipse([q(-3.5, -4.5), q(3.5, 2.5)], outline=None)
    d.arc([q(-3.5, -4.5), q(3.5, 2.5)], 180, 360, fill=col, width=max(1, int(s)))
    d.line([q(-3.5, -1), q(-3.5, 2), q(-4.5, 3.5), q(4.5, 3.5), q(3.5, 2), q(3.5, -1)], fill=col, width=max(1, int(s)))
    d.ellipse([q(-1, 4), q(1, 6)], outline=col, width=max(1, int(s)))
    if ring > 0.05:
        c2 = mix(P['bg'], col, ring)
        for sg in (1, -1):
            for k, r in enumerate((6.5, 9)):
                if ring > 0.3 * k:
                    d.arc([q(-r, -r * 0.9 - 1), q(r, r * 0.9 - 1)], (-35 if sg > 0 else 145), (35 if sg > 0 else 215), fill=c2, width=max(1, int(s)))

def dashed_ellipse(d, box, col, n=16):
    (x0, y0), (x1, y1) = box; cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    for k in range(0, n, 2):
        a0, a1 = 360 * k / n, 360 * (k + 1) / n
        d.arc([x0, y0, x1, y1], a0, a1, fill=col)

def dashed_line(d, p0, p1, col, on=3, off=2):
    L = math.dist(p0, p1); n = 0.0
    while n < L:
        e = min(L, n + on)
        d.line([(lerp(p0[0], p1[0], n / L), lerp(p0[1], p1[1], n / L)), (lerp(p0[0], p1[0], e / L), lerp(p0[1], p1[1], e / L))], fill=col)
        n += on + off

def brain_cam(name, lt):
    """returns z, c, o for beats 4-6 (one continuous camera)"""
    if name == "brain":
        u = ease(lt / 5.0); return lerp(1.0, 1.3, u), (135, lerp(240, 256, u)), (135, 240)
    if name == "sensor":
        u = eio(lt / 0.6); return lerp(1.3, 2.0, u), (135, lerp(256, 262, u)), (135, 240)
    u = eio(lt / 0.8)
    return lerp(2.0, 2.3, u), (135, lerp(262, 298, u)), (135, lerp(240, 285, u))

def ghost_rhythm(d, T, z, t, alpha=1.0):
    """beat 5: rhythm group as a see-through dashed ghost inside the medulla (N8), lines from the patches"""
    cream = mix(hx('#5a4e44'), hx('#fff4d8'), alpha)
    for (gx, gy), (px, py) in zip(GHOST, PATCH2):
        X0, Y0 = T((px, py + 3.5)); X1, Y1 = T((gx, gy - 6))
        dashed_line(d, (X0, Y0), (X1, Y1), cream)
        dashed_ellipse(d, (T((gx - 6, gy - 6)), T((gx + 6, gy + 6))), cream)
        for ox, oy in GH_OFF:
            X, Y = T((gx + ox, gy + oy)); r = max(1, z * 0.9)
            d.ellipse([X - r, Y - r, X + r, Y + r], fill=mix(hx('#3a3030'), hx('#d8c8a0'), 0.6 * alpha))
        for (x0, y0), (x1, y1) in (((gx, gy + 6), ((128 if gx < 135 else 142), 312)), (((128 if gx < 135 else 142), 312), ((128 if gx < 135 else 142), 420))):
            d.line([T((x0, y0)), T((x1, y1))], fill=mix(hx('#3a3030'), hx('#9a8a6a'), alpha), width=max(1, int(z * 0.8)))

def sc_brainstem(name, lt, im):
    t = lt + (15.0 if name == "brain" else 20.0 if name == "sensor" else 25.0)
    z, c, o = brain_cam(name, lt)
    T = cam(z, c, o)
    brain_draw2(im, T, z, c, o)
    d = ImageDraw.Draw(im)
    arteries(d, T, z, t)
    pings = ALL_PINGS if name != "rhythm" else ALL_PINGS + [25.0 + r - 0.35 for r in RINGS6]
    pv = pv_at(t, pings, 5.0)
    sensors2(d, T, z, t, pv, t)
    if name == "sensor":
        ghost_rhythm(d, T, z, t, ease((lt - 0.4) / 0.5))
        bx, by = T((135, 237)); s = z * 1.35
        ring = pv_at(lt, PINGS5, 4.0)
        for px, py in PATCH2:
            X, Y = T((px, py - 3.5)); d.line([(bx + (-3 if px < 135 else 3) * s, by + 3.5 * s), (X, Y)], fill=BELL)
        d.ellipse([bx - 7.5 * s, by - 7.5 * s, bx + 7.5 * s, by + 7.5 * s], fill=P['ink'], outline=mix(P['ink'], BELL, 0.5))
        bell_icon(d, bx, by - 1, s, ring)
    return T

# ---- beat 6: cutaway into the medulla ----
RINGS6 = [0.9 + k * 1.0 for k in range(7)]
CL6 = [(110, 285), (160, 285)]
CL_OFF6 = [(0, 0), (-8, -4), (8, -5), (-5, 7), (6, 8), (-1, -10), (2, 10), (-10, 3)]
OUT6 = [Path(densify([(110, 299), (114, 330), (118, 380), (120, 490)], 1.0)), Path(densify([(160, 299), (156, 330), (152, 380), (150, 490)], 1.0))]
PAD_Y = 314
WIN6 = (66, 212, 204, 360)
PAD_T = 3.5
def pad_y(lt): return None if lt < PAD_T else lerp(-30, PAD_Y, ease((lt - PAD_T) / 0.4))
def win6_open(lt): return ease((lt - 0.6) / 0.5)
WN6 = [(78, 226), (192, 228), (84, 340), (188, 338), (135, 228), (76, 268), (194, 270), (135, 350), (124, 250),
       (148, 318), (96, 304), (176, 300), (135, 262), (90, 248), (182, 250), (102, 352), (168, 352)]

def window6(lt):
    wim = Image.new("RGB", (LW, LH), hx('#150e17')); d = ImageDraw.Draw(wim)
    for x in range(70, 204, 4):                                        # vertical fibre bundles
        d.line([(x + 2 * math.sin(y / 17 + x), y) for y in range(208, 364, 6)], fill=hx('#21172a'))
    for x in (74, 98, 172, 196):                                       # myelinated axons with dashes
        for y in range(212, 360, 7): d.line([(x, y), (x, y + 4)], fill=hx('#2c2236'))
    vessel_path(d, [(60, 318), (96, 334), (174, 326), (210, 340)], 5, lt + 18, 20, 9)
    vessel_path(d, [(196, 206), (184, 250), (198, 300)], 4, lt + 3, 16, 5)
    for i, (x, y) in enumerate(WN6):                                   # other neurons
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=hx('#33263c'), outline=hx('#3e3048'))
        d.point((x, y), hx('#1e1626'))
        for k in range(4):
            a = i + k * 1.6; d.line([x, y, x + math.cos(a) * 10, y + math.sin(a) * 10], fill=hx('#2a2032'))
    for i in range(12):                                                # glia (stars, dimmer)
        x, y = 74 + (i * 41) % 126, 216 + (i * 59) % 140
        for k in range(5): a = k * 1.26 + i; d.line([x, y, x + math.cos(a) * 4, y + math.sin(a) * 4], fill=hx('#221a28'))
    for f in OUT6: d.line(f.pts, fill=hx('#9a8a6a'), width=2)
    for tr in RINGS6:                                                  # pulse rings: both sides together, every beat
        a = lt - tr
        if 0 <= a < 0.9:
            r = 14 + 16 * ease(a / 0.9); col = mix(hx('#fff4d8'), hx('#150e17'), a / 0.9)
            for cx, cy in CL6: d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=2 if a < 0.3 else 1)
    fire = max([math.exp(-(lt - tr) * 8) for tr in RINGS6 if tr <= lt] + [0])
    for cx, cy in CL6:
        for k, (ox, oy) in enumerate(CL_OFF6):
            x, y = cx + ox, cy + oy
            for j in range(2):
                a = k * 0.9 + j * 2.6; d.line([x, y, x + math.cos(a) * 6, y + math.sin(a) * 6], fill=hx('#8a7a5a'))
        for ox, oy in CL_OFF6:
            x, y = cx + ox, cy + oy
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=mix(hx('#d8c8a0'), P['white'], fire), outline=hx('#6a5a40'))
            d.point((x, y), hx('#6a5030'))
    return wim

def sc_rhythm2(lt, im):
    T = sc_brainstem("rhythm", lt, im)
    z, c, o = brain_cam("rhythm", lt)
    if lt < 0.9: ghost_rhythm(ImageDraw.Draw(im), T, z, lt + 25, 1 - ease(lt / 0.9))
    if lt > 0.4: im.paste(dim_layer(im, lerp(1.0, 0.5, ease((lt - 0.4) / 0.5))))
    d = ImageDraw.Draw(im)
    w = win6_open(lt)
    pv = pv_at(lt, [tr - 0.35 for tr in RINGS6] + [-0.2], 5.0)
    pts_patch = [T((px, py)) for px, py in PATCH2]
    for (px, py) in pts_patch:                                          # patches stay lit above the window
        h = 3 + 3 * pv
        d.ellipse([px - 12 - h, py - 8 - h, px + 12 + h, py + 8 + h], fill=mix(hx('#2a1a14'), ORANGE, 0.3 + 0.5 * pv))
        d.ellipse([px - 12, py - 8, px + 12, py + 8], fill=mix(hx('#c89040'), GLOW, 0.5 + 0.5 * pv))
    if w > 0:
        x0, y0, x1, y1 = WIN6
        cxw, cyw = (x0 + x1) / 2, (y0 + y1) / 2
        x0, x1 = cxw - (cxw - x0) * w, cxw + (x1 - cxw) * w; y0, y1 = cyw - (cyw - y0) * w, cyw + (y1 - cyw) * w
        m = Image.new("L", (LW, LH)); ImageDraw.Draw(m).rounded_rectangle([x0, y0, x1, y1], 4, fill=255)
        im.paste(window6(lt), (0, 0), m); d = ImageDraw.Draw(im)
        d.rounded_rectangle([x0 - 1, y0 - 1, x1 + 1, y1 + 1], 5, outline=P['ink'], width=1)
        d.rounded_rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], 6, outline=hx('#8a6a78'), width=1)
    if w >= 1:
        for (px, py), (cx, cy) in zip(pts_patch, CL6):                  # sensors -> rhythm clusters (orange lines)
            d.line([(px, py + 8), (cx, cy - 14)], fill=hx('#c07a30'))
            for tr in RINGS6:
                a = lt - (tr - 0.35)
                if 0 <= a < 0.35:
                    u = a / 0.35; x, y = lerp(px, cx, u), lerp(py + 8, cy - 14, u)
                    d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=GLOW)
        py_ = pad_y(lt)
        for f in OUT6:                                                   # output pulses: never stop, dimmer under the hold
            d.line([q for q in f.pts if q[1] > WIN6[3] + 2], fill=hx('#9a8a6a'), width=2)
            for tr in RINGS6 + [7.9]:
                s = (lt - tr - 0.05) * 110
                if 0 <= s <= f.L:
                    x, y = f.at(s); under = py_ is not None and y > py_ - 5
                    if under: d.rectangle([x - 0.5, y - 1, x + 0.5, y + 1], fill=mix(hx('#150e17'), P['white'], 0.5))
                    else: d.rectangle([x - 1, y - 2, x + 1, y + 2], fill=P['white'])
        if py_ is not None:                                              # "you: hold" squeeze from the top edge
            lil, lilL, lilD = hx('#8a7a9e'), hx('#b4a6c8'), hx('#4a4058')
            top = 92
            if py_ - 6 > top:
                d.rectangle([130, top, 140, py_ - 6], fill=P['ink']); d.rectangle([131, top, 139, py_ - 6], fill=lil)
                d.line([131, top, 131, py_ - 6], fill=lilL); d.line([139, top, 139, py_ - 6], fill=lilD)
                for yy in range(top, top + 10):
                    for xx in range(130, 141):
                        if SG.BAYER4[yy % 4, xx % 4] >= (yy - top) / 10: d.point((xx, yy), hx('#150e17'))
            d.polygon([(124, py_ - 14), (146, py_ - 14), (135, py_ - 5)], fill=P['ink'])
            d.polygon([(127, py_ - 13), (143, py_ - 13), (135, py_ - 7)], fill=lilL)
            d.rectangle([98, py_ - 5, 172, py_ + 3], fill=P['ink']); d.rectangle([99, py_ - 4, 171, py_ + 2], fill=lil)
            d.line([99, py_ - 4, 171, py_ - 4], fill=lilL); d.line([99, py_ + 2, 171, py_ + 2], fill=lilD)
            if py_ >= PAD_Y - 0.5:
                for f in OUT6:                                           # fibres squeezed thinner under the pad
                    for q in f.pts:
                        if PAD_Y + 3 < q[1] < PAD_Y + 26: d.point(q, hx('#6a5e4a'))
    return T

# ============================== BEATS 7-8: x-ray avatar mid-shot ==============================
MID_Z, MID_C = 1.3, (135, 182)
TW7 = [0.75, 1.4, 1.95, 2.42, 2.8, 3.12, 3.4, 3.65]
def tw_val7(lt):
    v = 0.0
    for i, t0 in enumerate(TW7):
        a = lt - t0; amp = 1 + 0.2 * i / (len(TW7) - 1)
        if 0 <= a < 0.12: v = max(v, amp * ease(a / 0.12))
        elif 0.12 <= a < 0.32: v = max(v, amp * (1 - ease((a - 0.12) / 0.2)))
    return v

PH2 = [[(130, 164), (128, 172), (125, 180), (124, 190), (126, 205), (125, 220)],
       [(140, 164), (142, 172), (146, 180), (151, 190), (160, 204), (166, 218)]]
PH_FAN2 = [(112, 116, 120, 124), (161, 165, 169, 173)]
GL_C2, GL_R2 = (213, 150), 34
GL_LEAD = [(189, 174), (172, 212), (141, 218)]

def phrenic2(d, T, z, cur, lt, pulses, b):
    for side in (0, 1):
        pts = PH2[side]
        end = pts[-1]
        fan = [(x, diaph_y(x, cur) + 1.5) for x in PH_FAN2[side]]
        P_ = [T(q) for q in pts]
        d.line(P_, fill=P['ink'], width=3); d.line(P_, fill=B['phren'], width=1)
        for q in fan: d.line([T(end), T(q)], fill=B['phren'])
        pth = Path(densify(pts + [fan[1]], 0.5))
        for k in range(int(pth.L / 18) + 1):                         # the rhythm: dim dashes, ~70 px/s world
            s = (k * 18 + lt * 70) % pth.L
            x, y = T(pth.at(s)); x2, y2 = T(pth.at(min(pth.L, s + 3)))
            d.line([(x, y), (x2, y2)], fill=mix(B['phren'], P['white'], 0.5), width=2)
        for ti in pulses:                                            # each twitch: bright pulse arriving 0.25 s later
            a = lt - (ti - 0.25)
            if 0 <= a <= 0.3:
                x, y = T(pth.at(pth.L * min(1.0, a / 0.25)))
                d.rectangle([x - 2, y - 2, x + 2, y + 2], fill=B['phren']); d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=P['white'])

def mid_state(name, lt):
    if name == "twitch":
        expr = "surprised" if lt < 0.6 else "hold"
        op = 1.0 if lt < 0.3 else 1 - ease((lt - 0.3) / 0.15)
        return 1.0, tw_val7(lt), op, expr
    op = ease(lt / 0.2)
    b = 1.0 if lt < 0.2 else lerp(1.0, 1.65, eio((lt - 0.2) / 0.5))
    return b, 0.0, op, "gasp"

def sc_mid(name, lt):
    t = lt + (32.0 if name == "twitch" else 36.0)
    b, tw, op, expr = mid_state(name, lt)
    jit = 0.6 if tw > 0.4 else 0.0
    gasp = name == "gasp"
    info = {}
    def post(im, T):
        d = ImageDraw.Draw(im)
        cur = diaph_curve(b, tw); info['cur'] = cur
        phrenic2(d, T, MID_Z, cur, lt, [] if gasp else TW7, b)
        if not gasp:                                                  # air-in arrow at the throat: blocked
            recent = [t0 for t0 in TW7 if 0 <= lt - t0 < 0.45]
            X, Y0 = T((135, 157)); _, Y1 = T((135, 164))
            fade = 1.0 if lt < 1.2 else 0.55
            g = mix(P['bg'], hx('#8a93a6'), fade)
            d.rectangle([X - 2, Y0 - 1, X + 2, Y1 - 3], fill=P['ink'])
            d.line([X, Y0, X, Y1 - 3], fill=g, width=1)
            d.polygon([(X - 3, Y1 - 4), (X + 3, Y1 - 4), (X, Y1)], fill=g)
            if any(0 <= lt - t0 < 0.15 for t0 in recent): d.line([X, Y0, X, Y1 - 4], fill=hx('#c8d0dc'), width=1)
            _, YB = T((135, 165.5))
            blk = P['red'] if any(0.1 <= lt - t0 < 0.45 for t0 in recent) else hx('#c8d0dc')
            d.rectangle([X - 4, YB, X + 4, YB + 1], fill=blk)
        else:                                                         # air runs down the trachea into both lungs
            u = ease((lt - 0.2) / 0.4); ub = ease((lt - 0.55) / 0.45)
            if u > 0:
                X, Y0 = T((135, 160)); _, Y1 = T((135, lerp(160, 198, u)))
                d.line([X, Y0, X, Y1], fill=B['o2'], width=2)
            if ub > 0:
                for path in ([(135, 198), (126, 205), (118, 212), (106, 222)], [(135, 198), (146, 205), (154, 214), (166, 224)]):
                    pth = Path(densify(path, 0.5)); n = pth.L * ub
                    pts = [T(pth.at(s)) for s in np.arange(0, n, 1.0)] + [T(pth.at(n))]
                    if len(pts) > 1: d.line(pts, fill=B['o2'], width=2)
            if 0.2 <= lt < 1.6:
                for k in range(18):
                    pth = Path(densify([(135, 160), (135, 198), (118 if k % 2 else 154, 212 if k % 2 else 214),
                                        (104 if k % 2 else 168, 226)], 0.5))
                    sk = (lt - 0.2) * 110 - k * 6
                    if 0 <= sk <= pth.L:
                        x_, y_ = T(pth.at(sk)); o2dot(d, x_ + (k % 3 - 1), y_)
        if tw > 0.3:                                                  # both domes pull down (chevrons)
            for ax_ in (112, 162):
                x_, y_ = T((ax_, diaph_y(ax_, cur) + 5))
                for k in range(2):
                    yy = y_ + 3 + k * 5
                    d.line([(x_ - 4, yy), (x_, yy + 3), (x_ + 4, yy)], fill=hx('#f0a0c0'), width=1)
        lx, ly = T((135, 165))                                        # voice-box inset + elbow leader
        d.line(GL_LEAD + [(lx + 2, ly)], fill=P['ink'], width=3)
        d.line(GL_LEAD + [(lx + 2, ly)], fill=hx('#c8b8b0'), width=1)
        d.rectangle([lx - 2, ly - 2, lx + 2, ly + 2], outline=hx('#e0c8c0'))
        put_inset(im, glottis_img(op, GL_R2), GL_C2[0], GL_C2[1], GL_R2, hx('#e0c8c0'))
    im = body_view(MID_Z, MID_C, b, expr, t, S_ALL, heart_hb(1.3 * t), t, tw=tw, jit=jit,
                   dimf=0.6 if not gasp else lerp(0.6, 0.75, ease(lt / 0.8)), lung_bright=ease((lt - 0.6) / 0.6) if gasp else 0.0,
                   glottis_lines=False, post=post, contracting=tw > 0.3 or (gasp and 0.2 <= lt < 0.9))
    info['T'] = cam(MID_Z, MID_C)
    return im, info

# ============================== BEATS 9-10: zoom out, reverse scan, back to frame 0 ==============================
def tau_end(t): return round((t - (TOTAL - 1 / FPS)) * FPS) / FPS        # == 0 on the last frame (== frame 0)

def out_state(t):
    lt = t - 40.0
    if lt < 1.0:
        e = eio(lt / 1.0); z, c = lerp(MID_Z, 1.0, e), (135, lerp(MID_C[1], HOOK_C[1], e))
    else: z, c = 1.0, HOOK_C
    b = 1.65 * (1 - eio((lt - 0.3) / 2.9)) if lt > 0.3 else 1.65
    if lt < 1.0: s = S1
    elif lt < 3.2: s = lerp(S1, S0, eio((lt - 1.0) / 2.2))
    else: s = S0
    if lt < 1.8: expr = "relieved"
    elif lt < 4.25: expr = "smile"
    elif lt < 4.38: expr = "blink"
    else: expr = "neutral"
    return z, c, b, expr, s

def sc_out(t):
    z, c, b, expr, s = out_state(t)
    return body_view(z, c, b, expr, t, s, heart_hb(1.3 * t), tau_end(t))

# ============================== avatar cameo (beats 2-6, top-right under the caption) ==============================
AV.EXPRESSIONS.setdefault("hold_calm", ("det", "flat", "press", 2, 0.15, False))      # runtime-only additions,
AV.EXPRESSIONS.setdefault("hold_calm_blink", ("closed", "flat", "press", 2, 0.15, False))   # avatar.py untouched
AV.EXPRESSIONS.setdefault("hold_mid", ("det", "tense", "press", 3, 0.4, False))
AV.EXPRESSIONS.setdefault("hold_mid_blink", ("closed", "tense", "press", 3, 0.4, False))
AV.EXPRESSIONS.setdefault("hold_sweat", ("det", "tense", "press", 3, 0.55, True))
AV.EXPRESSIONS.setdefault("hold_sweat_blink", ("closed", "tense", "press", 3, 0.55, True))
CAMEO_BOX = (199, 144, 267, 216)          # canvas: clear of captions, HUD, mini-map, labels and the safe zone
CAMEO_CROP = (102, 88)                    # world top-left of the 66 x 70 head crop

def cameo_expr(t):
    if t < 15.0: e = "hold_calm"
    elif t < 20.0: e = "hold_mid"
    elif t < 25.0: e = "hold_sweat"
    else: return "hold"
    return e + "_blink" if AV.idle_blink(t, 2.9, 0.14, 0.6) else e

def cameo_alpha(t):
    if t < 5.5 or t >= 32.0: return 0.0
    return min(ease((t - 5.5) / 0.5), ease((32.0 - t) / 0.4))

def draw_cameo(im, t):
    a = cameo_alpha(t)
    if a <= 0: return
    e = cameo_expr(t)
    sw = AV.EXPRESSIONS[e][5]
    S = AV.avatar_sprite("A", e, 1.0, AV._q(t) if sw else 0.0)
    x0, y0, x1, y1 = CAMEO_BOX
    w, h = x1 - x0, y1 - y0
    cx, cy = CAMEO_CROP
    por = np.empty((h, w, 3), np.uint8); por[:] = hx('#121824')
    gy, gx = np.mgrid[0:h, 0:w]
    por[((gx + cx) % 10 == 0) | ((gy + cy) % 10 == 0)] = hx('#18202e')
    rgb = S.rgb[cy:cy + h, cx:cx + w]; body = S.body[cy:cy + h, cx:cx + w]
    por[body] = rgb[body]
    bg = np.array(P['bg'], float)
    por = (bg + (por.astype(float) - bg) * 0.88).astype(np.uint8)              # a touch dimmer than the subject
    m = Image.new("L", (w, h)); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 7, fill=255)
    pim = Image.fromarray(por)
    d = ImageDraw.Draw(pim); d.rounded_rectangle([0, 0, w - 1, h - 1], 7, outline=mix(BODY_LINE, P['bg'], 0.15))
    base = im.crop((x0 - 1, y0 - 1, x1 + 1, y1 + 1))
    fr = base.copy(); fd = ImageDraw.Draw(fr); fd.rounded_rectangle([0, 0, w + 1, h + 1], 8, fill=P['ink'])
    fr.paste(pim, (1, 1), m)
    im.paste(Image.blend(base, fr, a), (x0 - 1, y0 - 1))

# ============================== compositor ==============================
def draw_lo(name, lt):
    t = lt + dict((n, a) for n, a, _ in SCN)[name]
    im = Image.new("RGB", (LW, LH), P['bg'])
    info = {}
    if name == "hook":
        if t < T_FLASH: return sc_hook(t), info
        SB.sc_alveolus(t - 5.0, im, ImageDraw.Draw(im))
        im = compose(fade_top(im), bd_lung(t - 5.0), grid=False); draw_mini(im, "hook", t - 4.2); return im, info
    if name in ("out", "end"): return sc_out(t), info
    if name in ("twitch", "gasp"):
        im, info = sc_mid(name, lt); draw_mini(im, name, lt); return im, info
    if name == "alveolus": SB.sc_alveolus(lt, im, ImageDraw.Draw(im)); back = bd_lung(lt)
    elif name == "acid": sc_acid2(lt, im); back = bd_tis(lt)
    elif name in ("brain", "sensor"): info['T'] = sc_brainstem(name, lt, im); back = bd_brain(t - 15)
    else: info['T'] = sc_rhythm2(lt, im); back = bd_brain(t - 15)
    im = compose(fade_top(im), back, grid=False)
    draw_mini(im, name, lt)
    draw_cameo(im, t)
    return im, info

MET_Y = 1450
def o2_meter(D, frac):
    meter(D, 150, MET_Y, 780, 44, frac, B['o2'], "")
    D.rectangle([150 + 6 + int((780 - 12) * 0.0), MET_Y + 6, 150 + 9, MET_Y + 38], fill=P['red'])      # "empty" end mark
    lab(D, pl("OXYGEN", "lower, not empty", B['o2'], mix(B['o2'], P['dim'], 0.3)), 150 + 330, MET_Y - 74)

def stamp(D, lt):
    f = font(BIG); tx = "ALARM, NOT EMPTY"; w = f.getlength(tx); bb = f.getbbox(tx)
    x0, y0 = W / 2 - w / 2 - 24, 1520
    edge = P['white'] if lt < 1.1 else P['amber']
    D.rectangle([x0, y0, x0 + w + 48, y0 + 76], fill=P['ink'], outline=edge, width=6)
    D.text((x0 + 24, y0 + 38 - (bb[1] + bb[3]) / 2), tx, font=f, fill=P['amber'])

def render_scene(i, lt):
    name = SCN[i][0]
    t = SCN[i][1] + lt
    im, info = draw_lo(name, lt)
    big = None
    if name == "hook" and t >= T_FLASH:
        st = (t - T_FLASH) / 0.35
        if st < 1:
            z = lerp(1.6, 1.0, 1 - (1 - st) ** 2)
            bw, bh = LW / z, LH / z
            l = max(0, min(LW - bw, AL_C[0] - bw / 2)); tp = max(0, min(LH - bh, AL_C[1] - bh / 2))
            big = im.resize((W, H), Image.NEAREST, box=(l, tp, l + bw, tp + bh))
    if big is None: big = im.resize((W, H), Image.NEAREST)
    D = ImageDraw.Draw(big); D.fontmode = "1"
    if name == "alveolus" or (name == "hook" and t >= T_FLASH):
        ll = t - 5.0
        if ll > -0.3:
            lab(D, pl("AIR SAC", "alveolus", hx('#a8e0f0')), 560, 1290, (128, 306), hx('#a8e0f0'))
        o2_meter(D, o2_frac("alveolus", max(0.0, ll)))
    elif name == "acid":
        if lt > 0.6: lab(D, pl("WASTE GAS", "CO2", B['co2']), 250, 808, (46, 146), B['co2'])
        if lt > 1.6: lab(D, pl("ACID", "H+", B['hp']), MAG_C2[0] * SC + 20, 1538, H_TARGET, B['hp'])
    elif name == "brain":
        T = info['T']
        if 0.4 < lt < 2.4: lab(D, [[("BRAINSTEM", BIG, hx('#d8b8c4'))]], 250, 690, T((99, 215)), hx('#d8b8c4'))
        if lt >= 2.4: lab(D, [[("BRAIN FLUID", BIG, hx('#8ad8e4'))]], 728, 1236, T((155, 262)), hx('#8ad8e4'))
        if lt > 1.2: lab(D, [[("ACID SENSORS", BIG, GLOW)]], 300, 1420, T((120, 257)), GLOW)
    elif name == "sensor":
        T = info['T']
        if lt > 0.6: lab(D, [[("ACID SENSORS", BIG, GLOW)]], 290, 560, T((118, 251)), GLOW)
        if lt > 1.0: lab(D, [[("BREATHING RHYTHM", BIG, hx('#fff4d8'))]], 540, 1500, T((150, 303)), hx('#fff4d8'))
    elif name == "rhythm":
        if lt > 1.2: lab(D, [[("BREATHING RHYTHM", BIG, P['green'])]], 560, 1508, (172, 296), P['green'])
        if pad_y(lt) is not None and pad_y(lt) >= PAD_Y - 1:
            lab(D, [[("YOU: HOLD", BIG, hx('#c8b8e0'))]], 200, 1130, (98, PAD_Y - 1), hx('#c8b8e0'))
    elif name == "twitch":
        T = info['T']
        lab(D, [[("VOICE BOX", BIG, hx('#e0c8c0'))], [("GLOTTIS", SM, mix(hx('#e0c8c0'), P['dim'], 0.3))]], 898, 792,
            (GL_C2[0] + 18, GL_C2[1] + 29), hx('#e0c8c0'))
        if lt > 0.7: lab(D, pl("BREATHING NERVE", "phrenic", B['phren']), 430, 382, T((124, 190)), B['phren'], src=(240, 436), via=[(240, 820)])
    elif name == "gasp":
        o2_meter(D, o2_frac(name, lt))
        if lt >= 1.0: stamp(D, lt)
    if name == "hook" and t >= T_FLASH:
        n = int((t - T_FLASH) * FPS + 1e-6)
        fl = 1.0 if n == 0 else max(0.0, 1.0 - n / 12.0) ** 1.5
        if fl > 0: big = Image.blend(big, Image.new("RGB", big.size, (255, 255, 255)), fl)
    return big

def which(t):
    for i, (n, a, b) in enumerate(SCN):
        if a <= t < b: return i
    return len(SCN) - 1

def frame(t):
    if AV.avatar_sprite.cache_info().currsize > 40: AV.avatar_sprite.cache_clear()   # keep render workers small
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
            D.rectangle([0, yl + 4, W, yl + 7], fill=B['o2'])
            big = prev
    D = ImageDraw.Draw(big); D.fontmode = "1"
    draw_hud(D, t)
    draw_captions(D, t)
    return big

# timing hooks for the audio script (global seconds)
def hook_heart_times(): return [x for x in heart_times(0.0, 4.2, hook_phase) if x > 2.3]
def twitch_times(): return [32.0 + x for x in TW7]
def ring_times(): return [25.0 + x for x in RINGS6]
def ping_times(): return list(ALL_PINGS)
def hplus_times(): return [10.0 + e[0] + 1.0 for e in SB.RX if not e[4]]
