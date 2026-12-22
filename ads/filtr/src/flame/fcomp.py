"""Captions, smoke, grade over the flame frames + explain screens. usage: fcomp.py DIR OUT.png at T.. | fcomp.py DIR OUT.mp4 seg I N"""
import os, sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
HERE0 = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[:]
for p in ('/../ref6', '/..', '/../dom', '/../dominoes'):
    if os.path.isdir(HERE0 + p): sys.path.insert(0, HERE0 + p)
import comp as K, fsim as S                                                             # grade, scrim, loaders from the domino reel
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
def smoke(a, t):
    """thin wisps off the dead lighter: every puff keeps the spot it left the nozzle from, rises, drifts left and spreads."""
    k = t - HIT
    if k < .05 or k > 2.6: return a
    lay = np.zeros((H // 2, W // 2), np.float32)
    for s in range(3):
        ages = np.linspace(0, min(k, 1.5), 70); prev = None
        for g in ages:
            b = t - g                                                                    # when this puff was born
            if b < HIT + .04: break
            n = S.lighter(b); z = .2 + 3.6 * g * (1 - .18 * g); w = .02 + .22 * g
            x = n[0] - .55 * g ** 1.6 + w * (math.sin(z * 2.1 - t * 2.2 + s * 2.1) + .6 * math.sin(z * 4.3 - t * 3.1 + s)) + (s - 1) * .10 * g
            px, py, sc = S.project((x, -.2, n[2] + z), t, 2); q = (px / 2, py / 2); al = (.75 if s == 1 else .45) * math.exp(-g * 1.5) * max(0, 1 - (b - HIT) / 1.1) * (1 - .5 * (s != 1))
            if prev and al > .01: cv2.line(lay, (int(prev[0] * 16), int(prev[1] * 16)), (int(q[0] * 16), int(q[1] * 16)), float(max(al, 0)), max(1, int(sc * (.035 + .07 * g) / 2)), cv2.LINE_AA, 4)
            prev = q
    m = .55 * cv2.GaussianBlur(lay, (0, 0), 3.2) + .75 * cv2.GaussianBlur(lay, (0, 0), 11); m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * .62 * (1 - ease((k - 1.9) / .7))
    return a + (1 - a) * np.clip(m, 0, .8) * np.array([.72, .78, .90], np.float32)
def glow(a, t, shot):
    h, lean, p = S.flame(t)
    if p <= .01: return a
    n = S.lighter(t); x, y, s = S.project(n + np.array([lean * .3, 0, h * .55]), t, shot); d2 = ((T.XX - x) ** 2 + (YY - y) ** 2) / (s * s)
    return a + (p * (.20 * np.exp(-d2 / 3.2) + .085 * np.exp(-d2 / 26.)))[..., None] * np.array([1., .46, .13], np.float32)
def shot1(t, i):
    im = Image.fromarray(grade(glow(plate(t, i), t, 1), i)).convert('RGBA'); a = 1 - ease((t - 4.75) / .3)
    if a > 0:
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); big(lay, [('Will it ', None), ('light?', ACC)], 222, -1., t, 122)
        if a < 1: lay.putalpha(lay.split()[3].point(lambda v: int(v * a)))
        im.alpha_composite(lay)
    if t > T1 - .75:
        q = (t - (T1 - .75)) / .2; al = int(255 * min(1, q)); d = ImageDraw.Draw(im, 'RGBA'); gx, gy, _ = S.project((S.FX + .1, 0, S.LOW - .1), t, 1); R = 112
        for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            bx, by = gx - sx * R, gy - sy * R; d.line([(bx, by + sy * 32), (bx, by), (bx + sx * 32, by)], fill=(255, 255, 255, al), width=5, joint='curve')
        f = F(34, FB); s = '1 frame to contact'; tw = f.getlength(s); py = gy - R - 62; px = max(60 + tw / 2, gx - 205)
        d.rounded_rectangle((px - tw / 2 - 22, py - 29, px + tw / 2 + 22, py + 29), 29, fill=ACC + (int(al * .97),)); d.text((px, py), s, font=f, fill=(255, 255, 255, al), anchor='mm')
    return im
def shot2(t, i):
    a = plate(t, i); a = smoke(glow(a, t, 2), t); w = ease((t - 10.2) / 1.1); im = Image.fromarray(grade(scrim(a, 1270 - 10 * w, 1440 + 20 * w, .72 - .12 * w), i)).convert('RGBA')
    if t >= T3:
        small(im, 'Stay for 10 seconds', Y1, T3, t, .12)
        if t >= T3 + .55: big(im, [('and let me ', None), ('explain.', ACC)], Y2, T3 + .55, t)
    elif t >= 10.05:
        small(im, 'You thought it would light.', Y1, 10.05, t, .1, 52)
        if t >= 10.85:
            big(im, [("There's nothing in it", None)], Y2, 10.85, t, 84); big(im, [('to burn.', ACC)], Y2 + 104, 11.05, t, 108) if t >= 11.05 else None
    elif t < HIT:
        if t > T1 + .05: small(im, "You've been waiting for it to light", Y1, T1 + .05, t, .06, 48)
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
