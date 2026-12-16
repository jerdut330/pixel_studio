"""12 Raisin fingers. The pad and the crossing vessel each have a locked reference."""
import platform as _platform
def _no_wmi(*a): raise OSError("WMI query skipped")
_platform._wmi_query = _no_wmi      # this machine's WMI service hangs; scipy's import asks it for the CPU arch (process-local)
from lib import *
import avatar as AV
from functools import lru_cache
from kit import (YY, XX, BAY, BAYER4, compose, erode, fade_top, BAYF, lab, grid_world, _masked, View, shade4, dimm, hsh,
                 pl2, LBIG, LSM, fg_particles, vor2, paint, blend_px, Cells, speckle, bands)
TOTAL=46.
from avatar_spinning_v2 import Pen, torso, face
from math import sin,cos,pi,exp
SCN=[("hook",0,4.8),("rewind",4.8,8.8),("soak",8.8,16.8),("signal",16.8,20.8),
     ("squeeze",20.8,28.8),("question",28.8,32.8),("fold",32.8,40.8),
     ("mug",40.8,44.4),("settle",44.4,TOTAL)]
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

H1=["Why do your fingers","turn into **raisins** in water?"]
CAPS=[(0,4,H1),
      (5.2,8.8,["You've been washing for ages.","**One mug** left."]),
      (8.9,12.7,["Your **sponge** soaks up water.","So does your skin's top layer."]),
      (12.9,16.7,["But without nerve signals,","wet fingers can stay **smooth**."]),
      (16.9,20.7,["Follow a **nerve signal**","to a tiny blood vessel."]),
      (20.9,24.7,["It tells the muscle in","the vessel wall to **tighten**."]),
      (24.9,28.7,["The vessel **narrows**.","Less blood gets through."]),
      (28.9,32.7,["How does that make wrinkles?","That's **still debated**."]),
      (32.9,36.7,["One idea? With less blood,","the pad gets **less plump**."]),
      (36.9,40.7,["Your damp skin may bunch up","like a **loose sleeve**."]),
      (40.8,44.4,["Last mug done!","Time to dry your **hands**."]),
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
            a = 1.
            if a < 0.06: return
            sz = cap_size(lines); f = font(sz); top = f.getbbox("A")[1]; ch = f.getbbox("A")[3] - top
            for k, s in enumerate(lines):
                y = CAP_GY + k * (ch + 22) - top
                segs = _segs(s); w = sum(f.getlength(p) for p, _ in segs); x = W / 2 - w / 2
                for p, col in segs:
                    c = mix(P['bg'], col, a) if a < 1 else col
                    D.text((x, y), p, font=f, fill=c, stroke_width=7, stroke_fill=P['ink'])
                    x += f.getlength(p)


STAGES=[(4.8,16.8,"1 SOAK",MINT),(16.8,32.8,"2 SQUEEZE",CORAL),(32.8,40.8,"3 ONE IDEA",YEL)]
BEATS=[a for a,*_ in STAGES]
def hud_alpha(t):return u(t,4.8,5.2)*u(t,40.7,40.3)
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


def radius(t):return 65-22*u(t,23.3,25.1)
def draw_meter(d,t):
    if t<10 or 12.8<=t<15.4:return
    f=font(48)
    d.text((50,94-f.getbbox("B")[1]),"VESSEL WIDTH",font=f,fill=hx("fff0ac"),stroke_width=4,stroke_fill=P['ink'])
    d.rectangle((50,134,470,170),fill=P['ink'],outline=hx("c3ada1"),width=3)
    x=56+round(408*radius(t)/65)
    d.rectangle((56,140,x,164),fill=CORAL)
    d.rectangle((56,140,x,145),fill=hx("ffb993"))
    d.rectangle((x-3,136,x+2,168),fill=P['white'])
MINI_ICON=AV.mini_icon("A",0.,False)
MK=(math.ceil(AV.mini_xy(210,334)[0]),round(AV.mini_xy(210,334)[1]))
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


CAMEOS=[(4.8,"bored"),(8.8,"curious"),(12.8,"puzzled"),(14,"surprised"),(16.8,"glance"),
        (18.5,"curious"),(21.7,"glance_worry"),(23.8,"wince"),(25.2,"surprised"),
        (27.6,"glance"),(28.8,"puzzled"),(30.2,"glance_worry"),(32.8,"curious"),
        (34.6,"glance"),(36.9,"surprised"),(38.5,"relieved")]
def draw_cameo(im,t):
    expr = next(e for ts,e in reversed(CAMEOS) if ts<=t)
    if AV.idle_blink(t,3.7,.10,.28) and expr in ('neutral','curious','puzzled'): expr='blink'

    a = AV.avatar_sprite("A",expr)
    x0,y0,x1,y1 = CAMEO_BOX
    bob = round(u(t,12.5,14.8)*u(t,16.75,16.45)*3 + u(t,34.7,34.85)*u(t,35.1,34.9)*2)
    c = Image.new('RGB',(68,66),hx('201b20'))
    sl = np.s_[91+bob:157+bob,102:170]
    c.paste(Image.fromarray(a.rgb[sl]),(0,0),Image.fromarray(a.body[sl]))
    if 16.8<=t<20.8:
        k=round(7*u(t,16.8,18.5))
        c=c.resize((68+k*2,66+k*2),Image.Resampling.NEAREST).crop((k,k,68+k,66+k))
    if 28.8<=t<32.8:
        dy=round(2*cos((t-28.8)*3))
        p=Pen(c)
        for x in (23,43):
            p.dot('ffe3bd',x,38-bob,4,5)
            p.dot('271d2b',x-1,38+dy-bob,2,3)
            p.dot('fff6dd',x-2,37+dy-bob,.7)
    ImageDraw.Draw(c).rounded_rectangle((0,0,67,65),7,outline=hx('ce9f76'))
    mask = Image.new("L",c.size)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,67,65),7,255)
    im.paste(c,(x0,y0),mask)

# ---- The sink. One rig, two hands, two matching cups. ----
def sample(im,z,c=(135,240),at=(135,240)):
    return im.transform((LW,LH),Image.Transform.AFFINE,
        (1/z,0,c[0]-at[0]/z,0,1/z,c[1]-at[1]/z),Image.Resampling.NEAREST)

def sparkle(p,x,y,r,col='fffaca'):
    if r<1:return
    p.poly(col,(x,y-r),(x+1,y-1),(x+r*.72,y),(x+1,y+1),(x,y+r),(x-1,y+1),(x-r*.72,y),(x-1,y-1))

def bubble(p,x,y,r):
    p.dot('6fb1af',x,y,r)
    p.dot('cee9d9',x,y-1,r-.9)
    if r>=3:
        p.dot('a2d3c7',x+.6,y,r*.66)
        p.line('fffadf',1,(x-r*.64,y),(x-r*.42,y-r*.53),(x,y-r*.61))

@lru_cache(None)
def kitchen():
    im=grid_bg()
    p=Pen(im)
    # Low-lit tiled backsplash and a brass shelf, kept out of the face.
    for y in range(161,322,24):
        for x in range(-42+(y//24%2)*22,270,44):
            p.poly('172933',(x,y),(x+41,y),(x+41,y+21),(x,y+21))
            p.line('203642',1,(x,y+18),(x,y),(x+41,y))
            p.line('1c303c',1,(x+25,y+17),(x+38,y+4))
    p.line('493124',8,(0,156),(63,156))
    p.line('9c6641',2,(0,153),(63,153))
    for x in (9,48):p.line('5b4032',3,(x,160),(x,172))
    p.poly('854639',(15,131),(45,131),(40,152),(21,152))
    p.line('d17b4b',4,(14,132),(46,132))
    for x,y in [(8,113),(25,98),(46,102),(54,121),(31,114),(9,128)]:
        p.line('385747',2,(31,131),(x,y))
        p.poly('326656',(31,129),(x-7,y+6),(x,y),(x+8,y+3))
        p.line('548763',1,(30,129),(x,y))
    # Tap in silhouette with two short highlights.
    for w,c in [(12,'0e1923'),(9,'475565'),(6,'74828b'),(2,'b9c5bf')]:
        curve(p.d,[(6,328),(6,239),(18,227),(28,232),(30,246)],c,w)
    p.line("3a4150",7,(24,246),(36,246))
    p.line("c9d3c7",2,(24,244),(36,244))
    return im

def china(p,stain=1):
    # Origin = centre of body. The bridge is behind the knuckles.
    handle=[(14,-13),(29,-13),(35,-8),(35,5),(30,11),(15,11)]
    for w,c in [(8,'412c2a'),(6,'c99063'),(4,'ffe3af'),(2,'fff9db')]:p.line(c,w,*handle)
    p.poly("d8aa7b",(-18,-16),(17,-16),(16,12),(13,18),(-13,18),(-17,13),edge='482a29')
    p.poly("f8ddb0",(-17,-14),(13,-14),(11,12),(8,15),(-11,15),(-15,12))
    p.poly("fff2cf",(-15,-14),(6,-14),(4,11),(-13,11))
    p.line("fffde8",2,(-13,-9),(-12,5))
    p.line("9e5030",2,(-15,10),(-5,12),(10,12),(15,10))
    for r,h,c in [(18,4,'522d29'),(17.4,3.2,'fff4ca'),(14,2,'ba8058' if stain>.5 else 'd2ac7e')]:
        p.dot(c,0,-16,r,h)
    if stain>0:
        a=-14+round((1-stain)*18)
        p.poly('ae512a',(0,a),(9,a),(7,a+7*stain),(6,a+20*stain),(2,a+21*stain),(2,a+9*stain),(-3,a+6*stain))
        p.line('d77d3c',2,(1,a+2),(4,a+7*stain),(4,a+16*stain))
        p.dot('85432a',-2,6,1.6*stain)

def sponge(p):
    p.poly('d38a20',(-16,-9),(-11,-12),(15,-12),(18,-8),(18,8),(14,11),(-15,11),(-17,8),edge='55341c')
    p.poly('ffca38',(-16,-9),(-12,-11),(15,-11),(16,-8),(15,6),(-16,7))
    p.line('ffec76',3,(-14,-8),(-11,-10),(13,-10))
    p.line('587043',3,(-14,9),(15,9))
    for x,y,r in [(6,-3,1.7),(13,3,1),(-2,3,2),(-7,-5,1.2),(12,-7,1.2),(3,5,1),(8,4,.6)]:
        p.dot('ffe886',x,y+1,r)
        p.dot('d28b22',x,y,r)

def pose(t):
    slide=u(t,41.13,41.68)
    down=u(t,.55,.8)
    lift=u(t,44.45,45.54)
    scrub=sin(4*pi*(t-.13)/.46) if .13<t<.59 else 0
    clear=u(t,.44,.77)*u(t,45.84,45.13)
    right=78+8*scrub-13*clear,292-6*scrub-20*clear+2*sin(t*4)*clear
    mug=133,292+22*down
    if t>=44.4:mug=133,357-65*lift
    left=keyed([(0,193,292),(.55,193,292),(.8,193,314),(.92,204,308),
        (1,204,287),(1.15,193,243),(40.8,193,243),(41.13,164,266),
        (41.68,207,265),(41.96,212,239),(42.9,211,244),
        (43.35,202,270),(44.05,203,344),(44.4,193,357)],t)
    if .8<t<1.17:left=left[0],lerp(314,243,u(t,.84,1.17))
    if t>=44.4:left=193,mug[1]
    return right,left,mug,slide

def loose_cuff(p,t,fullness=1):
    # Local origin on the ribbing seam, y runs toward the elbow.
    # A grazing light travels from the near fold onto its lower neighbour.
    near=u(t,39.89,40.17)*u(t,40.48,40.24)
    far=u(t,40.08,40.42)*u(t,40.75,40.46)
    def lit(base,peak,k):return mix(hx(base),hx(peak),k)
    a=fullness
    p.poly('12343e',(-14,-1),(-16-3*a,3),(-17-3*a,8),(-14-3*a,11),
           (-15-4*a,17),(-14-3*a,23),(-11,24),(11,24),(15+4*a,20),
           (16+4*a,15),(14+2*a,10),(15+3*a,6),(14,-2))
    p.poly('216973',(-13,0),(-15-3*a,4),(-16-3*a,8),(-13-3*a,11),
           (-14-4*a,17),(-13-3*a,22),(-11,25),(12,25),(14+4*a,20),
           (15+4*a,15),(13+2*a,10),(14+3*a,6),(13,0))
    # The lower fold spills out of the shadow of the first and tapers
    # into the forearm. Its light is broadest on the convex left flank.
    p.poly('124754',(-13,21),(-7,14),(6,8),(15,10),(17,16),(14,19),(7,13),(1,18))
    p.poly(lit('30888e','59afa5',far),(-14,23),(-17,17),(-12,12),(1,8),
           (7,6),(14,10),(17,15),(10,12),(4,13),(-4,17),(-10,22))
    p.poly(lit('3fa3a3','b4e3b0',far),(-16,18),(-14,14),(-6,11),(8,8),
           (11,10),(4,11),(-5,15),(-12,20))
    p.poly(lit('52b5af','fff0a8',far),(-15,16),(-10,13),(4,10),(-5,14),(-13,18))
    p.poly('174655',(-17,9),(-8,4),(7,1),(16,4),(8,7),(0,8),(-11,14))
    p.poly(lit('328990','60b9ae',near),(-13,0),(-17,3),(-18,8),(-14,11),
           (-9,9),(-3,5),(7,3),(15,5),(12,0))
    p.poly(lit('44a6a4','b3e9be',near),(-17,7),(-14,3),(-6,1),(6,2),(1,3),
           (-8,6),(-14,10))
    p.poly(lit('57bcb3','fff3ae',near),(-16,6),(-10,3),(0,2),(-8,5),(-15,8))

def sleeve(im,sg,wrist,t):
    # Ribbons taper shoulder to elbow and elbow to cuff in local tangent frames.
    p=Pen(im)
    s=(135+62*sg,215)
    e=(134+84*sg,305)
    def limb(a,b):
        L=math.dist(a,b)
        dx,dy=(b[0]-a[0])/L,(b[1]-a[1])/L
        return Pen(im,lambda x,y:(a[0]+sg*dy*x+dx*y,a[1]-sg*dx*x+dy*y)),L
    a,L=limb(s,e)
    p.dot("102934",*s,20)
    a.poly('237881',(-19,0),(-16,L),(16,L),(20,0),edge='102934')
    p.dot('297d86',*s,19)
    p.poly('297d86',(135+43*sg,194),(135+61*sg,196),(135+55*sg,227),(135+44*sg,212))
    a.poly("194f59",(-18,4),(-9,17),(-8,L-16),(-13,L),(-15,L-2))
    a.poly("3b999e",(0,-16),(12,-13),(18,3),(13,L-37),(9,L-22),(4,L-33),(9,30))
    a.line("59b6b6",2,(-5,-18),(6,-18),(15,-10),(18,7))
    a.line("184856",3,(-12,L-29),(6,L-17),(14,L-22))
    a.line("33848b",3,(-7,L-26),(8,L-13))
    p.dot("102934",*e,18)
    p.dot("256a74",*e,16)
    b,l=limb(e,wrist)
    b.poly('267881',(-17,0),(-15,l-10),(-12,l),(12,l),(15,l-10),(17,0),edge='0e303d')
    b.poly('174856',(-16,0),(-6,6),(-10,l-12),(-14,l-10))
    b.poly('36939b',(6,-7),(14,0),(12,l-13),(6,l-10))
    b.poly('277880',(-13,-7),(6,-12),(14,-6),(15,2),(-8,7))
    b.line('3d9ea1',2,(-10,-7),(1,-10),(12,-5))
    for j in (0,1):
        at=l-14-j*7
        b.poly('113a49',(-12,at),(-1,at-4),(13,at-6),(10,at-2),(-8,at+1))
        b.line('48acaa',2,(-12,at-2),(-1,at-6),(10,at-7))
    if sg==1 and 40.24<=t<41.15:
        # Match the angle of the folds to the raised forearm. As the arm
        # lowers the material compresses against the turned elbow.
        a=u(t,41.15,40.83)
        folds=im.copy()
        loose_cuff(Pen(folds,lambda x,y:b.T(-x,l-12-y*(.63+.37*a))),t,a)
        im.paste(Image.blend(im,folds,a))
    b.poly('18515b',(-14,l-12),(14,l-12),(12,l+2),(-12,l+2),edge='0a2532')
    for x in range(-11,12,3):b.line("307980",2,(x,l-11),(x,l))
    b.line('489a9b',1,(-11,l-2),(10,l-2))
    p.dot('b96a51',*wrist,10)
    p.dot('edac81',*wrist,9)

def digit(p,ps,r=3.1,pad=False):
    for w,col,shift in [(r+1,'6d3531',0),(r,'c97a5a',0),(r-.7,'f3b78b',-.5)]:
        pts=[(x,y+shift) for x,y in ps]
        p.line(col,2*w,*pts)
        for x,y in pts:p.dot(col,x,y,w)
    x,y=ps[-1]
    p.line('ffe1ac',1,(x-1,y-1),(x+1,y-1))
    if pad:p.line('aa5946',1,(x-1,y),(x-1,y+2),(x,y+3))

def holding(im,w,sg,turn=0):
    # Local x points toward the mug. When the palm rolls onto its edge,
    # the fingers stack and the thumb passes behind the index.
    if turn>=.94:
        palm(im,w,-pi/2,0,.8,0)
        return
    p=Pen(im,lambda x,y:(w[0]-x*sg,w[1]+y))
    edge=u(turn,.18,.94)
    def morph(a,b):return [lerp2(x,y,edge) for x,y in zip(a,b)]
    tuck=u(turn,.08,.76)
    thumb=morph([(7,-6),(18,-13),(32,-14)],[(10,-2),(18,-1),(21,0)])
    root,joint,_=thumb
    tip=lerp2((32+2*sin(pi*tuck),-14-1.5*sin(pi*tuck)),(21,0),tuck)
    if .18<turn<.8:digit(p,[root,joint,tip],3.6-1.5*tuck)
    base=[(-2,-8),(10,-12),(20,-13),(27,-7),(25,11),(18,14),(9,12),(-2,8)]
    rim=[(-1,-4),(10,-5),(22,-5),(27,-3),(26,4),(20,5),(11,5),(-2,4)]
    p.poly(mix(hx('d78964'),hx('e19c75'),edge),*morph(base,rim),edge=None)
    if edge>.25:
        for s in (-1,1):p.line('994d3f',1,(3,s*lerp(9,5,edge)),(15,s*lerp(12,5,edge)))
    p.poly(mix(hx('f4b486'),hx('f7bb91'),edge),*morph(
        [(-2,-8),(12,-11),(19,-10),(22,6),(13,10),(-2,6)],
        [(1,-4),(13,-4),(24,-3),(24,3),(14,4),(0,4)]))
    if sg<0:
        sponge(Pen(im,lambda x,y:(w[0]+38+x,w[1]+y)))
        for i in reversed(range(4)):
            digit(p,[(17,-6+5*i),(22,-5+5*i),(28-i,-4+5*i)],2.6-i*.14)
        digit(p,[(9,-6),(16,-13),(26,-12)],3.3)
        for a,b,r in [(42,-12,4),(37,-11,3),(50,-9,2),(52,1,2)]:bubble(p,a,b,r)
        return
    # Project the distal joints toward the bridge. The fingertips curl
    # around its outside edge one by one as the wrist seats against it.
    fingers=[(0,33),(7,33),(13,28),(17,23)]
    for i in (reversed(range(4)) if turn>.77 else range(4)):
        y,end=fingers[i]
        reach=u(turn,.04*i,.53+.04*i)
        extent=lerp(end,w[0]-(161,160,163,168)[i],reach)
        bend=sin(reach*pi)
        j=22+5*reach
        dy=y-2-i*.4
        closed=[(14,y-4),(j,y-3+reach*3),(lerp(j,extent,.74),lerp(y-3,dy,.74)+bend*3+reach*3),
                (extent,dy+bend*4+reach*4)]
        x,h=[(13,49),(3,55),(-7,50),(-16,41)][i]
        # Stack in depth before swapping which side faces the viewer.
        side=x*.22*u(turn,.76,.97)
        profile=[(18.4,side*.67),((h+24)*.4,side*.87),((h-6)*.8,side*.94),(h*.8,side)]
        pts=morph(closed,profile)
        if turn==0:pts.pop(2)
        digit(p,pts,lerp(3.1-i*.26,2 if i==3 else 2.48,edge))
        j,k=pts[1]
        p.line('cd805b',1,(j,k-1),(j,k+1))
    if turn<.66:
        # Reveal the thumb from its tip across the curling fingers. The
        # advancing edge is the near side of the hand in this projection.
        layer=im.copy()
        q=Pen(layer,p.T)
        digit(q,[root,joint,tip],3.6-1.5*tuck)
        if tuck<.65:q.line('ffe2b8',2,(tip[0]-6,tip[1]-1),(tip[0]-1,tip[1]-1))
        edge_y=round(w[1]+lerp(2,-13,u(turn,.18,.66)))
        im.paste(layer.crop((0,0,LW,edge_y)),(0,0))

def palm(im,w,angle=0,roll=1,scale=1,unfold=1):
    def T(x,y):
        x*=scale*lerp(.275,.49+.51*roll,unfold)
        y*=scale
        return w[0]+cos(angle)*x-sin(angle)*y,w[1]+sin(angle)*x+cos(angle)*y
    p=Pen(im,T,scale)
    if 0<unfold<.38:
        a=u(unfold,0,.38)
        digit(p,[(-7,-9),(lerp(-6,-16,a),-17),(lerp(-6,-21,a),-26)],2.3+unfold*1.2,True)
    if 0<unfold<.54:digit(p,[(-7,-9),(-16,-17),(lerp(-5,-21,u(unfold,0,.26)),-28)],2.5+unfold,True)
    p.poly('e19c75',(-9,2),(-14,-17),(-14,-30),(-5,-34),(9,-33),(14,-27),(13,-12),(9,1),edge='6c352e')
    p.poly('f7bb91',(-8,0),(-12,-18),(-11,-29),(6,-31),(10,-16),(6,-2))
    for i,(x,y) in enumerate([(16,-41),(7,-50),(-3,-55),(-13,-49)]):
        a=(x*.67,-23)
        b=(x*.87,(y-24)/2)
        digit(p,[a,b,(x*.94,y+6),(x,y)],2.5 if i==0 else 3.1,True)
        p.line('cb795b',1,(b[0]-1.5,b[1]),(b[0]+1,b[1]))
    if unfold>0:
        layer=im.copy()
        q=Pen(layer,T,scale)
        digit(q,[(-7,-9),(-16,-17),(-21,-28)],2.5+unfold,True)
        # Reverse the occlusion on the other side of the turn.
        if unfold<.54:
            limit=lerp(-11,0,u(unfold,0,.54))
            im.paste(layer,mask=Image.fromarray((XX-w[0])*cos(angle)+(YY-w[1])*sin(angle)<limit))
        else:im.paste(layer)
    if unfold>.47:
        p.line("ae5d48",1,(-11,-22),(-6,-17),(-3,-8))
        p.line("bc6f56",1,(-7,-22),(0,-19),(9,-22))
        p.line("ffe6bf",1,(-8,-9),(-12,-14))
    p.line("f4b58a",4,(-7,0),(6,0))

def sink_bg(im):
    d=ImageDraw.Draw(im)
    for y,y1,c in [(321,342,'785543'),(323,335,'c59265'),(325,330,'e4b67e'),
                   (337,400,'32434b'),(340,392,'6c8990'),(396,401,'bfccb7'),
                   (402,408,'746052'),(409,480,'332d2a')]:
        d.rectangle((0,y,270,y1),hx(c))
    p=Pen(im)
    p.poly('256877',(24,343),(247,343),(266,391),(4,391))
    for x in (10,140):d.rectangle((x,418,x+117,479),hx('403632'),hx('604836'),2)
    for x in (107,150):p.line("ad875e",4,(x,428),(x,451))
    for i in range(10):
        x=23+i*25
        p.line("4d9494",2,(x,370+7*sin(x)),(x+13,370+7*sin(x)))

def foam(im,t):
    gap=u(t,42.2,42.89)*u(t,45.83,44.97)
    p=Pen(im)
    for sg in (-1,1):
        for i in range(12):
            x=141+sg*(8*i+gap*53)+3*cos(i*7+sg)
            y=357+3*sin(i*2+sg)+2*gap*sin(t*7+i)
            p.dot("8bbdb3",x,y,14,22)
            p.dot("d8ecda",x,y-3,14,19)
            bubble(p,x,y-15+5*sin(5*i),4+(i*7)%9)
            bubble(p,x-3,y+11+4*sin(i),5+(4*i)%7)
    for sg in (-1,1):
        for i in range(21):
            x=141+sg*(8+i*4+gap*54)
            y=357+10*sin(6.8*i+sg)
            bubble(p,x,y,2+(3*i)%7)
    for i in range(9):bubble(p,45+i*20,383+sin(i)*4,3+i%5)

def drain(im):
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((177,293,236,336),3,hx("334550"),hx("b9c6b3"),2)
    for x in range(181,234,6):
        d.line((x,297,x,332),hx("59747c"),3)
        d.line((x+1,297,x+1,329),hx("91ada9"))
    for y in (298,329):d.line((178,y,235,y),hx("afc6bc"),2)


# ---- The scanner stays on the avatar's raised left palm. ----
# All points run from wrist to fingertip. The thumb side is on screen left.
# Each ray has one metacarpal and two (thumb) or three phalanges.
RAYS=(
    ((114,318),(74,276),(51,242),(33,216)),
    ((128,313),(100,229),(92,177),(87,145),(84,124)),
    ((147,311),(136,222),(134,162),(133,126),(132,101)),
    ((166,312),(172,228),(176,177),(179,144),(182,122)),
    ((183,317),(204,241),(211,205),(216,181),(218,162)))
PULP=RAYS[1][-1]

def finger_bone(p,a,b,r,terminal):
    # Slightly concave shafts with rounded, flared ends. Leave the joint gap open.
    dx,dy=b[0]-a[0],b[1]-a[1]
    length=math.hypot(dx,dy)
    def at(x,y):
        return a[0]+(dx*y-dy*x)/length,a[1]+(dy*y+dx*x)/length
    q=Pen(p.im,at)
    L=length-2
    end=r*(.72 if terminal else .89)
    q.poly("a06e47",(-r,3),(-.91*r,7),(-.58*r,L*.48),(-end,L-5),
           (-.7*end,L-1),(-.32*end,L),(end*.41,L),(end,L-3),(end,L-6),
           (.58*r,L*.49),(r,6),(.91*r,3),(.35*r,2),(-.34*r,2),edge="56291f")
    q.poly("e4b877",(-r+1,4),(-.78*r,8),(-.43*r,L*.49),(-end+1,L-5),
           (-.56*end,L-2),(.43*end,L-1),(.72*end,L-5),(.34*r,L*.48),
           (.73*r,6),(.6*r,3),(0,4),(-.45*r,3))
    q.poly("ffedbd",(-.83*r,4),(-.46*r,9),(-.34*r,L*.57),(-.7*end,L-5),
           (-.36*end,L-2),(.35*end,L-2),(.16*end,L-6),(.03*r,L*.41),(.48*r,6))
    q.line("fff8d7",2,(-r*.57,4),(-r*.06,5),(r*.49,4))
    if L>30:
        q.line("bc8456",1,(r*.3,12),(r*.22,L*.5),(r*.52,L-8))
        q.line("f9d89b",2,(-r*.21,9),(-r*.11,L*.55),(-end*.3,L-7))
    q.line("fffae3",1,(-end*.58,L-5),(-end*.31,L-3),(end*.41,L-3))
    q.dot("c48a58",r*.36,7,1)
    q.dot("d89961",-r*.1,L-6,.55)

@lru_cache(None)
def scan_palm():
    base=grid_bg()
    p=Pen(base)
    # Teal A hoodie. The ribbed cuff and loose folds are never scanned.
    p.poly("12343e",(89,397),(207,390),(222,416),(216,432),(238,457),(232,480),(73,480),(81,448),(71,433))
    p.poly("267d84",(92,405),(205,397),(217,417),(209,430),(233,458),(225,480),(82,480),(89,445),(77,434))
    p.poly("155059",(85,429),(145,413),(211,418),(163,422),(122,436),(107,454),(77,434))
    p.poly("39a2a0",(81,431),(133,413),(172,416),(129,420),(99,438))
    p.poly("135560",(83,468),(137,441),(201,429),(171,445),(129,451),(108,468))
    p.line("4eb6b1",4,(88,463),(147,434),(193,431))
    p.poly("103b46",(91,362),(196,358),(211,401),(178,411),(86,411))
    p.poly("1e5f6a",(94,366),(193,361),(206,399),(175,407),(89,407))
    for x in range(96,196,6):
        p.line("2d888f",3,(x,366),(x+round((x-125)*.12),403-(x-105)*.045))
    p.line("52b7b3",2,(94,366),(194,362))
    # A contiguous skin silhouette, including the web between the thumb and palm.
    outline=[(98,366),(94,346),(83,326),(59,298),(43,271),(30,244),
             (18,225),(16,215),(19,206),(24,202),(33,201),(42,203),(50,212),
             (64,230),(80,248),(85,246),(81,222),(76,192),(70,153),
             (67,128),(69,116),(76,110),(87,108),(95,111),(100,118),(104,139),
             (110,178),(116,202),(119,202),(117,158),(115,119),(116,96),
             (120,88),(127,84),(137,84),(144,88),(149,98),(150,137),(151,186),
             (153,200),(157,199),(161,161),(165,120),(168,113),(176,107),
             (184,106),(191,109),(197,116),(198,130),(194,169),(190,207),
             (194,211),(197,204),(202,164),(206,154),(213,149),(224,149),
             (231,155),(233,165),(230,195),(222,244),(217,289),(209,320),
             (195,343),(192,362),(175,367),(118,369)]
    shape=Image.new('L',base.size)
    ImageDraw.Draw(shape).polygon(outline,255)
    hand=np.asarray(shape)>0
    # A shaded rim remains visible even at the extremities of the beam.
    layers=[hand]
    for _ in range(12):layers.append(erode(layers[-1]))
    color=base.copy()
    ray=base.copy()
    for m,c,k in [(hand,"61352d","bc6946"),(layers[2],"b25f46","6c2a26"),
                  (layers[4],"d98561","532022"),(layers[7],"ed9f74","491b1e"),
                  (layers[11],"f7b586","3b151a")]:
        mask=Image.fromarray(m)
        color.paste(hx(c),(0,0,LW,LH),mask)
        ray.paste(hx(k),(0,0,LW,LH),mask)
    skin=Pen(color)
    hot=Pen(ray)
    # Thenar pad, hypothenar pad, flexion creases and a few wet glints.
    skin.poly("e79165",(31,225),(66,261),(91,263),(121,284),(135,307),(134,332),
              (116,348),(94,326),(64,291))
    skin.poly("f7ad7a",(43,248),(81,268),(108,281),(127,302),(130,328),(119,339),
              (89,311),(63,276))
    skin.poly("e69670",(199,262),(199,303),(187,328),(159,345),(149,339),(171,290))
    for pts in [[(89,253),(111,264),(139,269),(178,263),(198,247)],
                [(89,261),(113,273),(133,295),(135,323)],
                [(117,236),(154,246),(182,244),(201,232)],
                [(113,352),(149,354),(179,350)]]:
        curve(skin.d,pts,"bc684f",2)
        curve(skin.d,[(x,y+2) for x,y in pts],"ffce93",1)
    for i,ray_pts in enumerate(RAYS):
        x,y=ray_pts[-1]
        for x1,y1 in ray_pts[2:-1]:
            a=6 if i==4 else 9
            skin.line("c47050",2,(x1-a,y1-1),(x1,y1+1),(x1+a,y1))
            skin.line("ffce9e",1,(x1-5,y1+3),(x1+4,y1+4))
        skin.line("ffe4ae",2,(x-10,y-1),(x-8,y-7),(x-4,y-9))
        for j in (-4,2,7):
            skin.line("c37254",1,(x+j,y-6),(x+j-2,y+1),(x+j,y+9))
            skin.line("ffd096",1,(x+j+2,y-4),(x+j+1,y),(x+j+2,y+7))
        # Dark red branches flank the phalanges, receding behind ivory bones.
        for side in (-1,1):
            pts=[(a+side*(10 if i!=4 else 8),b) for a,b in ray_pts[1:]]
            curve(hot.d,pts,"852a24",3)
            curve(hot.d,[(x-1,y) for x,y in pts],"bc4a33",1)
    for pts in [[(129,359),(124,318),(97,282),(92,237)],
                [(178,360),(185,326),(184,287),(143,276),(114,269),(81,274)],
                [(179,310),(165,291),(134,286),(99,293),(75,276)]]:
        curve(hot.d,pts,'772021',6)
        curve(hot.d,pts,'bf3828',3)
        curve(hot.d,[(x-1,y-1) for x,y in pts],'e6653e',1)
    # Two compact rows at the base of the hand, with the pisiform in front.
    for x,y,w,h in [(112,325,11,8),(133,324,9,9),(153,326,11,13),(175,329,10,10),
                    (124,343,14,10),(149,349,12,8),(171,345,9,10),(182,340,6,7)]:
        for scale,c in [(1,'603126'),(.91,'c58e5b'),(.74,'f0d19c')]:
            hot.poly(c,*[(x+scale*w*dx,y+scale*h*dy) for dx,dy in
                        [(-1,-.4),(-.38,-.98),(.65,-.86),(1,.16),(.63,.87),(-.39,1),(-.94,.56)]])
        hot.line('fff2c5',2,(x-w*.57,y+1),(x-2,y-h*.56),(x+w*.38,y-h*.41))
    for i,ray_pts in enumerate(RAYS):
        for j,(a,b) in enumerate(zip(ray_pts,ray_pts[1:])):
            finger_bone(hot,a,b,(9.4,9,7.7,6.4)[j]*(.81 if i==4 else 1),j==len(ray_pts)-2)
    # Wet sheen on the pad crowns under the grazing sink light.
    for x,y in [(78,116),(125,94),(175,117),(213,157),(25,214)]:
        skin.line('ffebba',2,(x-3,y+3),(x-1,y),(x+2,y-1))
    # Restore the exact silhouette after drawing the vessels and bones.
    return Image.composite(color,base,shape),Image.composite(ray,base,shape),hand

def hand_scan(t,mark=True):
    color,ray,mask=scan_palm()
    opening=t<5
    phase=u(t,2.60,3.56) if opening else u(t,40.16,39.45)
    y=round(75+303*phase)
    a=np.asarray(color).copy()
    xray=mask&(YY<=y)
    a[xray]=np.asarray(ray)[xray]
    for w,c in [(9,'b76029'),(5,'f49b2d'),(3,'ffdf54'),(1,'fff9c4')]:
        a[mask&(abs(YY-y)<=w)]=hx(c)
    im=Image.fromarray(a)
    # Focus marks sit outside the pad. They never alter the surface being scanned.
    focus=u(t,3.47,3.7) if opening else u(t,39.59,39.37)
    if focus>0 and mark:
        x,y=PULP
        p=Pen(im)
        r=round(36-12*focus)
        for j in range(4):
            angle=j*90+(1-focus)*38
            p.d.arc((x-r,y-r,x+r,y+r),angle+21,angle+69,fill=YEL,width=3)
        for j in range(4):
            if j==1:continue
            theta=j*pi/2
            p.line('fff4ad',2,(x+(r-3)*cos(theta),y+(r-3)*sin(theta)),
                   (x+(r+4)*cos(theta),y+(r+4)*sin(theta)))
    if opening and t>4:
        dive=u(t,4,4.24)
        # Track the anatomical endpoint rather than a fixed screen offset.
        z=logz(1,4.3,dive)
        im=sample(im,z,PULP,lerp2(PULP,(128,226),dive))
    return im

def sink(t):
    im=kitchen().copy()
    p=Pen(im)
    right,left,mug,slide=pose(t)
    torso(Pen(im,lambda x,y:(135+2.2*x,96+2.2*y),2.2))
    face_key=next(e for a,e in reversed([(0,'neutral'),(.65,'blink'),(.76,'glance'),
        (1.65,'surprised'),(1.92,'blink'),(2.01,'gasp'),(2.62,'glance_worry'),
        (39.3,'relieved'),(40.44,'smile'),(41.57,'relieved'),(42.47,'smile'),
        (42.98,'surprised'),(43.34,'bored'),(44.75,'blink'),(44.86,'neutral')]) if t>=a)
    head=face(face_key).resize((75,88),Image.Resampling.NEAREST)
    dx=round(5*u(t,.7,1.18)*u(t,40.95,40.36))
    dy=round(-6*u(t,1.6,1.74)*u(t,2.44,2.1)+4*u(t,42.93,43.3)*u(t,45,44.5))
    im.paste(head,(98+dx,96+dy),head)
    if face_key in ('glance','glance_worry','surprised','gasp','bored'):
        for x in (123+dx,147+dx):
            y=149+dy
            p.dot("fff1d5",x,y,6,6 if t<43.3 else 4)
            px=x+(2 if t<40 else 0)
            p.dot("241b2d",px,y+2,4,5 if t<43.3 else 3)
            p.line("297c78",2,(px-2,y+5),(px+1,y+5))
            p.dot("fff6dc",px-1,y,1)
        if t>=43.34:p.line("6d2a30",3,(127,174),(144,174))
    if 1.64<=t<2.55:
        for j in range(3):
            a=(j-1)*.56
            p.line('ffcf52',3,(183+10*cos(a),140+16*sin(a)),(183+22*cos(a),140+28*sin(a)))
    sink_bg(im)
    if t<41.69:
        china(Pen(im,lambda x,y:(mug[0]+63*slide+x,mug[1]+y)),u(t,.56,.21))
    if t<40.8:drain(im)
    if t<42.13:
        sleeve(im,1,left,t)
        if t<.98:holding(im,left,1,(max(.8,t)-.8)/.18)
        elif t<40.8:
            a=u(t,.98,1.17)
            palm(im,left,-pi/2*(1-a),1,.8+.2*a,u(t,.99,1.14))
        else:
            a=u(t,40.8,41.13)
            palm(im,left,-2.49*a,1-.65*a,1-.13*a)
    if t>=40.8:drain(im)
    if 42.2<=t<44.4:china(Pen(im,lambda x,y:(133+x,357+y)))
    foam(im,t)
    if t>=44.4:china(Pen(im,lambda x,y:(mug[0]+x,mug[1]+y)))
    if t>=42.13:
        sleeve(im,1,left,t)
        if t<43.9:
            a=u(t,43.86,43.56)
            palm(im,left,lerp(-2.49,-pi/2,u(t,43.12,43.87)),.35,.8+.07*a,a)
        else:holding(im,left,1,max(0,(44.4-t)/.5))
    sleeve(im,-1,right,t)
    holding(im,right,-1)
    if .84<t<1.13:
        bubble(p,102,294+round(40*u(t,.84,1.13)),3)
    if 41.65<t<42.28:sparkle(p,174,285,10*sin(pi*(t-41.65)/.63))
    if 42.45<t<43.26:
        sparkle(p,129,329,7*sin(pi*(t-42.45)/.81))
    return im


# ---- Wet pad model. Analytic relief under a raking light. ----
@lru_cache(8)
def pad(width,folded):
    w=width
    h=max(409,round(w*2.98))
    y,x=np.mgrid[:h,:w]
    X=(x-w*.5)/(w*.465)
    Y=y/w
    # Rounded crown, narrow waist, knuckle crease at the lower third.
    edge=np.hypot(X,np.minimum(Y-.56,0)*1.87)+.035*np.cos(5*Y)+.023*np.sin(9*Y+.5)
    r=1-edge
    height=1.2*np.sqrt(np.maximum(0,1-edge**2))
    groove=0.
    for i,(cx,cy,rad,depth) in enumerate([(-.22,.62,.105,.29),(.28,.83,.095,.20),
                 (-.63,.88,.076,.15),(.60,.57,.09,.16),(-.43,.31,.06,.105),(.03,1.07,.066,.15)]):
        dx=X-cx-.05*np.sin(Y*8+1.7*i)-.035*np.sin(Y*14+i)
        dist=(dx/(rad*(1+.25*np.cos(Y*7+i))))**2+((Y-cy)/(.39 if i<2 else .235))**2
        groove+=depth*np.exp(-dist)
    if not folded:groove=0.
    # Curved print whorls run unbroken over the wider grooves.
    yy=Y-.79+.08*X
    R=np.hypot(X+.14*np.sin(4*Y)+.05+.06*np.sin(8*Y+X),yy*(1.35+.23*np.cos(4*X)))
    R-=.32*np.maximum(0,yy)**1.2
    printwave=np.cos(R*62+X*4+.6*np.sin(Y*22)+groove*12)
    height=height-groove+.014*printwave*np.clip((1.44-Y)*10,0,1)
    flex=Y-1.46+.06*X**2+.016*np.sin(X*8)
    height-=.085*np.exp(-(flex/.032)**2)+.036*np.exp(-((flex+.065)/.018)**2)
    gy,gx=np.gradient(height)
    value=height*.33+.34+.22*np.tanh((gx+.65*gy)*w*1.36)-.88*groove-.05*Y
    value-=(np.abs(flex)<.02)*.21+(r<.03)*.29
    colors=ramp('6b302c','8b3a30','ae513d','c96b51','dc835d','ed956e',
                'f3a779','f9b988','ffca99','ffdeaf','ffeec8')
    a=np.array(colors,dtype=np.uint8)[np.clip((value*11).astype(int),0,10)]
    a[(r>.023)&(r<.046)&(X<-.1)]=hx('ffdfa7')
    a[(value>.836)&(printwave>.55)&(Y<1.37)]=hx('ffe7b2')
    image=Image.fromarray(a)
    image.putalpha(Image.fromarray(r>0).convert("L"))
    return image

def water_bg(t):
    im=Image.new("RGB",(270,480),hx("164859"))
    p=Pen(im)
    for j in range(18):
        y=90+j*24
        p.line('205969',9,*[(x,y+9*sin(x*.036+j+t)) for x in range(-5,285,9)])
    for i in range(26):
        x=(i*91+8*cos(t*2+i))%270
        y=(i*57-t*(8+i%5))%480
        p.dot('286977',x,y,2+i%4)
        p.dot('174858',x,y+.4,1+i%4)
        p.line('6fb5b3',1,(x-1,y-2),(x+1,y-2))
    return im

def fingertips(t):
    im=water_bg(t)
    p=Pen(im)
    compare=12.8<=t<15.4
    if compare:
        p.line('76c8be',3,(0,159),(270,159))
        for i in range(12):bubble(p,7+22*i,157+3*sin(i+t*3),3+i%4)
        for i,x in enumerate([69,193]):
            tile=pad(104,i)
            im.paste(tile,(x-52,195),tile)
            sparkle(p,x-30,230,4+sin(5*t))
            # Diagram traces remain confined to the lower part of each pad.
            line=[(x-2,461),(x+4,396),(x-4,365),(x+2,337),(x-7,311)]
            for w,c in [(8,'814533'),(5,'ffba2d' if i else '976650'),(2,'fff89e' if i else 'aa7b64')]:
                curve(p.d,line,c,w)
                curve(p.d,[line[-3],line[-2],(x+16,326),(x+21,311)],c,w-1)
            if i:sparkle(p,x-7,311,6+3*cos(t*8))
        return im,[(12.8,15.38,"no signal",69,174,None,P['white'],None),
                   (12.8,15.38,"signal",193,174,None,YEL,None)]
    folded=t<5.69 or t>=38.5
    if t<4.8 or t>=38.5:
        x0,y0=(122,102) if t>=38.5 else (113,111)
        if 1<t<2:x0+=round(6*sin(t*7))
        if t>=38.5:y0=92+round(6*u(t,38.5,39.3))
        for x,y,w in [(x0+169,y0-37,168),(x0-154,y0+171,139),(x0,y0,174)]:
            tile=pad(w,True)
            im.paste(tile,(x-w//2,y),tile)
        for x,y in [(x0-47,y0+47),(x0+35,y0+102)]:
            sparkle(p,x,y,4+sin(t*6)*3)
        if t>=38.5:
            # Two raking highlights identify the crowns on either side of the long groove.
            for dx in (-13,13):sparkle(p,112+dx,191,7*u(t,38.5,38.7)*u(t,39.3,39))
        return im,[]
    # A stack passes through the same shallow basin behind the submerged fingers.
    if 6.4<=t<7.6:
        for j in (1,0):
            x=191+round(48*((t-6.4)%.6)/.6)+47*j
            for r,c in [(84,'694139'),(81,'efc48e'),(76,'fff2c3'),(66,'bc6b40' if t<7 else '479c88'),(63,'ffe2ab'),
                        (52,'c88f60'),(48,'fff1c4')]:
                p.dot(c,x,267,r*.68,r)
    if t>=7.6:
        # The last cup and sponge share a foreshortened side ledge.
        p.poly('554536',(137,269),(269,269),(269,350),(114,350))
        p.poly('d9a876',(137,266),(269,266),(269,336),(114,336))
        for y in (278,300,324):
            p.line('c78a59',2,(138,y),(269,y))
        p.line('ffe2a2',3,(114,336),(269,336))
        p.dot('966743',169,275,31,5)
        p.dot('a66636',191,328,41,5)
        china(Pen(im,lambda x,y:(169+1.67*x,245+1.67*y),1.67))
        sponge(Pen(im,lambda x,y:(189+x*2.2,309+y*2.2),2.2))
    z=1-u(t,5.42,6.44)
    width=round(80+77*z)
    cx=round(58+65*z)
    cy=round(199-59*z+4*sin(t*5))
    for x,y in [(cx+width,cy-38),(cx,cy)]:
        # Shift the neighbouring finger behind the index, leaving room for dishes.
        if x!=cx:x=round(cx-width*.9)
        tile=pad(width,folded)
        im.paste(tile,(x-width//2,y),tile)
    depth=round(382-205*u(t,5.53,6.41))
    im.paste(Image.blend(im,Image.new('RGB',im.size,hx('56c3be')),.16).crop((0,depth,270,480)),(0,depth))
    for i in range(22):
        x=i*13
        bubble(p,x,depth+3*sin(t*3+x*.12),3+i%5)
    if t<6.12:
        for x in [118,145]:
            for w,c in [(10,'412922'),(6,'ffe57a')]:
                p.line(c,w,(x+13,103),(x-4,117),(x+13,131))
    sparkle(p,cx-width*.18,cy+width*.34,3+2*sin(t*5))
    return im,[]

@lru_cache(None)
def pore_field():
    a=np.zeros((480,270,3),np.uint8)
    c=Cells(XX,YY,1,(29,27),182,.94)
    c.paint(a,XX>=0,ramp('b67720','d98c1f','eeb124','ffcc35','ffe470'),border_px=.15)
    r=c.d1/(.19+.32*c.h)
    a[r<1.16]=hx('ffea89')
    a[r<1.04]=hx('a96519')
    a[r<.84]=hx('82501d')
    a[speckle(XX,YY,6,91,.47,.19)&(r>1.23)]=hx('bb7621')
    return a,r,c.h,c.ny

def soak_sponge(t):
    a,r,h,y=pore_field()
    a=a.copy()
    fill=u(t,8.84,9.87)
    wet=(r<.86)&(y>1.13-fill*2.65+h*.52)
    a[wet]=hx('63cabd')
    a[wet&(r>.65)]=hx('abecce')
    a[wet&(y<1.26-fill*2.65+h*.52)]=hx('fff5d3')
    im=Image.fromarray(a)
    p=Pen(im)
    for i in range(4):
        sparkle(p,45+50*i,215+13*i,6*sin(pi*u(t,8.99+i*.14,9.48+i*.14)))
    return im


# ---- Locked volar section. The bone is a fixed boundary, not a scaled image. ----
def envelope(x):return 164+18*((x-135)/135)**2
def crest(x):return envelope(x)+1.14*np.sin(x*.715)
def bone(x):return 346+np.sqrt((x-135)**2+18**2)*.74-13.32
def valley(x):
    return 16*np.exp(-((x-112)/15)**2)-2.4*np.exp(-((x-112)/34)**2)
def shift(x,t):
    return 6*u(t,34.3,35.75)+valley(x)*u(t,36.9,38.03)
def basal(x):
    return envelope(x)+32-4.3*np.cos((x-6)*pi/9)+.7*np.cos(x*.51)
def seam(x):return 261+.56*(envelope(x)-164)+2*np.cos(.17*x)

def nuclei(a,c,m,dark,light,ratio=(.49,.41)):
    n,q,dx,dy=c.nucleus(r=ratio,lump=.22)
    n &= m&c.inside(.05)
    a[n]=hx(dark)
    a[n&(dx<.21)&(dy<.04)]=hx(light)

@lru_cache(None)
def master():
    def paint_tile(c,tile,m,col,border_px=1.):
        idx=np.clip((c.dome()*4).astype(int)+1,1,4)
        idx[c.border(border_px)]=0
        tile[m]=np.array(col,dtype=np.uint8)[idx[m]]
    # Double-density tissue tile. All layers share one displacement field on sampling.
    z=2
    Y,X=np.mgrid[126:481:.5,0:270:.5]
    a=np.zeros((*X.shape,3),np.uint8)
    a[:]=hx('994c46')
    S=crest(X)
    B=bone(X)
    D=basal(X)
    pap=seam(X)
    rng=random.Random(702)
    # Woven dermis with offset spindle nuclei and two depths of fibres.
    im=Image.fromarray(a)
    p=Pen(im,lambda x,y:(z*x,z*(y-126)),z)
    for i in range(680):
        x,y=rng.uniform(-23,273),rng.uniform(181,288)
        slope=rng.uniform(-.72,.72)
        pts=[(x+k,y+slope*k+1.8*cos(k*.23+x)) for k in range(0,22,3)]
        p.line(rng.choice(['7c3940','aa5247','c56554','b95f58']),rng.uniform(.7,2.4),*pts)
        p.line(rng.choice(['d27760','c5675c','ae5853']),.5,*[(xx,yy-.9) for xx,yy in pts])
        if i%8==0:p.line('72303a',1.5,*pts[1:3])
    a=np.array(im)
    # Pulp lobules are packed fields of smaller pale yellow cells.
    fat=(Y>=pap)&(Y<B)
    for m,x,y,size,seed,cols in [
        (fat,X+.19*(Y-320)*np.sin(X/60),Y,(12,10),41,
         ('97472a','b76a32','d88743','e8a854','efc272')),
        (Y>=B,X,Y-B,(16,4.1),52,('994d32','bd8051','e0ae75','f2cd97','f9e4b7'))]:
        c=Cells(x[m],y[m],z,size,seed)
        tile=a[m].copy()
        paint_tile(c,tile,np.ones(len(tile),bool),ramp(*cols),border_px=1.2)
        if seed==41:
            tile[(c.gap<.28)&(c.ny>.49)&(c.h>.53)&(c.nx>.06)]=hx('a0582d')
            lob=Cells(x[m],y[m],z,(37,38),22)
            tile[lob.border(1.7)]=hx('9d552d')
            tile[lob.h<.35]=(tile[lob.h<.35]*.84).astype(np.uint8)
        else:
            marrow=Cells(x[m],y[m],z,(18,17),119,.94)
            void=(marrow.gap>.126+.06*np.sin(x[m]*.3))&(y[m]>19+marrow.h*6)
            paint_tile(marrow,tile,void,ramp('56231e','773023','90412e','a24d38','b66746'))
            tile[void&(marrow.gap>.6)]=hx('803127')
        a[m]=tile
    # Five epidermal strata. Lamellae track each fine ridge, basal cells the papillae.
    E=S+8
    top,middle,granular,spinous,basal_row=bands(Y,[S,E,E+2.2,E+6.8,D-4.3,D])
    for m,size,seed,depth,pal in [
        (top,(11,1.9),110,Y-S,('ca835f','e5a677','f3bc87','ffd39b','ffe8b6')),
        (granular,(8,2.8),104,Y-E,('9c4940','ce7255','eb8f66','f3ad7c','ffcc94')),
        (spinous,(6,5.2),103,Y+.18*(196-D),('a54d43','cf6a52','df805d','f09c71','ffc18b')),
        (basal_row,(4.2,4.3),107,(Y-D+4.3)*.74,('743138','9b4141','bf584e','d76f56','e89365'))]:
        c=Cells(X[m],depth[m],z,size,seed,.52)
        tile=a[m].copy()
        allm=np.ones(len(tile),bool)
        paint_tile(c,tile,allm,ramp(*pal),border_px=.9)
        if seed!=110:nuclei(tile,c,allm,'76353a','983d3a',(.44,.52))
        if seed==104:tile[speckle(X[m],depth[m],1.3,4,.8,.19)]=hx('6b2b31')
        a[m]=tile
    a[middle]=hx('ffe4b2')
    a[(Y>=D)&(Y<D+.8)]=hx('662130')
    a[(Y>=B)&(Y<B+3)]=hx('965335')
    a[(Y>=B+.8)&(Y<B+2.5)]=hx('ffe0a0')
    im=Image.fromarray(a)
    p=Pen(im,lambda x,y:(2*x,2*(y-126)),2)
    for x in range(-7,292,34):
        b=135+.59*(x-135)
        pts=[(x,seam(x)-6),(x+2,seam(x)+8),(.52*x+.48*b,302+(b-135)**2*.004),(b,bone(b)+1)]
        for w,c in [(4,'92412a'),(2.75,'ebba79'),(.9,'fff0b7')]:
            p.line(c,w,*pts)
        p.line('ffdd91',1,pts[1],(x-8,seam(x)-4))
        p.line('ad5835',.5,pts[2],(b+3,bone(b)))
    return np.asarray(im)

LOOPS=[]
for x in range(6,270,18):
    y=basal(x)+2.4
    LOOP=smooth_path([(x-5,y+23),(x-2,y+14),(x-1.3,y+1),(x,y),(x+1.3,y+1),(x+2,y+14),(x+5,y+23)],9)
    LOOPS.append(LOOP)
TRUNK=smooth_path([(-15,239),(35,236),(86,239),(125,244),(164,244),(226,244),(287,250)])
TWIG=smooth_path([(86,239),(112,226),(162,221),(224,225),(287,231)])
NERVE=smooth_path([(-17,256),(33,251),(59,254),(88,250),(112,258),(136,256),(158,257),(164,255)])
def pad_cam(t):
    z,c=cam_keys([(10,4.1,123,177),(11.23,3.7,123,177),(12.45,1,135,240),
        (15.4,1,135,240),(16.8,1,135,240),(17.33,2.3,78,245),(18.68,3.7,139,246),
        (19.08,5.4,164,244),(19.43,10.82,164,244),(28.8,10.82,164,244),
        (29.22,3.5,136,244),(29.57,2.3,117,241),(30.4,1,135,240)],t)
    if 12.8<=t<15.4:return View(1,(135,240))
    # Match cut pins the longitudinal centre to y253.
    return View(z,c,lerp2((135,240),(132,253),u(z,4.7,10.8)))

def project_pad(v,t):
    x=v.WX[0]
    y=v.WY[:,0,None]
    S=crest(x)
    b=bone(x)
    # Inverse sampling of the anchored displacement. The outer scales thicken by 2 px.
    f=np.clip((t-10.12)*158+64-x,0,15)/15 if t<12 else np.ones_like(x)
    sw=2*(1-f)
    q=shift(x,t)
    dep=y-S
    corrected=y-q*np.clip((b-y)/(b-S-q),0,1)
    bend=(t>=36.9)
    if bend:
        deep=6*np.clip((b-y)/(b-S-6),0,1)
        corrected=y-deep-(q-6)*np.clip(1-(dep-q)/83,0,1)**2
    if t<12:corrected-=sw*np.clip((8-dep)/(8-sw),0,1)
    X=np.clip(np.rint(x*2).astype(int),0,539)
    Y=np.clip(np.rint((corrected-126)*2).astype(int),0,709)
    a=master()[Y,X]
    water=corrected<S
    a[water]=hx('216372')
    if t<12:
        m=(corrected-S<8)&~water
        a[m]=(a[m]*(.78+.22*np.broadcast_to(f,m.shape)[m,None])).astype(np.uint8)
    a[(corrected>=S)&(corrected<S+.91)&(f>.01)]=hx('fff2c5')
    if 16.8<t<30.4:
        a=(a[..., :]*(1-.36*u(v.z,1,3.0))).astype(np.uint8)
    im=Image.fromarray(a)
    p=Pen(im)
    for j in range(35):
        xi=(j*43+7*sin(t*1.6+j))%270
        yi=(157-((j*67+t*8)%150))
        if yi<v.T((135,161))[1]-6:
            if j%3==0:
                p.dot('38808a',xi,yi,2+j%4)
                p.dot('246976',xi,yi,1+j%4)
                p.line('8fcac2',1,(xi-1,yi-2),(xi+1,yi-2))
            else:p.line('3a8490',2,(xi,yi),(xi+6+j%9,yi))
    return im

def dermis(t):
    v=pad_cam(t)
    z=v.z
    im=project_pad(v,t)
    d=ImageDraw.Draw(im)
    labels=[]
    def T(xy):
        x,y=xy
        if t>=34.3:
            y+=6*u(t,34.3,35.75)*max(0,min(1,(bone(x)-y)/(bone(x)-crest(x))))
            if t>=36.9:y+=valley(x)*u(t,36.9,38.03)*max(0,1-(y-crest(x)-6)/83)**2
        return v.T((x,y))
    def strand(path,layers):
        pts=[T(q) for q in path.pts]
        for w,c in layers:stroke(d,pts,c,w*z)
    for j in (-1,1):
        pts=[T((x+j*5,basal(x)+25.4)) for x in range(-12,291,18)]
        stroke(d,pts,"812527",2.4*z)
    for k,path in enumerate(LOOPS):
        if not -30<T(path.pts[0])[0]<300:continue
        strand(path,[(2.15,'7e2a2b'),(1.1,'d85041')])
        for i in range(3):
            x,y=T(path.at((i/3+t*.48+k*.11)%1*path.L))
            oval(d,x,y,.72*z,.81*z,'fb8164')
    # Stronger flow in the near daughter. Only the near straight section constricts here.
    b=radius(t)/65
    for path,w,dim in [(TWIG,3.3,True),(TRUNK,6,False)]:
        if dim:
            strand(path,[(10,'602124'),(8,'a54b40'),(5,'6c2123')])
        else:
            xs=np.arange(-2.,273.,1.)
            cy=np.interp(xs,*zip(*TRUNK.pts))
            ri=w*(1-(1-b)*sstep(90,135,xs))
            def band(plus,col):
                pts=[T(pt) for pt in zip(xs,cy-ri-plus)]
                pts+=[T(pt) for pt in zip(xs[::-1],(cy+ri+plus)[::-1])]
                d.polygon(pts,fill=hx(col))
            for pad_,col in [(4.2,'602022'),(3.4,'b64c43'),(2.8,'e0664d'),(1.25,'ffa17c'),(.56,'f6b380'),(0,'69141e')]:
                band(pad_,col)
            for i in range(-1,69):
                for s in (-1,1):
                    x=i*4
                    y=np.interp(x,xs,cy)+s*(np.interp(x,xs,ri)+2.35)
                    q=T((x,y))
                    if z>2:
                        oval(d,*q,1.5*z,1.06*z,'ce4d41')
                        oval(d,*q,.7*z,.68*z,'982635')
        for i in range(18 if dim else 32):
            x,y=path.at((i*9.9+t*18)%path.L if not dim else (i*14+t*12)%path.L)
            if not dim:y+=1.15*sin(i*5)
            xx,yy=T((x,y))
            if not -20<=xx<=290:continue
            oval(d,xx,yy,z*(1.15 if not dim else .96),z*.83,'fb5345' if not dim else 'b53c31')
            if z>1:oval(d,xx,yy-z*.1,.49*z,.34*z,'a5292e')
    # Forked sympathetic endings outside the wall.
    base=244+6*b+3.85
    ends=[smooth_path([(158,257),(159,255),(160,base)]),
          smooth_path([(158,257),(166,256),(168,base)])]
    for n in [NERVE,*ends]:
        strand(n,[(2.5,'85431c'),(1.68,'ef9c29'),(.73,'ffe276')])
    for path in ends:
        oval(d,*T(path.pts[-1]),z*1.16,z*.68,'ffce4c')
    if 16.8<=t<19.43:
        s=lerp(.18,.966,u(t,16.72,18.55))
        a=u(t,18.45,18.72)
        sparks=[NERVE.at(NERVE.L*s)] if a==0 else [n.at(n.L*a) for n in ends]
        for q in sparks:
            x,y=T(q)
            r=(8+2*sin(t*24))*u(t,19.24,18.75)
            if r>0:
                for k,c in [(1,'ffb529'),(.64,'fff2a2'),(.3,'fffadc')]:
                    oval(d,x,y,k*r,k*r*.65,c)
                sparkle(Pen(im),x,y,r+3)
        labtarget=T(NERVE.at(NERVE.L*lerp(.61,.886,u(t,17.6,18.97))))
        if 17.31<t<18.99:
            labels.append((17.31,18.99,"nerve",max(40,min(195,labtarget[0])),325,labtarget,YEL,None))
        if 17.48<t<19.34:
            x,y=T((lerp(128,163,u(t,17.5,19.2)),244-8))
            if 8<=x<=226:labels.append((17.48,19.34,"blood vessel",min(138,max(89,x)),124,(x,y),hx('ffb38b'),"(arteriole)"))
    if 10<=t<12.74:
        x=111
        target=T((x,crest(x)+1.5))
        labels.append((10.03,12.73,"outer skin",95,108,target,hx('ffe49f'),"(epidermis)"))
        if 10.15<=t<11.39:
            x=(t-10.12)*158+58
            sparkle(Pen(im),*T((x,crest(x))),7*sin(pi*u(t,10.15,11.39)))
    if t>=30.4:
        for x in range(2,269,10):
            points=[v.T((q,envelope(q)-3)) for q in range(x,x+6)]
            stroke(d,points,'5b4832',4)
            stroke(d,points,'fff7d2',2)
    if 32.8<=t<38.5:
        labels=[(32.84,38.44,"earlier shape",102,122,v.T((103,envelope(103)-3)),hx('fff7d2'),None),
                (32.84,34.28,"finger pad",85,318,T((109,295)),hx('ffdc96'),"(pulp)")]
    return im,labels


# ---- Arteriole at the same magnification across and along the near branch. ----
CX,CY=132,253
def ring(a,r):return CX+r*cos(a),CY+r*sin(a)
def wall(t):return 21+4*(65-radius(t))/22
def polar(d,r,col):
    d.ellipse((CX-r,CY-r,CX+r,CY+r),hx(col))
def arc(d,r,theta,span,c,w):
    stroke(d,[ring(theta+span*j/16,r) for j in range(17)],c,w)

@lru_cache(None)
def stroma():
    # Scattered spindle cells and braided collagen surround a dim, winding capillary.
    c=Cells(XX+.4*YY,YY,1,(26,13),90,.83)
    a=np.zeros((480,270,3),np.uint8)
    c.paint(a,YY>=0,ramp('522327','6a282e','7c3033','924037','a64540'))
    nuclei(a,c,YY>=0,'502027','672234',(.46,.29))
    a[speckle(XX,YY,3.15,54,.65,.19)]=hx('a74c45')
    im=Image.fromarray(a)
    d=ImageDraw.Draw(im)
    rng=random.Random(599)
    for j in range(190):
        x=rng.randrange(-100,263)
        y=rng.randrange(0,490)
        s=rng.uniform(-.5,.64)
        start=rng.random()*5
        n=rng.randrange(8,29)
        xy=[(x+4*i,y+4*i*s+4*sin(i*.46+start)) for i in range(n)]
        for k,w,color in [(0,6,'5b2326'),(0,4,'873834'),(-1,1,'ae5344'),(1,1,'a5473b')]:
            stroke(d,[(x,y+k) for x,y in xy],color,w)
        if j%4==0:stroke(d,xy[2:5],'56202c',3)
    return im

CAPSULES=[smooth_path([(-24,118),(32,136),(77,130),(133,93),(188,100),(255,81),(300,82)]),
          smooth_path([(-15,425),(42,418),(101,447),(170,421),(240,429),(290,412)])]
def stroma_flow(t):
    im=stroma().copy()
    d=ImageDraw.Draw(im)
    for path in CAPSULES:
        for w,c in [(22,'49181d'),(19,'b14f40'),(16,'ce7456'),(13,'691f22')]:
            stroke(d,path.pts,c,w)
        for k in range(16):
            a=(k*23+t*32)%path.L
            x,y=path.at(a)
            oval(d,x,y,6,4,'a83329')
            oval(d,x-1,y-1,4.3,2.3,'cb4937')
    return im

def disc(d,x,y,a,tilt,k=1,haze=0):
    # A biconcave solid: the section pinches in the middle in profile.
    ca,sa=cos(a),sin(a)
    def xy(dx,dy):return (round(x+k*(ca*dx-sa*dy)),round(y+k*(sa*dx+ca*dy)))
    def color(c):return mix(hx(c),hx('721418'),haze)
    def shape(r,cy,c):
        pts=[]
        for i in range(24):
            theta=i*pi/12
            h=(.235+.32*abs(cos(theta)))*(1-tilt)+tilt*.93
            pts.append(xy(r*cos(theta),cy+h*r*sin(theta)))
        d.polygon(pts,color(c))
    shape(11.55,0,'570e18')
    shape(10.65,.12,'ae1420')
    shape(10.15,-.92,'e62a23')
    shape(9.5,-1.14,'ff4930')
    if tilt>.19:
        shape(5.4,-1.26,'e72c24')
        shape(4,-.94,'be1d22')
        stroke(d,[xy(-3,1.9*tilt),xy(0,2.6*tilt),xy(3,1.7*tilt)],color('ff6144'),k)
    stroke(d,[xy(-8,-2-tilt*3),xy(-6,-2.6-tilt*4.5),xy(-3,-2.5-tilt*5.8)],color('ffae72'),1.65*k)
    stroke(d,[xy(6,-2.1-4*tilt),xy(8,-2-tilt*3)],color('ff7d51'),k)

def terminals(d,t,bottom):
    # The same two lower terminals on the near branch in both projections.
    for pts in [[(-18,383),(39,367),(66,bottom+34),(111,bottom+25),(128,bottom+16)],
                [(128,bottom+16),(105,bottom+9),(98,bottom)],
                [(128,bottom+16),(146,bottom+10),(155,bottom)]]:
        for w,c in [(10,'66331a'),(7,'c97529'),(5,'efa431'),(2,'ffd676')]:
            curve(d,pts,c,w if len(pts)>3 else w*.72)
    for x in [98,155]:
        for r,c in [(5.2,'93391b'),(4,'ffb52e'),(2,'ffe198')]:
            oval(d,x,bottom,r+1,r,c)
        if 19.43<=t<20.68:sparkle(PenProxy(d),x,bottom,8*u(t,20.51,19.65))

class PenProxy(Pen):
    def __init__(self,d):
        self.d=d
        self.k=1
        self.T=lambda x,y:(x,y)

def longitudinal(t):
    im=stroma_flow(t)
    d=ImageDraw.Draw(im)
    r=radius(t)
    wall_edge=r+wall(t)+7
    for w,c in [(wall_edge+7,'61201e'),(wall_edge+5,'9d4334'),(wall_edge+2,'dc7950'),
                (wall_edge,'6a1720'),(r+7,'ffca8b'),(r+5,'8f302b'),(r+4,'f99872'),
                (r+1,'ffba84'),(r,'6e0c17'),(r-5,'781118'),(r-17,'82131a')]:
        d.rectangle((0,CY-w,270,CY+w),hx(c))
    for sg in (-1,1):
        for j in range(-1,13):
            x=j*25+sg*5
            y=CY+sg*(r+7+wall(t)/2)
            for h,c in [(1,'72242c'),(.89,'ce463b'),(.73,'ed6b51'),(.58,'f68659')]:
                oval(d,x,y,h*13,h*wall(t)*.5,c)
            if (j+sg)%3!=1:
                oval(d,x+sg*2,y-1,5,4.7,'7b2233')
                oval(d,x+sg*2,y-2,3,2.4,'a53842')
            arcpts=[(x-7,y-4),(x-4,y-7),(x+2,y-8)]
            stroke(d,arcpts,'ffb17a')
        for j in range(-1,6):
            x=j*55+sg*16
            y=CY+sg*(r+2)
            oval(d,x,y,12,3.4,'e07a5a')
            oval(d,x,y,9,2.1,'812734')
            stroke(d,[(x-6,y-1),(x+1,y-1)],'be4842')
            stroke(d,[(x+20,y-1),(x+24,y+1)],'ab4432')
        for j in range(5):
            pts=[(x,CY+sg*(wall_edge+4+j*2+1.6*sin(x*.1+j))) for x in range(-10,283,5)]
            stroke(d,pts,('af5242','e38354','bc6246','a54539','79302d')[j])
    # Constant cell translation. Less throughput comes from fewer occupied lanes.
    lanes=[-44,-21,0,21,44] if t<23.3 else [-19,18]
    for j,y in enumerate(lanes):
        for i in range(9):
            phase=i*3.3+j*6.21
            x=(i*40+19*j+107*t)%360-38
            if t>=26.6 and j==0:x=(i*40+39+107*(t-26.88)+38)%360-38
            disc(d,x,CY+y+2.2*sin(phase+t*3),.23*cos(t*2+phase),.48+.36*sin(t*3+phase),.98)
    terminals(d,t,CY+wall_edge)
    for w,c in [(8,'531823'),(4,'fff4c4')]:
        stroke(d,[(124,142),(132,149),(140,142)],c,w)
        stroke(d,[(132,150),(132,158)],c,w)
    labels=[]
    if t>=26.6:
        x=39+107*(t-26.88)
        labels.append((26.88,28.49,"red blood cells",max(79,min(157,x)),166,
                       (x,CY-19+2.2*sin(t*3)),hx('ffb699'),None))
    else:
        labels.append((19.43,20.8,"blood vessel",169,372,(183,CY+wall_edge),hx("ffb38b"),"(arteriole)"))
    return im,labels

def radial(t):
    im=stroma_flow(t)
    d=ImageDraw.Draw(im)
    r=radius(t)
    depth=wall(t)
    outer=r+7+depth
    for rad,c in [(outer+10,'56201e'),(outer+9,'9e4736'),(outer+7,'cc6c49'),(outer+3,'ac5039'),
                  (outer+1,'6e1c1d'),(outer-1,'b53530'),(r+7,'ffe0a0'),(r+5,'ac4138'),
                  (r+4,'ee7755'),(r+2,'ffaf78'),(r,'570d1a'),(r-2,'70101a'),(r-9,'7e141c'),
                  (r-18,'86131a'),(r-28,'79111a')]:
        polar(d,rad,c)
    for i in range(40):
        theta=i*2*pi/40
        arc(d,outer+5+i%4,theta,.12,'e68d65',1.1)
        arc(d,outer+10+i%3,theta+.18,.35,'914536',1.7)
        if i%4==0:arc(d,outer+8,theta,.18,'65232a',2.3)
    for i in range(10):
        theta=2*pi*(i+.35)/10
        arc(d,r+2,theta-.13,.26,'f6946a',6)
        arc(d,r+1.5,theta-.095,.19,'811f2d',3)
        arc(d,r+1.1,theta-.04,.10,'b7463e',1)
        stroke(d,[ring(theta+.23,r+1),ring(theta+.27,r+5)],'ac372b')
    # The same 11 tapered muscle cells shorten tangentially and deepen radially.
    count=11
    for i in range(count):
        theta=2*pi*(i+.12)/count
        trace=u(t,22.3+.075*i,22.49+.075*i)*u(t,24.4,23.26)
        def strip(lo,hi,start,stop,col):
            seq=np.linspace(start,stop,17)
            def vertex(a,k):
                taper=max(.1,1-(abs(a)*.97)**2)**.64
                return ring(theta+a*.433,r+7+depth*(.49+.31*a+.47*taper*k))
            pts=[vertex(a,lo) for a in seq]+[vertex(a,hi) for a in seq[::-1]]
            d.polygon(pts,fill=mix(hx(col),hx('ffcc69'),trace*.41))
        for s,c in [(1.05,'722129'),(.92,'b63535'),(.79,'e45541'),(.62,'fa7852')]:
            strip(-s,s,-s,s,c)
        strip(.45,.63,-.53,.49,'ffae72')
        for k in (-.38,.28):
            strip(k,k+.09,-.63,-.34,'ff8f61')
            strip(k,k+.075,.31,.67,'d54437')
        for w,c in [(6.7,'922336'),(5,'761c30'),(2,'af3441')]:
            path=[ring(theta+a,r+7+depth*(.51+.67*a)) for a in np.linspace(-.132,.13,9)]
            stroke(d,path,c,w)
        if trace>0:
            arc(d,outer+2,theta-.29,.58,'ffe18a',1+3*trace)
    # Depth is a flowing sequence of optical sections. Discs tilt, approach and
    # pass through the focal plane. Centres remain clear of the endothelium.
    planes=[]
    for j in range(7):
        phase=((t-20.8)*.74+j*.438)%1
        angle=2*pi*j/6+.2*sin(t*1.4+j)
        rho=(0 if j==6 else r-16)
        for dt in (0,.5):
            q=(phase+dt)%1
            distance=.45+.55*q
            x,y=ring(angle+.28*(q-.5),rho*(.70+.30*q))
            tilt=.48+.36*sin(3*q+j)
            planes.append((q,x,y,angle+j*.87,tilt,distance))
    for q,x,y,angle,tilt,size in sorted(planes,key=lambda p:min(p[0],1-p[0])):
        fade=1-u(q,0,.21)*u(q,1,.78)
        disc(d,x,y,angle+.33*q,tilt,size,fade*.97)
    terminals(d,t,CY+math.sqrt(outer**2-28**2))
    for x,sg in [(67,-1),(197,1)]:
        for w,c in [(6,'5f2923'),(3,'fff5c9')]:
            stroke(d,[(x,CY-8),(x,CY+8)],c,w)
            stroke(d,[(x,CY),(x+sg*7,CY)],c,w)
    labels=[(20.84,25.93,"muscle",95,113,ring(-1.96,r+7+depth*.58),hx('ffbf93'),"(smooth muscle)")]
    return im,labels


# ---- Direction and overlays ----
TOP=np.minimum(.32+.68*sstep(66,152,YY),1-.25*sstep(396,473,YY))
def view(t):
    if 1.15<=t<1.65:return fingertips(t)
    if t<4.8:
        im=sink(t) if t<2.5 else hand_scan(t) if t<4.33 else fingertips(t)[0]
        if t>=4.11:
            k=u(t,4.11,4.2)*u(t,4.49,4.33)
            im=Image.blend(im,Image.new('RGB',im.size,hx('fffae0')),k)
        return im,[]
    if t<8.8 or 12.8<=t<15.4:
        im,labels=fingertips(t)
        if t<5.2:
            y=round(480*eio((t-4.8)/.4))
            im.paste(fingertips(4.7)[0].crop((0,y,270,480)),(0,y))
            ImageDraw.Draw(im).rectangle((0,y-1,270,y+1),hx('fffada'))
        return im,labels
    if t<10:return soak_sponge(t),[]
    if 15.4<=t<15.84:
        im,labels=dermis(t)
        cut=fingertips(15.36)[0]
        im.paste(cut,mask=Image.fromarray(BAY>u(t,15.4,15.84)))
        return im,labels
    if t<19.43:return dermis(t)
    if t<20.8:return longitudinal(t)
    if t<26.6:return radial(t)
    if t<28.8:return longitudinal(t)
    if t<38.5:return dermis(t)
    if t<39.3:
        im,_=fingertips(t)
        if t>=39.0:
            # Pull out from the surface into the matching index pad.
            b=u(t,39,39.3)
            wide=hand_scan(39.3,mark=t>=39.23)
            pin=lerp2((112,192),PULP,b)
            wide=sample(wide,logz(4.6,1,b),PULP,pin)
            wide.paste(im,mask=Image.fromarray(BAY>u(t,39,39.19)))
            return wide,[]
        return im,[]
    if t<40.24:
        im=hand_scan(t)
        # A garment light, separate from the scan clipped to the skin.
        if t>39.78:
            folds=im.copy()
            loose_cuff(Pen(folds,lambda x,y:(148+3.94*x,397+3.6*y-.15*x)),t)
            im=Image.blend(im,folds,u(t,39.78,39.96))
        return im,[]
    return sink(t),[]

def overlap(a,b):
    return a[0]<b[2] and a[2]>b[0] and a[1]<b[3] and a[3]>b[1]

def frame(t,audit=None):
    im,labels=view(t)
    a=hud_alpha(t)
    portrait=a*u(t,39.07,38.74)
    if 4.8<=t<39:
        if 20.8<=t<26.6:fg_particles(im,t,hx('ffdb93'),xs=(2,12),ys=(326,475))
        im=Image.fromarray((np.asarray(im)*TOP[...,None]).astype(np.uint8))
    if portrait>0:
        widgets=im.copy()
        draw_mini(widgets,t)
        draw_cameo(widgets,t)
        im=Image.blend(im,widgets,portrait)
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
        if target is not None:boxes.append((caption+" point",tuple(target)+tuple(target)))
        if opacity<1:big=Image.blend(big,layer,opacity)
    if audit is not None:
        occupied=[('cameo',(198,81,268,149)),('mini',(4,86,32,130)),('text',(0,0,270,76)),
                  ('UI',(237.5,225,270,400)),('bottom',(0,405,270,480))]
        for name,box in boxes:
            if min(box)<0 or box[2]>270 or box[3]>480:audit.append((t,name,'offscreen',box))
            for label,obstacle in occupied+boxes:
                if label!=name and overlap(box,obstacle):audit.append((t,name,label,box))
    if a>0:
        layer=big if a>=1 else big.copy()
        d=ImageDraw.Draw(layer)
        d.fontmode='1'
        draw_hud(d,t)
        draw_meter(d,t)
        if a<1:big=Image.blend(big,layer,a)
    d=ImageDraw.Draw(big)
    d.fontmode='1'
    draw_captions(d,t)
    return big

