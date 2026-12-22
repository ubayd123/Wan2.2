"""Soundtrack for The ghost: clock ticks through the stare, near silence on the blank screen, hit on the reveal. usage: gsound.py OUT.wav"""
import sys, math, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
import gsim as D
SR = 48000; T0, TB, TR, T2, T3, TX, TEND = D.T0, D.TB, D.TR, D.T2, D.T3, D.TX, D.TEND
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

RIDE = [0, 1.5, .5, -2.5, 0, .5, -1.5, 3.5, 3.5, 3.5, 3.5, 1.5]
u = np.clip(t / TB, 0, 1); saw = sum(np.sin(2 * np.pi * 41.2 * k * t + k) / k for k in range(1, 14)); BED += (lp(saw, 170) * .32 + lp(saw, 900) * .18 * u ** 2) * (.45 + .55 * u) * (t < TB)
for f_, a_ in ((164.8, .05), (246.9, .035), (261.6, .03)): BED += np.sin(2 * np.pi * f_ * t + 2 * np.sin(2 * np.pi * .21 * t)) * a_ * u ** 1.5 * (t < TB)
x = tt(.9); put(DRY, 0, np.sin(2 * np.pi * np.cumsum(50 + 70 * np.exp(-x * 16)) / SR) * np.exp(-x * 4), .9, 0, .2); words(.02, 4, .07); words(1.1, 3, .09)
def tick(t0, g, f): x = tt(.09); put(DRY, t0, (np.sin(2 * np.pi * f * x) + .5 * np.sin(2 * np.pi * f * 1.63 * x)) * np.exp(-x * 75) + hp(nz(.09), 3000) * np.exp(-x * 260) * .5, g, 0, .3)
for k in range(10): tick(T0 + k, .36 + .02 * k, 1750); tick(T0 + k + .5, .16 + .02 * k, 1250)                      # on the numbers
for k in range(6): tick(TB - 1.5 + .25 * k, .24, 1500)
b = .9
while b < TB - .4: heart(b, float(np.interp(b, [0, TB], [.45, .85]))); b += float(np.interp(b, [0, TB], [1.15, .5]))
air = lp(rng.standard_normal(n), 6500); hiss = hp(air, 900); BED += hiss * swell(9., TB, 3) * .32
ph = 2 * np.pi * np.cumsum(480 + 700 * np.clip((t - 8.5) / (TB - 8.5), 0, 1) ** 2) / SR; BED += (np.sin(ph) + .4 * np.sin(ph * 1.498)) * (1 + .3 * np.sin(2 * np.pi * 8 * t)) * swell(8.5, TB, 2) * .10
BED *= np.interp(t, [TB - .01, TB + .03], [1, 0]); WET *= (t < TB)
x = tt(1.6); put(DRY, TB, np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-x * 13)) / SR) * np.exp(-x * 2.6), .8, 0, .2)
env = np.clip((t - TB) / .5, 0, 1) * np.clip((TR - .05 - t) / .4, 0, 1); BED += sum(np.sin(2 * np.pi * f * t + 1.5 * np.sin(2 * np.pi * v * t)) * a_ for f, v, a_ in ((523.25, .31, .05), (783.99, .23, .04), (1046.5, .41, .025), (130.8, .1, .07))) * env      # the blank
ding(TB + .25, 1320, .2); ding(14.5, 1568, .2)
for b in (13.1, 14.2, 15.2, 16.0): heart(b, .5)
BED += hiss * swell(15.4, TR, 3) * .30
x = tt(1.7); put(DRY, TR, np.sin(2 * np.pi * np.cumsum(38 + 80 * np.exp(-x * 13)) / SR) * np.exp(-x * 2.3), 1.1, 0, .1)
for f_ in (440, 554.37, 659.25, 880): x = tt(2.2); put(DRY, TR + .05, np.sin(2 * np.pi * f_ * x) * np.exp(-x * 2.) * np.minimum(1, x / .005), .1, 0, .7)
words(TR + .3, 4, .1); thud(TR + .95, 1.)
pad = sum(np.sin(2 * np.pi * f * (1 + e) * t + p) for f in (130.8, 196., 261.6, 329.6, 392.) for e, p in ((-.0012, 0), (.0012, 1.))) * .024; env = np.clip((t - TR - .3) / 1.3, 0, 1) * (t < T2) * np.clip((T2 - t) / .25, 0, 1); BED += np.stack([pad, np.roll(pad, 300)]) * env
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
ride = np.interp(t, [0, 1, 6, 11.9, 12.1, 16.6, 16.85, 18, 21.9, 22.1, 31.9, 32.05], RIDE); out *= 10 ** (ride / 20)      # matched to the loudness shape of the other reels
out = np.stack([hp(o, 28) for o in out]); out[:, -int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR)); out[:, :96] *= np.linspace(0, 1, 96)
out = np.tanh(out / np.abs(out).max() * 1.5) / math.tanh(1.5) * .9; wavfile.write(sys.argv[1], SR, out.T.astype(np.float32)); print('peak', np.abs(out).max().round(3), 'len', n / SR)
