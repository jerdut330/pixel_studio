"""Lo-fi pad + bruise SFX for 08 Bruise -> out/bruise_audio.wav (45.0 s, loops: tails wrap to the start).
Copied from audio_sunburn_b.py (07 B); new cues for this beat sheet. All synthesized in numpy: room hush, slide steps,
shin thud + table knock + "oof", hop taps, scan hum, throb, flash + bass drop, wet crack, drips, slow throb, cell pops,
tension drone, squelches, gulps, snip clicks, green chime + shimmer, second snips, ding, bubble bloops, whoosh,
record scratch, chip chimes, off-beat ticking, outro, "tsk", boing, chime at the hook-caption pop."""
import numpy as np, wave
from pathlib import Path
from scenes_bruise import (TOTAL, T_SC0, T_SC1, T_FLASH, T_HIT_SH, T_CRACK, MACS, hook_throb_times, wipe_times,
                           burst_times, snip_times, tweak_times, T_WAG0)

SR = 44100; N = int(SR * TOTAL); TAIL = int(SR * 5)
rng = np.random.default_rng(8)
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

# ---- music: 3 s bars, 15 bars; warm at the start/end, tense in the pool/burst stretch, hopeful with the crew ----
mus = new()
beat = 0.75
C, Am, F_, G_, Dm, Em, E_ = [48, 55, 60, 64], [57, 60, 64, 67], [53, 57, 60, 65], [55, 59, 62, 67], [50, 53, 57, 62], [52, 55, 59, 64], [52, 56, 59, 64]
bars = [F_, C, Am, Dm, E_, Am, F_, G_, C, G_, F_, Am, F_, G_, C]
for b, ch in enumerate(bars):
    t0 = b * 3.0
    warm = 1.25 if b >= 12 or b < 2 else 1.0
    for n in ch: add(mus, tri(nf(n + 12), 4.2, .022 * warm, a=.35, dec=.45), t0)
    add(mus, sine(nf(ch[0] - 12), 3.6, .1, a=.03, dec=.55), t0)
    for k, n in enumerate([ch[1], ch[3], ch[2] + 12, ch[3]]):
        add(mus, sine(nf(n + 24), .5, .015, a=.01, dec=5), t0 + k * beat + beat / 2)
for i in range(60):                                             # soft drums only inside (loop seam is pad + hush)
    t = i * beat
    if t < 5.0 or t >= 37.5 or 12.5 <= t < 13.6: continue
    if i % 2 == 0: add(mus, sweep(100, 45, .18, .12), t)
    else: add(mus, nz(.08, .028, 30, 3), t)
    add(mus, nz(.03, .009, 90), t + beat / 2)
mus += rng.standard_normal(len(mus)) * .003

fx = new()
# beat 1: room hush (also under the end, wrapping into the start), slide steps, thud + knock + oof, hops, scan, throb, flash
add(fx, lp(rng.standard_normal(int(SR * 4.4)), 160) * .014, 0.0)
add(fx, lp(rng.standard_normal(int(SR * 5.0)), 160) * .014, 40.0)
for t in (0.47, 0.72, 2.37, 2.6): add(fx, lp(nz(.07, .12, 45), 20), t)            # soft sliding steps
add(fx, thud(.45), 1.0); add(fx, sine(620, .12, .06, a=.001, dec=35), 1.0); add(fx, sine(910, .1, .03, a=.001, dec=40), 1.0)   # shin + wood knock
add(fx, oof(.1), 1.08)
for k in range(2): add(fx, lp(nz(.06, .14, 50), 12), 1.42 + 0.38 * (k + 1))      # hop landings
add(fx, lp(nz(.06, .12, 50), 12), 2.18)
add(fx, sine(nf(64), .5, .025, dec=6), 2.25); add(fx, sine(nf(61), .6, .025, dec=5), 2.45)   # worried "uh-oh" two-note
for k, t in enumerate(hook_throb_times()): add(fx, sweep(90, 45, .22, .22 + .03 * min(5, k), dec=12), t)
dd = T_SC1 - T_SC0; t_ = T(dd); f_ = 180 + 260 * (t_ / dd)
add(fx, (np.sin(2 * np.pi * np.cumsum(f_) / SR) + .4 * np.sin(4 * np.pi * np.cumsum(f_) / SR)) * .028 *
    np.minimum(1, t_ / .3) * np.minimum(1, (dd - t_) / .15 + .3), T_SC0)
dd = T_FLASH - T_SC1
x = lp(rng.standard_normal(int(SR * dd)), 8); add(fx, x * (T(dd) / dd) ** 2 * .2, T_SC1)
add(fx, sweep(70, 30, 1.3, .6, dec=2.6), T_FLASH); add(fx, nz(.25, .22, 18, 40), T_FLASH)
# beat 2: cut-line shimmer, whoosh into the cutaway, muffled hit, wet crack, drips, slow throb
add(fx, sweep(1200, 2400, .6, .02, dec=3), 5.15); whoosh(fx, 5.8, .45, .08, 10)
add(fx, thud(.22), T_HIT_SH)
add(fx, nz(.12, .16, 30, 2), T_CRACK); add(fx, click(5200, .08), T_CRACK); add(fx, sweep(900, 300, .15, .05, dec=12), T_CRACK + .02)
for k in range(16): add(fx, bloop(.025 + .01 * (k % 3), 260 + 40 * (k % 4), 520 + 60 * (k % 3), .1), 8.1 + k * .23)
for k in range(5): add(fx, sweep(70, 40, .4, .16, dec=6), 9.1 + k * .85)
# wipes
for t in wipe_times(): whoosh(fx, t - .05, .45, .08)
# beat 3: tension drone + cell pops (the first is the loudest)
t_ = T(4.4); add(fx, (np.sin(2 * np.pi * 98 * t_) + .5 * np.sin(2 * np.pi * 147.5 * t_)) * .014 * np.minimum(1, t_ / .8) * np.minimum(1, (4.4 - t_) / .4), 12.6)
for k, t in enumerate(burst_times()): add(fx, hollow_pop(.16 if k == 0 else .1, 560 - 30 * k), t)
# beat 4: squelches through the wall, gulps, hopeful pad
for m in MACS:
    if m['ent']: add(fx, squelch(.05, .45, int(m['ent'][0] * 10)), m['ent'][0] + .3)
    add(fx, bloop(.06, 420, 180, .18), m['eat'][0] + .35)
add(fx, tri(nf(64), 3.6, .016, a=1.2, dec=.35), 17.2); add(fx, tri(nf(71), 3.4, .012, a=1.4, dec=.35), 17.5)
# beat 5: dive whoosh, snips, green chime + shimmer
whoosh(fx, 20.6, .5, .08, 16)
for t in snip_times(): add(fx, snip(.09), t - .03)
for i, n in enumerate([76, 79, 83]): add(fx, sine(nf(n), .9, .03, dec=3), 23.4 + i * .12)
add(fx, shimmer(1.8, .01, 11, 2400, 3800), 23.5)
# beat 6: second snips (higher), ding, bubble bloops, whoosh away
for t in tweak_times(): add(fx, snip(.07) * 1.0, t); add(fx, sine(nf(88), .3, .02, dec=8), t + .05)
for k in range(4): add(fx, bloop(.05, 500, 900, .1), 26.75 + .35 * k)
whoosh(fx, 27.4, .9, .06, 30)
# beat 7: record scratch at the slash, calm pad, chip chimes
add(fx, sweep(900, 200, .18, .12, dec=6), 29.95); add(fx, nz(.18, .06, 12, 2), 29.95)
add(fx, tri(nf(60), 3.0, .018, a=.8, dec=.4), 30.5); add(fx, tri(nf(67), 3.0, .014, a=.9, dec=.4), 30.6)
for k, n in enumerate([72, 76, 79]): add(fx, sine(nf(n), .6, .03, dec=5), 30.65 + .45 * k)
# beat 8: off-beat ticking, faster and wobblier once the hand goes wild
t = 33.4; k = 0
while t < 37.3:
    add(fx, click(2600 if k % 2 else 1900, .05), t)
    t += (0.5 if t < 35.0 else 0.13 + 0.09 * ((k * 7) % 3)); k += 1
# beat 9: outro chime, relieved, "tsk", wag ticks, boing as the hand drops, chime at the hook-caption pop
for i, n in enumerate([72, 76, 79, 84]): add(fx, sine(nf(n), 1.3, .035, a=.02, dec=2), 37.9 + i * .09)
add(fx, sine(nf(79), .8, .025, dec=3), 39.85)
_ts = nz(.07, .05, 30, 1); add(fx, _ts * np.sin(np.linspace(0, np.pi, len(_ts))), T_WAG0 - .05)        # "ts"
add(fx, click(1500, .06), T_WAG0 + .05)                                                          # "k"
for k in range(4): add(fx, sine(1800, .03, .015, a=.001, dec=90), T_WAG0 + .125 + .25 * k)
t_ = T(.45); add(fx, np.sin(2 * np.pi * np.cumsum(220 + 160 * np.sin(2 * np.pi * 9 * t_) * np.exp(-t_ * 6)) / SR) * np.exp(-t_ * 6) * .11, 43.0)
add(fx, sine(nf(79), .9, .03, dec=3), 43.7)                      # H1 pops back in

mixx = mus * .9 + fx
mixx[:TAIL] += mixx[N:N + TAIL]                                  # wrap tails into the start -> seamless loop
mixx = mixx[:N]
mixx = mixx / np.max(np.abs(mixx)) * .89
out = Path(__file__).parent / "out" / "bruise_audio.wav"; out.parent.mkdir(exist_ok=True)
with wave.open(str(out), 'wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mixx * 32767).astype(np.int16).tobytes())
print('audio ok ->', out, f'{len(mixx) / SR:.2f} s')
