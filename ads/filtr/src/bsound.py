import sys, math, numpy as np
from scipy.io import wavfile
from scipy.signal import lfilter, fftconvolve
SR = 48000; T1, T2, TEND = 7.6, 15.4, 28.4; T3 = 12.2; TX = 25.4; rng = np.random.default_rng(4)
n = int(TEND * SR); t = np.arange(n) / SR; x = np.zeros(n)
def lp(s, fc): a = math.exp(-2 * math.pi * fc / SR); return lfilter([1 - a], [1, -a], s)
def at(t0, sig, g=1.):
    i = int(t0 * SR); j = min(n, i + len(sig)); x[i:j] += sig[:j - i] * g
u = np.clip(t / T1, 0, 1); pre = t < T1
saw = sum(np.sin(2 * np.pi * 55 * k * t) / k for k in range(1, 12)); x += pre * (lp(saw, 220) * (1 - u ** 2) + lp(saw, 1600) * u ** 2) * (.25 + .5 * u) * .6
x += pre * np.sin(2 * np.pi * np.cumsum(740 + 260 * u ** 3) / SR) * (.04 + .12 * u ** 2) * (1 + .3 * np.sin(2 * np.pi * (5 + 9 * u) * t))
bt = .3
while bt < T1 - .1:                                            # heartbeat that speeds up
    rate = 62 + 70 * (bt / T1) ** 2; tl = np.arange(int(.35 * SR)) / SR
    th = np.sin(2 * np.pi * (48 + 30 * np.exp(-tl * 30)) * tl) * np.exp(-tl * 14); at(bt, th, .9); at(bt + .16, th, .55); bt += 60 / rate
x += pre * lp(rng.standard_normal(n), 6000) * u ** 4 * .25         # air riser into the cut
tl = np.arange(int(1.2 * SR)) / SR; at(T1, np.sin(2 * np.pi * (60 * np.exp(-tl * 2)) * tl) * np.exp(-tl * 3) * .9)   # sub drop at the cut
at(T1, lp(rng.standard_normal(int(.4 * SR)), 1200) * np.exp(-np.arange(int(.4 * SR)) / SR * 9) * .5)
post = (t >= T1) & (t < T2); x += post * np.sin(2 * np.pi * 110 * t) * .05 * (1 + .5 * np.sin(2 * np.pi * .5 * t))   # quiet room tone
for k0, nw, dq in ((T1 + .05, 7, .07), (T1 + 2.3, 6, .1), (.3, 3, .12), (.65, 5, .1)):
    for q in range(nw): tl = np.arange(int(.04 * SR)) / SR; at(k0 + q * dq, rng.standard_normal(len(tl)) * np.exp(-tl * 160) * .25)
at(8.0, np.sin(2 * np.pi * 1320 * np.arange(int(.5 * SR)) / SR) * np.exp(-np.arange(int(.5 * SR)) / SR * 8) * .25)
k = 9.0
while k < T1 + 2.3:                                                  # counter ticks
    tl = np.arange(int(.03 * SR)) / SR; at(k, np.sin(2 * np.pi * 2400 * tl) * np.exp(-tl * 200) * .08); k += .1
tl = np.arange(int(.6 * SR)) / SR; at(T3 + .55, np.sin(2 * np.pi * (55 + 90 * np.exp(-tl * 25)) * tl) * np.exp(-tl * 7) * .9)
for q in range(4): tl = np.arange(int(.04 * SR)) / SR; at(T3 + q * .12, rng.standard_normal(len(tl)) * np.exp(-tl * 160) * .25)
tl = np.arange(int(2.5 * SR)) / SR; at(TX, np.sin(2 * np.pi * (50 + 40 * np.exp(-tl * 12)) * tl) * np.exp(-tl * 2.5) * 1.1 + lp(rng.standard_normal(len(tl)), 2500) * np.exp(-tl * 7) * .6)
for f0, d0 in ((523.25, 0), (659.25, .08), (783.99, .16), (1046.5, .24)):
    tl = np.arange(int(2.2 * SR)) / SR; at(TX + .1 + d0, np.sin(2 * np.pi * f0 * tl) * np.exp(-tl * 1.8) * .12)
for st in (0, 2, 4, 6, 8):                                      # swish on every explain screen
    tl = np.arange(int(.35 * SR)) / SR; at(T2 + st - .12, lp(rng.standard_normal(len(tl)), 4000) * np.sin(np.pi * tl / .35) ** 2 * .35)
b = T2
while b < TX - .05:                                              # soft pulse, 120 bpm
    tl = np.arange(int(.3 * SR)) / SR; at(b, np.sin(2 * np.pi * (50 + 60 * np.exp(-tl * 30)) * tl) * np.exp(-tl * 9) * .55); b += .5
seg = (t >= T2) & (t < TX); env = np.clip((t - T2) / .4, 0, 1) * np.clip((TX - t) / .3, 0, 1)
x += seg * env * sum(np.sin(2 * np.pi * f * t) for f in (130.8, 196.0, 261.6, 329.6)) * .025
import sys as _s; _OUT = _s.argv[1]; _s.argv = ['x', 'energy']; from balance import theta
prev = theta(0)
for q in np.arange(.02, T2, .02):                                    # a tiny metallic tink each time it rocks back through upright
    th = theta(q)
    if (th - 1) * (prev - 1) < 0:
        tl = np.arange(int(.4 * SR)) / SR; at(q, (np.sin(2 * np.pi * 3100 * tl) + .5 * np.sin(2 * np.pi * 4870 * tl)) * np.exp(-tl * 14) * .05)
    prev = th
tl = np.arange(int(1.6 * SR)) / SR; at(5.9, np.sin(2 * np.pi * np.cumsum(70 + 20 * tl) / SR) * np.sin(np.pi * tl / 1.6) * .25)   # groan under the big lean
tl = np.arange(int(.6 * SR)) / SR; at(T1 + 2.75, np.sin(2 * np.pi * (55 + 90 * np.exp(-tl * 25)) * tl) * np.exp(-tl * 7) * .8)
m = int(1.8 * SR); ir = rng.standard_normal(m) * np.exp(-np.arange(m) / SR * 3); ir = lp(ir, 5000); x = x + .3 * fftconvolve(x, ir)[:n] / np.abs(ir).sum() * 25
x[-int(.3 * SR):] *= np.linspace(1, 0, int(.3 * SR)); x = x / np.abs(x).max() * .9
wavfile.write(_OUT, SR, np.stack([x, x], 1).astype(np.float32))
