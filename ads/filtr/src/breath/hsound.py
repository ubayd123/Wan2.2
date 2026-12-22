"""Soundtrack for Hold your breath: breath in, ten seconds of pressure, breath out. usage: hsound.py OUT.wav"""
import sys, math, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
import hsim as D
SR = 48000; TH, TO, TG, TF, T2, T3, TX, TEND = D.TH, D.TO, D.TG, D.TF, D.T2, D.T3, D.TX, D.TEND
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

RIDE = [3, 3, 2, 1, -2, -1.5, 6, 1.5, 4, 5, 3.5, 3.5, 2]
wn = rng.standard_normal(n); wn2 = rng.standard_normal(n)
def breath(a, b, f0, f1, pk, g):                                                      # filtered air, pitch sliding, like a mouth
    u = np.clip((t - a) / (b - a), 0, 1); e_ = np.where(u < pk, u / pk, (1 - u) / (1 - pk)) ** 1.3; e_ = e_ * (t >= a) * (t <= b); out = np.zeros(n); K_ = 14
    for k in range(K_): w_ = np.clip(1 - np.abs(u * (K_ - 1) - k), 0, 1); f_ = f0 * (f1 / f0) ** (k / (K_ - 1)); out += (bp(wn, f_ * .75, f_ * 1.35) + .45 * bp(wn2, f_ * 2.3, f_ * 3.4)) * w_
    return out * e_ * g
BED += breath(-.35, 2.95, 520, 1500, .72, .95); BED += breath(TO, TO + 2.6, 1150, 330, .10, 1.5)
u = np.clip((t - TH) / (TO - TH), 0, 1); on = (t >= TH) & (t < TO); saw = sum(np.sin(2 * np.pi * 41.2 * k * t + k) / k for k in range(1, 14)); BED += (lp(saw, 170) * .30 + lp(saw, 1000) * .22 * u ** 2) * (.4 + .6 * u) * on
for f_, a_ in ((164.8, .05), (246.9, .035), (261.6, .035), (370., .02)): BED += np.sin(2 * np.pi * f_ * t + 2 * np.sin(2 * np.pi * .21 * t)) * a_ * u ** 1.4 * on
x = tt(.6); put(DRY, 0, np.sin(2 * np.pi * np.cumsum(48 + 60 * np.exp(-x * 14)) / SR) * np.exp(-x * 5), .7, 0, .2); thud(TH, 1.)
for b, a_ in D._B:                                                                    # their heart, louder and faster
    if a_ > .9: heart(b, float(np.interp(b, [TH, TO], [.55, 1.05])))
for q in (6.5, 8.5, 10.5): ding(q, 1175, .16)
for k in range(30): q = TH + 10 * (k + .5) / 30; x = tt(.05); put(DRY, q, np.sin(2 * np.pi * (1500 + 30 * k) * x) * np.exp(-x * 130), .06 + .003 * k)
air = lp(rng.standard_normal(n), 6500); hiss = hp(air, 900); BED += hiss * swell(9., TO, 3) * .24
ph = 2 * np.pi * np.cumsum(440 + 640 * np.clip((t - 8.5) / (TO - 8.5), 0, 1) ** 2) / SR; BED += (np.sin(ph) + .4 * np.sin(ph * 1.498)) * (1 + .3 * np.sin(2 * np.pi * 8 * t)) * swell(8.5, TO, 2) * .10; WET *= np.where(t < TO, 1, 0)
x = tt(2.); put(DRY, TO, np.sin(2 * np.pi * np.cumsum(36 + 80 * np.exp(-x * 13)) / SR) * np.exp(-x * 2.), 1.1, 0, .1)
for k in range(26): q = TG + 1.75 * (k / 26) ** .8; x = tt(.5); put(DRY, q, np.sin(2 * np.pi * 440 * 2 ** ((0, 4, 7, 11, 14, 19)[k % 6] / 12 + (k // 9) * .5) * x) * np.exp(-x * 9) * np.minimum(1, x / .004), .05 + .002 * k, .6 * math.sin(k * 2.1), .7)
for f_ in (440, 554.37, 659.25, 880): x = tt(2.4); put(DRY, TF, np.sin(2 * np.pi * f_ * x) * np.exp(-x * 1.9) * np.minimum(1, x / .006), .11, 0, .7)
thud(TF, 1.); words(TF, 6, .08); thud(TF + .8, .95)
pad = sum(np.sin(2 * np.pi * f * (1 + e) * t + p) for f in (130.8, 196., 261.6, 329.6, 392.) for e, p in ((-.0012, 0), (.0012, 1.))) * .024; env = np.clip((t - TG) / 1.5, 0, 1) * (t < T2) * np.clip((T2 - t) / .25, 0, 1); BED += np.stack([pad, np.roll(pad, 300)]) * env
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
ride = np.interp(t, [0, 2.8, 3.1, 8, 12.9, 13.05, 15.5, 16.6, 19, 22, 22.2, 32, 32.15], RIDE); out *= 10 ** (ride / 20)      # matched to the loudness shape of the other reels
out = np.stack([hp(o, 28) for o in out]); out[:, -int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR)); out[:, :96] *= np.linspace(0, 1, 96)
out = np.tanh(out / np.abs(out).max() * 1.5) / math.tanh(1.5) * .9; wavfile.write(sys.argv[1], SR, out.T.astype(np.float32)); print('peak', np.abs(out).max().round(3), 'len', n / SR)
