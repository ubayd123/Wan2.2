"""Captions + percentage over the loading-bar frames + explain screens. usage: bcomp.py DIR OUT.png at T.. | bcomp.py DIR OUT.mp4 seg I N"""
import os, sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
HERE0 = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[:]
for p in ('/../ref6', '/..', '/../dom', '/../dominoes'):
    if os.path.isdir(HERE0 + p): sys.path.insert(0, HERE0 + p)
import comp as K, bsim as S                                                             # grade, scrim, loaders from the domino reel
from comp import T, W, H, FPS, ACC, F, FB, ease, big, small, grade, scrim, shot3, endcard, YY
DIR, OUT = A[1], A[2]; T1, T2, T3, TX, TEND, HIT, HOLD = S.T1, S.T2, S.T3, S.TX, S.TEND, S.HIT, S.HOLD; Y1, Y2 = 1410, 1515; _s = {}
T.SCREENS[-1] = (8.0, [('No nicotine.', 78, None), ('Nothing to get hooked on.', 58, T.OR)], 'two')
def explain(t, i):
    if t - T2 < 8: return shot3(t, i)
    T.SCREENS[-1] = (8.0, T.SCREENS[-1][1], 'plain'); return shot3(t, i)
def plate(t, i):
    if t < HOLD - 1e-6:
        f = f'{DIR}/{i:05d}.png'; return K.load(f)
    if 's' not in _s: _s['s'] = cv2.imread(f'{DIR}/still.png', -1)[..., ::-1].astype(np.float32) / 65535
    q = _s['s']; k = (t - HOLD) / (T2 - HOLD); z = 1 + .07 * k * k * (2 - k); s = W / q.shape[1] * z; cx, cy = 540, 760
    return cv2.warpAffine(q, np.float32([[s, 0, cx - cx / W * q.shape[1] * s], [0, s, cy - cy / H * q.shape[0] * s]]), (W, H), flags=cv2.INTER_AREA if s < .8 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1)
CY = (90, 190, 255); RED = (255, 70, 50)
def number(im, t, y=452, size=250):
    p = S.pct(t); st = S.strain(t); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); c = tuple(int(255 * (1 - st) + r * st) for r in RED) if p >= 98.9 else (255, 255, 255); big(lay, [(f'{int(p)}%', c)], y, -1., t, size)
    if st > .05: lay = lay.transform((W, H), Image.AFFINE, (1, 0, -9 * st * math.sin(t * 130), 0, 1, 0), resample=Image.BILINEAR)
    im.alpha_composite(lay)
def shot1(t, i):
    im = Image.fromarray(grade(plate(t, i), i)).convert('RGBA'); dots = '.' * (1 + int(t / .4) % 3); f = F(84, FB); w = f.getlength('Deleting nicotine...'); x = 540 - w / 2
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); d.text((x, 236), 'Deleting ', font=f, fill=(255, 255, 255, 255), anchor='lm'); d.text((x + f.getlength('Deleting '), 236), 'nicotine' + dots, font=f, fill=ACC + (255,), anchor='lm'); im.alpha_composite(lay); number(im, t)
    if t > 6.0:
        q = min(1, (t - 6.0) / .2); al = int(255 * q); d = ImageDraw.Draw(im, 'RGBA'); x0, y0, _ = S.project((S.PXX, 0, 13.4), t, 1); x1, y1, _ = S.project((S.PXX, 0, -.1), t, 1); g = 46
        for sx, sy, bx, by in ((1, 1, x0 - g, y0 - 14), (-1, 1, x0 + g, y0 - 14), (1, -1, x1 - g, y1 + 24), (-1, -1, x1 + g, y1 + 24)): d.line([(bx, by + sy * 30), (bx, by), (bx + sx * 26, by)], fill=(255, 255, 255, al), width=5, joint='curve')
        f = F(36, FB); s_ = '1% missing'; tw = f.getlength(s_); px = min(x1, W - 44 - tw / 2 - 22); py = y1 + 92; d.rounded_rectangle((px - tw / 2 - 22, py - 30, px + tw / 2 + 22, py + 30), 30, fill=ACC + (int(al * .97),)); d.text((px, py), s_, font=f, fill=(255, 255, 255, al), anchor='mm')
    return im
def shot2(t, i):
    a = plate(t, i); k = t - HIT
    if 0 <= k < .45: g = math.exp(-k / .09); a = cv2.warpAffine(a, np.float32([[1.025, 0, -.0125 * W + 8 * g * math.sin(k * 95)], [0, 1.025, -.0125 * H + 20 * g * math.sin(k * 80)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1) * (1 + .15 * g)
    im = Image.fromarray(grade(scrim(a, 1230, 1430, .86), i)).convert('RGBA')
    if t >= T3:
        small(im, 'Stay for 10 seconds', Y1, T3, t, .12)
        if t >= T3 + .55: big(im, [('and let me ', None), ('explain.', ACC)], Y2, T3 + .55, t)
    elif t >= 10.95: small(im, 'Nicotine: 0%.', Y1, 10.95, t, .1, 56); big(im, [('Meet ', None), ('the 1%.', ACC)], Y2 + 8, 11.1, t, 122) if t >= 11.1 else None
    elif t >= HIT + .05: big(im, [('100%', ACC)], Y2 - 20, HIT + .05, t, 190)
    elif t < HIT:
        if t > T1 + .05: small(im, "You've been waiting for the last 1%", Y1, T1 + .05, t, .06, 48)
        if t >= 8.0: big(im, [('for ', None), ('8' if t < 9.0 else f'{t:.1f}', ACC), (' seconds.', None)], Y2, 8.0, t)
    return im
def frame(i):
    t = i / FPS; return (shot1(t, i) if t < T1 - 1e-6 else shot2(t, i) if t < T2 - 1e-6 else explain(t, i) if t < TX - 1e-6 else endcard(t)).convert('RGB')
if __name__ == '__main__':
    if A[3] == 'at':
        ims = [frame(round(float(x) * FPS)) for x in A[4:]]; w = 320; c = Image.new('RGB', (w * len(ims), 569)); [c.paste(m.resize((w, 569), Image.LANCZOS), (k * w, 0)) for k, m in enumerate(ims)]; c.save(OUT)
    else:
        n, tot = int(A[4]), int(A[5]); N = round(TEND * FPS); a, b = N * n // tot, N * (n + 1) // tot
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-threads', '2', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', OUT], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(np.asarray(frame(i)).tobytes())
        p.stdin.close(); p.wait(); print('done', OUT, a, b)
