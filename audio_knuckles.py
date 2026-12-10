"""Lo-fi pad + knuckle SFX for 06 What is that pop? -> out/knuckles_audio.wav (45.0 s, loops: tails wrap to the start).
All synthesized in numpy. Main SFX = the pop: a short click transient + resonant knock + tiny bubble blip."""
import numpy as np, wave
from pathlib import Path
from scenes_knuckles import (TOTAL, SCN, T_POP, T_SC0, T_SC1, T_FLASH, T_GAG, T_SNAP, hook_throb_times, wipe_times,
                             debate_ring_times, tick_times)

SR = 44100; N = int(SR * TOTAL); TAIL = int(SR * 5)
rng = np.random.default_rng(5)
ST = {n: a for n, a, _ in SCN}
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
def nz(d, v=.1, dec=20, lp=1):
    x = rng.standard_normal(int(SR * d))
    if lp > 1: x = np.convolve(x, np.ones(lp) / lp, 'same')
    return x * v * np.exp(-T(d) * dec)
def sweep(f0, f1, d, v=.2, dec=3):
    t = T(d); f = f0 + (f1 - f0) * t / d
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * v * np.exp(-t * dec) * np.minimum(1, t / .005)
def nf(m): return 440 * 2 ** ((m - 69) / 12)
def whoosh(buf, t0, d=.5, v=.12, k=12):
    x = rng.standard_normal(int(SR * d)); env = np.sin(np.linspace(0, np.pi, len(x)))
    add(buf, np.convolve(x, np.ones(k) / k, 'same') * env * v, t0)
def lp(x, k): return np.convolve(x, np.ones(k) / k, 'same')

def bloop(f0=220, f1=520, d=.09, v=.08):
    """single gas bubble: quick upward pitch blip with soft attack"""
    t = T(d); f = f0 * (f1 / f0) ** (t / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * v * np.sin(np.pi * t / d) ** 1.5


def muffle(x, k=40): return lp(x, k)

def pop(v=.5, f=1900, knock=300, seed=0):
    """knuckle pop: sharp click + resonant knock + a soft bubble blip"""
    r = np.random.default_rng(seed)
    t = T(.35)
    click = r.standard_normal(len(t)) * np.exp(-t * 900)
    ring = np.sin(2 * np.pi * f * t) * np.exp(-t * 60) * .5
    kn = np.sin(2 * np.pi * knock * t * (1 - .3 * t)) * np.exp(-t * 28)
    blip = np.sin(2 * np.pi * np.cumsum(500 + 900 * np.exp(-t * 40)) / SR) * np.exp(-t * 45) * .25
    return (click * .9 + ring + kn * .8 + blip) * v

def creak(d=.5, v=.06, f0=90, f1=140, seed=1):
    """finger-grip / strain creak: pitched gritty friction"""
    r = np.random.default_rng(seed); t = T(d)
    f = f0 + (f1 - f0) * t / d
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    grit = (r.random(len(t)) < .15) * r.standard_normal(len(t))
    return (lp(saw, 6) * .6 + lp(grit, 3) * .4) * np.sin(np.pi * t / d) * v

def shimmer(d=3.0, v=.02, seed=2):
    r = np.random.default_rng(seed); out = np.zeros(int(SR * d))
    for k in range(18):
        i = int(r.uniform(0, d - .3) * SR); s = sine(r.uniform(1400, 2600), .25, v * r.uniform(.5, 1), dec=14)
        out[i:i + len(s)] += s[:len(out) - i]
    return out

# ---- music: 84 bpm feel, 3 s bars, 15 bars = 45 s; curious minor turn in the pull/debate, warm major for the truth ----
mus = new()
beat = 0.75
C, Am, F_, G_, Dm, Em = [48, 55, 60, 64], [57, 60, 64, 67], [53, 57, 60, 65], [55, 59, 62, 67], [50, 53, 57, 62], [52, 55, 59, 64]
bars = [C, Am, F_, G_, Am, Dm, Em, Am, Dm, F_, G_, C, F_, G_, C]
for b, ch in enumerate(bars):
    t0 = b * 3.0
    warm = 1.25 if b >= 11 else 1.0
    for n in ch: add(mus, tri(nf(n + 12), 4.2, .024 * warm, a=.35, dec=.45), t0)
    add(mus, sine(nf(ch[0] - 12), 3.6, .11, a=.03, dec=.55), t0)
    for k, n in enumerate([ch[1], ch[3], ch[2] + 12, ch[3]]):
        add(mus, sine(nf(n + 24), .5, .016, a=.01, dec=5), t0 + k * beat + beat / 2)
for i in range(60):                                            # soft drums only inside (loop seam is pad-only)
    t = i * beat
    if t < 5.0 or t >= 38.5 or 17.2 <= t < 20.4: continue      # drums drop out for the held breath before the snap
    if i % 2 == 0: add(mus, sweep(100, 45, .18, .12), t)
    else: add(mus, nz(.08, .028, 30, 3), t)
    add(mus, nz(.03, .009, 90), t + beat / 2)
mus += rng.standard_normal(len(mus)) * .003                    # vinyl hiss

fx = new()
# beat 1: room hush, grip creak, crisp pop, scan hum, throb, flash + bass drop
x = lp(rng.standard_normal(int(SR * 4.3)), 120); add(fx, x * .02 * np.minimum(1, T(4.3) / .8), 0.0)
add(fx, creak(.35, .05, 110, 160, 3), 0.75)
add(fx, creak(.2, .07, 140, 210, 4), 0.98)
add(fx, pop(.55, 2100, 320, 5), T_POP)
for k, t in enumerate(hook_throb_times()):
    add(fx, sweep(90, 45, .22, .22 + .03 * min(5, k), dec=12), t)
dd = T_SC1 - T_SC0; t_ = T(dd); f_ = 180 + 260 * (t_ / dd)
add(fx, (np.sin(2 * np.pi * np.cumsum(f_) / SR) + .4 * np.sin(4 * np.pi * np.cumsum(f_) / SR)) * .028 *
    np.minimum(1, t_ / .3) * np.minimum(1, (dd - t_) / .15 + .3), T_SC0)
dd = T_FLASH - T_SC1
x = lp(rng.standard_normal(int(SR * dd)), 8); add(fx, x * (T(dd) / dd) ** 2 * .2, T_SC1)
add(fx, sweep(70, 30, 1.3, .6, dec=2.6), T_FLASH); add(fx, nz(.25, .22, 18, 40), T_FLASH)
# beat 2: soft pad + whoosh into the cutaway
add(fx, tri(nf(60), 4.0, .012, a=.8, dec=.3), 5.0); whoosh(fx, 6.4, .7, .07, 20); whoosh(fx, 7.0, .4, .05, 6)
# beat 3: liquid shimmer
add(fx, shimmer(3.6, .018, 7), 9.2)
x = lp(rng.standard_normal(int(SR * 3.5)), 200); add(fx, x * np.sin(np.linspace(0, np.pi, len(x))) * .05, 9.3)
# wipes
for t in wipe_times(): whoosh(fx, t - .05, .45, .08)
x = rng.standard_normal(int(SR * .5)); add(fx, lp(x, 3) * np.sin(np.linspace(0, np.pi, len(x))) * .05, 17.5)  # dither fizz
# beat 4: rising strain creak + tension tone
for k in range(6): add(fx, creak(.6, .03 + .012 * k, 70 + 12 * k, 100 + 16 * k, 20 + k), 13.4 + k * .62)
t_ = T(4.0); add(fx, np.sin(2 * np.pi * np.cumsum(220 + 90 * t_ / 4.0) / SR) * .02 * (t_ / 4.0), 13.4)
# beat 5: film holds (creak + hush), SNAP: loudest pop, ring tail
add(fx, creak(1.6, .08, 160, 240, 40), 17.9)
add(fx, pop(1.0, 1800, 260, 41), T_SNAP)
add(fx, sweep(120, 40, .6, .4, dec=5), T_SNAP)
for k in range(4): add(fx, sine(nf(84 - 2 * k), 1.2, .05 * (1 - .2 * k), dec=3), T_SNAP + .1 + k * .12)
for k in range(3): add(fx, muffle(pop(.12, 1500, 240, 50 + k), 30), T_SNAP + 2.4 + k * 1.6)
# beat 6: hollow echoes of the pop
for k, t in enumerate(debate_ring_times()): add(fx, muffle(pop(.2 * (1 - .12 * k), 1500, 220, 60 + k), 60), t)
add(fx, sine(nf(71), .3, .03, dec=8), 25.0); add(fx, sine(nf(74), .3, .03, dec=8), 25.25)   # "?" blip
# beat 7: calm fizz fade, soft ticks
x = rng.standard_normal(int(SR * 3.5)); add(fx, lp(x, 2) * np.exp(-T(3.5) * 1.2) * .03, 29.2)
add(fx, shimmer(3.0, .012, 70), 29.3)
for k, t in enumerate(tick_times()): add(fx, sine(1500 if k % 2 == 0 else 1100, .05, .04, a=.001, dec=70), t)
# beat 8: warm resolve pad
add(fx, tri(nf(60), 5.0, .02, a=1.2, dec=.3), 32.6); add(fx, tri(nf(64), 5.0, .016, a=1.4, dec=.3), 32.6)
add(fx, tri(nf(67), 5.0, .014, a=1.6, dec=.3), 32.7)
# beat 9: outro chime, gag: creak then SILENCE (nothing at 42.2), puzzled blip; quiet tail into the loop
for i, n in enumerate([72, 76, 79, 84]): add(fx, sine(nf(n), 1.3, .04, a=.02, dec=2), 38.9 + i * .09)
add(fx, creak(.3, .05, 120, 170, 90), T_GAG - .1)
add(fx, sine(nf(64), .25, .025, dec=10), 42.6); add(fx, sine(nf(62), .3, .025, dec=8), 42.75)
add(fx, sine(nf(79), .9, .03, dec=3), 43.25)

mixx = mus * .9 + fx
g0, g1 = int(42.05 * SR), int(42.45 * SR)                      # the silent beat: duck everything
mixx[g0:g1] *= np.interp(np.arange(g1 - g0), [0, 2000, g1 - g0 - 4000, g1 - g0], [1, .15, .15, 1])
mixx[:TAIL] += mixx[N:N + TAIL]                                 # wrap tails into the start -> seamless loop
mixx = mixx[:N]
mixx = mixx / np.max(np.abs(mixx)) * .89
out = Path(__file__).parent / "out" / "knuckles_audio.wav"; out.parent.mkdir(exist_ok=True)
with wave.open(str(out), 'wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mixx * 32767).astype(np.int16).tobytes())
print('audio ok ->', out, f'{len(mixx) / SR:.2f} s')
