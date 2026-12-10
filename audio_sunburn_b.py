"""Lo-fi pad + sunburn SFX for 07 Sunburn, B version -> out/sunburn_b_audio.wav (45.0 s, loops: tails wrap to the start).
Copied from audio_sunburn.py (A); cues re-timed to B's timeline (A-clock cues go through scenes_sunburn_b.bmap).
All synthesized in numpy: beach hush + waves, pats, scan hum, throb, flash + bass drop, UV shimmer, photon zip +
sizzle-click, repair ticks, hollow pops, alarm pings, rushing blood, record scratch, paper crinkles, hat boing."""
import numpy as np, wave
from pathlib import Path
from scenes_sunburn_b import (TOTAL, SCN, T_SC0, T_SC1, T_FLASH, T_HIT_B, PAT_HITS, hook_throb_times, wipe_times,
                              sb_pop_times, flake_times, bmap)

SR = 44100; N = int(SR * TOTAL); TAIL = int(SR * 5)
rng = np.random.default_rng(7)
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
def wave_(d=4.0, v=.05):
    """one soft sea wave: low-passed noise swelling and receding, with a fizzy top"""
    x = rng.standard_normal(int(SR * d)); t = T(d)
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2 * np.exp(-((t / d - .45) ** 2) * 2)
    return (lp(x, 90) * 1.0 + lp(x, 6) * .12 * env) * env * v
def shimmer(d=3.0, v=.02, seed=2, f0=1600, f1=3000):
    r = np.random.default_rng(seed); out = np.zeros(int(SR * d))
    for k in range(int(d * 6)):
        i = int(r.uniform(0, d - .3) * SR); s = sine(r.uniform(f0, f1), .25, v * r.uniform(.5, 1), dec=14)
        out[i:i + len(s)] += s[:len(out) - i]
    return out
def creak(d=.5, v=.06, f0=90, f1=140, seed=1):
    r = np.random.default_rng(seed); t = T(d)
    f = f0 + (f1 - f0) * t / d
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    grit = (r.random(len(t)) < .15) * r.standard_normal(len(t))
    return (lp(saw, 6) * .6 + lp(grit, 3) * .4) * np.sin(np.pi * t / d) * v
def hollow_pop(v=.12, f=520):
    t = T(.25); return (np.sin(2 * np.pi * np.cumsum(f * (1 + 1.5 * np.exp(-t * 40))) / SR) * np.exp(-t * 22)) * v
def crinkle(d=.5, v=.05, seed=3):
    r = np.random.default_rng(seed); t = T(d)
    x = (r.random(len(t)) < .02) * r.standard_normal(len(t))
    return lp(x, 2) * np.sin(np.pi * t / d) * v * 6

# ---- music: 3 s bars, 15 bars; warm major at the start/end, tense minor in the hours-later stretch ----
mus = new()
beat = 0.75
C, Am, F_, G_, Dm, Em, E_ = [48, 55, 60, 64], [57, 60, 64, 67], [53, 57, 60, 65], [55, 59, 62, 67], [50, 53, 57, 62], [52, 55, 59, 64], [52, 56, 59, 64]
bars = [F_, C, F_, G_, Am, Em, Dm, Am, Dm, E_, Am, F_, C, F_, C]
for b, ch in enumerate(bars):
    t0 = b * 3.0
    warm = 1.25 if b >= 11 or b < 2 else 1.0
    for n in ch: add(mus, tri(nf(n + 12), 4.2, .022 * warm, a=.35, dec=.45), t0)
    add(mus, sine(nf(ch[0] - 12), 3.6, .1, a=.03, dec=.55), t0)
    for k, n in enumerate([ch[1], ch[3], ch[2] + 12, ch[3]]):
        add(mus, sine(nf(n + 24), .5, .015, a=.01, dec=5), t0 + k * beat + beat / 2)
for i in range(60):                                             # soft drums only inside (loop seam is pad + waves)
    t = i * beat
    if t < 5.0 or t >= 37.0 or T_HIT_B - 0.3 <= t < T_HIT_B + 0.5: continue
    if i % 2 == 0: add(mus, sweep(100, 45, .18, .12), t)
    else: add(mus, nz(.08, .028, 30, 3), t)
    add(mus, nz(.03, .009, 90), t + beat / 2)
mus += rng.standard_normal(len(mus)) * .003

fx = new()
# beat 1: beach hush + waves (also under the end, wrapping into the start), wake blip, pats, scan hum, throb, flash
for t in (3.0, 40.0, 43.4):
    add(fx, wave_(4.6, .06), t)
add(fx, lp(rng.standard_normal(int(SR * 4.4)), 160) * .015, 0.0)
add(fx, tri(nf(65), 1.4, .02, a=.4, dec=1.2), 0.4)              # dozy warm note
add(fx, sweep(500, 900, .12, .05, dec=10), 1.4)                 # wake blip
for t in PAT_HITS: add(fx, lp(nz(.09, .25, 40), 30), t)         # pats on the bare forearm
add(fx, sine(nf(76), .3, .03, dec=8), 2.5)                      # "fine" shrug
for k, t in enumerate(hook_throb_times()): add(fx, sweep(90, 45, .22, .22 + .03 * min(5, k), dec=12), t)
dd = T_SC1 - T_SC0; t_ = T(dd); f_ = 180 + 260 * (t_ / dd)
add(fx, (np.sin(2 * np.pi * np.cumsum(f_) / SR) + .4 * np.sin(4 * np.pi * np.cumsum(f_) / SR)) * .028 *
    np.minimum(1, t_ / .3) * np.minimum(1, (dd - t_) / .15 + .3), T_SC0)
dd = T_FLASH - T_SC1
x = lp(rng.standard_normal(int(SR * dd)), 8); add(fx, x * (T(dd) / dd) ** 2 * .2, T_SC1)
add(fx, sweep(70, 30, 1.3, .6, dec=2.6), T_FLASH); add(fx, nz(.25, .22, 18, 40), T_FLASH)
# beat 2: slice shimmer, whoosh into the cutaway, faint UV shimmer while the rays pour in
R = lambda t: bmap("rays", t); D_ = lambda t: bmap("dna", t); S_ = lambda t: bmap("selfdestruct", t)
AL = lambda t: bmap("alarm", t); TW = lambda t: bmap("twist", t); PE = lambda t: bmap("peel", t)
add(fx, sweep(1200, 2400, .6, .02, dec=3), 5.3); whoosh(fx, R(6.3), .5, .08, 10)
add(fx, shimmer(4.4, .012, 4, 2200, 3600), R(6.9))
whoosh(fx, R(11.0), .6, .07, 20)
x = rng.standard_normal(int(SR * .5)); add(fx, lp(x, 3) * np.sin(np.linspace(0, np.pi, len(x))) * .05, 12.5)
# beat 3: photon zip, sizzle-click at the hit, tension tone
add(fx, sweep(2400, 800, .3, .04, dec=4), D_(13.0))
add(fx, nz(.18, .12, 25, 2), T_HIT_B); add(fx, sine(3200, .05, .08, a=.001, dec=80), T_HIT_B)
t_ = T(2.4); add(fx, np.sin(2 * np.pi * np.cumsum(180 + 40 * t_ / 2.4) / SR) * .018 * np.minimum(1, t_ / .5), D_(13.5))
# wipes
for t in wipe_times(): whoosh(fx, t - .05, .45, .08)
# beat 4: repair ticks, strain creaks, hollow pops
for k in range(14): add(fx, sine(1800 + 120 * (k % 4), .04, .025, a=.001, dec=90), S_(16.6 + k * .07))
for k in range(4): add(fx, creak(.5, .03 + .01 * k, 80 + 10 * k, 120 + 12 * k, 30 + k), S_(16.9 + k * .3))
for t in sb_pop_times(): add(fx, hollow_pop(.13, 480), t)
# beat 5: alarm pings, rushing flow swell, warm swell
for k in range(14): add(fx, sine(nf(84) if k % 2 == 0 else nf(81), .35, .03, dec=9), AL(21.3) + k * .5)
t_ = T(7.2); x = lp(rng.standard_normal(len(t_)), 40)
add(fx, x * .05 * np.clip((t_ - .6) / 3.0, 0, 1) * np.minimum(1, (7.2 - t_) / .5) * (1 + .3 * np.sin(2 * np.pi * 1.2 * t_)), AL(21.1))
add(fx, tri(nf(57), 5.0, .016, a=2.0, dec=.25), AL(23.0))
# beat 6: heat whoosh, record scratch, calm pad
whoosh(fx, TW(28.65), .45, .06, 30)
add(fx, sweep(900, 200, .18, .12, dec=6) + nz(.18, .06, 12, 2), TW(29.4))
add(fx, tri(nf(60), 3.0, .018, a=.8, dec=.4), TW(30.3)); add(fx, tri(nf(67), 3.0, .014, a=.9, dec=.4), TW(30.4))
# beat 7: paper crinkles per flake, chimes
for k, ts in enumerate(flake_times()): add(fx, crinkle(.6, .04, 40 + k), ts + .1); add(fx, crinkle(.5, .03, 50 + k), ts + .9)
for i, n in enumerate([76, 79, 84]): add(fx, sine(nf(n), .9, .025, dec=3), PE(33.4) + i * .5)
# beat 8: outro chime, hat boing, tip click, toss whoosh, chime; quiet tail into the loop
for i, n in enumerate([72, 76, 79, 84]): add(fx, sine(nf(n), 1.3, .04, a=.02, dec=2), 37.4 + i * .09)
add(fx, shimmer(1.2, .008, 9, 1800, 2600), 40.0)                 # the sun peeks back
t_ = T(.45); add(fx, np.sin(2 * np.pi * np.cumsum(220 + 160 * np.sin(2 * np.pi * 9 * t_) * np.exp(-t_ * 6)) / SR) * np.exp(-t_ * 6) * .12, 40.65)
add(fx, sine(2200, .04, .04, a=.001, dec=80), 41.25)
whoosh(fx, 42.7, .45, .07, 8)
add(fx, sine(nf(79), .9, .03, dec=3), 43.7)                      # H1 pops back in

mixx = mus * .9 + fx
mixx[:TAIL] += mixx[N:N + TAIL]                                  # wrap tails into the start -> seamless loop
mixx = mixx[:N]
mixx = mixx / np.max(np.abs(mixx)) * .89
out = Path(__file__).parent / "out" / "sunburn_b_audio.wav"; out.parent.mkdir(exist_ok=True)
with wave.open(str(out), 'wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mixx * 32767).astype(np.int16).tobytes())
print('audio ok ->', out, f'{len(mixx) / SR:.2f} s')
