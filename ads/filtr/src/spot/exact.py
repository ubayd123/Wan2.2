import sys, numpy as np
P = np.load(sys.argv[1]); PR, PHL, CR, CH = .70 * .74, 13.2 * .74 / 2, .4, 4.2
def R(q): w, x, y, z = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])
def cyl(r, h): w = np.linspace(0, 2 * np.pi, 36, endpoint=False); return np.concatenate([np.stack([f * r * np.cos(w), f * r * np.sin(w), np.full(36, z)], 1) for f, zs in ((1, np.linspace(-h, h, 140)), (.66, (-h, h)), (.33, (-h, h))) for z in zs])
cc, cp = cyl(CR, CH), cyl(PR, PHL)
def dep(p, r, h): return np.minimum(r - np.hypot(p[:, 0], p[:, 1]), h - np.abs(p[:, 2])).max()
w = {}
for f in range(0, 24):
    X = P[f]; Rp = R(X[-1, 3:]); near = np.where(np.linalg.norm(X[:-1, :3] - X[-1, :3], axis=1) < 9.5)[0]
    for i in near:
        Ri = R(X[i, 3:]); d = max(dep((cc @ Ri.T + X[i, :3] - X[-1, :3]) @ Rp, PR, PHL), dep((cp @ Rp.T + X[-1, :3] - X[i, :3]) @ Ri, CR, CH))
        if d > w.get(i, (.04,))[0]: w[i] = (round(float(d), 3), f)
print(sys.argv[1], 'cigs entering filttr by >0.04 cm:', w or 'none')
