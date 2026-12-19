"""Soundtrack for filttr CASE FILE 001.
a_cf.wav = voice + dark 140 bpm score + SFX; s_cf.wav = voice + SFX (no score)."""
import os, json, math
import numpy as np, soundfile as sf
from scipy.signal import lfilter, butter, resample_poly, fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
cue = json.load(open(f'{HERE}/cf.json'))
DUR = cue['dur']; N = int(DUR * SR); T = np.arange(N) / SR
SH = {n: s for n, s in cue['shots']}; T_END = cue['end']; FS = cue['fields']
rng = np.random.default_rng(21)
def bp(x, lo, hi, o=2): b, a = butter(o, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)
def lpf(x, f, o=2): b, a = butter(o, f / (SR / 2)); return lfilter(b, a, x)
def hpf(x, f, o=2): b, a = butter(o, f / (SR / 2), 'high'); return lfilter(b, a, x)
def add(buf, x, t, g=1.):
    i = int(round(t * SR))
    if i < 0: x = x[-i:]; i = 0
    j = min(len(buf), i + len(x))
    if i < len(buf): buf[i:j] += x[:j - i] * g
def tt(d): return np.arange(int(d * SR)) / SR
def noise(d): return rng.standard_normal(int(d * SR))
def sweep(f0, f1, d, curve=1.):
    t = tt(d); f = f0 + (f1 - f0) * (t / d) ** curve; return np.sin(2 * np.pi * np.cumsum(f) / SR)

# ------------------------------------------------------------------ voice: punchy, gritty, dry
v, vsr = sf.read(f'{HERE}/voice.wav')
v = resample_poly(v, 147, 80)[:N]; v = np.pad(v, (0, N - len(v)))
v = hpf(v, 85); v = v + .18 * bp(v, 2500, 5000)
env = np.abs(v); a_, r_ = math.exp(-1 / (.003 * SR)), math.exp(-1 / (.09 * SR)); e = np.zeros(N); s = 0.
for i in range(N):
    x = env[i]; s = a_ * s + (1 - a_) * x if x > s else r_ * s + (1 - r_) * x; e[i] = s
thr = .09; g = np.where(e > thr, (thr / np.maximum(e, 1e-9)) ** (1 - 1 / 4.5), 1.)
v = v * g; v /= np.abs(v).max() / .85
v = np.tanh(2.0 * v) / np.tanh(2.0 * .85) * .85
room = rng.standard_normal(int(.4 * SR)) * np.exp(-tt(.4) / .07)
v = v + .04 * fftconvolve(v, lpf(room, 4000))[:N] / np.abs(room).sum() * 40
venv = np.convolve(np.abs(v), np.ones(int(.03 * SR)) / int(.03 * SR), 'same')
duck = np.zeros(N); s = 0.; rr = math.exp(-1 / (.25 * SR)); aa = math.exp(-1 / (.015 * SR))
for i in range(N):
    x = min(1., venv[i] / .05); s = aa * s + (1 - aa) * x if x > s else rr * s + (1 - rr) * x; duck[i] = s

# ------------------------------------------------------------------ instruments
BPM = 140; BEAT = 60 / BPM; S16 = BEAT / 4
GRID0 = SH['tiles']                                  # the beat lands on the cut into the status tiles
def kick(g=1.):
    t = tt(.42); f = 44 + 110 * np.exp(-t * 32)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6.5) + .25 * np.tanh(4 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 20)) * g
def hat(g=1., d=.045):
    x = hpf(noise(d), 7000, 4) * np.exp(-tt(d) / .012); return x * g
def snare(g=1.):
    t = tt(.32); body = np.sin(2 * np.pi * np.cumsum(190 + 60 * np.exp(-t * 40)) / SR) * np.exp(-t * 18)
    nz = bp(noise(.32), 1500, 8000) * np.exp(-t * 11); return (body * .6 + nz) * g
def saw(f, d):
    ph = (f * tt(d)) % 1.; return 2 * ph - 1
def stab(root, d=.5, g=1.):
    y = sum(saw(f, d) for f in (root, root * 2 ** (3 / 12), root * 2 ** (6 / 12), root * 2 * 1.003))
    y = lpf(y, 900, 2) * np.minimum(1, tt(d) / .005) * np.exp(-tt(d) / .14); return y * g
def sub(f, d, g=1.):
    t = tt(d); return np.sin(2 * np.pi * f * t) * np.minimum(1, t / .01) * np.exp(-t / (d * .6)) * g
A1 = 55.
SCORE = np.zeros(N)
# drone bed: low A + tense minor second shimmer, from the flash to the drop
t_drop = SH['timer'] - .05
dr = (saw(A1, DUR) + .7 * saw(A1 * 1.004, DUR) + .5 * saw(A1 * 1.5, DUR))[:N]
dr = lpf(dr, 210, 2) * (.55 + .45 * np.sin(2 * np.pi * T / 6.5) ** 2)
hi = (np.sin(2 * np.pi * 880 * T) + np.sin(2 * np.pi * 932.3 * T)) * (.5 + .5 * np.sin(2 * np.pi * 7 * T)) * .04
bed = (dr * .5 + hi) * np.clip(T / .4, 0, 1) * np.clip((t_drop - T) / .06, 0, 1)
SCORE += bed
# grid
nb = int((t_drop - 0) / S16) + 64
for k in range(-200, nb):
    t16 = GRID0 + k * S16
    if t16 < .75 or t16 >= t_drop - .01: continue
    pos = k % 16; full = t16 >= GRID0 - .01
    add(SCORE, hat(.22 if pos % 4 == 2 else .12), t16)                        # 16th hats, offbeat accents
    if full:
        if pos % 4 == 0: add(SCORE, kick(.95), t16); add(SCORE, sub(A1, BEAT * .9, .5), t16)
        if pos == 8: add(SCORE, snare(.55), t16)                               # half-time snare on 3
        if pos in (0,): add(SCORE, stab(A1 * 2, .45, .22), t16)
        if pos in (14,) and (k // 16) % 2 == 1: add(SCORE, kick(.6), t16)        # pickup kick every other bar
    elif pos % 8 == 0:
        add(SCORE, sub(A1, BEAT * 1.6, .35), t16)                              # heartbeat pulse before the beat drops
# riser under "Final advisory", into the end card
d_r = T_END - t_drop
rz = noise(d_r); segs = np.array_split(rz, 24)
rz = np.concatenate([lpf(sg, 300 + 9000 * (j / 23) ** 2) for j, sg in enumerate(segs)]) * (tt(d_r) / d_r) ** 2.2
rt = sweep(110, 880, d_r, 2.) * (tt(d_r) / d_r) ** 2 * .35
add(SCORE, (rz * .5 + rt) * .9, t_drop)
# end card: braam + dark chord tail
d_e = DUR - T_END
br = sum(saw(f, d_e) for f in (A1, A1 * 1.5, A1 * 2, A1 * 2.003, A1 * 2 * 2 ** (3 / 12)))
br = lpf(br, 700, 2) * np.minimum(1, tt(d_e) / .02) * np.exp(-tt(d_e) / 1.1)
add(SCORE, br * .45, T_END); add(SCORE, kick(1.2), T_END); add(SCORE, sub(A1 / 2 * 1.0, 1.6, .9), T_END)

# ------------------------------------------------------------------ SFX
FX = np.zeros(N)
def click():
    d = .03; x = bp(noise(d), 1800, 7000) * np.exp(-tt(d) / .004); return x
def impact(g=1.):
    t = tt(.6); boom = np.sin(2 * np.pi * np.cumsum(38 + 70 * np.exp(-t * 26)) / SR) * np.exp(-t * 7)
    crack = bp(noise(.6), 900, 6000) * np.exp(-t * 45)
    return (boom * .9 + crack * .35) * g
def big_impact():
    t = tt(2.4); boom = np.sin(2 * np.pi * np.cumsum(30 + 80 * np.exp(-t * 7)) / SR) * np.exp(-t * 1.9)
    nz = lpf(noise(2.4), 1200) * np.exp(-t * 2.6) * 1.2; return boom + nz
def thud(g=1.):
    t = tt(.5); return (np.sin(2 * np.pi * np.cumsum(48 + 90 * np.exp(-t * 28)) / SR) * np.exp(-t * 10) + lpf(noise(.5), 2200) * np.exp(-t * 38) * 1.1) * g
def beep(f, d=.07, g=1.):
    t = tt(d); return np.sin(2 * np.pi * f * t) * np.minimum(1, t / .003) * np.minimum(1, (d - t) / .01) * g
def whoosh(d=.35, g=1.):
    x = noise(d); segs = np.array_split(x, 16); k = np.concatenate([np.linspace(.2, 1, 8), np.linspace(1, .2, 8)])
    y = np.concatenate([bp(sg, 300 + 3500 * kk, 900 + 7000 * kk) for sg, kk in zip(segs, k)]); return y * np.sin(np.pi * tt(d) / d) ** 2 * g
def glitch(g=1.):
    d = .07; x = noise(d); x = np.repeat(x[::14], 14)[:len(x)]; return bp(x, 400, 9000) * np.exp(-tt(d) / .03) * g
def shimmer(g=1.):
    t = tt(1.3); y = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (2.6 + j)) for j, f in enumerate((1760, 2217, 2637, 3520)))
    return y * g * .2
def pop(g=1.):
    t = tt(.12); return np.sin(2 * np.pi * (600 + 900 * np.exp(-t * 40)) * t) * np.exp(-t * 30) * g
# opening: camera flash
add(FX, click() * 1.4, 0.); add(FX, click(), .045); add(FX, beep(3600, .25, .08) * np.exp(-tt(.25) / .06), .02); add(FX, impact(.9), 0.)
for tc in cue['typing']: add(FX, click() * rng.uniform(.6, 1.), tc, .45)
for th, st in cue['hits']:
    if abs(th - T_END) < .01: add(FX, big_impact(), th, .8)
    else: add(FX, impact(st), th - .035, .55)                 # lands just ahead of the word so it doesn't mask the first consonant
for ts in cue['stamps']: add(FX, thud(1.), ts, .7)
add(FX, beep(1600, .05, .25), cue['lock']); add(FX, beep(2100, .05, .25), cue['lock'] + .08)
for j, f in enumerate((1400, 1900, 2500)): add(FX, beep(f, .06, .22), cue['acq'] + j * .06)
s0, s1 = cue['scan']; d = s1 - s0; t = tt(d); ph = (t / .85) % 1
hum = np.sin(2 * np.pi * np.cumsum(500 + 1000 * ph) / SR) * (.6 + .4 * np.sin(2 * np.pi * 30 * t)); add(FX, hum * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .05), s0, .05)
add(FX, beep(1800, .08, .25), cue['scan_match']); add(FX, beep(2400, .12, .25), cue['scan_match'] + .09)
add(FX, whoosh(.32, .7), cue['variants'][0] - .02)
add(FX, beep(523, .5, .18) * np.exp(-tt(.5) / .15), cue['variants'][1]); add(FX, beep(784, .5, .18) * np.exp(-tt(.5) / .15), cue['variants'][2])
p0, p1 = cue['print']; d = p1 - p0; t = tt(d)
buzz = bp(saw(110, d), 200, 2500) * (.5 + .5 * np.sin(2 * np.pi * 12 * t)); add(FX, buzz * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .05), p0, .04)
for tm in cue['marks']: add(FX, beep(1900, .05, .22), tm)
add(FX, beep(2000, .07, .28), cue['match']); add(FX, beep(2700, .1, .28), cue['match'] + .08)
for tx in cue['xs']: add(FX, whoosh(.12, .5), tx - .05)
add(FX, whoosh(.3, .6), cue['pocket'][0]); add(FX, thud(.7), cue['pocket'][1])
r0, r1, r2, r3 = cue['risk']
add(FX, sweep(400, 1600, .35) * .12 * np.sin(np.pi * tt(.35) / .35), r0); add(FX, beep(1760, .09, .22), r1); add(FX, beep(2350, .12, .22), r1 + .09)
dr_ = sweep(1400, 180, .45) * np.sin(np.pi * tt(.45) / .45); dr_ = np.repeat(dr_[::8], 8)[:len(dr_)]; add(FX, dr_ * .14, r2)
add(FX, (saw(98, .3) + saw(104, .3)) * np.exp(-tt(.3) / .12) * .1, r3)
ti0, ti_five, ti_min = cue['timer']
add(FX, beep(1000, .06, .2), ti0); add(FX, beep(1000, .06, .25), ti_five)
k = 0
while ti_min + .45 * (k + 1) < T_END - .02:
    add(FX, beep(1500, .025, .16), ti_min + .45 * (k + 1)); k += 1
for n_, st in cue['shots'][1:-1]: add(FX, glitch(.5), st)
add(FX, shimmer(1.), cue['logo']); add(FX, pop(.5), cue['pill'])

# ------------------------------------------------------------------ mix
def verb(x, sec=1.8, wet=.25, seed=3):
    ln = int(sec * SR); t = np.arange(ln) / SR; r = np.random.default_rng(seed).standard_normal(ln) * np.exp(-t / (sec / 6.9))
    r = lpf(r, 4500); r[:int(.01 * SR)] = 0; r /= np.sqrt((r ** 2).sum())
    return x + wet * fftconvolve(x, r)[:N]
def norm(x, pk): return x / max(1e-9, np.abs(x).max()) * pk
MUS = norm(verb(SCORE * (1 - .6 * duck), 1.6, .3), .5)
FXS = norm(verb(FX, 1.2, .2, 5), .8)
VOX = v
A = VOX * .95 + MUS + FXS
Sx = VOX * .95 + FXS * .8
out = []
for X in (A, Sx):
    X = np.tanh(X * 1.1) / np.tanh(1.1)
    X[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR)); X[:int(.01 * SR)] *= np.linspace(0, 1, int(.01 * SR))
    out.append(norm(X, .9))
sf.write(f'{HERE}/a_cf.wav', np.stack([out[0], out[0]], 1), SR); sf.write(f'{HERE}/s_cf.wav', np.stack([out[1], out[1]], 1), SR)
w = 2 * SR
print('mix RMS dB per 2 s:', ' '.join(f'{20 * np.log10(np.sqrt((out[0][i:i + w] ** 2).mean()) + 1e-9):.0f}' for i in range(0, N - w + 1, w)))
