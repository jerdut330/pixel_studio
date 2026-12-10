"""Lo-fi pad + belly-rumble SFX for 05 Stomach growl -> out/stomachgrowl_audio.wav (45.0 s, loops: tails wrap to the start).
All synthesized in numpy. Main SFX = the growl: a low wobbling moan + filtered-noise gurgle with bubbly pops."""
import numpy as np, wave
from pathlib import Path
from scenes_stomachgrowl import (TOTAL, SCN, T_RUM0, T_SC0, T_SC1, T_FLASH, T_GAG, hook_throb_times, pat_times,
                                 squeeze_times, wave_ring_times, sound_ring_times, tick_times, BOLUS0, BOLUS1)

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

def growl(d=1.2, v=.5, f0=72, f1=96, moan=True, bubbles=10, seed=0):
    """belly rumble: low wobbling tone + lowpassed noise, chopped into gurgles, with a faint moaning overtone and pops"""
    r = np.random.default_rng(seed)
    t = T(d)
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.7
    f = f0 + (f1 - f0) * np.sin(np.pi * t / d) + 6 * np.sin(2 * np.pi * 5.5 * t)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.45 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    chop = 0.55 + 0.45 * np.sin(2 * np.pi * (7 + 3 * np.sin(2 * np.pi * 0.7 * t)) * t) ** 2
    rum = lp(r.standard_normal(len(t)), 60) * 6.0
    sig = (tone * 0.55 + rum * 0.6) * chop * env
    if moan:
        fm = 210 + 90 * np.sin(np.pi * t / d) ** 2 + 8 * np.sin(2 * np.pi * 6 * t)
        sig += np.sin(2 * np.pi * np.cumsum(fm) / SR) * 0.09 * env ** 2
    out = sig * v
    for k in range(bubbles):
        tk = r.uniform(0.05, d - 0.12); i = int(tk * SR)
        b = bloop(r.uniform(160, 260), r.uniform(380, 640), r.uniform(.05, .1), v * 0.22)
        out[i:i + len(b)] += b[:len(out) - i]
    return out

def gurgle(d=.6, v=.08, n=5, seed=1, lo=200):
    r = np.random.default_rng(seed); out = np.zeros(int(SR * d))
    for k in range(n):
        i = int(r.uniform(0, d - .1) * SR)
        b = bloop(r.uniform(lo, lo + 120), r.uniform(lo * 2, lo * 3.2), r.uniform(.05, .1), v * r.uniform(.6, 1.0))
        out[i:i + len(b)] += b[:len(out) - i]
    return out

def muffle(x, k=40): return lp(x, k)

# ---- music: 84 bpm feel, 3 s bars, 15 bars = 45 s; cosy major, a curious turn for the twist ----
mus = new()
beat = 0.75
C, Am, F_, G_, Dm, Em = [48, 55, 60, 64], [57, 60, 64, 67], [53, 57, 60, 65], [55, 59, 62, 67], [50, 53, 57, 62], [52, 55, 59, 64]
bars = [C, Am, F_, G_, Am, Em, F_, G_, Dm, Em, F_, G_, F_, G_, C]
for b, ch in enumerate(bars):
    t0 = b * 3.0
    warm = 1.25 if b >= 12 else 1.0
    for n in ch: add(mus, tri(nf(n + 12), 4.2, .024 * warm, a=.35, dec=.45), t0)
    add(mus, sine(nf(ch[0] - 12), 3.6, .11, a=.03, dec=.55), t0)
    for k, n in enumerate([ch[1], ch[3], ch[2] + 12, ch[3]]):
        add(mus, sine(nf(n + 24), .5, .016, a=.01, dec=5), t0 + k * beat + beat / 2)
for i in range(60):                                            # soft drums only inside (loop seam is pad-only)
    t = i * beat
    if t < 5.0 or t >= 39.5 or 28.5 <= t < 32.4: continue
    if i % 2 == 0: add(mus, sweep(100, 45, .18, .12), t)
    else: add(mus, nz(.08, .028, 30, 3), t)
    add(mus, nz(.03, .009, 90), t + beat / 2)
mus += rng.standard_normal(len(mus)) * .003                    # vinyl hiss

fx = new()
# beat 1: room hush, big rumble, "oops" blip, scan hum, throb, flash + bass drop
x = lp(rng.standard_normal(int(SR * 4.3)), 120); add(fx, x * .02 * np.minimum(1, T(4.3) / .8), 0.0)
add(fx, growl(1.25, .55, 68, 92, True, 12, 3), T_RUM0 - .05)
add(fx, sine(880, .09, .05, dec=25), 1.42); add(fx, sine(587, .14, .05, dec=18), 1.5)          # oops blip
for k, t in enumerate(hook_throb_times()):
    add(fx, growl(.32, .16 + .03 * min(5, k), 60, 74, False, 2, 10 + k), t)
dd = T_SC1 - T_SC0; t_ = T(dd); f_ = 180 + 260 * (t_ / dd)
add(fx, (np.sin(2 * np.pi * np.cumsum(f_) / SR) + .4 * np.sin(4 * np.pi * np.cumsum(f_) / SR)) * .028 *
    np.minimum(1, t_ / .3) * np.minimum(1, (dd - t_) / .15 + .3), T_SC0)
dd = T_FLASH - T_SC1
x = lp(rng.standard_normal(int(SR * dd)), 8); add(fx, x * (T(dd) / dd) ** 2 * .2, T_SC1)
add(fx, sweep(70, 30, 1.3, .6, dec=2.6), T_FLASH); add(fx, nz(.25, .22, 18, 40), T_FLASH)
# beat 2: soft muffled bloops under a warm pad
for k in range(7): add(fx, muffle(gurgle(.5, .07, 3, 20 + k, 150)), ST['fed'] + .3 + k * .55)
add(fx, tri(nf(60), 4.0, .012, a=.8, dec=.3), ST['fed'])
# beat 3: fast-forward zip, then wet squeaks / gurgles rising
add(fx, sweep(300, 1400, .4, .05, dec=1), ST['empty']); whoosh(fx, ST['empty'], .4, .05, 6)
for k, t in enumerate(squeeze_times()):
    g = k / max(1, len(squeeze_times()) - 1)
    add(fx, gurgle(.45, .07 + .06 * g, 3 + k % 2, 40 + k, 200 + 30 * k), t + .05)
    add(fx, growl(.5, .1 + .12 * g, 80, 100, True, 2, 60 + k), t)
add(fx, growl(.8, .18, 85, 105, True, 5, 77), ST['empty'] + 1.7)
# wipes
for n in ('wave', 'sound', 'truth', 'eat', 'out'): whoosh(fx, ST[n] - .05, .45, .08)
x = rng.standard_normal(int(SR * .5)); add(fx, lp(x, 3) * np.sin(np.linspace(0, np.pi, len(x))) * .05, ST['wall'])  # dither fizz
# beat 4: sweep whoosh + low rolling rumble following the wave
whoosh(fx, ST['wave'] + .5, 1.2, .07, 30)
add(fx, growl(4.0, .32, 62, 84, True, 18, 90), ST['wave'] + .5)
for t in wave_ring_times(): add(fx, bloop(180, 360, .07, .04), t)
# beat 5: long gurgle + squelch pulses per ring
add(fx, growl(5.6, .3, 66, 90, True, 26, 101), ST['wall'] + .3)
for k in range(11): add(fx, sweep(150, 70, .22, .12, dec=9), ST['wall'] + .5 + k * .5)
for k in range(14): add(fx, nz(.06, .03, 40, 6), ST['wall'] + .6 + k * .38)
# beat 6: loud rumble peak + ring pops
add(fx, growl(2.2, .6, 64, 98, True, 16, 120), ST['sound'] + .15)
add(fx, growl(2.0, .5, 70, 104, True, 14, 121), ST['sound'] + 2.5)
for t in sound_ring_times(): add(fx, bloop(200, 420, .06, .03), t)
# beat 7: quiet "bloop" at A, soft tick-tock at B under a pad
add(fx, sweep(420, 180, .25, .1, dec=10), ST['truth'] + .8)
add(fx, sine(nf(76), .5, .03, dec=5), ST['truth'] + 2.1)
for k, t in enumerate(tick_times()): add(fx, sine(1500 if k % 2 == 0 else 1100, .05, .05, a=.001, dec=70), t)
add(fx, tri(nf(64), 3.5, .012, a=1.0, dec=.2), 32.4)
add(fx, growl(2.4, .2, 70, 90, True, 8, 140), 33.0)
# beat 8: gulp, warm swell, sounds muffle, exhale
add(fx, muffle(sweep(260, 120, .25, .1, dec=6), 20), BOLUS0); add(fx, muffle(nz(.2, .06, 20, 30)), BOLUS1)
add(fx, tri(nf(60), 4.0, .02, a=1.2, dec=.4), ST['eat'] + .3); add(fx, tri(nf(67), 4.0, .015, a=1.4, dec=.4), ST['eat'] + .3)
add(fx, muffle(growl(1.6, .14, 70, 85, False, 4, 150), 80), ST['eat'] + .1)
for k in range(3): add(fx, muffle(gurgle(.4, .05, 2, 160 + k, 140)), ST['eat'] + 1.8 + k * .7)
x = lp(rng.standard_normal(int(SR * 2.4)), 50); add(fx, x * np.sin(np.linspace(0, np.pi, len(x))) ** 1.5 * .06, ST['eat'] + 1.5)
# beat 9: outro chime, tiny rumble gag, belly pats (soft thumps); quiet tail into the loop
for i, n in enumerate([72, 76, 79, 84]): add(fx, sine(nf(n), 1.3, .04, a=.02, dec=2), ST['out'] + 1.0 + i * .09)
add(fx, growl(.45, .28, 78, 96, True, 3, 170), T_GAG - .02)
for t in pat_times(): add(fx, sweep(120, 60, .08, .16, dec=30) + nz(.08, .03, 60, 20), t)

mixx = mus * .9 + fx
mixx[:TAIL] += mixx[N:N + TAIL]                                 # wrap tails into the start -> seamless loop
mixx = mixx[:N]
mixx = mixx / np.max(np.abs(mixx)) * .89
out = Path(__file__).parent / "out" / "stomachgrowl_audio.wav"; out.parent.mkdir(exist_ok=True)
with wave.open(str(out), 'wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mixx * 32767).astype(np.int16).tobytes())
print('audio ok ->', out, f'{len(mixx) / SR:.2f} s')
