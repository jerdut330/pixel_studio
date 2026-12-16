"""11 Spinning v6. The longitudinal section always has the utricle on screen left."""
import platform as _platform
def _no_wmi(*a): raise OSError("WMI query skipped")
_platform._wmi_query = _no_wmi      # this machine's WMI service hangs; scipy's import asks it for the CPU arch (process-local)
from lib import *
import scenes_stomachgrowl as GR
import scenes_breath2 as B2                                # rib / lung / heart polygons only, until body.py exists
import avatar as AV
from functools import lru_cache
from kit import (YY, XX, BAY, BAYER4, compose, erode, fade_top, BAYF, lab, grid_world, _masked, View, shade4, dimm, hsh,
                 pl2, LBIG, LSM, fg_particles, vor2, paint, blend_px, Cells, speckle, bands)
from scenes_gum import BODY_FILL, BODY_LINE       # body outline: still in the old file until body.py

TOTAL=46.
SCN=[("hook",0,4.8),("rewind",4.8,8.8),("lag",8.8,12.8),
     ("tilt",12.8,20.8),("steady",20.8,28.8),("stop_spinning",28.8,32.8),
     ("twist",32.8,36.8),("return",36.8,44.4),("settle",44.4,TOTAL)]
T_FLASH=4.2
T_SC0,T_SC1=2.8,4.
YEL,MINT,CORAL,AMBER=[hx(c) for c in ("ffd84a","b9f4c1","ff7060","ffb427")]

def u(t,a,b): return ease((t-a)/(b-a))
def val(t,*keys): return keyed(keys,t)[0]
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

BONE_R = ramp('#6a5f48', '#bfae8a', '#d9c9a0', '#e8dcc0', '#f6ecd0')
GH_MAP = [(BODY_FILL, hx('#2a1618')), (BODY_LINE, hx('#b08070')), (AV.SEAM, mix(hx('#b08070'), hx('#2a1618'), 0.45))]
def _warm(L):
    out = []
    for im in (L.back, L.front):
        a = np.array(im); rgb = a[..., :3]
        for src, dst in GH_MAP:
            m = (rgb == np.array(src, np.uint8)).all(-1); rgb[m] = dst
        out.append(Image.fromarray(a, "RGBA"))
    return L._replace(back=out[0], front=out[1])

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


def stroke(d,pts,col,w=1):
    d.line(pts,fill=hx(col) if isinstance(col,str) else col,width=max(1,round(w)),joint='curve')

def curve(d,pts,col,w=1): stroke(d,smooth_path(pts,7).pts,col,w)
def oval(d,x,y,r,h,col):
    d.ellipse((x-r,y-h,x+r,y+h),fill=hx(col) if isinstance(col,str) else col)


H1=["You stop spinning.","Why is the **room** still moving?"]
CAPS=[
    (0,4,H1),
    (5.2,8.8,["Rewind. Deep in each ear,","tiny **loops** turn with you."]),
    (8.9,12.7,["Your **head** turns first.","The fluid lags behind."]),
    (12.9,16.7,["The fluid bends a **jelly wall**.","That tips the tiny hairs."]),
    (16.9,20.7,["That **tilt** tells your brain","which way you're turning."]),
    (21,24.7,["You keep spinning.","The fluid **catches up**."]),
    (24.9,28.7,["The wall relaxes.","The hairs **stand upright**."]),
    (28.9,32.7,["Your **head stops first**.","The fluid keeps moving."]),
    (32.9,36.7,["The wall bends the **other way**.","The hairs tip with it."]),
    (36.9,40.6,["Your brain **senses a turn**.","So the room seems to spin."]),
    (40.7,44.3,["You try to leave.","The **door** goes first."]),
    (44.4,46.,H1)]
CAP_GY, CAP_MAXW = 194,1010
def _segs(s): return [(p, YEL if k % 2 else P['white']) for k, p in enumerate(s.split("**")) if p]

def cap_size(lines):
    for sz in (56, 48):
        if all(font(sz).getlength(l.replace("**", "")) <= CAP_MAXW for l in lines): return sz
    return 40

def draw_captions(D, t):
    if T_FLASH <= t < T_FLASH + 0.15: return                                  # never over the white dive flash
    for t0, t1, lines in CAPS:
        if t0 <= t < t1:
            a = u(t,4.,3.88) if t < 4. else 1.
            if a < 0.06: return
            sz = cap_size(lines); f = font(sz); top = f.getbbox("A")[1]; ch = f.getbbox("A")[3] - top
            for k, s in enumerate(lines):
                y = CAP_GY + k * (ch + 22) - top
                segs = _segs(s); w = sum(f.getlength(p) for p, _ in segs); x = W / 2 - w / 2
                for p, col in segs:
                    c = mix(P['bg'], col, a) if a < 1 else col
                    D.text((x, y), p, font=f, fill=c, stroke_width=7, stroke_fill=P['ink'])
                    x += f.getlength(p)



STAGES=[(4.8,20.8,"START",AMBER),(20.8,28.8,"STEADY",MINT),(28.8,40.6,"STOP SPINNING",hx("ffc797"))]
BEATS=[a for a,*_ in STAGES]
def hud_alpha(t):return u(t,4.8,5.2)*u(t,40.53,39.91) if not 28.8<=t<CUT_OUT else 0.
def draw_hud(D, t):
    a = 1.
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


def deflect(t):
    # One coherent movement with no pause or rebound at the peak.
    # The long spin is compressed, leaving time to read the first lean.
    # On stopping, begin to recover immediately after the peak, without
    # dropping the opposite tilt at the change of caption.
    if t<29.5:
        rise=u(t,9.77,14.07)
        relax=.15*u(t,14.07,22.8)+.85*u(t,21.51,26.07)
        return -rise*(1-relax)
    x=min(1,max(0,(t-32.2)/5.03))
    return u(t,29.94,32.2)*(1-x**2.48)**2

def draw_meter(d,t):
    b=deflect(t)
    f=font(48)
    d.text((50,94-f.getbbox("B")[1]),"BEND",font=f,fill=hx("fff0ac"),stroke_width=4,stroke_fill=P['ink'])
    d.rectangle((50,134,470,170),fill=P['ink'],outline=hx("c3ada1"),width=3)
    mid=260
    if b:
        x,x1=sorted((mid,mid+round(204*b)))
        c=AMBER if b<0 else CORAL
        d.rectangle((x,140,x1,164),fill=c)
        d.rectangle((x,140,x1,145),fill=mix(c,P['white'],.44))
    d.rectangle((256,130,264,174),fill=P['white'])

EAR=(150,130)
MINI_ICON=AV.mini_icon("A",0.,False)
MK=tuple(round(q) for q in AV.mini_xy(*EAR))
MINI_POS = (6,88)
GLOWC = YEL
def draw_mini(im, t):
    d = ImageDraw.Draw(im); x0, y0 = MINI_POS
    d.rectangle([x0 - 2, y0 - 2, x0 + AV.MINI_W + 1, y0 + AV.MINI_H + 1], fill=P['ink'], outline=hx('#b08070'))
    im.paste(MINI_ICON, MINI_POS)
    cx, cy = x0 + MK[0], y0 + MK[1]
    r = 2 + int((t % 1.0) * 2)
    d.ellipse([cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1], outline=P['ink'])
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GLOWC if r < 3 else mix(GLOWC, P['ink'], 0.4))
    d.rectangle([cx - 0.5, cy - 0.5, cx + 0.5, cy + 0.5], fill=P['white'] if (t % 1.0) < 0.5 else GLOWC)

# ============================== avatar cameo (inside scenes, top-right) ==============================
CAMEO_BOX = (199, 82, 267, 148)
CAMEO_CROP = (102, 91)


CAMEOS=[(4.8,'curious'),(7.62,'surprised'),(8.9,'curious'),(11.3,'puzzled'),
        (12.86,'surprised'),(14.8,'curious'),(17.2,'bored'),(19.3,'curious'),
        (20.8,'puzzled'),(24.8,'glance_worry'),(26.42,'strain'),(29.5,'gasp'),
        (34.52,'puzzled')]
# The cut lands on a squint, then lets the avatar try to focus.
# Local portrait drawing is shared by the close shot and its reaction inset.
CUT_IN=878/30
CUT_OUT=897/30
def discomfort(t):
    return val(t,(CUT_IN,.46),(29.51,1),(29.64,.98),(29.94,.68),
               (30.39,.43),(30.88,.51),(31.54,.64),(32.13,1),
               (32.45,.98),(33.18,.64),(34.05,.36),(34.52,0))

@lru_cache(None)
def pressed_face(level):
    a=AV.avatar_sprite('A','wince')
    im=Image.fromarray(a.rgb[80:160,100:171]).convert("RGBA")
    im.putalpha(Image.fromarray(a.head[80:160,100:171]))
    d=ImageDraw.Draw(im)
    skin=hx("e6a483")
    ink=hx("201727")
    dark=hx("352034")
    # Warm creases rise with the cheek, leaving the iris briefly visible.
    for side in (-1,1):
        x=35+side*10
        d.rectangle((x-4,41,x+4,52),fill=skin)
        def pts(*pairs):return [(x+side*a,y) for a,y in pairs]
        d.line(pts((-5,44),(-4,43),(-1,43),(4,46)),fill=hx("d38368"))
        d.line(pts((-5,44),(-4,42),(-2,42),(2,44),(4,44)),fill=dark,width=2)
        d.point((x-4*side,41),fill=dark)
        d.line(pts((0,54),(3,53),(5,53)),fill=hx("d57968"))
        d.line(pts((-1,55),(3,54)),fill=hx("f18b79"))
        d.line(pts((1,58),(4,58)),fill=skin)
        if level>=4 or side<0 and level>=2:
            d.line(pts((4,47),(3,47),(-3,50)),fill=ink,width=2)
            d.line(pts((-3,50),(2,51),(4,52)),fill=ink,width=1)
            d.line(pts((-1,51),(2,52)),fill=hx("b76a56"))
            d.point((x-side*3,49),fill=ink)
        else:
            drop=1 if level>=2 else 0
            d.polygon(pts((-3,48+drop),(0,47+drop),(3,48+drop),(2,51),(-2,51)),fill=ink)
            d.line(pts((-4,49+drop),(0,47+drop),(4,48+drop)),fill=ink,width=2)
            d.line(pts((-1,50),(1,50)),fill=hx("389590"))
            d.point((x-1,48+drop),fill=hx("ffdfbf"))
            d.line(pts((0,52),(2,52),(3,51)),fill=hx("b66c5d"))
    d.line([(35,43),(35,45)],fill=hx("bf735c"))
    d.line([(34,46),(35,47)],fill=hx("f4b795"))
    d.rectangle((29,64,41,70),fill=skin)
    if level>=2:
        d.polygon([(29,69),(30,66),(33,65),(38,65),(40,67),(40,69),
                   (37,68),(32,68)],fill=hx("742736"))
        d.line([(31,67),(33,66),(37,66),(39,67)],fill=hx("ffe5c4"))
        d.line([(33,69),(37,69)],fill=hx("f5b393"))
    else:
        d.line([(31,68),(33,66),(37,66),(39,67)],fill=hx("722836"),width=2)
    return im

def wince_pose(t):
    a=discomfort(t)
    bank=val(t,(CUT_IN,-.8),(29.55,7.2),(29.94,5.4),(30.42,1.2),
             (31.54,3.6),(32.22,6.7),(33.4,2.9),(34.52,0))
    return a,math.radians(bank)

def portrait(im,t,at,scale):
    a,angle=wince_pose(t)
    level=round(a*5)
    f=pressed_face(level)
    # Rotate the entire head about the neck. Canvas coordinates of the eyes
    # and jaw follow exactly this rigid transform during the dip.
    x,y=at
    c,s=math.cos(angle)/scale,math.sin(angle)/scale
    affine=(c,s,35.5-c*x-s*y,-s,c,74.5+s*x-c*y)
    if scale<1:
        # Recover oblique eyelids and the tips of the brows on the 68px portrait.
        m=4
        sub=(c/m,s/m,affine[2],-s/m,c/m,affine[5])
        he=f.transform((im.width*m,im.height*m),Image.Transform.AFFINE,sub,Image.Resampling.NEAREST)
        he=he.resize(im.size,Image.Resampling.BOX)
    else:
        he=f.transform(im.size,Image.Transform.AFFINE,affine,Image.Resampling.NEAREST)
    im.paste(he,(0,0),he)
    return he.getbbox()

def reaction(t):
    import avatar_spinning_v2 as actor
    a,angle=wince_pose(t)
    k=u(t,CUT_IN,CUT_OUT)
    scale=5.00+.21*k
    # Same room, eye-level. The front edge of the hood rises as the
    # shoulders tense. Keep motion small enough to preserve the neck.
    px=127+3*k
    py=102+6*a-3*k
    def T(x,y):
        return px+scale*(x+.025*(y-38)),py+scale*(y-1.1*a*abs(x)/18)
    im=actor.room().transform((LW,LH),Image.Transform.AFFINE,
          (1/scale,0,428-px/scale,0,1/scale,215-py/scale),Image.Resampling.NEAREST)
    p=actor.Pen(im,T,scale)
    actor.torso(p)
    # Stitching along the rim of the hood, side shadow below the jaw.
    p.line("194657",.42,(-17,46),(-10,51),(-4,53))
    p.line("195562",.43,(15,47),(11,50),(4,54))
    p.line("55b1af",.38,(14,42),(11,45),(6,47))
    p.poly("995344",(-6,35),(6,35),(6,41),(1,44),(-6,41))
    box=portrait(im,t,(px+2*a,py+scale*(38.3+1.25*a)),scale*.54)
    assert box and box[1]>80 and box[2]<237 and box[3]<390,box
    return im

def draw_cameo(im,t):
    expr = next(e for ts,e in reversed(CAMEOS) if ts<=t)
    if AV.idle_blink(t,3.7,.10,.28) and expr in ('neutral','curious','puzzled'): expr='blink'

    a = AV.avatar_sprite("A",expr,t=round(t*6)/6 if expr in ("strain","gasp") else 0)
    x0,y0,x1,y1 = CAMEO_BOX
    bob = round(u(t,12.5,14.8)*u(t,16.75,16.45)*3 + u(t,34.7,34.85)*u(t,35.1,34.9)*2)
    c = Image.new('RGB',(68,66),hx('201b20'))
    sl = np.s_[91+bob:157+bob,102:170]
    if CUT_OUT<=t<34.52:
        strain,_=wince_pose(t)
        portrait(c,t,(32,61+2*strain),.87)
    else:
        c.paste(Image.fromarray(a.rgb[sl]),(0,0),Image.fromarray(a.body[sl]))

    ImageDraw.Draw(c).rounded_rectangle((0,0,67,65),7,outline=hx('ce9f76'))
    mask = Image.new("L",c.size)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,67,65),7,255)
    im.paste(c,(x0,y0),mask)


    if 20.8<=t<28.8:
        phi=(min(t,28.8)-20.8)*270
        d=ImageDraw.Draw(im)
        for j in range(4):
            a=phi+j*90
            d.arc((196,78,269,152),a,a+56,fill=P["ink"],width=4)
            d.arc((196,78,269,152),a,a+56,fill=MINT,width=2)

# The focal point may move inside a translating organ. The camera follows
# that point with independent screen pinning, keeping all other anchors
# (including leaders and the rest axis) in the same coordinate system.
class Follow(View):
    def __init__(self,z,focus,at=(135,240),motion=(0,0),lock=1):
        target=tuple(at[i]+z*motion[i]*(1-lock) for i in range(2))
        super().__init__(z,focus,target)
        self.checks=[]
    def track(self,name,point,r=0):
        x,y=self.T(point)
        self.checks.append((name,(x-r,y-r,x+r,y+r)))
        return x,y
    def sample(self,im,origin=(0,0),scale=1):
        k=scale/self.z
        x,y=self.T(origin)
        return im.transform((LW,LH),Image.Transform.AFFINE,
                            (k,0,-x*k,0,k,-y*k),Image.Resampling.NEAREST)

def halo(d,p,r,t,c):
    x,y=p
    for k in range(8):
        a=t*64+k*45
        d.arc((x-r,y-r,x+r,y+r),a,a+29,c,width=2)

def cross(d,x,y,r,c):
    for h in range(-r,r+1):
        w=round(r*.68*(1-abs(h)/r)**3)
        d.line((x-w,y+h,x+w,y+h),fill=c)

def skull(im,v,deep):
    d=ImageDraw.Draw(im)
    T=v.T
    def egg(x,y,w,h,c):oval(d,*T((x,y)),w*v.z,h*v.z,c)
    def shape(pts,c):d.polygon(v.P(pts),hx(c))
    def line(pts,c,w):curve(d,v.P(pts),c,v.z*w)
    for x in (110.5,159.5):
        egg(x,131,3,6.2,'bc705a')
        egg(x,131,2,4.8,'763c36')
    for r,c in [(1.02,'4c2f29'),(1,'eed8ae'),(.96,'bf9670'),(.91,'dfbd91'),(.84,'743839')]:
        egg(135,119,23*r,22*r,c)
    rng=random.Random(910)
    for i in range(285):
        a=rng.uniform(0,6.29)
        r=rng.uniform(.85,.963)
        d.point(T((135+23*r*math.cos(a),119+22*r*math.sin(a))),hx(rng.choice(('a77552','ffdfaf'))))
    shape([(114,125),(115,134),(119,139),(121,146),(128,151),(142,151),
           (149,146),(151,139),(155,134),(156,125)],'b58a68')
    for sg in (-1,1):
        def points(q):return [(135+sg*x,y) for x,y in q]
        shape(points([(0,123),(19,121),(19,134),(14,137),(11,145),(4,149),(0,149)]),'714539')
        line(points([(17,135),(13,144),(7,148),(0,149)]),'dab88b',1.2)
        for x in range(1,10,2):line(points([(x,140-x*.12),(x,144-x*.12)]),'bd926b',1.55)
        line(points([(0,142),(7,141),(10,140)]),'4d3027',.6)
        shape(points([(0,130),(3,136),(2,137),(0,136)]),'321e20')
    egg(135,129,3.8,6.3,'a3544b')
    if not deep:
        for sx in (125,145):
            egg(sx,128,7,5.7,'f4d6ab')
            egg(sx,128,6.2,5,'422428')
        return
    for sg in (-1,1):
        def pts(q):return [(135+sg*x,y) for x,y in q]
        shape(pts([(7,124),(21,121),(22,132),(17,136),(10,135)]),'b4865e')
        egg(135+sg*9,128,5.6,4.6,'5a332c')
        egg(135+sg*9,128,4.8,4,'432526')
        # Branching gyri taper toward the longitudinal fissure.
        folds=[[(1,120),(1.4,107),(4,103),(9,104),(8,108),(5,109)],
              [(11,105),(15,109),(19,115),(18,121),(13,123),(11,121)],
              [(4,115),(4,111),(8,111),(13,109)],[(1,122),(5,124),(10,123)],
              [(5,119),(10,114),(15,114),(15,117),(13,119)],
              [(3,115),(6,116),(10,114)],[(10,117),(7,120),(4,119)]]
        for w,c in [(5.7,'713337'),(4.6,'a85454'),(3.3,'c06b63')]:
            for q in folds:line(pts(q),c,w)
        for q in folds:
            line(pts(q), '834040',.64)
            line(pts([(x+.24,y-.6) for x,y in q]), 'e5937c',.52)
        line(pts([(0,103),(0,116),(0,124)]),'693234',.6)
        # Pinna, meatus, drum and middle ear remain outside the labyrinth.
        line(pts([(25,130),(23,131),(20,130)]),'361c1a',1.75)
        line(pts([(20.35,128),(19.55,131.6)]),'ffe7b1',.7)
        egg(135+sg*18.5,129.7,1.2,1.8,'4c2e20')
        line(pts([(19.9,129),(18.9,128.7),(17.7,129.4)]),'e8b57d',.63)
        line(pts([(14.6,130),(9,131),(3,131)]),'edc898',.8)
        for x,y,h,w in [(15,128.65,1.6,1),(16.2,129.3,1.25,1.1),(15,130,.65,1.7)]:
            egg(135+sg*x,y,w,h,'fff0a4')
            egg(135+sg*x,y,w*.55,h*.55,'aa5426')
        egg(135+sg*13.8,131,1.21,1,'ffca54')
        egg(135+sg*13.7,131,.51,.5,'a85525')
    egg(135,130.5,2.6,2.4,'c2735c')
    line([(133,130),(135,131),(137,130)],'ea9876',.48)

@lru_cache(None)
def organ_plate(stage):
    # Render the torso once in a resting pose and reuse it for both scans.
    v=View(1,(135,240))
    win=AV.avatar_layers(xray=1).window&(v.WY>=157)&(v.WY<336)
    base=Image.new("RGB",(LW,LH),hx("2a1618"))
    return Image.fromarray(organs_layer(base,v,win,3.5,1,stage))

# Gross anatomy. Ochre trabeculae behind the three different loop planes.
@lru_cache(None)
def bed(kind):
    a=np.zeros((LH,LW,3),np.uint8)
    marrow=kind=='ridge'
    c=Cells(XX,YY,1,(9,15) if marrow else (18,15),32,.88)
    pal=ramp('48151a','62202a','782a30','85352e','994538') if marrow else ramp('39201b','563125','704531','83563a','93633d')
    c.paint(a,YY>=0,pal,k=.23,base=.49)
    n,q,dx,dy=c.nucleus(r=(.6,.37))
    a[n&c.inside(.1)]=hx('552023' if marrow else '4c271d')
    a[n&(dx<-.26)&c.inside(.1)]=hx('813039' if marrow else '613424')
    a[(c.nx>.61)&(c.gap<.22)&(c.gap>.12)]=hx('b84f40' if marrow else 'a4774c')
    im=Image.fromarray(a)
    d=ImageDraw.Draw(im)
    rng=random.Random(745)
    for i in range(3300):
        x=rng.randrange(270)
        y=rng.randrange(480)
        d.point((x,y),hx(rng.choice(('7f3034','a73e35','581d23') if marrow else ('ba8959','4e2d1e','875b3d'))))
    if not marrow:
        for i in range(36):
            x=rng.randrange(270)
            y=rng.randrange(480)
            for r,co in [(10,'9f7248'),(8,'66412b'),(7,'ab8154'),(6,'865733'),(4,'60341f'),(2,'481f19')]:
                d.ellipse((x-r,y-.65*r,x+r,y+.65*r),outline=hx(co))
    return im

def vessel(im,t,x,phase=0):
    d=ImageDraw.Draw(im)
    def p(y):return x+6*math.sin(y/41+phase)+4*math.sin(y/17+phase),y
    pts=[p(y) for y in range(-14,496,3)]
    for w,c in [(16,'471617'),(14,'8b3f33'),(11,'bc6548'),(8,'551519')]:
        stroke(d,pts,c,w)
    for y in range(0,490,20):
        a,b=p(y)
        oval(d,a+(-5 if y%40 else 5),b,1.1,3.6,'622325')
    for j in range(34):
        x0,y=p((j*15+t*23)%510-15)
        for w,h,c in [(3,4,'82191f'),(2.6,3.2,'bc3531'),(1.4,1.9,'81191e')]:oval(d,x0,y,w,h,c)
        d.point((x0-1,y-2),hx('de6146'))

AMP=(133,247)
ARCH=[(102,249),(91,220),(96,182),(119,158),(147,162),(163,185),(159,216),(146,232)]
BACK=[(146,232),(179,219),(206,228),(220,260),(209,294),(165,316),(131,303),(119,278)]
COMMON=[(146,232),(136,252),(115,266)]
LATERAL=[(112,258),AMP,(168,245),(199,250),(215,268),(190,283),(154,284),(119,269)]

def labyrinth(im,light):
    d=ImageDraw.Draw(im)
    def canal(path,w=19,lit=0,dim=0,bulb=None):
        pts=smooth_path(path,12).pts
        pal=('321e16','b88b56','f5d9a4','806b4c','929975','a4523a','e88c59','f9d698','fff6bb')
        on=('582813','ff9335','ffee92','b86224','ffb22a','bb5831','ffe56b','fffdbc','ffffff')
        for i,(width,off) in enumerate([(w+4,1),(w+1,0),(w,-.8),(w-4,0),(w-7,-1),(9,0),(7,0),(4,-.4),(1,-1.4)]):
            c=mix(mix(hx(pal[i]),hx(on[i]),lit),hx("38221d"),dim)
            stroke(d,[(x,y+off) for x,y in pts],c,width)
            if bulb:
                x,y=bulb
                r=width*.5+(6 if i<5 else 5.7 if i!=8 else 0)
                oval(d,x,y+off,r*1.12,r,c)
    canal(BACK,17,dim=.29+.39*light,bulb=(133,304))
    canal(ARCH,19,dim=.10+.5*light,bulb=(94,224))
    canal(COMMON,18,dim=.10+.41*light)
    spiral=[]
    for a in np.linspace(-.47,14.5,160):
        r=40-2.52*a
        spiral.append((61+r*math.cos(a),303+r*math.sin(a)))
    canal(spiral[::6],17,dim=.35+.3*light)
    for p in [[(-6,234),(46,250),(96,265)],[(-6,236),(42,264),(67,290)],[(-6,239),(38,244),(85,236)]]:
        for w,c in [(10,'572f1b'),(8,'a66f43'),(5,'cba461'),(2,'efd291')]:curve(d,p,c,w)
    for x,y,w,h,c in [(109,265,31,32,'482617'),(109,265,29,30,'d1a466'),(109,265,27,28,'f2d092'),
                      (109,265,24,26,'756044'),(107,266,22,24,'899066'),(110,261,19,14,'b36547'),
                      (110,261,16,11,'f3b174'),(109,260,13,8,'f2d599'),(102,282,9,8,'c77453'),
                      (102,281,7,6,'edd19a')]:oval(d,x,y,w,h,mix(hx(c),hx('714330'),light*.45))
    canal(LATERAL,19,light,dim=.06*(1-light),bulb=AMP)
    if light>0:
        x,y=AMP
        stroke(d,[(x,y-8),(x,y+7)],'f78522',3)
        stroke(d,[(x-1,y-8),(x-1,y+7)],'fff89b')

def head(t,v):
    im=grid_world(v.z,v.c)
    skull(im,v,True)
    d=ImageDraw.Draw(im)
    if t<5.47:
        x=173-u(t,4.8,5.5)*87
        for j in (0,27):
            stroke(d,[(x+j+13,184),(x+j,198),(x+j+13,212)],'3c1e15',12)
            stroke(d,[(x+j+13,184),(x+j,198),(x+j+13,212)],YEL,7)
    if 5.27<t<6.9:
        for p in ((120,130),EAR):
            x,y=v.T(p)
            a=u(t,5.27,5.56)*u(t,6.66,5.63)
            if a>0:cross(d,x,y,max(1,round(22*a)),hx('fff49c'))
            if t<6.42 or p==EAR:halo(d,(x,y),18,t,YEL)
    return im

def gross(t):
    returning=t>=36.8
    if returning:k=u(t,37.53,37.13)
    else:k=u(t,6.37,6.99)
    labels=[]
    if k<.73:
        v=Follow(logz(4.5,17,k),EAR,lerp2((202.5,262.5),(135,243),k))
        im=head(t,v)
        v.track('ear',EAR,8)
        if 5.24<=t<6.37:labels.append((5.24,6.37,'inner ear',184,299,v.T(EAR),YEL,None))
    else:
        e=u(t,8.36,9.02) if not returning else u(t,37.13,36.78)
        v=Follow(logz(1,3,e),AMP,lerp2(AMP,(126,235),e))
        base=bed('bone').copy()
        vessel(base,t,15)
        vessel(base,t,249,1)
        light=1 if returning else u(t,7.57,8.03)
        labyrinth(base,light)
        im=v.sample(base)
        v.track('ampulla',AMP,12)
        if 6.99<=t<8.38:
            labels.append((6.99,8.38,'loops',121,111,v.T(ARCH[3]),MINT,'(semicircular canals)'))
        if light>.45:halo(ImageDraw.Draw(im),v.T(AMP),18*v.z,t,YEL)
    return im,labels,v

# Micrograph. The same cap and bundle recur in all three moments.
ROOT=(132,260)
NERVE=smooth_path([(134,358),(131,373),(137,395),(124,416),(107,435),(104,456),
                   (124,489),(111,527),(84,563),(81,628)],14)
def cap_y(x):return 436+15*math.sin(x*.025)+6*math.cos(x*.055)
def cells_and_fibres(im):
    d=ImageDraw.Draw(im)
    rng=random.Random(414)
    for i in range(38):
        x=rng.uniform(-8,283)
        path=[(x+7*math.sin(y/21+x)+11*math.sin(y/67+x*.13),y) for y in range(306,630,11)]
        for w,c in [(4,'63201e'),(2,'b34d32'),(1,'ce7742')]:stroke(d,path,c,w)
        for j in range(3):
            x,y=path[rng.randrange(1,22)]
            stroke(d,[(x,y),(x+8,y-8),(x+8,y-17)],'ad5b3d',1)
    # Local capillary, lining inside the smooth external wall.
    for w,c in [(29,'4e151a'),(26,'a2433e'),(22,'cb6c4e'),(18,'64201d'),(15,'501516')]:
        stroke(d,[(x,cap_y(x)) for x in range(-12,290,2)],c,w)
    for i in range(-6,280,20):
        for s in (-1,1):
            x=i+(s+1)*5
            stroke(d,[(x+j,cap_y(x+j)+s*11) for j in range(-5,6)],'7d2c2a',3)
    # Long basal processes of the supporting cells reach the ridge core.
    for x in range(-36,311,104):
        for off in (-2,12):
            x0=x+off
            for width,c in [(9,'6d252b'),(7,'ad4345'),(5,'c25752')]:
                path=[(x0-width,260),(x0+width,260),(x0+width*.9,347),(x0+width*1.53,366),
                      (x0+8,386),(x0+2,394),(x0-8,391),(x0-width*1.42,368),(x0-width*.78,347)]
                d.polygon(path,hx(c))
            for w,c in [(5,'712534'),(4,'8b3841')]:
                d.polygon([(x0-1,355),(x0+w,361),(x0+w,373),(x0+1,380),(x0-w,374),(x0-w,364)],hx(c))
    def cell(x,bright):
        def c(col):return mix(hx(col),hx('641e23'),0 if bright else .43)
        for r,y,k in [(37,357,'6b211f'),(35,355,'ce6744'),(32,353,'f19a68'),(28,351,'f7b980')]:
            d.polygon([(x-r,260),(x+r,260),(x+r-2,314),(x+r-7,y-18),(x+r-14,y-7),
                       (x+9,y-1),(x-8,y),(x-r+11,y-7),(x-r+4,y-18),(x-r,319)],c(k))
        # A cuticular plate just beneath the bundle and a shaded basal pole.
        for i in range(245):
            xx=x+rng.randrange(-30,30)
            yy=rng.randrange(272,346)
            if abs(xx-x)>28 and yy>322:continue
            d.point((xx,yy),c(rng.choice(['d98151','ffdea5','ed995c','e99560'])))
        stroke(d,[(x-31,269),(x-30,318),(x-24,335)],c('ffda93'),2)
        stroke(d,[(x+31,264),(x+30,299),(x+27,319)],c('cb6843'),3)
        for i in range(4):
            curve(d,[(x-15,286+i*3),(x-5,289+i*3),(x+11,284+i*3),(x+15,281+i*3)],c('df764c'))
        for dx,dy,ang in [(-20,294,-.3),(22,297,.6),(19,326,-.6),(-15,279,.2),(16,279,-.3)]:
            def p(i,j):return (x+dx+i*math.cos(ang)+j*math.sin(ang),dy+j*math.cos(ang)-i*math.sin(ang))
            for w,col in [(7,'ab4e39'),(5,'e47743')]:
                curve(d,[p(0,-6),p(-1,0),p(0,6)],c(col),w)
            stroke(d,[p((-1)**i*1.4,i*1.9-5) for i in range(6)],c('ffb266'))
        for scale,col in [(1.1,'a14a38'),(1,'6a2431'),(.87,'913641'),(.78,'ad4f53')]:
            poly=[(x-5+scale*dx,319+scale*dy) for dx,dy in [(-16,-5),(-9,-13),(0,-15),(12,-11),
                  (18,-4),(17,6),(8,12),(-3,15),(-13,10),(-16,4)]]
            d.polygon(poly,c(col))
        for j in range(62):
            dx,dy=rng.randrange(-13,14),rng.randrange(-10,11)
            if dx*dx+dy*dy>151:continue
            stroke(d,[(x-6+dx,319+dy),(x-5+dx,319+dy)],c(rng.choice(['7d2738','c66b5a','8f3845'])))
        for k in [(-5,4),(1,6),(-2,3),(2,3)]:
            oval(d,x-5+k[0],319+k[1],2,2,c("742131"))
        for w,y,col in [(8,264,'a44830'),(4,263,'e58149'),(2,260,'ffde93')]:
            stroke(d,[(x-32,y),(x+32,y)],c(col),w)
        # Several fine terminals converge on a single visible fibre.
        for dx,dy in [(-21,350),(18,351),(2,356)]:
            for w,col in [(7,'7d3921'),(5,'d78d3c'),(2,'ffdd8c')]:
                curve(d,[(x+dx,dy),(x+dx*.74,362),(x,373)],c(col),w)
            oval(d,x+dx,dy,5,3.7,c('ab6126'))
            oval(d,x+dx,dy-.5,4,2.7,c('ffdd8c'))
            stroke(d,[(x+dx-2,dy-2),(x+dx+2,dy-2)],c('fff3c4'))
            for j in range(6):
                d.point((x+dx+rng.randint(-3,3),dy-rng.randint(5,8)),c('a05232'))
    for x in (28,132,236):cell(x,x==132)

@lru_cache(None)
def epi():
    im=Image.new('RGB',(270,626))
    im.paste(bed('ridge'))
    im.paste(bed('ridge').crop((0,24,270,170)),(0,480))
    cells_and_fibres(im)
    return im

def cadence(t):
    # Emission times change, speed along the nerve never changes.
    out=[]
    s=7.5
    while s<t+.05:
        b=deflect(s)
        out.append(s)
        s+=.54+.33*min(0,b)+.5*max(0,b)
    return out

def terminal(im,t,v):
    d=ImageDraw.Draw(im)
    for j in range(14):
        x=(j*23+t*27)%320-25
        y=cap_y(x)
        for w,h,col in [(8,6,'791c21'),(6,5,'c1342f'),(4,3,'e44836'),(3,2,'9a1b22')]:
            oval(d,*v.T((x,y)),w*v.z,h*v.z,col)
        stroke(d,v.P([(x-3,y-3),(x+1,y-4)]),'f87a54',v.z)
    for width,c in [(15,'63261b'),(12,'ad582b'),(9,'e59944'),(5,'eec078'),(2,'fbe4a0')]:
        stroke(d,v.P(NERVE.pts),c,width*v.z)
    for s in cadence(t):
        travel=(t-s)*156
        if 0<=travel<NERVE.L:
            for w,r,c in [(15,9,'a95b26'),(12,8,'ffd448'),(8,6,'fff6b7'),(4,4,'ffffff')]:
                pts=[v.T(NERVE.at(travel+i)) for i in range(-r,r+1,3)]
                stroke(d,pts,c,w*v.z)
            x,y=v.T(NERVE.at(travel))
            cross(d,x,y,max(1,round(10*v.z)),hx('ffffde'))

TOP=np.minimum(.32+.68*sstep(66,152,YY),1-.26*sstep(396,473,YY))
from avatar_spinning_v2 import exterior

def body(t):
    return exterior(t,Follow,organ_plate,skull,halo,throb_at)

def view(t):
    if 28.8<=t<CUT_IN:
        # Hold the planted stance long enough to see both heels touch down.
        return body(min(29.49,28.85+(t-28.8)*1.45)),[],None
    if CUT_IN<=t<CUT_OUT:return reaction(t),[],None
    if t<4.8 or t>=37.53:return body(t),[],None
    if t<8.8 or t>=36.8:return gross(t)
    return section(t)

def overlap(a,b):
    return a[0]<b[2] and a[2]>b[0] and a[1]<b[3] and a[3]>b[1]

def frame(t,audit=None):
    im,labels,v=view(t)
    a=hud_alpha(t)
    if v is not None:
        if 7.04<t<8.45 or 18.4<t<20.78:
            fg_particles(im,t,hx('ffdf96'),xs=(0,10),ys=(326,476))
        im=Image.fromarray((np.asarray(im)*TOP[...,None]).astype(np.uint8))
        widgets=im.copy()
        draw_mini(widgets,t)
        draw_cameo(widgets,t)
        im=Image.blend(im,widgets,a*u(t,37.54,37.08))
    big=im.resize((W,H),Image.Resampling.NEAREST)
    boxes=[]
    for start,end,caption,x,y,target,col,science in labels:
        opacity=min(u(t,start,start+.09),u(t,end,end-.09))
        if opacity<=0:continue
        layer=big if opacity>=1 else big.copy()
        d=ImageDraw.Draw(layer)
        d.fontmode='1'
        lines=[[(caption,48,col)]]
        if science:lines.append([(science,40,mix(col,P['white'],.52))])
        box=lab(d,lines,x*SC,y*SC,target,col)
        boxes.append((caption,tuple(n/SC for n in box)))
        if opacity<1:big=Image.blend(big,layer,opacity)
    if audit is not None and v is not None:
        occupied=[('cameo',(196,78,270,153)),('mini',(4,86,32,130)),('text',(0,0,270,76)),
                  ('UI',(237.5,225,270,400)),('bottom',(0,405,270,480))]
        for name,box in boxes+v.checks:
            if min(box)<0 or box[2]>270 or box[3]>480:
                audit.append((t,name,'offscreen',box))
            for label,obstacle in occupied+boxes:
                if label!=name and overlap(box,obstacle):audit.append((t,name,label,box))
    if a>0:
        lay=big if a>=1 else big.copy()
        d=ImageDraw.Draw(lay)
        d.fontmode='1'
        draw_hud(d,t)
        if t<37.53:
            m=u(t,37.53,37.08)
            l=lay if m>=1 else lay.copy()
            dm=ImageDraw.Draw(l)
            dm.fontmode='1'
            draw_meter(dm,t)
            if m<1:lay=Image.blend(lay,l,m)
        if a<1:big=Image.blend(big,lay,a)
        else:big=lay
    d=ImageDraw.Draw(big)
    d.fontmode='1'
    draw_captions(d,t)
    return big


# A single matched longitudinal section. The guide at x=132 and the same
# eight roots stay pinned through the entire START / STEADY / STOP comparison.
ROOF=96
BASE=260
def section_cam(t):
    a=u(t,16.88,18.58)*u(t,21.59,20.80)
    return Follow(logz(1,1.44,a),ROOT,(132+3*a,lerp(287,240-93*1.44,a)))

def cup(y,b):
    h=np.clip((BASE-y)/(BASE-ROOF),0,1)
    arch=np.sin(np.pi*h)*(1-.80*sstep(.69,1,h))
    return 132+47*b*arch,41+13*arch

LENGTHS=(118,102,94,85,75,66,56,46)
ROOTS=(107,115,122,129,136,143,150,157)
RADII=(1.70,2.86,2.73,2.84,2.75,2.63,2.50,2.41)

def bundle_paths(b):
    # Integrate the tangent along each shaft so the little flexible
    # insertion and the straight portion above it preserve total length.
    # A common angle and flex profile keep the linked shafts in register.
    d=np.arange(max(LENGTHS))+.5
    theta=math.asin(.497*b)*(1-np.exp(-(d/4.75)**1.30))
    dx=np.r_[0,np.cumsum(np.sin(theta))]
    dy=np.r_[0,np.cumsum(np.cos(theta))]
    return [np.column_stack((x+dx[:h+1],BASE-dy[:h+1])) for x,h in zip(ROOTS,LENGTHS)]

def bundle(b):
    return [(tuple(path[0]),tuple(path[-1])) for path in bundle_paths(b)]

def draw_bundle(im,v,b):
    paths=bundle_paths(b)
    # Rasterize the thin root tapers and soft shoulders in a local
    # sub-pixel tile. Resolve to the studio's native pixel grid before
    # the common nearest-neighbour scale, preserving the stepped edges.
    ss=3
    x0,y0,x1,y1=(0,0,LW,min(LH,max(1,round(v.T((132,270))[1]))))
    tile=Image.new("RGBA",((x1-x0)*ss,(y1-y0)*ss))
    d=ImageDraw.Draw(tile)
    def pixel(x,y):
        return tuple(round((q+.5)*ss) for q in v.T((x,y)))
    def tint(c,a,z):
        return mix(hx(c),hx(a if b<0 else z),abs(b)**.78)
    edge=tint("614127","683b20","703229")
    shade=tint("c9ad79","dc8d3e","c5634b")
    mid=tint("f3dfb8","f6bf5d","f68a71")
    soft=tint("faeccd","ffda82","ffb298")
    link=tint("ceb482","e3ac5f","de9374")
    for i,(path,r) in enumerate(zip(paths,RADII)):
        n=len(path)-1
        if i>1:
            d.line([pixel(*path[n-2]),pixel(*paths[i-1][n+4])],fill=link,width=round(ss*v.z))
        grad=np.gradient(path,axis=0)
        normal=np.column_stack((-grad[:,1],grad[:,0]))
        # The narrow stem widens over the first few pixels, then holds
        # nearly constant. A rounded asymmetric bevel closes the tip.
        dist=np.arange(n+1)
        radius=r*(.30+.70*sstep(0,11,dist))
        radius*=1-.09*sstep(n-13,n-3,dist)+.022*np.sin(.23*dist+i)
        radius[-3:]*=(.95,.76,.32)
        def surface(start,stop,lo,hi,color):
            index=np.arange(start,stop+1)
            section=path[index]
            side=normal[index]*radius[index,None]
            pts=np.concatenate((section+side*lo,(section+side*hi)[::-1]))
            d.polygon([pixel(*p) for p in pts],fill=color)
        surface(0,n,-1.17,1.17,edge)
        surface(1,n-1,-.91,.90,shade)
        surface(4,n-1,-.88,.51,mid)
        surface(6,n-3,-.75,-.25,mix(mid,soft,.52))
        surface(n-5,n-2,-.67,.5,soft)
        # Blunt striations are locked to each shaft. No hard glints,
        # tip balls, or independent oscillating strands.
        for j in range(9+i%3,n-6,6):
            off=.28*math.sin(j*.72+i)
            color=mix(mid,shade if (i+j)%4 else soft,.29)
            surface(j,j+2,off-.33,off+.35,color)
        x,y=pixel(*path[0])
        r0=v.z*ss
        d.line([(x-round(r0),y),(x,y+round(3*r0)),(x+round(r0),y)],
               fill=hx("8a4730"),width=max(1,round(r0)))
    tile=tile.resize((x1-x0,y1-y0),Image.Resampling.BOX)
    im.paste(tile,(x0,y0),tile)
    d=ImageDraw.Draw(im)
    for width,c in [(8,'512316'),(4,'fff7c5')]:
        stroke(d,v.P([(124,267),(132,274),(140,267)]),c,width*v.z)
    return [(tuple(path[0]),tuple(path[-1])) for path in paths]

def dome(x):
    return ROOF+46*sstep(46,132,np.abs(x-132))

def crista(x):
    return BASE+78*sstep(42,119,np.abs(x-132))

@lru_cache(None)
def chamber():
    # Roof, membranous layer, perilymphatic space and supporting strands.
    # The floor artwork, including dim secondary tissue, stays behind the gel.
    img=bed("bone").copy()
    a=np.asarray(img).astype(float)*.78
    roof=dome(XX)
    floor=crista(XX)
    depth=YY-roof
    a[depth>=-48]=hx('c39366')
    a[depth>=-44]=hx('605c42')
    a[depth>=-42]=hx('777454')
    a[depth>=-22]=hx('70684b')
    a[depth>=-12]=hx('733a2c')
    a[depth>=-10]=hx('b9614b')
    a[depth>=-7]=hx('ec9970')
    a[depth>=-5]=hx('d37f5c')
    a[depth>=-2]=hx('854538')
    a[depth>=0]=hx('fffbd3')
    # Muted green liquid. Long submerged highlights, with no individual dots.
    ifill=depth>3
    bands=12+3.7*np.cos(.038*YY+.54*np.sin(.03*XX))+4*np.sin(.032*XX+.014*YY)
    bands+=5*sstep(0,31,np.minimum(depth,floor-YY))
    bands=np.floor(bands/3+BAY)*3
    for i,(base,coef) in enumerate([(121,1.33),(146,1.36),(111,1.16)]):
        a[...,i][ifill]=(base+coef*bands)[ifill]
    ep=np.asarray(epi().crop((0,0,LW,LH))).astype(float)
    fade=.41+.3*sstep(79,32,np.abs(XX-132))
    a[YY>=floor]=(ep*fade[...,None])[YY>=floor]
    a[(YY>=floor)&(YY<floor+6)&(np.abs(XX-132)>39)]=hx("ab5143")
    a[(YY>=floor)&(YY<floor+2)&(np.abs(XX-132)>39)]=hx("ffd189")
    img=Image.fromarray(np.uint8(a))
    d=ImageDraw.Draw(img)
    for i,x in enumerate(range(-5,280,18)):
        h=dome(x)
        dx=math.cos(i*11)*6
        stroke(d,[(x,h-11),(x+dx,h-27),(x-4,h-43)],"a29264",1)
        stroke(d,[(x+dx,h-27),(x+9,h-32)],"ab9766",1)
        stroke(d,[(x,h-7),(x+7,dome(x+7)-7)],"f4b58c",2)
    return img

@lru_cache(None)
def streaks():
    rng=random.Random(349)
    rows=[]
    for side in (-1,1):
        for j in range(12):
            y=135+j*13+rng.randrange(-3,4)
            rows.append((side,y,rng.randrange(7,17),rng.randrange(19,41),j%3))
            rows.append((side,y+5,rng.randrange(39,64),rng.randrange(6,19),3))
    return rows

def liquid(im,v,b,t):
    # Offsets are measured from each side's own moving boundary. A growing
    # highlight trails the leading end. No wrapping, drifting dots or arrows.
    wake=abs(deflect(t+.14)-deflect(t-.14))
    wake=min(1,wake*5.2)
    d=ImageDraw.Draw(im)
    for side,y,gap,length,j in streaks():
        center,r=cup(y,b)
        edge=center+side*r
        # A small collective displacement falls off away from the cupula.
        x=edge+side*gap*(1-side*b*.28)
        far=x+side*length*(.7+.32*wake)
        l,h=sorted((x,far))
        if h<0 or l>=270:continue
        if min(y-dome(l),y-dome(h),crista(l)-y,crista(h)-y)<7:continue
        color=mix(hx("c9ddaa" if j!=3 else "a6bf8e"),hx("fffddb"),.8*wake)
        curve(d,v.P([(l,y+1.5),(l+(h-l)*.55,y),(h,y)]),color,v.z*(2 if j<2 else 1))
        if j in (0,2):
            x0=h if deflect(t+.1)>deflect(t-.1) else l
            stroke(d,v.P([(x0,y+4),(lerp(x0,(l+h)*.5,.8),y+4)]),color,v.z)
    # The camera is fixed to the duct. Glancing light moves across the
    # outer lining while both fluid and wall turn together at steady speed.
    if 20.8<t<28.8:
        phase=(t-20.8)*38
        for j in range(-3,3):
            x=j*103+phase
            if -25<x<270:
                stroke(d,v.P([(x+k,dome(x+k)-6) for k in range(0,19,2)]),"ffd598",2*v.z)

def gel(im,v,b):
    # Compute the seal directly in the chamber frame and sample the same
    # material coordinates through the one push into the sensory cell.
    center,r=cup(v.WY,b)
    q=(v.WX-center)/r
    mask=(abs(q)<=1)&(v.WY>=ROOF)&(v.WY<=BASE)
    if not mask.any():return im
    a=np.array(im)
    # A translucent honey background. Slow broad highlights and fine
    # striations share the bow, leaving the stepped bundle in high contrast.
    u=q[mask]
    y=v.WY[mask]
    strand=np.sin(31*u+.27*np.sin(.082*y))
    val=.52-.13*u+.12*np.cos(6*u)+.055*strand+.025*np.sin(77*u+.14*y)
    val+=.09*np.cos(.032*y)
    val=np.floor(val*12+BAY[mask])/12
    base=np.array([107,56,23])
    hi=np.array([210,146,51])
    fill=np.asarray(base+(hi-base)*val[:,None],dtype=np.uint8)
    outer=abs(u)
    edge=mix(hx("f8d878"),hx("f1b650" if b<0 else "ec8464"),abs(b))
    fill[outer>.78]=mix(edge,hx("734019"),.42)
    fill[outer>.84]=edge
    fill[outer>.91]=hx("f9dc93")
    fill[outer>.95]=hx("854321")
    fill[(u<-.67)&(u>-.72)]=mix(edge,hx("fff5cc"),.25)
    a[mask]=fill
    out=Image.fromarray(a)
    d=ImageDraw.Draw(out)
    # Constant plumb line between the fixed attachments, behind the rods.
    for y0 in range(ROOF+7,BASE-3,10):
        stroke(d,v.P([(132,y0),(132,y0+4)]),"604529",3*v.z)
        stroke(d,v.P([(132,y0),(132,y0+4)]),"ffe7a6",1.4*v.z)
    for z,col in [(7,"6b3720"),(3,"fff4ab")]:
        stroke(d,v.P([(125,ROOF-6),(132,ROOF),(139,ROOF-6)]),col,z*v.z)
    return out

def section(t):
    v=section_cam(t)
    b=deflect(t)
    im=v.sample(chamber())
    if (v.WY<0).any():
        im.paste(v.sample(bed("bone"),(0,-64)),(0,0),Image.fromarray(v.WY<0))
    # Extend the core below the cached 480px chamber during the nerve push.
    if (v.WY>=480).any():
        ext=v.sample(epi())
        fac=.41+.3*sstep(79,32,np.abs(v.WX-132))
        ext=Image.fromarray(np.uint8(np.asarray(ext)*fac[...,None]))
        im.paste(ext,(0,0),Image.fromarray(v.WY>=479))
    liquid(im,v,b,t)
    im=gel(im,v,b)
    base=im.copy()
    terminal(im,t,v)
    im=Image.blend(base,im,.70+.30*u(t,16.8,18.4)*u(t,21.6,20.8))
    rods=draw_bundle(im,v,b)
    labels=[]
    if 9.19<=t<12.52:
        labels=[(9.19,12.52,'fluid',213,190,v.T((195,191)),MINT,None)]
    if 12.92<=t<16.55:
        x,w=cup(149,b)
        labels=[(12.92,16.55,'jelly wall',195,159,v.T((x+w-1,149)),YEL,None),
                (12.92,16.55,'tiny hairs',190,248,v.T(rods[-1][1]),MINT,None)]
    if 18.6<=t<20.78:
        labels=[(18.6,20.78,'sensor',42,167,v.T((99,315)),YEL,'(hair cell)'),
                (18.6,20.78,'nerve',171,368,v.T(NERVE.at(85)),MINT,'(vestibular nerve)')]
    if 29.59<=t<32.69:
        labels=[(29.59,32.69,'fluid',41,179,v.T((62,177)),MINT,None),
                (29.59,32.69,'tiny hairs',51,246,v.T(lerp2(*rods[0],.38)),YEL,None)]
    if t<=16.88 or t>=21.59:
        for j,(_,tip) in enumerate(rods):v.track('tip %d'%j,tip,3)
        v.track('notch',(132,274),5)
        v.track('roof',(132,ROOF),4)
        seal,width=cup(125,b)
        v.track('upper rim',(seal+width,125),1)
    elif 18.6<=t<20.8:v.track("terminal",NERVE.at(0),5)
    return im,labels,v

