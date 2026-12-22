"""Don't-think-about-it reel, all drawn here. usage: tcomp.py DIR OUT.png at T.. | tcomp.py DIR OUT.mp4 seg I N"""
import os, sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
HERE0 = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[:]
for p in ('/../ref6', '/..', '/../dom', '/../dominoes'):
    if os.path.isdir(HERE0 + p): sys.path.insert(0, HERE0 + p)
import comp as K, tsim as S
from comp import T, W, H, FPS, ACC, F, FB, ease, big, small, shot3, endcard
OUT = A[2]; TS, TL, TD, TP, T3, T2, TX, TEND, SH = S.TS, S.TL, S.TD, S.TP, S.T3, S.T2, S.TX, S.TEND, S.SH; Y1, Y2 = 158, 268; CX, CY = 540, 1060
T.SCREENS[-1] = (8.0, [('No nicotine.', 78, None), ('Nothing to get hooked on.', 58, T.OR)], 'two')
def explain(t, i):
    if t - T2 < 8: return shot3(t - SH, i)
    T.SCREENS[-1] = (8.0, T.SCREENS[-1][1], 'plain'); return shot3(t - SH, i)
R_ = np.random.default_rng(6)
def _fb(n=512):
    o = np.zeros((n, n), np.float32)
    for f, w_ in ((4, 1.), (8, .55), (16, .30), (32, .16), (64, .09)): g = np.pad(R_.standard_normal((f, f)).astype(np.float32), 2, mode='wrap'); o += w_ * cv2.resize(g, (n * (f + 4) // f,) * 2, interpolation=cv2.INTER_CUBIC)[2 * n // f:2 * n // f + n, 2 * n // f:2 * n // f + n]
    return (o - o.min()) / (o.max() - o.min())
N1, N2 = _fb(), _fb(); q3 = 3; QY, QX = np.mgrid[0:H // q3, 0:W // q3].astype(np.float32) * q3; YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
sm = lambda n, x, y: cv2.remap(n, (x % 511).astype(np.float32), (y % 511).astype(np.float32), cv2.INTER_LINEAR)
def fog(t):                                                                           # vapour curling upwards, 0..1
    wx, wy = sm(N1, QX * .16 + 20 * t, QY * .16 + 34 * t) - .5, sm(N2, QX * .16 - 16 * t, QY * .16 + 40 * t) - .5
    d = .62 * sm(N2, QX * .24 + wx * 190, QY * .20 + wy * 190 + 46 * t) + .38 * sm(N1, QX * .55 + wx * 330, QY * .46 + wy * 330 + 90 * t); return cv2.resize(np.clip((d - .36) * 2.7, 0, 1), (W, H), interpolation=cv2.INTER_LINEAR)
def num(s, size=760):
    m = Image.new('L', (W, H), 0); f = F(size if len(s) < 2 else 640, FB); ImageDraw.Draw(m).text((CX, CY), s, font=f, fill=255, anchor='mm'); a = np.asarray(m).astype(np.float32) / 255; return a, cv2.GaussianBlur(a, (0, 0), 26)
_n = {}
GN = [R_.normal(0, .011, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]; VG = 1 - .45 * np.clip((np.hypot((XX - 540) / 900, (YY - 960) / 1300) - .4) / .8, 0, 1) ** 2
PH = 1290; PEN = T.Cf.pen('pen_energy.png', PH); PY = 1115; GL = np.exp(-(((XX - CX) / 330) ** 2 + ((YY - PY - 150) / 720) ** 2))[..., None] * np.array((1., .42, .10), np.float32)
COOL, WARM = np.array((.62, .76, 1.), np.float32), np.array((1., .46, .14), np.float32)
def scene(t):
    f = fog(t); tm = min(t, TL); k = ease((tm - TS) / (TL - TS)); lose = ease((t - TL) / .25); a = np.zeros((H, W, 3), np.float32)
    amt = .10 + .30 * k + .16 * lose * (1 - ease((t - TP - .2) / 1.)); lift = np.clip((YY - 250) / 900, 0, 1); col = COOL * (1 - k) + WARM * k; a += (f * f * lift * amt)[..., None] * col
    if t < TD + .9:
        s = str(max(3, 10 - int(max(0, tm - TS)))); 
        if s not in _n: _n[s] = num(s)
        m, g = _n[s]; u = (tm - TS) % 1 if t >= TS else 1.; pulse = .5 * math.exp(-u * 6) * (t < TL); out = ease((t - TD + .3) / 1.1)
        if t < TL + .35 and t >= TL: dx = int(22 * math.sin(t * 95) * (1 - (t - TL) / .35)); m, g = np.roll(m, dx, 1), np.roll(g, dx, 1)
        if out > 0:                                                                   # the number turns to vapour and drifts off
            w1 = cv2.resize(sm(N1, QX * .5, QY * .5 + 60 * t) - .5, (W, H)); w2 = cv2.resize(sm(N2, QX * .5, QY * .5 + 60 * t) - .5, (W, H)); mp = lambda q: cv2.remap(q, XX + w1 * 620 * out, YY + w2 * 420 * out + 260 * out * out, cv2.INTER_LINEAR); m, g = cv2.GaussianBlur(mp(m), (0, 0), .5 + 16 * out), mp(g)
        c = col * (1 - lose) + np.array((1., .20, .10), np.float32) * lose; fill = (.20 + .95 * f + pulse) * (1 - .25 * lose) + .35 * lose; v = (1 - out) ** 1.4; a = a * (1 - m * .6 * v)[..., None] + (m * fill * v)[..., None] * (c * .75 + .25) + (g * (.20 + pulse * .6 + .25 * lose) * v)[..., None] * c
    p = ease((t - TP + .5) / 1.3)
    if p > 0: a += GL * .42 * p
    if t >= TL: a += .5 * math.exp(-(t - TL) / .06) * np.array((1., .3, .2), np.float32)
    return a, p, f
def shot(t, i):
    a, p, f = scene(t); a = a * VG[..., None] + .012 + cv2.resize(GN[i % 6], (W, H))[..., None]; im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGBA')
    if p > 0:                                                                         # filttr comes out of the vapour
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); lay.alpha_composite(PEN, (CX - PEN.width // 2, PY - PH // 2)); e = np.asarray(lay).copy()
        if p < 1: e[..., 3] = (e[..., 3] * np.clip((p * 1.5 - (1 - f)) * 3 + p * p, 0, 1)).astype(np.uint8)
        im.alpha_composite(Image.fromarray(e))
    def cap(fn, t0, t1):
        if not t0 <= t < t1: return
        al = 1 - ease((t - t1 + .18) / .18); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); fn(lay)
        if al < 1: lay.putalpha(lay.split()[3].point(lambda v: int(v * al)))
        im.alpha_composite(lay)
    RD = (255, 78, 56); B = lambda ps, y, t0, z: (lambda l: big(l, ps, y, t0, t, z))
    def hook(l): small(l, "Don't think about", 158, -1., t, .1, 64); big(l, [('your vape.', ACC)], 272, -1., t, 138); small(l, 'for 10 seconds.', 386, -1., t, .1, 58)
    cap(hook, 0, 3.0); cap(B([('Not the ', None), ('flavour.', ACC)], 215, 3.1, 104), 3.1, 4.9); cap(B([('Not the ', None), ('first hit.', ACC)], 215, 5.0, 104), 5.0, 6.8); cap(B([('Not where ', None), ('you left it.', ACC)], 215, 6.9, 88), 6.9, TL); cap(B([('You already ', None), ('lost.', RD)], 215, TL, 104), TL, TD - .05)
    def deep(l):
        small(l, "That's how deep", Y1, TD, t, .1, 60)
        if t >= TD + .4: big(l, [("it's ", None), ('got you.', RD)], Y2, TD + .4, t, 122)
    cap(deep, TD, TP + .1)
    if t >= T3:
        small(im, 'Stay for 10 seconds', Y1, T3, t, .12)
        if t >= T3 + .55: big(im, [('and let me ', None), ('explain.', ACC)], Y2, T3 + .55, t)
    elif t >= TP + .5:
        small(im, 'Same habit.', Y1, TP + .5, t, .1, 60)
        if t >= TP + .95: big(im, [('Zero ', None), ('nicotine.', ACC)], Y2, TP + .95, t, 118)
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
