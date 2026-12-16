"""10 Eye floaters. See out/floaters/anatomy_brief.md. The horizontal cut is
a left eye seen from above. Spin the globe, keep the orbit fixed, move the
collagen in globe coordinates. Flip only y from through-pupil view to sky.
"""
import platform as _platform
def _no_wmi(*a): raise OSError("WMI query skipped")
_platform._wmi_query = _no_wmi      # this machine's WMI service hangs; scipy's import asks it for the CPU arch (process-local)
from lib import *
import avatar as AV
from functools import lru_cache
from kit import (YY, XX, BAY, BAYER4, BAYF, lab, grid_world, View, shade4, fg_particles, Cells, speckle, bands)
TOTAL = 45.0

SCN = [("hook",0,4.6), ("still",4.6,8.6), ("threads",8.6,16.6), ("chase",16.6,24.6),
       ("light",24.6,32.6), ("shadow",32.6,36.6), ("end",36.6,44.), ("settle",44.,TOTAL)]
WIPE_IN = {"still","threads","chase","light","shadow"}
WIPE = .4
START = {n:a for n,a,_ in SCN}
YEL = hx('#ffd84a')
MINT = hx('#a3f2d3')
T_FLASH = 4.1
T_SC0,T_SC1 = 2.7,3.85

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


H1 = ["Why does that **squiggle**", "dart away when you look?"]
CAPS = [
    (0,3.8,H1),
    (5.,8.6,["You hold your eyes still.","It keeps **drifting**."]),
    (9.,12.6,["Inside your eye, **clear gel**","sits behind the lens."]),
    (12.6,16.6,["Tiny threads in that gel","can **clump together**."]),
    (17.,20.6,["You glance at the squiggle.","That **stirs the gel**."]),
    (20.6,24.6,["Your eye stops.","The **clump** keeps drifting."]),
    (25.,28.6,["But how can you **see**","what's behind your lens?"]),
    (28.6,32.6,["The clump blocks **some**","of the light coming in."]),
    (33.,36.6,["That squiggle is its **shadow**","on the back of your eye."]),
    (36.6,40.1,["So when you look at it,","you **move** the shadow too."]),
    (40.1,43.7,["One more try.","**Almost...**"]),
    (43.7,46.,H1)]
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
            a = u(t,3.8,3.68) if t < 3.8 else 1.
            if a < 0.06: return
            sz = cap_size(lines); f = font(sz); top = f.getbbox("A")[1]; ch = f.getbbox("A")[3] - top
            for k, s in enumerate(lines):
                y = CAP_GY + k * (ch + 22) - top
                segs = _segs(s); w = sum(f.getlength(p) for p, _ in segs); x = W / 2 - w / 2
                for p, col in segs:
                    c = mix(P['bg'], col, a) if a < 1 else col
                    D.text((x, y), p, font=f, fill=c, stroke_width=7, stroke_fill=P['ink'])
                    x += f.getlength(p)


STAGES = [(4.6,8.6,"REPLAY",MINT),(8.6,16.6,"CLUE 1/3",hx('#abe9b5')),
          (16.6,24.6,"CLUE 2/3",hx('#ff9f79')),(24.6,32.6,"CLUE 3/3",YEL),
          (32.6,36.6,"REVEAL",hx('#ffba77')),(36.6,40.1,"REPLAY",MINT)]
BEATS = [a for name,a,b in SCN[:-1]]
def hud_alpha(t):
    return u(t,4.6,5)*u(t,40,39.4)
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

def draw_meter(D, t):
    a = 1.
    x, y, w, h = 50, 134, 420, 36
    f = font(48); top = f.getbbox("S")[1]
    sm = hx('#ece07a')
    D.text((x, 94 - top), "DRIFT", font=f, fill=mix(P['bg'], sm, a), stroke_width=4, stroke_fill=P['ink'])
    ping = 0.
    D.rectangle([x, y, x + w, y + h], fill=P['ink'], outline=mix(P['bg'], mix(P['dim'], P['white'], ping), a), width=3 + (ping > 0.5))
    fr = drift(t); fw = int((w - 12) * fr)
    if fw > 0:
        c = mix(hx('#a89c28'), hx('#d8cc40'), min(1.0, fr * 1.3))
        D.rectangle([x + 6, y + 6, x + 6 + fw, y + h - 6], fill=mix(P['bg'], c, a))
        D.rectangle([x + 6, y + 6, x + 6 + fw, y + 11], fill=mix(P['bg'], mix(c, (255, 255, 255), 0.4), a))
    for k in range(1, 4): D.line([x + w * k / 4, y + h - 10, x + w * k / 4, y + h - 4], fill=mix(P['bg'], P['dim'], a), width=3)

MINI_ICON = AV.mini_icon("A",0.,False)
MK = tuple(round(q+r) for q,r in zip(AV.mini_xy(*AV.ANCHORS["eye_r"]),(1.5,.4)))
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

CAMEOS = [(4.6,"neutral"),(5.12,"glance"),(5.45,"glance_worry"),(6.8,"bored"),
          (8.6,"curious"),(11.7,"puzzled"),(14.75,"surprised"),(16.6,"neutral"),
          (17.45,"glance"),(19.6,"glance_worry"),(21.6,"bored"),(23.4,"glance_worry"),
          (24.6,"puzzled"),(27.4,"curious"),(30.6,"surprised"),(34.68,"smile"),
          (36.6,"neutral"),(36.92,"glance"),(37.72,"glance_worry"),(38.42,"smile")]

def draw_cameo(im,t):
    expr = next(e for ts,e in reversed(CAMEOS) if ts<=t)
    if AV.idle_blink(t,3.7,.10,.28) and expr in ('neutral','curious','puzzled'): expr='blink'
    if t>=38.6: return
    a = AV.avatar_sprite("A",expr)
    x0,y0,x1,y1 = CAMEO_BOX
    bob = round(u(t,12.5,14.8)*u(t,16.75,16.45)*3 + u(t,34.7,34.85)*u(t,35.1,34.9)*2)
    c = Image.new('RGB',(68,66),hx('201b20'))
    sl = np.s_[91+bob:157+bob,102:170]
    c.paste(Image.fromarray(a.rgb[sl]),(0,0),Image.fromarray(a.body[sl]))
    if expr.startswith("glance") or (21.6<=t<23.4):
        for x in (23,43): side_eye(c,x,38-bob,1)
    ImageDraw.Draw(c).rounded_rectangle((0,0,67,65),7,outline=hx('ce9f76'))
    mask = Image.new("L",c.size)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,67,65),7,255)
    im.paste(c,(x0,y0),mask)

STILL_MOVE=(4.95,8.39)
REPLAY_MOVE=(37.,38.37)
COAST=(18.15,24.48)
FACE_MOVE=(34.75,35.8)
SKY_MOVE=(35.8,36.6)

def drift(t):
    # Normalised derivative of smoothstep. The bar and the visible object
    # share the same motion interval even when the camera cuts or zooms.
    for a,b in (STILL_MOVE,COAST,FACE_MOVE,SKY_MOVE,REPLAY_MOVE):
        if a<=t<=b:
            k=(t-a)/(b-a)
            return 4*k*(1-k)*(.36 if a in (34.75,35.8) else .97)
    return 0.

# Normalized sky silhouette. Use a single control polygon for every projection.
BEND = [(-1,.16),(-.76,.08),(-.55,-.27),(-.32,-.37),(-.13,-.22),
        (.09,.24),(.32,.32),(.69,.04),(.9,-.05),(.97,.11),(.76,.26)]
CURVE = smooth_path(BEND,9).pts

def bend(x,y,s,flip=1):
    return [(x+dx*s,y+dy*s*flip) for dx,dy in CURVE]

def footprint(im,x,y,s,flip=1):
    # Quantised feather, broad penumbra, translucent core.
    m = Image.new("L",im.size)
    d = ImageDraw.Draw(m)
    path = bend(x,y,s,flip)
    for w,a in ((.37,21),(.3,49),(.24,88),(.19,134),(.13,184),(.073,145)):
        width=max(1,round(w*s))
        d.line(path,fill=a,width=width,joint="curve")
        r=(width-1)/2
        for px,py in path: d.ellipse((px-r,py-r,px+r,py+r),a)
    im.paste(hx('302826') if flip<0 else hx('353641'),(0,0,*im.size),m)

@lru_cache(12)
def sky_base(w,h):
    y,x=np.mgrid[0:h,0:w]
    k=np.clip(.90*y/h+.12*x/w,0,1)
    k=np.floor(k*19+BAYER4[y%4,x%4])/19
    return Image.fromarray((np.array([95,182,240])+k[...,None]*[123,60,14]).astype('uint8'))

def sky(im,box,x,y,s,ticks=True):
    l,b,r,h=box
    w,h=r-l,h-b
    p=sky_base(w,h).copy()
    footprint(p,x-l,y-b,s)
    d=ImageDraw.Draw(p)
    if ticks:
        for y0,sg in ((2,1),(h-3,-1)):
            d.line([(w//2,y0),(w//2,y0+sg*max(3,h//11))],fill=hx('f4fcff'),width=2)
        for x0,sg in ((2,1),(w-3,-1)):
            d.line([(x0,h//2),(x0+sg*max(3,h//11),h//2)],fill=hx('f4fcff'),width=2)
    d.rectangle((0,0,w-1,h-1),outline=hx('e0fff5'),width=2)
    ImageDraw.Draw(im).rectangle((l-2,b-2,r+1,h+b+1),fill=P['ink'])
    im.paste(p,(l,b))

def side_eye(im,x,y,z):
    # Keep the stock gaze, expose two pixels of sclera on the trailing side.
    d=ImageDraw.Draw(im)
    for dy,row in enumerate([".kkk.","kwkkk","kwkwk","kkkwk","ktkwk","tttkk",".kkk."]):
        for dx,c in enumerate(row):
            if c=='.': continue
            i,j=round(x+(dx-2)*z),round(y+(dy-3)*z)
            d.rectangle([i,j,i+max(0,round(z)-1),j+max(0,round(z)-1)],
                        fill={'k':hx('21181c'),'t':hx('30beb2'),'w':hx('fff7dc')}[c])

LEFT_SOCKET=AV.ANCHORS['eye_r']
CROWN,NECK=83,169.95

def head_camera(t):
    # The cutaway's centre in section() at the end of the replay is (139.7,203.34).
    # Return on the very same anchor as the scanner, with room above the tuft.
    if t<6:
        p=u(t,2.94,3.75)
        dive=u(t,3.8,4.52)
        z=logz(lerp(.72,2.16,p),9,dive)
        x=lerp(lerp(114.48,140,p),135,dive)
        y=lerp(lerp(126.08,196,p),240,dive)
    else:
        p=u(t,38.7,39.98)
        z=lerp(2.45,.72,p)
        x=lerp(139.7,114.48,p)
        y=lerp(203.34,126.08,p)
    c=(LEFT_SOCKET[0]+(135-x)/z,LEFT_SOCKET[1]+(240-y)/z)
    return z,c

def scan_head(im,v,scan,t,body):
    # Intersect the scan with the avatar silhouette. Only bare neck is admitted
    # below the chin, so even the top edge of the hood keeps its original pixels.
    rgb=np.asarray(im)
    skin=(rgb[...,0]>rgb[...,1])&(rgb[...,0]>rgb[...,2])
    area=body & ((v.WY<155) | ((abs(v.WX-135)<7.5)&skin&(v.WY<NECK)))
    head=Image.new('RGB',im.size,hx('371d19'))
    d=ImageDraw.Draw(head)
    def line(pts,c,w): stroke(d,v.P(pts),c,v.z*w)
    def oval_at(x,y,w,h,c): oval(d,*v.T((x,y)),w*v.z,h*v.z,c)
    def shape(pts,c): d.polygon(v.P(pts),hx(c))

    # Cervical vertebrae behind warm soft tissue.
    for j in range(4):
        y=155+4*j
        shape([(131,y),(139,y),(140,y+2),(137,y+3),(133,y+3),(130,y+2)],'8b5936')
        line([(132,y+1),(138,y+1)],'d6ac79',1)
    for x in (129,141): line([(x,150),(x,170)],'a94531',1.2)
    for w,h,c in [(24,27,'7b543b'),(22.7,25.7,'cda572'),(21,24,'aa7754'),(19.5,22,'744634')]:
        oval_at(135,122,w,h,c)
    shape([(114,128),(119,146),(129,155),(141,155),(151,146),(156,128)],'89583c')
    line([(115,133),(121,145),(130,153),(140,153),(149,145),(155,133)],'c29a6a',1.7)
    line([(118,112),(122,106),(132,101),(139,101)],'dfc18b',1)
    shape([(135,130),(131,140),(133,142),(135,141),(137,142),(139,140)],'492523')
    # Maxilla and scalloped cheek edges around the nasal opening.
    line([(129,147),(135,146.5),(141,147)],'4a2b20',1)
    for sign in (-1,1):
        def cheek(path): return [(135+dx*sign,dy) for dx,dy in path]
        shape(cheek([(8,139),(16,136),(18,132),(17,139),(8,144)]),'6a392b')
        line(cheek([(5,142),(7,139),(16,136),(18,133)]),'dea875',1.3)
        line(cheek([(9,145),(8,147),(6,149)]),'bd8858',1.2)
        line(cheek([(3,118),(7,116),(13,117),(19,121)]),'d5a369',1.5)
        line(cheek([(17,113),(19,119),(19,125)]),'81533a',1.2)
    for x in (126,144):
        on=x==144
        for w,h,c in [(9.4,9.8,'f4d291'),(8.1,8.7,'622d21'),(7.5,7.7,'a96632')]:
            oval_at(x,129,w,h,c if on else mix(hx(c),hx('41251c'),.32))
        for sg in (-1,1):
            line([(x+sg*7,128),(x+sg*5,130)],'db6650',3)
            line([(x+1,129+sg*8),(x,129+sg*4)],'e98452',2.2)
        for w,h,c in [(6.1,6.4,'5e2c21'),(5.5,5.6,'ffdeb0'),(4.7,4.9,'fff5d2')]:
            oval_at(x,129,w,h,c if on else mix(hx(c),hx('5a2f20'),.38))
        for w,c in [(3.85,'1b4234'),(3.22,'329e85'),(2.04,'1b1713')]:
            oval_at(x-1,129,w,w,c)
        oval_at(x-2,127.7,.8,.8,'fffce9')
    show=area & (v.WY+1.5*BAY<=scan)
    im.paste(head,(0,0),Image.fromarray(show))
    d=ImageDraw.Draw(im)
    if scan<NECK:
        # Clip the scanner at the base of the neck, including its halo.
        for width,c in ((4,'834f25'),(2,'f8bb47'),(1,'fff6bf')):
            half=30-24*u(scan,148,163)
            x1,y=v.T((135-half,scan))
            x2,limit=v.T((135+half,NECK))
            d.rectangle((x1,y-width+1,x2,min(y+width-1,limit)),hx(c))
    lock=u(scan,131,145)*u(t,4.44,4.08) if t<6 else u(scan,131,145)
    if lock>0:
        px,py=v.T(LEFT_SOCKET)
        r=v.z*(11+3*(1-lock)+.52*throb_at(t))
        for i in range(8):
            start=i*45+t*46
            d.arc((px-r,py-r,px+r,py+r),start,start+31,YEL,max(1,round(v.z*.98)))

def body_view(t,expr,scan,z,c):
    v=View(z,c)
    cx,cy,sc=AV.anchor_from_cam(z,c)
    base=grid_world(z,c)
    b=.16*math.sin(t*2.6)**2 if .05<t<43.55 else 0.
    lay=AV.avatar_layers(cx,cy,sc,expr,b)
    im=base.copy()
    im.paste(lay.front,(0,0),lay.front)
    if expr.startswith("glance") and z<1:
        for ex in (125,145):
            xx,yy=v.T((ex,129))
            d=ImageDraw.Draw(im)
            xx,yy=round(xx),round(yy)
            d.rectangle((xx-2,yy-2,xx+2,yy+2),fill=hx('21181c'))
            d.rectangle((xx+1,yy-1,xx+1,yy+1),fill=hx('fff7dc'))
            d.point((xx-1,yy-1),fill=P['white'])
            d.line((xx-2,yy+1,xx-1,yy+1),fill=hx('30beb2'))
    if scan>CROWN: scan_head(im,v,scan,t,lay.body)
    return im

def exterior(t):
    if t>=44: t=0.
    hook=t<6
    expr = next(e for k,e in reversed([(0,'neutral'),(.5,'glance'),(1.2,'glance_worry'),
        (38,'smile'),(40.1,'curious'),(40.8,'bored'),(41.7,'glance'),(42.22,'glance_worry'),
        (43.2,'blink'),(43.32,'neutral')]) if t>=k)
    scan=lerp(CROWN,NECK,u(t,2.7,4.1) if hook else u(t,40.,38.7))
    z,c=head_camera(t)
    im=body_view(t,expr,scan,z,c)
    d=ImageDraw.Draw(im)
    if (1.22<t<1.76 or 42.23<t<42.78):
        for i in range(3):
            d.line([(82,108+i*7),(74,104+i*10)],fill=YEL,width=2)
    if 4.1<=t<4.44:
        im=Image.blend(im,Image.new('RGB',im.size,'white'),u(t,4.44,4.135))
    if t<3.08 or t>39.74:
        x,y=keyed([(0,188,128),(.52,183,126),(1.24,206,123),(2.2,221,127),(3.1,229,128),
                   (39.3,229,128),(41.65,195,125),(42.17,220,126),(42.73,227,129),
                   (43.7,188,128)],t)
        offset=round(142*(u(t,2.72,3.08) if hook else u(t,40.,39.74)))
        sky(im,(136+offset,94,261+offset,158),x+offset,y,24)
    return im


# Front eye and orbit. The upper lid clips iris and sclera together.
def stroke(d,pts,col,w=1):
    d.line(pts,fill=hx(col) if isinstance(col,str) else col,width=max(1,round(w)),joint='curve')

def curve(d,pts,col,w=1): stroke(d,smooth_path(pts,7).pts,col,w)
def oval(d,x,y,r,h,col):
    d.ellipse((x-r,y-h,x+r,y+h),fill=hx(col) if isinstance(col,str) else col)

@lru_cache(None)
def orbit():
    # World coordinates -190..190 by -300..300. A fixed fatty socket between two bony ledges.
    yy,xx=np.mgrid[-300:300,-190:190]
    a=np.empty((*xx.shape,3),np.uint8)
    dep=np.abs(yy+.12*xx)-.18*xx+np.sin(.04*xx)*6
    c=Cells(xx,yy,1,(12,10),25)
    c.paint(a,xx==xx,ramp('482521','663624','834b2d','a5633b','b47c4c'))
    for m,col in [(dep>146,'522220'),(dep>149,'826044'),(dep>152,'bd9167'),(dep>154,'cda57b'),
                  (dep>163,'86543c'),(dep>174,'9b7352'),(dep>180,'c09b72')]: a[m]=hx(col)
    m=(dep>162)&(dep<175)
    a[m&(c.gap<.24)]=hx('b78b61')
    a[m&(c.gap>.58)]=hx('593927')
    b=Cells(xx+yy*.32,yy+np.sin(xx*.07)*4,1,(19,7),37)
    b.paint(a,dep>186,ramp('3b1619','692825','883631','994739','b0644a'))
    im=Image.fromarray(a)
    d=ImageDraw.Draw(im)
    for sg in (-1,1):
        for i in range(3):
            path=[(j,300+sg*(135+36*i+18*math.sin(j*.022+i))) for j in range(0,390,9)]
            for w,col in ((8,'441619'),(6,'8e2831'),(3,'bd5041'),(1,'f58b65')): stroke(d,path,col,w)
    return im

def front(t):
    turn=u(t,8.12,8.93)
    x,y=130,211
    im=orbit().crop((55,85,325,565))
    d=ImageDraw.Draw(im)
    for r,col in [(125,'5f3324'),(121,'d1a67a'),(116,'f7d59e'),(112,'875233')]:
        oval(d,x,y,r,r*.93,col)
    for r,col in [(101,'70332e'),(98,'bd8864'),(94,'dfbc97'),(89,'fff3d3')]:
        oval(d,x,y,r,r,col)
    for sg in (-1,1):
        for n in (0,1):
            for off in range(-13,14,2):
                k=abs(off)
                col=['c44b40','df6b52','eb8562','b94b36'][(off+15)//2%4] if k<12 else '6b3026'
                ab=[(x+sg*xx,y+off+dy) for xx,dy in ((106,10),(94,3),(72,0))]
                if n: ab=[(x+off+dy,y+sg*xx) for xx,dy in ((99,10),(89,3),(76,0))]
                curve(d,ab,col,3)
    # Recede toward the nasal rim in the turn to the overhead cut.
    center=x-24*u(t,4.86,5.2)-57*turn
    rr=38*(1-.54*turn)
    for r,col in [(1.07,'372426'),(1,'133935'),(.93,'19544c'),(.82,'2fb3a8'),(.61,'6ad7bb')]:
        oval(d,center,y,rr*r,38*r,col)
    for i in range(146):
        a=i*2.4
        r=.49+.25*math.sin(i*7.4)**2
        stroke(d,[(center+rr*k*math.cos(a),y+38*k*math.sin(a)) for k in (r,.78+.16*math.cos(i)**2)],
               ['2a7e6b','1c655d','6dd8b7','b4ecd2'][i%4],1)
    oval(d,center,y,.46*rr,18,'13201f')
    oval(d,center-rr*.37,y-14,5,5,'fffef4')
    curve(d,[(center+8,y+28),(center+16,y+24),(center+22,y+17)],'dffbe4',2)
    if turn<1:
        a=np.zeros((LH,LW,3),np.uint8)
        shade4(a,XX>=0,ramp('663027','a55440','ce7658','e89c70','f6bd8b'),
               .77-.54*np.exp(-((YY-193)**2/3500+(XX-156)**2/15700))+.18*np.cos(XX*.035),False)
        skin=Image.fromarray(a)
        g=ImageDraw.Draw(skin)
        for w,col in [(13,'a76144'),(7,'f8be89')]:
            curve(g,[(11,132),(22,172),(23,226),(7,270),(-12,293)],col,w)
        curve(g,[(40,149),(81,130),(160,119),(207,124),(247,146)],'502620',13)
        curve(g,[(40,145),(85,126),(159,116),(207,122),(247,145)],'271820',9)
        for i in range(16):
            curve(g,[(43+i*11,145-22*math.sin(i*.19)),(54+i*11,138-21*math.sin(i*.19)),(63+i*11,136-20*math.sin(i*.19))],'55302a',2)
        top=[(40,220),(66,201),(110,179),(166,181),(197,192),(224,204)]
        low=[(40,220),(61,220),(94,237),(148,243),(190,231),(224,204)]
        curve(g,[(xx,yy-15) for xx,yy in top[1:]],'9b5137',3)
        curve(g,[(xx,yy+11) for xx,yy in low[1:-1]],'ffd7a3',4)
        curve(g,[(xx,yy+18) for xx,yy in low[1:-1]],'c77356',2)
        mask=Image.new('L',im.size)
        ImageDraw.Draw(mask).polygon(smooth_path(top).pts+smooth_path(low).pts[::-1],fill=255)
        skin.paste(im,(0,0),mask)
        g.polygon([(39,220),(56,209),(62,216),(62,221)],fill=hx('d97869'))
        for w,col in [(7,'753829'),(3,'e69870')]: curve(g,low,col,w)
        for w,col in [(9,'844331'),(6,'301921')]: curve(g,top,col,w)
        for j in range(4): stroke(g,[(195+j*7,192+3*j),(204+9*j,184+3*j)],'301921',3)
        m=(BAYF<turn)
        skin.paste(im,(0,0),Image.fromarray(m))
        im=skin
    if t<8.36:
        f=u(t,*STILL_MOVE)
        sky(im,(24,299,232,390),69+113*f,345-5*math.sin(f*math.pi),37)
    return im

# Three independently transformed spaces: orbit, globe and a moving sheaf of fibres.
def rot(p,a):
    x,y=p
    return (x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a))

class Section:
    def __init__(self,z,center,angle):
        self.z,self.angle=z,angle
        self.ox,self.oy=135-center[0]*z,240-center[1]*z
    def world(self,x,y): return self.ox+self.z*x,self.oy+self.z*y
    def T(self,x,y): return self.world(*rot((x,y),self.angle))
    def warp(self,im,scale,angle=0):
        c,s=scale/self.z*math.cos(angle),scale/self.z*math.sin(angle)
        return im.transform((LW,LH),Image.Transform.AFFINE,
            (c,s,im.width/2-c*self.ox-s*self.oy,-s,c,im.height/2+s*self.ox-c*self.oy),
            Image.Resampling.NEAREST,fillcolor=(60,27,24,255) if im.mode=='RGB' else 0)

@lru_cache(None)
def globe():
    # Three pixels per world unit. Keep every curved boundary in eye coordinates.
    n=360
    yy,xx=np.mgrid[-n:n,-n:n]/3
    radius=np.hypot(xx,yy)
    a=np.zeros((*xx.shape,4),np.uint8)
    def fill(m,c):
        a[m]=(*hx(c),255)
    def arc(r,c): fill((radius<r)&(xx>=-81),c)
    for r,c in [(97,'421c16'),(95.6,'b38861'),(94.7,'e2c59a'),(92,'f9e7c2'),(91,'bc956d'),
                (90,'491723'),(88.4,'8b2227'),(86.2,'47191e'),(85,'d4513a'),(84,'ef9264'),
                (82.3,'ffc486'),(81.4,'24473b')]: arc(r,c)
    th=np.arctan2(yy,xx)
    fill((radius>86.5)&(radius<89.3)&(np.sin(th*68)>.12)&(xx>-80),'cf4941')
    fill((radius>83)&(radius<84)&(np.cos(th*156)>.2)&(xx>-80),'ffde9a')
    inner=(radius<81.5)&(xx>=-81)
    # Low-contrast bands suggest a clear chamber, with the darkest values at depth.
    ripple=np.sin(.09*xx+.036*yy)+np.cos(.07*yy-.05*xx)
    k=np.clip((radius/84)**3-.0025*yy+.044*ripple,0,1)
    lut=np.array([mix(hx('142924'),hx('4c8066'),i/13) for i in range(14)],np.uint8)
    a[inner,:3]=lut[np.floor(13*k[inner]).astype(int)]
    rho=((xx+37)/71)**2+(yy/67)**2
    for r,c in [(1.07,'344f40'),(1.036,'cbf9d6'),(.987,'6db396'),(.95,'26483d'),(.90,'396454')]:
        fill((xx<-78)&(rho<r),c)
    fill((xx<-63)&(xx>=-81)&(abs(yy)<51),'396454')
    im=Image.fromarray(a)
    d=ImageDraw.Draw(im)
    Q=lambda x,y: (n+x*3,n+y*3)
    def ln(path,c,w): curve(d,[Q(*p) for p in path],c,w*3)
    def poly(path,c): d.polygon([Q(*p) for p in path],fill=hx(c))
    for sg in (1,-1):
        def M(path): return [(x,sg*y) for x,y in path]
        poly(M([(-81,51),(-74,61),(-48,73),(-61,56),(-69,47),(-78,44)]),'662725')
        for i in range(9):
            x,y=-75+i*2.7,50+i*2.36
            ln(M([(x-2,y+2),(x,y),(x+3,y-4-i*.3)]),'8e342a',4.5)
            ln(M([(x-2,y+2),(x,y),(x+3,y-4-i*.3)]),'d96947',2)
            ln(M([(x+3,y-4-i*.3),(-63+i*1.7,37+3*math.sin(i*.4))]),'d0c594',.64)
        # Iris cut edges leave an unpainted central pupil.
        for w,c in [(6,'172c26'),(4,'20745f'),(1.6,'4bc2a0')]:
            ln(M([(-77,49),(-77,40),(-76,30),(-75,17)]),c,w)
        for j in range(6): ln(M([(-79,45-5*j),(-76,42-5*j)]),'246254',1.3)
        for j in (0,1):
            ln(M([(-97-j*3,22),(-94-j*3,29),(-89-j*3,35)]),'c1ffe2',1.4-j*.5)
        ln(M([(-37,62),(-10,73),(17,71),(43,60)]),'689778',.62)
        ln(M([(-32,68),(-11,76),(15,75)]),'97bd89',.6)
    # Biconvex crystalline lens with concentric lamellae and a heavier posterior curve.
    for i,(w,c) in enumerate([(16,'194434'),(15,'dbfee1'),(13.7,'81bea3'),(12.5,'4d856f'),
                              (10.8,'669c7a'),(10,'5a8c72'),(8.4,'79ab86'),(7.7,'76a383')]):
        x,y=Q(-57,0)
        oval(d,x,y,3*w,3*(40-i*2),c)
    ln([(-62,-32),(-67,-23),(-69,-14)],'f4ffdd',1.8)
    ln([(-46,8),(-48,21),(-51,27)],'d8ffcf',1.3)
    # Short fixed fork on the retina, used as the motion reference during coast.
    for y in (11,16):
        ln([(83,2),(81,8),(79,y),(78,23),(76,29)],'652021',2.4)
        ln([(83,2),(81,8),(79,y),(78,23),(76,29)],'d65639',1)
    ln([(80,11),(76,14),(74,20)],'cc4533',1)
    return im


def socket(v,t):
    im=v.warp(orbit(),1)
    d=ImageDraw.Draw(im)
    # Clear anterior opening between the eyelids. No orbital fat across the pupil.
    d.polygon([v.world(x,y) for x,y in [(-250,-103),(-74,-46),(-74,46),(-250,103)]],fill=hx('29231f'))
    for sg in (-1,1):
        p=[v.world(170,sg*63),v.world(86,sg*97),v.world(11,sg*109),v.T(-35,sg*95),v.T(-60,sg*73)]
        for w,c in ((22,'521f1d'),(19,'99322d'),(14,'c04b39'),(8,'db7153')):
            curve(d,p,c,w*v.z)
        for j in (-7,-4,1,5):
            curve(d,[(x,y+j*v.z) for x,y in p],'8a3625',v.z*.8)
    nerve=[v.T(88,-21),v.T(106,-23),v.world(135,-31),v.world(160,-34),v.world(190,-18)]
    for w,c in [(27,'5b3021'),(24,'ba8960'),(21,'e7c78f'),(18,'936639')]: curve(d,nerve,c,w*v.z)
    for j in range(-8,9,3):
        curve(d,[(x,y+j*v.z) for x,y in nerve],'f8d995',1.7*v.z)
    # Red cells travel within two larger vessels in orbital tissue.
    for sg in (-1,1):
        p=[v.world(j,sg*(138+15*math.sin((j+190)*.026))) for j in range(-180,181,5)]
        for w,c in ((10,'52181a'),(8,'c45646'),(6,'742328')): stroke(d,p,c,w*v.z)
        for j in range(18):
            xx=(j*18+sg*t*22)%324-162
            x,y=v.world(xx,sg*(138+15*math.sin((xx+190)*.026)))
            oval(d,x,y,v.z*2.5,v.z*1.8,'e7624e')
            oval(d,x,y,v.z,v.z*.6,'9c2828')
    eye=v.warp(globe(),3,v.angle)
    im.paste(eye,(0,0),eye)
    return im

# The first curve begins at the loose end of the existing aggregate.
def fibres(im,v,t,cy,focus):
    d=ImageDraw.Draw(im)
    rng=random.Random(611)
    x0=30
    def T(x,y): return v.T(x0+x,cy+y)
    for i in range(68):
        x=rng.uniform(-75,27)
        y=rng.uniform(-65,47)
        a=rng.uniform(0,6.28)
        p=[]
        for j in range(-4,5):
            dx=x+j*5*math.cos(a)+2*math.sin(j*.7+i)
            dy=y+j*5*math.sin(a)+1.5*math.cos(j*.72-i)
            if (x0+dx)**2+(cy+dy)**2<75**2 and x0+dx>-35: p.append(T(dx,dy))
        if len(p)<3: continue
        col=mix(hx('2a4940'),hx('9eaf83'),(.09+.65*focus)*(i%6)/6)
        curve(d,p,col)
    for j in range(5):
        p=[(-63,-44+19*j),(-45,-30+j*12),(-34,-12+j*6),(-26,-1+j*2),(-21,3+j*.3)]
        col=mix(hx('456752'),hx('e9cc8c'),focus*(.62+.07*j))
        curve(d,[T(*q) for q in p],col,.39*v.z)
        if focus:
            pts=smooth_path(p).pts
            end=int(len(pts)*u(t,13.1+.17*j,14.95+.12*j))
            if end>2: stroke(d,[T(*q) for q in pts[max(0,end-14):end]],'fff4b1',1.7)
    pts=[T(x*21,y*21) for x,y in CURVE]
    # A transparent outer haze, thinner overlapping warm strands and tiny highlights.
    halo=im.copy()
    stroke(ImageDraw.Draw(halo),pts,'edc985',v.z*7.5)
    im.paste(Image.blend(im,halo,.21))
    d=ImageDraw.Draw(im)
    for j in range(6):
        a=j*.93
        p=[(x+v.z*1.8*math.cos(k*.11+a),y+v.z*1.56*math.sin(k*.14+a)) for k,(x,y) in enumerate(pts)]
        stroke(d,p,['9a753f','bc8746','edb755','d49b4a','ffe39c','fff3bd'][j],v.z*.69)
    if focus:
        k=int(u(t,14.72,16.24)*len(pts))
        if 0<k<len(pts):
            stroke(d,pts[max(0,k-8):k+2],'fffeda',v.z*1.5)
            x,y=pts[k]
            stroke(d,[(x,y-6),(x,y+6)],'fffec6')
            stroke(d,[(x-4,y),(x+4,y)],'fffec6')
    return pts

def rays(im,v,t,cy,replay):
    d=ImageDraw.Draw(im)
    # Three nearby object directions. Different heights through the pupil converge
    # on the same retinal point for each direction. Only intersecting paths weaken.
    goal=cy*1.49
    advance=1 if replay else val(t,(26.7,0),(28.55,.44),(29.9,.73),(31.36,1))
    if not advance: return None
    target=None
    for j in (-1,1,0):
        # Chief ray through the optical centre, intersecting a spherical wall.
        slope=(cy+j*12)/89
        a=1+slope**2
        xe=(-59*slope**2+math.sqrt(81**2*a-59**2*slope**2))/a
        yend=slope*(xe+59)
        if j==0: goal=yend
        for h in (-9,0,9):
            yp=h
            cor=h*1.36-slope*24
            cp=-37-71*math.sqrt(1-(cor/67)**2)
            yl=h+slope*14
            yp2=yl+(yend-yl)*75/(xe+45)
            knots=[(-148,cor+(-148-cp)*slope),(cp,cor),(-76,yp),(-68,h+slope*4),(-45,yl),(30,yp2),(xe,yend)]
            path=Path([v.T(*q) for q in knots])
            if j==1 and h==-9: target=v.T(cp-9,cor-9*slope)
            cut=path.L*advance
            for k,(a,b) in enumerate(zip(path.pts,path.pts[1:])):
                dist=sum(path.seg[:k])
                if dist>=cut: break
                passed=(j==0 and k==5)
                b=path.at(cut) if cut<dist+path.seg[k] else b
                ray='997c49' if passed else ('fffac2' if j==0 else 'f4c454')
                if replay: ray='877945' if passed else ('e8c876' if j==0 else 'b6934a')
                stroke(d,[a,b],ray,
                       2 if not passed and j==0 and v.z>2 else 1)
            for k in range(0 if replay else 3):
                i=((t*1.14+k/3)%1)*path.L
                if i<cut and (j!=0 or i<sum(path.seg[:5])):
                    stroke(d,[path.at(i),path.at(min(i+4,cut))],'fffede',2)
    if replay:
        # Emphasise the sensory lining at this zoom. Keep the vessel fork
        # pinned in globe coordinates while the dim footprint travels past it.
        old=np.asarray(im)
        def arc(r,start,end,col,w):
            stroke(d,[v.T(r*math.cos(q),r*math.sin(q)) for q in np.linspace(start,end,58)],col,w)
        for r,col,w in [(80,'ae5336',11),(79,'ffc880',8),(80,'ef8145',4),(83,'f4b05f',2)]:
            arc(r,-.30,.96,col,w)
        for q in np.arange(-.30,.96,.043):
            stroke(d,[v.T(r*math.cos(q),r*math.sin(q)) for r in (77.8,82.1)],'e18b48')
        # Feather the ends of the enlarged sensory strip into the normal lining.
        # The fixed fork splits just outside the footprint near the sensor band.
        for path in [[(88,5),(87,13),(85,20),(82,29),(80,36)],
                     [(85,20),(82,22),(80,23),(77,26)]]:
            curve(d,[v.T(x,y) for x,y in path],'55131a',4)
            curve(d,[v.T(x,y) for x,y in path],'ec452b',2)
        # Step the penumbra, and darken existing colours rather than painting
        # a solid dark mark, so the wall remains visible beneath it.
        dx,dy=(XX-v.ox)/v.z,(YY-v.oy)/v.z
        radius=np.hypot(dx,dy)
        theta=np.arctan2(dy,dx)-v.angle
        gap=np.abs(theta-math.asin(goal/81))
        alpha=sstep(71,76,radius)*(1-sstep(83,87,radius))*(1-sstep(.094,.265,gap))
        edge_alpha=sstep(-.3,-.12,theta)*(1-sstep(.73,.96,theta))
        a=old+(np.array(im,dtype=float)-old)*edge_alpha[...,None]
        a=(a*(1-.83*np.round(alpha*9)/9)[...,None]).astype('uint8')
        im.paste(Image.fromarray(a))
    return target

def replay_curl(t):
    f=u(t,*REPLAY_MOVE)
    return 78+101*f,358-4*math.sin(f*math.pi),36

def section(t,scene):
    # Camera locking starts exactly when the globe stops. The vessel fork and
    # lens edge remain fixed until the end of that shot.
    replay=scene=='end'
    if scene=='threads':
        z,c=cam_keys([(8.6,1.01,-6,-5),(10.65,1.08,-6,-5),(11.65,1.96,-5,-3),
                      (12.95,2.56,16,4),(14.4,2.75,19,5),(15.85,3.69,28,4)],t)
        a,cy=.0,4
    elif scene=='chase':
        z,c=cam_keys([(17,1.04,-6,-5),(19,1.12,-6,-5),(20.8,1.73,20,15)],t)
        a=.235*u(t,17.4,20.8)
        # Continuous relative velocity through the stop.
        cy=4+20*u(t,*COAST)
    elif scene=='light':
        z,c=cam_keys([(24.6,1.96,5,16),(26.65,1.96,5,16),(28.2,1.32,-23,10),
                      (29.6,1.32,-23,10)],t)
        if t>29.6:
            push=u(t,29.6,31.08)
            z=logz(1.32,3.98,push)
            c=(30-lerp(69.96,5.1,push)/z,24-lerp(18.48,1.6,push)/z)
        a,cy=0,24
    else:
        z,c=.94,(-5,39)
        a=.205*u(t,36.88,37.48)
        cy=4+20*u(t,*REPLAY_MOVE)
    v=Section(z,c,a)
    im=socket(v,t)
    light=rays(im,v,t,cy,replay) if scene in ('light','end') else None
    focus=u(t,11.7,12.9) if scene=='threads' else 0
    pts=fibres(im,v,t,cy,focus)
    if replay:
        sky(im,(22,321,232,397),*replay_curl(t))
    return im,dict(clump=pts[58],light=light,thread=pts[23],gel=v.T(13,-26))


# Retina, from the vitreous on the left to the choroid on the right.
def edge(y): return 41.-(y-240.)**2/2120.
def rc(x,y): return (x+edge(y),y)

@lru_cache(None)
def retina():
    a=np.empty((LH,LW,3),np.uint8)
    x=XX-edge(YY)
    gel,axons,gang,ipl,inner,opl,outer,receptors,pigment,bed=bands(
        x,[-100,0,9,44,74,105,126,157,184,195,320])
    for m,c in zip((gel,axons,gang,ipl,inner,opl,outer,receptors,pigment,bed),
                   ('28483b','88422d','783128','762529','823321','75221d','7f341c','61281a','4b1914','52191c')):
        a[m]=hx(c)
    rng=random.Random(462)
    # Dissimilar cell sizes, off-center nuclei, sites of concentrated pigment.
    dots=speckle(x,YY,2.3,70,.56,.24)
    for m,size,seed,colors,nuc in [
            (gang,(20,23),64,('81311f','ad5731','da7447','f29259','ffc982'),'863029'),
            (inner,(12,15),72,('73221d','ae4e24','d07130','f59545','ffc966'),'923621'),
            (outer,(8,9),61,('661b18','a84e24','da722e','ed9043','ffc45e'),'983620'),
            (pigment,(11,14),96,('341410','502116','743112','904627','b56430'),'451c16'),
            (bed,(11,15),84,('3f1114','571118','7a2520','8b2727','a5432a'),'501218')]:
        c=Cells(x,YY,1,size,seed,.54)
        c.paint(a,m,ramp(*colors))
        n,q,dx,dy=c.nucleus(off=(-.19,.08),r=(.55,.58),lump=.26)
        n&=m&c.inside(.1)
        a[n]=hx(nuc)
        a[n & (dx<-.16)&(dy<.16)]=mix(hx(nuc),hx('ffb260'),.28)
        a[n & dots]=mix(hx(nuc),hx('36100e'),.6)
    a[pigment&dots]=hx('32100b')
    im=Image.fromarray(a)
    d=ImageDraw.Draw(im)
    def line(pts,c,w=1): stroke(d,[rc(*p) for p in pts],c,w)
    # The two plexiform networks. Fine branching fills the gaps between the relays.
    for start,end in [(39,76),(105,129)]:
        for j in range(180):
            y=rng.uniform(-4,484)
            off=rng.uniform(-15,15)
            x0=rng.uniform(start,end-8)
            x1=min(end,x0+rng.uniform(9,23))
            c=rng.choice(['bc5735','aa3f35','db7857','e78c56','753121'])
            stem=[(x0,y),(x0+4,y+off*.1),(x1-3,y+off*.8),(x1,y+off)]
            line(stem,c)
            line([stem[2],(x1-2,y+off*.4),(x1+1,y+off*.4-2)],c)
            if j%4==0: oval(d,*rc(x1,y+off),1.3,1.3,'ffa569')
    # Ganglion axons converge toward the inner surface.
    for j in range(5):
        line([(1.8*j+1.3*math.sin(y*.052+j),y) for y in range(-2,485,4)],
             ['f9aa69','cb653e','fb9460','b95b3b','efa36a'][j])
    for y in range(2,LH,29):
        line([(29,y),(18,y+4),(6,y-1),(5,y-23)],'ffb76e',2)
        for j in (-1,1): line([(36,y),(42,y+j*4),(56,y+j*9),(61,y+j*14)],'eca467',1)
    # Bipolar cells span the full inner nuclear band and arborise on both sides.
    for y in range(6,LH,38):
        for sg,tip in ((1,119),(-1,53)):
            path=[(89,y),(89+sg*9,y+2),(tip-sg*7,y-4),(tip,y-2)]
            line(path,'723122',5)
            line(path,'fbae64',3)
            line([(px,py-1) for px,py in path],'ffe394')
            for j in range(-1,2):
                x0=tip-4*sg
                line([(x0,y-3),(tip,y+j*6),(tip+6*sg,y+j*8-3)],'ffce72',2)
                oval(d,*rc(tip+6*sg,y+j*8-3),1.3,1.3,'ffefb0')
        for b,col in ((1,'6c201b'),(.84,'dc6c34'),(.68,'ffb255')):
            p=[(89+b*xx,y+b*yy) for xx,yy in [(-10,0),(-5,-8),(3,-10),(8,-4),(9,4),(3,9),(-3,9)]]
            d.polygon([rc(*q) for q in p],hx(col))
        d.polygon([rc(89+xx,y+yy) for xx,yy in [(-4,-4),(0,-5),(3,-3),(1,3),(-3,2)]],hx('a1451e'))
    # Alternating packed rods and broader tapered cones. Disc stacks stop at the pigment row.
    y=0
    while y<LH:
        cone=rng.random()<.17
        w=4.1 if cone else 2.1
        for j,c in ((1,'783015'),(.79,'f48c36' if cone else 'ffbc48')):
            p=[(155,y-1),(160,y-w*j),(165,y-w*j),(167,y-w*.73*j),
               (184,y-j*(1 if cone else 1.65)),(184,y+j*(1 if cone else 1.65)),
               (167,y+w*.73*j),(164,y+w*j),(160,y+w*j),(155,y+1)]
            d.polygon([rc(*q) for q in p],hx(c))
        line([(158,y-1),(163,y-w*.65),(166,y-1)],'ffe392')
        line([(165,y),(168,y)],'924122',2)
        for xx in range(169,184,2):
            r=(1-(xx-169)/20)*2.3 if cone else .95
            line([(xx,y-r),(xx,y+r)],'ffe190' if cone else 'ffc954')
        if cone: line([(167,y-2),(182,y-.6)],'ffdf91')
        y+=10 if cone else 6
    # Intact endothelial boundaries, near and far.
    for x0,w in [(15,12),(208,19)]:
        for width,col in ((w+4,'5c161b'),(w+2,'cf5b40'),(w,'ec9b69'),(w-3,'841d22')):
            line([(x0,k) for k in range(-2,485,4)],col,width)
        for i in range(0,LH,14):
            for s in (-1,1): oval(d,*rc(x0+s*w*.48,i+s*2),1,4,'892923')
    return im

def retinal_frame(t):
    im=retina().copy()
    d=ImageDraw.Draw(im)
    for j in range(-5,6):
        y=242+j*27
        stroke(d,[(0,y-4),(edge(y),y)],'ffdb76',2)
        k=(t*1.56+j*.07)%1
        x=edge(y)*k
        stroke(d,[(x-3,y-4+4*k),(x,y-4+4*k)],'fffac8',3)
    for x0,w,velocity in [(15,1,31),(208,1.33,-48)]:
        for i in range(21):
            y=((i*24+t*velocity)%504)-12
            x=x0+edge(y)
            for rw,rh,c in [(4,6,'59181d'),(3.4,5.2,'dd3934'),(2.3,3.7,'ff6752'),(1.9,2.6,'b92529')]:
                oval(d,x,y,rw*w,rh*w,c)
            d.point((x-1,y-4),hx('ffae70'))
    a=np.array(im)
    dim=u(t,32.97,33.56)
    y=228+19*u(t,33.1,34.8)
    dist=np.abs(YY-y-.056*(XX-120))
    k=dim*(1-sstep(24,56,dist))*(1-sstep(183,194,XX-edge(YY)))
    k=np.floor(7*k+BAY)/7
    out=(a*(1-.68*k[...,None])).astype(np.uint8)
    # Top gutter separates both rows of the retina label from the actual cells.
    # Keep the subject and shadow in their original positions below the gutter.
    m=sstep(132,154,YY)
    return Image.fromarray((out*m[...,None]+np.array([33,25,21])*(1-m[...,None])).astype(np.uint8))

@lru_cache(None)
def fundus():
    # Tangential nerve fibre sheen over a fine underlying mosaic.
    c=Cells(XX,YY,1,(6,5),89,.86)
    rr=np.hypot(XX+68,YY-232)
    q=np.arctan2(YY-232,XX+68)
    v=.65-.26*np.hypot((XX-105)/140,(YY-240)/208)+.14*np.cos(q*129+rr*.02)**8
    v+=.12*(c.h-.5)+.06*c.gap+.067*np.sin(XX*.028+YY*.04)
    a=np.zeros((LH,LW,3),np.uint8)
    shade4(a,XX>=0,ramp('56201d','8d291d','b8381f','df5a25','f3813a'),v,False)
    im=Image.fromarray(a)
    d=ImageDraw.Draw(im)
    rng=random.Random(45)
    def branch(x,y,angle,L,w,n):
        angle+=rng.uniform(-.48,.48)
        pts=[(x,y)]
        for i in range(6):
            angle+=rng.uniform(-.21,.21)
            x+=L*math.cos(angle)/6
            y+=L*math.sin(angle)/6
            pts.append((x,y))
        if n:
            branch(x,y,angle,L*.82,w*.67,n-1)
            branch(*pts[3],angle+rng.choice([-1,1])*.78,L*.76,w*.58,n-1)
        for f,col in ((1,'802119'),(.7,'ae251a'),(.3,'e75a2c')):
            if f*w>=.8: curve(d,pts,col,f*w)
    for sg in (-1,1):
        for j in range(3):
            branch(-24,240+sg*(37+j*25),sg*(.2+j*.16),116,6+j%2,4)
        branch(271,240+sg*202,3.14+.89*sg,86,5,5)
    # Subdue central vessels so the soft silhouette remains legible.
    a=np.array(im)
    q=.28*np.exp(-((XX-116)**2/12600+(YY-237)**2/3200))
    return Image.fromarray((a*(1-q[...,None])+np.array([247,109,30])*q[...,None]).astype('uint8'))

def shadow(t):
    if t<34.72: return retinal_frame(t)
    if t<35.8:
        im=fundus().copy()
        x=110+16*u(t,*FACE_MOVE)
        footprint(im,x,246,79,-1)
        if t<35:
            old=retinal_frame(t)
            k=u(t,34.72,35)
            # Oblique wipe into the upright view from inside the gel.
            m=(XX+YY*.12-6*BAY)<335*k
            old.paste(im,(0,0),Image.fromarray(m))
            im=old
        return im
    im=sky_base(LW,LH).copy()
    footprint(im,126+19*u(t,*SKY_MOVE),246,79)
    return im


def label_set(name,t,targets):
    # 64 px Silkscreen gives a measured 40 px capital height in the final frame.
    def plate(a,b,name,x,y,target=None,color=MINT,small=None):
        lines=[[(name,64,color)]]
        if small: lines.append([(small,64,mix(color,P['white'],.52))])
        return (min(u(t,a,a+.1),u(t,b,b-.1)),lambda d: lab(d,lines,x*SC,y*SC,target,color))
    if name=='still': return [plate(5.04,8.22,"your view",117,276,(117,299))]
    if name=='threads':
        return [plate(9.06,10.62,"clear gel",143,172,targets['gel'],MINT,"(vitreous)"),
                plate(13.18,14.37,"threads",106,161,targets['thread'],YEL,"(collagen)")]
    if name=='chase': return [plate(20.88,24.39,"clump",151,306,targets['clump'],YEL)]
    if name=='light':
        return [plate(25,26.63,"clump",173,309,targets['clump'],YEL),
                plate(28.22,29.6,"daylight",54,148,targets['light'],YEL)]
    if name=='shadow' and t<34.8:
        return [plate(33,34.68,"light-sensing",114,96,rc(5,159),YEL,"layer (retina)")]
    if name in ('shadow','end') and 35.8<=t<38.14:
        if name=='shadow':
            start=(126+19*u(t,*SKY_MOVE),246,79)
            anchor=bend(*start)[54]
            y=310
        else:
            # Hit the top edge of the small curl, so the leader never crosses it.
            start=replay_curl(t)
            anchor=bend(*start)[27]
            y=301
        return [plate(35.8,38.14,"eye floater",127,y,anchor,hx('ffea99'))]
    return []
TOP=np.minimum(.36+.64*sstep(63,160,YY),1-.28*sstep(395,472,YY))
def draw_lo(name,t):
    targets={}
    if name in ('hook','settle'): return exterior(t),targets
    if name=='still': im=front(t)
    elif name=='shadow': im=shadow(t)
    elif name=='end' and t>=38.48:
        body=exterior(t)
        if t>=39.06: return body,targets
        im,_=section(t,'end')
        z,c=head_camera(t)
        px,py=View(z,c).T(LEFT_SOCKET)
        src_x,src_y=139.7,203.34
        # Collapse concentrically into the same eye. The camera is already
        # aligned before the head appears. No cutaway travel over the torso.
        iris=u(t,38.48,38.70)
        # The circular return window fits above the collar at its largest.
        # Dissolve the surroundings before contracting the aperture.
        im=Image.fromarray((np.asarray(im)*TOP[...,None]).astype('uint8'))
        radius=np.hypot(XX-src_x,YY-src_y)
        mask=Image.fromarray(np.where((radius<=88)|(BAY>=iris),255,0).astype('uint8'))
        s=logz(1,.054,u(t,38.7,39.06))
        im=im.resize((max(1,round(LW*s)),max(1,round(LH*s))),Image.Resampling.NEAREST)
        mask=mask.resize(im.size,Image.Resampling.NEAREST)
        body.paste(im,(round(px-src_x*s),round(py-src_y*s)),mask)
        return body,targets
    else: im,targets=section(t,name)
    if name not in ('still','end') and not (name=='shadow' and t>=35.8):
        fg_particles(im,t,hx('e6b477'),xs=(3,15),ys=(316,462))
    im=Image.fromarray((np.asarray(im)*TOP[...,None]).astype('uint8'))
    return im,targets

def render_scene(i,t):
    name=SCN[i][0]
    im,targets=draw_lo(name,t)
    big=im.resize((W,H),Image.Resampling.NEAREST)
    for a,paint_label in label_set(name,t,targets):
        if a<=0: continue
        lay=big if a>=1 else big.copy()
        d=ImageDraw.Draw(lay)
        d.fontmode="1"
        paint_label(d)
        if a<1: big=Image.blend(big,lay,a)
    return big

def which(t):
    return next(i for i,(name,a,b) in enumerate(SCN) if a<=t<b)

def frame(t):
    i=which(t)
    name,a,b=SCN[i]
    lt=t-a
    big=render_scene(i,t)
    if name in WIPE_IN and lt<WIPE:
        yl=int(eio(lt/WIPE)*LH)*SC
        if yl<H-8:
            prev=render_scene(i-1,t)
            prev.paste(big.crop((0,0,W,yl)),(0,0))
            d=ImageDraw.Draw(prev)
            d.rectangle([0,yl-4,W,yl+3],fill=P['white'])
            d.rectangle([0,yl+4,W,yl+7],fill=hx('ffd8a0'))
            big=prev
    # Apply one common alpha to the entire HUD, including outlines.
    a=hud_alpha(t)
    if a>0:
        layer=big if a>=1 else big.copy()
        for box,draw in [((4,86,32,130),draw_mini),((198,81,268,149),draw_cameo)]:
            l,y,r,b=box
            cut=tuple(n*SC for n in box)
            mini=Image.new("RGB",(LW,LH))
            mini.paste(layer.crop(cut).resize((r-l,b-y),Image.Resampling.NEAREST),(l,y))
            draw(mini,t)
            layer.paste(mini.crop(box).resize(((r-l)*SC,(b-y)*SC),Image.Resampling.NEAREST),(l*SC,y*SC))
        d=ImageDraw.Draw(layer)
        d.fontmode="1"
        draw_hud(d,t)
        draw_meter(d,t)
        if a<1: big=Image.blend(big,layer,a)
    d=ImageDraw.Draw(big)
    d.fontmode="1"
    draw_captions(d,t)
    return big

def wipe_times(): return sorted(START[n] for n in WIPE_IN)
