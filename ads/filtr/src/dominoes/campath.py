import math, numpy as np, domsim as D, time
TS = np.arange(0, 7.6, .1); rng = np.random.default_rng(5)
head = [max(k for k in range(D.N) if D.TAU[k] <= t) for t in TS]
def ends(k, th): R = D.rot(D.PSI[k], th); b = (D.PACK if D.KIND[k] == 'P' else D.VAPE)['b'] / 2; return [np.array([x, y, z]) @ R.T + np.r_[D.PIV[k], 0] for x in (0, -2.2) for y in (-b, b) for z in (0, 8.7)]
PT = []
for t, k in zip(TS, head):
    th = D.angles(t); wave = sum([ends(j, th[j]) for j in range(max(0, k - 1), min(D.N, k + 2))], []); far = [q for j in range(0, 8, 2) for q in ends(j, th[j])]; PT.append((np.array(wave), np.array(far), np.array([[0, 0, 0], [0, 0, 13.2], [.7, 0, 13.2]])))
def proj(P, c):
    f = c['aim'] - c['pos']; f = f / np.linalg.norm(f); r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, f); q = P - c['pos']; z = q @ f; k = 960 / math.tan(math.radians(c['vfov']) / 2); return 540 + k * (q @ r) / z, 960 - k * (q @ u) / z
A = lambda c: {k: np.array(v, float) if isinstance(v, tuple) else v for k, v in c.items()}
C0, C1 = A(D.C0), A(D.C1); mix = lambda a, b, u: {k: a[k] + (b[k] - a[k]) * u for k in a}
S1 = lambda t: D._ss(t / 5.6); S2 = lambda t: D._ss((t - 3.95) / 3.0) * .95 + .05 * D._ss((t - 5.6) / 3.0)
def pose(ca, t): return {k: C0[k] + (ca[k] - C0[k]) * S1(t) + (C1[k] - ca[k]) * S2(t) for k in ('pos', 'aim', 'vfov')}
def cost(v, full=False):
    ca = dict(pos=v[0:3], aim=v[3:6], vfov=v[6]); J = 0; rows = []; path = []; hs = []
    for t, (w, f, n) in zip(TS, PT):
        c = pose(ca, t); x, y = proj(w, c); fx, fy = proj(f, c); nx, ny = proj(n, c); path.append(np.r_[c['pos'], c['aim'] * .6]); hs.append(ny.max() - ny.min())
        J += max(0, 50 - x.min()) ** 2 * (.03 if t < 5.3 else .0) + max(0, x.max() - 1030) ** 2 * .03 + max(0, nx.max() - 905) ** 2 * .05 + max(0, 160 - ny.min()) ** 2 * .02 + max(0, ny.max() - 1490) ** 2 * .02 + (max(0, 350 - fy.min()) ** 2 * .03 if .8 < t < 4.9 else 0) + (max(0, fy.min() - 405) ** 2 * .03 + max(0, 1395 - ny.max()) ** 2 * .03 if t < 4.5 else max(0, fy.min() - 480) ** 2 * .01)
        rows.append((t, x.min(), x.max(), fy.min(), nx[0], ny.max(), hs[-1]))
    g = np.diff(np.log(hs)); J += (np.minimum(g - .002, 0) ** 2).sum() * 4e6 + (np.maximum(g - .055, 0) ** 2).sum() * 2e5; a = np.diff(np.array(path), 2, axis=0); J += (a ** 2).sum() * 40
    return (J, rows) if full else J
best = np.array([-6., -37, 45, -9.5, 20, 1.5, 49.]); bj = cost(best); t0 = time.time(); sg = np.array([3, 4, 4, 3, 5, 3, 3.]); it = 0
while time.time() - t0 < 25:
    c = best + rng.standard_normal(7) * sg * rng.choice([1, .3, .1]); c[6] = np.clip(c[6], 40, 58); c[2] = np.clip(c[2], 36, 56); j = cost(c); it += 1
    if j < bj: best, bj = c, j
print('iterations', it, 'cost', round(bj, 1), 'CA', np.round(best, 2).tolist()); print('   t  wave x min..max | far top | inhaler x, base y, tall')
for r in cost(best, True)[1][::4]: print('%4.1f  %5.0f %5.0f       | %5.0f   | %5.0f %5.0f %5.0f' % r)
