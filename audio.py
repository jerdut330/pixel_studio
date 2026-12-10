import numpy as np, wave, math
from scenes import TOTAL, AMINOS, VX, kid_particles, AFF_P, FILT_P, V_P, PER_FLUSH, hydration
SR=44100; N=int(SR*TOTAL); out=np.zeros(N); rng=np.random.default_rng(0)
def T(d): return np.arange(int(SR*d))/SR
def add(sig,t,g=1.0):
    i=int(t*SR)
    if i>=N or i<0: return
    j=min(N,i+len(sig)); out[i:j]+=sig[:j-i]*g
def sine(f,d,v=.2,a=.005,dec=4):
    t=T(d); return np.sin(2*np.pi*f*t)*v*np.minimum(1,t/a)*np.exp(-t*dec)
def tri(f,d,v=.2,a=.01,dec=2):
    t=T(d); w=2*np.abs(2*((t*f)%1)-1)-1; return w*v*np.minimum(1,t/a)*np.exp(-t*dec)
def nz(d,v=.1,dec=20,lp=1):
    x=rng.standard_normal(int(SR*d))
    if lp>1: x=np.convolve(x,np.ones(lp)/lp,'same')
    return x*v*np.exp(-T(d)*dec)
def sweep(f0,f1,d,v=.2):
    t=T(d); f=f0+(f1-f0)*t/d; return np.sin(2*np.pi*np.cumsum(f)/SR)*v*np.exp(-t*3)*np.minimum(1,t/.005)
def nf(m): return 440*2**((m-69)/12)
# ---- music: lo-fi chords 85 bpm ----
beat=60/85; chords=[[57,60,64,67],[53,57,60,64],[48,52,55,59],[55,59,62,65]]
t=0;b=0
while t<TOTAL:
    ch=chords[(b//4)%4]
    if b%4==0:
        for n in ch: add(tri(nf(n),beat*4.2,.035,a=.25,dec=.5),t)
        add(sine(nf(ch[0]-24),beat*3.8,.16,a=.02,dec=.6),t)
    if b%2==0: add(sweep(110,45,.18,.22),t)
    else: add(nz(.09,.05,30,3),t)
    add(nz(.03,.018,90),t+beat/2)
    if b%4 in (1,3): add(sine(nf(ch[(b*3)%4]+12),.4,.03,dec=6),t+beat/2)
    t+=beat;b+=1
mus=out.copy(); out[:]=0
fl=int(SR*.8); mus[-fl:]*=np.linspace(1,0,fl)
# ---- sfx ----
for k in range(10): add(nz(.05,.12,60,2),k*0.112)                 # shaker rattle
for g in (1.5,1.8,2.1): add(sweep(240,80,.22,.28)+0,g); add(nz(.1,.05,30,8),g)  # gulps
add(sine(1320,.12,.08,dec=20),2.75); add(sine(1760,.12,.08,dec=20),2.9)  # scanner
def whoosh(t0):
    x=rng.standard_normal(int(SR*.5)); env=np.sin(np.linspace(0,np.pi,len(x)))
    k=np.ones(12)/12; add(np.convolve(x,k,'same')*env*.12,t0-.05)
for w in (3.2,11.0,24.0,29.0): whoosh(w)
V0=3.2
for (ts,lane,bounce,xd,ty) in AMINOS:
    if bounce: add(sine(520,.08,.06,dec=30),V0+ts+100/VX)
    tc=V0+ts+(xd+10)/VX+0.7
    if tc<11: add(sine(880+ (int(ts*10)%4)*110,.12,.07,dec=18),tc)
K0=11.0
for h in (3.5,6.0,8.5): add(sine(1046,.08,.07,dec=25),K0+h); add(sine(1568,.15,.07,dec=15),K0+h+.07)
L1=AFF_P.L+6; prev=0
for i in range(int(13*30)):
    lt=i/30
    ab=sum(1 for k,b in kid_particles(lt) if (lt-b)*V_P>=L1+FILT_P.L)
    if ab//PER_FLUSH>prev//PER_FLUSH:
        add(nz(.6,.1,4,20),K0+lt); add(sweep(500,180,.5,.06),K0+lt)
    prev=ab
lt=7.4
while lt<10.4:
    if hydration(lt)<0.35: add(sine(660,.1,.06,dec=12),K0+lt)
    lt+=1/3
add(nz(.8,.12,3,6),K0+10.4)
for i,n in enumerate([72,76,79,84]): add(sine(nf(n),.3,.08,dec=6),K0+10.5+i*.07)
for i,n in enumerate([67,71,74,79]): add(sine(nf(n),.5,.08,dec=4),24.0+.55+i*.08)
add(sine(nf(50),.5,.12,dec=3),26.8); add(sine(nf(49),.6,.12,dec=3),27.1)
for i,n in enumerate([72,79,84]): add(sine(nf(n),.6,.07,dec=3),29.1+i*.1)
mixx=mus*0.9+out
mixx=mixx/np.max(np.abs(mixx))*.9
with wave.open('audio.wav','wb') as f:
    f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes((mixx*32767).astype(np.int16).tobytes())
print('audio ok')
