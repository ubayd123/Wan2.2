"""Glow, smoke, captions over the planet frames + explain screens. usage: ncomp.py DIR OUT.png at T.. | ncomp.py DIR OUT.mp4 seg I N"""
import os, sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
HERE0 = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[:]
for p in ('/../ref6', '/..', '/../dom', '/../dominoes'):
    if os.path.isdir(HERE0 + p): sys.path.insert(0, HERE0 + p)
import comp as K, nsim as S
from comp import T, W, H, FPS, ACC, F, FB, ease, big, small, grade, shot3, endcard
DIR, OUT = A[1], A[2]; T3, T2, TX, TEND, SH, HOLD, OFF, REV = S.T3, S.T2, S.TX, S.TEND, S.SH, S.HOLD, S.OFF, S.REV; Y1, Y2 = 158, 268; _s = {}
T.SCREENS[-1] = (8.0, [('No nicotine.', 78, None), ('Nothing to get hooked on.', 58, T.OR)], 'two')
def explain(t, i):
    if t - T2 < 8: return shot3(t - SH, i)
    T.SCREENS[-1] = (8.0, T.SCREENS[-1][1], 'plain'); return shot3(t - SH, i)
def plate(t, i):
    if t < HOLD - 1e-6: return cv2.resize(K.load(f'{DIR}/{i:05d}.png'), (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1)
    if 's' not in _s: _s['s'] = cv2.imread(f'{DIR}/still.png', -1)[..., ::-1].astype(np.float32) / 65535
    q = _s['s']; k = (t - HOLD) / (T2 - HOLD); z = 1 + .05 * k * k * (2 - k); s = W / q.shape[1] * z; cx, cy = 540, 1100
    return cv2.warpAffine(q, np.float32([[s, 0, cx - cx / W * q.shape[1] * s], [0, s, cy - cy / H * q.shape[0] * s]]), (W, H), flags=cv2.INTER_AREA if s < .8 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1)
def bloom(a):
    q = cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA); q = np.maximum(q - .30, 0) * np.array((1., .62, .38), np.float32)
    g = cv2.GaussianBlur(q, (0, 0), 5) * .28 + cv2.GaussianBlur(q, (0, 0), 20) * .30 + cv2.GaussianBlur(q, (0, 0), 60) * .34; g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR); return 1 - (1 - a) * (1 - g.clip(0, .95))
R_ = np.random.default_rng(6)
def _fb(n=512):
    o = np.zeros((n, n), np.float32)
    for f, w_ in ((4, 1.), (8, .55), (16, .30), (32, .16), (64, .08)): g = R_.standard_normal((f, f)).astype(np.float32); g = np.pad(g, 2, mode='wrap'); o += w_ * cv2.resize(g, (n * (f + 4) // f,) * 2, interpolation=cv2.INTER_CUBIC)[2 * n // f:2 * n // f + n, 2 * n // f:2 * n // f + n]
    return (o - o.min()) / (o.max() - o.min())
N1, N2 = _fb(), _fb(); QY, QX = np.mgrid[0:H // 3, 0:W // 3].astype(np.float32) * 3
def smoke(a, t):
    g = ease((t - 8.3) / 1.5) * (1 - ease((t - OFF - .5) / 1.2))
    if g <= 0: return a
    x0, y0, k = S.project((0, 0, 1.), t); up = np.maximum(y0 - QY, 0) / k; sm = lambda n_, x, y: cv2.remap(n_, (x % 511).astype(np.float32), (y % 511).astype(np.float32), cv2.INTER_LINEAR)
    X = (QX - x0) / k; w1 = sm(N1, up * 5 - 0 + 40, up * 4 + 150 * t * 1. + 90); cx = (w1 - .5) * up * .55; w = 2.2 + up * .16; u = (X - cx) / w; f1 = sm(N2, u * 34 + 200, up * 3.2 + 210 * t); f2 = sm(N1, u * 60 + 90, up * 6 + 300 * t)
    d = np.exp(-u * u * 1.2) * np.clip((f1 * .65 + f2 * .35 - .36) * 3.2, 0, 1) * np.clip(up / 3, 0, 1) * np.exp(-up / 46.); d = cv2.resize(d, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * .44 * g
    return a * (1 - d * .5) + d * np.array((.80, .84, .92), np.float32)
def fade_(im, fn, a):
    if a <= 0: return
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); fn(lay)
    if a < 1: lay.putalpha(lay.split()[3].point(lambda v: int(v * a)))
    im.alpha_composite(lay)
def shot(t, i):
    a = plate(t, i); a = smoke(bloom(a) if t < OFF + .6 else a, t); w = ease((t - OFF - .25) / .35) * (1 - ease((t - 15.35) / .4)); a = a * (1 - .86 * w * (1 - np.clip((K.YY - 330) / 170, 0, 1)))[..., None] if w > 0 else a; im = Image.fromarray(grade(a.astype(np.float32), i)).convert('RGBA'); out = lambda e: 1 - ease((t - e) / .3)
    if t >= T3:
        small(im, 'Stay for 10 seconds', Y1, T3, t, .12)
        if t >= T3 + .55: big(im, [('and let me ', None), ('explain.', ACC)], Y2, T3 + .55, t)
    elif t >= OFF + .5:
        small(im, 'No fire. No smoke.', Y1, OFF + .5, t, .09, 56)
        if t >= OFF + 1.: big(im, [('Never ', None), ('burns.', ACC)], Y2, OFF + 1., t, 122)
    elif t >= 11.6:
        def f(l):
            small(l, 'It burns at up to 900°C.', Y1, 11.6, t, .07, 56)
            if t >= 12.2: big(l, [('And you ', None), ('inhale it.', ACC)], Y2, 12.2, t, 112)
        fade_(im, f, out(OFF + .15))
    elif t >= REV + .1:
        def f(l):
            small(l, "It's the end of", Y1, REV + .1, t, .08, 56)
            if t >= REV + .4: big(l, [('a cigarette.', ACC)], Y2, REV + .4, t, 122)
        fade_(im, f, out(11.25))
    elif t >= 6.3: fade_(im, lambda l: big(l, [('So what ', None), ('is it?', ACC)], 215, 6.3, t, 116), out(8.9))
    else: fade_(im, lambda l: big(l, [('This is not ', None), ('a planet.', ACC)], 215, -1., t, 94), out(5.3))
    return im
def frame(i):
    t = i / FPS + 1e-9; return (shot(t, i) if t < T2 else explain(t, i) if t < TX else endcard(t - SH)).convert('RGB')
if __name__ == '__main__':
    if A[3] == 'at':
        ims = [frame(round(float(x) * FPS)) for x in A[4:]]; w = 320; c = Image.new('RGB', (w * len(ims), 569)); [c.paste(m.resize((w, 569), Image.LANCZOS), (k * w, 0)) for k, m in enumerate(ims)]; c.save(OUT)
    else:
        n, tot = int(A[4]), int(A[5]); N = round(TEND * FPS); a, b = N * n // tot, N * (n + 1) // tot
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-threads', '2', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', OUT], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(np.asarray(frame(i)).tobytes())
        p.stdin.close(); p.wait(); print('done', OUT, a, b)
