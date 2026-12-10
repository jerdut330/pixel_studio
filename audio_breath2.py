"""Lo-fi pad + gentle SFX for the breath-hold Short v2 -> out/breath2_audio.wav (45.0 s, loops: tails wrap to the start)."""
import numpy as np, wave
from pathlib import Path
from scenes_breath2 import (TOTAL, SCN, T_BLINK, T_IN0, T_IN1, T_SC0, T_SC1, T_FLASH, hook_heart_times, twitch_times,
                            ping_times, ring_times, hplus_times, PINGS5, PAD_T)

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
    x = np.convolve(rng.standard_normal(int(SR * d)), np.ones(k) / k, 'same')
    u = np.linspace(0, 1, len(x))
    env = np.sin(np.pi * u) ** 1.5 * (0.6 + 0.4 * u if rise else 1 - 0.5 * u)
    return x * env * v
def whoosh(buf, t0, d=.5, v=.12, k=12):
    x = rng.standard_normal(int(SR * d)); env = np.sin(np.linspace(0, np.pi, len(x)))
    add(buf, np.convolve(x, np.ones(k) / k, 'same') * env * v, t0)
def tick(f=1800, v=.06): return sine(f, .05, v, a=.001, dec=70)
def lubdub(buf, t, v=1.0):
    add(buf, sweep(70, 40, .16, .32 * v, dec=14), t); add(buf, sweep(80, 48, .12, .22 * v, dec=16), t + .16)

# ---- music: 80 bpm, 3 s bars, 15 bars = 45 s; last bar resolves into bar 1 across the loop ----
mus = new()
beat = 0.75
Dm, Bb, F, C, Gm, A = [50, 53, 57, 60], [46, 50, 53, 57], [41, 48, 53, 57], [48, 52, 55, 59], [43, 50, 55, 58], [45, 49, 52, 57]
bars = [Dm, Bb, F, C, Dm, Bb, F, C, Gm, Bb, F, C, Bb, C, A]
for b, ch in enumerate(bars):
    t0 = b * 3.0
    warm = 1.3 if b >= 13 else 1.0                             # warm swell under the relief/exhale
    for n in ch: add(mus, tri(nf(n + 12), 4.2, .028 * warm, a=.35, dec=.45), t0)
    add(mus, sine(nf(ch[0] - 12), 3.6, .13, a=.03, dec=.55), t0)
    for k, n in enumerate([ch[1], ch[3], ch[2] + 12, ch[3]]):
        add(mus, sine(nf(n + 24), .5, .02, a=.01, dec=5), t0 + k * beat + beat / 2)
for i in range(60):                                            # soft drums only inside (the loop seam is pad-only)
    t = i * beat
    if t < 5.0 or t >= 39.5: continue
    if i % 2 == 0: add(mus, sweep(105, 45, .18, .14), t)
    else: add(mus, nz(.08, .03, 30, 3), t)
    add(mus, nz(.03, .01, 90), t + beat / 2)
mus += rng.standard_normal(len(mus)) * .003                    # vinyl hiss

fx = new()
# beat 1: blink tick, soft inhale, freeze tick, scan hum rising, heartbeat building, dive whoosh, flash + bass drop
add(fx, tick(2400, .02), T_BLINK)
add(fx, breath(T_IN1 - T_IN0 + .15, .10, 30), T_IN0 - .05)
add(fx, tick(1700, .07), T_IN1); add(fx, tick(2600, .03), T_IN1 + .03)
dd = T_SC1 - T_SC0; t_ = T(dd); f_ = 180 + 260 * (t_ / dd)
add(fx, (np.sin(2 * np.pi * np.cumsum(f_) / SR) + .4 * np.sin(4 * np.pi * np.cumsum(f_) / SR)) * .03 *
    np.minimum(1, t_ / .3) * np.minimum(1, (dd - t_) / .15 + .3), T_SC0)
for k, ht in enumerate(hook_heart_times()): lubdub(fx, ht, 0.6 + 0.1 * min(4, k))
dd = T_FLASH - T_SC1
x = np.convolve(rng.standard_normal(int(SR * dd)), np.ones(8) / 8, 'same'); add(fx, x * (T(dd) / dd) ** 2 * .22, T_SC1)
add(fx, sweep(70, 30, 1.3, .6, dec=2.6), T_FLASH); add(fx, nz(.25, .22, 18, 40), T_FLASH)
# beat 2: soft bubbling pad
bt = ST['alveolus'] - .6
while bt < ST['acid'] - .1:
    add(fx, sweep(300 + rng.random() * 260, 650 + rng.random() * 400, .07, .035, dec=28), bt)
    bt += .14 + rng.random() * .26
add(fx, tri(nf(69), 5.0, .012, a=1.0, dec=.2), ST['alveolus'])
# wipes
for n in ('acid', 'brain', 'twitch', 'out'): whoosh(fx, ST[n] - .05, .45, .09)
# beat 3: rising pitch + soft pop per H+
d3 = 5.0; t3 = T(d3); f3 = 220 * 2 ** (t3 / d3)
add(fx, np.sin(2 * np.pi * np.cumsum(f3) / SR) * .025 * np.minimum(1, t3 / .8) * np.minimum(1, (d3 - t3) / .4), ST['acid'])
for k, t in enumerate(hplus_times()): add(fx, sweep(380 + 30 * k, 900 + 40 * k, .07, .06, dec=30), t)
# beats 4-5: low drone, ping per H+ (speeding up), soft alarm trill in beat 5
dr = T(10.0); add(fx, (np.sin(2 * np.pi * 55 * dr) + .5 * np.sin(2 * np.pi * 82.5 * dr)) * .035 * np.minimum(1, dr / 1.0) * np.minimum(1, (10 - dr) / .6), ST['brain'])
for t in ping_times():
    v = 1.0 if t < ST['sensor'] else 1.25
    add(fx, sine(1318, .35, .045 * v, dec=9), t); add(fx, sine(1976, .25, .022 * v, dec=12), t + .01)
for k, p in enumerate(PINGS5):
    if k % 3 == 2:
        for j in range(4): add(fx, sine(2093 if j % 2 == 0 else 2349, .06, .018, a=.002, dec=30), ST['sensor'] + p + .05 + j * .05)
# beat 6: steady pulse that never stops; brake thud when the hold presses down
for t in ring_times(): add(fx, sine(98, .45, .16, a=.01, dec=7), t); add(fx, sine(392, .3, .03, dec=9), t)
add(fx, sweep(120, 55, .35, .25, dec=9), ST['rhythm'] + PAD_T + .4); add(fx, nz(.1, .05, 30, 60), ST['rhythm'] + PAD_T + .4)
for k in range(4): add(fx, sine(98, .4, .06, a=.01, dec=8), ST['twitch'] + .9 + k * 1.0)    # rhythm continues faintly
# beat 7: muffled thumps + "blocked" tick
for k, t in enumerate(twitch_times()):
    add(fx, sweep(85, 42, .3, .2 + .015 * k, dec=10), t); add(fx, nz(.08, .03, 40, 60), t)
    add(fx, tick(520, .05), t + .12); add(fx, tick(390, .04), t + .16)
# beat 8: whoosh of air, relief chime
whoosh(fx, ST['gasp'] + .15, .7, .17, 20)
for i, n in enumerate([69, 73, 76, 81]): add(fx, sine(nf(n), 1.3, .05, a=.02, dec=2), ST['gasp'] + 1.0 + i * .08)
# beat 9: exhale; beat 10: quiet tail + blink tick (the beat-1 tick follows across the loop)
add(fx, breath(2.8, .075, 50, rise=False), ST['out'] + .3)
add(fx, tick(2400, .02), 44.25)

mixx = mus * .9 + fx
mixx[:TAIL] += mixx[N:N + TAIL]                                 # wrap tails into the start -> seamless loop
mixx = mixx[:N]
mixx = mixx / np.max(np.abs(mixx)) * .89
out = Path(__file__).parent / "out" / "breath2_audio.wav"; out.parent.mkdir(exist_ok=True)
with wave.open(str(out), 'wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mixx * 32767).astype(np.int16).tobytes())
print('audio ok ->', out, f'{len(mixx) / SR:.2f} s')
