import sys, math, subprocess, numpy as np, cv2
from scipy.io import wavfile
from scipy.signal import lfilter, fftconvolve
W, H, FPS = 1080, 1920, 30
BW, BH = 1404, 2496  # base canvas 1.3x for push-in headroom

def load(path):
    im = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB)
    im = cv2.resize(im, (BW, BH), interpolation=cv2.INTER_LANCZOS4).astype(np.float32) / 255
    bl = cv2.GaussianBlur(im, (0, 0), 2.2); im = np.clip(im + .6 * (im - bl), 0, 1)          # sharpen
    hsv = cv2.cvtColor(im, cv2.COLOR_RGB2HSV); hsv[..., 1] = np.clip(hsv[..., 1] * 1.45, 0, 1)  # saturate
    im = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
    im = np.clip((im - .5) * 1.18 + .5, 0, 1) ** 1.05
    return im

def sparkle_pts(im, n=420):
    g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY); mx = cv2.dilate(g, np.ones((25, 25)))
    ys, xs = np.where((g == mx) & (g > np.percentile(g, 97)))
    if len(xs) > n:
        i = np.argsort(-g[ys, xs])[:n]; ys, xs = ys[i], xs[i]
    return xs.astype(np.float32), ys.astype(np.float32), im[ys, xs]

def star(size):
    r = size; yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
    d = np.hypot(xx, yy) + 1e-3
    s = np.exp(-d / (r * .12)) + .7 * (np.exp(-np.abs(xx) / 1.1) + np.exp(-np.abs(yy) / 1.1)) * np.exp(-d / (r * .45))
    return s / s.max()

STAR = star(22)

def stamp(buf, x, y, c, a):
    r = STAR.shape[0] // 2; xi, yi = int(x), int(y)
    if xi - r < 0 or yi - r < 0 or xi + r + 1 > W or yi + r + 1 > H: return
    buf[yi - r:yi + r + 1, xi - r:xi + r + 1] += STAR[..., None] * (c * a)

def bloom(b):
    sm = cv2.resize(b, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    hi = np.maximum(sm - .62, 0)
    return b + .5 * cv2.resize(cv2.GaussianBlur(hi, (0, 0), 6), (W, H)) + .35 * cv2.resize(cv2.GaussianBlur(hi, (0, 0), 22), (W, H))

def render(still, out, T=3.0, seed=0, focus=(.5, .62), drift=(0, 0), fall=(.0, 1.), pcol=None, spin=0.):
    rng = np.random.default_rng(seed); im = load(still); n = int(T * FPS)
    sx, sy, sc = sparkle_pts(im); sph = rng.uniform(0, 6.3, len(sx)); sfr = rng.uniform(2, 6, len(sx))
    # palette for floating particles = brightest saturated colours of the image
    flat = im.reshape(-1, 3); hsv = cv2.cvtColor(im, cv2.COLOR_RGB2HSV).reshape(-1, 3)
    sel = flat[(hsv[:, 2] > .7) & (hsv[:, 1] > .35)]
    pal = sel[rng.integers(0, len(sel), 64)] if len(sel) > 64 else np.array([[1, .8, .9]] * 64, np.float32)
    if pcol is not None: pal = np.array(pcol, np.float32)[rng.integers(0, len(pcol), 64)]
    NP = 340; px, py = rng.uniform(-.1, 1.1, NP), rng.uniform(-.1, 1.1, NP); pz = rng.uniform(.15, 1, NP) ** 1.6
    pc = pal[rng.integers(0, len(pal), NP)]; pvx = rng.normal(0, .02, NP) + fall[0]; pvy = rng.uniform(.03, .09, NP) * fall[1]; pph = rng.uniform(0, 6.3, NP)
    fx, fy = focus[0] * BW, focus[1] * BH
    proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                             '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in range(n):
        t = f / FPS; u = t / T
        punch = 1 + .22 * math.exp(-t / .18)                     # hook punch-in at the start
        s = W / BW * (1.0 + .16 * u) * punch * 1.08
        cx = fx + (BW / 2 - fx) * (1 - u) * .5 + drift[0] * BW * u; cy = fy + (BH / 2 - fy) * (1 - u) * .5 + drift[1] * BH * u
        ang = spin * u + (2.5 * math.exp(-t / .2) * math.sin(t * 40) if t < .5 else 0)
        M = cv2.getRotationMatrix2D((cx, cy), ang, s); M[0, 2] += W / 2 - cx; M[1, 2] += H / 2 - cy
        fr = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        # chromatic split during punch
        k = int(10 * math.exp(-t / .15))
        if k > 0: fr[..., 0] = np.roll(fr[..., 0], k, 1); fr[..., 2] = np.roll(fr[..., 2], -k, 1)
        add = np.zeros_like(fr)
        # twinkles on bright spots
        X = M[0, 0] * sx + M[0, 1] * sy + M[0, 2]; Y = M[1, 0] * sx + M[1, 1] * sy + M[1, 2]
        tw = np.clip(np.sin(sph + t * sfr), 0, 1) ** 6
        for i in np.where(tw > .05)[0]: stamp(add, X[i], Y[i], np.clip(sc[i] * .6 + .5, 0, 1), tw[i] * 1.2)
        # floating particles with depth parallax
        lay = np.zeros((H // 2, W // 2, 3), np.float32)
        qx = ((px + pvx * t + .015 * np.sin(pph + t * 2)) - .5) * (1 + .5 * u * pz) + .5; qy = ((py + pvy * t * (1 + pz)) - .5) * (1 + .5 * u * pz) + .5
        for i in range(NP):
            r = 1 + 9 * pz[i] ** 2; a = .35 + .9 * (1 - pz[i]) * (.6 + .4 * math.sin(pph[i] + t * 5))
            cv2.circle(lay, (int(qx[i] * W / 2), int(qy[i] * H / 2)), int(r), (pc[i] * a).tolist(), -1, cv2.LINE_AA)
        lay = cv2.GaussianBlur(lay, (0, 0), 1.3); add += cv2.resize(lay, (W, H)) * .9
        b = fr + add
        b = bloom(b)
        fl = 1.6 * math.exp(-t / .07)                             # opening flash
        b = b + fl
        vig = 1 - .35 * (((np.arange(W) - W / 2) / (W / 2)) ** 2)[None, :, None] * 0 - 0
        b = np.where(b < .82, b, .82 + .18 * (1 - np.exp(-(b - .82) / .18)))
        proc.stdin.write((np.clip(b, 0, 1) * 255).astype(np.uint8).tobytes())
    proc.stdin.close(); proc.wait()

SR = 48000; R2 = np.random.default_rng(5)
def lp(x, fc): a = math.exp(-2 * math.pi * fc / SR); return lfilter([1 - a], [1, -a], x)
def audio(path, T=3.0, root=55., seed=0):
    rng = np.random.default_rng(seed); n = int(T * SR); t = np.arange(n) / SR; x = np.zeros(n)
    chord = [1, 1.5, 2, 2.52, 3, 4.49] if seed % 2 else [1, 1.5, 2, 2.38, 3, 4]
    for k, m in enumerate(chord):
        for dt in (-.6, .6):
            f0 = root * 2 * m * 2 ** (dt / 1200 * 10); x += np.sin(2 * np.pi * f0 * t + rng.uniform(0, 6)) * (.25 / (1 + k * .3))
    x *= np.clip(t / .05, 0, 1) * (1 - .3 * t / T)
    x += np.sin(2 * np.pi * root * t) * np.exp(-t * 1.5) * 1.2                         # sub hit
    nz = rng.standard_normal(n); x += lp(nz, 3000) * np.exp(-t / .12) * .8              # impact air
    for k in range(26):                                                                 # shimmer bells
        t0 = rng.uniform(.1, T - .3); f0 = root * 8 * rng.choice([2, 3, 4, 4.49, 6, 8]) ; tl = np.clip(t - t0, 0, None)
        x += (t > t0) * np.sin(2 * np.pi * f0 * tl) * np.exp(-tl * 6) * .06
    ir = rng.standard_normal(int(2.2 * SR)) * np.exp(-np.arange(int(2.2 * SR)) / SR * 2.5); ir = lp(ir, 6000)
    x = x + .5 * fftconvolve(x, ir)[:n] / np.abs(ir).sum() * 30
    x *= np.clip((T - t) / .25, 0, 1); x = x / np.abs(x).max() * .9
    wavfile.write(path, SR, np.stack([x, x], 1).astype(np.float32))

if __name__ == '__main__':
    import json
    name = sys.argv[1]; cfg = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    T = cfg.pop('T', 3.0); root = cfg.pop('root', 55.)
    render(f'{name}.png', f'{name}_v.mp4', T=T, seed=hash(name) % 1000, **{k: tuple(v) if isinstance(v, list) and k != 'pcol' else v for k, v in cfg.items()})
    audio(f'{name}.wav', T, root, seed=sum(map(ord, name)))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{name}_v.mp4', '-i', f'{name}.wav', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', f'{name}.mp4'])
    print('done', name)
