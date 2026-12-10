"""Lo-fi pad + gentle SFX for the breath-hold Short -> out/breath_audio.wav (loops seamlessly: tails wrap to the start)."""
import numpy as np, wave
from pathlib import Path
from scenes_breath import (TOTAL, SCN, T_IN0, T_IN1, T_Z0, T_FLASH, twitch_times, ping_times, ring_times, hplus_times)

SR = 44100; N = int(SR * TOTAL); TAIL = int(SR * 5)
rng = np.random.default_rng(3)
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
def breath(d, v=.08, k=40, rise=True):
    """soft airy breath: low-passed noise, swell in (inhale) or fade out (exhale)"""
    x = np.convolve(rng.standard_normal(int(SR * d)), np.ones(k) / k, 'same')
    u = np.linspace(0, 1, len(x))
    env = np.sin(np.pi * u) ** 1.5 * (0.6 + 0.4 * u if rise else 1 - 0.5 * u)
    return x * env * v
def whoosh(buf, t0, d=.5, v=.12, k=12):
    x = rng.standard_normal(int(SR * d)); env = np.sin(np.linspace(0, np.pi, len(x)))
    add(buf, np.convolve(x, np.ones(k) / k, 'same') * env * v, t0)
def tick(f=1800, v=.06): return sine(f, .05, v, a=.001, dec=70)

# ---- music: 80 bpm, 3 s bars, 10 bars = 30 s; minor-ish, last bar resolves into bar 1 across the loop ----
mus = new()
beat = 0.75
Dm, Bb, F, C = [50, 53, 57, 60], [46, 50, 53, 57], [41, 48, 53, 57], [48, 52, 55, 59]
bars = [Dm, Bb, F, C, Dm, Bb, F, C, Bb, C]
for b, ch in enumerate(bars):
    t0 = b * 3.0
    for n in ch: add(mus, tri(nf(n + 12), 4.2, .028, a=.35, dec=.45), t0)
    add(mus, sine(nf(ch[0] - 12), 3.6, .13, a=.03, dec=.55), t0)
    for k, n in enumerate([ch[1], ch[3], ch[2] + 12, ch[3]]):
        add(mus, sine(nf(n + 24), .5, .02, a=.01, dec=5), t0 + k * beat + beat / 2)
for i in range(40):  # soft drums only between the hook and the loop zoom (the loop seam is pad-only)
    t = i * beat
    if t < 3.0 or t >= 28.0: continue
    if i % 2 == 0: add(mus, sweep(105, 45, .18, .14), t)
    else: add(mus, nz(.08, .03, 30, 3), t)
    add(mus, nz(.03, .01, 90), t + beat / 2)
mus += rng.standard_normal(len(mus)) * .003  # vinyl hiss

# ---- sfx ----
fx = new()
# beat 1: soft inhale, freeze tick, dive whoosh, flash + bass hit
add(fx, breath(T_IN1 - T_IN0 + .15, .10, 30), T_IN0 - .05)
add(fx, tick(1700, .07), T_IN1); add(fx, tick(2600, .03), T_IN1 + .03)
dd = T_FLASH - T_Z0
x = np.convolve(rng.standard_normal(int(SR * dd)), np.ones(8) / 8, 'same')
add(fx, x * (T(dd) / dd) ** 2 * .2, T_Z0)
t_ = T(dd); f_ = 120 + 900 * (t_ / dd) ** 2
add(fx, np.sin(2 * np.pi * np.cumsum(f_) / SR) * .045 * (t_ / dd) ** 2, T_Z0)
add(fx, sweep(70, 30, 1.2, .55, dec=3.0), T_FLASH); add(fx, nz(.25, .22, 18, 40), T_FLASH)
# beat 2: gentle bubbling pad
bt = ST['alveolus'] + .2
while bt < ST['acid'] - .1:
    add(fx, sweep(300 + rng.random() * 260, 650 + rng.random() * 400, .07, .035, dec=28), bt)
    bt += .14 + rng.random() * .26
add(fx, tri(nf(69), 5.0, .012, a=1.0, dec=.2), ST['alveolus'])
# wipes
for n in ('acid', 'sensor', 'twitch'): whoosh(fx, ST[n] - .25, .45, .09)   # these wipes start 0.2 s early
whoosh(fx, ST['loop'] - .05, .45, .09)
# beat 3: rising pitch + soft pop per H+
d3 = 5.0; t3 = T(d3); f3 = 220 * 2 ** (t3 / d3)
add(fx, np.sin(2 * np.pi * np.cumsum(f3) / SR) * .025 * np.minimum(1, t3 / .8) * np.minimum(1, (d3 - t3) / .4), ST['acid'])
for k, t in enumerate(hplus_times()):
    add(fx, sweep(380 + 30 * k, 900 + 40 * k, .07, .06, dec=30), ST['acid'] + t)
# beat 4: sensor pings, speeding up
for k, t in enumerate(ping_times()):
    add(fx, sine(1318, .35, .05, dec=9), ST['sensor'] + t); add(fx, sine(1976, .25, .025, dec=12), ST['sensor'] + t + .01)
add(fx, sine(nf(81), .5, .04, dec=6), ST['sensor'] + 2.0); add(fx, sine(nf(88), .5, .03, dec=6), ST['sensor'] + 2.08)  # carotid inset pop
# beat 5: soft pulse that never stops (continues faintly under the struggle phase)
for t in ring_times(): add(fx, sine(98, .45, .16, a=.01, dec=7), ST['rhythm'] + t); add(fx, sine(392, .3, .03, dec=9), ST['rhythm'] + t)
add(fx, sweep(600, 380, .4, .04, dec=5), ST['rhythm'] + 1.3)   # brake drops in
for k in range(4): add(fx, sine(98, .4, .07, a=.01, dec=8), ST['twitch'] + .9 + k * 1.0)
# beat 6: muffled thumps + "blocked" tick
for k, t in enumerate(twitch_times()):
    add(fx, sweep(85, 42, .3, .22 + .02 * k, dec=10), ST['twitch'] + t); add(fx, nz(.08, .03, 40, 60), ST['twitch'] + t)
    add(fx, tick(520, .05), ST['twitch'] + t + .12); add(fx, tick(390, .04), ST['twitch'] + t + .16)
# beat 7: whoosh of air, relief chime
whoosh(fx, ST['gasp'] + .3, .7, .16, 20)
for i, n in enumerate([69, 73, 76, 81]): add(fx, sine(nf(n), 1.3, .05, a=.02, dec=2), ST['gasp'] + 1.0 + i * .08)
# beat 8: exhale settles back to rest (the inhale of beat 1 follows across the loop)
add(fx, breath(1.2, .07, 50, rise=False), ST['loop'] + .1)

mixx = mus * .9 + fx
mixx[:TAIL] += mixx[N:N + TAIL]  # wrap tails into the start -> seamless loop
mixx = mixx[:N]
mixx = mixx / np.max(np.abs(mixx)) * .89
out = Path(__file__).parent / "out" / "breath_audio.wav"; out.parent.mkdir(exist_ok=True)
with wave.open(str(out), 'wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mixx * 32767).astype(np.int16).tobytes())
print('audio ok ->', out)
