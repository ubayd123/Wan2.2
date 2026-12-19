"""Soundtrack for the filttr motivational edit.
a_motiv.wav = voice + piano/strings score + ambience + hits; s_motiv.wav = the same without the score (for a trending sound)."""
import os, sys, json, math
import numpy as np, soundfile as sf
from scipy.signal import lfilter, butter, resample_poly, fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.dirname(HERE)
sys.path.insert(0, f'{SP}/filtr')
import music as M
from sfx import whoosh, shimmer, add
from sfx2 import pop
SR = 44100
m = json.load(open(f'{HERE}/motiv.json'))
DUR = m['dur']; N = int(DUR * SR); T = np.arange(N) / SR
SCN = {n: s for n, s in m['scenes']}; REST = m['rest']; HITS = m['slams']
LN = {l['id']: l for l in m['lines']}
rng = np.random.default_rng(11); np.random.seed(11)
def bp(x, lo, hi, o=2): b, a = butter(o, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)
def lpf(x, f, o=2): b, a = butter(o, f / (SR / 2)); return lfilter(b, a, x)
def hpf(x, f, o=2): b, a = butter(o, f / (SR / 2), 'high'); return lfilter(b, a, x)
def mtof(n): return 440 * 2 ** ((n - 69) / 12)
def seg_env(t0, t1, fi=.04, fo=.04):
    return np.clip((T - t0) / fi, 0, 1) * np.clip((t1 - T) / fo, 0, 1)

# ------------------------------------------------------------------ voice: warm, present, lightly compressed
v, vsr = sf.read(f'{SP}/vo/voice.wav')
v = resample_poly(v, 147, 80)[:N]; v = np.pad(v, (0, N - len(v)))
v = hpf(v, 80); v = v + .16 * bp(v, 2500, 5000)         # tonal match is baked into voice.wav; extra bite for a punchier read
env = np.abs(v); a_, r_ = math.exp(-1 / (.003 * SR)), math.exp(-1 / (.09 * SR))
e = np.zeros(N); s = 0.
for i in range(N):            # peak follower (attack 3 ms / release 90 ms)
    x = env[i]; s = a_ * s + (1 - a_) * x if x > s else r_ * s + (1 - r_) * x; e[i] = s
thr = .09; g = np.where(e > thr, (thr / np.maximum(e, 1e-9)) ** (1 - 1 / 4.5), 1.)
v = v * g; v /= np.abs(v).max() / .85
v = np.tanh(1.8 * v) / np.tanh(1.8 * .85) * .85          # light saturation for grit
room = np.random.default_rng(3).standard_normal(int(.5 * SR)) * np.exp(-np.arange(int(.5 * SR)) / SR / .09)
v = v + .045 * fftconvolve(v, lpf(room, 4000))[:N] / np.abs(room).sum() * 40
venv = np.convolve(np.abs(v), np.ones(int(.03 * SR)) / int(.03 * SR), 'same')
duck_env = np.zeros(N); s = 0.; rr = math.exp(-1 / (.35 * SR)); aa = math.exp(-1 / (.02 * SR))
for i in range(0, N):
    x = min(1., venv[i] / .05); s = aa * s + (1 - aa) * x if x > s else rr * s + (1 - rr) * x; duck_env[i] = s

# ------------------------------------------------------------------ instruments
_PC = {}
def piano(n, dur, vel):
    key = (n, round(dur, 2), round(vel, 2))
    if key in _PC: return _PC[key]
    f = mtof(n); ln = int(dur * SR); t = np.arange(ln) / SR; y = np.zeros(ln)
    kmax = int(min(14, SR * .45 / f)); tau0 = 3.2 * (220 / f) ** .55
    for k in range(1, kmax + 1):
        fk = f * k * math.sqrt(1 + .00016 * k * k)
        ak = k ** -1.3 * math.exp(-(k - 1) * (.62 - .4 * vel)); tk = tau0 / (1 + .5 * (k - 1))
        y += ak * np.exp(-t / tk) * (np.sin(2 * np.pi * fk * t + k) + .55 * np.sin(2 * np.pi * fk * 1.0006 * t + 2 * k))
    y *= np.minimum(1, t / .003)
    hn = min(ln, int(.03 * SR)); y[:hn] += bp(np.random.randn(hn), min(f * 3, 6000), min(f * 9, 15000)) * np.exp(-np.arange(hn) / SR / .005) * .25 * vel
    rel = min(ln, int(.25 * SR)); y[-rel:] *= np.linspace(1, 0, rel) ** 2
    _PC[key] = y * vel * .5; return _PC[key]
def strings(notes, dur, cutoff, att=1.0, rel=1.4):
    ln = int((dur + rel) * SR); t = np.arange(ln) / SR; y = np.zeros(ln)
    for n in notes:
        f = mtof(n)
        for c in (-12, -5, 0, 6, 13):
            fd = f * 2 ** (c / 1200) * (1 + .0015 * np.sin(2 * np.pi * 5.2 * t + rng.uniform(0, 6)))
            y += 2 * ((np.cumsum(np.full(ln, fd)) / SR + rng.uniform()) % 1) - 1
    y = lpf(y / (len(notes) * 5), cutoff, 2)
    return y * np.minimum(1, t / att) * np.clip((dur + rel - t) / rel, 0, 1)
def tom(v=1.):
    ln = int(.9 * SR); t = np.arange(ln) / SR
    body = np.sin(2 * np.pi * np.cumsum(46 + 70 * np.exp(-t * 18)) / SR) * np.exp(-t * 4.5)
    return (body + lpf(np.random.randn(ln), 1800) * np.exp(-t * 40) * .5) * v
def braam(d=3.):
    ln = int(d * SR); t = np.arange(ln) / SR
    x = sum(2 * ((f * t + rng.uniform()) % 1) - 1 for f in (55, 55.4, 82.4, 110.3, 164.8))
    x = np.tanh(lpf(x, 520, 2) * 1.6) * np.minimum(1, t / .015) * np.exp(-t / 1.1)
    return x * .55
def ctick(v=1.):
    ln = int(.05 * SR); t = np.arange(ln) / SR
    return (bp(np.random.randn(ln), 1700, 6500) * np.exp(-t / .0022) + np.sin(2 * np.pi * 1150 * t) * np.exp(-t / .006) * .35) * v * .55
def pbuzz(d=.2):
    ln = int(d * SR); t = np.arange(ln) / SR
    x = lpf(np.sign(np.sin(2 * np.pi * 168 * t)) * .6 + np.sin(2 * np.pi * 336 * t) * .3, 1100)
    return x * np.minimum(1, t / .01) * np.minimum(1, (d - t) / .03) * (1 + .35 * np.sign(np.sin(2 * np.pi * 41 * t))) * .32

# ------------------------------------------------------------------ score
BAR = REST / 8.; E8 = BAR / 8
CH = {'Am': (45, [57, 60, 64], [69, 72, 76, 81]), 'F': (41, [53, 57, 60], [65, 69, 72, 77]),
      'C': (48, [55, 60, 64], [67, 72, 76, 79]), 'G': (43, [55, 59, 62], [67, 71, 74, 79]),
      'E': (40, [56, 59, 64], [68, 71, 76, 80])}
PIANO = np.zeros(N); STR = np.zeros(N); PULSE = np.zeros(N)
CUT = REST - .33                                          # everything drops out before "rest."
for b, ch in enumerate(['Am', 'F', 'C', 'G', 'Am', 'F', 'C', 'E']):
    t0 = b * BAR; bass, tri, arp = CH[ch]
    add(PIANO, piano(bass, BAR + .4, .62), t0 + .004); add(PIANO, piano(bass + 12, BAR, .3), t0 + .01)
    pat = [0, 1, 2, 3, 2, 1, 2, 1]
    for j, p in enumerate(pat):
        if b < 2 and j % 2: continue                      # intimate start: quarter notes only
        vel = (.36 if j % 4 == 0 else .26) * (1.15 if b >= 5 else 1.) + rng.uniform(-.03, .03)
        add(PIANO, piano(arp[p], 1.9, vel), t0 + j * E8 + rng.uniform(-.008, .012))
    if b >= 2:
        lvl = [0, 0, .5, .6, .75, 1., 1.25, 1.55][b]; cut = [0, 0, 700, 800, 950, 1300, 1900, 2800][b]
        add(STR, strings([bass + 12] + tri, BAR, cut, att=1.1 if b == 2 else .5) * lvl, t0)
    if b >= 5:
        for q in (0, 2): add(PULSE, M.kick() * .55, t0 + q * BAR / 4)
PIANO *= np.clip((CUT - T) / .06, 0, 1); STR *= np.clip((CUT - T) / .08, 0, 1); PULSE *= np.clip((CUT - T) / .05, 0, 1)
# reveal: I - vi - IV - V - I in the light
REV = ['C', 'Am', 'F', 'G', 'C']
for b, ch in enumerate(REV):
    t0 = REST + b * BAR; bass, tri, arp = CH[ch]
    if t0 >= DUR: break
    last = b == len(REV) - 1
    add(PIANO, piano(bass, BAR + 1.5 if last else BAR + .4, .7), t0 + .004); add(PIANO, piano(bass + 12, BAR, .36), t0 + .012)
    if last:
        for n in tri + [arp[1], arp[2]]: add(PIANO, piano(n + 12 if n < 60 else n, 3., .3), t0 + .02)
    else:
        for j in range(8):
            p = [0, 1, 2, 3, 2, 1, 2, 3][j]
            add(PIANO, piano(arp[p] + 12, 1.7, (.3 if j % 4 else .4) + rng.uniform(-.03, .03)), t0 + j * E8 + .34 + rng.uniform(-.006, .01))
    add(STR, strings([bass + 12] + tri + [tri[0] + 12], BAR + (1. if last else 0), 1800 if b else 1200, att=.7) * (1.25 if b else 1.), t0 + (.3 if b == 0 else 0))
    if 1 <= b <= 3:
        for q in (0, 2): add(PULSE, M.kick() * .45, t0 + q * BAR / 4)
SCORE = PIANO * 1.0 + STR * .55 + PULSE * .8

# ------------------------------------------------------------------ hits and effects (kept in both versions)
FX = np.zeros(N)
for h in HITS: add(FX, tom(.9), h); add(FX, M.impact()[:int(1.3 * SR)] * .45, h)
add(FX, whoosh(.55, .35), SCN['slam'] - .45)
rs = M.riser(CUT - (REST - 3.1)); sw_t = np.arange(len(rs)) / SR
rs = rs * 1.3 + np.sin(2 * np.pi * np.cumsum(120 * 2 ** (sw_t / sw_t[-1] * 2.6)) / SR) * (sw_t / sw_t[-1]) ** 2 * .16
add(FX, rs, REST - 3.1); FX *= np.where(T < REST, np.clip((CUT - T) / .05, 0, 1), 1.)
add(FX, M.impact() * .9, REST); add(FX, braam(), REST); add(FX, tom(1.), REST)
add(FX, shimmer() * 2.2, LN['l17']['words'][0]['s'] - .05); add(FX, M.impact()[:int(1.5 * SR)] * .25, LN['l17']['words'][0]['s'])
add(FX, pop(.5), LN['l18']['words'][0]['s'])

# ------------------------------------------------------------------ ambience
AMB = np.zeros(N)
def rain_bed(bright):
    w = rng.standard_normal(N)
    x = bp(w, 450, 7000) * .55 if bright else bp(w, 140, 1300) * .9
    gust = 1 + .25 * np.sin(2 * np.pi * .23 * T) + .15 * np.sin(2 * np.pi * .61 * T + 1)
    drops = np.zeros(N); k = rng.integers(0, N - 2000, 900 if bright else 260)
    for i in k:
        ln = int(rng.uniform(.004, .012) * SR); f = rng.uniform(1800, 4200) if bright else rng.uniform(500, 1400)
        drops[i:i + ln] += np.sin(2 * np.pi * f * np.arange(ln) / SR) * np.exp(-np.arange(ln) / ln * 5) * rng.uniform(.05, .2)
    return (x * gust + drops * (1. if bright else .6))
RB, RD = rain_bed(True), rain_bed(False)
AMB += RD * seg_env(0, SCN['clock'], .01, .05) * .42
AMB += RB * seg_env(SCN['lamp'], SCN['phone'], .05, .08) * .28
AMB += RB * seg_env(SCN['bench'], SCN['slam'], .05, .25) * .22
d = SCN['lamp'] - SCN['clock']                            # time-lapse whirr: one tick per second of clock time
for j in range(300):
    u = j / 300.; lo, hi = 0., 1.                          # invert eio to find when the hand passes each second
    for _ in range(30):
        mid = (lo + hi) / 2; x = mid; val = x * x * (3 - 2 * x)
        lo, hi = (mid, hi) if val < u else (lo, mid)
    tt = SCN['clock'] + lo * d; speed = 6 * lo * (1 - lo)
    add(AMB, ctick(.25 + .35 * min(1., speed)), tt)
PGAP = min(.3, (LN['l6']['words'][3]['s'] - SCN['phone'] - .3) / 4)
for k in range(5): add(AMB, pbuzz(), SCN['phone'] + .05 + k * PGAP)
for s_ in range(4):
    tt = SCN['clockw'] + s_
    if tt < SCN['black']: add(AMB, ctick(1.), tt)
AMB *= np.clip((REST - .4 - T) / .1, 0, 1)

# ------------------------------------------------------------------ reverb + mix
def ir(sec, seed):
    ln = int(sec * SR); t = np.arange(ln) / SR; r = np.random.default_rng(seed).standard_normal(ln)
    r = r * np.exp(-t / (sec / 6.9)); r = lpf(r, 5500) * np.exp(-t * 1.5) + lpf(r, 1600) * (1 - np.exp(-t * 1.5))
    r[:int(.008 * SR)] = 0; return r / np.sqrt((r ** 2).sum())
IRL, IRR = ir(2.6, 1), ir(2.6, 2)
def verb(x, wet):
    return np.stack([x + wet * fftconvolve(x, IRL)[:N], x + wet * fftconvolve(x, IRR)[:N]], 1)
ducked = SCORE * (1 - .6 * duck_env)
MUS = verb(ducked, .9)
FXS = verb(FX, .35); AMBS = np.stack([AMB, AMB], 1)
VOX = np.stack([v, v], 1)
def norm(x, pk): return x / max(1e-9, np.abs(x).max()) * pk
MUS = norm(MUS, .42); FXS = norm(FXS, .8); AMBS = norm(AMBS, .16)
A = VOX * .95 + MUS + FXS + AMBS
Sx = VOX * .95 + FXS + AMBS
for X in (A, Sx):
    X[:] = np.tanh(X * 1.1) / np.tanh(1.1)
    X[-int(.6 * SR):] *= np.linspace(1, 0, int(.6 * SR))[:, None]
    X[:int(.012 * SR)] *= np.linspace(0, 1, int(.012 * SR))[:, None]
A = norm(A, .9); Sx = norm(Sx, .9)
sf.write(f'{HERE}/a_motiv.wav', A, SR); sf.write(f'{HERE}/s_motiv.wav', Sx, SR)
w = 2 * SR
print('mix RMS dB per 2 s:', ' '.join(f'{20 * np.log10(np.sqrt((A[i:i + w].mean(1) ** 2).mean()) + 1e-9):.0f}' for i in range(0, N - w + 1, w)))
