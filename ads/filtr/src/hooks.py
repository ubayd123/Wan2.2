import sys, math, subprocess, numpy as np, cv2
from scipy.io import wavfile
from PIL import Image, ImageDraw
W, H, FPS = 1080, 1920, 30
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def splat(buf, x, y, c, w):
    xi = np.round(x).astype(np.int64); yi = np.round(y).astype(np.int64); m = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H)
    idx = yi[m] * W + xi[m]; ww = w[m] if np.ndim(w) else np.full(m.sum(), w, np.float32)
    for ch in range(3):
        cc = c[m, ch] if np.ndim(c) == 2 else c[ch]
        buf[..., ch] += np.bincount(idx, weights=ww * cc, minlength=W * H).reshape(H, W)
def bloom(b, k1=.35, k2=.7):
    sm = cv2.resize(b, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    return b + k1 * cv2.GaussianBlur(b, (0, 0), 4) + k2 * cv2.resize(cv2.GaussianBlur(sm, (0, 0), 14), (W, H))
def tone(b, k=1.):
    return (np.clip(1 - np.exp(-np.maximum(b, 0) * k), 0, 1) ** (1 / 1.1) * 255).astype(np.uint8)
class Out:
    def __init__(s, path):
        s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    def put(s, img): s.p.stdin.write(np.ascontiguousarray(img).tobytes())
    def close(s): s.p.stdin.close(); s.p.wait()
SR = 48000; RNG = np.random.default_rng(1)
def noise(n): return RNG.standard_normal(n).astype(np.float32)
def lp(x, fc):
    a = math.exp(-2 * math.pi * fc / SR); y = np.zeros_like(x); s = 0.
    from scipy.signal import lfilter; return lfilter([1 - a], [1, -a], x).astype(np.float32)
def bp(x, lo, hi): return lp(x, hi) - lp(x, lo)
def env(n, pts):
    t = np.arange(n) / SR; xs, ys = zip(*pts); return np.interp(t, xs, ys).astype(np.float32)
def wav(path, x):
    x = x / (np.abs(x).max() + 1e-9) * .9; wavfile.write(path, SR, np.stack([x, x], 1).astype(np.float32))
def verb(x, t=1.2):
    from scipy.signal import fftconvolve
    n = int(t * SR); ir = noise(n) * np.exp(-np.arange(n) / SR * 5 / t); ir = lp(ir, 5000); return x + .35 * fftconvolve(x, ir)[:len(x)] / np.abs(ir).sum() * 40

# --------------------------------------------------------------------- 1 GALAXY
def galaxy(path, T=2.8):
    rng = np.random.default_rng(3); N = 420000
    nb = 60000; r = np.concatenate([np.abs(rng.normal(0, .09, nb)), rng.uniform(0, 1, N - nb) ** .75 * 1.25]); arm = rng.integers(0, 2, N); rnd = rng.random(N) < .22; rnd[:nb] = True
    off = rng.normal(0, 1, N) * (.16 + .12 * r)
    th0 = np.where(rnd, rng.uniform(0, 2 * np.pi, N), arm * np.pi + np.log(r + .03) * 2.6 + off)
    z = rng.normal(0, 1, N) * np.where(np.arange(N) < nb, .06, .018); t_ = np.clip((r - .05) / .3, 0, 1)[:, None]
    col = (1 - t_) * np.array([1., .78, .5]) + t_ * np.array([.5, .68, 1.]); neb = (~rnd) & (rng.random(N) < .03) & (np.abs(off) < .12); col[neb] = [1., .3, .6]
    br = (rng.exponential(1, N) ** 2.2).astype(np.float32) * .03; br[:nb] *= .5; br[neb] *= 3.5; br *= np.where(rnd, .55, 1.)
    NC = 900; cr = rng.uniform(.15, 1.2, NC); ca = rng.integers(0, 2, NC); cth = ca * np.pi + np.log(cr + .03) * 2.6 + rng.normal(0, .1, NC); per = rng.integers(0, NC, 50000)
    r = np.concatenate([r, cr[per] + rng.normal(0, .012, 50000)]); th0 = np.concatenate([th0, cth[per] + rng.normal(0, .035, 50000)]); z = np.concatenate([z, rng.normal(0, .01, 50000)])
    cc_ = np.where((rng.random(NC) < .4)[:, None], [1., .35, .65], [.55, .75, 1.])[per]; col = np.concatenate([col, cc_]); br = np.concatenate([br, rng.exponential(1, 50000).astype(np.float32) * .07])
    ND = 90000; dr = rng.uniform(.12, 1.2, ND); da = rng.integers(0, 2, ND); dth0 = da * np.pi + np.log(dr + .03) * 2.6 - .24 + rng.normal(0, .09, ND) + .05 * np.sin(dr * 40)
    bs = rng.uniform(0, 1, (9000, 2)) * [W, H]; bb = rng.exponential(1, 9000) * .22; bc = rng.choice([[1, .9, .8], [.7, .8, 1], [1, 1, 1]], 9000)
    o = Out(path); n = int(T * FPS)
    def proj(rr, th, zz, inc, roll, S):
        X, Y = rr * np.cos(th), rr * np.sin(th); px, py = X, Y * math.cos(inc) - zz * math.sin(inc)
        return 540 + S * (px * math.cos(roll) - py * math.sin(roll)), 960 + S * (px * math.sin(roll) + py * math.cos(roll))
    for f in range(n):
        t = f / FPS; e = ease(t / T); inc = math.radians(64 - 22 * e); roll = .5 + .35 * e; S = 560 * (.85 + 1.0 * e ** 1.4)
        b = np.zeros((H, W, 3), np.float32); k = 1 + .3 * e; splat(b, 540 + (bs[:, 0] - 540) * k, 960 + (bs[:, 1] - 960) * k, bc, bb)
        sx, sy = proj(r, th0 + .45 * t / (r + .25), z, inc, roll, S); splat(b, sx, sy, col, br * (S / 476) ** 1.3)
        d2 = (XX - 540) ** 2 + (YY - 960) ** 2; b += (np.exp(-d2 / (2 * (.03 * S) ** 2)) * 1.1)[..., None] * np.array([1, .85, .6], np.float32) + (np.exp(-d2 / (2 * (.12 * S) ** 2)) * .12)[..., None] * np.array([1, .8, .6], np.float32)
        dens = np.zeros((H, W, 3), np.float32); dx, dy = proj(dr, dth0 + .45 * t / (dr + .25), np.zeros(ND), inc, roll, S); splat(dens, dx, dy, np.array([1., 1., 1.]), np.full(ND, 1., np.float32))
        dens = cv2.GaussianBlur(dens[..., 0], (0, 0), 3 + 2 * e); b *= np.exp(-dens * .45)[..., None] ** np.array([1.2, 1., .8], np.float32)
        b *= min(1, t / .2); o.put(tone(bloom(b, .3, .55), 1.9))
    o.close(); n = int(T * SR); t = np.arange(n) / SR
    pad = sum(np.sin(2 * np.pi * f0 * t * (1 + .002 * np.sin(2 * np.pi * .3 * t + k))) for k, f0 in enumerate([110, 165, 220, 330, 440, 660])) * env(n, [(0, 0), (.6, .5), (T, 1)]) * .08
    sh = bp(noise(n), 3000, 9000) * env(n, [(0, 0), (T - .3, .6), (T, 0)]) * .5; sub = np.sin(2 * np.pi * 40 * t) * env(n, [(0, 0), (T * .7, .7), (T, .2)])
    wav(path + '.wav', verb(pad + sh + sub, 2.))

# --------------------------------------------------------------------- 2 ROCK OFF A CLIFF
def rock(path, T=3.3):
    WH_ = 3600; SEA = 3150; g = 2400.; rng = np.random.default_rng(5)
    yy = np.arange(WH_, dtype=np.float32)[:, None]; tt = np.clip(yy / SEA, 0, 1)
    sky = (1 - tt ** 3) * np.array([.01, .012, .04]) + tt ** 3 * np.array([.9, .38, .12]); sky = sky[:, None, :] * np.ones((1, W, 1))
    xx = np.arange(W, dtype=np.float32)[None, :]; sun = np.exp(-(((xx - 790) ** 2 + (yy - (SEA - 40)) ** 2) / (2 * 90 ** 2)))[..., None] * np.array([1.4, 1.0, .6]) + np.exp(-(((xx - 790) ** 2 + (yy - SEA) ** 2) / (2 * 420 ** 2)))[..., None] * np.array([.5, .25, .1])
    world = (sky + sun).astype(np.float32); wt = np.clip((yy - SEA) / 450, 0, 1)[..., None]
    water = (1 - wt) * np.array([.35, .2, .15]) + wt * np.array([.02, .04, .09]); world[SEA:] = water[SEA:] * np.ones((1, W, 1))
    wi = Image.new('L', (W, WH_), 0); dd = ImageDraw.Draw(wi); cl = [(0, 640)]
    for k, y in enumerate(range(640, SEA + 60, 30)): cl.append((420 + 45 * math.sin(k * .37) + 25 * math.sin(k * 1.3) + 9 * math.sin(k * 3.7) - (y - 640) * .03, y))
    dd.polygon(cl + [(0, SEA + 60)], fill=255); cm = np.asarray(wi).astype(np.float32)[..., None] / 255
    rim = cv2.GaussianBlur(cm[..., 0], (0, 0), 6)[..., None]; edge = np.clip(rim - cm * 1.0 + .0, 0, 1) * np.array([1., .5, .2]) * 1.4
    world = world * (1 - cm) + cm * np.array([.012, .01, .012]) + edge.astype(np.float32)
    pts = [(math.cos(a) * (105 + rng.uniform(-20, 14)), math.sin(a) * (95 + rng.uniform(-18, 14))) for a in np.linspace(0, 2 * np.pi, 16)[:-1]]
    x0, y0 = 425, 640 - 92; t0 = .35; vx = 150.; ti = t0 + math.sqrt(2 * (SEA - y0) / g); ix = x0 + vx * (ti - t0)
    ND = 11000; ang = np.concatenate([rng.normal(0, .25, 3800), rng.choice([-1, 1], 7200) * rng.uniform(.35, 1.05, 7200)]); spd = rng.uniform(380, 1500, ND) * np.where(np.abs(ang) > .35, .8, 1.15)
    dvx, dvy = np.sin(ang) * spd, -np.cos(ang) * spd; dx0 = ix + rng.normal(0, 20, ND); dsz = rng.exponential(1, ND) * .6 + .3
    o = Out(path); n = int(T * FPS); camy = None
    for f in range(n):
        t = f / FPS
        if t < t0: rx, ry, ra = x0 + 3 * math.sin(t * 40) * (t / t0), y0, 0.
        elif t < ti: s = t - t0; rx, ry, ra = x0 + vx * s, y0 + .5 * g * s * s, s * 3.2
        else: rx, ry, ra = ix, SEA + 400, 0.
        target = min(max(0, (ry if t < ti else SEA) - 780), WH_ - H); camy = target if camy is None else camy + (target - camy) * .35
        si = t - ti; shake = 30 * math.exp(-max(si, 0) / .12) * math.sin(t * 90) if si > 0 else 0; cy = int(round(min(max(0, camy + shake), WH_ - H)))
        b = world[cy:cy + H].copy(); sy0 = SEA - cy
        if 0 < sy0 < H:
            for k in range(70):
                ry_ = sy0 + 8 + (k ** 1.6) * .9; 
                if ry_ >= H: break
                L = (180 - k) * 1.3; ox = 790 + 60 * math.sin(k * 2.3 + t * 3); a = .5 * math.exp(-k / 40)
                cv2.line(b, (int(ox - L * (.4 + .6 * abs(math.sin(k * 1.1 + t * 2)))), int(ry_)), (int(ox + L * (.4 + .6 * abs(math.cos(k * .9 + t * 2.4)))), int(ry_)), (a, a * .6, a * .3), 2)
        if t < ti + .02:
            lay = Image.new('L', (W, H), 0); ld = ImageDraw.Draw(lay)
            vyy = 0 if t < t0 else g * (t - t0)
            for j in range(6):
                bk = j * .006; P = [(rx + px * math.cos(ra - bk * 3) - py * math.sin(ra - bk * 3), ry - vyy * bk - cy + px * math.sin(ra - bk * 3) + py * math.cos(ra - bk * 3)) for px, py in pts]
                ld.polygon(P, fill=255 if j == 0 else 60)
            m = np.asarray(lay).astype(np.float32)[..., None] / 255; lit = np.clip((XX - (rx - 60)) / 130, 0, 1)[..., None] * np.array([.9, .45, .2])
            b = b * (1 - m) + m * (np.array([.035, .03, .03]) + (lit * 1.6 + .35) * (m > .9) * np.clip(1 - np.abs(np.sqrt((XX - rx) ** 2 + (YY - (ry - cy)) ** 2) - 92) / 26, 0, 1)[..., None])
        if si > 0:
            s = si * .38; lay = np.zeros((H, W, 3), np.float32)
            x = dx0 + dvx * s; y = SEA + dvy * s + .5 * g * s * s; alive = (y < SEA + 4)
            for j in range(4): splat(lay, x[alive] - dvx[alive] * .004 * j, y[alive] - cy - (dvy[alive] + g * s) * .004 * j, np.array([1., .82, .62]), dsz[alive] * 1.1)
            if s > .1:
                hh = 1100 * math.sin(math.pi * min(1, (s - .1) / .7)); ys = np.linspace(0, hh, 400); jx = np.random.default_rng(f).normal(0, 6 + ys / 60)
                splat(lay, ix + jx, SEA - ys - cy, np.array([1., .85, .7]), np.full(400, .9, np.float32))
            for k in range(4):
                rr = (si - k * .15) * 520
                if rr > 0: cv2.ellipse(lay, (int(ix), int(SEA - cy + 4)), (int(rr), int(rr * .08) + 1), 0, 0, 360, (.8 * math.exp(-rr / 600), .55 * math.exp(-rr / 600), .4 * math.exp(-rr / 600)), 3, cv2.LINE_AA)
            fl = math.exp(-si / .06) * 3; lay += (np.exp(-((XX - ix) ** 2 + (YY - (SEA - cy)) ** 2) / (2 * 120 ** 2)) * fl)[..., None] * np.array([1, .8, .6], np.float32)
            b = b + lay
        o.put(tone(bloom(b.astype(np.float32), .25, .45), 1.25))
    o.close(); n = int(T * SR); t = np.arange(n) / SR
    wh = bp(noise(n), 300, 2500) * env(n, [(0, 0), (t0, 0), (ti - .05, 1), (ti, 0)]) ** 2 * .6
    i0 = int(ti * SR); tl = np.clip(t - ti, 0, None); hit = (t >= ti) * (np.sin(2 * np.pi * (45 + 60 * np.exp(-tl * 8)) * tl) * np.exp(-tl * 2.5) * 1.2 + lp(noise(n), 1800) * np.exp(-tl * 1.8) * 1.5 + bp(noise(n), 2000, 7000) * np.exp(-tl * 6) * .4)
    wav(path + '.wav', verb(wh + hit, 1.8))

# --------------------------------------------------------------------- 3 INK DROPS (orange + purple, the two flavours)
def ink(path, T=3.0):
    rng = np.random.default_rng(9); SURF = 330; drops = [(430, .15, np.array([1., .42, .08])), (650, .55, np.array([.55, .18, 1.]))]
    P = []; o = Out(path); n = int(T * FPS); dt = 1 / FPS
    def turb(x, y, t):
        u = np.zeros_like(x); v = np.zeros_like(x)
        for k, (a, kx, ky, w) in enumerate(((55, .008, .009, .6), (28, .016, .014, 1.1), (6, .03, .027, 1.7))):
            ph = kx * x + ky * y + w * t + k; u += a * ky * 60 * np.cos(ph); v += -a * kx * 60 * np.cos(ph)
        return u, v
    for f in range(n):
        t = f / FPS; b = np.zeros((H, W, 3), np.float32); cv2.line(b, (0, SURF), (W, SURF), (.05, .06, .08), 2)
        for di, (dx, te, col) in enumerate(drops):
            if t < te:
                yb = SURF - 600 * (1 - t / te) ** 2 if t > te - .3 else -100
                splat(b, np.array([dx]), np.array([yb]), col * 1., np.array([60.], np.float32)); continue
            s = t - te; yv = SURF + 40 + 1250 * (1 - math.exp(-s / 1.3)); vy = 1250 / 1.3 * math.exp(-s / 1.3); sep = 40 + 170 * (1 - math.exp(-s / .8)); G = 42000 * math.exp(-s / 3)
            if s < .05: [cv2.circle(b, (dx, SURF), int(20 + k * 30 + s * 1200), (col * .6 * (1 - k / 3)).tolist(), 2, cv2.LINE_AA) for k in range(3)]
            m = 5500; th = rng.uniform(0, 2 * np.pi, m); rr = np.abs(rng.normal(0, 30 + 40 * min(1, s), m)); side = rng.choice([-1, 1], m)
            px = dx + side * sep + rr * np.cos(th); py = yv + rr * np.sin(th); stem = rng.random(m) < .25
            py[stem] = rng.uniform(SURF, yv, stem.sum()); px[stem] = dx + rng.normal(0, 6 + (py[stem] - SURF) * .03, stem.sum())
            P.append([px, py, np.full(m, di), np.full(m, t)])
        if P:
            for p in P:
                di = int(p[2][0]); dx, te, col = drops[di]; s = t - te; yv = SURF + 40 + 1250 * (1 - math.exp(-s / 1.3)); vy = 1250 / 1.3 * math.exp(-s / 1.3); sep = 40 + 170 * (1 - math.exp(-s / .8)); G = 42000 * math.exp(-s / 3)
                x, y = p[0], p[1]; u, v = turb(x, y, t)
                for sg in (-1, 1):
                    cx = dx + sg * sep; rx, ry = x - cx, y - yv; r2 = rx * rx + ry * ry + 2500; k = -sg * G / (2 * np.pi) / r2
                    u += -k * ry; v += k * rx
                wgt = np.exp(-((x - dx) ** 2 / (2 * (sep + 60) ** 2) + (y - yv) ** 2 / (2 * 90 ** 2))); v += vy * wgt
                p[0] = x + u * dt + rng.normal(0, 1.6, len(x)); p[1] = np.maximum(SURF + 2, y + v * dt + rng.normal(0, 1.6, len(x)))
                age = t - p[3]; splat(b, p[0], p[1], col, (.04 * np.exp(-age / 4)).astype(np.float32))
        b = cv2.GaussianBlur(b, (0, 0), 2.6) * 2.2
        o.put(tone(bloom(b, .3, .5), 1.3))
    o.close(); n = int(T * SR); t = np.arange(n) / SR; x = np.zeros(n, np.float32)
    for dx, te, col in drops:
        tl = np.clip(t - te, 0, None); x += (t >= te) * (np.sin(2 * np.pi * np.cumsum(120 + 500 * np.exp(-tl * 18)) / SR) * np.exp(-tl * 5) * .8 + lp(noise(n), 400) * np.exp(-tl * 1.5) * .6)
    x += lp(noise(n), 200) * .3; wav(path + '.wav', verb(x, 2.5))

# --------------------------------------------------------------------- 4 BLACK HOLE
def blackhole(path, T=3.0):
    rng = np.random.default_rng(11); N = 320000; r = 2.3 + 4.7 * rng.random(N) ** 1.8
    th0 = rng.uniform(0, 2 * np.pi, N); br = (rng.exponential(1, N) * .09 * (2.3 / r) ** 1.4).astype(np.float32); z = rng.normal(0, .03, N)
    bs = rng.uniform(0, 1, (6000, 2)) * [W, H]; bb = rng.exponential(1, 6000) * .2
    o = Out(path); n = int(T * FPS); cx, cy = 540, 900
    for f in range(n):
        t = f / FPS; e = ease(t / T); Rs = 175 * (1 + .55 * e); th = th0 + 2.4 * t * (r / 2.3) ** -1.5; tilt = math.radians(13 - 5 * e)
        X, Y = r * np.cos(th), r * np.sin(th); dop = np.clip(1 + .85 * np.sin(th), .15, 2); w = (np.clip(dop - 1.15, 0, .85)[:, None] / .85) ** 1.5
        col = (1 - w) * np.array([1., .32, .06]) + w * np.array([1., .9, .75])
        b = np.zeros((H, W, 3), np.float32); dd = np.sqrt((XX - cx) ** 2 + (YY - cy) ** 2)
        splat(b, cx + (bs[:, 0] - cx) * (1 + .2 * e), cy + (bs[:, 1] - cy) * (1 + .2 * e), np.array([.8, .85, 1.]), bb)
        back = Y < 0; c = X / r
        Rt = Rs * (1.07 + (r - 2.3) * .2); xa = cx + Rt * c; ya = cy - Rt * np.sqrt(np.clip(1 - c * c, 0, 1)) * 1.0 - Rs * .05 * np.abs(z) * 0
        splat(b, xa[back], ya[back], col[back], br[back] * (.6 + .5 * dop[back]) * 3.6)
        Rb = Rs * (1.05 + (r - 2.3) * .08); xb = cx + Rb * c; yb = cy + Rb * np.sqrt(np.clip(1 - c * c, 0, 1))
        splat(b, xb[~back], yb[~back], col[~back], br[~back] * (.6 + .5 * dop[~back]) * 1.1)
        sx = cx + Rs * X; sy = cy + Rs * (Y * math.sin(tilt) + z); splat(b, sx[back], sy[back], col[back], br[back] * dop[back])
        b *= (np.clip((dd - Rs) / 6, 0, 1) ** 1.5)[..., None]
        b += (np.exp(-((dd - Rs * 1.04) / 2.2) ** 2) * .4)[..., None] * np.array([1, .75, .45], np.float32)
        fr = ~back; splat(b, sx[fr], sy[fr], col[fr], br[fr] * dop[fr])
        b *= min(1, t / .2); o.put(tone(bloom(b, .45, 1.), 2.4))
    o.close(); n = int(T * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 32 * t) * env(n, [(0, 0), (T, 1)]) + lp(noise(n), 120) * 2 * env(n, [(0, .2), (T, 1)]) + np.sin(2 * np.pi * np.cumsum(200 + 900 * (t / T) ** 2) / SR) * .08 * env(n, [(0, 0), (T - .2, 1), (T, 0)])
    wav(path + '.wav', verb(x, 2.5))

# --------------------------------------------------------------------- 5 HYPERSPACE WARP
def warp(path, T=2.6):
    rng = np.random.default_rng(13); N = 4200; P = np.stack([rng.uniform(-3, 3, N), rng.uniform(-5, 5, N), rng.uniform(.2, 9, N)], 1); cc = rng.choice([[.7, .85, 1.], [1, 1, 1], [.6, .7, 1.], [1., .8, .9]], N)
    o = Out(path); n = int(T * FPS); dt = 1 / FPS
    for f in range(n):
        t = f / FPS; v = .4 + 34 * ease(t / (T * .85)) ** 2.6; b = np.zeros((H, W, 3), np.float32)
        P[:, 2] -= v * dt; m = P[:, 2] < .15; P[m, 2] += 9; P[m, 0] = rng.uniform(-3, 3, m.sum()); P[m, 1] = rng.uniform(-5, 5, m.sum())
        z1 = P[:, 2]; z2 = z1 + max(.02, v * dt * 2.5); f_ = 520
        x1, y1 = 540 + f_ * P[:, 0] / z1, 960 + f_ * P[:, 1] / z1; x2, y2 = 540 + f_ * P[:, 0] / z2, 960 + f_ * P[:, 1] / z2; bri = np.clip(1.6 / z1, 0, 3)
        for k in range(N):
            if -50 < x1[k] < W + 50 and -50 < y1[k] < H + 50: cv2.line(b, (int(x2[k]), int(y2[k])), (int(x1[k]), int(y1[k])), (cc[k] * bri[k]).tolist(), 2, cv2.LINE_AA)
        ff = ease((t - (T - .35)) / .35); b += ff * 4.; d = np.sqrt((XX - 540) ** 2 + (YY - 960) ** 2); b += (np.exp(-d / 220) * (.15 + 1.5 * ease(t / T) ** 3))[..., None] * np.array([.5, .7, 1.], np.float32)
        o.put(tone(bloom(b, .3, .6), 1.2))
    o.close(); n = int(T * SR); t = np.arange(n) / SR; sw = np.sin(2 * np.pi * np.cumsum(60 + 600 * (t / T) ** 3) / SR)
    x = sw * env(n, [(0, 0), (T - .3, 1), (T, 0)]) * .5 + bp(noise(n), 500, 6000) * env(n, [(0, 0), (T - .3, 1), (T, 0)]) ** 2 + (t > T - .3) * lp(noise(n), 300) * np.exp(-np.clip(t - (T - .3), 0, None) * 4) * 2
    wav(path + '.wav', verb(x, 1.5))

# --------------------------------------------------------------------- 6 GLASS ORB SHATTER
def shatter(path, T=3.0):
    rng = np.random.default_rng(17); cx, cy, R = 540, 900, 300; tc, ts = .5, 1.0; ix, iy = cx + 130, cy - 120
    bg = np.zeros((H, W, 3), np.float32)
    for _ in range(70):
        c = [[.1, .45, .4], [.35, .12, .55], [.55, .25, .05], [.3, .3, .5]][rng.integers(4)]
        cv2.circle(bg, (int(rng.uniform(0, W)), int(rng.uniform(0, H))), int(rng.uniform(12, 55)), [v * rng.uniform(.4, 1) for v in c], -1, cv2.LINE_AA)
    bg = cv2.GaussianBlur(bg, (0, 0), 9) * .4
    cracks = []
    for k in range(11):
        a = rng.uniform(0, 2 * np.pi); x, y = ix, iy; pts = [(x, y)]
        for j in range(10): a += rng.normal(0, .3); x += 42 * math.cos(a); y += 42 * math.sin(a); pts.append((x, y))
        cracks.append(pts)
    NS = 900; rr = R * np.sqrt(rng.random(NS)); aa = rng.uniform(0, 2 * np.pi, NS); px, py = cx + rr * np.cos(aa), cy + rr * np.sin(aa)
    dx, dy = px - ix, py - iy; dd = np.hypot(dx, dy) + 1; dx, dy = dx / dd, dy / dd; spd = rng.uniform(300, 1300, NS) * (1.4 - dd / 700)
    sz = rng.uniform(8, 42, NS) ** 1.0; nv = [rng.uniform(0, 2 * np.pi, 3) + np.array([0, 2.1, 4.2]) for _ in range(NS)]; rad = [rng.uniform(.5, 1, 3) for _ in range(NS)]
    om = rng.normal(0, 6, NS); ph = rng.uniform(0, 6.3, NS); tw = rng.normal(0, 9, NS); tph = rng.uniform(0, 6.3, NS)
    tint = np.array([[.75, .95, 1.], [.6, 1., .9], [.9, .75, 1.], [1, .9, .7]], np.float32)[rng.integers(0, 4, NS)]
    ND = 14000; dr = R * np.sqrt(rng.random(ND)); da = rng.uniform(0, 2 * np.pi, ND); qx, qy = cx + dr * np.cos(da), cy + dr * np.sin(da)
    ex, ey = qx - ix, qy - iy; ed = np.hypot(ex, ey) + 1; ex, ey = ex / ed, ey / ed; dsp = rng.uniform(200, 1800, ND); dph = rng.uniform(0, 6.3, ND); dcol = tint[rng.integers(0, NS, ND)]
    o = Out(path); n = int(T * FPS); d = np.sqrt((XX - cx) ** 2 + (YY - cy) ** 2)
    for f in range(n):
        t = f / FPS; b = bg.copy()
        if t < ts:
            sc = 1 + .04 * ease(t / tc)
            lens = cv2.resize(bg[int(cy - R / 1.6):int(cy + R / 1.6), int(cx - R / 1.6):int(cx + R / 1.6)], (2 * R, 2 * R))[::-1, ::-1]
            m = (d < R); sub = b[cy - R:cy + R, cx - R:cx + R]; mm = m[cy - R:cy + R, cx - R:cx + R, None]; sub[:] = np.where(mm, lens * 1.3 + .015, sub)
            b += (np.exp(-((d - R) / 7) ** 2) * 1.6 + np.exp(-((d - R) / 30) ** 2) * .25 * (d < R))[..., None] * np.array([.7, .95, 1.], np.float32)
            b += (np.exp(-(((XX - (cx - 110)) / 80) ** 2 + ((YY - (cy - 150)) / 42) ** 2)) * 1.8)[..., None]
            b += (np.exp(-(((XX - (cx + 120)) / 40) ** 2 + ((YY - (cy + 200)) / 18) ** 2)) * .7)[..., None] * np.array([.8, .6, 1.], np.float32)
            if t > tc:
                p = min(1, (t - tc) / .3)
                for pts in cracks:
                    m_ = max(2, int(len(pts) * p)); arr = np.array(pts[:m_], np.int32); cv2.polylines(b, [arr], False, (2.2, 2.4, 2.6), 2, cv2.LINE_AA); cv2.polylines(b, [arr], False, (.3, .5, .6), 7, cv2.LINE_AA)
                b += (math.exp(-(t - tc) / .06) * 2.5 * np.exp(-((XX - ix) ** 2 + (YY - iy) ** 2) / (2 * 50 ** 2)))[..., None]
            sh = 6 * (t > tc) * math.sin(t * 90); b = np.roll(b, int(sh), 1)
        else:
            s = (t - ts) * .32; lay = np.zeros((H, W, 3), np.float32)
            X = px + dx * spd * s; Y = py + dy * spd * s + 500 * s * s; ang = ph + om * s * 3; tilt = np.cos(tph + tw * s * 3)
            gl = .12 + 2.6 * np.abs(np.sin(tph + tw * s * 3 + .7)) ** 14
            for i in range(NS):
                th = nv[i] + ang[i]; vx = X[i] + sz[i] * rad[i] * np.cos(th); vy = Y[i] + sz[i] * rad[i] * np.sin(th) * tilt[i]
                poly = np.stack([vx, vy], 1).astype(np.int32); c = (tint[i] * gl[i]).tolist()
                cv2.fillConvexPoly(lay, poly, [v * .5 for v in c], cv2.LINE_AA); cv2.polylines(lay, [poly], True, [min(3, v * 1.6 + .15) for v in tint[i].tolist()], 1, cv2.LINE_AA)
            b += lay
            gx = qx + ex * dsp * s; gy = qy + ey * dsp * s + 500 * s * s; splat(b, gx, gy, dcol, (.25 + 2 * np.abs(np.sin(dph + t * 20)) ** 20).astype(np.float32))
            fl = math.exp(-(t - ts) / .07) * 5; b += (np.exp(-((XX - ix) ** 2 + (YY - iy) ** 2) / (2 * 220 ** 2)) * fl)[..., None]
            rr_ = (t - ts) * 1600; b += (np.exp(-((d - rr_) / 10) ** 2) * math.exp(-(t - ts) / .35) * 1.)[..., None] * np.array([.7, 1, 1], np.float32)
            if t - ts < .25: b = np.roll(b, int(14 * math.exp(-(t - ts) / .08) * math.sin(t * 120)), 0)
        o.put(tone(bloom(b, .4, .7), 1.4))
    o.close(); n = int(T * SR); t = np.arange(n) / SR; x = np.zeros(n, np.float32)
    tl = np.clip(t - tc, 0, None); x += (t > tc) * bp(noise(n), 2000, 9000) * np.exp(-tl * 25) * .7
    tl = np.clip(t - ts, 0, None); x += (t > ts) * (bp(noise(n), 1500, 12000) * np.exp(-tl * 3) * 1.3 + np.sin(2 * np.pi * 48 * tl) * np.exp(-tl * 4) * 1.2)
    for k in range(60):
        t0 = ts + .05 + rng.uniform(0, 1.9); f0 = rng.uniform(2500, 8000); tl = np.clip(t - t0, 0, None); x += (t > t0) * np.sin(2 * np.pi * f0 * tl) * np.exp(-tl * 22) * .14
    wav(path + '.wav', verb(x, 2.))
HOOKS = dict(galaxy=galaxy, rock=rock, ink=ink, blackhole=blackhole, warp=warp, shatter=shatter)
if __name__ == '__main__':
    nm = sys.argv[1]; p = f'{nm}_v.mp4'; HOOKS[nm](p)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-i', p + '.wav', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', f'{nm}.mp4'])
    print('done', nm)
