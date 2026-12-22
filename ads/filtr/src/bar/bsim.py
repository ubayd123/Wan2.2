"""Loading bar made of filttr-shaped tubes: fills to 99%, sticks, filttr is the missing piece (cm, s)."""
import math, numpy as np
FPS = 30; T1, T2, T3, TX, TEND, HIT, HOLD = 7.6, 15.4, 12.2, 25.4, 28.4, 9.9, 12.0
NR = 12; PITCH = 1.92; XS = (np.arange(NR) - (NR - 1) / 2) * PITCH; PXX = float(XS[-1]); SEAT = -.55; R, PH = .70, 13.2
def ss(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def s5(x): x = min(1., max(0., x)); return x ** 3 * (x * (6 * x - 15) + 10)
_K = np.array([(-1, 2), (0, 6), (.8, 24), (1.5, 45), (2.0, 52), (2.6, 71), (3.2, 80), (3.8, 90), (4.4, 94), (4.9, 96.5), (5.35, 98), (5.8, 99), (40, 99)], float)
def pct(t): return float(np.interp(t, _K[:, 0], _K[:, 1])) if t < HIT + .02 else 100.
STUTTER = [6.3, 6.95, 7.45, 8.15, 8.8, 9.3]                                              # tries again, fails again
def strain(t): return max([math.exp(-(t - s) / .16) * (t >= s) for s in STUTTER]) if t < HIT else 0.
def tube(i, t):
    """fill 0..1, orange wave 0..1, brightness"""
    f = min(1., max(0., pct(t) / 99. * (NR - 1) - i)) if t < HIT else 1.; w = 0.; b = 1.
    if t < HIT and i == NR - 2 and pct(t) >= 98.9: f = 1 - .10 * strain(t); b = 1 - .45 * strain(t)
    if t >= HIT: k = t - HIT - .055 * (NR - 2 - i); w = ss(k / .16); b = 1 + 1.5 * math.exp(-max(0., k) / .16) * (k > 0) - .68 * ss((k - .4) / .9)
    return f, w, max(0., b)
def slot(t): return (.25 + .75 * (.5 + .5 * math.cos((t - 5.8) * 2 * math.pi / .72))) * ss((t - 5.5) / .3) if t < HIT else 0.
def pen(t):
    k = t - HIT; return (SEAT - 170 * k if k > -.5 else None) if k < 0 else SEAT + .5 * math.exp(-k * 11) * abs(math.sin(k * 26))
def warm(t): return ss((t - 9.95) / .7)
def lerp(a, b, u): return {k: tuple(np.array(a[k]) + (np.array(b[k]) - np.array(a[k])) * u) if isinstance(a[k], tuple) else a[k] + (b[k] - a[k]) * u for k in a}
C0 = dict(pos=(-9., -52., 14.), aim=(0, 0, 6.6), vfov=51.5, focus=(0, -.6, 7), fstop=5.6); C1 = dict(pos=(5., -50., 11.5), aim=(.35, 0, 6.5), vfov=50.5, focus=(4, -.6, 7), fstop=5.6)
M0 = dict(pos=(3.5, -25., 13.5), aim=(PXX - 1.5, 0, -1.0), vfov=31., focus=(PXX, -.4, .5), fstop=2.4); M1 = dict(pos=(6.2, -23., 12.), aim=(PXX - 1.0, 0, -.8), vfov=27., focus=(PXX, -.4, .5), fstop=2.4)
H0 = dict(pos=(PXX + 3.5, -46., 11.5), aim=(PXX - 1.15, 0, 4.0), vfov=30., focus=(PXX, -.7, 7), fstop=1.8)
def camera(t, shot):
    if shot == 1: return lerp(C0, C1, .35 * min(1, t / T1) + .65 * ss(t / T1))
    if t < HIT: return lerp(M0, M1, min(1, (t - T1) / 2.3))
    return lerp(M1, H0, s5((t - HIT - .02) / (HOLD - HIT - .1)))
def project(p, t, shot):
    c = camera(t, shot); q = np.array(c['pos'], float); f = np.array(c['aim'], float) - q; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, f); d = np.asarray(p, float) - q; z = d @ f; k = 960 / math.tan(math.radians(c['vfov']) / 2) / z; return 540 + d @ r * k, 960 - d @ u * k, k
