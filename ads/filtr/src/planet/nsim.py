"""This is not a planet: the ember of a cigarette from very close, one continuous pull back. 1 cm = 20 units, ember apex at z=0."""
import math, numpy as np
from scipy.interpolate import PchipInterpolator as P
FPS = 30; REV, OFF, T3, T2 = 9.6, 13.4, 15.9, 18.7; HOLD = 15.6; TX = T2 + 10.; TEND = TX + 3.; SH = T2 - 15.4        # reveal, ember dies, stay, explain
RC, HC, LC = 8., 10.5, 168.; PS, PXP = 20., 62.                                            # cigarette radius, ember height, length; filttr scale and x
def ss(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
K = [0, 2.2, 4.0, 5.4, 6.6, 7.8, 8.6, 9.6, 11.4, 13.2, 15.6]                                # camera keys
_ld = P(K, np.log([2.2, 3.0, 5.4, 14., 33., 46., 66., 150., 190., 215., 700.]))                # distance from the aim point
_el = P(K, [27, 26, 25, 24, 22, 20, 17, 12, 9, 8, 4]); _az = P(K, [-62, -50, -40, -32, -26, -20, -16, -8, -3, 0, 4])
_ax = P(K, [0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 31.]); _az_ = P(K, [.45, .45, .6, 1.8, 3.4, 3.2, -1., -15., -21, -24., -14.])
def camera(t, shot=1):
    if t > 13.2: u = min(1., (t - 13.2) / 2.4); t = 13.2 + 2.4 * (u + u * u - u ** 3)                 # glide to a stop
    d = math.exp(float(_ld(t))); e, a = math.radians(float(_el(t))), math.radians(float(_az(t))); aim = np.array([float(_ax(t)), 0, float(_az_(t))])
    pos = aim + d * np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); vf = 52 - 22 * ss((t - 5.5) / 5)
    return dict(pos=tuple(pos), aim=tuple(aim), vfov=vf, focus=(0, -3 * ss((t - 4) / 3), -1.5 * ss((t - 4) / 3)) if t < 13 else (31 * ss((t - 13) / 2), 0, -40), fstop=0)
def heat(t):                                                                                # breathes like someone drawing on it, then goes out
    h = .80 + .22 * math.sin(2 * math.pi * (t - .4) / 2.6) + .5 * math.exp(-((t - 11.9) / .55) ** 2); return h * (1 - ss((t - OFF) / .55)) + .0
def lit(t): return ss((t - OFF - .35) / .9)
def project(p, t):
    c = camera(t); q = np.array(c['pos'], float); f = np.array(c['aim'], float) - q; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, f); d = np.asarray(p, float) - q; z = d @ f; k = 960 / math.tan(math.radians(c['vfov']) / 2) / z; return 540 + d @ r * k, 960 - d @ u * k, k
