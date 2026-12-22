"""Soundtrack for the 99% reel; blips on every finished tube, buzz on every failed try. usage: dsound.py OUT.wav"""
import sys, math, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
import bsim as D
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

RIDE = [3.5, 3., 1., .4, -1.8, -2., -2., -2.6, -2., -1.2, -1.4, 2., 2., -.4]
g_ = np.arange(0, HIT, 1 / 600); pc = np.array([D.pct(q) for q in g_]) / 99 * (D.NR - 1); SCL = [0, 2, 4, 7, 9]
def blip(t0, f0, g, pan=0., d=.35): x = tt(d); put(DRY, t0, (np.sin(2 * np.pi * f0 * x) + .35 * np.sin(4 * np.pi * f0 * x) * np.exp(-x * 20)) * np.exp(-x * 11) * np.minimum(1, x / .002), g, pan, .5)
NF_ = [220 * 2 ** ((SCL[j % 5] + 12 * (j // 5)) / 12) * 2 for j in range(D.NR + 2)]
for j in range(1, D.NR):
    k_ = np.argmax(pc >= j - 1e-6)
    if pc[k_] >= j - 1e-6: blip(g_[k_], NF_[j], .34, (j - 6) / 9); x = tt(.05); put(DRY, g_[k_], hp(nz(.05), 2500) * np.exp(-x / .004), .16, (j - 6) / 9, .2)
sp_ = np.interp(t, g_, np.gradient(np.array([D.pct(q) for q in g_]), 1 / 600), right=0); fz = 180 + 6.5 * np.interp(t, g_, [D.pct(q) for q in g_], right=99); ph = 2 * np.pi * np.cumsum(fz) / SR      # the bar filling
BED += (np.sin(ph) + .4 * np.sin(2 * ph)) * np.clip(sp_ / 30, 0, 1) ** .6 * .07 + bp(rng.standard_normal(n), 300, 1400) * np.clip(sp_ / 30, 0, 1) * .03
for q in D.STUTTER:                                                                  # tries, fails
    x = tt(.30); put(DRY, q, np.tanh(2.5 * np.sin(2 * np.pi * 116.5 * x) + 1.2 * np.sin(2 * np.pi * 123.5 * x)) * np.minimum(1, x / .004) * np.interp(x, [0, .10, .13, .16, .26, .30], [1, 1, 0, 1, 1, 0]), .26, .3, .25)
u = np.clip(t / T1, 0, 1); saw = sum(np.sin(2 * np.pi * 41.2 * k * t + k) / k for k in range(1, 14)); BED += (lp(saw, 170) * .32 + lp(saw, 900) * .18 * u ** 2) * (.45 + .55 * u) * (t < T1)
for f_, a_ in ((164.8, .05), (246.9, .035), (261.6, .03)): BED += np.sin(2 * np.pi * f_ * t + 2 * np.sin(2 * np.pi * .21 * t)) * a_ * u ** 1.5 * (t < T1)
b = .8
while b < 7.3: heart(b, float(np.interp(b, [0, 7], [.5, .9]))); b += float(np.interp(b, [0, 7.3], [1.15, .52]))
for b, g in ((7.95, .55), (8.6, .60), (9.15, .68), (9.55, .72)): heart(b, g)
air = lp(rng.standard_normal(n), 6500); hiss = hp(air, 900); BED += hiss * swell(6.2, T1, 3) * .30 + hiss * swell(8.7, HIT - .06, 3) * .26
for a0, b0, f0, f1 in ((5.9, T1, 620, 520), (8.2, HIT - .06, 520, 760)):
    ph = 2 * np.pi * np.cumsum(f0 + f1 * np.clip((t - a0) / (b0 - a0), 0, 1) ** 2) / SR; BED += (np.sin(ph) + .4 * np.sin(ph * 1.498)) * (1 + .3 * np.sin(2 * np.pi * 8 * t)) * swell(a0, b0, 2) * .10
x = tt(1.2); put(DRY, T1, np.sin(2 * np.pi * np.cumsum(58 * np.exp(-x * 1.6) + 26) / SR) * np.exp(-x * 2.8), .95, 0, .1); put(DRY, T1, lp(nz(.4), 1300) * np.exp(-tt(.4) * 9), .45, 0, .3)
words(T1 + .05, 7, .06); ding(8.0); k = 9.0
while k < HIT - .08: x = tt(.03); put(DRY, k, np.sin(2 * np.pi * 2400 * x) * np.exp(-x * 200), .075); k += .1
cut = np.interp(t, [HIT - .02, HIT + .03], [1, 0]); m_ = (t < HIT + .03); BED *= np.where(m_, cut, 1); WET *= np.where(t < HIT, 1, .0)
x = tt(.5); put(DRY, HIT, sum(a_ * np.sin(2 * np.pi * f_ * x) * np.exp(-x / d_) for f_, a_, d_ in ((180, 1., .07), (520, .7, .04), (1240, .5, .025), (2300, .3, .012))) + lp(nz(.5), 2800) * np.exp(-x * 45), .95, .2, .6)      # click home
x = tt(1.7); put(DRY, HIT, np.sin(2 * np.pi * np.cumsum(38 + 80 * np.exp(-x * 13)) / SR) * np.exp(-x * 2.3), 1.1, 0, .1); put(BED, HIT - .35, hp(lp(nz(.35), 5000), 500) * np.linspace(0, 1, int(.35 * SR)) ** 3, .4)
for j in range(D.NR - 1): blip(HIT + .055 * (j + 1), NF_[j + 2], .26, (D.NR / 2 - j) / 9, .6)                                                       # the wave runs back along the bar
for f_ in (440, 554.37, 659.25, 880): x = tt(2.2); put(DRY, HIT + .70, np.sin(2 * np.pi * f_ * x) * np.exp(-x * 2.) * np.minimum(1, x / .005), .09, 0, .7)
words(10.95, 2, .1); thud(11.1, 1.)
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
