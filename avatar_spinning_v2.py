"""Adult proportions and perspective set for Spinning, revision 2.
World units are native pixels at a 250 px standing height. Poses move
bones and cloth panels, retaining the original head and facial language.
"""
import math, random
from functools import lru_cache
from lib import *
import avatar as AV

def u(t,a,b):return ease((t-a)/(b-a))
def keys(t,*points):
    for (a,x),(b,y) in zip(points,points[1:]):
        if t<=b:return lerp(x,y,u(t,a,b))
    return points[-1][1]

def point(p):return tuple(round(n) for n in p)
def ink(c):return hx(c) if isinstance(c,str) else c

class Pen:
    def __init__(self,im,T=lambda x,y:(x,y),k=1):
        self.im=im
        self.d=ImageDraw.Draw(im)
        self.T=T
        self.k=k
    def pts(self,ps):return [point(self.T(*p)) for p in ps]
    def poly(self,c,*ps,edge=None):
        self.d.polygon(self.pts(ps),ink(c),ink(edge) if edge else None)
    def line(self,c,w,*ps):
        self.d.line(self.pts(ps),ink(c),max(1,round(w*self.k)),joint="curve")
    def dot(self,c,x,y,r,h=None):
        x,y=self.T(x,y)
        r,h=r*self.k,(r if h is None else h)*self.k
        self.d.ellipse((round(x-r),round(y-h),round(x+r),round(y+h)),ink(c))

# Horizon at the subject's eye line. All vertical lines remain vertical.
# Wall units are measured at the centre of the door, the floor recedes to H.
HORIZON=167
FLOOR=398
MID=193
def project(x,y):
    k=1/(1+(x-67)*.00065)
    return 67+(x-67)*k,HORIZON+(y-HORIZON)*k

@lru_cache(None)
def room():
    # Overscan on both sides. This same wall supplies the two subjective pans.
    im=Image.new("RGB",(850,610),P["bg"])
    d=Pen(im,lambda x,y:(x+240,y+60))
    w=Pen(im,lambda x,y:(project(x,y)[0]+240,project(x,y)[1]+60))
    for x in range(-190,951,12):
        w.line("17202c",1,(x,-80),(x,400))
    for y in range(-64,410,12):w.line("17202a",1,(-200,y),(960,y))
    # Scalloped light from a high window. Subtle cool daylight and amber spill.
    a=np.asarray(im).astype(float)
    yy,xx=np.mgrid[-60:550,-240:610]
    q=np.clip((xx-.28*yy+126)/19,0,1)*np.clip((169+.28*yy-xx)/42,0,1)
    intensity=np.maximum(0,1-(np.hypot((xx-107)*.85,yy-232)/230))**1.25
    a+=((q*.68+.3)*intensity)[...,None]*[38,49,56]
    im=Image.fromarray(np.uint8(a))
    d=Pen(im,lambda x,y:(x+240,y+60))
    w=Pen(im,lambda x,y:(project(x,y)[0]+240,project(x,y)[1]+60))
    def rect(c,x,y,X,Y):
        w.poly(c,(x,y),(X,y),(X,Y),(x,Y))
    rect("1c2830",-200,296,968,380)
    for x in range(-184,922,56):
        rect("101823",x+2,301,x+52,365)
        rect("2a3840",x+3,302,x+51,364)
        rect("16212c",x+5,304,x+50,363)
    for y,h,c in [(289,6,"273c43"),(290,1,"40525a"),(295,2,"111b23"),(367,11,"2d3a41"),(367,1,"536169"),(375,3,"11171d")]:
        rect(c,-200,y,960,y+h)
    # Horizontal boards and staggered joints recede to the eye-level horizon.
    d.poly("161924",(-250,415),(612,304),(612,552),(-250,552))
    def seam(x,r):
        ex,ey=project(x,378)
        return (ex+51)*(1+r)-51,HORIZON+(ey-HORIZON)*(1+r)
    rng=random.Random(46)
    for j,(r,R) in enumerate(zip([0,.075,.154,.256,.39,.568,.81,1.05],[.075,.154,.256,.39,.568,.81,1.05,1.55])):
        for x in range(-330+j%2*42,960,86):
            color=rng.choice(["34313a","302f38","2f2a32","2d2b34","332e35"])
            d.poly(color,seam(x,r),seam(x+86,r),seam(x+86,R),seam(x,R),edge="171a23")
            d.line("494049",1,seam(x,r+.004),seam(x+86,r+.004))
            for k in range(4):
                off=rng.randint(0,45)
                dep=rng.uniform(r+.014,R-.011)
                d.line("413743",1,seam(x+off,dep),seam(x+off+rng.randint(7,36),dep))
    # The threshold catches the light, with a small offset shadow.
    rect("11131b",6,98,136,378)
    rect("341f1d",5,95,129,378)
    rect("ad7952",6,96,128,377)
    rect("dbac75",7,97,127,376)
    rect("9c6647",8,99,126,376)
    rect("553129",10,101,124,376)
    rect("b67f51",11,102,123,376)
    rect("381f20",12,103,122,376)
    rect("130f14",14,104,121,376)
    rect("864428",15,105,119,374)
    rect("a75c32",16,106,118,367)
    for j in range(12):
        rect(mix(hx("ad633b"),hx("75412b"),j/12),16,106+22*j,118,127+22*j)
    # Raised wooden panels. Light catches the upper left bevels.
    for x,X,y,Y in [(23,63,115,220),(71,111,115,220),(23,63,251,360),(71,111,251,360)]:
        for k,c in enumerate(["c17b47","573123","49271e","79432a","c3804a","96502c"]):
            rect(c,x+k,y+k,X-k,Y-k)
        rect("b56b39",x+5,y+5,X-6,y+6)
        rect("a95c32",x+6,y+6,x+8,Y-6)
        rect("6a3927",X-5,y+4,X-4,Y-4)
        for j in range(12):
            a=rng.randint(x+9,X-7)
            b=rng.randint(y+10,Y-11)
            rect(rng.choice(["a25930","8b4b2d"]),a,b,a,min(Y-8,b+rng.randrange(7,34)))
    rect("573021",16,368,118,373)
    rect("ffbc62",15,374,120,375)
    rect("ffe09b",17,374,109,374)
    for y in (129,231,339):
        rect("241919",12,y,16,y+12)
        rect("b47d36",13,y,14,y+10)
        rect("e6b55c",13,y+1,13,y+7)
    rect("281715",98,228,112,259)
    rect("9e5c24",99,228,111,257)
    rect("e8a43c",100,229,110,255)
    rect("aa6823",102,231,109,254)
    for x,y,r,c in [(105,251,2,"4e2918"),(105,239,8,"583019"),(105,237,7,"f5af31"),(105,238,6,"bb701d"),
                    (104,236,5,"ffd756"),(102,234,2,"fff3b9")]:w.dot(c,x,y,r)
    w.line("643313",2,(105,251),(105,254))
    # Folded tape, visible both from the wide angle and in the passing wall.
    w.poly("704122",(102,99),(113,93),(132,112),(125,121))
    w.poly("ffd348",(102,97),(112,90),(133,111),(125,119))
    w.line("fff09c",2,(103,97),(111,91),(131,111))
    w.poly("e9a824",(118,112),(128,106),(133,111),(125,119))
    w.line("ffe076",1,(118,112),(128,106))
    # Beyond the wide camera. A small landscape passes with the wall as
    # the room seems to move, so the last pan never lands on a bare grid.
    for a,col in [(0,"0c1017"),(2,"9b6c47"),(4,"503932"),(6,"d5b888"),(9,"444254")]:
        rect(col,315+a,125+a,430-a,220-a)
    for y,col in [(142,"655061"),(150,"a65c53"),(156,"d47a56"),(166,"f6b66e")]:
        rect(col,324,y,421,204)
    w.dot("ffdf88",392,166,9)
    w.poly("855154",(324,170),(350,156),(370,179),(385,174),(407,180),(421,168),(421,205),(324,205))
    w.poly("47364a",(324,186),(345,175),(362,185),(372,193),(408,163),(421,177),(421,210),(324,210))
    w.poly("25343d",(324,185),(341,189),(357,195),(381,190),(399,199),(421,190),(421,211),(324,211))
    for x in (334,342,346,402,407,417):
        k=15+x%5
        w.poly("162631",(x,181),(x-5,181+k),(x+5,181+k))
    # Flooring seam under both soles, parallel to the camera's picture plane.
    d.line("756258",1,(-225,399),(574,399))
    d.line("bea176",1,(126,399),(248,399))
    return im

# Deliberately fixed bone lengths across all poses. Local x points outward.
SHADE="0b252f"
TEAL="257c84"
def leg(p,side,bend):
    # Crotch, outside thigh, knee break, calf, ankle cuff.
    p.poly("2b364c",(-2,117),(22,117),(26,128),(26,144),(24,165),(23,177),
           (25,183),(23,188),(24,199),(22,222),(24,232),(20,237),(6,237),
           (5,225),(6,207),(5,190),(6,182),(3,164),(1,149),(-2,140),edge="0d1423")
    p.poly("1d2639",(0,129),(21,127),(11,137),(7,139),(12,142),(6,144),(8,157),
           (10,177),(15,180),(7,183),(5,168),(2,148))
    p.poly("1e293e",(7,187),(14,186),(20,184),(10,189),(9,206),(8,221),(11,230),(6,227))
    p.poly("394763",(19,133),(24,132),(22,160),(21,171),(16,176),(18,161))
    p.poly("384760",(21,186),(22,195),(20,218),(17,223),(16,210))
    p.line("121c2c",1,(22,136),(22,155),(20,180),(23,184))
    p.line("435473",1,(8,171),(12,176),(18,178))
    p.line("445477",1,(8,184),(12,182),(19,182))
    p.line("152032",2,(7,227),(13,231),(22,229))
    p.line("495773",1,(9,225),(14,228),(21,227))
    p.poly("182235",(6,230),(22,232),(22,238),(7,238))
    p.line("34415c",1,(8,233),(19,234))
    if side<0:
        p.line("54668a",1,(25,139),(23,162),(23,172))
        p.line("5b6a87",1,(23,193),(22,208))
    else:p.line("41506b",1,(5,151),(8,171))

def shoe(p,angle):
    a=angle
    toe=27+5*a
    p.poly("243044",(6,234),(12,232),(20,233),(23,239),(toe-1,242),(toe+1,246),
           (toe,250),(6,250),(4,247),edge="0e121b")
    p.poly("d9d5bf",(7,236),(11,236),(17,234),(19,236),(20,238),(toe-1,243),
           (toe,247),(6,247))
    p.poly("faf5de",(9,242),(16,240),(22,240),(toe-1,243),(toe,245),(10,245))
    p.poly("9aa49f",(7,237),(11,237),(11,241),(14,244),(6,244))
    p.line("467579",2,(9,240),(13,242),(18,240))
    p.line("33444f",1,(13,236),(18,236))
    p.line("36515b",1,(14,238),(20,238))
    p.line("684733",1,(6,246),(toe,246))
    p.line("ffb347",2,(6,248),(toe,248))
    p.line("ffe0a2",1,(10,247),(toe,247))
    p.line("60422c",1,(7,249),(toe,249))

def torso(p):
    p.poly(TEAL,(-20,44),(-11,40),(11,40),(21,44),(30,48),(31,64),(27,80),
           (25,99),(28,114),(26,122),(26,128),(17,130),(-17,130),(-26,128),
           (-26,122),(-28,115),(-25,101),(-26,78),(-31,65),(-29,49),edge=SHADE)
    p.poly("1c5962",(-28,57),(-22,64),(-23,81),(-20,96),(-25,100),(-26,78))
    p.poly("1b505b",(21,55),(30,52),(29,69),(25,91),(25,105),(19,98),(21,83),
           (14,79),(22,80),(17,73))
    p.poly("2c8a8f",(-20,61),(-13,62),(-9,66),(11,64),(12,80),(15,92),
           (1,95),(-13,93),(-19,85))
    p.poly("3aa0a4",(-26,52),(-19,47),(-10,58),(-16,56),(-20,60),(-23,68))
    p.line("409ca2",1,(-22,76),(-19,94),(-15,96))
    p.line("1a5661",1,(-19,83),(-12,90),(-4,91))
    p.line("328f93",1,(-16,87),(-12,89),(-4,90))
    p.line("1a535e",1,(9,86),(18,85),(23,82))
    p.line("227077",1,(13,64),(16,66),(19,73))
    # Kangaroo pocket with piped entry and gathered rib hem.
    p.poly("195563",(-12,96),(12,96),(15,103),(22,109),(21,119),(-22,119),
           (-22,109),(-15,103))
    p.poly("287780",(-11,97),(10,97),(13,104),(20,110),(20,117),(-20,117),
           (-20,109),(-14,104))
    p.line("44a4a6",1,(-20,109),(-14,104),(-11,97),(10,97))
    p.line("123d4b",2,(12,98),(15,104),(20,108))
    p.line("1e6871",1,(16,114),(11,115),(-4,115))
    p.poly("164e59",(-25,120),(-15,122),(15,122),(25,120),(25,127),(13,129),(-19,128),(-25,127))
    for x in range(-24,25,3):
        p.line("29747b",1,(x,123),(x,127))
    p.line("349196",1,(-24,119),(-18,121),(7,121))
    # Neck, back of hood, overlapping front fins and cotton drawstrings.
    for sg in (-1,1):
        p.poly("287e85",(sg*12,40),(sg*26,45),(sg*28,51),(sg*22,54),(sg*15,53))
        p.line("3e9a9f",1,(sg*14,41),(sg*25,45))
    p.poly("194956",(-20,44),(-18,38),(-11,35),(12,35),(19,40),(21,47),(14,57),(-11,57),edge=SHADE)
    p.poly("ac624d",(-7,30),(7,30),(7,41),(10,44),(1,52),(-10,44),(-7,41),edge="562e30")
    p.poly("e9a47c",(-6,36),(-1,39),(5,38),(4,42),(7,44),(1,49),(-6,44))
    p.poly("287b85",(-18,40),(-13,38),(-11,43),(3,50),(12,51),(12,56),(2,60),
           (-18,52),(-21,47),edge=SHADE)
    p.line("58bbb6",2,(-18,41),(-17,45),(-8,51),(0,53))
    p.poly("206770",(18,40),(13,39),(11,43),(0,49),(-6,55),(0,59),(15,53),(21,47),edge=SHADE)
    p.line("3ca6a5",2,(15,42),(11,46),(3,49),(-2,54))
    for x,y in [(-7,77),(7,73)]:
        p.dot("11343e",x,55,1.6)
        p.line("22525b",2,(x,55),(x+1,62),(x,y))
        p.line("f3e9d8",1,(x,55),(x+1,62),(x,y))
        p.line("ffbc67",1,(x,y-2),(x,y))

def hand(p,spread):
    # Local y starts at the cuff and ends at the middle fingertip.
    p.poly("eaa984",(-5,0),(5,0),(6,6),(6,12),(5,21),(3,23),(2,24),
           (0,26),(-3,25),(-5,22),(-6,14),(-7,13),(-7,7),(-5,3),edge="582c2f")
    p.poly("be7158",(4,5),(5,10),(4,21),(2,22),(2,14),(0,11))
    p.poly("f7c69c",(-4,2),(1,3),(2,12),(-2,19),(-4,17))
    for i,h in [(3,21),(0,24),(-3,23)]:
        p.line("854331",1,(i,15+abs(i)*.4),(i,h))
    p.line("ffe1ba",1,(-5,13),(-4,21),(-3,22))
    p.line("c47755",1,(-2,11),(0,12),(3,11))
    # Thumb follows the first metacarpal as the palm turns up.
    # Turn the thumb over the palm rather than flipping the hand.
    handT=p.T
    p=Pen(p.im,lambda x,y:handT((1-2*u(spread,.21,.78))*x,y))
    q=2.3*spread
    p.poly("f5b58b",(-4,3),(-7-q,7),(-8-q,13),(-6-q,15),(-3,11),(-1,9),edge="8a4b39")
    p.line("ffe0b6",1,(-5,4),(-7-q,8),(-7-q,12))

def sleeve(im,T,sg,s,e,w,palm_angle,spread):
    # T maps body coordinates to the scene. Elbow/forearm are articulated,
    # not interpolated splines. Tapers leave space for the wrist cuff.
    root=Pen(im,T)
    def transform(a,b):
        dx,dy=b[0]-a[0],b[1]-a[1]
        L=math.hypot(dx,dy)
        def f(x,y):
            return T(a[0]+(sg*dy*x+dx*y)/L,a[1]+(-sg*dx*x+dy*y)/L)
        return Pen(im,f),L
    top,L=transform(s,e)
    low,l=transform(e,w)
    root.dot(SHADE,*s,9,9)
    root.dot(SHADE,*e,8)
    top.poly("267881",(-9,0),(-7,L),(7,L+1),(9,5),(9,0),edge=SHADE)
    root.dot("297d86",*s,8)
    root.poly("297d86",(sg*20,44),(sg*27,s[1]-8),(sg*25,56),(sg*19,53))
    root.dot("236b76",*e,7)
    top.poly("194f59",(-8,3),(-4,11),(-3,L-16),(-5,L),(-7,L-2))
    top.poly("3b999e",(0,-7),(5,-6),(8,2),(6,L-17),(4,L-10),(1,L-15),(4,14))
    top.line("59b6b6",1,(-4,-8),(2,-8),(7,-4),(8,5))
    top.line("184856",1,(-4,L-12),(3,L-7),(6,L-8))
    top.line("33848b",2,(-3,L-11),(4,L-5))
    low.poly("247580",(-8,0),(-8,9),(-6,l),(6,l),(8,10),(8,0),edge=SHADE)
    low.poly("1a535f",(-7,1),(-5,l-5),(-2,l-5),(0,l-11),(-3,7))
    low.poly("359299",(4,1),(7,1),(5,l-9),(3,l-11),(2,12))
    # Overpaint the articulation so one sleeve wraps the elbow.
    if spread<.53:
        low.poly("257881",(-6,-5),(5,-3),(7,3),(5,6),(-5,4),(-6,1))
        low.line("347f86",1,(5,-5),(6,1),(5,6))
        low.line("175262",1,(-6,4),(-1,2),(4,0))
        low.line("3f9ca0",1,(-5,5),(0,3),(3,2))
        low.line("165364",1,(-5,-1),(-3,0),(1,-1))
    else:
        low.poly("226973",(-6,5),(-6,-4),(-3,-7),(3,-7),(6,-4),(7,5),(1,5))
        low.line("1a5565",1,(-6,-2),(0,-1),(5,3))
        low.line("359198",1,(-4,2),(1,4),(5,4))
        low.line("27757f",2,(2,-6),(5,-3),(6,0))
        low.line("1b525b",1,(-7,2),(-6,8))
    root.line("308e93",1,(sg*20,44),(sg*24,s[1]-8),(sg*28,s[1]-8))
    low.line("184554",1,(-4,l-6),(4,l-11))
    low.poly("184d59",(-7,l-6),(7,l-6),(6,l+1),(-6,l+1),edge=SHADE)
    for i in (-4,-2,1,3,5):low.line("27747c",1,(i,l-5),(i,l-1))
    a=palm_angle
    def palm(x,y):
        return T(w[0]+sg*(math.cos(a)*x+math.sin(a)*y),w[1]-x*math.sin(a)+y*math.cos(a))
    hand(Pen(im,palm),spread)


def pose(t):
    beat=t-28.68 if 28.8<=t<29.5 else (t if t<4 else 10)
    turn=keys(beat,(0,0),(.12,0),(.34,-1),(.55,.55),(.76,0))
    down=keys(beat,(0,0),(.21,.16),(.47,-.1),(.72,1),(1.1,0))
    recoil=keys(beat,(0,0),(.34,-.66),(.6,.5),(.79,1),(1.14,-.22),(1.3,0))
    glance=keys(t,(0,0),(2.39,0),(2.4,1),(3.06,0),(39.13,0),(39.55,1),(40.52,.62),
                (42.6,1),(43.24,.45),(44.28,.4),(45.2,0))
    lift=keys(t,(0,0),(40.6,0),(41.3,.34),(42.6,.34),(43.07,1),(43.5,.967),(43.89,1),(44.24,.98),(45.25,0))
    return beat,turn,down,recoil,glance,lift

def skeleton(t):
    k,turn,down,recoil,glance,lift=pose(t)
    lean=6*turn-4.2*recoil-2*glance+3*lift
    squat=8*down
    def T(x,y):
        f=max(0,min(1,(141-y)/90))
        return (MID+x+lean*f,148+y+squat+1.6*turn*x/32)
    arms=[]
    for sg in (-1,1):
        a=lift if sg==-1 else 0
        s=28*sg,(54 if sg<0 else 55)
        fore=(-.04 if sg>0 else .03)+2.31*a+(.27 if sg<0 else .1)*recoil+.06*turn*sg
        if sg>0:fore+=.53*min(0,turn)
        palm=(-.08 if sg>0 else .03)+1.72*a+(.23 if sg<0 else .07)*recoil+.04*turn*sg
        if sg>0:palm+=.66*min(0,turn)
        flex=max(0,math.sin(fore))**2
        upper=(.14 if sg>0 else .105)+.018*recoil+.022*sg*turn
        if a:
            upper-=.29*flex+.205*a
        e=s[0]+sg*44*math.sin(upper),s[1]+44*math.cos(upper)
        # The presenting forearm approaches the viewer as it opens.
        # Project its 36 px length from a sagittal arc toward the door.
        yaw=1-.46*min(1,a*2)
        w=e[0]+sg*34*math.sin(fore)*yaw,e[1]+34*math.cos(fore)
        arms.append((sg,s,e,w,palm,a))
    head=T(-glance*2-1,0)
    return T,arms,head

@lru_cache(None)
def face(expr):
    sp=AV.avatar_sprite("A",expr)
    mask=Image.fromarray(sp.head[84:158,104:167])
    head=Image.fromarray(sp.rgb[84:158,104:167]).convert('RGBA')
    head.putalpha(mask)
    head=head.resize((34,40),Image.Resampling.NEAREST)
    # Keep eye whites and irises readable after the scale reduction.
    d=ImageDraw.Draw(head)
    for x in (11,22):
        if expr in ('blink','wince','relieved'):continue
        y=24
        look=expr in ('glance','glance_worry')
        surprised=expr in ('surprised','gasp')
        d.rectangle((x-1,y-1,x+1,y+1+surprised),fill=hx("21192a"))
        d.point((x-1,y-1),hx('fff2d3'))
        d.line((x-1,y+1+surprised,x,y+1+surprised),hx("238888"))
        if look:d.line((x+1,y-1,x+1,y+1),hx("fff4d5"))
        if surprised:d.line((x+2,y-1,x+2,y+1),hx("fff6df"))
    # Expression pixels are deliberately placed at final sprite size.
    d.rectangle((13,32,20,36),fill=hx("e6a483"))
    if expr in ("surprised","gasp","puzzled"):
        d.ellipse((15,32,18,35),fill=hx("512025"))
        d.line((16,35,17,35),fill=hx("db6361"))
    elif expr in ("relieved","smile"):
        d.polygon([(13,32),(20,32),(18,35),(15,35)],fill=hx("8f3937"))
        d.line((14,33,19,33),fill=hx("ffeadc"))
    elif expr in ("wince","glance_worry"):
        d.line([(14,34),(16,33),(19,33),(20,34)],fill=hx("712633"))
    else:
        d.line([(14,33),(15,34),(18,34),(19,33)],fill=hx("7c3438"))
    for a,b in [(9,13),(20,24)]:
        y=19 if expr in ("surprised","glance_worry","gasp") else 20
        d.line([(a,y+1),(a+1,y),(b,y)],fill=hx("48273a"))
        if expr in ("relieved","blink","wince"):
            d.rectangle((a-1,22,b+1,26),hx('e6a483'))
            d.line([(a,25),(a+1,24),(b-1,24),(b,25)] if expr=="relieved" else [(a,24),(b,24)],fill=hx("302033"))
    return head

def figure(t,markers=False):
    im=Image.new("RGBA",(270,480))
    k,turn,down,recoil,glance,lift=pose(t)
    T,arms,head=skeleton(t)
    for sg in (1,-1):
        def mirror(x,y):
            q=1-u(y,128,239)
            return MID+sg*(x+q*down*3.2+math.sin(math.pi*q)*turn*2.7+(.5 if sg>0 else 3.25)*(1-q)),148+y+8*down*q
        leg(Pen(im,mirror),sg,down)
        roll=max(0,turn*sg)
        def foot(x,y):return MID+sg*(x+(.5 if sg>0 else 3.25)),148+y-roll*(27-x)*.26
        shoe(Pen(im,foot),roll+(.48 if sg<0 else 0))
    torso(Pen(im,T))
    for arm in reversed(arms):sleeve(im,T,*arm)
    expr=next(expr for time,expr in reversed([(0,'neutral'),(.24,'wince'),(.62,'puzzled'),(.96,'surprised'),
               (2.4,'glance_worry'),(28.8,'wince'),(29.36,'surprised'),(37.5,'puzzled'),
               (39.21,'glance_worry'),(40.25,'blink'),(40.4,'glance'),(42.6,'surprised'),(42.93,'relieved'),
               (43.41,'smile'),(44.67,'blink'),(44.82,'neutral')]) if t>=time)
    x,y=map(round,head)
    im.alpha_composite(face(expr),(x-17,y))
    return im

def wide(t):
    im=room().crop((240,60,510,540))
    d=Pen(im)
    d.dot("211e27",MID+5,397,51,5)
    d.line("887760",1,(128,399),(240,399))
    for x in (-15,15):d.dot("11151b",MID+x,398,15,2)
    actor=figure(t)
    im.paste(actor,(0,0),actor)
    return im


def wall_pan(t,Follow):
    second=t>4
    a=u(t,41.26,42.6) if second else u(t,1.26,2.44)
    # Rotate about eye level during the subjective view only.
    bank=math.radians(lerp(-2.6,2.7,a))
    z=1.32+.06*math.sin(a*math.pi)
    cx=lerp(177,-214 if second else 94,a)
    cy=200-5*math.sin(a*math.pi)
    f,g=math.cos(bank)/z,math.sin(bank)/z
    return room().transform((270,480),Image.Transform.AFFINE,
          (f,g,307-f*cx-g*cy,-g,f,227+g*cx-f*cy),Image.Resampling.NEAREST)

def sweep_marks(im,t):
    p=Pen(im)
    k,turn,down,recoil,_,_=pose(t)
    if .12<=k<.7:
        a=(k-.12)/.58
        for j,(rx,ry,cy) in enumerate([(65,11,208),(72,15,255),(61,10,330)]):
            phase=-math.pi*(2*a-.25+j*.69)
            for m in range(10):
                pts=[]
                for n in range(m*5,m*5+6):
                    angle=phase+.042*n
                    x,y=MID+rx*math.cos(angle),cy+ry*math.sin(angle)
                    if y<cy and MID-39<x<MID+39:
                        if len(pts)>1:p.line("8bc0ac",1,*pts)
                        pts=[]
                    else:pts.append((x,y))
                if len(pts)>1:
                    c=mix(hx("436771"),hx("ffdf9b" if j==1 else "b0f0d5"),1-m/10)
                    p.line(c,2 if m<4 else 1,*pts)
    if .7<=k<.98:
        r=(k-.7)/.28
        for side in (-1,1):
            for j in (0,1,2):
                x=MID+side*(32+9*r)
                y=397-j*4-5*j*r
                p.line("ffcd6b",2,(x,y),(x+side*6*(1-r),y-2*j))
    if .96<=k<1.27 or 2.4<=t<2.71 or 39.22<=t<39.55:
        for j in range(3):
            p.line("ffdb6e",2,(169,156+j*6),(160,152+j*10))

def exterior(t,Follow,organ_plate,skull,halo,throb_at):
    if 1.3<=t<2.4 or 41.3<=t<42.6:return wall_pan(t,Follow)
    k,turn,down,recoil,glance,lift=pose(t)
    im=wide(t)
    sweep_marks(im,t)
    # A short eye-level truck tracks the last turn and settles with the feet.
    # Keep the threshold locked to the footfall as the motion settles.
    if .12<k<.7:
        shift=round(2.4*turn)
        im=im.transform(im.size,Image.Transform.AFFINE,(1,0,shift,0,1,0),Image.Resampling.NEAREST)
        if shift>0:im.paste(room().crop((510,60,510+shift,540)),(270-shift,0))
        elif shift<0:im.paste(room().crop((240+shift,60,240,540)),(0,0))
    scan=keys(t,(2.8,134),(3.2,191),(3.97,298),(38,298),(38.72,191),(39.17,134))
    if scan<=134 or 28.8<=t<29.5:return im
    actor=figure(t)
    T,_,(headx,heady)=skeleton(t)
    ear=headx+8.25,heady+24.8
    # Reproject the reusable plate into the new ribcage. The head is drawn
    # again at native resolution after the push, preserving the ear pin.
    from kit import BAY
    rgb=np.asarray(actor)[...,:3].astype(float)
    mask=np.asarray(actor)[...,3]>0
    sleeves=Image.new("RGBA",(LW,LH))
    for arm in skeleton(t)[1]:sleeve(sleeves,T,*arm)
    arm_mask=np.asarray(sleeves)[...,3]>0
    arm_edge=arm_mask&~(np.roll(arm_mask,1,1)&np.roll(arm_mask,-1,1)&np.roll(arm_mask,1,0)&np.roll(arm_mask,-1,0))
    y,x=np.mgrid[:480,:270]
    ghost=np.asarray(im).copy()
    ghost[mask]=(47,24,22)
    contour=mask&~(np.roll(mask,1,1)&np.roll(mask,-1,1)&np.roll(mask,1,0)&np.roll(mask,-1,0))
    # Preserve the shoulder, cloth folds and arm silhouette outside the scan.
    h=rgb[...,1]*.51
    sleeve_fabric=np.dstack((38+h,17+h*.54,14+h*.46))
    ghost[arm_mask]=sleeve_fabric[arm_mask]
    ghost[arm_edge]=(121,74,59)
    ghost[contour]=(169,111,81)
    v=Follow(.465,(135,170),(MID,193))
    rib_width=np.interp(y,[188,195,201,222,239,259,270],[6,18,25,26,24,24,19])
    taper=(np.abs(x-MID)<rib_width-1.6*BAY)&(y>=193)&(y<272-7*BAY)
    torso=mask&~arm_mask&taper
    for stage in (1,2):
        take=torso&((scan-y>21) if stage==2 else (scan-y<=21))
        if not take.any():continue
        plate=v.sample(organ_plate(stage))
        if stage==2:
            b=throb_at(t)
            if b>0:
                q=Follow(.465*(1+.15*b),(147,214),v.T((147,214)))
                pulse=take&v.ell(147,214,23,21)
                ghost[pulse]=np.asarray(q.sample(organ_plate(stage)))[pulse]
                take&=~pulse
        ghost[take]=np.asarray(plate)[take]
    reveal=mask&(y<scan)&(y<279-9*BAY)
    im.paste(Image.fromarray(ghost),(0,0),Image.fromarray(reveal))
    if scan<280:
        p=Pen(im)
        for lw,c in [(5,"703a21"),(3,"d59144"),(1,"fff5aa")]:
            p.line(c,lw,(141,scan),(242,scan))
    dive=u(t,4.0,4.75) if t<5 else u(t,38.06,37.53)
    z=.54*math.exp(math.log(4.5/.54)*dive)
    pin=tuple(lerp(a,b,dive) for a,b in zip(ear,(202.5,262.5)))
    if dive:
        fac=z/.54
        # The door recedes into darkness as we enter the ear. Lift the
        # framing first on return so the tape never passes behind the text.
        pin=(pin[0],min(262.5,ear[1]+(fac-1)*99))
        if fac>1.48:
            from kit import grid_world
            bg=Image.blend(im,grid_world(1,(135,240)),u(fac,1.48,2.03))
            im.paste(bg,(0,0),Image.fromarray(~mask))
        im=Follow(fac,ear,pin).sample(im)
    head=Follow(z,(150,130),pin)
    if dive>.4:
        from kit import grid_world
        im=Image.blend(im,grid_world(z,head.c),u(dive,.4,.94))
    if scan>148:
        dst=im.copy()
        skull(dst,head,scan>184)
        im.paste(dst,(0,0),Image.fromarray(y<scan) if not dive else None)
    a=u(t,3.25,3.51)*u(t,4.74,4.48) if t<5 else u(t,37.57,37.75)*u(t,38.36,38.11)
    if a>0:
        lay=im.copy()
        halo(ImageDraw.Draw(lay),pin,5+3*z,t,hx("ffdb55"))
        im=Image.blend(im,lay,a)
    if 4.2<=t<4.52:
        im=Image.blend(im,Image.new('RGB',(LW,LH),'white'),u(t,4.52,4.24))
    return im

