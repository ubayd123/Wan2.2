"""Captions + countdown over the pile frames + explain screens. usage: scomp.py DIR OUT.png at T.. | scomp.py DIR OUT.mp4 seg I N"""
import os, sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
HERE0 = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[:]
for p in ('/../ref6', '/..', '/../dom', '/../dominoes'):
    if os.path.isdir(HERE0 + p): sys.path.insert(0, HERE0 + p)
import comp as K, ssim as S                                                             # grade, scrim, loaders from the domino reel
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
def clock(im, t):
    """7 second countdown ring"""
    if t >= 7.35: return
    left = max(0., 7. - t); n = int(math.ceil(left)); al = 1 - ease((t - 7.05) / .25); S2 = 2; R = 92; lay = Image.new('RGBA', (400 * S2, 400 * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); c = 200 * S2; r = R * S2
    d.ellipse((c - r, c - r, c + r, c + r), fill=(8, 8, 12, 205)); d.arc((c - r, c - r, c + r, c + r), 0, 360, fill=(255, 255, 255, 60), width=13 * S2); d.arc((c - r, c - r, c + r, c + r), -90, -90 + 360 * left / 7., fill=ACC + (255,), width=13 * S2)
    fr = 1 - (left % 1 or 1); pop = 1 + .22 * max(0, 1 - fr / .18) * (t > .05); d.text((c, c), str(n), font=F(int(104 * S2 * pop), FB), fill=(255, 255, 255, 255), anchor='mm'); lay = lay.resize((400, 400), Image.LANCZOS)
    if al < 1: lay.putalpha(lay.split()[3].point(lambda q: int(q * al)))
    im.alpha_composite(lay, (340, 1600 - 200))
def shot1(t, i):
    a = plate(t, i); u = np.clip((560 - YY) / 260, 0, 1); a = a * (1 - .84 * u * u * (3 - 2 * u))[..., None]; a = scrim(a, 1330, 1560, .62); im = Image.fromarray(grade(a, i)).convert('RGBA'); al = 1 - ease((t - 6.9) / .3)
    if al > 0:
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); T.txt(lay, 'One of these', 540, 176, 64, None, 1.); big(lay, [("isn't a ", None), ('cigarette.', ACC)], 278, -1., t, 104)
        if al < 1: lay.putalpha(lay.split()[3].point(lambda q: int(q * al)))
        im.alpha_composite(lay)
    clock(im, t); return im
def shot2(t, i):
    a = plate(t, i); k = t - HIT
    if 0 <= k < .3 and False: g = math.exp(-k / .09); a = cv2.warpAffine(a, np.float32([[1.025, 0, -.0125 * W + 8 * g * math.sin(k * 95)], [0, 1.025, -.0125 * H + 20 * g * math.sin(k * 80)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1) * (1 + .15 * g)
    im = Image.fromarray(grade(scrim(a, 1200, 1430, .86), i)).convert('RGBA')
    if t >= T3:
        small(im, 'Stay for 10 seconds', Y1, T3, t, .12)
        if t >= T3 + .55: big(im, [('and let me ', None), ('explain.', ACC)], Y2, T3 + .55, t)
    elif t >= 10.05:
        small(im, 'Zero nicotine. Zero smoke.', Y1, 10.05, t, .14, 56)
        if t >= 10.85: big(im, [('Did you ', None), ('find it?', ACC)], Y2 + 8, 10.85, t, 116)
    elif t < HIT:
        if t > T1 + .05: small(im, "You've been looking", Y1, T1 + .05, t, .10, 48)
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
