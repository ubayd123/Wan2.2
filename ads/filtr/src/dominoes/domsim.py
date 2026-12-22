"""Domino chain for no-talk hook 4: layout, contact-solved fall angles, schedule. Units: cm, seconds. Shared by the 3D render, the overlay and the sound."""
import math, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
T1, T2, T3, TX, TEND = 7.6, 15.4, 12.2, 25.4, 28.4      # same skeleton as the other no-talk reels
THIT = 9.9                                                # the last vape finally touches filttr
N = 24                                                    # dominoes before filttr
KIND = 'V P V V P V V P V P V V P V V P V P V V P V P V'.split()
VAPE = dict(t=2.2, b=4.1, h=7.3, r=.72, rz=.28, mt=1.25, mb=2.0, mh=1.45, mr=.5)   # body + mouthpiece
PACK = dict(t=2.2, b=5.5, h=8.7, r=.10, rz=.08)
PEN = dict(r=.70, h=13.2)

def boxes(kind):
    """[(half extents, centre)] in the domino frame: origin on the front bottom edge, +x = fall direction."""
    if kind == 'P': p = PACK; return [((p['t'] / 2, p['b'] / 2, p['h'] / 2), (-p['t'] / 2, 0, p['h'] / 2))]
    v = VAPE; return [((v['t'] / 2, v['b'] / 2, v['h'] / 2), (-v['t'] / 2, 0, v['h'] / 2)), ((v['mt'] / 2, v['mb'] / 2, v['mh'] / 2 + .1), (-v['t'] / 2, 0, v['h'] + v['mh'] / 2 - .1))]
def profile(t, b, r, n=9, flat=7):
    pts = []
    for cx, cy, a0 in ((t / 2 - r, b / 2 - r, 0), (-t / 2 + r, b / 2 - r, 90), (-t / 2 + r, -b / 2 + r, 180), (t / 2 - r, -b / 2 + r, 270)):
        for a in np.radians(np.linspace(a0, a0 + 90, n)): pts.append((cx + r * math.cos(a), cy + r * math.sin(a), math.cos(a), math.sin(a)))
    return np.array(pts)
def surf(t, b, h, r, rz, x0, z0):
    """sample points on a rounded box (incl. along the flats) for contact tests."""
    p = profile(t, b, r); q = []
    for i in range(len(p)):
        a, c = p[i], p[(i + 1) % len(p)]
        for f in np.linspace(0, 1, 8 if np.hypot(*(c[:2] - a[:2])) > .4 else 2)[:-1]: q.append(a * (1 - f) + c * f)
    q = np.array(q); out = []
    zs = [(0, rz)] + [(rz * (1 - math.sin(a)), rz * (1 - math.cos(a))) for a in np.radians([30, 60, 90])]
    for z, ins in zs: out += [np.c_[q[:, 0] - q[:, 2] * ins, q[:, 1] - q[:, 3] * ins, np.full(len(q), z)], np.c_[q[:, 0] - q[:, 2] * ins, q[:, 1] - q[:, 3] * ins, np.full(len(q), h - z)]]
    for z in np.linspace(rz, h - rz, 14)[1:-1]: out.append(np.c_[q[:, :2], np.full(len(q), z)])
    return np.concatenate(out) + [x0, 0, z0]
PTS = {'P': surf(PACK['t'], PACK['b'], PACK['h'], PACK['r'], PACK['rz'], -PACK['t'] / 2, 0)}
PTS['V'] = np.concatenate([surf(VAPE['t'], VAPE['b'], VAPE['h'], VAPE['r'], VAPE['rz'], -VAPE['t'] / 2, 0), surf(VAPE['mt'], VAPE['mb'], VAPE['mh'], VAPE['mr'], .3, -VAPE['t'] / 2, VAPE['h'])])
_a = np.linspace(0, 2 * np.pi, 72, endpoint=False); PTS['F'] = np.concatenate([np.c_[PEN['r'] * np.cos(_a) - PEN['r'], PEN['r'] * np.sin(_a), np.full(72, z)] for z in np.linspace(0, PEN['h'], 60)])

def rot(psi, th):
    c, s, C, S = math.cos(psi), math.sin(psi), math.cos(th), math.sin(th)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ np.array([[C, 0, S], [0, 1, 0], [-S, 0, C]])
def sd_box(p, half, cen): return np.max(np.abs(p - np.array(cen)) - np.array(half), axis=1)
def sd(kind, p):
    if kind == 'F': return np.maximum(np.hypot(p[:, 0] + PEN['r'], p[:, 1]) - PEN['r'], np.abs(p[:, 2] - PEN['h'] / 2) - PEN['h'] / 2)
    return np.min([sd_box(p, h, c) for h, c in boxes(kind)], axis=0)

# ------------------------------------------------------------------ layout: an S that snakes toward the camera and ends left -> right into filttr at (0, 0)
GAP, GAP_LAST, AMP = 2.55, 2.75, 76.
PSI = np.radians([-AMP * (1 - math.cos(2 * math.pi * k / N)) if k < N - 1 else 0. for k in range(N + 1)])
def thick(k): return 2 * PEN['r'] if k == N else (PACK if KIND[k] == 'P' else VAPE)['t']
PIV = np.zeros((N + 1, 2)); PIV[N] = (PEN['r'], 0)         # pivot = front bottom edge; filttr's axis sits on the origin
_c = np.array([0., 0.])
for k in range(N - 1, -1, -1):
    g = GAP_LAST if k == N - 1 else GAP; s = thick(k) / 2 + thick(k + 1) / 2 + g; am = (PSI[k] + PSI[k + 1]) / 2
    _c = _c - s * np.array([math.cos(am), math.sin(am)]); PIV[k] = _c + thick(k) / 2 * np.array([math.cos(PSI[k]), math.sin(PSI[k])])
KINDS = KIND + ['F']

def clear(k, th, thn):
    """clearance between domino k (angle th) and k+1 (angle thn); < 0 = overlapping."""
    A, B = rot(PSI[k], th), rot(PSI[k + 1], thn); a, b = np.r_[PIV[k], 0], np.r_[PIV[k + 1], 0]
    pa = (PTS[KINDS[k]] @ A.T + a - b) @ B; pb = (PTS[KINDS[k + 1]] @ B.T + b - a) @ A
    return min(sd(KINDS[k + 1], pa).min(), sd(KINDS[k], pb).min())
def solve(k, thn):
    """largest fall angle of k that does not cut into k+1 leaning at thn."""
    lo, hi = 0., math.radians(4)
    while clear(k, hi, thn) > 0 and hi < math.radians(89): lo = hi; hi += math.radians(3)
    for _ in range(15):
        m = (lo + hi) / 2
        if clear(k, m, thn) > 0: lo = m
        else: hi = m
    return lo
GRID = np.radians(np.r_[0:80:2.5])
def tables():
    fn = f'{HERE}/tables.npy'; key = np.r_[GAP, GAP_LAST, AMP, N, [ord(c) for c in KIND], list(VAPE.values()), list(PACK.values()), list(PEN.values())]
    if os.path.exists(fn):
        d = np.load(fn, allow_pickle=True).item()
        if len(d['key']) == len(key) and np.allclose(d['key'], key): return d['tab']
    tab = np.array([[solve(k, g) for g in (GRID if k < N - 1 else np.radians(np.linspace(0, 12, len(GRID))))] for k in range(N)]); np.save(fn, dict(key=key, tab=tab)); return tab
TAB = tables()
def follow(k, thn): return np.interp(thn, np.radians(np.linspace(0, 12, len(GRID))) if k == N - 1 else GRID, TAB[k])
CON = TAB[:, 0]                                             # angle at which k first touches an upright k+1

# ------------------------------------------------------------------ schedule
_iv = .32 * (.18 / .32) ** (np.arange(N - 1) / (N - 2)); T_LASTSTART = 5.35
_iv *= (T_LASTSTART + .30) / _iv.sum(); TAU = np.r_[-.30, -.30 + np.cumsum(_iv), THIT]   # TAU[k] = moment k is hit and starts to go
def last_u(t):
    """0..1 progress of the last vape: normal fall -> bullet time -> creep -> snap."""
    return float(np.interp(t, *LASTC))
def _lastcurve():
    ts = np.linspace(T_LASTSTART, THIT, 400); sp = np.where(ts < 5.9, 1., np.clip(1 - (ts - 5.9) / .75, .0, 1)) ** 1.5 * 1. + .052 + .9 * np.clip((ts - (THIT - .1)) / .1, 0, 1)
    sp *= .55 + .45 * np.clip((ts - T_LASTSTART) / .35, 0, 1); p = np.r_[0, np.cumsum((sp[1:] + sp[:-1]) / 2 * np.diff(ts))]; return ts, p / p[-1]
LASTC = _lastcurve()
def rock(t):
    """filttr's own lean after the hit: a few shrinking knocks, always back to upright."""
    k = t - THIT
    if k <= 0: return 0.
    t0 = 0.
    for a, d in ((5.6, .46), (2.5, .30), (1.05, .20), (.42, .13), (.15, .09)):
        if k < t0 + d: u = (k - t0) / d; return math.radians(a) * 4 * u * (1 - u)
        t0 += d
    return 0.
def angles(t):
    """fall angle of every domino + filttr (last entry) at time t."""
    th = np.zeros(N + 1); th[N] = rock(t)
    for k in range(N - 1, -1, -1):
        if t <= TAU[k]: th[k] = 0.
        elif t < TAU[k + 1]:
            if k == N - 1: th[k] = CON[k] * last_u(t)
            else: u = (t - TAU[k]) / (TAU[k + 1] - TAU[k]); th[k] = CON[k] * math.sinh(1.5 * u) / math.sinh(1.5)
        else: th[k] = follow(k, th[k + 1])
    return th

# ------------------------------------------------------------------ camera (vfov in degrees)
def _ss(x): x = min(1., max(0., x)); return x * x * x * (x * (6 * x - 15) + 10)
def _mix(a, b, u): return tuple(p + (q - p) * u for p, q in zip(a, b))
def _pose(P, Q, u): return {k: (_mix(P[k], Q[k], u) if isinstance(P[k], tuple) else P[k] + (Q[k] - P[k]) * u) for k in P}
C0 = dict(pos=(-5., -41., 54.), aim=(-8.3, 24., -1.), vfov=50., focus=(-6., 20., 4.), fstop=1.2)
CA = dict(pos=(.47, -48.04, 43.99), aim=(-11.24, 18.64, 2.22), vfov=47.38, focus=(-6., 14., 5.), fstop=1.)      # solved in campath.py: wave always in frame, row clear of the caption
C1 = dict(pos=(-3., -27., 12.), aim=(-3.1, 0., 3.6), vfov=48., focus=(0., 0., 7.), fstop=.30)
M0 = dict(pos=(-2.6, -13., 8.6), aim=(-.95, 0., 6.55), vfov=36., focus=(-.72, -.35, 7.5), fstop=.19)
M1 = dict(pos=(-2.2, -11.8, 8.5), aim=(-.85, 0., 6.75), vfov=36., focus=(-.72, -.35, 7.5), fstop=.19)
H0 = dict(pos=(-3., -30., 13.), aim=(-2.6, 0., 2.6), vfov=48., focus=(0., 0., 7.), fstop=.35)
H1 = dict(pos=(-2., -27., 12.), aim=(-2.2, 0., 3.2), vfov=48., focus=(0., 0., 7.), fstop=.35)
def camera(t, shot):
    if shot == 1:                                             # slow drift over the whole snake, then a rush down as time stretches on the last one
        u1 = _ss(t / 5.6); u2 = _ss((t - 3.95) / 3.) * .95 + .05 * _ss((t - 5.6) / 3.); f = lambda a, m, c: a + (m - a) * u1 + (c - m) * u2
        return {k: tuple(f(a, m, c) for a, m, c in zip(C0[k], CA[k], C1[k])) if isinstance(C0[k], tuple) else f(C0[k], CA[k], C1[k]) for k in C0}
    if t < THIT + .15: return _pose(M0, M1, (t - T1) / (THIT + .15 - T1))
    if t < 11.7: return _pose(M1, H0, _ss((t - THIT - .15) / (11.7 - THIT - .15)))
    return dict(H0)                                          # locked off from 11.7 s: everything is at rest, the last push-in is done on one big still
def project(p, t, shot):
    """world point -> pixel in the 1080x1920 frame."""
    c = camera(t, shot); f = np.array(c['aim'], float) - np.array(c['pos'], float); f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, f); q = np.array(p, float) - np.array(c['pos'], float); z = q @ f; k = 960 / math.tan(math.radians(c['vfov']) / 2)
    return 540 + k * (q @ r) / z, 960 - k * (q @ u) / z

if __name__ == '__main__':
    import time; from PIL import Image, ImageDraw
    print('contact deg', np.round(np.degrees(CON), 1)); print('tau', np.round(TAU, 2)); print('last progress', {t: round(last_u(t), 3) for t in (5.6, 5.9, 6.2, 6.6, 7.0, 7.6, 8.5, 9.5, 9.8, 9.9)})
    print('rest deg', np.round(np.degrees(angles(12)), 1)); print('extent x', PIV[:, 0].min().round(1), PIV[:, 0].max().round(1), 'y', PIV[:, 1].min().round(1), PIV[:, 1].max().round(1))
    worst = min(clear(k, angles(t)[k], angles(t)[k + 1]) for t in (2., 4., 6., 7.6, 9.8, 10.1, 12.) for k in range(N)); print('worst overlap cm', round(worst, 3))
    ov = [(i, j) for i in range(N) for j in range(i + 2, N + 1) if np.hypot(*(PIV[i] - PIV[j])) < 6.5]; print('non-neighbours closer than 6.5 cm', ov)
    im = Image.new('RGB', (600, 900), (20, 20, 20)); d = ImageDraw.Draw(im); S = 9
    for k in range(N + 1):
        t = thick(k); b = 1.4 if k == N else (PACK if KIND[k] == 'P' else VAPE)['b']; c, s = math.cos(PSI[k]), math.sin(PSI[k])
        q = [(PIV[k][0] + x * c - y * s, PIV[k][1] + x * s + y * c) for x, y in ((0, b / 2), (0, -b / 2), (-t, -b / 2), (-t, b / 2))]
        d.polygon([(300 + x * S, 820 - y * S) for x, y in q], fill=(255, 130, 40) if k == N else (200, 200, 190) if KIND[k] == 'P' else (220, 60, 160))
    im.save(f'{HERE}/top.png')
