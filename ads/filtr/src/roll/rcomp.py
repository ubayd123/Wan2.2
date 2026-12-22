"""Captions + grade over the roll-into-the-bin frames + explain screens. usage: rcomp.py DIR OUT.png at T.. | rcomp.py DIR OUT.mp4 seg I N"""
import os, sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
HERE0 = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[:]
for p in ('/../ref6', '/..', '/../dom', '/../dominoes'):
    if os.path.isdir(HERE0 + p): sys.path.insert(0, HERE0 + p)
import comp as K, rsim as S                                                             # grade, scrim, loaders from the domino reel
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
def shot1(t, i):
    im = Image.fromarray(grade(plate(t, i), i)).convert('RGBA'); a = 1 - ease((t - 4.75) / .3)
    if a > 0:
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); big(lay, [('Will it ', None), ('drop in?', ACC)], 222, -1., t, 116)
        if a < 1: lay.putalpha(lay.split()[3].point(lambda v: int(v * a)))
        im.alpha_composite(lay)
    if t > T1 - .75:
        q = (t - (T1 - .75)) / .2; al = int(255 * min(1, q)); d = ImageDraw.Draw(im, 'RGBA'); gx, gy, _ = S.project((S.vape_x(t), 0, S.VR), t, 1); R = 178
        for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            bx, by = gx - sx * R, gy - sy * R; d.line([(bx, by + sy * 40), (bx, by), (bx + sx * 40, by)], fill=(255, 255, 255, al), width=5, joint='curve')
        f = F(34, FB); s = 'Any second now'; tw = f.getlength(s); py = gy - R - 62; px = max(60 + tw / 2, min(gx, W - 60 - tw / 2))
        d.rounded_rectangle((px - tw / 2 - 22, py - 29, px + tw / 2 + 22, py + 29), 29, fill=ACC + (int(al * .97),)); d.text((px, py), s, font=f, fill=(255, 255, 255, al), anchor='mm')
    return im
def shot2(t, i):
    a = plate(t, i); w = ease((t - 10.2) / 1.1); im = Image.fromarray(grade(scrim(a, 1220 + 50 * w, 1430 + 20 * w, .84 - .04 * w), i)).convert('RGBA')
    if t >= T3:
        small(im, 'Stay for 10 seconds', Y1, T3, t, .12)
        if t >= T3 + .55: big(im, [('and let me ', None), ('explain.', ACC)], Y2, T3 + .55, t)
    elif t >= 10.6:
        small(im, "That's where it belongs.", Y1, 10.6, t, .08, 56)
        if t >= 11.1: big(im, [('Keep ', None), ('this one.', ACC)], Y2 + 8, 11.1, t, 118)
    elif t < HIT:
        if t > T1 + .05: small(im, "You've been waiting for it to fall", Y1, T1 + .05, t, .06, 48)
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
