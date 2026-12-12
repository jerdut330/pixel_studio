"""10 Eye floaters. A looping score for electric keys, plucked harmonics and sliding glass."""
import numpy as np, wave
from pathlib import Path
from scenes_floaters import TOTAL,T_SC0,T_SC1,T_FLASH,hook_throb_times,wipe_times

SR = 44100; N = int(SR * TOTAL); TAIL = int(SR * 5)
rng = np.random.default_rng(10)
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
# 15 looping three-second bars. The pitch centre relaxes on the 33 s reveal.
bars=[(50,57,61,64),(47,54,57,62),(43,50,54,59),(45,52,55,59),
      (50,54,57,64),(47,54,57,61),(43,50,54,59),(42,49,52,57),
      (40,47,54,55),(43,50,54,57),(45,52,55,59),(50,54,57,64),
      (47,54,57,62),(43,50,54,59),(45,52,55,59)]
for i,chord in enumerate(bars):
    t=i*3
    for j,n in enumerate(chord):
        note(mus,tri(nf(n+12),4.2,.021,.32,.53),t+j*.014)
        note(mus,sine(nf(n+12)*1.002,3.8,.017,.13,.51),t+j*.012)
    note(mus,sine(nf(chord[0]-12),3.5,.092,.04,.64),t)
    for j,index in enumerate((2,1,3,2)):
        ts=t+.75*j+.13
        if 20.75<ts<23.2 or 31<ts<33 or 4.99<ts<7.2: continue
        note(mus,key(chord[index]+12,1.28,.036),ts)
for i in range(60):
    t=i*.75
    if t<8.6 or 20.75<t<24.65 or 30.6<t<33.3 or t>39.7: continue
    if i%2==0: note(mus,sweep(110,46,.18,.125,7),t)
    else: note(mus,nz(.125,.031,22,3),t)
    note(mus,nz(.043,.014,60),t+.387)

def glance(start,stop,d,v):
    note(fx,key(81,stop-start,v),start)
    note(fx,glide(nf(81),nf(74),d,.48*v),stop-.04)

glance(.5,.77,1.63,.098)
glance(4.84,5.2,2.67,.091)
for i,t in enumerate(hook_throb_times()):
    note(fx,sweep(96,42,.29,.19+.03*i,11),t)
    note(fx,sweep(80,54,.16,.13,14),t+.12)
for t in wipe_times(): whoosh(fx,t-.06,.48,.1,18)
note(fx,glide(176,551,T_SC1-T_SC0,.045),T_SC0)
whoosh(fx,3.65,.64,.18,14)
note(fx,sweep(103,33,1.3,.52,2.91),T_FLASH)
note(fx,nz(.25,.14,13,38),T_FLASH)
note(fx,shimmer(2.7,.014,15,970,1790),10.68)
note(fx,glide(523,739,1.3,.029),10.7)
for i,(f,g) in enumerate([(466,554),(493,554),(587,554)]):
    note(fx,glide(f,g,2.36-i*.26,.026),13.3+i*.26)
for i,n in enumerate([66,69,73,76,78,81,85,88]):
    note(fx,key(n,.51 if i<7 else .22,.066),17.42+i*.45-.006*i*i)
note(fx,glide(698,391,2.94,.049),20.72)
for i in range(16):
    if i in (5,11,14,15): continue
    note(fx,click(1700+210*(i%3),.032),25+.378*i)
    note(fx,key([83,88,90,88][i%4],.23,.029),25+.378*i)
note(fx,glide(293,587,2.25,.031),27.65)
note(fx,glide(554,370,1.25,.024),30.55)
whoosh(fx,32.85,.71,.095,24)
for i,n in enumerate([62,69,73,78,81,88]):
    note(fx,key(n,2,.054),33.03+i*.074)
    note(fx,sine(nf(n),2.1,.022,.25,1.5),33.03+i*.074)
note(fx,shimmer(1.2,.014,31,1050,1760),34.69)
note(fx,glide(nf(81),nf(74),1.13,.056),35.4)
glance(36.94,37.39,1.05,.099)
whoosh(fx,38.43,.69,.12,10)
note(fx,glide(551,176,1.05,.04),38.96)
note(fx,key(76,.53,.071),40.1)
glance(41.68,41.91,.62,.11)
note(fx,glide(304,172,.47,.084),42.54)
note(fx,key(81,1.69,.068),43.7)
note(fx,shimmer(2.3,.008,16,1250,2060),43.4)

hush=T(TOTAL)
gain=1-.88*np.minimum(np.clip((hush-31.62)/.47,0,1),np.clip((33.12-hush)/.32,0,1))
mixx=mus*.9+fx
mixx[:TAIL]+=mixx[N:N+TAIL]
mixx=mixx[:N]*gain
mixx=.87*mixx/np.max(np.abs(mixx))
out=Path(__file__).parent/"out"/"floaters_audio.wav"
out.parent.mkdir(exist_ok=True)
with wave.open(str(out),'wb') as f:
    f.setnchannels(1)
    f.setsampwidth(2)
    f.setframerate(SR)
    f.writeframes((mixx*32767).astype(np.int16).tobytes())
print('audio ok ->',out,f'{len(mixx)/SR:.2f} s', 'seam delta',abs(mixx[0]-mixx[-1]))
