"""Timing and cameras for the spot-it reel; transforms come from the rigid-body pile."""
import math, os, numpy as np
FPS = 30; T1, T2, T3, TX, TEND, HIT, HOLD = 7.6, 15.4, 12.2, 25.4, 28.4, 9.9, 12.0
_d = os.path.dirname(os.path.abspath(__file__)); PS = .74; CR, CL = .40, 8.4
def ss(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def s5(x): x = min(1., max(0., x)); return x ** 3 * (x * (6 * x - 15) + 10)
_f = _d + '/pile.npy'; P = np.load(_f) if os.path.exists(_f) else None                    # [frame, object, xyz + quat]; frame 0 = at rest, last object = filttr
PEN = P[0, -1, :3] if P is not None else np.array([3.9, -3.3, 2.5])
def world(t):
    u = max(0., (t - HIT) * FPS); u = min(u, len(P) - 1.001); i = int(u); f = u - i; a, b = P[i], P[i + 1]; q = b.copy(); s = np.sign((a[:, 3:] * b[:, 3:]).sum(1, keepdims=True)); q = a * (1 - f) + np.c_[b[:, :3], b[:, 3:] * s] * f; q[:, 3:] /= np.linalg.norm(q[:, 3:], axis=1, keepdims=True); return q
def lift(t): return ss((t - HIT) / .75)
def lerp(a, b, u): return {k: tuple(np.array(a[k]) + (np.array(b[k]) - np.array(a[k])) * u) if isinstance(a[k], tuple) else a[k] + (b[k] - a[k]) * u for k in a}
C0 = dict(pos=(-1.5, -13., 54.), aim=(.0, .4, 2), vfov=38.5, focus=(0, 0, 3), fstop=5.); C1 = dict(pos=(1.5, -10., 47.), aim=(.5, -.2, 2), vfov=37., focus=(0, 0, 3), fstop=5.)
_p = tuple(PEN); M0 = dict(pos=(-8., -4., 21.), aim=(-5.5, 5.5, 3.), vfov=27., focus=(-5.5, 5.5, 3.6), fstop=1.6); M1 = dict(pos=(_p[0] - 1.6, _p[1] - 9.5, 21.), aim=(_p[0] - .1, _p[1] - .9, 3.), vfov=27., focus=(_p[0], _p[1], 3.4), fstop=1.6)
H0 = dict(pos=(0., -9., 60.), aim=(0, 1.35, 20.), vfov=30., focus=(0, 3.5, 26.5), fstop=2.2)
def camera(t, shot):
    if shot == 1: return lerp(C0, C1, .5 * min(1, t / T1) + .5 * ss(t / T1))
    if t < HIT: return lerp(M0, M1, s5((t - T1 + .1) / (HIT - T1 + .05)))
    k = (t - HIT + .15) / (HOLD - HIT + .1); c = lerp(M1, H0, s5(k)); p = world(t)[-1, :3]; b = ss((t - HIT) / .5) * (1 - ss((k - .45) / .55))       # keep filttr in frame on the way up
    a = np.array(c['aim']); pa = p + np.array([0, -1.2, 0]); c['aim'] = tuple(a * (1 - b) + pa * b); v = ss((t - HIT) / .35); c['focus'] = tuple(np.array(M1['focus']) * (1 - v) + p * v); return c
def torch(t):
    a = -2.2 + t * 1.02; return np.array([5.6 * math.sin(a * 1.0), 11.5 * math.sin(a * .73 + .9)])
