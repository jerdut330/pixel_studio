"""Lo-fi pad + gentle SFX for the gum Short -> out/gum_audio.wav (loops seamlessly: tails wrap to the start)."""
import numpy as np, wave
from pathlib import Path
from scenes_gum import TOTAL, thump_times, T_CRACK, T_BREAK, T_INSET, T_DROP, T_DIVE, T_CUT

SR = 44100; N = int(SR * TOTAL); TAIL = int(SR * 5)
rng = np.random.default_rng(0)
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

# ---- music: 80 bpm, 3 s bars, 10 bars = 30 s; last bar (G) resolves into bar 1 (C) across the loop ----
mus = new()
beat = 0.75
C, Am, F, Gc = [48, 52, 55, 59], [45, 52, 57, 60], [41, 48, 53, 57], [43, 50, 55, 59]
bars = [C, Am, F, Gc, C, Am, F, Gc, F, Gc]
for b, ch in enumerate(bars):
    t0 = b * 3.0
    for n in ch: add(mus, tri(nf(n + 12), 4.2, .03, a=.35, dec=.45), t0)
    add(mus, sine(nf(ch[0] - 12), 3.6, .14, a=.03, dec=.55), t0)
    for k, n in enumerate([ch[1], ch[3], ch[2] + 12, ch[3]]):  # soft arpeggio
        add(mus, sine(nf(n + 24), .5, .022, a=.01, dec=5), t0 + k * beat + beat / 2)
for i in range(40):  # drums only between the hook and the loop zoom (so the loop seam is pad-only)
    t = i * beat
    if t < 3.0 or t >= 28.0: continue
    if i % 2 == 0: add(mus, sweep(105, 45, .18, .16), t)
    else: add(mus, nz(.08, .035, 30, 3), t)
    add(mus, nz(.03, .012, 90), t + beat / 2)
mus += rng.standard_normal(len(mus)) * .003  # vinyl hiss

# ---- sfx ----
fx = new()
add(fx, sweep(230, 85, .28, .26, dec=6), T_DROP - .05); add(fx, nz(.12, .04, 25, 10), T_DROP - .05)  # soft gulp at the mouth
# dive: rising whoosh into a bass boom at the cut
dd = T_CUT - T_DIVE
x = np.convolve(rng.standard_normal(int(SR * dd)), np.ones(8) / 8, 'same')
add(fx, x * (T(dd) / dd) ** 2 * .22, T_DIVE)
t_ = T(dd); f_ = 120 + 900 * (t_ / dd) ** 2
add(fx, np.sin(2 * np.pi * np.cumsum(f_) / SR) * .05 * (t_ / dd) ** 2, T_DIVE)
add(fx, sweep(72, 32, 1.1, .55, dec=3.2), T_CUT)  # boom
add(fx, nz(.25, .25, 18, 40), T_CUT)
for k in range(7): add(fx, sine(2093 + 300 * (k % 3), .1, .025, dec=25), .3 + k * .38)  # sparkle
add(fx, sweep(300, 900, .25, .05, dec=6), 2.95); whoosh(fx, 2.95, .4, .1)  # short sweep into stomach
bt = 3.4  # bubbling
while bt < 10.2:
    add(fx, sweep(260 + rng.random() * 300, 700 + rng.random() * 500, .06, .045, dec=30), bt)
    bt += .12 + rng.random() * .25
pent = [72, 74, 76, 79, 81, 84]
tk = 6.3  # light tinkles while pixels peel off (acid beat 6-10 s)
while tk < 9.8:
    add(fx, sine(nf(pent[rng.integers(len(pent))] + 12), .3, .03, dec=10), tk); tk += .45 + rng.random() * .4
# pylorus beat (10-13 s): two soft stomach squeezes, squish through the pylorus, slide into the duodenum
for t0 in (10.0, 10.75):
    add(fx, sweep(70, 45, .7, .14, dec=2.5), t0); add(fx, nz(.6, .025, 4, 60), t0)
sq_ = np.convolve(rng.standard_normal(int(SR * .5)), np.ones(30) / 30, 'same')
t_ = T(.5); add(fx, sq_ * np.sin(np.pi * t_ / .5) * .5 * (1 + .5 * np.sin(2 * np.pi * 9 * t_)), 11.1)   # squish
add(fx, sweep(320, 120, .4, .09, dec=5), 11.15)
add(fx, sine(520, .08, .07, dec=30), 11.62); add(fx, sweep(260, 600, .1, .05, dec=20), 11.62)          # soft pop out of the ring
whoosh(fx, 11.8, .9, .05, 30)                                                                          # slide down the duodenum
whoosh(fx, 12.95, .45, .1)
for vt in thump_times():  # peristalsis thumps
    add(fx, sweep(90, 50, .22, .2, dec=12), 13.0 + vt); add(fx, nz(.06, .03, 40, 30), 13.0 + vt)
# fast-forward whoosh + ticks
x = rng.standard_normal(int(SR * 3.6)); x = np.convolve(x, np.ones(6) / 6, 'same')
env = np.minimum(1, T(3.6) / .6) * np.minimum(1, (3.6 - T(3.6)) / .5)
add(fx, x * env * .05, 20.1); add(fx, sweep(150, 1100, 1.0, .05, dec=1), 20.0)
for k in range(18): add(fx, sine(3200, .03, .03, dec=60), 20.2 + k * .2)
for t in (21.3, 22.6): add(fx, sine(1568, .15, .07, dec=14), t); add(fx, sine(2093, .2, .05, dec=12), t + .05)
whoosh(fx, 23.95, .45, .1)
# glass crack + shards, then calm chord
tc = 24.0 + T_CRACK
add(fx, np.diff(nz(.25, .35, 25), prepend=0) * .8, tc)
for k in range(6): add(fx, sine(2600 + rng.random() * 2600, .25, .035, dec=14), 24.0 + T_BREAK + k * .06)
for i, n in enumerate([65, 69, 72, 76]): add(fx, sine(nf(n), 1.2, .05, a=.02, dec=2), 24.0 + T_INSET + i * .08)
whoosh(fx, 27.95, .5, .09)

mixx = mus * .9 + fx
mixx[:TAIL] += mixx[N:N + TAIL]  # wrap tails into the start -> seamless loop
mixx = mixx[:N]
mixx = mixx / np.max(np.abs(mixx)) * .89
out = Path(__file__).parent / "out" / "gum_audio.wav"; out.parent.mkdir(exist_ok=True)
with wave.open(str(out), 'wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mixx * 32767).astype(np.int16).tobytes())
print('audio ok ->', out)
