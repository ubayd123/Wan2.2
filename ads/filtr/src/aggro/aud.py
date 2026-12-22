"""Soundtrack for filttr CASE FILE 001.
a_cf.wav = voice + dark 140 bpm score + SFX; s_cf.wav = voice + SFX (no score)."""
import os, json, math
import numpy as np, soundfile as sf
from scipy.signal import lfilter, butter, resample_poly, fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
import sys
NAME = sys.argv[1]; D = f'{HERE}/{NAME}'
sys.path.insert(0, HERE); from cfg import VIDEOS; _VC = VIDEOS.get(NAME, {}); BASE = _VC.get('base', NAME); V2 = _VC.get('v2', False)
cue = json.load(open(f'{D}/cues.json'))
DUR = cue['dur']; N = int(DUR * SR); T = np.arange(N) / SR
T_END = cue['end']; ST = cue['starts']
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
v, vsr = sf.read(f'{D}/voice.wav')
v = resample_poly(v, 147, 80)[:N]; v = np.pad(v, (0, N - len(v)))
if V2: v = hpf(v, 90); v = v + .12 * bp(v, 110, 240) - .15 * bp(v, 320, 650) + .25 * bp(v, 2800, 5500) + .12 * hpf(v, 9000)
else: v = hpf(v, 85); v = v + ({'exitplan': .28, 'hostage': .28, 'coward': .28, 'lungs': .28, 'chain': .28, 'scam': .28, 'runplace': .28, 'audition': .28, 'leash': .28, 'date': .28, 'drive': .28, 'sleep': .28, 'gym': .28, 'wallet': .28, 'wedding': .28, 'voice': .28, 'fingers': .28, 'holiday': .28, 'lastone': .28, 'pathetic': .28, 'usb': .28, 'midnight': .28, 'morning': .28, 'motion': .28, 's_lastone': .28, 's_wallet': .28, 's_sleep': .28, 's_voice': .28}.get(BASE, .0 if BASE in ('stop', 'wakeup') else .18)) * bp(v, 2500, 5000)
if BASE in ('stop', 'wakeup'): v = lpf(v, 9000, 2) + .12 * bp(v, 180, 450)        # darker, close-mic like the reference
env = np.abs(v); a_, r_ = math.exp(-1 / (.003 * SR)), math.exp(-1 / (.09 * SR)); e = np.zeros(N); s = 0.
for i in range(N):
    x = env[i]; s = a_ * s + (1 - a_) * x if x > s else r_ * s + (1 - r_) * x; e[i] = s
thr = .09; g = np.where(e > thr, (thr / np.maximum(e, 1e-9)) ** (1 - 1 / 4.5), 1.)
v = v * g; v /= np.abs(v).max() / .85
DRV = 1.35 if V2 else 2.8 if BASE in ('exitplan', 'hostage', 'coward', 'lungs', 'chain', 'scam', 'runplace', 'audition', 'leash', 'date', 'drive', 'sleep', 'gym', 'wallet', 'wedding', 'voice', 'fingers', 'holiday', 'lastone', 'pathetic', 'usb', 'midnight', 'morning', 'motion', 's_lastone', 's_wallet', 's_sleep', 's_voice') else (2.2 if BASE in ('stop', 'wakeup') else 2.0)
v = np.tanh(DRV * v) / np.tanh(DRV * .85) * .85
room = rng.standard_normal(int(.4 * SR)) * np.exp(-tt(.4) / .07)
v = v + .04 * fftconvolve(v, lpf(room, 4000))[:N] / np.abs(room).sum() * 40
venv = np.convolve(np.abs(v), np.ones(int(.03 * SR)) / int(.03 * SR), 'same')
duck = np.zeros(N); s = 0.; rr = math.exp(-1 / (.25 * SR)); aa = math.exp(-1 / (.015 * SR))
for i in range(N):
    x = min(1., venv[i] / .05); s = aa * s + (1 - aa) * x if x > s else rr * s + (1 - rr) * x; duck[i] = s

# ------------------------------------------------------------------ instruments
BPM = 140; BEAT = 60 / BPM; S16 = BEAT / 4
GRID0 = ST[1] if len(ST) > 1 else ST[0]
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
t_drop = ST[-1] - .05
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


# ------------------------------------------------------------------ STOP: hard phonk/drill beat, 145 bpm
if BASE in ('stop', 'wakeup', 'exitplan', 'hostage', 'coward', 'lungs', 'chain', 'scam', 'runplace', 'audition', 'leash', 'date', 'drive', 'sleep', 'gym', 'wallet', 'wedding', 'voice', 'fingers', 'holiday', 'lastone', 'pathetic', 'usb', 'midnight', 'morning', 'motion', 's_lastone', 's_wallet', 's_sleep', 's_voice'):
    B = 60 / 145; s16 = B / 4; g0 = ST[1] - .02; _ci = next((j for j, l in enumerate(cue['lines']) if l.get('fx') == 'clear'), 4); brk0 = ST[_ci] - .02; brk1 = ST[_ci + 1] - .02
    G1 = 49.0
    def k808(f, d, g=1.):
        t = tt(d); fr = f + 160 * np.exp(-t * 38); ph = 2 * np.pi * np.cumsum(fr) / SR
        y = np.sin(ph) * np.minimum(1, t / .002) * np.exp(-t / (d * .55)); return np.tanh(3.2 * y) * g
    def clap(g=1.):
        y = np.zeros(int(.3 * SR))
        for o in (0, .011, .022):
            j = int(o * SR); n = bp(noise(.3), 900, 7000) * np.exp(-tt(.3) / (.06 if o == .022 else .008)); y[j:] += n[:len(y) - j]
        return np.tanh(2 * y) * g
    def punch(g=1.):
        t = tt(.18); return np.tanh(5 * np.sin(2 * np.pi * np.cumsum(60 + 200 * np.exp(-t * 60)) / SR) * np.exp(-t * 22)) * g
    def bell(f, d, g=1.):
        t = tt(d); m = np.sin(2 * np.pi * f * 3.5 * t) * 2.2 * np.exp(-t * 9)
        y = np.sin(2 * np.pi * f * t + m) * np.exp(-t / .22) * np.minimum(1, t / .002); return y * g
    SC = np.zeros(N)
    # pre-beat: dark drone under "Stop."
    SC += bed * .8 * (T < g0)
    riff = [7, 8, 7, 3, 7, 8, 10, 8]                      # semitones over G (phrygian, menacing)
    kpat = {0: 0, 7: 0, 10: 0}                             # drill bounce
    bars = int((T_END - g0) / (16 * s16)) + 2
    for k in range(bars * 16):
        t16 = g0 + k * s16
        if t16 >= T_END - .01: break
        if brk0 <= t16 < brk1: continue
        pos = k % 16; bar = k // 16
        hv = .28 if pos % 2 == 0 else .18
        _clr = V2 and any(-.03 < t16 - s_ < .07 for s_ in ST)
        if not _clr: add(SC, hat(hv, .03), t16)
        if pos in (14, 15) and bar % 2 == 1:                 # triplet roll into the next bar
            for r in range(3): add(SC, hat(.2, .02), t16 + r * s16 / 3)
        if pos in kpat or (pos == 3 and bar % 2 == 1):
            nxt = min([p for p in list(kpat) + [16] if p > pos]); d = (nxt - pos) * s16
            add(SC, k808(G1 * (2 ** (-2 / 12) if bar % 4 == 3 and pos == 10 else 1), max(d, .2) * 1.05, .9), t16); add(SC, punch(.7), t16)
        if pos in (4, 12) and not _clr: add(SC, clap(.75), t16)
        if pos % 2 == 0: add(SC, bell(196 * 2 ** (riff[(pos // 2)] / 12) * (1 if bar % 2 == 0 else 1), .3, .16), t16)
    # break: everything drops, reverse swell into the slam on "Keep the habit"
    d_b = brk1 - brk0
    if d_b > .2:
        sw = noise(d_b); segs = np.array_split(sw, 16)
        sw = np.concatenate([lpf(sg, 400 + 8000 * (j / 15) ** 2) for j, sg in enumerate(segs)]) * (tt(d_b) / d_b) ** 2.5
        add(SC, sw * .5 + sweep(80, 600, d_b, 2.) * (tt(d_b) / d_b) ** 2 * .25, brk0)
        add(SC, punch(1.), brk1); add(SC, k808(G1 / 1.0, .9, 1.), brk1)
    add(SC, (rz * .35 + rt * .6), t_drop)
    add(SC, br * .45, T_END); add(SC, k808(G1, 1.6, 1.1), T_END); add(SC, punch(1.2), T_END)
    SCORE = SC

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
add(FX, impact(.8), 0.)
for th, st in cue['hits']:
    if abs(th - T_END) < .01: add(FX, big_impact(), th, .8)
    else: add(FX, impact(st), th - .035, .55)
for st in ST[1:]: add(FX, glitch(.5), st - .05)
if cue['name'] == 'countdown':
    for tl in cue['labels']: add(FX, beep(1200, .05, .25), tl)
if cue['name'] == 'rules':
    for tl in cue['labels']:
        for j in range(7): add(FX, click() * rng.uniform(.6, 1.), tl + j * .043, .45)
if any(l.get('fx') == 'crack' for l in cue['lines']):
    ln = next(l for l in cue['lines'] if l.get('fx') == 'crack'); add(FX, thud(1.), ln['v_start'] - .02, .7)
    sh = bp(noise(.6), 2500, 9000) * np.exp(-tt(.6) / .12); add(FX, sh, ln['v_start'], .35)
add(FX, shimmer(1.), T_END + .2); add(FX, pop(.5), T_END + .75)
# ------------------------------------------------------------------ mix
def verb(x, sec=1.8, wet=.25, seed=3):
    ln = int(sec * SR); t = np.arange(ln) / SR; r = np.random.default_rng(seed).standard_normal(ln) * np.exp(-t / (sec / 6.9))
    r = lpf(r, 4500); r[:int(.01 * SR)] = 0; r /= np.sqrt((r ** 2).sum())
    return x + wet * fftconvolve(x, r)[:N]
def norm(x, pk): return x / max(1e-9, np.abs(x).max()) * pk
MUS = norm(verb(SCORE * (1 - .6 * duck), 1.6, .3), .5) if BASE not in ('stop', 'wakeup', 'exitplan', 'hostage', 'coward', 'lungs', 'chain', 'scam', 'runplace', 'audition', 'leash', 'date', 'drive', 'sleep', 'gym', 'wallet', 'wedding', 'voice', 'fingers', 'holiday', 'lastone', 'pathetic', 'usb', 'midnight', 'morning', 'motion', 's_lastone', 's_wallet', 's_sleep', 's_voice') else norm(verb(SCORE * (1 - .38 * duck), .9, .12), .62)
FXS = norm(verb(FX, 1.2, .2, 5), .8)
VOX = v
A = VOX * .95 + MUS + FXS
Sx = VOX * .95 + FXS * .8
out = []
for X in (A, Sx):
    X = np.tanh(X * 1.1) / np.tanh(1.1)
    X[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR)); X[:int(.01 * SR)] *= np.linspace(0, 1, int(.01 * SR))
    out.append(norm(X, .9))
sf.write(f'{D}/a.wav', np.stack([out[0], out[0]], 1), SR); sf.write(f'{D}/s.wav', np.stack([out[1], out[1]], 1), SR)
w = 2 * SR
print('mix RMS dB per 2 s:', ' '.join(f'{20 * np.log10(np.sqrt((out[0][i:i + w] ** 2).mean()) + 1e-9):.0f}' for i in range(0, N - w + 1, w)))
