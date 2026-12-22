"""Coins spiralling down a vortex funnel (cm, s); filttr drops in and plugs the hole."""
import math, numpy as np
FPS = 30; T1, T2, T3, TX, TEND, HIT, HOLD = 7.6, 15.4, 12.2, 25.4, 28.4, 9.9, 12.0
A_, R0, RIM, CR, CT = 14., 1.62, 23., 1.17, .28; PS = 2.1; PR, PH = .70 * PS, 13.2 * PS; ZH = -A_ / R0; PBOT = ZH - 3.2
def ss(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def s5(x): x = min(1., max(0., x)); return x ** 3 * (x * (6 * x - 15) + 10)
def z_(r): return -A_ / r
# one coin's life: radius against time-to-hole, angle from the orbital speed at that radius
DT = 1 / 480; LIFE = 8.2; _tau = np.arange(0, LIFE, DT)                                  # tau = seconds before it goes in
_r = R0 + .02 + 18.2 * (_tau / LIFE) ** .80
_w = 118. / (_r ** 1.5 + 5.5); _ph = np.concatenate([[0], np.cumsum((_w[1:] + _w[:-1]) / 2 * DT)])     # angle still to turn
_ds = np.hypot(_w * _r, np.gradient(_r, DT) * np.sqrt(1 + (A_ / _r ** 2) ** 2)); _s = np.concatenate([[0], np.cumsum((_ds[1:] + _ds[:-1]) / 2 * DT)])
rng = np.random.default_rng(5)
_iv = .50 * (.235 / .50) ** (np.linspace(0, 1, 30)); _d = .55 + np.cumsum(np.r_[0, _iv]); DROPS = [float(x) for x in _d if x < 9.62]; DROPS[-1] = min(DROPS[-1], 9.62)
STAY = [10.75, 11.25, 11.75]                                                              # these three never make it: filttr is in the way
COINS = DROPS + STAY; N = len(COINS); A0 = rng.uniform(0, 2 * math.pi, N); RSTOP = 3.42
STOPA = [math.radians(a) for a in (-128., -38., 78.)]
def _stay(j, t):
    """slows down as it reaches filttr and comes to rest leaning on it"""
    tau = COINS[len(DROPS) + j] - t; k = np.interp(RSTOP, _r, _tau); te = COINS[len(DROPS) + j] - k; d = 1.1                  # te: would arrive at the stop radius
    if t < te - d / 2: ta = tau
    else: u = min(1., (t - (te - d / 2)) / d); ta = k + d / 2 - d * (u - u * u / 2)            # constant deceleration, continuous speed
    off = STOPA[j] + np.interp(k, _tau, _ph); return float(ta), off
def coin(i, t):
    """-> position, unit axis, direction of travel, roll angle, radius  (None when not on screen)"""
    if i >= len(DROPS): tau, a0 = _stay(i - len(DROPS), t)
    else: tau, a0 = COINS[i] - t, A0[i]
    if tau >= LIFE - DT: return None
    ro = math.pi + float(np.interp(np.interp(RSTOP, _r, _tau), _tau, _s)) / CR if i >= len(DROPS) else i * 2.4      # the resting coins end the right way up
    if tau < 0:
        k = -tau; a = a0 + _w[0] * k; z = z_(R0) - 34. * k - 420 * k * k; r = R0
        if k > .30: return None
        return np.array([(r - CR) * math.cos(a), (r - CR) * math.sin(a), z]), np.array([.12 * math.cos(3 * a), .12 * math.sin(3 * a), 1.]), np.array([-math.sin(a), math.cos(a), 0]), _w[0] * k * 2, r
    r = float(np.interp(tau, _tau, _r)); a = a0 - float(np.interp(tau, _tau, _ph)); s = float(np.interp(tau, _tau, _s)); sl = A_ / r ** 2; q = 1 / math.sqrt(1 + sl * sl); er = np.array([math.cos(a), math.sin(a), 0.])
    n = np.array([-sl * q * er[0], -sl * q * er[1], q]); T = np.array([-math.sin(a), math.cos(a), 0.]); ax = np.cross(n, T); return np.array([r * er[0], r * er[1], z_(r)]) + n * (CR + .01), ax, T, -s / CR + ro, r
def pen(t):
    """height of its base: falls from above, hits at HIT, tiny bounce"""
    k = t - HIT
    if k < 0: return PBOT - 260 * k + 300 * k * k * 0 if k > -.5 else None
    return PBOT + .55 * math.exp(-k * 11) * abs(math.sin(k * 26))
def money(t): return max(6, int(round(2190 * min(1., (max(0., t) / 7.1) ** 1.9))))
def warm(t): return ss((t - 10.05) / .8)
def lerp(a, b, u): return {k: tuple(np.array(a[k]) + (np.array(b[k]) - np.array(a[k])) * u) if isinstance(a[k], tuple) else a[k] + (b[k] - a[k]) * u for k in a}
C0 = dict(pos=(-8., -50., 41.), aim=(0, 0, -1.2), vfov=39., focus=(0, -3, -4), fstop=2.2); C1 = dict(pos=(3., -34., 33.), aim=(0, 0, -3.4), vfov=33., focus=(0, -2, -5), fstop=2.2)
M0 = dict(pos=(-4., -21., 23.), aim=(0, -.9, -7.6), vfov=29., focus=(0, 0, -7), fstop=2.8); M1 = dict(pos=(-1., -19., 22.), aim=(0, -.9, -7.6), vfov=26., focus=(0, 0, -7), fstop=2.8)
H0 = dict(pos=(5., -66., 25.), aim=(0, 0, -.4), vfov=31.5, focus=(0, -1.5, 5), fstop=3.2)
def camera(t, shot):
    if shot == 1: return lerp(C0, C1, .3 * min(1, t / T1) + .7 * ss(t / T1))
    if t < HIT: return lerp(M0, M1, min(1, (t - T1) / 2.3))
    return lerp(M1, H0, s5((t - HIT - .02) / (HOLD - HIT - .1)))
def project(p, t, shot):
    c = camera(t, shot); q = np.array(c['pos'], float); f = np.array(c['aim'], float) - q; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, f); d = np.asarray(p, float) - q; z = d @ f; k = 960 / math.tan(math.radians(c['vfov']) / 2) / z; return 540 + d @ r * k, 960 - d @ u * k, k
if __name__ == '__main__':
    print(N, 'coins, drops', np.round(DROPS, 2)); w = (9e9,)
    for t in np.arange(0, 12.2, 1 / 30):                                                  # coin/coin + coin/filttr clearance, discs sampled as rim points
        q = [(i, c) for i in range(N) if (c := coin(i, t)) is not None]; P = []
        for i, (p, ax, T, _, r) in q: ax = ax / np.linalg.norm(ax); v = np.cross(ax, T); v /= np.linalg.norm(v); g = np.linspace(0, 2 * math.pi, 20, endpoint=False); P.append(np.concatenate([p + f * CR * (np.cos(g)[:, None] * T + np.sin(g)[:, None] * v) for f in (1, .5)]))
        for a in range(len(q)):
            pa, axa = q[a][1][0], q[a][1][1] / np.linalg.norm(q[a][1][1])
            for b in range(len(q)):
                if a != b and np.linalg.norm(q[b][1][0] - pa) < 2 * CR + .3:
                    d = P[b] - pa; h = np.abs(d @ axa); rad = np.linalg.norm(d - (d @ axa)[:, None] * axa, axis=1); inside = np.maximum(h - CT, rad - CR).min()
                    if inside < w[0]: w = (inside, round(t, 2), q[a][0], q[b][0])
        if t > HIT:
            for (i, c), pp in zip(q, P):
                if i >= len(DROPS): e = np.hypot(pp[:, 0], pp[:, 1]).min() - PR; 
                if i >= len(DROPS) and t > 12.1: print('rest coin', i, 'r', round(c[4], 2), 'gap to filttr', round(e, 2))
    print('worst coin/coin clearance', w)
