"""Soundtrack for the roll-into-the-bin reel; rolling noise follows the vape speed, knocks timed from the simulation. usage: rsound.py OUT.wav"""
import sys, math, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
import rsim as D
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
g_ = np.arange(0, HIT, 1 / 300); xv = np.array([D.vape_x(q) for q in g_]); v_ = np.abs(np.gradient(xv, 1 / 300)); V_ = np.interp(t, g_, v_, right=0)
turn = np.interp(t, g_, xv / (2 * math.pi * D.VR)); lvl = np.clip(V_ / 5, 0, 1.2) ** .7
BED += (bp(rng.standard_normal(n), 90, 420) * .30 + bp(rng.standard_normal(n), 900, 2600) * .05) * lvl * (1 + .45 * np.sin(2 * np.pi * turn * 2))                       # plastic tube rolling on a table
for q in (5.3, 6.35, 7.0, 7.95, 8.75, 9.35):                                          # little creaks as it stalls and rocks
    x = tt(.16); put(DRY, q, np.sin(2 * np.pi * np.cumsum(340 + 160 * x / .16 + 40 * np.sin(2 * np.pi * 38 * x)) / SR) * np.sin(np.pi * x / .16) ** 2, .10, .2, .4)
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
def knock(t0, g, tone, wet=.4, pan=.15): x = tt(.4); put(DRY, t0, sum(a_ * np.sin(2 * np.pi * f_ * tone * x) * np.exp(-x / d_) for f_, a_, d_ in ((210, 1., .05), (610, .6, .03), (1450, .35, .015))) + lp(nz(.4), 3500) * np.exp(-x * 70), g, pan, wet)
knock(HIT, .9, 1.25); x = tt(1.7); put(DRY, HIT, np.sin(2 * np.pi * np.cumsum(38 + 80 * np.exp(-x * 13)) / SR) * np.exp(-x * 2.3), .9, 0, .1)
put(BED, HIT - .35, bp(nz(.35), 120, 900) * np.linspace(0, 1, int(.35 * SR)) ** 2, .7, -.3)                                                       # filttr rolling in
put(DRY, HIT + .06, hp(lp(nz(.30), 3500), 300) * np.sin(np.pi * tt(.30) / .30) ** 2, .16, .3)
for f_, g_k in ((11, 1.), (15, .65), (34, .42)):                                                # lands on the old vapes, bin rings
    knock(HIT + f_ / 30, g_k, .8, .7); x = tt(1.2); put(DRY, HIT + f_ / 30, sum(np.sin(2 * np.pi * q * x) * np.exp(-x * d_) for q, d_ in ((388, 6), (921, 8), (1517, 11))) * .33, .30 * g_k, .3, .7)
for f_ in (440, 554.37, 659.25, 880): x = tt(2.2); put(DRY, 10.95, np.sin(2 * np.pi * f_ * x) * np.exp(-x * 2.) * np.minimum(1, x / .005), .08, 0, .7)
words(10.6, 4, .08); thud(11.1, 1.)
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
