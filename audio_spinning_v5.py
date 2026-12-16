"""11 Spinning v5. A looping score for electric keys, plucked harmonics and sliding glass."""
import numpy as np, wave
from pathlib import Path
from scenes_spinning_v5 import TOTAL,T_SC0,T_SC1,T_FLASH,hook_throb_times

SR = 44100; N = int(SR * TOTAL); TAIL = int(SR * 5)
rng = np.random.default_rng(11)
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

# Taper every note before wrapping the buffer. The score runs underneath the wall sweep.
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
# A 16-bar loop. Cut the bed at the reproduced landing, leave a
# quiet space for the fluid comparison and reverse the melodic figure.
chords=[(50,57,61,64),(47,54,59,62),(43,50,54,59),(45,52,57,62),
        (50,57,61,64),(47,54,59,62),(43,50,54,59),(45,52,57,62),
        (42,49,54,57),(43,50,54,59),(45,52,55,59),(45,52,55,59),
        (47,54,59,62),(43,50,54,59),(45,52,55,62),(45,52,55,61)]
beat=TOTAL/64
for bar,ch in enumerate(chords):
    start=bar*4*beat
    for j,n in enumerate(ch):
        note(mus,tri(nf(n+12),4,.019,.21,.56),start+j*.022)
        note(mus,sine(nf(n+12)*1.002,4,.017,.15,.68),start+j*.021)
    note(mus,sine(nf(ch[0]-12),3.42,.09,.05,.66),start)
    for j,idx in enumerate([1,3,2,3]):
        t=start+j*beat
        if not (16.5<t<21 or t>40 or 28.67<t<36):
            note(mus,key(ch[idx]+12,1.24,.041),t+.1)
        if 6.4<t<29.44 or 36.8<t<40.6:
            if j%2==0:note(mus,sweep(119,45,.21,.119,8),t)
            else:note(mus,nz(.16,.033,20,3),t)
            note(mus,nz(.07,.017,39,2),t+beat*.56)

def land(t):
    whoosh(fx,t+.13,.57,.26,14)
    note(fx,sweep(139,45,.31,.26,12),t+.69)
    note(fx,nz(.11,.14,29,3),t+.698)
    note(fx,glide(1141,853,.11,.084),t+.706)
    note(fx,glide(1804,1356,.107,.038),t+.708)

land(0)
land(28.8)
for start,dur in [(1.31,1.1),(41.3,1.22)]:
    whoosh(fx,start,dur,.2,20)
    note(fx,glide(nf(69),nf(59),dur,.047),start)
for j,t in enumerate(hook_throb_times()):
    note(fx,sweep(97,38,.3,.175+.025*j,11),t)
    note(fx,sweep(80,52,.16,.119,13),t+.116)
note(fx,glide(198,585,T_SC1-T_SC0,.041),T_SC0)
whoosh(fx,3.67,.61,.18,13)
note(fx,sweep(109,32,1.3,.47,2.92),T_FLASH)
note(fx,nz(.24,.13,13,37),T_FLASH)
note(fx,glide(966,208,.52,.064),4.8)
for j in range(7):note(fx,click(1200-j*82,.04),4.84+j*.055)
for t,n in [(5.42,81),(5.58,85),(7.62,78),(9.47,71),(10.98,76)]:
    note(fx,key(n,.95,.081),t)
note(fx,glide(192,146,1.66,.052),9.38)
note(fx,glide(394,585,1.94,.038),12.84)
note(fx,shimmer(1.28,.008,11,890,1620),14.8)
for j,t in enumerate([16.71,17.29,17.72,18.13,18.48,18.75,19,19.23,19.45,19.67,19.89,20.11,20.33,20.55,
                      20.77,21,21.23,21.5,21.79,22.14,22.55,23.01,23.54,24.12,24.8,25.59,26.41,27.4,28.37]):
    note(fx,key([74,78,81,85][j%4],.49,.051 if j<=14 else .031),t)
    note(fx,click(1670,.021),t)
whoosh(fx,20.78,.36,.1,15)
note(fx,glide(230,124,1.8,.049),29.52)
note(fx,glide(598,290,1.15,.027),30.53)
for j,n in enumerate([85,81,78,74]):
    note(fx,key(n,1.31,.088),32.84+j*.769)
    note(fx,sine(nf(n),1.44,.032,.12,2.1),32.84+j*.769)
for j,n in enumerate([43,54,59,62,69]):note(fx,key(n,2.5,.065),36.82+j*.048)
whoosh(fx,36.86,.89,.13,19)
note(fx,glide(571,199,1.19,.037),37.88)
# Two-note chime as the hand opens. Long resonances wrap under frame 0.
for t,n in [(42.95,81),(43.42,78)]:
    for ratio,gain,dec in [(1,.099,1.29),(2.006,.041,1.78),(3.02,.012,2.32)]:
        note(fx,sine(nf(n)*ratio,4.77,gain,.008,dec),t)
song_time=T(TOTAL)
gain=1-np.minimum(np.clip((song_time-29.416)/.08,0,1),np.clip((36.93-song_time)/.31,0,1))
mus[:N]*=gain
mixx=mus*.88+fx
mixx[:TAIL]+=mixx[N:N+TAIL]
mixx=mixx[:N]
mixx=.86*mixx/np.max(np.abs(mixx))
out=Path(__file__).parent/"out"/"spinning_v5_audio.wav"
out.parent.mkdir(exist_ok=True)
with wave.open(str(out),'wb') as f:
    f.setnchannels(1)
    f.setsampwidth(2)
    f.setframerate(SR)
    f.writeframes((mixx*32767).astype(np.int16).tobytes())
print('audio ok ->',out,f'{len(mixx)/SR:.2f} s', 'seam delta',abs(mixx[0]-mixx[-1]))
