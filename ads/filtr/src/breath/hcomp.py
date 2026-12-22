"""Hold-your-breath reel, all drawn here. usage: hcomp.py DIR OUT.png at T.. | hcomp.py DIR OUT.mp4 seg I N"""
import os, sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
HERE0 = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[:]
for p in ('/../ref6', '/..', '/../dom', '/../dominoes'):
    if os.path.isdir(HERE0 + p): sys.path.insert(0, HERE0 + p)
import comp as K, hsim as S
from comp import T, W, H, FPS, ACC, F, FB, ease, big, small, shot3, endcard
from hsim import ss
OUT = A[2]; TH, TO, TG, TF, T3, T2, TX, TEND, SH, CX, CY = S.TH, S.TO, S.TG, S.TF, S.T3, S.T2, S.TX, S.TEND, S.SH, S.CX, S.CY; Y1, Y2 = 158, 268
T.SCREENS[-1] = (8.0, [('No nicotine.', 78, None), ('Nothing to get hooked on.', 58, T.OR)], 'two')
def explain(t, i):
    if t - T2 < 8: return shot3(t - SH, i)
    T.SCREENS[-1] = (8.0, T.SCREENS[-1][1], 'plain'); return shot3(t - SH, i)
N = 90000; R = np.random.default_rng(12); k_ = np.arange(N) + .5; z_ = 1 - 2 * k_ / N; a_ = np.pi * (1 + 5 ** .5) * k_; B = np.stack([np.sqrt(1 - z_ * z_) * np.cos(a_), z_, np.sqrt(1 - z_ * z_) * np.sin(a_)], 1).astype(np.float32)
dep = R.random(N).astype(np.float32); shell = np.where(R.random(N) < .72, 1 + .02 * R.standard_normal(N), R.random(N) ** .4).astype(np.float32); lum = (R.random(N) ** 3 * 1.6 + .25).astype(np.float32); wob = R.uniform(0, 6.28, (N, 3)).astype(np.float32)
far = np.stack([R.normal(0, 1, N), R.normal(0, 1, N)], 1); far = (far / np.linalg.norm(far, axis=1, keepdims=True) * R.uniform(420, 1300, (N, 1))).astype(np.float32)
PH = 1290; PEN = T.Cf.pen('pen_energy.png', PH); PY = 1115; _q = np.asarray(PEN).astype(np.float32) / 255; ys, xs = np.nonzero(_q[..., 3] > .5); pk = R.integers(0, len(ys), N); TGT = np.stack([xs[pk] + CX - PEN.width / 2 + R.random(N), ys[pk] + PY - PH / 2 + R.random(N)], 1).astype(np.float32); TC = _q[ys[pk], xs[pk], :3] ** 1.6
v0 = R.uniform(.25, 1., (N, 1)) ** 1.; vel = (B[:, :2] * np.array([1., .8]) + R.normal(0, .22, (N, 2)) + np.array([0, -.35])) * 500 * v0
COOL, HOTC = np.array((.16, .55, 1.), np.float32), np.array((1., .16, .06), np.float32)
def flow(p, t):                                                                       # smooth swirling air
    x, y = p[:, 0] / 210, p[:, 1] / 210; return np.stack([np.sin(y * 1.3 + t * .9) + .5 * np.sin(y * 2.7 - x * 1.1 + t * 1.7), np.cos(x * 1.2 - t * .8) + .5 * np.sin(x * 2.3 + y * .9 + t * 1.3)], 1)
from scipy.ndimage import map_coordinates
TAB = [np.asarray(R.uniform(-1, 1, (24, 24, 24)), np.float32) for _ in range(3)]; TAB = [np.pad(q, 2, mode='wrap') for q in TAB]
def nz(p, f, k, d=0.): return map_coordinates(TAB[k], (((p * f + 7.7 * k + np.array([0, d, d * .6])) % 24) + 2).T, order=1, mode='nearest')
def veins(t):                                                                         # bright filaments crawling over the breath
    w = B + .22 * np.stack([nz(B, 2.2, 0, .25 * t), nz(B, 2.2, 1, .2 * t), nz(B, 2.2, 2, .22 * t)], 1); a = 1 - np.abs(nz(w, 3.1, 0, .12 * t)) * 2.6; b = 1 - np.abs(nz(w, 6.4, 1, .2 * t)) * 2.6
    return np.clip(a, 0, 1) ** 3 * 2.6 + np.clip(b, 0, 1) ** 3 * 1.1 + .12
def particles(t):
    s = S.strain(t); r = S.radius(min(t, TO)); th = .35 * t + .9 * max(0, t - 9) ** 2 * .06; c, s_ = math.cos(th), math.sin(th)
    X = B[:, 0] * c + B[:, 2] * s_; Z = -B[:, 0] * s_ + B[:, 2] * c; Y = B[:, 1]; tl = .35; Y, Z = Y * math.cos(tl) - Z * math.sin(tl), Y * math.sin(tl) + Z * math.cos(tl)
    rip = 1 + (.05 + .07 * s) * nz(B, 1.5, 2, .5 * t) + (.03 + .05 * s) * nz(B, 3.4, 1, .9 * t) + .02 * s * np.sin(t * 43 + wob[:, 0]); q = np.stack([X, Y], 1) * (shell * rip * r)[:, None]
    vn = veins(min(t, TO)); e = (.30 + 1.1 * (1 - np.abs(Z)) ** 2.5 + .45 * (Z > 0)) * lum * vn * 1.25; col = COOL * (1 - s) + HOTC * s; C = np.broadcast_to(col, (N, 3)) * e[:, None]
    if t < TH + .2:                                                                   # the breath being pulled in
        u = ss((t + 1.75 - dep * 3.2) / 1.5)[:, None]; an = (1 - u) * 1.7; f_ = np.stack([far[:, 0] * np.cos(an[:, 0]) - far[:, 1] * np.sin(an[:, 0]), far[:, 0] * np.sin(an[:, 0]) + far[:, 1] * np.cos(an[:, 0])], 1); q = f_ * (1 - u) + q * u; C = C * (1 - u * (1 - 1)) + COOL * (lum * .55)[:, None] * (1 - u)
    p = q + (CX, CY)
    if t > TO:                                                                        # out, then into filttr
        k = t - TO; g = (1 - math.exp(-k * 2.2)) / 2.2 * 2.0; o = p + vel * g + flow(p, t) * 150 * min(k, 1.7) + flow(p * 2.7, t * 1.3) * 34 * min(k, 1.7); u = ss((t - TG - dep * .75) / 1.05)[:, None]; w = ss((k - .0) / .7)
        m = (o - (CX, CY)); an = 1.3 * u * (1 - u) * 2; p = o * (1 - u) + TGT * u + np.stack([-m[:, 1], m[:, 0]], 1) * an * .35
        cw = np.array((1., .50, .16), np.float32); e2 = (lum * (.5 + vn))[:, None] * 1.5; C = (C * (1 - w) + cw * e2 * w) * (1 - u) + TC * .85 * u
    return p.astype(np.float32), C.astype(np.float32)
def splat(p, C, g=1.):
    x, y = p[:, 0], p[:, 1]; ok = (x > 1) & (x < W - 2) & (y > 1) & (y < H - 2); x, y, C = x[ok], y[ok], C[ok] * g; x0, y0 = x.astype(np.int32), y.astype(np.int32); fx, fy = x - x0, y - y0; o = np.zeros((H, W, 3), np.float32)
    for dx, dy, w_ in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
        idx = (y0 + dy) * W + x0 + dx
        for c in range(3): o[..., c] += np.bincount(idx, C[:, c] * w_, H * W).reshape(H, W)
    return o
YY, XX = K.YY, (np.mgrid[0:H, 0:W][1]).astype(np.float32); RR = np.hypot(XX - CX, YY - CY); AN = (np.arctan2(XX - CX, CY - YY) / (2 * np.pi)) % 1.; GN = [R.normal(0, .010, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
VG = 1 - .35 * np.clip((np.hypot((XX - 540) / 900, (YY - 960) / 1300) - .45) / .8, 0, 1) ** 2; PLATE = np.exp(-(((XX - CX) / 330) ** 2 + ((YY - PY - 150) / 720) ** 2))[..., None] * np.array((1., .42, .10), np.float32)
def scene(t):
    if t < TF + .6:
        o = np.zeros((H, W, 3), np.float32); sub = 3
        for j in range(sub): o += splat(*particles(t + (j - 1) / (FPS * 2 * sub)), g=1.15 / sub)
        o = cv2.GaussianBlur(o, (0, 0), .8) * 1.25; q = cv2.resize(o, (W // 4, H // 4), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(q, (0, 0), 4) * .55 + cv2.GaussianBlur(q, (0, 0), 16) * .75 + cv2.GaussianBlur(q, (0, 0), 55) * .8; o = o + cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR); a = 1 - np.exp(-o * 1.25)
    else: a = np.zeros((H, W, 3), np.float32)
    if t < TO + .5:                                                                   # the ring
        s = S.strain(t); r0 = 452; f = S.ring(t); vis = float(ss((t + .3) / .3)) * (1 - float(ss((t - TO) / .35))); r1 = r0 + 260 * max(0, t - TO); ln = np.clip(9 - np.abs(RR - r1), 0, 2) / 2; col = np.array((1., 1. - .55 * s, 1. - .72 * s), np.float32); on = np.clip((f - AN) * 2 * np.pi * r0 / 2 + .5, 0, 1) if f < 1 else 1.
        hx, hy = CX + r0 * math.sin(2 * math.pi * f), CY - r0 * math.cos(2 * math.pi * f); hd = np.hypot(XX - hx, YY - hy); gl = np.exp(-(hd / 34) ** 2) * .8 + np.clip(17 - hd, 0, 2) / 2 if TH <= t < TO else np.zeros((H, W), np.float32)
        a = a * (1 - (ln * vis)[..., None] * .5) + (ln * vis * (.13 + .87 * on))[..., None] * col + (gl * vis)[..., None] * col if TH <= t else a + (ln * vis * .13)[..., None]
    if t >= TO: a = a + (np.exp(-RR / 420) * .55 * math.exp(-(t - TO) / .10))[..., None]
    m = float(ss((t - TF) / .55))
    if t > TG: a = a + PLATE * .42 * float(ss((t - TG - .5) / 1.6)) * (1 - .0 * m)
    return a, m
def shot(t, i):
    a, m = scene(t); a = a * VG[..., None] + .012; a = a + cv2.resize(GN[i % 6], (W, H))[..., None]; im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA')
    if m > 0: p = PEN if m >= 1 else Image.merge('RGBA', (*PEN.split()[:3], PEN.split()[3].point(lambda v: int(v * m)))); im.alpha_composite(p, (CX - PEN.width // 2, PY - PH // 2))
    def cap(parts, t0, t1, size=112, y=215):
        if not t0 <= t < t1: return
        al = 1 - ease((t - t1 + .2) / .2); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); big(lay, parts, y, t0, t, size)
        if al < 1: lay.putalpha(lay.split()[3].point(lambda v: int(v * al)))
        im.alpha_composite(lay)
    RD = (255, 78, 56); BL = (110, 190, 255)
    if t < TH: cap([('Breathe ', None), ('in.', BL)], -1., TH, 140); small(im, 'Hold it until the circle closes.', 330, -1., t, .09, 54)
    elif t < TO:
        if t < 6.4: cap([('Hold ', None), ('it.', BL)], TH, 6.4, 140)
        cap([('Easy ', None), ('so far.', BL)], 6.5, 8.4, 122); cap([("Don't ", None), ('cheat.', RD)], 8.5, 10.4, 122); cap([('Nearly ', None), ('there.', RD)], 10.5, TO, 122)
    elif t < TG + .9: cap([('Breathe ', None), ('out.', ACC)], TO, TG + .9, 124)
    elif t >= T3:
        small(im, 'Stay for 10 seconds', Y1, T3, t, .12)
        if t >= T3 + .55: big(im, [('and let me ', None), ('explain.', ACC)], Y2, T3 + .55, t)
    elif t >= TF:
        small(im, 'You just did the whole ritual.', Y1, TF, t, .08, 56)
        if t >= TF + .8: big(im, [('Without ', None), ('nicotine.', ACC)], Y2, TF + .8, t, 98)
    return im
def frame(i):
    t = i / FPS + 1e-9; return (shot(t, i) if t < T2 else explain(t, i) if t < TX else endcard(t - SH)).convert('RGB')
if __name__ == '__main__':
    if A[3] == 'at':
        ims = [frame(round(float(x) * FPS)) for x in A[4:]]; w = 320; c = Image.new('RGB', (w * len(ims), 569)); [c.paste(m.resize((w, 569), Image.LANCZOS), (k * w, 0)) for k, m in enumerate(ims)]; c.save(OUT)
    else:
        n, tot = int(A[4]), int(A[5]); M = round(TEND * FPS); a, b = M * n // tot, M * (n + 1) // tot
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '23', '-threads', '2', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', OUT], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(np.asarray(frame(i)).tobytes())
        p.stdin.close(); p.wait(); print('done', OUT, a, b)
