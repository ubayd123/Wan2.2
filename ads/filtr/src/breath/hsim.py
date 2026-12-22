"""Hold your breath: timings, breath size, the ring that slows down as it closes."""
import math, numpy as np
from scipy.interpolate import PchipInterpolator as P
FPS = 30; TH, TO, TG, TF, T3, T2 = 3.0, 13.0, 14.7, 16.5, 19.3, 22.1; TX = T2 + 10.; TEND = TX + 3.; SH = T2 - 15.4      # hold, out, gather, formed, stay, explain
CX, CY = 540, 1040
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
_p = P([0, 2, 4, 6, 7.5, 8.6, 9.4, 10.], [0, .34, .63, .83, .915, .957, .982, 1.])
def ring(t): return float(_p(min(10., max(0., t - TH))))
def strain(t): return float(ss((min(t, TO) - TH - 2) / 8.))
def beat(t): return sum(a * math.exp(-(t - b) / .11) for b, a in _B if b <= t < b + .8)
_B = []; _t = TH + .3
while _t < TO - .15: _B += [(_t, 1.), (_t + .17, .55)]; _t += float(np.interp(_t, [TH, TO], [1.05, .46]))
def radius(t): return 120 + 205 * float(ss(t / TH)) + 10 * beat(t) * (.4 + strain(t)) - 8 * strain(t)
