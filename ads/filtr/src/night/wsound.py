"""Soundtrack for 3am: room tone, torch click, drawer, sofa, bin, near silence at the mirror, lamp. usage: wsound.py OUT.wav"""
import sys, math, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
import wsim as D
SR = 48000; T2, T3, TX, TEND = D.T2, D.T3, D.TX, D.TEND; C = D.CUT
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

RIDE = [2, 2, 1.5, .5, -.5, -1.5, -1, 2, 3, 4, 4.5, 3.5, 3.5, 2]
wn = rng.standard_normal(n); on = t < C[4]
BED += lp(wn, 220) * .16 * on + (np.sin(2 * np.pi * 50 * t) * .05 + np.sin(2 * np.pi * 100 * t) * .035) * (t < 1.7)                             # room, clock hum
u = np.clip(t / C[3], 0, 1); saw = sum(np.sin(2 * np.pi * 36.7 * k * t + k) / k for k in range(1, 14)); BED += (lp(saw, 160) * .30 + lp(saw, 900) * .17 * u ** 2) * (.4 + .6 * u) * (t < C[3])
for f_, a_ in ((155.6, .04), (233.1, .035), (246.9, .03), (370., .02)): BED += np.sin(2 * np.pi * f_ * t + 2 * np.sin(2 * np.pi * .21 * t)) * a_ * u ** 1.3 * (t < C[3])
x = tt(1.2); put(DRY, 0, np.sin(2 * np.pi * np.cumsum(40 + 60 * np.exp(-x * 13)) / SR) * np.exp(-x * 3), .9, 0, .2); words(.02, 3, .09); words(1.95, 5, .08)
def click(t0, g, f=2600): x = tt(.05); put(DRY, t0, np.sin(2 * np.pi * f * x) * np.exp(-x * 190) + hp(nz(.05), 2500) * np.exp(-x * 320), g, .1, .25)
for q, g in ((.55, .5), (.60, .2), (.65, .3), (.75, .45)): click(q, g)
def knock(t0, g, tone=1., wet=.3, pan=0.): x = tt(.4); put(DRY, t0, sum(a_ * np.sin(2 * np.pi * f_ * tone * x) * np.exp(-x / d_) for f_, a_, d_ in ((150, 1., .06), (410, .6, .03), (980, .35, .015))) + lp(nz(.4), 3000) * np.exp(-x * 60), g, pan, wet)
def rattle(t0, dur, m, g, lo, hi):                                                    # loose things knocking about
    for q in np.sort(rng.beta(1.1, 2.6, m)) * dur: f_ = rng.uniform(lo, hi); x = tt(.12); put(DRY, t0 + q, (np.sin(2 * np.pi * f_ * x) + .5 * np.sin(2 * np.pi * f_ * 2.71 * x)) * np.exp(-x * rng.uniform(40, 110)) + hp(nz(.12), 2000) * np.exp(-x * 200) * .4, g * rng.uniform(.3, 1), rng.uniform(-.6, .6), .15)
def rub(t0, dur, lo, hi, g, pan=0., p=1.): x = tt(dur); w_ = 1 + .5 * lp(nz(dur), 30) / .05; put(DRY, t0, bp(nz(dur), lo, hi) * np.sin(np.pi * np.clip(x / dur, 0, 1) ** p) ** 1.2 * np.clip(w_, .2, 2), g, pan, .15)
rub(1.75, .30, 250, 1400, 1.5, 0, 1.6); knock(1.98, 1., .9); rattle(1.98, .9, 26, .42, 900, 4200); rattle(2.6, .8, 14, .22, 900, 3800)                # drawer
rub(3.5, .2, 300, 2500, .7); rub(3.85, .45, 120, 1100, 1.7, .1, .8); knock(4.2, .75, .5); rattle(4.35, 1.0, 12, .16, 1500, 5000); rub(4.9, .5, 150, 900, .8, -.3)      # sofa
def crinkle(t0, dur, m, g):
    for q in rng.random(m) * dur: d_ = rng.uniform(.004, .03); put(DRY, t0 + q, hp(nz(d_), rng.uniform(1200, 4500)) * np.hanning(int(d_ * SR)), g * rng.uniform(.2, 1.) ** 2, rng.uniform(-.5, .5), .1)
for q in (6.35, 6.8, 7.25): crinkle(q - .05, .5, 90, .30); rub(q, .3, 400, 3000, .45, .3); knock(q + .42, .28, 1.6)                                          # bin
rattle(6.0, .5, 10, .24, 500, 1800); rattle(7.45, .9, 14, .30, 400, 1600)
for a, b, f0, g in ((2.3, 3.2, 900, .5), (3.4, 3.8, 700, .55), (4.6, 5.3, 950, .6), (5.5, 6.0, 700, .6), (6.5, 7.0, 950, .7), (7.2, 7.6, 700, .7), (7.7, 8.4, 1000, .8)): rub(a, b - a, f0 * .7, f0 * 2.1, g * .5)                       # out of breath
b = .9
while b < C[3] - .2: heart(b, float(np.interp(b, [0, C[3]], [.45, .95]))); b += float(np.interp(b, [0, C[3]], [1.1, .44]))
air = lp(rng.standard_normal(n), 6500); BED += hp(air, 900) * swell(5.8, C[3], 3) * .30
for q in C[1:4]: put(BED, q - .10, hp(lp(nz(.22), 5000), 400) * np.hanning(int(.22 * SR)), .45)
WET *= np.where(t < C[3], 1, 0); x = tt(2.4); put(DRY, C[3], np.sin(2 * np.pi * np.cumsum(33 + 80 * np.exp(-x * 13)) / SR) * np.exp(-x * 1.7), 1.15, 0, .1)                 # the mirror
BED += (np.sin(2 * np.pi * 3136 * t) * .012 + np.sin(2 * np.pi * 3150 * t) * .012) * np.clip((t - C[3]) / .1, 0, 1) * np.exp(-np.clip(t - C[3], 0, 9) * .7) * (t < C[4])
heart(9.75, .8); heart(10.75, .7); x = tt(1.); put(DRY, 10.15, bp(nz(1.), 500, 1500) * np.sin(np.pi * x) ** 2, .30, 0, .3); thud(9.3, .8)
click(C[4] + .20, .8, 1500); knock(C[4] + .22, .35, 1.8); x = tt(.5); put(DRY, C[4] + .22, np.sin(2 * np.pi * 100 * x) * np.exp(-x * 5), .12)                                    # lamp
for f_ in (440, 554.37, 659.25, 880): x = tt(2.6); put(DRY, C[4] + .42, np.sin(2 * np.pi * f_ * x) * np.exp(-x * 1.6) * np.minimum(1, x / .01), .11, .1, .7)
words(11.75, 3, .08); thud(12.1, .95)
pad = sum(np.sin(2 * np.pi * f * (1 + e) * t + p) for f in (130.8, 196., 261.6, 329.6, 392.) for e, p in ((-.0012, 0), (.0012, 1.))) * .024; env = np.clip((t - C[4] - .3) / 1., 0, 1) * (t < T2) * np.clip((T2 - t) / .25, 0, 1); BED += np.stack([pad, np.roll(pad, 300)]) * env
words(T3, 4, .12); thud(T3 + .55)

# ---------------------------------------------------------------- explain screens + end card (same bed as the other three reels)
for st in (0, 2, 4, 6, 8): put(BED, T2 + st - .12, lp(nz(.35), 4000) * np.sin(np.pi * tt(.35) / .35) ** 2, .34)
b = T2
while b < TX - .05: x = tt(.3); put(DRY, b, np.sin(2 * np.pi * np.cumsum(50 + 60 * np.exp(-x * 30)) / SR) * np.exp(-x * 9), .55); b += .5
BED += ((t >= T2) & (t < TX)) * np.clip((t - T2) / .4, 0, 1) * np.clip((TX - t) / .3, 0, 1) * sum(np.sin(2 * np.pi * f * t) for f in (130.8, 196., 261.6, 329.6)) * .028
x = tt(2.5); put(DRY, TX, np.sin(2 * np.pi * np.cumsum(50 + 40 * np.exp(-x * 12)) / SR) * np.exp(-x * 2.5) * 1.05 + lp(nz(2.5), 2500) * np.exp(-x * 7) * .5, .9, 0, .2)
for f0, d0 in ((523.25, 0), (659.25, .08), (783.99, .16), (1046.5, .24)): x = tt(2.2); put(DRY, TX + .1 + d0, np.sin(2 * np.pi * f0 * x) * np.exp(-x * 1.8), .12, 0, .3)

m = int(1.4 * SR); x = np.arange(m) / SR; lim = 1.15; DRY = np.where(np.abs(DRY) > .7 * lim, np.sign(DRY) * lim * (.7 + .3 * np.tanh((np.abs(DRY) / lim - .7) / .3)), DRY); out = DRY + BED
for c in (0, 1): ir = lp(rng.standard_normal(m), 5200) * np.exp(-x * 4.6) * np.minimum(1, x / .004); ir /= np.sqrt((ir ** 2).sum()); out[c] += .55 * fftconvolve(WET[c], ir)[:n]
ride = np.interp(t, [0, .5, 1.7, 3.5, 5.8, 8.55, 8.65, 11.2, 11.5, 13.9, 16.6, 16.8, 26.6, 26.75], RIDE); out *= 10 ** (ride / 20)      # matched to the loudness shape of the other reels
out = np.stack([hp(o, 28) for o in out]); out[:, -int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR)); out[:, :96] *= np.linspace(0, 1, 96)
out = np.tanh(out / np.abs(out).max() * 1.5) / math.tanh(1.5) * .9; wavfile.write(sys.argv[1], SR, out.T.astype(np.float32)); print('peak', np.abs(out).max().round(3), 'len', n / SR)
