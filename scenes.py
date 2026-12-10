from lib import *

TOTAL = 30.0
# (name, start, end)
SCN = [("hook", 0.0, 3.2), ("vessel", 3.2, 11.0), ("kidney", 11.0, 24.0), ("twist", 24.0, 29.0), ("loop", 29.0, 30.0)]
WIPE = 0.5  # wipe duration at the start of each scene after the first

HL = {"too": P['amber'], "much": P['amber'], "protein?": P['amber'], "Muscles": P['mus3'], "liver": P['liv3'],
      "UREA": P['urea1'], "(waste).": P['urea1'], "kidneys": P['kid4'], "urea": P['urea1'], "water.": P['wat1'],
      "pee.": P['pee'], "water": P['wat1'], "dehydration.": P['red'], "Healthy": P['green'], "no": P['green'],
      "clear": P['green'], "damage.": P['green'], "Kidney": P['red'], "disease?": P['red'], "doctor.": P['amber'],
      "drink": P['wat1'], "water!": P['wat1'], "part": P['amber'], "2": P['amber']}

GRID = grid_bg()

# ================= HOOK: shaker =================
def shaker_img(level, t):
    im = Image.new("RGBA", (90, 230), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # lid
    d.rounded_rectangle([18, 2, 72, 16], 4, fill=P['cap'])
    d.rectangle([22, 4, 40, 6], fill=P['capH'])
    d.rounded_rectangle([12, 14, 78, 42], 5, fill=P['cap'])
    d.rectangle([16, 18, 74, 21], fill=P['capH'])
    for x in range(18, 74, 6): d.line([x, 26, x, 38], fill=(40, 46, 58))
    # body
    top, bot = 44, 224
    d.rounded_rectangle([8, top, 82, bot], 10, fill=P['shk1'])
    lvl_y = int(bot - 6 - (bot - top - 12) * level)
    if level > 0.01:
        d.rounded_rectangle([12, lvl_y, 78, bot - 4], 8, fill=P['choc1'])
        d.rectangle([12, lvl_y, 78, lvl_y + 3], fill=P['choc3'])
        d.rectangle([12, lvl_y + 4, 78, lvl_y + 7], fill=P['choc2'])
        d.rectangle([62, lvl_y + 8, 78, bot - 8], fill=P['choc0'])
        rr = random.Random(2)
        for i in range(10):  # bubbles
            bx = rr.randint(16, 70); by = bot - 10 - ((rr.random() * 160 + t * 40) % max(1, (bot - lvl_y - 14)))
            if by > lvl_y + 6: d.point((bx, int(by)), P['choc3'])
    # plastic highlight + edge
    d.rectangle([14, top + 6, 17, bot - 14], fill=P['shk3'])
    d.rectangle([20, top + 6, 21, bot - 30], fill=P['shk2'])
    d.rounded_rectangle([8, top, 82, bot], 10, outline=P['shk0'], width=2)
    # label band
    d.rectangle([8, 118, 82, 150], fill=P['white'])
    d.rectangle([8, 118, 82, 121], fill=P['amber'])
    d.rectangle([8, 147, 82, 150], fill=P['amber'])
    for i, c in enumerate([P['red'], P['amber'], P['red']]):
        d.rectangle([28 + i * 12, 128, 35 + i * 12, 140], fill=c)
    # measuring ticks
    for y in range(60, 112, 10): d.line([70, y, 78, y], fill=P['shk2'])
    return im

def sc_hook(t, im, d):
    im.paste(GRID)
    # shake / drink motion
    ang, lvl, dx, dy = 0.0, 0.92, 0, 0
    if t < 1.1:
        ang = math.sin(t * 28) * 11 * (1 - t / 1.3)
        dy = -abs(math.sin(t * 28)) * 6
    elif t < 2.7:
        p = (t - 1.1)
        ang = -38 * eio(p / 0.35) if p < 1.25 else -38 * (1 - eio((p - 1.25) / 0.35))
        dx = -int(18 * min(1, p / 0.35)) if p < 1.25 else -int(18 * (1 - eio((p - 1.25) / 0.35)))
        lvl = 0.92 - 0.8 * ease((p - 0.3) / 1.0)
    else:
        lvl = 0.12
    if t >= 2.7: lvl = 0.12
    sh = shaker_img(lvl, t).rotate(ang, resample=Image.NEAREST, expand=True)
    cx, cy = 135 + dx, 300 + dy
    im.paste(sh, (int(cx - sh.width / 2), int(cy - sh.height / 2)), sh)
    # powder puffs while shaking
    if t < 1.1:
        rr = random.Random(int(t * 10))
        for i in range(6):
            a = rr.random() * 6.28; r = 30 + rr.random() * 30
            px, py = cx + math.cos(a) * r, 190 + math.sin(a) * r * 0.6
            d.rectangle([px, py, px + 2, py + 2], fill=P['choc3'])
    # table shadow
    d.ellipse([90, 418, 180, 428], fill=P['ink'])
    return lvl

# ================= VESSEL / MUSCLE / LIVER =================
def make_vessel_bg():
    im = grid_bg(); d = ImageDraw.Draw(im)
    # muscle fibers
    for i, y in enumerate(range(96, 180, 16)):
        off = (i % 2) * 20
        d.rounded_rectangle([-10 + off, y, 290, y + 13], 6, fill=P['mus1'])
        d.rectangle([-10, y + 2, 290, y + 4], fill=P['mus2'])
        d.rectangle([-10, y + 3, 290, y + 3], fill=P['mus3'])
        d.rectangle([-10, y + 10, 290, y + 13], fill=P['mus0'])
        for x in range(off % 4, LW, 4): d.line([x, y + 5, x, y + 9], fill=P['mus2'])
    # vessel
    d.rectangle([0, 196, LW, 276], fill=P['wall0'])
    d.rectangle([0, 199, LW, 273], fill=P['wall1'])
    d.rectangle([0, 203, LW, 269], fill=P['plasma1'])
    d.rectangle([0, 203, LW, 206], fill=P['plasma2'])
    d.rectangle([0, 264, LW, 269], fill=P['plasma0'])
    for y in (199, 200): d.line([0, y, LW, y], fill=P['wall2'])
    # liver hex lobules
    rr = random.Random(4)
    R = 13
    for row in range(-1, 14):
        for col in range(-1, 13):
            cx = col * R * 1.73 + (row % 2) * R * 0.866
            cy = 292 + row * R * 1.5
            pts = [(cx + R * math.cos(math.radians(60 * k + 30)), cy + R * math.sin(math.radians(60 * k + 30))) for k in range(6)]
            d.polygon(pts, fill=P['liv1'], outline=P['liv0'])
            d.polygon([(cx + (R - 4) * math.cos(math.radians(60 * k + 30)), cy - 1 + (R - 4) * math.sin(math.radians(60 * k + 30))) for k in range(6)], fill=P['liv2'])
            d.point((cx - 4, cy - 5), P['liv3']); d.point((cx - 3, cy - 5), P['liv3'])
            d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=P['nuc'])
    d.rectangle([0, 277, LW, 291], fill=P['bg'])
    for x in range(0, LW, 10): d.line([x, 277, x, 291], fill=P['grid'])
    d.rectangle([0, 181, LW, 195], fill=P['bg'])
    for x in range(0, LW, 10): d.line([x, 181, x, 195], fill=P['grid'])
    return im
VESSEL_BG = make_vessel_bg()

AMINOS = []
rr_ = random.Random(11)
for i in range(30):
    ts = 0.1 + i * 0.17
    lane = 212 + (i * 7) % 50
    bounce = (i % 3 == 0)
    xd = 150 + (i * 13) % 80
    ty = 304 + (i * 17) % 110
    AMINOS.append((ts, lane, bounce, xd, ty))
VX = 70.0

def amino_state(a, lt):
    ts, lane, bounce, xd, ty = a
    u = lt - ts
    if u < 0: return None
    x = -10 + u * VX
    y = lane
    flash = False
    if bounce and 60 <= x <= 120:
        q = (x - 60) / 60
        y = lane - math.sin(q * math.pi) * (lane - 208)
        flash = abs(q - 0.5) < 0.08
    tdive = (xd + 10) / VX
    if u >= tdive:
        k = (u - tdive) / 0.7
        if k < 1:
            x = xd + (u - tdive) * 18
            y = lerp(lane, ty, eio(k))
            return ("amino", x, y, flash)
        k2 = u - tdive - 0.7  # converted
        x0 = xd + 0.7 * 18
        if k2 < 0.15: return ("pop", x0, ty, k2)
        if k2 < 0.85:
            return ("urea", x0 + k2 * 10, lerp(ty, 236, eio((k2 - 0.15) / 0.7)), 0)
        return ("urea", x0 + 7 + (k2 - 0.85) * 75, 236 + math.sin(k2 * 6) * 3, 0)
    return ("amino", x, y, flash)

def sc_vessel(lt, im, d):
    im.paste(VESSEL_BG)
    for i in range(24):
        x = (i * 23 + lt * 55 * (0.85 + (i % 4) * 0.08)) % (LW + 20) - 10
        y = 214 + (i * 11) % 46 + math.sin(lt * 3 + i) * 2
        rbc(d, x, y)
    flashes = []
    for a in AMINOS:
        s = amino_state(a, lt)
        if not s: continue
        kind, x, y, extra = s
        if x > LW + 10: continue
        if kind == "amino":
            amino(d, x, y, lt * 8 + x)
            if extra: flashes.append((x, 206))
        elif kind == "pop":
            r = 2 + extra * 40
            d.ellipse([x - r, y - r, x + r, y + r], outline=P['urea2'])
        else:
            urea(d, x, y)
    for x, y in flashes:
        d.line([x - 3, y - 3, x + 3, y + 3], fill=P['red'], width=2)
        d.line([x - 3, y + 3, x + 3, y - 3], fill=P['red'], width=2)
    return flashes

# ================= KIDNEY (nephron) =================
GC = (135, 182)
AFF = [(-12, 138), (30, 140), (70, 150), (100, 166), (118, 176)]
EFF = [(152, 174), (172, 160), (205, 146), (240, 140), (285, 138)]
TUB = [(135, 226), (135, 248), (110, 266), (108, 290), (160, 308), (162, 332), (114, 350), (135, 374), (135, 392)]

def loop_pts(n=60, r=24):
    return [(GC[0] + math.cos(a) * r * (1 + 0.15 * math.sin(5 * a)), GC[1] + math.sin(a) * r * 0.9 * (1 + 0.15 * math.sin(5 * a)))
            for a in [math.pi + 2 * math.pi * k / n for k in range(n + 1)]]

AFF_P = smooth_path(AFF)
BLOOD_P = Path(densify(smooth_path(AFF).pts + loop_pts() + smooth_path(EFF).pts, 1.0))
FILT_P = smooth_path([GC, (135, 205)] + TUB)

def make_kidney_bg():
    im = grid_bg(); d = ImageDraw.Draw(im)
    # capsule
    cx, cy = GC
    d.ellipse([cx - 46, cy - 44, cx + 46, cy + 46], fill=P['cap0'])
    d.ellipse([cx - 41, cy - 39, cx + 41, cy + 41], fill=P['cap1'])
    d.ellipse([cx - 37, cy - 35, cx + 37, cy + 37], fill=P['lumen'])
    # tubule
    tp = densify(smooth_path(TUB).pts, 1.0)
    tube(d, tp, 13, P['cap0'], P['cap1'])
    tube(d, tp, 7, P['cap1'], P['lumen'])
    # tank (bladder)
    d.rounded_rectangle([86, 388, 184, 446], 14, fill=P['cap0'])
    d.rounded_rectangle([90, 392, 180, 442], 12, fill=P['ink'])
    # vessels
    for pts in (smooth_path(AFF).pts, smooth_path(EFF).pts):
        dp = densify(pts, 1.0)
        tube(d, dp, 15, P['wall0'], P['wall1'])
        tube(d, dp, 10, P['wall1'], P['plasma1'], P['plasma2'])
    # glomerulus tuft
    for r, ph, k in [(26, 0, 5), (18, 1, 4), (10, 2, 3)]:
        pts = [(cx + math.cos(a) * r * (1 + 0.18 * math.sin(k * a + ph)), cy + math.sin(a) * r * 0.9 * (1 + 0.18 * math.sin(k * a + ph)))
               for a in [2 * math.pi * j / 90 for j in range(91)]]
        tube(d, densify(pts, 1.0), 6, P['wall0'], P['rbc1'], P['rbc3'])
    return im
KID_BG = make_kidney_bg()

PER_FLUSH = 14
def kid_particles(lt):
    """returns list of (kind, born) for urea/water"""
    out = []
    t, k = 0.0, 0
    while t < lt:
        rate = 3.0 + min(5.0, lt * 0) + min(6, t * 0.9)  # particles per second ramps with protein load
        if 7.4 <= t < 10.4: kind = "urea" if k % 4 else "water"
        else: kind = "water" if k % 2 else "urea"
        out.append((kind, t)); t += 1.0 / rate; k += 1
    return out

V_P = 95.0
def hydration(lt):
    if lt < 2: return 1.0
    if lt < 10.4: return 1 - 0.82 * ease((lt - 2) / 8.4)
    return 0.18 + 0.8 * eio((lt - 10.4) / 1.4)

def sc_kidney(lt, im, d):
    im.paste(KID_BG)
    hyd = hydration(lt)
    # dehydration tint on blood: redraw plasma lumen darker
    if hyd < 0.95:
        tint = mix(P['plasma1'], P['wall1'], (1 - hyd) * 0.8)
        for pts in (smooth_path(AFF).pts, smooth_path(EFF).pts):
            tube(d, densify(pts, 2.0), 10, tint, tint)
    # RBC flow
    n_rbc = 18 + int((1 - hyd) * 14)
    for i in range(n_rbc):
        s = (i * BLOOD_P.L / n_rbc + lt * 55) % BLOOD_P.L
        x, y = BLOOD_P.at(s)
        rbc(d, x + math.sin(i + lt * 4) * 1.5, y + math.cos(i * 2 + lt * 3) * 1.5, tint=(1 - hyd) * 0.3)
    absorbed = 0
    L1 = AFF_P.L + 6
    for kind, born in kid_particles(lt):
        s = (lt - born) * V_P
        jx = math.sin(born * 37) * 2.5; jy = math.cos(born * 53) * 2.5
        if s < L1:
            x, y = AFF_P.at(s)
        elif s < L1 + FILT_P.L:
            x, y = FILT_P.at(s - L1)
        else:
            absorbed += 1; continue
        (urea if kind == "urea" else water)(d, x + jx, y + jy)
    # water flood from left
    if lt >= 10.4:
        rr = random.Random(5)
        for i in range(40):
            st = 10.4 + i * 0.035
            s = (lt - st) * 140
            if 0 < s < AFF_P.L:
                x, y = AFF_P.at(s)
                water(d, x + rr.uniform(-4, 4), y + rr.uniform(-4, 4))
    # tank level
    lvl = (absorbed % PER_FLUSH) / PER_FLUSH
    flushes = absorbed // PER_FLUSH
    top = int(440 - 46 * lvl)
    if lvl > 0:
        d.rounded_rectangle([92, top, 178, 440], 10, fill=P['pee'])
        d.rectangle([94, top, 176, top + 2], fill=P['pee2'])
    return hyd, flushes, absorbed

# ================= TWIST: whole kidneys =================
def kidney_shape(w, h, flip, sick=0.0, glow=0.0):
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    cx = w / 2
    e = ((xx - cx) / (w * 0.42)) ** 2 + ((yy - h / 2) / (h * 0.47)) ** 2 < 1
    notch = ((xx - (w * 0.92)) / (w * 0.22)) ** 2 + ((yy - h / 2) / (h * 0.14)) ** 2 < 1
    body = e & ~notch
    l = 1 - np.sqrt((xx - w * 0.3) ** 2 + (yy - h * 0.25) ** 2) / (h * 0.85)
    B = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16, (h // 4 + 1, w // 4 + 1))[:h, :w]
    v = np.clip(l, 0, 0.999) * 4
    lo = np.floor(v).astype(int); idx = np.where(v - lo > B, np.minimum(lo + 1, 4), lo)
    cols = [P['kid0'], P['kid1'], P['kid2'], P['kid3'], P['kid4']]
    gray = (110, 100, 110)
    cols = [mix(c, mix(gray, c, 0.35), sick) for c in cols]
    arr = np.zeros((h, w, 4), np.uint8)
    pal = np.array(cols, np.uint8)
    arr[body, :3] = pal[idx[body]]; arr[body, 3] = 255
    if sick > 0:
        rng = np.random.default_rng(3)
        n = (np.sin(xx * 0.35 + rng.random() * 9) * np.cos(yy * 0.28) + np.sin(xx * 0.13 + yy * 0.2)) > 1.0 - sick * 0.6
        m = body & n
        arr[m, :3] = mix((80, 70, 80), P['kid0'], 0.3)
    outline = np.zeros_like(body)
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        outline |= np.roll(np.roll(body, dy, 0), dx, 1)
    outline &= ~body
    oc = mix(P['ink'], P['green'], glow)
    arr[outline, :3] = oc; arr[outline, 3] = 255
    if glow > 0:
        o2 = np.zeros_like(body)
        for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            o2 |= np.roll(np.roll(body, dy, 0), dx, 1)
        o2 &= ~body & ~outline
        arr[o2, :3] = mix(P['bg'], P['green'], glow * 0.6); arr[o2, 3] = 255
    im = Image.fromarray(arr, "RGBA")
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im

def sc_twist(lt, im, d):
    im.paste(GRID)
    sick = 0.0 if lt < 2.4 else eio((lt - 2.4) / 0.8)
    glow = (0.5 + 0.5 * math.sin(lt * 6)) * (1 - min(1, sick * 2)) if lt > 0.4 else 0
    bob = math.sin(lt * 2.5) * 2
    # ureters + bladder
    for x0 in (88, 182):
        pts = smooth_path([(x0 + (12 if x0 < 135 else -12), 260), (x0 + (20 if x0 < 135 else -20), 320), (135 + (-14 if x0 < 135 else 14), 388)]).pts
        tube(d, densify(pts, 1), 5, P['ink'], P['pee'])
    d.ellipse([105, 382, 165, 428], fill=P['ink'])
    d.ellipse([108, 385, 162, 425], fill=P['cap1'])
    d.ellipse([112, 398, 158, 423], fill=P['pee'])
    # aorta/vena cava
    d.rectangle([128, 182, 134, 380], fill=P['wall1']); d.rectangle([136, 182, 142, 380], fill=P['wat0'])
    for side, x in ((0, 58), (1, 152)):
        k = kidney_shape(64, 92, side == 1, sick, glow)
        # renal vessels
        yv = int(232 + bob)
        if side == 0:
            d.rectangle([110, yv - 6, 130, yv - 2], fill=P['wall1']); d.rectangle([110, yv + 1, 136, yv + 5], fill=P['wat0'])
        else:
            d.rectangle([140, yv - 6, 160, yv - 2], fill=P['wall1']); d.rectangle([134, yv + 1, 160, yv + 5], fill=P['wat0'])
        im.paste(k, (x, int(186 + bob)), k)
    return sick

# ================= compositor =================
def scene_frame(name, lt):
    im = Image.new("RGB", (LW, LH)); d = ImageDraw.Draw(im)
    info = None
    if name == "hook": info = sc_hook(lt, im, d)
    elif name == "vessel": info = sc_vessel(lt, im, d)
    elif name == "kidney": info = sc_kidney(lt, im, d)
    elif name == "twist": info = sc_twist(lt, im, d)
    else: info = sc_hook(0.0, im, d)
    return im, info

def which(t):
    for i, (n, a, b) in enumerate(SCN):
        if a <= t < b: return i
    return len(SCN) - 1

def frame(t):
    i = which(t)
    name, a, b = SCN[i]
    lt = t - a
    im, info = scene_frame(name, lt)
    wiping = i > 0 and lt < WIPE
    if wiping:
        pn, pa, pb = SCN[i - 1]
        prev, _ = scene_frame(pn, pb - pa - 0.001 + lt * 0.3)
        p = eio(lt / WIPE)
        yl = int(p * LH)
        comp = prev.copy()
        comp.paste(im.crop((0, 0, LW, yl)), (0, 0))
        dd = ImageDraw.Draw(comp)
        dd.rectangle([0, yl - 1, LW, yl], fill=P['white'])
        dd.line([0, yl + 1, LW, yl + 1], fill=P['wat2'])
        im = comp
    big = im.resize((W, H), Image.NEAREST)
    D = ImageDraw.Draw(big); D.fontmode = "1"
    if wiping: return big
    # ---------- overlays ----------
    if name == "hook":
        g = int(60 + 180 * ease((lt - 1.3) / 1.2))
        hud(D, f"PROTEIN TODAY: {g}g", col=P['amber'] if g > 150 else P['white'])
        caption(D, "What happens if you eat\ntoo much protein?", alpha=ease(lt / 0.3), hl=HL)
        if 1.5 < lt < 2.6:
            for k, (gx, gy) in enumerate([(300, 820), (720, 760), (260, 980)]):
                if lt > 1.5 + k * 0.3:
                    D.text((gx, gy), "GULP", font=font(40), fill=P['white'], stroke_width=5, stroke_fill=P['ink'])
        if lt > 2.75:  # scanner brackets
            p = eio((lt - 2.75) / 0.4)
            m = int(lerp(140, 300, p)); top, bot = int(lerp(380, 700, p)), int(lerp(1760, 1460, p))
            L = 60
            for (x, y, sx, sy) in [(m, top, 1, 1), (W - m, top, -1, 1), (m, bot, 1, -1), (W - m, bot, -1, -1)]:
                D.line([x, y, x + sx * L, y], fill=P['wat2'], width=6); D.line([x, y, x, y + sy * L], fill=P['wat2'], width=6)
    elif name == "vessel":
        hud(D, "INSIDE YOUR BODY", col=P['dim'])
        label(D, 30, 150, "MUSCLE", 200, 400, P['mus3'])
        D.rectangle([700, 360, 1010, 402], fill=P['ink'], outline=P['dim'], width=3)
        D.rectangle([706, 366, 1004, 396], fill=P['green'])
        D.text((720, 366), "FULL", font=font(24), fill=P['ink'])
        label(D, 240, 240, "BLOODSTREAM", 860, 1170, P['rbc3'])
        label(D, 40, 380, "LIVER", 200, 1720, P['liv3'])
        if 0.6 < lt < 3.4:
            s = amino_state(AMINOS[1], lt)
            if s and s[0] == "amino" and 0 < s[1] < LW: label(D, s[1], s[2], "AMINO ACIDS", 540, 1140, P['am1'])
        if lt > 4.2:
            label(D, 230, 236, "UREA", 900, 1090, P['urea1'])
        if lt < 3.4: caption(D, "Muscles only use\nwhat they need.", alpha=ease((lt - 0.1) / 0.3), hl=HL)
        else: caption(D, "The extra goes to your liver\nand becomes UREA (waste).", alpha=ease((lt - 3.4) / 0.3), hl=HL)
    elif name == "kidney":
        hyd, flushes, absorbed = info
        hour = 1 if lt < 3.5 else 3 if lt < 6 else 6 if lt < 8.5 else 8
        hud(D, f"HOUR {hour}")
        blink = hyd < 0.35 and int(lt * 6) % 2 == 0
        meter(D, 600, 140, 420, 44, hyd, P['wat1'], "HYDRATION", blink)
        label(D, 30, 140, "BLOOD IN", 170, 520, P['rbc3'])
        label(D, GC[0] + 8, GC[1] - 8, "FILTER", 700, 440, P['kid4'])
        if lt > 1.0: label(D, 108, 290, "UREA + WATER", 260, 1260, P['urea1'])
        label(D, 180, 420, "URINE", 900, 1560, P['pee'])
        D.text((780, 1640), f"PEE TRIPS x{flushes + 1}", font=font(30), fill=P['pee'], stroke_width=4, stroke_fill=P['ink'])
        if lt >= 10.4 and lt < 12.2:
            D.text((150, 640), "+WATER", font=font(52), fill=P['wat2'], stroke_width=6, stroke_fill=P['ink'])
        if lt < 3.6: caption(D, "Your kidneys filter\nurea out of your blood", alpha=ease((lt - 0.1) / 0.3), hl=HL)
        elif lt < 7.4: caption(D, "using water.\nMore protein = more pee.", alpha=ease((lt - 3.6) / 0.3), hl=HL)
        elif lt < 10.4: caption(D, "Lose too much water\n= dehydration.", alpha=ease((lt - 7.4) / 0.3), hl=HL)
        else: caption(D, "So drink more water!", alpha=ease((lt - 10.4) / 0.3), hl=HL)
    elif name == "twist":
        sick = info
        hud(D, "THE TWIST", col=P['amber'])
        if lt < 2.4:
            caption(D, "Healthy kidneys?\nStudies found no clear damage.", alpha=ease((lt - 0.1) / 0.3), hl=HL)
            if lt > 0.5:
                cx, cy, s = 540, 600, 60
                D.line([cx - s, cy, cx - s // 3, cy + s * 2 // 3, cx + s, cy - s * 2 // 3], fill=P['green'], width=22)
        else:
            caption(D, "Kidney disease?\nDifferent story: ask a doctor.", alpha=ease((lt - 2.4) / 0.3), hl=HL)
            if lt > 2.8 and int(lt * 4) % 2 == 0:
                cx, cy = 540, 600
                D.polygon([(cx, cy - 70), (cx - 80, cy + 60), (cx + 80, cy + 60)], fill=P['ink'])
                D.polygon([(cx, cy - 52), (cx - 62, cy + 48), (cx + 62, cy + 48)], fill=P['amber'])
                D.rectangle([cx - 7, cy - 20, cx + 7, cy + 20], fill=P['ink']); D.rectangle([cx - 7, cy + 28, cx + 7, cy + 40], fill=P['ink'])
    else:
        hud(D, "PROTEIN TODAY: 60g")
        caption(D, "Follow for part 2", alpha=ease(lt / 0.3), hl=HL)
    return big
