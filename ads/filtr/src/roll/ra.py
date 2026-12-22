"""Overlap checks: vape/filttr gap, vape vs table corner and floor of table, vape vs junk and bin wall."""
import numpy as np, rsim as S
def rot(q, p): w, v = q[0], q[1:]; return p + 2 * np.cross(v, np.cross(v, p) + w * p)
def rotinv(q, p): return rot(np.r_[q[0], -q[1:]], p)
a = np.linspace(0, 2 * np.pi, 40, endpoint=False); Z = np.linspace(-S.VL / 2, S.VL / 2, 41)
pts = np.array([(S.VR * np.cos(u), S.VR * np.sin(u), z) for u in a for z in Z]); K = np.load('kinds.npy'); half = {'P': (1.1, 2.75, 4.35), 'V': (1.05, 2., 4.5)}
g = []; tb = []; jk = []; wl = []
for t in np.arange(S.HIT - .8, S.HOLD, 1 / 60):
    p, q = S.vape(t); f = S.pen(t)[0]; W = p + rot(q, pts)
    ax = np.array([p + rot(q, np.array([0, 0, z])) for z in Z]); d = np.hypot(ax[:, 0] - f[0], ax[:, 2] - f[2])[np.abs(ax[:, 1]) < S.PH / 2]; g.append((d.min() - S.VR - S.PR if len(d) else 9, t))
    tb.append((max(0, np.minimum(np.minimum(-W[:, 0], -W[:, 2]), W[:, 2] + 1.6).max()), t))
    for j, k in zip(S.junk(t), K): L = rotinv(j[3:], W - j[:3]); jk.append((np.minimum.reduce([half[k][i] - np.abs(L[:, i]) for i in range(3)]).max(), t))
    m = W[:, 2] < S.BZ; wl.append(((np.hypot(W[m, 0] - S.BX, W[m, 1]) - (S.BR - .1 - 1.1 * (S.BZ - W[m, 2]) / S.BH)).max() if m.any() else -9, t))
r = lambda x: tuple(np.round(x, 3))
print('min vape-filttr gap', r(min(g)), '| deepest into table', r(max(tb)), '| into old vapes', r(max(jk)), '| into bin wall', r(max(wl)))
print('filttr x', [round(S.pen_x(S.HIT + k), 2) for k in (0, .1, .2, .3, .5, .8, 1.5)], 'max', round(max(S.pen_x(t) for t in np.arange(9, 13, .01)), 2))
v = S.FALL[:, -1, :3]; acc = np.linalg.norm(np.diff(v, 2, axis=0) * 900 + [0, 0, 200], axis=1); print('knocks', [(i + 1, int(acc[i])) for i in range(1, len(acc) - 1) if acc[i] > 250 and acc[i] >= max(acc[i - 1], acc[i + 1])])
