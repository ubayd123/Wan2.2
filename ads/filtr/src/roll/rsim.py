"""A tube vape rolls to a table edge, teeters; filttr rolls in and knocks it into the bin (cm, s)."""
import math, os, numpy as np
from scipy.interpolate import PchipInterpolator
FPS = 30; T1, T2, T3, TX, TEND, HIT, HOLD = 7.6, 15.4, 12.2, 25.4, 28.4, 9.9, 12.0
VR, VL = 1.05, 9.6; PR, PH = .70, 13.2; BX, BR, BZ, BH = 7.1, 6.6, -5.5, 12.; _d = os.path.dirname(os.path.abspath(__file__))
def ss(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def s5(x): x = min(1., max(0., x)); return x ** 3 * (x * (6 * x - 15) + 10)
_x = PchipInterpolator([-.5, 0, 1.2, 2.4, 3.4, 4.3, 4.9, 5.25, 5.8, 6.2, 7.0, 7.8, 9.0, 9.9], [-16., -13.6, -9.2, -5.7, -3.3, -1.75, -1.42, -1.45, -2.0, -1.85, -.95, -.42, -.16, -.10])
XE = -.10; DX = 2 * math.sqrt(VR * PR); PHIT = XE - DX
def vape_x(t): return float(_x(t)) + (.05 * math.sin((t - 7.8) * 5.2) * ss((t - 7.8) / .5) * (1 - .5 * ss((t - 9.2) / .6)) if t > 7.8 else 0.)
_f = _d + '/fall.npy'; FALL = np.load(_f) if os.path.exists(_f) else None                # [frame, object, xyz+quat]: junk..., last = the vape, frame 0 = HIT
def rollq(a): return np.array([math.cos(a / 2), 0., math.sin(a / 2), 0.])                 # turn about +y
def qm(a, b): w, x, y, z = a; W, X, Y, Z = b; return np.array([w * W - x * X - y * Y - z * Z, w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W])
LAY = np.array([math.sqrt(.5), -math.sqrt(.5), 0., 0.])                                  # local +z -> world +y
def vape(t):
    if t <= HIT: x = vape_x(t); return np.array([x, 0., VR]), qm(rollq(x / VR + .9), LAY)
    v = FALL[:, -1]; u = min((t - HIT) * FPS, len(v) - 1.001); i = int(u); f = u - i; a, b = v[i], v[i + 1]; q = a[3:] * (1 - f) + b[3:] * f * (1 if a[3:] @ b[3:] > 0 else -1); return a[:3] * (1 - f) + b[:3] * f, q / np.linalg.norm(q)
def junk(t):
    u = min(max(0, (t - HIT) * FPS), len(FALL) - 1.001); i = int(u); f = u - i; a, b = FALL[i, :-1], FALL[i + 1, :-1]; s = np.sign((a[:, 3:] * b[:, 3:]).sum(1, keepdims=True)); q = np.c_[a[:, :3] * (1 - f) + b[:, :3] * f, a[:, 3:] * (1 - f) + b[:, 3:] * f * s]; q[:, 3:] /= np.linalg.norm(q[:, 3:], axis=1, keepdims=True); return q
XR = PHIT + 1.0                                                                          # where filttr comes to rest, safely on the table
def pen_x(t):
    k = t - HIT
    if k < 0: return PHIT + 30. * k
    return PHIT + 1.0 * (1 - math.exp(-k * 5.5) * (math.cos(k * 7) + .3 * math.sin(k * 7)))
def pen(t): x = pen_x(t); return np.array([x, 0., PR]), qm(rollq((x - XR) / PR), LAY)
def warm(t): return ss((t - 10.0) / .8)
def lerp(a, b, u): return {k: tuple(np.array(a[k]) + (np.array(b[k]) - np.array(a[k])) * u) if isinstance(a[k], tuple) else a[k] + (b[k] - a[k]) * u for k in a}
C0 = dict(pos=(32., -39., 25.), aim=(-.6, .3, -3.6), vfov=43., focus=(-6, 0, 1), fstop=4.); C1 = dict(pos=(27., -31., 16.), aim=(1.2, 0, -3.), vfov=39., focus=(-.5, 0, 1), fstop=4.)
M0 = dict(pos=(12., -19.5, 5.2), aim=(.7, -1., -.9), vfov=30., focus=(-.2, -3.5, 1), fstop=2.2); M1 = dict(pos=(12., -17.5, 4.4), aim=(.6, -1., -.7), vfov=28., focus=(-.2, -3.5, 1), fstop=2.2)
H0 = dict(pos=(41., -2., 34.), aim=(3.3, 0, -4.9), vfov=30., focus=(-.4, 0, 1.2), fstop=4.)
def camera(t, shot):
    if shot == 1: return lerp(C0, C1, .3 * min(1, t / T1) + .7 * ss(t / T1))
    if t < HIT: return lerp(M0, M1, min(1, (t - T1) / 2.3))
    return lerp(M1, H0, s5((t - HIT - .02) / (HOLD - HIT - .1)))
def project(p, t, shot):
    c = camera(t, shot); q = np.array(c['pos'], float); f = np.array(c['aim'], float) - q; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, f); d = np.asarray(p, float) - q; z = d @ f; k = 960 / math.tan(math.radians(c['vfov']) / 2) / z; return 540 + d @ r * k, 960 - d @ u * k, k
