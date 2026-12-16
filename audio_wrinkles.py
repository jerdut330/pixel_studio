"""12 Raisin fingers. Stereo keys, porcelain, bubbles and a brushed backbeat."""
import numpy as np, wave
from pathlib import Path
from scenes_wrinkles import TOTAL,T_SC0,T_SC1,T_FLASH,hook_throb_times

SR = 44100; N = int(SR * TOTAL); TAIL = int(SR * 5)
rng = np.random.default_rng(12)
def T(d): return np.arange(int(SR * d)) / SR
def new(): return np.zeros(N + TAIL)
def add(buf, sig, t, g=1.0):
    i = int(t * SR)
    if i < 0 or i >= len(buf): return
    j = min(len(buf), i + len(sig)); buf[i:j] += sig[:j - i] * g
def sine(f, d, v=.2, a=.005, dec=4):
    t = T(d); return np.sin(2 * np.pi * f * t) * v * np.minimum(1, t / a) * np.exp(-t * dec)
def tri(f, d, v=.2, a=.01, dec=2):
    t = T(d); w = 2 * np.abs(2 * ((t * f) % 1) - 1) - 1; return w * v * np.minimum(1, t / a) * np.exp(-t * dec)
def nz(d, v=.1, dec=20, lp_=1):
    x = rng.standard_normal(int(SR * d))
    if lp_ > 1: x = np.convolve(x, np.ones(lp_) / lp_, 'same')
    return x * v * np.exp(-T(d) * dec)
def sweep(f0, f1, d, v=.2, dec=3):
    t = T(d); f = f0 + (f1 - f0) * t / d
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * v * np.exp(-t * dec) * np.minimum(1, t / .005)
def nf(m): return 440 * 2 ** ((m - 69) / 12)
def lp(x, k): return np.convolve(x, np.ones(k) / k, 'same')
def whoosh(buf, t0, d=.5, v=.12, k=12):
    x = rng.standard_normal(int(SR * d)); env = np.sin(np.linspace(0, np.pi, len(x)))
    add(buf, lp(x, k) * env * v, t0)
def shimmer(d=3.0, v=.02, seed=2, f0=1600, f1=3000):
    r = np.random.default_rng(seed); out = np.zeros(int(SR * d))
    for k in range(int(d * 6)):
        i = int(r.uniform(0, d - .3) * SR); s = sine(r.uniform(f0, f1), .25, v * r.uniform(.5, 1), dec=14)
        out[i:i + len(s)] += s[:len(out) - i]
    return out
def click(f=3200, v=.06):
    out = sine(f, .03, v, a=.0005, dec=120); n_ = nz(.02, v * .5, 150); out[:len(n_)] += n_; return out

# Taper every note before wrapping the buffer. A sliding harmonic continues
# after the much shorter pluck cuts off at the end of a glance.
def note(buf,sig,start):
    n=min(len(sig)//4,round(SR*.055))
    sig[-n:]*=np.linspace(1,0,n)**2
    add(buf,sig,start)

def glide(f,g,d,v):
    t=T(d)
    q=1-(1-t/d)**2
    phase=2*np.pi*np.cumsum(f+(g-f)*q+.75*np.sin(t*17))/SR
    return v*(np.sin(phase)+.125*np.sin(2*phase))*np.sin(np.pi*t/d)**.65

def key(n,d,v):
    t=T(d)
    w=2*np.pi*nf(n)*t
    tone=np.sin(w+.84*np.sin(2*w)*np.exp(-t*8))+.27*np.sin(w*2.002)*np.exp(-t*3)
    return tone*np.minimum(t/.009,1)*v*np.exp(-t*3.3)


mus,fx=new(),new()
pan=[new(),new()]
bars=[(48,55,59,64),(45,52,60,67),(41,48,57,64),(43,50,57,62),
      (48,55,59,64),(45,52,60,67),(41,48,57,64),(47,53,57,62),
      (40,47,55,62),(45,52,58,64),(41,48,55,60),(43,50,55,60),
      (41,48,57,64),(43,50,59,62),(48,55,59,64),(43,50,59,65)]
beat=TOTAL/64
for bar,chord in enumerate(bars):
    t=bar*beat*4
    note(mus,sine(nf(chord[0]-12),3.34,.094,.032,.81),t)
    for k,n in enumerate(chord):
        note(mus,tri(nf(n+12),3.84,.016,.26,.67),t+.021*k)
        note(mus,sine(nf(n+12)*1.001,4,.021,.13,.64),t+.025*k)
    for j in range(4):
        t0=t+j*beat
        if 12.7<t0<16 or 28.76<t0<33 or 40.5<t0<44.4:continue
        n=chord[(3,1,2,1)[j]]
        note(mus,key(n+12,1.2,.043),t0+.065+(j%2)*.027)
        if 5.2<t0<28.8 or 33.1<t0<39.26:
            if j in (0,2):note(mus,sweep(127,48,.23,.097,8),t0)
            else:note(mus,nz(.168,.043,24,6),t0)
            note(mus,nz(.066,.014,35,3),t0+.57*beat)

def ceramic(start,f,volume):
    for ratio,g,dec in [(1,1,4),(2.31,.44,7),(3.61,.15,11),(4.06,.09,16)]:
        note(fx,sine(f*ratio,1.28,volume*g,.002,dec),start)
    note(fx,nz(.062,volume*.82,83,2),start)

def lap(t,d,v):
    whoosh(fx,t,d,v,35)
    for i in range(round(15*d)):
        f=rng.uniform(340,920)
        note(pan[i%2],glide(f,f*1.47,.054,v*rng.uniform(.12,.28)),t+rng.uniform(.02,d))

for t in [.13,.36]:
    whoosh(fx,t,.228,.18,9)
    note(fx,glide(635,1019,.124,.054),t+.019)
    note(fx,glide(1078,732,.084,.037),t+.134)
ceramic(.79,739,.112)
note(fx,glide(669,1108,.092,.071),1.09)
for t,n in [(1.65,79),(2,84)]:note(fx,key(n,.55,.087),t)
for i,t in enumerate(hook_throb_times()):
    note(fx,sweep(98,41,.29,.17+i*.023,11),t)
    note(fx,sweep(78,51,.17,.13,13),t+.12)
note(fx,glide(198,571,1.31,.043),2.56)
# Keep the scan rush and its flash transient on their own bus.
scan=new()
whoosh(scan,3.68,.62,.18,13)
note(scan,sweep(105,35,1.22,.44,2.82),T_FLASH)
note(scan,nz(.25,.11,16,37),T_FLASH)
note(fx,glide(920,191,.49,.062),4.8)
for i in range(6):note(fx,click(1380-108*i,.052),4.84+.052*i)
lap(5.46,2.05,.15)
for t,f in [(6.37,997),(6.99,849),(7.6,739)]:ceramic(t,f,.065)
for t in [8.88,10.24]:
    lap(t,.86,.13)
    note(fx,glide(264,512,.64,.043),t)
for i in range(5):
    for side in (0,1):
        if side==0 and i>=2:continue
        note(pan[side],key([72,76,79,84,79][i],.67,.089),12.92+i*.52)
lap(15.73,1,.085)
for j,n in enumerate([60,64,67,71,74,76,79,84]):
    note(fx,key(n,.64,.067),16.94+j*.301-j*j*.007)
note(fx,glide(293,987,1.64,.028),17.02)
whoosh(fx,20.68,.32,.102,18)
for i in range(19):
    t=19.53+.34*i
    if t>24.59 and i%2:continue
    note(fx,click(1060+i%3*115,.043),t)
for t in [26.67,27.35,28.03,28.71]:note(fx,click(1060,.045),t)
note(fx,glide(192,261,.92,.051),22.32)
for j in range(3):
    note(fx,glide([123,189,359][j],[88,126,224][j],1.78,.039),23.27+j*.041)
whoosh(fx,23.27,1.88,.134,39)
note(fx,sine(55,3.5,.093,.3,.45),24.96)
for t in [30.21,31.72]:
    note(fx,glide(477,891,.114,.091),t)
    note(fx,sine(886,.74,.032,.012,8),t+.089)
note(fx,glide(392,294,1.42,.05),34.29)
note(fx,glide(294,220,1.01,.053),36.89)
for i,n in enumerate([48,55,59,64,72]):note(fx,key(n,2,.064),38.48+i*.044)
note(fx,glide(571,198,.98,.046),39.26)
whoosh(fx,40.15,.46,.114,8)
whoosh(fx,41.09,.51,.079,26)
ceramic(41.66,1047,.117)
lap(42.25,.56,.069)
ceramic(42.88,587,.126)
note(fx,glide(261,174,.48,.071),43.22)
lap(44.39,.91,.093)
lap(45.64,.66,.094)
# Wrap each bus to preserve both stereo position and reverb at the join.
t=T(TOTAL)
for a,b in [(28.81,32.75),(41.72,44.37)]:
    mus[:N]*=1-.92*np.minimum(np.clip((t-a)/.15,0,1),np.clip((b-t)/.27,0,1))
mixx=np.column_stack([mus*.91+fx+side for side in pan])
mixx[:TAIL]+=mixx[N:N+TAIL]
mixx=mixx[:N]
# Measure the old mix first. Normalizing after the trim would raise all other cues.
scan=scan[:N,None]
gain=.87/np.max(np.abs(mixx+scan))
mixx+=scan*10**(-2.95/20)
mixx*=gain
out=Path(__file__).parent/"out"/"wrinkles_audio.wav"
with wave.open(str(out),'wb') as f:
    f.setnchannels(2)
    f.setsampwidth(2)
    f.setframerate(SR)
    f.writeframes((mixx*32767).astype(np.int16).tobytes())
print("Audio",out,len(mixx)/SR,"s, seam",abs(mixx[0]-mixx[-1]),"rms",np.mean(mixx**2)**.5)
