"""Lo-fi pad + sweat SFX for 09 Sweat has no smell -> out/sweat_audio.wav (45.0 s, loops: tails wrap to the start).
Copied from audio_bruise.py (08); new cues for this beat sheet. All synthesized in numpy: sweat plip, sleeve rustle, double
sniff, "bleh", scan hum, throb, flash + bass drop, trickle + drip, thick glugs + slide, low sting + murmur, tension drone,
gate clunks + proton blips, snip click, bead plink, pop + whiff, curl pops, record scratch, shrug hum, wave swishes, puff,
boing, chime at the hook-caption pop."""
import numpy as np, wave
from pathlib import Path
from scenes_sweat import TOTAL, T_SC0, T_SC1, T_FLASH, T_GRAB, T_SNIP, T_KNOCK, T_FREE, T_WAVE0, T_WAVE1, T_PUFF, T_C1, T_C2, hook_throb_times, wipe_times, pop_times

SR = 44100; N = int(SR * TOTAL); TAIL = int(SR * 5)
rng = np.random.default_rng(9)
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
def hollow_pop(v=.12, f=520):
    t = T(.25); return (np.sin(2 * np.pi * np.cumsum(f * (1 + 1.5 * np.exp(-t * 40))) / SR) * np.exp(-t * 22)) * v
def bloop(v=.06, f0=300, f1=700, d=.12):
    t = T(d); f = f0 + (f1 - f0) * (t / d) ** .5
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) * v
def squelch(v=.06, d=.35, seed=1):
    r = np.random.default_rng(seed); t = T(d)
    x = lp(r.standard_normal(len(t)), 25) * (1 + .8 * np.sin(2 * np.pi * (30 + 40 * t / d) * t))
    return x * np.sin(np.pi * t / d) ** 2 * v * 3
def click(f=3200, v=.06):
    out = sine(f, .03, v, a=.0005, dec=120); n_ = nz(.02, v * .5, 150); out[:len(n_)] += n_; return out
def snip(v=.08):
    out = np.zeros(int(SR * .12)); a_ = click(4200, v); b_ = click(2800, v * .9)
    out[:len(a_)] += a_; i = int(SR * .055); out[i:i + len(b_)] += b_[:len(out) - i]; return out
def thud(v=.5):
    t = T(.35); return (np.sin(2 * np.pi * np.cumsum(110 * np.exp(-t * 9) + 45) / SR) * np.exp(-t * 14) * v
                        + lp(rng.standard_normal(len(t)), 6) * np.exp(-t * 40) * v * .5)
def oof(v=.09):
    """a short vocal-ish 'oof': two formant sines gliding down, breathy noise"""
    t = T(.32); env = np.sin(np.pi * np.clip(t / .32, 0, 1)) ** .7
    f0 = 260 - 90 * t / .32
    x = np.sin(2 * np.pi * np.cumsum(f0) / SR) + .5 * np.sin(2 * np.pi * np.cumsum(f0 * 2.6) / SR)
    return (x * .7 + lp(rng.standard_normal(len(t)), 4) * .25) * env * v

def sniff(d=.3, v=.07):
    """a short breathy in-sniff: band noise rising in pitch"""
    n = int(SR * d); x = rng.standard_normal(n); x = x - lp(x, 9); x = lp(x, 3); u = np.linspace(0, 1, n)
    return x * (u ** .6) * np.minimum(1, (1 - u) / .12) * v
def bleh(v=.09):
    t = T(.5); f0 = 210 - 70 * t / .5 + 8 * np.sin(2 * np.pi * 17 * t); env = np.sin(np.pi * np.clip(t / .5, 0, 1)) ** .6
    x = sum(a * np.sin(2 * np.pi * np.cumsum(f0 * k) / SR) for k, a in ((1, .8), (2.1, .45), (3.3, .28), (5.1, .12)))
    return x * env * v
def glug(v=.1, f=150):
    t = T(.28); fr = f * (1 + .9 * np.sin(np.pi * t / .28) ** 2); return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * t / .28) * v
def clunk(v=.12):
    return thud(v * 1.5)[:int(SR * .3)] + np.pad(sine(330, .12, v * .5, a=.001, dec=40), (0, int(SR * .3) - int(SR * .12)))
def whiff(d=.7, v=.06):
    n = int(SR * d); x = lp(rng.standard_normal(n), 14) - lp(rng.standard_normal(n), 60); return x * np.sin(np.linspace(0, np.pi, n)) ** 1.5 * v * 2.5

# ---- music: 3 s bars, 15 bars; light at the start, sneaky for the suspects, tense inside, warm payoff ----
mus = new(); beat = 0.75
C, Am, F_, G_, Dm, Em, E_ = [48, 55, 60, 64], [57, 60, 64, 67], [53, 57, 60, 65], [55, 59, 62, 67], [50, 53, 57, 62], [52, 55, 59, 64], [52, 56, 59, 64]
bars = [C, Am, F_, Dm, Em, Am, Dm, E_, Am, F_, G_, C, F_, G_, C]
for b, ch in enumerate(bars):
    t0 = b * 3.0; warm = 1.25 if b >= 12 or b < 1 else 1.0
    for n in ch: add(mus, tri(nf(n + 12), 4.2, .022 * warm, a=.35, dec=.45), t0)
    add(mus, sine(nf(ch[0] - 12), 3.6, .1, a=.03, dec=.55), t0)
    for k, n in enumerate([ch[0] + 12, ch[2], ch[1] + 12, ch[3]]): add(mus, sine(nf(n + 24), .45, .015, a=.01, dec=6), t0 + k * beat + beat / 2)
for i in range(60):                                             # soft drums only inside (the loop seam is pad + hush)
    t = i * beat
    if t < 4.6 or t >= 36.4 or 26.9 <= t < 29.2: continue
    if i % 2 == 0: add(mus, sweep(100, 45, .18, .12), t)
    else: add(mus, nz(.08, .028, 30, 3), t)
    add(mus, nz(.03, .009, 90), t + beat / 2)
mus += rng.standard_normal(len(mus)) * .003

fx = new()
add(fx, lp(rng.standard_normal(int(SR * 4.2)), 160) * .014, 0.0); add(fx, lp(rng.standard_normal(int(SR * 8.6)), 160) * .014, 36.4)     # hot-day hush, wraps
# beat 1
add(fx, sine(1500, .25, .03, a=.002, dec=14), .42); add(fx, bloop(.05, 900, 1500, .09), .8)                       # sun ping, sweat plip
add(fx, nz(.35, .05, 9, 5) * np.sin(np.linspace(0, np.pi, int(SR * .35))), .75)                                   # sleeve rustle
add(fx, sniff(.18, .08), 1.2); add(fx, sniff(.24, .1), 1.42); add(fx, bleh(.1), 1.74)
for k in range(3): add(fx, whiff(.5, .035), 1.75 + .28 * k)
for k, t in enumerate(hook_throb_times()): add(fx, sweep(90, 45, .22, .22 + .03 * min(5, k), dec=12), t)
dd = T_SC1 - T_SC0; t_ = T(dd); f_ = 180 + 260 * (t_ / dd)
add(fx, (np.sin(2 * np.pi * np.cumsum(f_) / SR) + .4 * np.sin(4 * np.pi * np.cumsum(f_) / SR)) * .028 * np.minimum(1, t_ / .3) * np.minimum(1, (dd - t_) / .15 + .3), T_SC0)
dd = T_FLASH - T_SC1; x = lp(rng.standard_normal(int(SR * dd)), 8); add(fx, x * (T(dd) / dd) ** 2 * .2, T_SC1)
add(fx, sweep(70, 30, 1.3, .6, dec=2.6), T_FLASH); add(fx, nz(.25, .22, 18, 40), T_FLASH)
for t in wipe_times(): whoosh(fx, t - .05, .45, .08)
# beat 2: clear trickle up the duct, drip at the pore, a second one
for k in range(14): add(fx, bloop(.022 + .008 * (k % 3), 700 + 60 * k, 1150 + 70 * k, .07), 5.15 + k * .135)
add(fx, bloop(.09, 500, 1500, .14), 7.0); add(fx, bloop(.07, 620, 1700, .12), 7.9); add(fx, sine(nf(88), .5, .018, dec=6), 7.05)
# beat 3: thick glugs, a slow slide, low drone
for k in range(5): add(fx, glug(.09, 150 - 8 * k), 9.0 + k * .27)
add(fx, squelch(.05, .7, 3), 10.3); add(fx, glug(.08, 110), 11.05)
t_ = T(3.6); add(fx, np.sin(2 * np.pi * 73 * t_) * .03 * np.minimum(1, t_ / .6) * np.minimum(1, (3.6 - t_) / .5), 8.9)
# beat 4: flicker ticks, low sting as the lights come up, a crowd-like murmur, cream slide
for k in range(8): add(fx, click(1500 + 130 * (k % 3), .025), 13.3 + k / 11)
add(fx, tri(nf(40), 1.8, .09, a=.01, dec=1.6), 14.0); add(fx, tri(nf(47), 1.8, .05, a=.01, dec=1.6), 14.0); add(fx, tri(nf(51), 1.6, .04, a=.02, dec=1.6), 14.05)
t_ = T(2.6); mm = sum(np.sin(2 * np.pi * np.cumsum(f * (1 + .03 * np.sin(2 * np.pi * r * t_ + p))) / SR) for f, r, p in ((170, 3.1, 0), (205, 2.3, 1), (262, 3.7, 2), (310, 2.9, 4)))
add(fx, mm * (1 + .6 * np.sin(2 * np.pi * 5.3 * t_)) * .007 * np.sin(np.pi * t_ / 2.6), 14.0)
add(fx, squelch(.06, 1.0, 5), 14.9)
# beat 5: zoom whoosh, tension drone, the wall looms
whoosh(fx, 17.0, .6, .07, 18)
t_ = T(4.0); add(fx, (np.sin(2 * np.pi * 98 * t_) + .5 * np.sin(2 * np.pi * 147.5 * t_)) * .014 * np.minimum(1, t_ / .8) * np.minimum(1, (4.0 - t_) / .4), 16.7)
add(fx, sweep(60, 95, 1.2, .12, dec=.8) * np.linspace(0, 1, int(SR * 1.2)), 19.3); whoosh(fx, 20.4, .6, .1, 20)
# beat 6: gate clunks (open out, shut, open in), proton blips
for t, v in ((22.0, .10), (22.75, .16), (23.12, .12)): add(fx, clunk(v), t)
for k in range(9): add(fx, sine(nf(84 + (k * 5) % 12), .08, .02, a=.002, dec=30), 21.6 + k * .22)
add(fx, bloop(.06, 300, 700, .16), 23.45)
# beat 7: clamp closes, snip, bead plinks away, rattle of the struggle, pad swell
add(fx, clunk(.09), T_GRAB - .03); add(fx, snip(.13), T_SNIP - .03); add(fx, sine(nf(91), .3, .03, dec=9), T_SNIP + .05); add(fx, sine(nf(86), .4, .02, dec=8), T_SNIP + .3)
for k in range(9): add(fx, click(1300 + 90 * (k % 4), .03), 27.15 + k * .13)
add(fx, tri(nf(64), 2.4, .02, a=1.4, dec=.3), 26.6); add(fx, tri(nf(68), 2.2, .016, a=1.5, dec=.3), 26.9)
# beat 8: pop, whiff, rising bass, neighbours pop
add(fx, hollow_pop(.2, 520), T_KNOCK); add(fx, whiff(.9, .07), T_KNOCK + .15)
for i, n in enumerate([76, 80, 83]): add(fx, sine(nf(n), .8, .028, dec=3.5), T_FREE - .1 + i * .1)
t_ = T(2.6); add(fx, np.sin(2 * np.pi * np.cumsum(45 + 50 * (t_ / 2.6) ** 1.5) / SR) * .12 * (t_ / 2.6) * np.minimum(1, (2.6 - t_) / .15), 29.95)
for k, t in enumerate(pop_times()): add(fx, hollow_pop(.07 if t < 32.6 else .045, 430 + 60 * ((k * 5) % 7)), t)
# beat 9: record scratch, calm pad, two chips
add(fx, sweep(900, 200, .18, .12, dec=6), 32.7); add(fx, nz(.18, .06, 12, 2), 32.7)
add(fx, tri(nf(60), 3.0, .018, a=.8, dec=.4), 33.0); add(fx, tri(nf(67), 3.0, .014, a=.9, dec=.4), 33.1)
add(fx, sine(nf(72), .6, .03, dec=5), T_C1); add(fx, sine(nf(79), .7, .035, dec=4), T_C2); whoosh(fx, 35.3, .9, .05, 26)
# beat 10: reverse scan hum, sigh chime, sniff, "eh" shrug, wave swishes, puff, boing + yuck, settle chime
dd = 1.8; t_ = T(dd); f_ = 440 - 260 * (t_ / dd); add(fx, np.sin(2 * np.pi * np.cumsum(f_) / SR) * .02 * np.sin(np.pi * t_ / dd), 36.8)
for i, n in enumerate([72, 76, 79, 84]): add(fx, sine(nf(n), 1.3, .035, a=.02, dec=2), 38.75 + i * .09)
add(fx, sniff(.2, .08), 39.45); add(fx, sniff(.2, .08), 39.66)
add(fx, sine(nf(62), .22, .05, a=.02, dec=8), 39.9); add(fx, sine(nf(66), .3, .05, a=.02, dec=7), 40.1)
for k in range(7): whoosh(fx, T_WAVE0 + k / 7.2, .14, .05, 10)
add(fx, whiff(.6, .09), T_PUFF - .05); add(fx, hollow_pop(.12, 360), T_PUFF)
t_ = T(.5); add(fx, np.sin(2 * np.pi * np.cumsum(220 + 160 * np.sin(2 * np.pi * 9 * t_) * np.exp(-t_ * 6)) / SR) * np.exp(-t_ * 6) * .12, T_PUFF + .12)
add(fx, bleh(.06), T_PUFF + .3); add(fx, nz(.35, .04, 9, 5) * np.sin(np.linspace(0, np.pi, int(SR * .35))), 42.6)
add(fx, sine(nf(79), .9, .03, dec=3), 43.7)                      # H1 pops back in

mixx = mus * .9 + fx
mixx[:TAIL] += mixx[N:N + TAIL]                                  # wrap tails into the start -> seamless loop
mixx = mixx[:N]
mixx = mixx / np.max(np.abs(mixx)) * .89
out = Path(__file__).parent / "out" / "sweat_audio.wav"; out.parent.mkdir(exist_ok=True)
with wave.open(str(out), 'wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mixx * 32767).astype(np.int16).tobytes())
print('audio ok ->', out, f'{len(mixx) / SR:.2f} s')
