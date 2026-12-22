"""Grade + captions + tag over the 3D frames, then the shared explain screens and end card.  usage: comp.py FRAMEDIR OUT.mp4 [at T ...] | comp.py FRAMEDIR OUT.mp4 seg I N"""
import os, sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
A = sys.argv[:]; sys.argv = ['x', 'energy']; sys.path.insert(0, '../ref6'); sys.path.insert(0, 'ref6')
import tension as T, domsim as D
from tension import W, H, FPS, ACC, F, FB, finish, shot3, endcard, ease, YY
from press import big, small
sys.argv = A; DIR, OUT = A[1], A[2]; T1, T2, T3, TX, TEND, HIT = D.T1, D.T2, D.T3, D.TX, D.TEND, D.THIT; HOLD = 11.7
Y1, Y2 = 1410, 1515; _still = {}
def load(f):
    a = cv2.imread(f, -1)[..., ::-1].astype(np.float32) / 65535
    return a if a.shape[:2] == (H, W) else cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1)
def plate(t, i):
    if t < HOLD - 1e-6:
        f = f'{DIR}/{i:05d}.png'
        while not os.path.exists(f) and i > 0: i -= 1; f = f'{DIR}/{i:05d}.png'       # (draft previews skip frames)
        a = load(f)
    else:                                                                              # slow push-in on the hero still
        if 's' not in _still: q = cv2.imread(f'{DIR}/still.png', -1); _still['s'] = q[..., ::-1].astype(np.float32) / 65535
        q = _still['s']; k = (t - HOLD) / (T2 - HOLD); z = 1 + .085 * (k * k * (2 - k)); s = W / q.shape[1] * z; cx, cy = 735, 760
        M = np.float32([[s, 0, cx - cx / W * q.shape[1] * s], [0, s, cy - cy / H * q.shape[0] * s]]); a = cv2.warpAffine(q, M, (W, H), flags=cv2.INTER_AREA if s < .8 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1)
    k = t - HIT
    if 0 <= k < .45:                                                                    # the hit shakes the frame
        g = math.exp(-k / .085); M = np.float32([[1.022, 0, -.011 * W + 13 * g * math.sin(k * 95 + 1.4)], [0, 1.022, -.011 * H + 9 * g * math.sin(k * 121)]]); a = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1); a = a + .10 * g * a
    return a
_V = np.clip(1 - .20 * (np.hypot((T.XX - 540) / 760, (YY - 960) / 1200) ** 2), .2, 1)[..., None]; _g = np.random.default_rng(8); _G = [_g.normal(0, .0042, (H, W, 1)).astype(np.float32) for _ in range(5)]
def grade(a, i):
    """light finish for the 3D plates: vignette, soft glow off the brightest parts, just enough grain to stop banding."""
    a = np.clip(a * _V, 0, 1.2); s = cv2.resize(np.maximum(a - .55, 0), (W // 4, H // 4), interpolation=cv2.INTER_AREA); s = cv2.GaussianBlur(s, (0, 0), 7) + .6 * cv2.GaussianBlur(s, (0, 0), 24)
    a = a + .24 * cv2.resize(s, (W, H), interpolation=cv2.INTER_LINEAR); l = a.mean(-1, keepdims=True); a = l + (a - l) * 1.06 + _G[i % 5]
    return (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
def scrim(a, y0, y1, amt):
    u = np.clip((YY - y0) / (y1 - y0), 0, 1); u = u * u * (3 - 2 * u); return a * (1 - amt * u)[..., None]
def shot1(t, i):
    im = Image.fromarray(grade(plate(t, i), i)).convert('RGBA'); a = 1 - ease((t - 5.0) / .3)
    if a > 0:
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); big(lay, [('Watch the ', None), ('last one.', ACC)], 222, -1., t, 98)
        if a < 1: lay.putalpha(lay.split()[3].point(lambda v: int(v * a)))
        im.alpha_composite(lay)
    if t > T1 - .75:
        q = (t - (T1 - .75)) / .2; al = int(255 * min(1, q)); d = ImageDraw.Draw(im, 'RGBA'); th = D.angles(t)[D.N - 1]
        gx, gy = D.project((-.72, 0, 7.45), t, 1); gx -= 14; R = 104
        for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            bx, by = gx - sx * R, gy - sy * R; d.line([(bx, by + sy * 32), (bx, by), (bx + sx * 32, by)], fill=(255, 255, 255, al), width=5, joint='curve')
        f = F(34, FB); s = '1 frame to impact'; tw = f.getlength(s); py = gy - R - 62; px = min(gx, W - 60 - tw / 2)
        d.rounded_rectangle((px - tw / 2 - 22, py - 29, px + tw / 2 + 22, py + 29), 29, fill=ACC + (int(al * .97),)); d.text((px, py), s, font=f, fill=(255, 255, 255, al), anchor='mm')
    return im
def shot2(t, i):
    w = ease((t - 10.2) / 1.1); a = scrim(plate(t, i), 1130 + 130 * w, 1400 + 60 * w, .90 - .22 * w); im = Image.fromarray(grade(a, i)).convert('RGBA')
    if t >= T3:
        small(im, 'Stay for 10 seconds', Y1, T3, t, .12)
        if t >= T3 + .55: big(im, [('and let me ', None), ('explain.', ACC)], Y2, T3 + .55, t)
    elif t >= 10.0:
        small(im, 'Every one of them falls.', Y1, 10.0, t, .1, 52)
        if t >= 10.75: big(im, [('Except ', None), ('this one.', ACC)], Y2, 10.75, t, 108)
    elif t < HIT:
        if t > T1 + .05: small(im, "You've been watching the last one", Y1, T1 + .05, t, .07, 48)
        if t >= 8.0: big(im, [('for ', None), ('8' if t < 9.0 else f'{t:.1f}', ACC), (' seconds.', None)], Y2, 8.0, t)
    return im
def frame(i):
    t = i / FPS; return (shot1(t, i) if t < T1 - 1e-6 else shot2(t, i) if t < T2 - 1e-6 else shot3(t, i) if t < TX - 1e-6 else endcard(t)).convert('RGB')
if __name__ == '__main__':
    if A[3] == 'at':
        ims = [frame(round(float(x) * FPS)) for x in A[4:]]; w = 1080 * 3 // 11 if len(ims) > 5 else 400
        c = Image.new('RGB', (w * len(ims), w * 16 // 9)); [c.paste(m.resize((w, w * 16 // 9), Image.LANCZOS), (k * w, 0)) for k, m in enumerate(ims)]; c.save(OUT)
    else:
        n, tot = int(A[4]), int(A[5]); N = round(TEND * FPS); a, b = N * n // tot, N * (n + 1) // tot
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-threads', '2', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', OUT], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(np.asarray(frame(i)).tobytes())
        p.stdin.close(); p.wait(); print('done', OUT, a, b)
