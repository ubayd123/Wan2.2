"""Soundtrack for Don't think about it. usage: tsound.py OUT.wav"""
import sys, math, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
import tsim as D
SR = 48000; TS, TL, TD, TP, T2, T3, TX, TEND = D.TS, D.TL, D.TD, D.TP, D.T2, D.T3, D.TX, D.TEND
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

x = tt(1.2); put(DRY, 0, np.sin(2 * np.pi * np.cumsum(44 + 70 * np.exp(-x * 13)) / SR) * np.exp(-x * 3), 1., 0, .2); words(.02, 6, .07)
u = np.clip(t / TL, 0, 1); on = t < TL; saw = sum(np.sin(2 * np.pi * 41.2 * k * t + k) / k for k in range(1, 14)); BED += (lp(saw, 170) * .30 + lp(saw, 1000) * .20 * u ** 2) * (.45 + .55 * u) * on
for f_, a_ in ((164.8, .05), (246.9, .035), (261.6, .03), (370., .02)): BED += np.sin(2 * np.pi * f_ * t + 2 * np.sin(2 * np.pi * .21 * t)) * a_ * u ** 1.4 * on
def tick(t0, g, f): x = tt(.09); put(DRY, t0, (np.sin(2 * np.pi * f * x) + .5 * np.sin(2 * np.pi * f * 1.63 * x)) * np.exp(-x * 75) + hp(nz(.09), 3000) * np.exp(-x * 260) * .5, g, 0, .3)
for k in range(8): tick(TS + k, .55, 1700); (tick(TS + k + .5, .25, 1200) if TS + k + .5 < TL else None)
for q in (3.1, 5.0, 6.9): thud(q, .6); x = tt(.9); put(DRY, q + .25, bp(nz(.9), 700, 2600) * np.sin(np.pi * x / .9) ** 2, .45, .3 * math.sin(q * 5), .4)      # a drag, just out of sight
b = .9
while b < TL - .3: heart(b, float(np.interp(b, [0, TL], [.4, .85]))); b += float(np.interp(b, [0, TL], [1.1, .5]))
air = lp(rng.standard_normal(n), 6500); BED += hp(air, 900) * swell(6., TL, 3) * .3; BED *= np.interp(t, [TL - .01, TL + .02], [1, 0]); WET *= np.where(t < TL, 1, 0)
x = tt(.45); put(DRY, TL, np.tanh(2.5 * np.sin(2 * np.pi * 98 * x) + 1.4 * np.sin(2 * np.pi * 104 * x)) * np.interp(x, [0, .005, .38, .45], [0, 1, 1, 0]), .4, 0, .3)                 # wrong
x = tt(1.8); put(DRY, TL, np.sin(2 * np.pi * np.cumsum(34 + 90 * np.exp(-x * 11)) / SR) * np.exp(-x * 1.9), 1.1, 0, .1); heart(TL + 1., .7)
x = tt(2.); put(DRY, TD - .3, bp(nz(2.), 350, 1800) * np.sin(np.pi * np.clip(x / 2., 0, 1) ** .5) ** 2, .55, 0, .5); words(TD, 3, .1); thud(TD + .4, .95); heart(TD + 1.3, .6)     # it blows away
for f_ in (440, 554.37, 659.25, 880): x = tt(2.4); put(DRY, TP + .1, np.sin(2 * np.pi * f_ * x) * np.exp(-x * 1.7) * np.minimum(1, x / .01), .11, 0, .7)
words(TP + .5, 2, .1); thud(TP + .95, 1.)
pad = sum(np.sin(2 * np.pi * f * (1 + e) * t + p) for f in (130.8, 196., 261.6, 329.6, 392.) for e, p in ((-.0012, 0), (.0012, 1.))) * .024; env = np.clip((t - TP + .4) / 1., 0, 1) * (t < T2) * np.clip((T2 - t) / .25, 0, 1); BED += np.stack([pad, np.roll(pad, 300)]) * env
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
sec = [(0, 1.4, -17.), (1.5, 5, -17.), (5, TL, -15.5), (TL, TD, -16.), (TD, TP, -18.), (TP, T3, -17.), (T3, T2, -18.), (T2, TX, -17.), (TX, TEND, -17.5)]; mo = hp(out.mean(0), 60); xs, gs = [], []
for a_, b_, tg in sec: g_ = tg - 20 * np.log10(np.sqrt((mo[int(a_ * SR):int(b_ * SR)] ** 2).mean()) + 1e-9); xs += [a_ + .06, b_ - .06]; gs += [g_, g_]
out *= 10 ** (np.interp(t, xs, gs) / 20); L_ = .9; out = np.where(np.abs(out) > .6, np.sign(out) * (.6 + .3 * np.tanh((np.abs(out) - .6) / .3)), out)      # every section levelled to its target
out = np.stack([hp(o, 28) for o in out]); out[:, -int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR)); out[:, :96] *= np.linspace(0, 1, 96)
out = out / np.abs(out).max() * .9; wavfile.write(sys.argv[1], SR, out.T.astype(np.float32)); print('peak', np.abs(out).max().round(3), 'len', n / SR)
