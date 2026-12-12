"""Channel profile pictures from the avatar -> out/profile/profile_<name>.png (1080x1080) + a preview sheet
showing each one as a circle at real app sizes.   python profile_pic.py"""
import pathlib
from lib import *
import avatar as AV
from avatar_sheet import grid_im, breath_organs

OUT = pathlib.Path(__file__).parent / "out" / "profile"
CROP = (67, 82, 202, 217)            # 135x135 world px: head, shoulders, upper chest -> x8 = 1080
SCAN_Y = 174                         # scanner line (world y) for the x-ray split: just under the collar


def avatar_im(expr, xray=0.0):
    im = grid_im()
    AV.draw_avatar(im, expr=expr, xray=xray, t=0.3, variant="A", organs=breath_organs(0.0) if xray else None)
    return im


def scan_split(expr):
    """Clothed above the scanner line, x-ray below, with the cyan scanner line: the channel's opening move."""
    top, bot = avatar_im(expr), avatar_im(expr, 1.0)
    im = bot.copy(); im.paste(top.crop((0, 0, LW, SCAN_Y)), (0, 0))
    d = ImageDraw.Draw(im)
    glow = hx('#5ee6ff')
    for k, a in ((3, 0.18), (2, 0.35), (1, 0.6)):
        for y in (SCAN_Y - k, SCAN_Y + k):
            for x in range(LW):
                d.point((x, y), mix(im.getpixel((x, y)), glow, a))
    d.line([0, SCAN_Y, LW, SCAN_Y], fill=hx('#e6fbff'))
    return im


def finish(im):
    return im.crop(CROP).resize((1080, 1080), Image.NEAREST)


def preview(pics):
    """Each option as a circle at 400, 110 and 40 px (profile page, comments, notifications)."""
    sizes = (400, 110, 40)
    W = 60 + sum(s + 40 for s in sizes)
    sheet = Image.new("RGB", (W, 60 + len(pics) * 470), hx('#ffffff'))
    D = ImageDraw.Draw(sheet)
    for r, (name, im) in enumerate(pics):
        x, y = 40, 40 + r * 470
        D.text((x, y), name.upper(), font=font(24), fill=hx('#222222'))
        for s in sizes:
            sm = im.resize((s, s), Image.LANCZOS)
            m = Image.new("L", (s, s)); ImageDraw.Draw(m).ellipse([0, 0, s - 1, s - 1], fill=255)
            sheet.paste(sm, (x, y + 40), m); x += s + 40
    return sheet


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    pics = [("smile", finish(avatar_im("smile"))),
            ("scan_smile", finish(scan_split("smile"))),
            ("scan_surprised", finish(scan_split("surprised")))]
    for name, im in pics:
        im.save(OUT / f"profile_{name}.png")
    preview(pics).save(OUT / "profile_preview.png")
    print("wrote", OUT)
