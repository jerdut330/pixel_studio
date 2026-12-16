"""11 Spinning. The longitudinal section always has the utricle on screen left."""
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
     ("tilt",12.8,20.8),("steady",20.8,28.8),("brake",28.8,32.8),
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
    (8.9,12.7,["The **fluid** inside","lags a little behind."]),
    (12.9,16.7,["It bends a **jelly wall**","and tips tiny hairs."]),
    (16.9,20.7,["That **tilt** tells your brain","which way you turn."]),
    (21,24.7,["You spin at a steady pace.","The fluid **catches up**."]),
    (24.9,28.7,["The hairs straighten.","You're **still spinning**!"]),
    (28.9,32.7,["Your feet hit the brakes.","The fluid **keeps going**."]),
    (32.9,36.7,["Your ears signal a turn","the **other way**."]),
    (36.9,40.6,["You're standing still.","The **room** can seem to spin."]),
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



STAGES=[(4.8,20.8,"START",AMBER),(20.8,28.8,"STEADY",MINT),(28.8,40.6,"STOP",hx("ffc797"))]
BEATS=[a for a,*_ in STAGES]
def hud_alpha(t):return u(t,4.8,5.2)*u(t,40.53,39.91) if not 28.8<=t<29.5 else 0.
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
    # Magnified start and stop. At the stop we cut back to the fixed roots
    # an instant before the displacement to see the same event there.
    return val(t,(9.4,0),(11,-.44),(12.7,-.56),(14.72,-1),(22.9,-1),
                 (23.5,-.93),(24.9,-.6),(26.6,0),(30.52,0),(31.79,.58)) if t<31.8 else val(
                 t,(32.8,0),(33.64,1),(35.7,1),(37.1,0))

def draw_meter(d,t):
    b=deflect(t)
    f=font(48)
    d.text((50,94-f.getbbox("B")[1]),"BEND",font=f,fill=hx("fff0ac"),stroke_width=4,stroke_fill=P['ink'])
    d.rectangle((50,134,470,170),fill=P['ink'],outline=hx("c3ada1"),width=3)
    mid=260
    if b and (t<28.8 or t>=32.8):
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
        (32.8,'surprised'),(34.03,'gasp'),(35.8,'puzzled')]
def draw_cameo(im,t):
    expr = next(e for ts,e in reversed(CAMEOS) if ts<=t)
    if AV.idle_blink(t,3.7,.10,.28) and expr in ('neutral','curious','puzzled'): expr='blink'

    a = AV.avatar_sprite("A",expr,t=round(t*6)/6 if expr in ("strain","gasp") else 0)
    x0,y0,x1,y1 = CAMEO_BOX
    bob = round(u(t,12.5,14.8)*u(t,16.75,16.45)*3 + u(t,34.7,34.85)*u(t,35.1,34.9)*2)
    c = Image.new('RGB',(68,66),hx('201b20'))
    sl = np.s_[91+bob:157+bob,102:170]
    c.paste(Image.fromarray(a.rgb[sl]),(0,0),Image.fromarray(a.body[sl]))

    ImageDraw.Draw(c).rounded_rectangle((0,0,67,65),7,outline=hx('ce9f76'))
    mask = Image.new("L",c.size)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,67,65),7,255)
    im.paste(c,(x0,y0),mask)


    if 20.8<=t<28.8 or 29.5<=t<29.9:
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

@lru_cache(None)
def room():
    # Offscreen space continues on both sides for the subjective pan.
    im=Image.new('RGB',(780,480),P['bg'])
    d=ImageDraw.Draw(im)
    def rect(l,y,r,b,c):d.rectangle((l+250,y,r+250,b),hx(c))
    for x in range(-250,530,10): rect(x,0,x,479,"161c27")
    for y in range(0,480,10):rect(-250,y,529,y,"161c27")
    for x in range(-250,530,40):
        rect(x,278,x+39,379,'141d28')
        rect(x+3,282,x+36,365,'222f3a')
        rect(x+4,284,x+35,364,'0c141e')
        rect(x+6,286,x+35,364,'17202b')
    for y,h,c in [(274,4,'28353e'),(279,2,'080f18'),(368,8,'303640'),(373,3,'212530'),
                  (377,103,'121721'),(377,3,'080c11'),(398,2,'938977'),(400,1,'31343c'),
                  (434,2,'242b35'),(478,1,'242b35')]:rect(-250,y,529,y+h-1,c)
    for x in range(-250,530,54): stroke(d,[(250+x,380),(250+x+(x-135)*.8,480)],"252936")
    for l,y,r,b,c in [(2,137,94,377,'080c11'),(5,135,88,376,'20191a'),(6,137,87,376,'966242'),
                      (7,138,86,140,'deb275'),(7,142,85,376,'734533'),(9,142,84,376,'a5744c'),
                      (11,144,82,376,'482f24'),(13,146,80,376,'120f16'),(15,148,78,374,'543025'),
                      (16,149,77,373,'7c4932'),(17,150,76,371,'70402e')]:rect(l,y,r,b,c)
    for a,b in [(157,250),(272,361)]:
        for i,c in enumerate(['996042','47251f','392120','633727','9c603e','825036']):
            rect(22+i,a+i,70-i,b-i,c)
        rect(29,a+6,61,a+6,'b9794b')
        rect(28,a+8,28,b-7,'a46646')
        rect(31,a+8,31,b-7,'875236')
        rect(53,a+17,53,b-14,'794830')
    for y in (172,321):
        rect(12,y,16,y+11,'19181a')
        rect(13,y,14,y+9,'a37845')
    rect(67,253,75,271,'36211c')
    rect(68,254,74,269,'b97e31')
    rect(70,264,72,267,'231519')
    for x,y,r,c in [(71,260,6,'47241b'),(71,259,5,'e69832'),(70,258,4,'ffce51'),(69,257,2,'fff3ae')]:
        oval(d,250+x,y,r,r,c)
    # Diagonal patch folded across the corner of the jamb.
    for dy,col in [(2,'56321f'),(0,'ffcb35')]:
        d.polygon([(250+x,y+dy) for x,y in [(66,141),(74,133),(90,149),(83,157)]],hx(col))
    stroke(d,[(318,140),(324,134),(338,148)],'fff189',2)
    stroke(d,[(331,155),(337,148)],'efa417',2)
    return im.transform(im.size,Image.Transform.AFFINE,(1.35,0,-87.5,0,1,0),Image.Resampling.NEAREST)

def wall_sweep(t):
    first=t<4
    k=u(t,1.24,2.53) if first else u(t,41.26,42.43)
    x=lerp(213,56,k) if first else lerp(211,-238,k)
    v=Follow(2.08,(58,202),(x,238+8*k))
    return v.sample(room(),(-250,0))

def hand_pose(t):
    lift=u(t,40.6,41.45)*.44 if t<42.6 else val(t,(42.6,.44),(43.13,1),
                                                 (43.53,.95),(44.06,1),(45.18,0))
    if not lift: return None
    a=lerp(.07,2.32,lift)
    ex,ey=round(64+6*math.sin(a)+2*lift),256
    return (("L",ex,ey,max(10,round(ex-68*math.sin(a))),round(ey+68*math.cos(a)),1),)

def palm(im,lay,arms):
    # The sprite supplies shoulder, sleeve and cuff. Extend the wrist to the
    # open hand, rolling the fingers level for the little 'after you' bow.
    _,ex,ey,x,y,_=arms[0]
    d=ImageDraw.Draw(im)
    ax,ay=lay.T((x,y))
    a=math.atan2(y-ey,x-ex)
    roll=u(y,293,237)
    ca,sa=math.cos(a),math.sin(a)
    A=a+(math.pi*(-1 if a<0 else 1)-a)*roll
    co,si=math.cos(A),math.sin(A)
    stroke(d,[lay.T((x-10*ca,y-10*sa)),(ax,ay)],'713b2b',7)
    stroke(d,[lay.T((x-9*ca,y-9*sa)),(ax,ay)],'edac81',5)
    def P(x,y):return (round(ax+x*co-y*si),round(ay+x*si+y*co))
    poly=[(-5,-2),(-1,-4),(5,-4),(10,-2),(13,0),(13,2),(11,3),
          (4,2),(5,5),(4,6),(2,6),(-2,3),(-5,2)]
    d.polygon([P(*p) for p in poly],hx('f5bb94'),hx('542932'))
    stroke(d,[P(-3,-2),P(4,-3),P(9,-1)],'c3755a')
    stroke(d,[P(1,2),P(8,1),P(11,1)],'ffdfb6')
    stroke(d,[P(0,2),P(3,5)],'ffdfb6')

def last_turn(im,k):
    d=ImageDraw.Draw(im)
    for j,(rx,ry,cy) in enumerate([(87,19,221),(71,13,340),(88,15,176)]):
        a=math.pi*(-2*k+.4-j*.49)
        for i in range(6):
            pts=[(177+rx*math.cos(a-n*.04),cy+ry*math.sin(a-n*.04)) for n in range(-5*i-5,-5*i+1)]
            stroke(d,pts,mix(hx('356466'),hx("fff2bb") if j==0 else MINT,1-i/6),max(1,3-i*.42))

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

def body(t):
    if 1.3<=t<2.4 or 41.3<=t<42.6:return wall_sweep(t)
    k=t-28.68 if 28.8<=t<29.5 else t
    rise=val(k,(.14,0),(.45,10),(.7,0))
    arms=hand_pose(t)
    expr=next(e for a,e in reversed([(0,'neutral'),(.29,'wince'),(.65,'puzzled'),(1,'surprised'),
             (2.4,'glance_worry'),(28.8,'wince'),(29.4,'surprised'),(37.1,'puzzled'),
             (39.2,'glance_worry'),(40.26,'blink'),(40.42,'glance'),(42.6,'surprised'),
             (42.88,'relieved'),(43.46,'smile'),(44.67,'blink'),(44.82,'neutral')]) if a<=t)
    dive=u(t,4,4.74) if t<10 else (u(t,37.98,37.5) if t>37 else 0)
    z=logz(.7,4.5,dive)
    v=Follow(z,EAR,lerp2((187.5,133-rise),(202.5,262.5),dive))
    cx,cy=v.T((135,240))
    im=room().crop((250,0,520,480))
    if dive>0:
        im=Follow(z/.7,(187.5,133),v.T(EAR)).sample(room(),(-250,0))
    d=ImageDraw.Draw(im)
    if not dive:
        for x in (156,198):oval(d,x,398,20-rise*.4,3,'080c10')
    lay=AV.draw_avatar(im,cx,cy,z,expr=expr,arms=arms)
    if arms:palm(im,lay,arms)
    if .15<=k<.7:last_turn(im,(k-.15)/.55)
    if .7<=k<.99:
        for side in (-1,1):
            for j in range(3):
                q=(k-.7)/.29
                x=177+side*(44+8*q)
                y=397-j*(4+4*q)
                stroke(d,[(x,y),(x+side*(1-q)*9,y-j*2)],YEL,2)
    if 1<=k<1.3 or 2.4<=t<2.7 or 39.2<t<39.6:
        for j in range(3):stroke(d,[(153,117+j*7),(144,113+j*10)],YEL,2)
    scan=val(t,(2.8,85),(3.19,162),(4,373),(37.94,373),(38.74,162),(39.15,85))
    if scan<=85 or 28.8<=t<29.5: return im
    layx=_warm(AV.avatar_layers(cx,cy,z,expr,xray=1,xray_head=1))
    ghost=im.copy()
    ghost.paste(layx.back,(0,0),layx.back)
    win=layx.window&(v.WY>=157)&(v.WY<336)
    exposed=scan-v.WY
    a=np.array(ghost)
    for stage,mask in [(1,win&(exposed<=32)),(2,win&(exposed>32))]:
        if (mask&(exposed>0)).any():
            plate=v.sample(organ_plate(stage))
            if stage==2 and throb_at(t)>0:
                B2.heart2(plate,v.T,v.z,0.,1+.16*throb_at(t))
            a[mask]=np.asarray(plate)[mask]
    ghost=Image.fromarray(a)
    ghost.paste(layx.front,(0,0),layx.front)
    skull(ghost,v,scan>161)
    im.paste(ghost,(0,0),Image.fromarray((exposed>BAY*4)&(v.WY<337)&layx.body))
    if scan<345:
        for w,c in [(5,'755025'),(3,'eda543'),(1,'fff5a4')]:stroke(d,v.P([(49,scan),(221,scan)]),c,w)
    if 3.34<t<4.66 or 37.56<t<38.25:halo(d,v.T(EAR),6+z*3,t,YEL)
    if T_FLASH<=t<4.52:im=Image.blend(im,Image.new('RGB',im.size,'white'),u(t,4.52,4.24))
    return im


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

# Longitudinal section of the left lateral canal. x=132 is the seal.
def roof(x):
    return 158+43*np.clip((np.maximum(abs(x-132)-29,0)/63)**1.67,0,1)-13*np.clip((62-x)/75,0,1)
def floor(x):
    return 342-52*np.clip((np.maximum(abs(x-137)-20,0)/55)**1.7,0,1)+28*np.clip((76-x)/60,0,1)
def saddle(x):
    return np.minimum(floor(x),282+65*(np.maximum(abs(x-132)-20,0)/32)**1.92)
def bow(y,b):return 132+18*b*np.sin(np.clip((282-y)/124,0,1)*np.pi)
def gel_width(y):return 20+4*np.sin(np.clip((282-y)/124,0,1)*np.pi)
def duct_cam(t):
    z,c=cam_keys([(8.8,1.14,132,234),(9.43,1.55,177,225),(10.84,1.55,177,225),
                  (11.54,2.53,194,218),(11.83,2.53,194,218),(12.79,1.03,132,235),
                  (14.72,1.03,132,235),(15.66,2.52,132,274),
                  (21.48,2.52,132,274),(22.46,1.03,132,235),(24.93,1.03,132,235),
                  (25.63,2.52,132,274),(29.5,4.1,205,213),(31.8,4.1,205,213),
                  (32.8,1.16,132,235),(33.4,1.16,132,235),(33.9,2.52,132,274),
                  (35.95,2.52,132,274),(36.36,1.03,132,235),(36.8,.94,132,235)],t)
    motion=val(t,(9.4,0),(10.95,17),(21.55,-17),(23.4,15),(24.98,30))
    lock=1-u(t,9.4,9.48)*u(t,11.51,10.95)-u(t,21.46,22.46)*u(t,25.5,24.63)
    return Follow(z,c,motion=(motion,0),lock=lock)

def close_liquid(x,b):
    return (x+14*b,float(roof(x))+14)

MARK=205
def section(t):
    v=duct_cam(t)
    b=deflect(t)
    im=v.sample(bed('bone'),(-45,-45),.74)
    d=ImageDraw.Draw(im)
    X,Y=v.WX,v.WY
    top,bot=roof(X),floor(X)
    a=np.asarray(im).copy()
    dist=np.minimum(Y-top,bot-Y)
    per=np.minimum(Y-top+51+6*np.cos(X/28),bot+41-Y)
    paint(a,per>=0,ramp('644328','83704b','77734f','858360','9a986f'),.45+.15*np.sin(X/30)+.18*np.cos(Y/11))
    a[(per>=-4)&(per<0)]=hx("b58860")
    a[(per>=-1)&(per<0)]=hx("eed398")
    im=Image.fromarray(a)
    d=ImageDraw.Draw(im)
    for x in range(-12,319,19):
        dx=6*math.sin(x)
        for y,s in ((float(roof(x)),-1),(float(floor(x)),1)):
            stroke(d,v.P([(x,y+6*s),(x-dx,y+21*s),(x+dx/2,y+(41 if s>0 else 48)*s)]),'b9a576',v.z)
            stroke(d,v.P([(x-dx,y+21*s),(x-9,y+30*s)]),'ae9461',v.z)
    a=np.array(im)
    a[dist>=-8]=hx("733b32")
    a[dist>=-6]=hx("ba6957")
    a[dist>=-4]=hx("e89270")
    a[dist>=-2]=hx("f0cc90")
    paint(a,dist>=0,ramp('7d693f','97af81','aac38e','bacf9d','c2dba7'),
          .66-.23*np.sin((X-128)/44)**2+.09*np.cos((Y-182)/29))
    a[(dist>=0)&(dist<2)]=hx('fffed2')
    # Sensory ridge and the little bouquet of afferent fibers.
    ridge=Y>=saddle(X)
    m=ridge&(np.abs(X-132)<46-18*sstep(340,410,Y))&(Y<bot+77)
    paint(a,m,ramp('622d22','914039','b95341','d66b50','eb8860'),.45+.19*np.sin(X*.44+Y*.05))
    # Irregular granular connective strands within the ridge.
    f=(np.sin(X*.74+np.cos(Y*.09))+.35*np.sin(X*3.77+Y*.06))
    a[m&(f>.91)]=hx('a04636')
    a[m&(f<-.97)]=hx('e07955')
    im=Image.fromarray(a)
    d=ImageDraw.Draw(im)
    for i in range(-5,6):
        x=132+i*6
        y=float(saddle(x))
        for w,c in [(5,'713126'),(3.3,'eda062'),(1,'ffdc95')]:
            curve(d,v.P([(x,y+10),(x+i,y+23),(x*.5+66,348),(x*.47+65,396),(x*.35+60,558)]),c,w*v.z)
        for w,h,c in [(3.4,9,'77382b'),(2.5,8,'f3a872'),(1.5,2,'8b4142')]:
            oval(d,*v.T((x,y+(11 if h==2 else 8))),w*v.z,h*v.z,c)
    # Draw flecks on a separate plane. Reject anything on the wrong side of
    # the intact moving rim or a wall. The bright mark is the tracking pair.
    flecks=im.copy()
    f=ImageDraw.Draw(flecks)
    rng=random.Random(96)
    for i in range(220):
        x,y=rng.uniform(-20,300),rng.uniform(162,330)
        if abs(x-132)<48 or (abs(y-215)<13 and abs(x-MARK)<25):continue
        off=14*b
        stroke(f,v.P([(x+off,y),(x+off+4,y-.7)]),'e2efad',v.z)
    seal=bow(Y,b)
    width=gel_width(Y)
    clip=(dist>2)&(Y<saddle(X))&(abs(X-seal)>width+2)
    im.paste(flecks,(0,0),Image.fromarray(clip))
    marker=(MARK,float(roof(MARK)))
    fleck=close_liquid(MARK,b)
    if t<12.76 or 21.44<t<25.62 or 29.5<=t<31.8:
        x,y=v.T(marker)
        k=v.z
        stroke(d,[(x,y-9*k),(x,y+2*k)],'523818',4*k)
        stroke(d,[(x,y-9*k),(x,y+2*k)],'ffeb75',2*k)
        for j in (4,8,12,16,20):
            stroke(d,[(x,y+j*k),(x,y+(j+1)*k)],'797d48',k)
        fx,fy=v.T(fleck)
        stroke(d,[(fx-3*k,fy),(fx+k,fy),(fx+3*k,fy-k)],'6c763e',5*k)
        stroke(d,[(fx-3*k,fy),(fx+k,fy),(fx+3*k,fy-k)],'fffbd9',3*k)
        cross(d,fx,fy,round(k*5),hx('ffffdf'))
        if 9.4<t<12.62 or 22.43<t<24.9 or 29.5<=t<31.8:
            v.track('wall',marker,3)
            v.track('fleck',fleck,4)
    # Cupula. Its roof and foundation stay put while the middle bows.
    a=np.array(im)
    s=(X-seal)/width
    gel=(abs(s)<=1)&(Y>=158)&(Y<=282)
    tone=.62-.23*s+.07*np.sin((X-seal)*1.2+np.sin(Y*.13))
    on=b>0 and t>=32.8
    pal=ramp('864b22','cb6c32','e69132','f5ba47','ffd45e') if not on else ramp('813421','c7513e','de6844','f48454','ffa261')
    paint(a,gel,pal,tone)
    shine=np.sin(.38*(X-seal)+.18*np.sin(.13*Y))
    blend_px(a,gel&(shine>.89),hx('fff1aa'),.28)
    blend_px(a,gel&(s<-.5)&(s>-.7),hx('fff9c6'),.36)
    if t<12.8:blend_px(a,gel,hx("b3ca8f"),.56*u(t,12.62,11.87))
    a[gel&(abs(s)>.89)]=pal[0]
    a[gel&(abs(s)>.79)&(abs(s)<=.89)]=hx('fff8a1' if not on else 'ffdcc1')
    im=Image.fromarray(a)
    d=ImageDraw.Draw(im)
    for i in range(-3,4):
        x=132+i*5.2
        for j in range(4):
            y=282
            h=(14-j*2)*(1-.07*abs(i))
            stroke(d,v.P([(x-1.8+j*1.18,y),(x-1.8+j*1.18+h*.33*b,y-h)]),'662e1c',v.z)
    stroke(d,v.P([(127,284),(132,288),(137,284)]),'56241d',v.z*3)
    stroke(d,v.P([(128,284),(132,287),(136,284)]),'fff6ba',v.z*1.5)
    labels=[]
    if 9.4<=t<10.97:
        labels=[(9.4,10.97,'fluid',191,265,v.T((213,226)),MINT,'(endolymph)'),
                (9.4,10.97,'wide end',81,101,v.T((133,158)),YEL,'(ampulla)')]
    if 12.88<=t<14.77:
        labels=[(12.88,14.77,'jelly wall',49,205,v.T((bow(215,b)-21,215)),YEL,'(cupula)'),
                (12.88,14.77,'tiny hairs',188,241,v.T((144,275)),MINT,'(hair bundle)')]
    if 12.8<=t<15.7 or 32.8<=t<33.81:v.track('crest',(132,282),5)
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

@lru_cache(None)
def gel_field():
    # Fibrous gel in material space. Sampling shears the filaments along
    # with the embedded rods. The stereocilia themselves remain rigid.
    im=Image.new('RGB',(470,380))
    d=ImageDraw.Draw(im)
    rng=random.Random(793)
    for x in range(-10,480,5):
        color=mix(hx('73421d'),hx('df9431'),.21+.38*math.sin(x*.043)**2)
        path=[(x+3.6*math.sin(y*.035+x/33)+1.5*math.sin(y*.095+x*.04),y) for y in range(-4,390,3)]
        stroke(d,path,color,10)
        stroke(d,path,mix(color,hx('faaa3b'),.23),2)
        for j in range(34):
            a=rng.randint(0,len(path)-4)
            stroke(d,path[a:a+rng.randrange(2,5)],mix(color,hx("ffde6f"),rng.uniform(.07,.41)))
    for j in range(430):
        x=rng.randrange(470)
        y=rng.randrange(380)
        stroke(d,[(x,y),(x+6,y-3),(x+12,y-4)],'b67f31')
    return im

def rods(d,v,x,b,live=True,ghost=False):
    # All bundles have the tall, fine kinocilium at the left.
    heights=[118,98,89,80,71,61,52,45]
    rods=[]
    for i,h in enumerate(heights):
        root=x-24+i*48/7,260
        sn=b*.323
        tip=root[0]+h*sn,root[1]-h*math.sqrt(1-sn**2)
        rods.append((root,tip))
    coral=b>0
    for i,(base,tip) in enumerate(rods):
        if ghost:
            if i not in (0,1,7):continue
            stroke(d,v.P([base,tip]),'ffe68d',1)
            continue
        if i>1:
            dx,dy=tip[0]-base[0],tip[1]-base[1]
            stroke(d,v.P([tip,(tip[0]-6.85+dx*.055,tip[1]+dy*.055)]),
                   'ffe892' if live else 'bc7736',v.z)
        a,h=v.T(base),v.T(tip)
        tone='fd6d54' if coral else 'ffbf25'
        high='ffede1' if coral else 'fff786'
        edge='822221' if coral else '70300d'
        width=4.2 if not i else 6.2
        for r,c in [(width,edge),(width-2,tone),(1.4,high)]:
            color=hx(c) if live else mix(hx(c),hx('61351c'),.56)
            dx=-.95*v.z if r==1.4 else 0
            stroke(d,[(a[0]+dx,a[1]),(h[0]+dx,h[1])],color,r*v.z)
            if r>1.4:oval(d,*h,r*.45*v.z,r*.5*v.z,color)
        if live:
            stroke(d,[(a[0],a[1]-v.z),(a[0],a[1]+4*v.z)],'8a3e1b',1.5*v.z)
            if i==0:oval(d,*h,2.7*v.z,3*v.z,hx(high))
    if ghost:
        stroke(d,v.P([tip for _,tip in rods]),'ffe58b',1)
    return rods

def cadence(t):
    # Emission times change, speed along the nerve never changes.
    out=[]
    s=13.5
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

def micro(t):
    z,c=cam_keys([(15.42,1.04,132,242),(16.58,1.16,132,232),(18.38,1.16,132,232),
                  (19.16,1.44,132,353),(20.78,1.44,132,353),(21.58,1.12,132,235),
                  (25.53,1.04,132,239),(26.56,1.14,132,230),(27.49,1.06,132,252),
                  (28.8,1.06,132,252),(31.8,1.41,132,248),(32.64,1.23,132,232),
                  (33.81,1.23,132,232),(34.26,1.16,132,231),(34.86,1.24,132,310),
                  (35.41,1.24,132,310),(35.99,1.04,132,241)],t)
    b=deflect(t)
    v=Follow(z,c)
    im=v.sample(epi())
    gy=260+100
    gx=132+100
    px,py=v.T(ROOT)
    # Inverse camera, then inverse local shear, then sample material.
    top=gel_field().transform((LW,LH),Image.Transform.AFFINE,
        (1/z,.332*b/z,gx-(px+.332*b*py)/z,0,1/z,gy-py/z),Image.Resampling.NEAREST)
    im.paste(top,(0,0),Image.fromarray(v.WY<260))
    terminal(im,t,v)
    d=ImageDraw.Draw(im)
    for x in (28,236):rods(d,v,x,b,False)
    ghost=u(t,32.8,33.05)*u(t,34.8,34.16)
    if ghost>0:
        lay=im.copy()
        rods(ImageDraw.Draw(lay),v,132,-1,ghost=True)
        im=Image.blend(im,lay,ghost*.76)
        d=ImageDraw.Draw(im)
    tips=rods(d,v,132,b)
    for w,col in [(6,'733628'),(3,'fff0b7')]:
        stroke(d,v.P([(126,267),(132,272),(138,267)]),col,w*v.z)
    labels=[]
    if 19.13<=t<20.78:
        labels=[(19.13,20.78,'sensor',42,167,v.T((99,315)),YEL,'(hair cell)'),
                (19.13,20.78,'nerve',171,368,v.T(NERVE.at(85)),MINT,'(vestibular nerve)')]
    if t<18.5 or 21.48<t<28.8 or 31.8<=t<34.27:
        v.track('tip',tips[0][1],3)
        v.track('rest',ROOT,7)
    if 19.13<=t<20.8 or 34.88<t<35.42:v.track('terminal',NERVE.at(0),7)
    return im,labels,v


TOP=np.minimum(.32+.68*sstep(66,152,YY),1-.26*sstep(396,473,YY))
def view(t):
    if t<4.8 or 28.8<=t<29.5 or t>=37.53:return body(t),[],None
    if t<8.8 or t>=36.8:return gross(t)
    if 15.51<=t<21.58 or 25.54<=t<28.8 or 31.8<=t<32.8 or 33.76<=t<35.94:return micro(t)
    return section(t)

def overlap(a,b):
    return a[0]<b[2] and a[2]>b[0] and a[1]<b[3] and a[3]>b[1]

def frame(t,audit=None):
    im,labels,v=view(t)
    a=hud_alpha(t)
    if v is not None:
        if 7.04<t<8.45 or (15.51<t<21.58 or 25.54<=t<28.8 or 33.76<=t<35.94):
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

