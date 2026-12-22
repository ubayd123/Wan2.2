"""Timing, motion and cameras for the flame reel (cm, seconds). filttr hangs tilted, white end down-left; a lighter rises to it, stops just short, and dies."""
import math, numpy as np
FPS = 30; T1, T2, T3, TX, TEND, HIT = 7.6, 15.4, 12.2, 25.4, 28.4, 9.9; HOLD = 11.9; GUST = 5.15
def ss(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def s5(x): x = min(1., max(0., x)); return x ** 3 * (x * (6 * x - 15) + 10)
TILT = math.radians(56); AX = np.array([math.sin(TILT), 0, math.cos(TILT)])            # from the white tip up along the inhaler
TIP = np.zeros(3); FX = -.28                                                            # tip centre is the origin; flame stands just left of centre
FH = 2.7                                                                                 # nominal flame height above the nozzle
LOW = -.62                                                                               # lowest point of the white tip near the flame
def n1(t, s=0.): return (math.sin(t * 7.3 + s) + .6 * math.sin(t * 12.9 + 1.7 * s + 1) + .35 * math.sin(t * 23.1 + 2.3 * s)) / 1.95
def gust(t):
    k = t - GUST; return 0. if k < 0 else ss(k / .16) * (1 - ss((k - .55) / .55))
def flame(t):
    """height, lean (cm sideways at the tip), power 0..1"""
    g = gust(t); h = FH * (1 + .035 * n1(t) + .05 * n1(t * .37, 3)) * (1 - .66 * g); lean = .10 * n1(t * .6, 1.) + (-1.25 + .35 * math.sin(t * 38)) * g
    p = (1 + .05 * n1(t * 1.3, 5)) * (1 - .62 * g)
    if t > 9.45: p *= 1 + .18 * ss((t - 9.45) / .3)
    if t > HIT: d = max(0., 1 - (t - HIT) / .17); h *= max(.02, d ** .7); p *= d ** 1.3; lean += -.5 * (1 - d)
    return h, lean, max(0., p)
def gap(t):
    a = 4.4 * (1 - s5(t / 7.0)) ** 1.0 * (1 - .10 * math.sin(math.pi * min(1, t / 7.0)))
    b = .14 + .22 * (1 - ss((t - 6.2) / 3.2)); return a + b
def lighter(t):
    """nozzle position"""
    z = LOW - gap(min(t, HIT)) - FH * 1.045
    if t > HIT + .25: z -= 10.5 * s5((t - HIT - .25) / 2.0)
    return np.array([FX + .05 * math.sin(t * .9) * (t < T1) , 0., z + .02 * math.sin(t * 2.1)])
def warm(t): return ss((t - 10.35) / .9)                                                 # the hero light comes up after the dark beat
def lerp(a, b, u): return {k: tuple(np.array(a[k]) + (np.array(b[k]) - np.array(a[k])) * u) if isinstance(a[k], tuple) else a[k] + (b[k] - a[k]) * u for k in a}
C0 = dict(pos=(-9., -50., -4.0), aim=(.75, 0, -1.9), vfov=25.5, focus=(-.1, 0, -.4), fstop=1.6)
C1 = dict(pos=(1.5, -40., -2.6), aim=(.55, 0, -1.0), vfov=20.5, focus=(-.1, 0, -.4), fstop=1.6)
M0 = dict(pos=(-3.0, -26., -2.6), aim=(.0, 0, -1.55), vfov=16.5, focus=(-.15, -.4, -.6), fstop=2.0)
M1 = dict(pos=(-1.6, -25., -2.4), aim=(.0, 0, -1.45), vfov=15.2, focus=(-.15, -.4, -.6), fstop=2.0)
PC = AX * 6.6                                                                            # the inhaler turns about its own middle
def spin(t): return math.pi + TILT + (math.pi - TILT + math.radians(9)) * s5((t - 10.3) / 1.55)
H0 = dict(pos=(PC[0] - 1.5, -50., 1.5), aim=(PC[0], 0, -.6 + 2.2), vfov=24., focus=(PC[0], -.6, 4.), fstop=2.4)
def camera(t, shot):
    if shot == 1: return lerp(C0, C1, .35 * min(1, t / T1) + .65 * ss(t / T1))
    if t < 10.05: return lerp(M0, M1, min(1, (t - T1) / 2.45))
    return lerp(M1, H0, s5((t - 10.05) / (HOLD - 10.05)))
def project(p, t, shot):
    c = camera(t, shot); q = np.array(c['pos'], float); f = np.array(c['aim'], float) - q; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, f)
    d = np.asarray(p, float) - q; z = d @ f; k = 960 / math.tan(math.radians(c['vfov']) / 2) / z; return 540 + d @ r * k, 960 - d @ u * k, k
