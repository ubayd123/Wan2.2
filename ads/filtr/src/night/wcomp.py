"""Torch glare, grain, captions over the 3am frames + explain screens. usage: wcomp.py DIR OUT.png at T.. | wcomp.py DIR OUT.mp4 seg I N"""
import os, sys, math, subprocess, numpy as np, cv2
from PIL import Image
HERE0 = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[:]
for p in ('/../ref6', '/..', '/../dom', '/../dominoes'):
    if os.path.isdir(HERE0 + p): sys.path.insert(0, HERE0 + p)
import comp as K, wsim as S
from comp import T, W, H, FPS, ACC, ease, big, small, grade, shot3, endcard
DIR, OUT = A[1], A[2]; CUT, T3, T2, TX, TEND, SH, HOLD = S.CUT, S.T3, S.T2, S.TX, S.TEND, S.SH, S.HOLD; Y1, Y2 = 158, 268; _s = {}
T.SCREENS[-1] = (8.0, [('No nicotine.', 78, None), ('Nothing to get hooked on.', 58, T.OR)], 'two')
def explain(t, i):
    if t - T2 < 8: return shot3(t - SH, i)
    T.SCREENS[-1] = (8.0, T.SCREENS[-1][1], 'plain'); return shot3(t - SH, i)
def plate(t, i):
    if t < HOLD - 1e-6: return cv2.resize(K.load(f'{DIR}/{i:05d}.png'), (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1)
    if 's' not in _s: _s['s'] = cv2.imread(f'{DIR}/still.png', -1)[..., ::-1].astype(np.float32) / 65535
    q = _s['s']; k = (t - HOLD) / (T2 - HOLD); z = 1 + .05 * k * k * (2 - k); s = W / q.shape[1] * z; cx, cy = 540, 1000
    return cv2.warpAffine(q, np.float32([[s, 0, cx - cx / W * q.shape[1] * s], [0, s, cy - cy / H * q.shape[0] * s]]), (W, H), flags=cv2.INTER_AREA if s < .8 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1)
def glare(a, g):                                                                      # phone light hitting a lens
    q = cv2.resize(np.maximum(a - .80, 0), (W // 4, H // 4), interpolation=cv2.INTER_AREA) * 5; f = sum(cv2.GaussianBlur(q, (0, 0), s_) * w_ for s_, w_ in ((4, .8), (14, 1.4), (48, 3.2), (110, 5.))); f = f + cv2.GaussianBlur(q, (0, 0), sigmaX=70, sigmaY=1.2) * np.array((.5, .8, 1.3), np.float32) * 1.1
    return 1 - (1 - a.clip(0, 1)) * np.exp(-cv2.resize(f, (W, H), interpolation=cv2.INTER_LINEAR) * g)
G_ = np.random.default_rng(3); GR = [cv2.GaussianBlur(G_.normal(0, 1, (H // 2, W // 2, 1)).astype(np.float32), (0, 0), .7) for _ in range(6)]
def cap(im, fn, t, t1):
    al = 1 - ease((t - t1 + .15) / .15)
    if al <= 0: return
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); fn(lay)
    if al < 1: lay.putalpha(lay.split()[3].point(lambda v: int(v * al)))
    im.alpha_composite(lay)
def shot(t, i):
    s = S.shot(t); a = plate(t, i)
    if s == 3: a = glare(a, .95)
    a = a * (1 - (.62, .55, .50, .25, .35)[s] * (1 - np.clip((K.YY - 250) / 330, 0, 1)))[..., None]
    if s < 4: g = cv2.resize(GR[i % 6], (W, H))[..., None]; a = a + g * .020 * (1 if t > .55 else .5)
    im = Image.fromarray(grade(a.clip(0, 1).astype(np.float32), i)).convert('RGBA')
    if t >= T3:
        small(im, 'Stay for 10 seconds', Y1, T3, t, .12)
        if t >= T3 + .55: big(im, [('and let me ', None), ('explain.', ACC)], Y2, T3 + .55, t)
    elif s == 4 and t >= 11.75:
        small(im, 'Switch to something', Y1, 11.75, t, .08, 56)
        if t >= 12.1: big(im, [('that ', None), ("doesn't own you.", ACC)], Y2, 12.1, t, 84)
    elif s == 3 and t >= 9.3: cap(im, lambda l: big(l, [('Look at ', None), ('yourself.', ACC)], 215, 9.3, t, 104), t, CUT[4])
    elif s == 2 and t >= 6.0:
        def f(l):
            small(l, "Now you're digging through", Y1, 6.0, t, .07, 56)
            if t >= 6.35: big(l, [('the bin.', ACC)], Y2, 6.35, t, 128)
        cap(im, f, t, CUT[3])
    elif s == 1 and t >= 4.35: cap(im, lambda l: big(l, [('Not ', None), ('there.', ACC)], 215, 4.35, t, 128), t, CUT[2])
    elif s == 0:
        big(im, [("POV: it's ", None), ('3am.', ACC)], 200, -1., t, 124)
        if t >= 1.95: small(im, "And you can't find it.", 318, 1.95, t, .08, 60)
    return im
def frame(i):
    t = i / FPS + 1e-9; return (shot(t, i) if t < T2 else explain(t, i) if t < TX else endcard(t - SH)).convert('RGB')
if __name__ == '__main__':
    if A[3] == 'at':
        ims = [frame(round(float(x) * FPS)) for x in A[4:]]; w = 320; c = Image.new('RGB', (w * len(ims), 569)); [c.paste(m.resize((w, 569), Image.LANCZOS), (k * w, 0)) for k, m in enumerate(ims)]; c.save(OUT)
    else:
        n, tot = int(A[4]), int(A[5]); M = round(TEND * FPS); a, b = M * n // tot, M * (n + 1) // tot
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-threads', '2', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', OUT], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(np.asarray(frame(i)).tobytes())
        p.stdin.close(); p.wait(); print('done', OUT, a, b)
