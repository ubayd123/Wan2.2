"""3am: phone-torch point of view. Clock and drawer, sofa, bin, mirror, then the lamp comes on. cm, s."""
import math, numpy as np
from scipy.interpolate import PchipInterpolator as P
FPS = 30; CUT = [0., 3.5, 5.8, 8.6, 11.3]; HOLD, T3, T2 = 13.5, 13.9, 16.7; TX = T2 + 10.; TEND = TX + 3.; SH = T2 - 15.4
def ss(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def back(x): x = min(1., max(0., x)); return 1 - (1 - x) ** 3 * math.cos(x * 5.)
def shot(t): return max(i for i, c in enumerate(CUT) if t >= c - 1e-6)
def drawer(t): return 27 * back((t - 1.75) / .42)                                              # yanked open
def cushion(t): return 62 * back((t - 3.85) / .5)                                              # degrees
def dig(t): return [ss((t - a) / .38) for a in (6.35, 6.8, 7.25)]                              # paper thrown aside
def torch(t):                                                                                  # flickers on, off when the lamp comes on
    if t < .55: return 0.
    if t < .80: return (1., .1, .8, .0, 1.)[int((t - .55) / .05)]
    return 1. if t < CUT[4] else 0.
def lamp(t): return 0. if t < CUT[4] + .22 else (1. if t > CUT[4] + .34 else .35)
_n = np.random.default_rng(4).uniform(-1, 1, (6, 400))
def hand(t, k, f=1.7): x = t * f + 40; i = int(x); u = x - i; u = u * u * (3 - 2 * u); return float(_n[k, i % 400] * (1 - u) + _n[k, (i + 1) % 400] * u)
KEY = [ # shot: (t, cam pos, cam aim, torch aim)
 [(0, (3, -44, 17), (0, 0, 4), (-1, 0, 4)), (1.45, (3, -43, 19), (0, 0, 3.5), (-1, 0, 4)), (1.95, (3, -52, 43), (0, -17, -8), (0, -20, -10)), (2.5, (2, -49, 42), (0, -20, -12), (-9, -20, -14)), (3.0, (1, -47, 40), (0, -20, -13), (9, -22, -14)), (3.5, (2, -46, 39), (0, -20, -13), (2, -17, -14))],
 [(3.5, (-6, -78, 62), (0, -10, 14), (4, -14, 14)), (4.2, (-2, -70, 60), (0, -4, 6), (0, -4, 5)), (4.7, (2, -62, 55), (2, 0, 3), (-14, -2, 3)), (5.2, (2, -58, 52), (2, 0, 3), (14, -2, 3)), (5.8, (3, -55, 50), (3, 0, 3), (6, -2, 3))],
 [(5.8, (4, -19, 32), (7, 0, -9), (6, 0, -8)), (6.6, (6, -14, 27), (7, 0, -10), (9, 0, -10)), (7.4, (7.5, -10, 22), (7, 0, -11), (5, 1, -10)), (8.6, (7, -7.5, 17), (7, .4, -11), (7.5, .6, -10))],
 [(8.6, (6, -62, 4), (4, 0, -34), (4, 0, -34)), (9.05, (3, -62, 6), (0, 0, 2), (0, 0, 3)), (9.4, (1, -61, 7), (.5, 0, 2), (0, 0, 5)), (11.3, (0, -48, 6.5), (.5, 0, 2.6), (0, 0, 5.5))],
 [(11.3, (2, -74, 21), (-2., 0, 7.6), (0, 0, 4)), (12.0, (0, -70, 18), (-2., 0, 7.8), (0, 0, 4)), (13.5, (-1.5, -60, 13), (-2., 0, 8.0), (0, 0, 4))]]
_P = [[P([k[0] for k in s], np.array([k[j] for k in s], float)) for j in (1, 2, 3)] for s in KEY]
VF = [38, 46, 44, 44, 34]; SHK = [1., 1.5, 1.2, .9, .12]
def camera(t, s):
    u = min(max(t, CUT[s]), KEY[s][-1][0]); p, a, l = (np.array(f(u)) for f in _P[s]); d = np.linalg.norm(a - p); q = SHK[s] * d * .011
    if s == 4: e = ss((t - CUT[4]) / 2.2); q *= 1 - e
    if s == 0: q *= .35 + .65 * ss((t - 1.4) / .4)
    a = a + q * np.array([hand(t, 0) + .35 * hand(t, 1, 5.), 0, hand(t, 2) + .35 * hand(t, 3, 5.)]); p = p + q * .5 * np.array([hand(t, 4, 1.2), 0, hand(t, 5, 1.2)]); return dict(pos=p, aim=a, light=l + q * 2.2 * np.array([hand(t - .1, 1), 0, hand(t - .1, 4)]), vfov=VF[s])
