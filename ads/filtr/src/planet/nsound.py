"""Soundtrack for the planet reel: rumble and fire crackle that shrink as the camera pulls back, hiss as it goes out. usage: nsound.py OUT.wav"""
import sys, math, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
import nsim as D
SR = 48000; REV, OFF, T2, T3, TX, TEND = D.REV, D.OFF, D.T2, D.T3, D.TX, D.TEND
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

RIDE = [0, 1, .5, -1.5, -1.5, .5, 2.5, 3, 1.5, 3, 4, 3, 3, 1.5]
g_ = np.arange(0, TEND, 1 / 60); ht = np.interp(t, g_, [D.heat(q) for q in g_]); big_ = np.clip(1 - np.clip((t - 3) / 6.6, 0, 1), 0, 1); on = (t < OFF + .5)       # big_: how close we are
wn = rng.standard_normal(n); BED += lp(wn, 75, 4) * 2.6 * (.25 + .75 * big_) * np.clip(ht, 0, 1.4) * on * (t < REV + .02) + bp(wn, 120, 600) * .16 * ht * (.3 + .7 * big_) * on                     # rumble, fire
u = np.clip(t / REV, 0, 1); saw = sum(np.sin(2 * np.pi * 36.7 * k * t + k) / k for k in range(1, 14)); BED += (lp(saw, 160) * .34 + lp(saw, 900) * .15 * u ** 2) * (.5 + .5 * u) * (t < REV)
for f_, a_ in ((146.8, .05), (220., .04), (233.1, .025), (440., .018)): BED += np.sin(2 * np.pi * f_ * t + 2 * np.sin(2 * np.pi * .17 * t)) * a_ * (.5 + .5 * u) * (t < REV)
q = 0.
while q < OFF + .4:                                                                  # crackle: deep pops up close, dry ticks from far
    z_ = float(np.interp(q, [2, 9], [1, 0])); x = tt(.12); f_ = 300 + 900 * (1 - z_) + rng.uniform(0, 500); put(DRY, q, bp(nz(.12), f_, f_ * 3.2) * np.exp(-x * (45 + 120 * (1 - z_))), float(rng.uniform(.08, .5) ** 1.4) * (.8 + .5 * z_), rng.uniform(-.7, .7), .25); q += rng.exponential(.085)
x = tt(1.4); put(DRY, 0, np.sin(2 * np.pi * np.cumsum(40 + 70 * np.exp(-x * 12)) / SR) * np.exp(-x * 2.8), .95, 0, .2); words(.02, 5, .07)
b = 1.2
while b < REV - .3: heart(b, float(np.interp(b, [0, REV], [.4, .8]))); b += float(np.interp(b, [0, REV], [1.2, .52]))
thud(6.3, .8); air = lp(rng.standard_normal(n), 6500); hiss = hp(air, 900); BED += hiss * swell(5.2, REV, 3) * .34
ph = 2 * np.pi * np.cumsum(420 + 700 * np.clip((t - 6) / (REV - 6), 0, 1) ** 2) / SR; BED += (np.sin(ph) + .4 * np.sin(ph * 1.498)) * swell(6., REV, 2) * .09
WET *= (t < REV)
x = tt(1.9); put(DRY, REV, np.sin(2 * np.pi * np.cumsum(36 + 80 * np.exp(-x * 13)) / SR) * np.exp(-x * 2.1), 1.1, 0, .1); put(DRY, REV, lp(nz(.5), 1500) * np.exp(-tt(.5) * 9), .5, 0, .4)
words(REV + .1, 4, .08); thud(REV + .4, .9); words(11.6, 6, .07); thud(12.2, .95)
BED += bp(rng.standard_normal(n), 500, 2600) * np.exp(-((t - 12.0) / .55) ** 2) * .20                                                                                      # someone draws on it
x = tt(1.3); put(DRY, OFF, hp(lp(nz(1.3), 9000), 1500) * np.minimum(1, x / .02) * np.exp(-x * 3.4), .34, -.15, .4)                                                           # goes out
for f_ in (440, 554.37, 659.25, 880): x = tt(2.4); put(DRY, OFF + .75, np.sin(2 * np.pi * f_ * x) * np.exp(-x * 1.8) * np.minimum(1, x / .01), .10, .2, .7)
words(OFF + .5, 4, .09); thud(OFF + 1., 1.)
pad = sum(np.sin(2 * np.pi * f * (1 + e) * t + p) for f in (130.8, 196., 261.6, 329.6, 392.) for e, p in ((-.0012, 0), (.0012, 1.))) * .024; env = np.clip((t - OFF - .4) / 1., 0, 1) * (t < T2) * np.clip((T2 - t) / .25, 0, 1); BED += np.stack([pad, np.roll(pad, 300)]) * env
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
ride = np.interp(t, [0, 1, 5, 8.5, 9.55, 9.7, 11.5, 13.3, 13.6, 15.8, 18.6, 18.8, 28.6, 28.75], RIDE); out *= 10 ** (ride / 20)      # matched to the loudness shape of the other reels
out = np.stack([hp(o, 28) for o in out]); out[:, -int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR)); out[:, :96] *= np.linspace(0, 1, 96)
out = np.tanh(out / np.abs(out).max() * 1.5) / math.tanh(1.5) * .9; wavfile.write(sys.argv[1], SR, out.T.astype(np.float32)); print('peak', np.abs(out).max().round(3), 'len', n / SR)
