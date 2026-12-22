"""No-talk 'tension' reel: filttr inhaler creeps toward a needle point, cut to macro + 'you just watched' counter, end card."""
import sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/tmp/claude-0/s/980674709195/scratchpad/casefile'); sys.path.insert(0, '/tmp/claude-0/s/980674709195/scratchpad/filtr')
import cf as Cf
from cf import F, FB, header2, pill, cached
W, H, FPS = 1080, 1920, 30
VAR = sys.argv[1] if len(sys.argv) > 1 else 'energy'
BODY = np.array((.86, .40, .10) if VAR == 'energy' else (.50, .16, .80), np.float32)
ACC = (255, 120, 40) if VAR == 'energy' else (190, 110, 255)
T1, T2, TEND = 7.6, 15.4, 18.4
T3 = 12.2
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
L = np.array([-.45, -.55, .70]); L /= np.linalg.norm(L); Hh = L + np.array([0, 0, 1.]); Hh /= np.linalg.norm(Hh)
def ease(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def eout(x): x = min(1., max(0., x)); return 1 - (1 - x) ** 3

def inhaler(img, wx, wy, s, ax, tip, R, rc, length):
    """tip-down capsule-ish cylinder. wx, wy are world coords of pixels; returns updated img."""
    d = wy - (tip - length); d = tip - wy                   # distance up from the tip
    inside_len = (d >= 0) & (d <= length)
    a = np.clip((rc - d) / rc, 0, 1); r = np.where(d < rc, R - rc + rc * np.sqrt(np.clip(1 - a * a, 0, 1)), R)
    dx = wx - ax; m = inside_len & (np.abs(dx) < r)
    if not m.any(): return img, m
    u = np.where(m, dx / np.maximum(r, 1e-3), 0); ca = np.sqrt(np.clip(1 - a * a, 0, 1)); uz = np.sqrt(np.clip(1 - u * u, 0, 1))
    n = np.stack([u * ca, a, uz * ca], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-6   # +y = down in image, tip normal points down
    nl = np.stack([n[..., 0], -n[..., 1], n[..., 2]], -1)  # convert to y-up for lighting
    dif = np.clip(nl @ L, 0, 1); spec = np.clip(nl @ Hh, 0, 1) ** 70; rim = (1 - n[..., 2]) ** 3
    f = d / length                                            # 0 at tip (white cap) -> 1 at top
    g = np.clip((f - .26) / .30, 0, 1) ** 1.2
    alb = (1 - g)[..., None] * np.array([.93, .93, .92], np.float32) + g[..., None] * BODY
    seam = np.exp(-((f - .255) * length / 2.2) ** 2)[..., None] * .55
    col = alb * (.10 + .95 * dif[..., None]) * (1 - seam) + spec[..., None] * .9 + rim[..., None] * np.array([.25, .2, .18]) * .6
    img = np.where(m[..., None], col, img); return img, m

def needle(img, wx, wy, ax, apex, Rn, cone, steel_split=False):
    d = wy - apex; r = np.where(d < cone, Rn * np.clip(d / cone, 0, 1), Rn); dx = wx - ax; m = (d >= 0) & (np.abs(dx) < r)
    if not m.any(): return img
    u = np.where(m, dx / np.maximum(r, 1e-3), 0)
    if steel_split:                                           # big macro blade-like cone: hard two-tone like a lit bevel
        base = np.where(u < .08, .92 - .25 * (u + 1) / 1.08, .10 + .12 * (1 - u)); edge = np.exp(-((u - .08) / .02) ** 2) * .5
        col = (base + edge)[..., None] * np.array([1, 1, 1.02], np.float32)
    else:
        env = .25 + .55 * np.exp(-((u + .35) / .18) ** 2) + .9 * np.exp(-((u - .45) / .08) ** 2) + .15 * (1 - u * u)
        col = env[..., None] * np.array([.86, .88, .92], np.float32)
    tipglow = np.exp(-(d / 6) ** 2)[..., None] * .4
    return np.where(m[..., None], col + tipglow, img)

def backdrop(s, cy):
    r = np.hypot((XX - 540) / 900, (YY - cy) / 1300); return (np.clip(.065 - .06 * r, 0, None))[..., None] * np.array([1, .95, .9], np.float32)
G = np.random.default_rng(3); GRN = [G.normal(0, .012, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
def finish(img, i, vig=.45):
    v = 1 - vig * (np.hypot((XX - 540) / 760, (YY - 960) / 1200) ** 2); img = img * np.clip(v, .2, 1)[..., None]
    bl = np.asarray(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(10)).resize((W, H))).astype(np.float32) / 255
    img = img + .25 * np.maximum(bl - .35, 0)
    g = np.asarray(Image.fromarray(GRN[i % 6]).resize((W, H))); img = img + g[..., None]
    return (np.clip(img, 0, 1) ** (1 / 1.05) * 255).astype(np.uint8)

DUST = [(G.uniform(0, W), G.uniform(0, H), G.uniform(.5, 2), G.uniform(5, 25)) for _ in range(70)]
def shot1(t, i):
    u = t / T1; s = 1 + .42 * ease(u) ** 1.2; cx, cy = 540, 960
    wx = cx + (XX - cx) / s; wy = cy + (YY - cy) / s
    img = backdrop(s, 980)
    tip = 560 + (930 - 560) * eout(u ** .9)                   # creeps in, slower and slower
    img = needle(img, wx, wy, 540, 975, 11, 85)
    img, _ = inhaler(img, wx, wy, s, 540, tip, 66, 26, 1240)
    im = Image.fromarray(finish(img, i)); d = ImageDraw.Draw(im, 'RGBA')
    for x, y, r, sp in DUST:
        yy = (y - t * sp) % H; xx = x + 6 * math.sin(t * .7 + x); a = int(40 + 30 * math.sin(t * 2 + y))
        d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(255, 245, 230, a))
    if t > T1 - .75:                                           # HUD: 1 frame to impact
        q = (t - (T1 - .75)) / .2; a = int(255 * min(1, q)); gx = cx + (540 - cx) * s; gy0 = cy + (tip - cy) * s; gy1 = cy + (975 - cy) * s
        for (bx, by, sx, sy) in ((gx - 80, gy0 - 30, 1, 1), (gx + 80, gy0 - 30, -1, 1), (gx - 80, gy1 + 50, 1, -1), (gx + 80, gy1 + 50, -1, -1)):
            d.line([(bx, by + sy * 28), (bx, by), (bx + sx * 28, by)], fill=(255, 255, 255, a), width=4)
        f = F(30, FB); txt = '1 frame to impact'; tw = f.getlength(txt); py = gy0 - 90
        d.rounded_rectangle((gx - tw / 2 - 18, py - 24, gx + tw / 2 + 18, py + 24), 24, fill=ACC + (int(a * .95),)); d.text((gx, py), txt, font=f, fill=(255, 255, 255, a), anchor='mm')
    return im

def shot2(t, i):
    k = t - T1; u = k / (T2 - T1); cx, cy = 540, 960; s = 1 + .06 * u
    wx = cx + (XX - cx) / s; wy = cy + (YY - cy) / s
    img = backdrop(s, 900) * 1.6
    tip = 905 + 22 * eout(u); apex = 1215 - 18 * eout(u)
    img = needle(img, wx, wy, 520, apex, 420, 760, steel_split=True)
    img, _ = inhaler(img, wx, wy, s, 540, tip, 640, 230, 1250)
    im = Image.fromarray(finish(img, i, .35)).convert('RGBA'); d = ImageDraw.Draw(im)
    def put(txt, y, size, col, a=1.):
        f = F(size, FB); sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((540, y), txt, font=f, fill=(0, 0, 0, int(200 * a)), anchor='mm')
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8))); ImageDraw.Draw(im).text((540, y), txt, font=f, fill=col + (int(255 * a),), anchor='mm')
    l1 = 'You just watched an inhaler' if VAR == 'energy' else 'You just watched an inhaler'
    words = l1.split(); n = min(len(words), int(max(0, k - .05) / .07) + 1) if k > .05 else 0
    first = k < 2.3
    if first and n: put(' '.join(words[:n]), 1040, 50, (255, 255, 255))
    if T3 <= t:
        w3 = 'Stay for 10 seconds'.split(); m = min(len(w3), int((t - T3) / .12) + 1); put(' '.join(w3[:m]), 1040, 50, (255, 255, 255))
        if t >= T3 + .55:
            f = F(96, FB); a1, a2 = 'and let me ', 'explain.'; x0 = 540 - (f.getlength(a1) + f.getlength(a2)) / 2; pop = 1 + .25 * max(0, 1 - (t - T3 - .55) / .12)
            sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh); sd.text((x0, 1135), a1, font=f, fill=(255, 255, 255, 255), anchor='lm'); sd.text((x0 + f.getlength(a1), 1135), a2, font=f, fill=ACC + (255,), anchor='lm')
            if pop > 1: sh = sh.resize((int(W * pop), int(H * pop))).crop((int((W * pop - W) / 2), int((1135 * pop - 1135)), int((W * pop - W) / 2) + W, int((1135 * pop - 1135)) + H))
            shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); shadow.paste((0, 0, 0, 190), mask=sh.split()[3]); im.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(9))); im.alpha_composite(sh)
        return im.convert('RGB')
    if k >= 2.3:
        w2 = "And you're still watching.".split(); m = min(len(w2), int((k - 2.3) / .16) + 1); put(' '.join(w2[:m]), 1040, 50, (255, 255, 255))
    if t >= 8.0:
        lab = '8' if t < 9.0 else f'{t:.1f}'
        f = F(96, FB); pre, post = 'for ', ' seconds.'; wpre, wnum, wpost = f.getlength(pre), f.getlength(lab), f.getlength(post); x0 = 540 - (wpre + wnum + wpost) / 2
        pop = 1 + .25 * max(0, 1 - (t - 8.0) / .12)
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        for txt, x, c in ((pre, x0, (255, 255, 255)), (lab, x0 + wpre, ACC), (post, x0 + wpre + wnum, (255, 255, 255))): sd.text((x, 1135), txt, font=f, fill=c + (255,), anchor='lm')
        if pop > 1: sh = sh.resize((int(W * pop), int(H * pop))).crop((int((W * pop - W) / 2), int((1135 * pop - 1135)), int((W * pop - W) / 2) + W, int((1135 * pop - 1135)) + H))
        shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); shadow.paste((0, 0, 0, 190), mask=sh.split()[3]); im.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(9))); im.alpha_composite(sh)
    return im.convert('RGB')

def endcard(t):
    im = cached('end', Cf.end_static).copy(); k = t - T2
    header2(im, k - .2, disclaimer=False); pill(im, k - .75, 'ZERO NICOTINE. ZERO SMOKE.', cy=600)
    a = np.asarray(im.convert('RGB')).astype(np.float32); fl = max(0., 1 - k / .2) ** 1.5; a = a * (1 - fl) + 255 * fl
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

if __name__ == '__main__':
    out = f'tension_{VAR}_v.mp4'; N = int(TEND * FPS)
    only = [float(x) for x in sys.argv[2:]]
    if only:
        for x in only:
            t = x; im = shot1(t, 0) if t < T1 else shot2(t, 0) if t < T2 else endcard(t); im.save(f'tf_{x}.png')
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(N):
        t = i / FPS; im = shot1(t, i) if t < T1 else shot2(t, i) if t < T2 else endcard(t)
        p.stdin.write(np.asarray(im.convert('RGB')).tobytes())
    p.stdin.close(); p.wait(); print('done', out)
