"""Lo-fi pad + gentle SFX for 04 Brain freeze -> out/brainfreeze_audio.wav (45.0 s, loops: tails wrap to the start)."""
import numpy as np, wave
from pathlib import Path
from scenes_brainfreeze import (TOTAL, SCN, T_SC0, T_SC1, T_FLASH, hook_throb_times, spark_times, pulse_times,
                                arrival_times)

SR = 44100; N = int(SR * TOTAL); TAIL = int(SR * 5)
rng = np.random.default_rng(4)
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
def tick(f=1800, v=.06): return sine(f, .05, v, a=.001, dec=70)
def crunch(buf, t, v=1.0):
    for k in range(7):
        add(buf, nz(.05, .16 * v * (1 - k / 9), 45, 2 + k % 3), t + k * .028 + rng.random() * .01)
    add(buf, sweep(240, 120, .12, .06 * v, dec=20), t)

# ---- music: 80 bpm, 3 s bars, 15 bars = 45 s; cool minor through the pain, warm major at the relief ----
mus = new()
beat = 0.75
Am, F_, C, G, Dm, E, Fm = [57, 60, 64, 67], [53, 57, 60, 64], [48, 55, 60, 64], [43, 50, 55, 59], [50, 53, 57, 60], [52, 56, 59, 64], [53, 56, 60, 65]
bars = [C, Am, F_, G, Am, F_, Dm, E, Am, F_, Dm, E, F_, G, C]
for b, ch in enumerate(bars):
    t0 = b * 3.0
    warm = 1.3 if b >= 12 else 1.0
    for n in ch: add(mus, tri(nf(n + 12), 4.2, .026 * warm, a=.35, dec=.45), t0)
    add(mus, sine(nf(ch[0] - 12), 3.6, .12, a=.03, dec=.55), t0)
    for k, n in enumerate([ch[1], ch[3], ch[2] + 12, ch[3]]):
        add(mus, sine(nf(n + 24), .5, .018, a=.01, dec=5), t0 + k * beat + beat / 2)
for i in range(60):                                            # soft drums only inside (loop seam is pad-only)
    t = i * beat
    if t < 5.0 or t >= 39.5 or 28.5 <= t < 32.4: continue     # quiet at the twist
    if i % 2 == 0: add(mus, sweep(105, 45, .18, .13), t)
    else: add(mus, nz(.08, .03, 30, 3), t)
    add(mus, nz(.03, .01, 90), t + beat / 2)
mus += rng.standard_normal(len(mus)) * .003                    # vinyl hiss

fx = new()
# beat 1: cone whoosh, crunch bite, freeze "tink", throb building, scan hum, flash + bass drop
whoosh(fx, 0.38, .4, .06, 16)
crunch(fx, 1.42)
add(fx, sine(2637, .7, .07, a=.002, dec=5), 2.0); add(fx, sine(3951, .5, .035, a=.002, dec=7), 2.01)   # freeze tink
for k, t in enumerate(hook_throb_times()):
    add(fx, sweep(75, 42, .22, .25 + .04 * min(5, k), dec=10), t)
dd = T_SC1 - T_SC0; t_ = T(dd); f_ = 180 + 260 * (t_ / dd)
add(fx, (np.sin(2 * np.pi * np.cumsum(f_) / SR) + .4 * np.sin(4 * np.pi * np.cumsum(f_) / SR)) * .03 *
    np.minimum(1, t_ / .3) * np.minimum(1, (dd - t_) / .15 + .3), T_SC0)
dd = T_FLASH - T_SC1
x = np.convolve(rng.standard_normal(int(SR * dd)), np.ones(8) / 8, 'same'); add(fx, x * (T(dd) / dd) ** 2 * .2, T_SC1)
add(fx, sweep(70, 30, 1.3, .6, dec=2.6), T_FLASH); add(fx, nz(.25, .22, 18, 40), T_FLASH)
# beat 2: icy shimmer + low drone
for k in range(28):
    add(fx, sine(2000 + rng.random() * 2400, .25, .012, a=.002, dec=14), ST['palate'] + .1 + k * .14 + rng.random() * .05)
dr = T(4.0); add(fx, np.sin(2 * np.pi * 55 * dr) * .03 * np.minimum(1, dr / .8) * np.minimum(1, (4 - dr) / .5), ST['palate'])
# wipes
for n in ('route', 'brain', 'artery', 'truth', 'warm', 'out'): whoosh(fx, ST[n] - .05, .45, .08)
# beat 3: crackle per spark, rising pitch
d3 = 4.0; t3 = T(d3); f3 = 300 * 2 ** (t3 / d3)
add(fx, np.sin(2 * np.pi * np.cumsum(f3) / SR) * .02 * np.minimum(1, t3 / .6) * np.minimum(1, (d3 - t3) / .4), ST['endings'])
for k, t in enumerate(spark_times()):
    add(fx, nz(.04, .09, 60, 1), t); add(fx, sine(1500 + 40 * k, .06, .03, a=.001, dec=40), t + .01)
# beats 4-5, 7B: tick train per nerve pulse, low sweep under the route
for t in pulse_times(): add(fx, tick(1200 if t < 28 else 900, .035), t)
add(fx, sweep(60, 110, 4.4, .08, dec=.3), ST['route'])
# beat 5: orange throb + forehead ping
for k in range(12): add(fx, sweep(90, 50, .3, .18, dec=8), 18.0 + k * 0.5)
for k in range(12): add(fx, sine(1760, .3, .03, dec=10), 18.02 + k * 0.5)
for t in arrival_times(): add(fx, sine(660, .12, .02, dec=20), t)
# beat 6: flow whoosh + soft question chime
for k in range(5): whoosh(fx, ST['artery'] + .3 + k * .9, .7, .05, 30)
add(fx, sine(nf(76), .6, .04, dec=4), ST['artery'] + 1.3); add(fx, sine(nf(79), .8, .04, dec=3), ST['artery'] + 1.55)
# beat 7: "bloop" at A (probe touch, nothing happens), warm pad
add(fx, sweep(420, 180, .25, .1, dec=10), ST['truth'] + 1.1)
add(fx, tri(nf(64), 7.0, .012, a=1.0, dec=.2), ST['truth'])
# beat 8: warm swell, exhale
add(fx, tri(nf(60), 4.0, .02, a=1.2, dec=.4), ST['warm'] + .3); add(fx, tri(nf(67), 4.0, .015, a=1.4, dec=.4), ST['warm'] + .3)
x = np.convolve(rng.standard_normal(int(SR * 2.4)), np.ones(50) / 50, 'same')
add(fx, x * np.sin(np.linspace(0, np.pi, len(x))) ** 1.5 * .07, ST['warm'] + 1.2)
# beat 9: outro chime + tiny gag whoosh; quiet tail into the loop
for i, n in enumerate([72, 76, 79, 84]): add(fx, sine(nf(n), 1.3, .04, a=.02, dec=2), ST['out'] + 1.4 + i * .09)
whoosh(fx, 43.0, .3, .05, 16); whoosh(fx, 43.8, .3, .05, 16)

mixx = mus * .9 + fx
mixx[:TAIL] += mixx[N:N + TAIL]                                 # wrap tails into the start -> seamless loop
mixx = mixx[:N]
mixx = mixx / np.max(np.abs(mixx)) * .89
out = Path(__file__).parent / "out" / "brainfreeze_audio.wav"; out.parent.mkdir(exist_ok=True)
with wave.open(str(out), 'wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mixx * 32767).astype(np.int16).tobytes())
print('audio ok ->', out, f'{len(mixx) / SR:.2f} s')
