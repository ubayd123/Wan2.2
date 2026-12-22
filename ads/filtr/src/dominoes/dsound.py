"""Soundtrack for the domino reel, locked to the solved contact times. usage: dsound.py OUT.wav"""
import sys, math, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
import domsim as D
SR = 48000; T1, T2, T3, TX, TEND, HIT = D.T1, D.T2, D.T3, D.TX, D.TEND, D.THIT; SLOW = D.T_LASTSTART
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

# ---------------------------------------------------------------- one object hitting the next
def clack(kind, base, d=.30):
    x = tt(d); y = np.zeros_like(x)
    if kind == 'P':                                                                 # cardboard: dull, papery
        for m, (r, dec, a) in enumerate(((1, .020, 1.), (1.83, .014, .7), (2.9, .010, .45), (4.4, .006, .25))): y += a * np.sin(2 * np.pi * base * .36 * r * x + m) * np.exp(-x / dec)
        y += bp(nz(d), 500, 3200) * np.exp(-x / .009) * 1.1
    else:                                                                           # hard plastic: bright, short ring
        for m, (r, dec, a) in enumerate(((1, .024, 1.), (1.62, .017, .8), (2.41, .012, .6), (3.37, .008, .45), (4.9, .005, .3))): y += a * np.sin(2 * np.pi * base * r * x + m) * np.exp(-x / dec)
        y += hp(nz(d), 2500) * np.exp(-x / .0035) * .8
    return y + .55 * np.sin(2 * np.pi * np.cumsum(88 + 70 * np.exp(-x * 60)) / SR) * np.exp(-x / .045)
SC = [0, 2, 3, 5, 7, 8, 10]                                                          # natural minor, climbing one step per hit
def note(k, d=.5): f = 82.41 * 2 ** ((SC[k % 7] + 12 * (k // 7)) / 12) * 2; x = tt(d); return (np.sin(2 * np.pi * f * x) * np.exp(-x / .13) + .3 * np.sin(2 * np.pi * f * 3.98 * x) * np.exp(-x / .03)) * np.minimum(1, x / .001)
for k in range(1, D.N):
    tm = D.TAU[k]; px, _ = D.project((*D.PIV[k], 5.), min(tm, T1), 1); pan = float(np.clip((px - 540) / 540, -1, 1)) * .55; near = np.interp(tm, [0, 5.4], [.55, 1.]); acc = 1.25 if k == D.N - 1 else 1.
    put(DRY, tm, clack(D.KIND[k], rng.uniform(860, 1120)), .50 * near * acc, pan, .30); put(DRY, tm, note(k - 1), .17 * near, pan * .6, .5)
    put(DRY, tm + rng.uniform(.07, .11), clack(D.KIND[k - 1], rng.uniform(700, 900), .15), .09 * near, pan, .2)                  # the one behind slapping down
put(DRY, 0., clack('V', 980), .30, 0., .3)
rattle = bp(rng.standard_normal(n), 1500, 6000) * (np.abs(lp(rng.standard_normal(n), 40)) ** 2); rattle /= np.abs(rattle).max(); BED += rattle * .10 * np.clip(t / 1.5, 0, 1) * (t < SLOW + .5) * np.clip((SLOW + .5 - t) / .5, 0, 1)

# ---------------------------------------------------------------- tension bed
u = np.clip(t / T1, 0, 1); saw = sum(np.sin(2 * np.pi * 41.2 * k * t + k) / k for k in range(1, 14)); dr = lp(saw, 170) * .30 + lp(saw, 900) * .16 * u ** 2; BED += dr * (.35 + .65 * np.clip((t - 4.) / 2.4, 0, 1)) * (t < T1)
x = tt(1.1); put(BED, SLOW - .02, np.sin(2 * np.pi * np.cumsum(330 * np.exp(-x * 2.6) + 34) / SR) * np.sin(np.pi * np.clip(x / 1.1, 0, 1)) ** .7 * np.exp(-x * .8), .42, 0, .4)   # time stretches
put(BED, SLOW - .05, lp(nz(1.3), 1400) * np.sin(np.pi * tt(1.3) / 1.3) ** 2 * np.linspace(1, .3, int(1.3 * SR)), .30, 0, .3)
def heart(t0, g):
    x = tt(.4); th = np.sin(2 * np.pi * np.cumsum(46 + 34 * np.exp(-x * 30)) / SR) * np.exp(-x * 12); put(DRY, t0, th, g, 0, .1); put(DRY, t0 + .17, th, g * .6, 0, .1)
b = 5.95
for d in (.66, .60, .54): heart(b, .85); b += d
for b, g in ((7.95, .55), (8.6, .60), (9.15, .68), (9.55, .72)): heart(b, g)
air = lp(rng.standard_normal(n), 6500); hiss = hp(air, 900); BED += hiss * swell(6.2, T1, 3) * .34 + hiss * swell(8.7, HIT - .06, 3) * .30
ph = 2 * np.pi * np.cumsum(620 + 520 * np.clip((t - 5.9) / 1.7, 0, 1) ** 2) / SR; BED += np.sin(ph) * (1 + .3 * np.sin(2 * np.pi * 7 * t)) * swell(5.9, T1, 2) * .10
ph = 2 * np.pi * np.cumsum(520 + 760 * np.clip((t - 8.2) / 1.65, 0, 1) ** 2) / SR; BED += (np.sin(ph) + .5 * np.sin(ph * 1.498)) * (1 + .3 * np.sin(2 * np.pi * 9 * t)) * swell(8.2, HIT - .06, 2) * .10
x = tt(1.2); put(DRY, T1, np.sin(2 * np.pi * np.cumsum(58 * np.exp(-x * 1.6) + 26) / SR) * np.exp(-x * 2.8), .95, 0, .1); put(DRY, T1, lp(nz(.4), 1300) * np.exp(-tt(.4) * 9), .45, 0, .3)          # the cut
room = (np.sin(2 * np.pi * 110 * t) * .05 + np.sin(2 * np.pi * 55 * t) * .07) * (1 + .5 * np.sin(np.pi * t)); BED += room * ((t >= T1) & (t < HIT - .05))
def words(t0, m, dt):
    for q in range(m): put(DRY, t0 + q * dt, hp(nz(.04), 1200) * np.exp(-tt(.04) * 160), .16, 0, .1)
def ding(t0, f=1320, g=.22): x = tt(.6); put(DRY, t0, (np.sin(2 * np.pi * f * x) + .3 * np.sin(2 * np.pi * f * 2.76 * x) * np.exp(-x * 14)) * np.exp(-x * 8), g, 0, .4)
def thud(t0, g=.85): x = tt(.7); put(DRY, t0, np.sin(2 * np.pi * np.cumsum(52 + 95 * np.exp(-x * 25)) / SR) * np.exp(-x * 6.5), g, 0, .15); put(DRY, t0, lp(nz(.08), 3000) * np.exp(-tt(.08) * 60), .25 * g, 0, .2)
words(T1 + .05, 6, .07); ding(8.0); k = 9.0
while k < HIT - .08: x = tt(.03); put(DRY, k, np.sin(2 * np.pi * 2400 * x) * np.exp(-x * 200), .075); k += .1

# ---------------------------------------------------------------- the hit on filttr: a gap of silence, then it lands, rocks, settles
gate = np.ones(n); a, c = int((HIT - .055) * SR), int(HIT * SR); gate[a:c] = 0; gate[a - 480:a] = np.linspace(1, 0, 480); BED *= gate; DRY *= gate; WET *= gate
put(DRY, HIT, clack('V', 940, .4), .95, 0, .7); x = tt(.9); put(DRY, HIT, (np.sin(2 * np.pi * 1245 * x) * np.exp(-x / .085) + .55 * np.sin(2 * np.pi * 2511 * x) * np.exp(-x / .05) + .3 * np.sin(2 * np.pi * 3740 * x) * np.exp(-x / .03)), .42, .1, .9)
x = tt(1.6); put(DRY, HIT, np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-x * 14)) / SR) * np.exp(-x * 2.4), 1.05, 0, .1); put(DRY, HIT, lp(nz(.5), 2600) * np.exp(-tt(.5) * 11), .40, 0, .5)
tk = HIT
for d, g in ((.46, .50), (.30, .32), (.20, .20), (.13, .12), (.09, .07)):                    # its base tapping back down each time
    tk += d; x = tt(.12); put(DRY, tk, np.sin(2 * np.pi * 1690 * x) * np.exp(-x / .010) + .6 * np.sin(2 * np.pi * 2870 * x) * np.exp(-x / .006) + .8 * np.sin(2 * np.pi * 150 * x) * np.exp(-x / .03), g, .12, .5)
words(10.0, 5, .1); thud(10.75, 1.); ding(10.75, 1046.5, .14)
pad = sum(np.sin(2 * np.pi * f * (1 + e) * t + p) for f in (130.8, 196., 261.6, 329.6, 392.) for e, p in ((-.0012, 0), (.0012, 1.))) * .018; env = np.clip((t - 10.3) / 1.6, 0, 1) * (t < T2) * np.clip((T2 - t) / .25, 0, 1); BED += np.stack([pad, np.roll(pad, 300)]) * env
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
ride = np.interp(t, [0, 2.6, 3.6, 5.2, 5.8, 7.55, 7.7, 9.85, 9.9, 10.9, 11.4, 15.3, 15.5, 25.3, 25.45], [5.5, 5., 2.5, 1., -1.5, -1.5, -3.6, -3.6, -2., -2., 0., 0., 2.2, 2.2, -.6]); out *= 10 ** (ride / 20)      # matched to the loudness shape of the other reels
out = np.stack([hp(o, 28) for o in out]); out[:, -int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR)); out[:, :96] *= np.linspace(0, 1, 96)
out = np.tanh(out / np.abs(out).max() * 1.5) / math.tanh(1.5) * .9; wavfile.write(sys.argv[1], SR, out.T.astype(np.float32)); print('peak', np.abs(out).max().round(3), 'len', n / SR)
