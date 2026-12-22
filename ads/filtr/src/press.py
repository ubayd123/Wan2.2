"""No-talk hook #2: hydraulic press creeps down on a disposable vape, cut to macro + counter, explain screens, end card."""
import sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter
import tension as T
from tension import W, H, FPS, XX, YY, ease, eout, F, FB, ACC, finish, backdrop, shot3, endcard, T1, T2, T3, TX, TEND

def chrome(u):
    return .12 + .65 * np.exp(-((u + .45) / .16) ** 2) + .55 * np.exp(-((u - .55) / .06) ** 2) + .12 * (1 - u * u)
def paint(img, m, col):
    return np.where(m[..., None], col, img)

ANV_TOP, VTOP, VBOT, VX0, VX1 = 1180, 1070, 1180, 250, 830
def scene(wx, wy, P, base):
    img = base
    # guide posts
    for x0, x1 in ((70, 118), (962, 1010)):
        m = (wx >= x0) & (wx <= x1) & (wy < 1500); u = (wx - x0) / (x1 - x0) * 2 - 1
        img = paint(img, m, (chrome(u) * .8)[..., None] * np.array([.86, .88, .92], np.float32))
    # anvil (blackened steel), bright top edge
    m = (wx >= 120) & (wx <= 960) & (wy >= ANV_TOP) & (wy <= 1560)
    v = (wy - ANV_TOP); sh = .07 + .10 * np.exp(-v / 40) + .55 * np.exp(-(v / 3) ** 2)
    img = paint(img, m, sh[..., None] * np.array([.9, .92, 1], np.float32))
    # vape: horizontal rounded body, mouthpiece left, gradient pink->cyan
    cy, R = (VTOP + VBOT) / 2, (VBOT - VTOP) / 2; rc = 34
    dxl = np.maximum(0, (VX0 + rc) - wx); dxr = np.maximum(0, wx - (VX1 - rc)); dx = np.maximum(dxl, dxr)
    rr = np.where(dx > 0, R - rc + np.sqrt(np.clip(rc * rc - dx * dx, 0, None)), R)
    m = (wx >= VX0) & (wx <= VX1) & (np.abs(wy - cy) <= rr)
    if m.any():
        v = np.clip((wy - cy) / R, -1, 1); shade = .22 + .78 * np.sqrt(np.clip(1 - v * v, 0, 1)) * (.65 - .35 * v)
        spec = .75 * np.exp(-((v + .55) / .09) ** 2)
        f = np.clip((wx - VX0) / (VX1 - VX0), 0, 1)[..., None]
        col = (1 - f) * np.array([1., .22, .62], np.float32) + f * np.array([.15, .78, 1.], np.float32)
        mp = (wx < VX0 + 95)[..., None]; col = np.where(mp, np.array([.16, .16, .18], np.float32), col)
        seam = np.exp(-((wx - (VX0 + 95)) / 2.5) ** 2)[..., None] * .7
        c = col * shade[..., None] * (1 - seam) + spec[..., None]
        led = np.exp(-(((wx - (VX1 - 40)) / 9) ** 2 + ((wy - cy) / 9) ** 2))[..., None] * np.array([.3, .9, 1.4], np.float32)
        img = paint(img, m, c + led)
    # piston + plate
    pt = P - 170
    m = (wx >= 465) & (wx <= 615) & (wy < pt); u = (wx - 465) / 150 * 2 - 1
    img = paint(img, m, chrome(u)[..., None] * np.array([.85, .87, .9], np.float32))
    m = (wx >= 110) & (wx <= 970) & (wy >= pt) & (wy <= P)
    if m.any():
        v = (wy - pt) / 170; brush = .035 * np.sin(wy * 1.7 + 4 * np.sin(wy * .05)) + .02 * np.sin(wx * .03)
        b = .20 + .35 * (1 - v) ** 2 + .45 * np.exp(-((v - .18) / .05) ** 2) + brush
        b = b + .9 * np.exp(-((P - wy) / 2.5) ** 2) - .12 * np.exp(-((P - 8 - wy) / 4) ** 2)
        img = paint(img, m, b[..., None] * np.array([.88, .9, .95], np.float32))
        sh = (wy > P) & (wy < P + 60) & (wx > 110) & (wx < 970)    # soft shadow cast below the plate
        img = np.where(sh[..., None], img * (1 - .5 * np.exp(-(wy - P) / 25))[..., None], img)
    return img

def plate_y1(t):  # shot 1: slow, slower and slower
    return 420 + (1060 - 420) * eout((t / T1) ** .85)

def shot1(t, i):
    u = t / T1; s = 1 + .38 * ease(u) ** 1.2; cx, cy = 540, 1060
    sy = 960 + (1060 - 960) * ease(u)
    j = .8 * u ** 3 * math.sin(t * 61); wx = cx + (XX - 540) / s + j; wy = cy + (YY - sy) / s
    P = plate_y1(t); img = scene(wx, wy, P, backdrop(s, 1000))
    im = Image.fromarray(finish(img, i)); d = ImageDraw.Draw(im, 'RGBA')
    for x, y, r, sp in T.DUST:
        yy = (y - t * sp) % H; xx = x + 6 * math.sin(t * .7 + x); a = int(40 + 30 * math.sin(t * 2 + y))
        d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(255, 245, 230, a))
    if t > T1 - .75:
        q = (t - (T1 - .75)) / .2; a = int(255 * min(1, q)); toS = lambda wxv, wyv: (540 + (wxv - cx) * s, sy + (wyv - cy) * s)
        (lx, gy0), (rx, gy1) = toS(VX0 - 20, P - 40), toS(VX1 + 20, VTOP + 40)
        for (bx, by, sx, sy_) in ((lx, gy0, 1, 1), (rx, gy0, -1, 1), (lx, gy1, 1, -1), (rx, gy1, -1, -1)):
            d.line([(bx, by + sy_ * 30), (bx, by), (bx + sx * 30, by)], fill=(255, 255, 255, a), width=4)
        f = F(30, FB); txt = '1 frame to impact'; tw = f.getlength(txt); py = gy0 - 60
        d.rounded_rectangle((540 - tw / 2 - 18, py - 24, 540 + tw / 2 + 18, py + 24), 24, fill=ACC + (int(a * .95),)); d.text((540, py), txt, font=f, fill=(255, 255, 255, a), anchor='mm')
    return im

def big(im, parts, y, t0, t, size=96):
    f = F(size, FB); ws = [f.getlength(p) for p, _ in parts]; x = 540 - sum(ws) / 2
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    for (p, c), w in zip(parts, ws): sd.text((x, y), p, font=f, fill=(c or (255, 255, 255)) + (255,), anchor='lm'); x += w
    pop = 1 + .25 * max(0, 1 - (t - t0) / .12)
    if pop > 1: sh = sh.resize((int(W * pop), int(H * pop))).crop((int((W * pop - W) / 2), int(y * pop - y), int((W * pop - W) / 2) + W, int(y * pop - y) + H))
    shd = Image.new('RGBA', (W, H), (0, 0, 0, 0)); shd.paste((0, 0, 0, 200), mask=sh.split()[3]); im.alpha_composite(shd.filter(ImageFilter.GaussianBlur(9))); im.alpha_composite(sh)
def small(im, text, y, t0, t, dt=.09, size=48):
    w = text.split(); n = min(len(w), int(max(0, t - t0) / dt) + 1); T.txt(im, ' '.join(w[:n]), 540, y, size, None, 1.)

def shot2(t, i):
    k = t - T1; u = k / (T2 - T1); s = 1.78 + .12 * u; cx, cy = 540, 1090
    P = 1060 + 5 * eout(u); j = .6 * math.sin(t * 53) * (1 + u)
    wx = cx + (XX - 540) / s + j * .3; wy = cy + (YY - 800) / s
    img = scene(wx, wy, P, backdrop(s, 800) * 1.4)
    im = Image.fromarray(finish(img, i, .35)).convert('RGBA'); Y1, Y2 = 1440, 1550
    if t >= T3:
        small(im, 'Stay for 10 seconds', Y1, T3, t, .12)
        if t >= T3 + .55: big(im, [('and let me ', None), ('explain.', ACC)], Y2, T3 + .55, t)
    elif k >= 2.3:
        small(im, "Imagine what it's doing", Y1, T1 + 2.3, t, .12)
        if k >= 2.75: big(im, [('to ', None), ('your lungs.', ACC)], Y2, T1 + 2.75, t)
    else:
        if k > .05: small(im, 'You waited to watch a vape get crushed', Y1, T1 + .05, t, .07, 44)
        if t >= 8.0: big(im, [('for ', None), ('8' if t < 9.0 else f'{t:.1f}', ACC), (' seconds.', None)], Y2, 8.0, t)
    return im.convert('RGB')

if __name__ == '__main__':
    out = f'press_{T.VAR}_v.mp4'; N = int(TEND * FPS)
    pick = lambda t, i: shot1(t, i) if t < T1 else shot2(t, i) if t < T2 else shot3(t, i) if t < TX else endcard(t)
    only = [float(x) for x in sys.argv[2:]]
    if only:
        for x in only: pick(x, 0).save(f'pf_{x}.png')
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(np.asarray(pick(i / FPS, i).convert('RGB')).tobytes())
    p.stdin.close(); p.wait(); print('done', out)
