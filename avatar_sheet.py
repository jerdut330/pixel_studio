"""Design sheet for avatar.py -> out/avatar_sheet.png (+ out/avatar_sheet_preview.png at 1/3 size).
Organs come from scenes_breath (imported read-only) and are drawn between the avatar's back and front layers,
which is the pattern a scene should use:  draw_avatar(im, *anchor_from_cam(z, c), ..., organs=callback)."""
import sys
import pathlib
from lib import *
import avatar as AV

OUT = pathlib.Path(__file__).parent / "out"

def grid_im():
    im = Image.new("RGB", (LW, LH), P['bg']); d = ImageDraw.Draw(im)
    for x in range(0, LW, 10): d.line([x, 0, x, LH], fill=P['grid'])
    for y in range(0, LH, 10): d.line([0, y, LW, y], fill=P['grid'])
    return im

def breath_organs(b, tau=0.0, z=1.0, c=(135, 240)):
    import scenes_breath as SB
    T = SB.cam(z, c); WX, WY = SB.cam_inv(z, c)
    def organs(im):
        d = ImageDraw.Draw(im)
        for yy in range(172, 356, 8):
            d.rectangle([T((132, yy)), T((138, yy + 5))], fill=SB.SPINE)
            d.line([T((132, yy)), T((138, yy))], fill=hx('#2e3a52'), width=1)
        cur = SB.diaph_curve(b, 0.0)
        SB.paint_lungs_b(im, T, z, b, cur, WX, WY)
        SB.abdo_draw(im, T, z, b, 0.0)
        d = ImageDraw.Draw(im)
        SB.draw_diaph(d, T, z, cur, SB.DIAPH, mix(SB.B['tendon'], SB.DIAPH, 0.45))
        SB.ribs_b(d, T, z, b)
        SB.airway(d, T, z)
        SB.heart_draw(im, T, z, b, tau)
    return organs

def up(im, k=SC): return im.resize((im.width * k, im.height * k), Image.NEAREST)

def tagbox(D, s, x=36, y=36, sz=40, col=None):
    f = font(sz); w = f.getlength(s)
    D.rectangle([x - 12, y - 10, x + w + 12, y + sz + 10], fill=P['ink'], outline=P['dim'], width=3)
    D.text((x, y), s, font=f, fill=col or P['white'])

def panel_body(v, expr="neutral", b=0.0, xray=0.0, t=0.0, title=""):
    im = grid_im()
    org = breath_organs(b) if xray > 0 else None
    AV.draw_avatar(im, expr=expr, breath=b, xray=xray, t=t, variant=v, organs=org)
    big = up(im); D = ImageDraw.Draw(big); tagbox(D, title)
    return big

def panel_faces(v):
    big = Image.new("RGB", (1080, 1920), P['bg']); D = ImageDraw.Draw(big)
    tagbox(D, f"{v}  EXPRESSIONS (1x PIXELS, x6)")
    names = list(AV.EXPRESSIONS)
    for i, e in enumerate(names):
        im = Image.new("RGB", (AV.WW, AV.WH), P['bg'])
        AV.draw_avatar(im, expr=e, breath=1.0 if e == "inhale" else 0.0, t=0.3, variant=v)
        crop = up(im.crop((99, 86, 171, 160)), 6)
        cx, cy = (i % 2) * 540 + 54, 120 + (i // 2) * 450
        big.paste(crop, (cx, cy))
        D.rectangle([cx, cy, cx + crop.width - 1, cy + crop.height - 1], outline=P['grid'], width=2)
        f = font(32); s = e.upper(); D.text((cx + 216 - f.getlength(s) / 2, cy + crop.height + 4), s, font=f, fill=P['amber'])
    return big

def panel_mini(v):
    big = Image.new("RGB", (1080, 1920), P['bg']); D = ImageDraw.Draw(big)
    tagbox(D, f"{v}  MINI-MAP ICON 24x40")
    for k, (xr, org, lab) in enumerate(((1.0, True, "X-RAY + ORGANS"), (0.0, False, "DRESSED"))):
        ic = AV.mini_icon(v, xr, org)
        big.paste(up(ic, 10), (90 + k * 480, 150))
        D.text((90 + k * 480, 570), lab, font=font(32), fill=P['dim'])
    # in context: low-res frame with the icon top-left + a 'you are here' marker on the lungs
    fr = grid_im(); d = ImageDraw.Draw(fr)
    x0, y0 = 6, 39
    d.rectangle([x0 - 2, y0 - 2, x0 + AV.MINI_W + 1, y0 + AV.MINI_H + 1], fill=P['ink'], outline=BODY_LINE_())
    fr.paste(AV.mini_icon(v), (x0, y0))
    mx, my = AV.mini_xy(104, 210)
    d.rectangle([x0 + round(mx) - 1, y0 + round(my) - 1, x0 + round(mx) + 1, y0 + round(my) + 1], fill=P['amber'])
    d.point((x0 + round(mx), y0 + round(my)), P['white'])
    fr = fr.crop((0, 0, 135, 120))
    big.paste(up(fr, 8), (0, 860))
    D.text((40, 1830), "IN CONTEXT (x8), MARKER = mini_xy(104, 210)", font=font(28), fill=P['dim'])
    return big

def BODY_LINE_(): return AV.BODY_LINE

def build(variants=("A", "B")):
    rows = []
    for v in variants:
        nm = AV.VARIANTS[v]['name'].upper()
        panels = [panel_body(v, title=f"{v}: {nm}"),
                  panel_faces(v),
                  panel_body(v, "neutral", 0.0, 0.5, title=f"{v}  XRAY 0.5  REST"),
                  panel_body(v, "inhale", 1.0, 0.5, title=f"{v}  XRAY 0.5  FULL BREATH"),
                  panel_body(v, "neutral", 0.0, 1.0, title=f"{v}  XRAY 1.0  REST"),
                  panel_body(v, "hold", 1.0, 1.0, t=0.3, title=f"{v}  XRAY 1.0  FULL BREATH"),
                  panel_mini(v)]
        row = Image.new("RGB", (1080 * len(panels) + 20 * (len(panels) - 1), 1920), P['ink'])
        for i, p in enumerate(panels): row.paste(p, (i * 1100, 0))
        rows.append(row)
    sheet = Image.new("RGB", (rows[0].width, 1920 * len(rows) + 40 * (len(rows) - 1)), P['ink'])
    for i, r in enumerate(rows): sheet.paste(r, (0, i * 1960))
    OUT.mkdir(exist_ok=True)
    sheet.save(OUT / "avatar_sheet.png")
    sheet.resize((sheet.width // 3, sheet.height // 3), Image.LANCZOS).save(OUT / "avatar_sheet_preview.png")
    return sheet

if __name__ == "__main__":
    build(tuple(sys.argv[1:]) or ("A", "B"))
