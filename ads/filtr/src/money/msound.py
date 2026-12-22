"""Soundtrack for the money-drain reel; every clink is a simulated coin going in. usage: dsound.py OUT.wav"""
import sys, math, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
import msim as D
SR = 48000; T1, T2, T3, TX, TEND, HIT = D.T1, D.T2, D.T3, D.TX, D.TEND, D.HIT
rng = np.random.default_rng(11); n = int(TEND * SR); t = np.arange(n) / SR; DRY = np.zeros((2, n)); WET = np.zeros((2, n)); BED = np.zeros((2, n))
tt = lambda d: np.arange(int(d * SR)) / SR
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, fc, o=2): return sosfilt(butter(o, fc, 'low', fs=SR, output='sos'), x)
def hp(x, fc, o=2): return sosfilt(butter(o, fc, 'high', fs=SR, output='sos'), x)
nz = lambda d: rng.standard_normal(int(d * SR))
def put(bus, t0, s, g=1., pan=0., wet=0.):
    i = int(t0 * SR); s = s[max(0, -i):]; i = max(i, 0); j = min(n, i + len(s)); a = (pan + 1) * math.pi / 4; s = s[:j - i] * g * 1.2
    for c, w in ((0, math.cos(a)), (1, math.sin(a))):
        bus[c, i:j] += s * w
        if wet: WET[c, i:j] += s * w * wet
def swell(a, b, p=2.): return np.clip((t - a) / (b - a), 0, 1) ** p * (t < b)

def heart(t0, g):
    x = tt(.4); th = np.sin(2 * np.pi * np.cumsum(46 + 34 * np.exp(-x * 30)) / SR) * np.exp(-x * 12); put(DRY, t0, th, g, 0, .1); put(DRY, t0 + .17, th, g * .6, 0, .1)
def words(t0, m, dt):
    for q in range(m): put(DRY, t0 + q * dt, hp(nz(.04), 1200) * np.exp(-tt(.04) * 160), .16, 0, .1)
def ding(t0, f=1320, g=.22): x = tt(.6); put(DRY, t0, (np.sin(2 * np.pi * f * x) + .3 * np.sin(2 * np.pi * f * 2.76 * x) * np.exp(-x * 14)) * np.exp(-x * 8), g, 0, .4)
def thud(t0, g=.85): x = tt(.7); put(DRY, t0, np.sin(2 * np.pi * np.cumsum(52 + 95 * np.exp(-x * 25)) / SR) * np.exp(-x * 6.5), g, 0, .15); put(DRY, t0, lp(nz(.08), 3000) * np.exp(-tt(.08) * 60), .25 * g, 0, .2)

RIDE = [3., 2.4, 0., -.6, -2., -2.6, -2.6, -1.4, -1., -2.5, -3., 2., 2., -.8]
g_ = np.arange(0, 12.2, 1 / 240); idx = np.arange(len(g_)) / 240
for c_ in range(D.N):                                                                # each coin's rolling ring: louder and higher as it nears the hole, panned with it
    V_ = np.zeros(len(g_)); X_ = np.zeros(len(g_)); lp_ = None
    for j_, q_ in enumerate(g_):
        k_ = D.coin(c_, q_) if c_ >= len(D.DROPS) or q_ < D.COINS[c_] else None
        if k_ is not None:
            X_[j_] = np.clip(k_[0][0] / 14, -1, 1)
            if lp_ is not None: V_[j_] = np.linalg.norm(k_[0] - lp_) * 240
            lp_ = k_[0]
        else: lp_ = None
    v = np.interp(t, idx, V_, right=0); x_ = np.interp(t, idx, X_, right=0) * .7; f0 = rng.uniform(2300, 3300); ph = 2 * np.pi * np.cumsum(f0 * (1 + v / 900)) / SR; wob = .6 + .4 * np.sin(2 * np.pi * np.cumsum(v / 7.35) / SR)
    e = np.clip(v / 60, 0, 1.4) ** 1.7 * wob; y = (.35 * np.sin(ph) + .22 * np.sin(ph * 1.71) + .12 * np.sin(ph * 2.53)) * .05 * e + bp(rng.standard_normal(n), 900, 5200) * e * .035
    y *= np.interp(t, [0, T1, T1 + .02, HIT], [.75, 1, 1.35, 1.35]); an = (x_ + 1) * np.pi / 4; BED[0] += y * np.cos(an) * 1.2; BED[1] += y * np.sin(an) * 1.2; WET[0] += y * .3; WET[1] += y * .3
def clink(t0, g, f0, pan=0.):
    x = tt(.7); put(DRY, t0, sum(a_ * np.sin(2 * np.pi * f0 * r_ * x + r_) * np.exp(-x / d_) for r_, a_, d_ in ((1, 1., .16), (1.52, .7, .11), (2.31, .5, .07), (3.4, .3, .04))) * np.minimum(1, x / .0006) + hp(nz(.7), 4000) * np.exp(-x / .003) * .7, g, pan, .6)
for j_, d_ in enumerate(D.DROPS):
    f0 = 1650 * 2 ** (min(j_, 24) / 24 * .75); near = float(np.interp(d_, [0, 7.6, 7.62, 9.9], [.6, 1, 1.4, 1.5])); clink(d_, .17 * near, f0); clink(d_ + .10, .06 * near, f0 * .8, .3); clink(d_ + .19, .035 * near, f0 * .9, -.3)
    x = tt(.25); put(DRY, d_ + .05, np.sin(2 * np.pi * np.cumsum(70 + 90 * np.exp(-x * 30)) / SR) * np.exp(-x * 14), .32 * near, 0, .2)                                   # swallowed
u = np.clip(t / T1, 0, 1); saw = sum(np.sin(2 * np.pi * 41.2 * k * t + k) / k for k in range(1, 14)); BED += (lp(saw, 170) * .32 + lp(saw, 900) * .18 * u ** 2) * (.45 + .55 * u) * (t < T1)
for f_, a_ in ((164.8, .05), (246.9, .035), (261.6, .03)): BED += np.sin(2 * np.pi * f_ * t + 2 * np.sin(2 * np.pi * .21 * t)) * a_ * u ** 1.5 * (t < T1)
b = .8
while b < 7.3: heart(b, float(np.interp(b, [0, 7], [.5, .9]))); b += float(np.interp(b, [0, 7.3], [1.15, .52]))
for b, g in ((7.95, .55), (8.6, .60), (9.15, .68), (9.55, .72)): heart(b, g)
air = lp(rng.standard_normal(n), 6500); hiss = hp(air, 900); BED += hiss * swell(6.2, T1, 3) * .30 + hiss * swell(8.7, HIT - .06, 3) * .26
for a0, b0, f0, f1 in ((5.9, T1, 620, 520), (8.2, HIT - .06, 520, 760)):
    ph = 2 * np.pi * np.cumsum(f0 + f1 * np.clip((t - a0) / (b0 - a0), 0, 1) ** 2) / SR; BED += (np.sin(ph) + .4 * np.sin(ph * 1.498)) * (1 + .3 * np.sin(2 * np.pi * 8 * t)) * swell(a0, b0, 2) * .10
x = tt(1.2); put(DRY, T1, np.sin(2 * np.pi * np.cumsum(58 * np.exp(-x * 1.6) + 26) / SR) * np.exp(-x * 2.8), .95, 0, .1); put(DRY, T1, lp(nz(.4), 1300) * np.exp(-tt(.4) * 9), .45, 0, .3)
words(T1 + .05, 5, .08); ding(8.0); k = 9.0
while k < HIT - .08: x = tt(.03); put(DRY, k, np.sin(2 * np.pi * 2400 * x) * np.exp(-x * 200), .075); k += .1
cut = np.interp(t, [HIT - .02, HIT + .03], [1, 0]); m_ = (t < HIT + .03); BED *= np.where(m_, np.maximum(cut, .15), 1); WET *= np.where(t < HIT, 1, .6)
x = tt(.5); put(DRY, HIT, sum(a_ * np.sin(2 * np.pi * f_ * x) * np.exp(-x / d_) for f_, a_, d_ in ((196, 1., .07), (415, .7, .05), (930, .5, .03), (1720, .3, .015))) + lp(nz(.5), 2400) * np.exp(-x * 40), 1.0, 0, .7)      # filttr plugs it
x = tt(1.6); put(DRY, HIT, np.sin(2 * np.pi * np.cumsum(36 + 80 * np.exp(-x * 13)) / SR) * np.exp(-x * 2.4), 1.1, 0, .1); put(BED, HIT - .42, hp(lp(nz(.42), 5000), 500) * np.linspace(0, 1, int(.42 * SR)) ** 3, .4)
g2 = np.arange(9.9, 12.2, 1 / 240)
for j_ in range(3):                                                                  # the last three coins tick against it and stop
    pz = np.array([D.coin(len(D.DROPS) + j_, q_)[0] for q_ in g2]); mv = np.linalg.norm(np.diff(pz, axis=0), axis=1) * 240; e_ = float(g2[np.argmax(mv < 1.)]); clink(e_, .16, 1900 + 260 * j_, (-.4, .4, 0)[j_]); clink(e_ + .07, .07, 2050 + 260 * j_, 0); print('coin rests at', round(e_, 2))
words(10.05, 4, .12); thud(10.85, 1.)
pad = sum(np.sin(2 * np.pi * f * (1 + e) * t + p) for f in (130.8, 196., 261.6, 329.6, 392.) for e, p in ((-.0012, 0), (.0012, 1.))) * .024; env = np.clip((t - 10.5) / 1.3, 0, 1) * (t < T2) * np.clip((T2 - t) / .25, 0, 1); BED += np.stack([pad, np.roll(pad, 300)]) * env
words(T3, 4, .12); thud(T3 + .55)

# ---------------------------------------------------------------- explain screens + end card (same bed as the other three reels)
for st in (0, 2, 4, 6, 8): put(BED, T2 + st - .12, lp(nz(.35), 4000) * np.sin(np.pi * tt(.35) / .35) ** 2, .34)
b = T2
while b < TX - .05: x = tt(.3); put(DRY, b, np.sin(2 * np.pi * np.cumsum(50 + 60 * np.exp(-x * 30)) / SR) * np.exp(-x * 9), .55); b += .5
BED += ((t >= T2) & (t < TX)) * np.clip((t - T2) / .4, 0, 1) * np.clip((TX - t) / .3, 0, 1) * sum(np.sin(2 * np.pi * f * t) for f in (130.8, 196., 261.6, 329.6)) * .028
x = tt(2.5); put(DRY, TX, np.sin(2 * np.pi * np.cumsum(50 + 40 * np.exp(-x * 12)) / SR) * np.exp(-x * 2.5) * 1.05 + lp(nz(2.5), 2500) * np.exp(-x * 7) * .5, .9, 0, .2)
for f0, d0 in ((523.25, 0), (659.25, .08), (783.99, .16), (1046.5, .24)): x = tt(2.2); put(DRY, TX + .1 + d0, np.sin(2 * np.pi * f0 * x) * np.exp(-x * 1.8), .12, 0, .3)

m = int(1.4 * SR); x = np.arange(m) / SR; out = DRY + BED
for c in (0, 1): ir = lp(rng.standard_normal(m), 5200) * np.exp(-x * 4.6) * np.minimum(1, x / .004); ir /= np.sqrt((ir ** 2).sum()); out[c] += .55 * fftconvolve(WET[c], ir)[:n]
ride = np.interp(t, [0, 1, 4.8, 5.8, 7.55, 7.7, 9.85, 9.9, 10.9, 11.4, 15.3, 15.5, 25.3, 25.45], RIDE); out *= 10 ** (ride / 20)      # matched to the loudness shape of the other reels
out = np.stack([hp(o, 28) for o in out]); out[:, -int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR)); out[:, :96] *= np.linspace(0, 1, 96)
out = np.tanh(out / np.abs(out).max() * 1.5) / math.tanh(1.5) * .9; wavfile.write(sys.argv[1], SR, out.T.astype(np.float32)); print('peak', np.abs(out).max().round(3), 'len', n / SR)
