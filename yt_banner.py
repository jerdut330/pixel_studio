"""YouTube banner 2560x1440 -> out/profile/yt_banner.png (+ yt_banner_check.png with the device crops outlined).
Pixel art at 640x360 scaled x4; title text drawn at full size.   python yt_banner.py
Safe area (all devices): centre 1546x423 -> at 1x x 127..513, y 127..233. Desktop shows the full width of that band."""
import pathlib, random
from lib import *
import avatar as AV
from avatar_sheet import grid_im, breath_organs

OUT = pathlib.Path(__file__).parent / "out" / "profile"
W1, H1, K = 640, 360, 4
BAND = (127, 233)                       # 1x y range every device shows
CX0, CY0, CW, CH = 82, 92, 106, 100     # avatar crop in world px (head, collar, upper chest)
AXP, AYP = 142, 132                     # where the crop lands at 1x (keeps the 10 px grid aligned)
SCAN_Y = 168                            # world y of the scanner line
CYAN, CYAN_HI = hx('#5ee6ff'), hx('#e6fbff')
YEL = hx('#ffd23f')


def grid(w, h):
    im = Image.new("RGB", (w, h), P['bg']); d = ImageDraw.Draw(im)
    for x in range(2, w, 10): d.line([x, 0, x, h], fill=P['grid'])   # x 2 mod 10 = matches the avatar crop
    for y in range(2, h, 10): d.line([0, y, w, y], fill=P['grid'])
    return im


def avatar_crop():
    top = Image.new("RGB", (LW, LH), P['bg']); AV.draw_avatar(top, expr="smile", t=0.3)
    bot = Image.new("RGB", (LW, LH), P['bg'])
    AV.draw_avatar(bot, expr="smile", xray=1.0, t=0.3, organs=breath_organs(0.0))
    im = bot.copy(); im.paste(top.crop((0, 0, LW, SCAN_Y)), (0, 0))
    m_top = np.array(top) != np.array(P['bg'], np.uint8)
    m_bot = np.array(bot) != np.array(P['bg'], np.uint8)
    mask = np.where(np.arange(LH)[:, None] < SCAN_Y, m_top.any(2), m_bot.any(2))
    box = (CX0, CY0, CX0 + CW, CY0 + CH)
    return im.crop(box), Image.fromarray((mask[CY0:CY0 + CH, CX0:CX0 + CW] * 255).astype(np.uint8))


def red_cell(d, x, y, s, col):
    """biconcave red cell, s = 0 small / 1 big, seen face on (pale centre)."""
    dark, mid, light = mix(col, P['bg'], 0.45), col, mix(col, hx('#ffffff'), 0.25)
    if s:
        d.ellipse([x, y, x + 8, y + 6], fill=mid, outline=dark)
        d.ellipse([x + 3, y + 2, x + 5, y + 4], fill=dark)
        d.point((x + 2, y + 1), light)
    else:
        d.ellipse([x, y, x + 5, y + 4], fill=mid, outline=dark)
        d.point((x + 2, y + 2), dark)


def decor(im):
    d = ImageDraw.Draw(im); rnd = random.Random(7)
    lo, hi = BAND
    for side in (0, 1):                                   # side panels inside the band (desktop / TV only)
        for _ in range(16):
            x = rnd.randint(8, 112) if side == 0 else rnd.randint(528, 626)
            y = rnd.randint(lo + 6, hi - 12)
            dim = rnd.uniform(0.35, 0.8)
            red_cell(d, x, y, rnd.random() < 0.5, mix(P['bg'], hx('#d23c3c'), dim))
        for _ in range(10):
            x = rnd.randint(4, 120) if side == 0 else rnd.randint(522, 634)
            y = rnd.randint(lo + 2, hi - 4)
            d.rectangle([x, y, x + 1, y + 1], fill=mix(P['bg'], CYAN, rnd.uniform(0.25, 0.6)))
    for _ in range(40):                                   # sparse dim cells outside the band (TV only)
        x, y = rnd.randint(0, W1 - 10), rnd.choice([rnd.randint(4, lo - 14), rnd.randint(hi + 6, H1 - 10)])
        red_cell(d, x, y, 0, mix(P['bg'], hx('#d23c3c'), rnd.uniform(0.15, 0.3)))


def scan_line(im, y):
    d = ImageDraw.Draw(im); a = np.array(im).astype(float)
    for k, al in ((3, 0.15), (2, 0.3), (1, 0.55)):
        for yy in (y - k, y + k):
            a[yy] = a[yy] * (1 - al) + np.array(CYAN) * al
    im.paste(Image.fromarray(a.astype(np.uint8)))
    ImageDraw.Draw(im).line([0, y, W1, y], fill=CYAN_HI)


def fit_font(text, max_w, start):
    sz = start
    while font(sz).getlength(text) > max_w: sz -= 4
    return font(sz)


def text_layer(big, sy):
    D = ImageDraw.Draw(big)
    x0, x1 = 1060, 2040
    f = fit_font("PIXEL X-RAY LAB", x1 - x0, 140)
    parts = [("PIXEL ", P['white']), ("X-RAY", YEL), (" LAB", P['white'])]
    x, y = x0, 540
    for s, c in parts:
        D.text((x, y), s, font=f, fill=c, stroke_width=8, stroke_fill=P['ink']); x += f.getlength(s)
    ft = fit_font("What happens in your body if...?", x1 - x0, 60)
    D.text((x0, 680), "What happens in your body if...?", font=ft, fill=P['white'], stroke_width=6, stroke_fill=P['ink'])
    fs = font(40); s = "NEW SHORTS  TUE · THU · SAT"
    w = fs.getlength(s)
    D.rectangle([x0 - 14, 752, x0 + w + 14, 752 + 40 + 24], fill=P['ink'], outline=CYAN, width=4)
    D.text((x0, 762), s, font=fs, fill=CYAN_HI)


def build():
    im = grid(W1, H1)
    decor(im)
    av, mask = avatar_crop()
    im.paste(av, (AXP, AYP), mask)
    sy = AYP + (SCAN_Y - CY0)
    scan_line(im, sy)
    big = im.resize((W1 * K, H1 * K), Image.NEAREST)
    text_layer(big, sy)
    return big


def check(big):
    c = big.copy(); D = ImageDraw.Draw(c)
    for (w, h), col, lab in (((2560, 1440), '#ffffff', "TV"), ((2560, 423), '#ffd23f', "DESKTOP"),
                             ((1855, 423), '#ff8a3d', "TABLET"), ((1546, 423), '#5ee6ff', "MOBILE / SAFE")):
        x0, y0 = (2560 - w) // 2, (1440 - h) // 2
        D.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], outline=hx(col), width=6)
        D.text((x0 + 12, y0 + 8), lab, font=font(28), fill=hx(col))
    return c


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    b = build()
    b.save(OUT / "yt_banner.png")
    check(b).resize((1280, 720), Image.LANCZOS).save(OUT / "yt_banner_check.png")
    b.crop(((2560 - 1546) // 2, (1440 - 423) // 2, (2560 + 1546) // 2, (1440 + 423) // 2)).save(OUT / "yt_banner_mobile.png")
    print("wrote", OUT)
