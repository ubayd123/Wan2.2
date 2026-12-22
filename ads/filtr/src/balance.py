"""No-talk hook #3: filttr inhaler balancing on its tip on a knife edge, wobbling; never falls."""
import sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter
import tension as T
from tension import W, H, FPS, XX, YY, ease, eout, F, FB, ACC, finish, backdrop, inhaler, shot3, endcard, T1, T2, T3, TX, TEND
from press import big, small

EDGE, PX = 1200, 540
def theta(t):
    """lean in degrees: growing wobble, then one long slow lean right before the cut; tiny wobble after."""
    if t < T1:
        u = t / T1; a = 1.2 + 5.5 * u ** 2; th = a * math.sin(2 * math.pi * .85 * t)
        lean = 9.5 * ease((t - 5.9) / 1.5) if t > 5.9 else 0
        w = ease((t - 5.6) / .5); return th * (1 - w) + lean * w + .3 * math.sin(t * 7)
    k = t - T1; return 9.5 - 2.5 * eout(k / 2.5) + 2.2 * math.sin(2 * math.pi * .45 * k + 1.6) * eout(k / 1.5)
def knife(img, wx, wy):
    e = np.where(wx < 330, EDGE + 220 * np.clip((330 - wx) / 210, 0, 1) ** 2, EDGE)            # edge line, curving down to the tip
    sp = np.where(wx < 200, EDGE + 220 + 20 * np.clip((wx - 120) / 80, 0, 1), EDGE + 240)        # spine
    m = (wx >= 120) & (wx <= 860) & (wy >= e) & (wy <= sp)
    if m.any():
        v = wy - e
        b = .16 + .10 * np.sin(wx * .006 + 1) + .9 * np.exp(-(v / 2.2) ** 2) + .38 * (v < 46) * (1 - v / 46) + .05 * np.sin(wy * 2.1 + wx * .01)
        b = b + .35 * np.exp(-((v - 46) / 1.6) ** 2)                                             # grind line
        img = np.where(m[..., None], b[..., None] * np.array([.88, .92, 1.], np.float32), img)
    hm = (wx > 860) & (wx < 1100) & (wy >= EDGE + 30) & (wy <= EDGE + 240)
    if hm.any():
        v = (wy - EDGE - 30) / 210; hb = .09 + .05 * np.sin(wx * .05) * np.sin(wy * .02) + .22 * np.exp(-((v - .22) / .07) ** 2)
        for rx in (920, 1000):
            hb = hb + .7 * np.exp(-(((wx - rx) / 13) ** 2 + ((wy - EDGE - 135) / 13) ** 2) ** 4) * (.6 + .4 * np.clip((EDGE + 135 - wy) / 13, -1, 1))
        img = np.where(hm[..., None], hb[..., None] * np.array([1., .78, .6], np.float32), img)
    return img
def draw(wx, wy, th, base):
    img = knife(base, wx, wy)
    a = math.radians(th); c, s = math.cos(a), math.sin(a)
    rx = PX + (wx - PX) * c + (wy - EDGE) * s; ry = EDGE - (wx - PX) * s + (wy - EDGE) * c     # rotate into the inhaler's frame about the contact point
    img, _ = inhaler(img, rx, ry, 1, PX, EDGE, 62, 26, 1000)
    glint = np.exp(-(((wx - PX - math.sin(a) * 0) / 14) ** 2 + ((wy - EDGE) / 5) ** 2))[..., None] * .9
    return img + glint

def shot1(t, i):
    u = t / T1; s = 1 + .3 * ease(u) ** 1.2; cx, cy = 540, 960
    wx = cx + (XX - 540) / s; wy = cy + (YY - 960) / s
    img = draw(wx, wy, theta(t), backdrop(s, 900))
    im = Image.fromarray(finish(img, i)).convert('RGBA'); d = ImageDraw.Draw(im, 'RGBA')
    for x, y, r, sp in T.DUST:
        yy = (y - t * sp) % H; xx = x + 6 * math.sin(t * .7 + x); a = int(40 + 30 * math.sin(t * 2 + y))
        d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(255, 245, 230, a))
    if t > .3: small(im, 'If it falls,', 170, .3, t, .12, 60)
    if t > .65: small(im, 'you have to keep watching.', 250, .65, t, .1, 60)
    if t > T1 - .9:
        q = (t - (T1 - .9)) / .2; a = int(255 * min(1, q)); gx, gy = 540, 960 + (EDGE - cy) * s
        for (bx, by, sx, sy) in ((gx - 90, gy - 70, 1, 1), (gx + 90, gy - 70, -1, 1), (gx - 90, gy + 40, 1, -1), (gx + 90, gy + 40, -1, -1)):
            d.line([(bx, by + sy * 28), (bx, by), (bx + sx * 28, by)], fill=(255, 255, 255, a), width=4)
        f = F(30, FB); txt = '0.4° from falling'; tw = f.getlength(txt); py = gy + 100
        d.rounded_rectangle((gx - tw / 2 - 18, py - 24, gx + tw / 2 + 18, py + 24), 24, fill=ACC + (int(a * .95),)); d.text((gx, py), txt, font=f, fill=(255, 255, 255, a), anchor='mm')
    return im.convert('RGB')

def shot2(t, i):
    k = t - T1; u = k / (T2 - T1); s = 2.6 + .2 * u; cx, cy = 540, EDGE
    wx = cx + (XX - 540) / s; wy = cy + (YY - 760) / s
    img = draw(wx, wy, theta(t), backdrop(s, 700) * 1.4)
    im = Image.fromarray(finish(img, i, .35)).convert('RGBA'); Y1, Y2 = 1430, 1540
    if t >= T3:
        small(im, 'Stay for 10 seconds', Y1, T3, t, .12)
        if t >= T3 + .55: big(im, [('and let me ', None), ('explain.', ACC)], Y2, T3 + .55, t)
    elif k >= 2.3:
        small(im, 'Just like you keep waiting for', Y1, T1 + 2.3, t, .1)
        if k >= 2.75: big(im, [('the right time ', None), ('to quit.', ACC)], Y2, T1 + 2.75, t, 84)
    else:
        if k > .05: small(im, "You've been waiting for it to fall", Y1, T1 + .05, t, .07, 46)
        if t >= 8.0: big(im, [('for ', None), ('8' if t < 9.0 else f'{t:.1f}', ACC), (' seconds.', None)], Y2, 8.0, t)
    return im.convert('RGB')

if __name__ == '__main__':
    out = f'balance_{T.VAR}_v.mp4'; N = int(TEND * FPS)
    pick = lambda t, i: shot1(t, i) if t < T1 else shot2(t, i) if t < T2 else shot3(t, i) if t < TX else endcard(t)
    only = [float(x) for x in sys.argv[2:]]
    if only:
        for x in only: pick(x, 0).save(f'bf_{x}.png')
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(np.asarray(pick(i / FPS, i).convert('RGB')).tobytes())
    p.stdin.close(); p.wait(); print('done', out)
