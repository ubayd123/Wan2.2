"""Minimal glowing stick-figure explainer for filttr: black void, lit ground line, glass/blocks, one spaced keyword per scene."""
import sys, os, math, json, random
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.dirname(HERE)
sys.path.insert(0, f'{SP}/casefile'); sys.path.insert(0, HERE)
import cf as Cf
from cf import W, H, FPS, F, FB, MB, ease, MINT, RED, text_sprite, glow_sprite, put, cached, header2, pill
from cfg import VIDEOS
NAME = sys.argv[1]; D = f'{HERE}/{NAME}'; OUT = f'{D}/frames'
VJ = json.load(open(f'{D}/voice.json')); LN = VJ['lines']
T_END = LN[-1]['v_end'] + .35; END = T_END + 3.0; N = int(round(END * FPS))
HITS = [(l['v_start'], 1.) for l in LN] + [(l['v_words'][j]['s'], .9) for l in LN for j in l.get('emph', [])] + [(T_END, 1.3)]
S0 = [l['v_start'] - .05 for l in LN] + [T_END]
GY = 1240; WH = (255, 255, 255); ORG = (255, 140, 40)
def wt(i, j): return LN[i]['v_words'][min(j, len(LN[i]['v_words']) - 1)]['s']
def eo(x): return ease(max(0., min(1., x)))

# ------------------------------------------------------------------ primitives
def figure(d, x, gy, s=1., arm='down', lean=0., walk=None, a=255, th=0.):
    w = max(2, int(9 * s)); c = WH + (a,)
    hip = (x, gy - 130 * s); neck = (x + lean * 45 * s, gy - 232 * s); head = (x + lean * 62 * s, gy - 272 * s)
    sw = 0. if walk is None else math.sin(walk) * 34 * s
    d.line([hip, (x - 26 * s + sw, gy)], fill=c, width=w); d.line([hip, (x + 26 * s - sw, gy)], fill=c, width=w)
    d.line([hip, neck], fill=c, width=w)
    sh = (neck[0] - lean * 6 * s, neck[1] + 14 * s)
    if arm == 'down': hands = [(sh[0] - 30 * s, hip[1] + 6 * s), (sh[0] + 30 * s, hip[1] + 6 * s)]
    elif arm == 'hold': hands = [(sh[0] - 30 * s, hip[1] + 6 * s), (sh[0] + 52 * s, sh[1] + 52 * s)]
    elif arm == 'up': hands = [(sh[0] - 30 * s, hip[1] + 6 * s), (sh[0] + 46 * s, sh[1] - 70 * s)]
    else:                                                  # throw: th 0 -> 1 swings the arm from back to forward-up
        ang = math.radians(200 - 150 * th); hands = [(sh[0] - 30 * s, hip[1] + 6 * s), (sh[0] + 95 * s * math.cos(ang), sh[1] - 95 * s * math.sin(ang))]
    for hnd in hands: d.line([sh, hnd], fill=c, width=w)
    r = 31 * s; d.ellipse((head[0] - r, head[1] - r, head[0] + r, head[1] + r), fill=c)
    return hands[1], neck, hip
def device(d, x, y, s=1., col=WH, a=255, label=None):
    d.rounded_rectangle((x - 9 * s, y - 40 * s, x + 9 * s, y + 30 * s), 6 * s, outline=col + (a,), width=max(2, int(4 * s)), fill=col + (int(a * .35),))
def panel(d, x0, y0, x1, y1, a=1.):
    d.rounded_rectangle((x0, y0, x1, y1), 6, outline=WH + (int(190 * a),), width=3, fill=(255, 255, 255, int(16 * a)))
    d.line((x0 + (x1 - x0) * .62, y0 + 4, x0 + (x1 - x0) * .2, y1 - 4), fill=(255, 255, 255, int(18 * a)), width=40)
def block(d, x0, y0, x1, y1, a=1., col=WH):
    d.rounded_rectangle((x0, y0, x1, y1), 4, outline=col + (int(170 * a),), width=2, fill=col + (int(22 * a),))
def ground(d, x0=0, x1=W, a=1.):
    d.line((x0, GY, x1, GY), fill=(255, 255, 255, int(120 * a)), width=2)
def keyword(im, txt, q):
    if q < .15: return
    a = eo((q - .15) / .25); spr = cached(('kw', txt), lambda: text_sprite(' '.join(txt).replace('   ', '    '), 36, MB, (215, 215, 215), pad=8))
    put(im, spr, W / 2, GY + 120, 1., a)

# ------------------------------------------------------------------ scenes (art drawn on RGBA layer; glow added at compose)
def crack(d, cx, cy, a):
    rng = random.Random(7)
    for j in range(11):
        ang = j * 2 * math.pi / 11 + rng.uniform(-.25, .25); x, y = cx, cy; pts = [(x, y)]
        for _ in range(rng.randint(3, 6)):
            ang += rng.uniform(-.4, .4); L = rng.uniform(40, 120); x += L * math.cos(ang); y += L * math.sin(ang); pts.append((x, y))
        d.line(pts, fill=(255, 255, 255, int(200 * a)), width=3)
def sc0(im, d, q, T, i):                                   # STRESS monolith
    ground(d); figure(d, 270, GY, 1.)
    hgt = 820 * eo(q / .45); panel(d, 470, GY - hgt, 1000, GY)
    if hgt > 300: put(im, cached('stress', lambda: text_sprite('STRESS', 118, FB, WH)), 735, GY - hgt + 170, 1., eo((q - .3) / .2))
    tc = wt(i, 3) - S0[i]
    if q >= tc: crack(d, 735, GY - 430, eo((q - tc) / .08))
def sc1(im, d, q, T, i):                                   # holding on
    ground(d); hand, _, _ = figure(d, 520, GY, 1.2, 'hold')
    p = .5 + .5 * math.sin(q * 7); device(d, hand[0] + 8, hand[1] - 14, 1.6)
    d.ellipse((hand[0] - 50, hand[1] - 60, hand[0] + 60, hand[1] + 40), fill=(255, 255, 255, int(6 + 8 * p)))
def sc2(im, d, q, T, i):                                   # five-minute timer
    ground(d); jit = math.sin(q * 61) * 3; hand, _, _ = figure(d, 540 + jit, GY, .78, 'hold'); device(d, hand[0] + 4, hand[1] - 8, .78)
    cx, cy, r = 540, 600, 230; d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, 60), width=6)
    pr = min(1., q / T); d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * (1 - pr), fill=WH + (235,), width=10)
    secs = 300 - int(q * 3.2); put(im, text_sprite(f'{secs // 60}:{secs % 60:02d}', 150, FB, WH), cx, cy, 1., eo(q / .2))
def sc3(im, d, q, T, i):                                   # money burning down
    ground(d); figure(d, 240, GY, .9)
    cols, rows, bw, bh, g, x0 = 5, 15, 92, 40, 8, 440; gone = min(rows, q / (T * .85) * rows)
    rng = random.Random(int(q * 30))
    for r in range(rows):
        top_index = rows - 1 - r; y1 = GY - r * (bh + g); y0 = y1 - bh
        k = gone - top_index
        if k >= 1: continue
        col = WH if k <= 0 else ORG; a = 1. if k <= 0 else 1 - k
        for c in range(cols): block(d, x0 + c * (bw + g), y0, x0 + c * (bw + g) + bw, y1, a, col)
        if 0 < k < 1:
            for _ in range(14):
                ex = x0 + rng.uniform(0, cols * (bw + g)); ey = y0 - rng.uniform(0, 140) * k; rr = rng.uniform(2, 6)
                d.ellipse((ex - rr, ey - rr, ex + rr, ey + rr), fill=ORG + (int(220 * (1 - k)),))
    put(im, cached('pound', lambda: text_sprite('£', 120, FB, WH)), x0 + cols * (bw + g) / 2, GY - rows * (bh + g) - 90, 1., .9 * (1 - eo((q - T * .5) / (T * .4))))
def sc4(im, d, q, T, i):                                   # stairs, out of breath
    ground(d); sw, shh, x0 = 96, 62, 300
    for k in range(7): block(d, x0 + k * sw, GY - (k + 1) * shh, x0 + (k + 1) * sw, GY, .9)
    p = min(4.0, q / (T * .55) * 4.0); stop = p >= 4.0
    fx = x0 - 70 + p * sw; kk = int((fx - x0) // sw); fy = GY - (kk + 1) * shh if fx >= x0 else GY
    hand, neck, _ = figure(d, fx, fy, .85, 'down', lean=.7 * eo((q - T * .55) / .3) if stop else .15, walk=None if stop else p * 6)
    if stop:
        for j in range(5):
            age = (q - T * .55 - j * .32)
            if age < 0 or age > 1.1: continue
            bx = neck[0] + 30 - age * 70; by = neck[1] - 40 - age * 25; rr = 8 + age * 22
            d.ellipse((bx - rr, by - rr, bx + rr, by + rr), outline=(255, 255, 255, int(150 * (1 - age / 1.1))), width=3)
def sc5(im, d, q, T, i):                                   # need it?
    ground(d); hand, _, _ = figure(d, 520, GY, 1.2, 'up'); device(d, hand[0] + 4, hand[1] - 14, 1.2)
    a = eo((q - .1) / .15); s = 1 + .35 * (1 - eo((q - .1) / .14))
    spr = cached('qm', lambda: text_sprite('?', 380, FB, WH)); put(im, spr, 560, 560, s, a)
L0, L1 = 380, 700
def ledges(d, a=1.):
    ground(d, 0, L0, a); ground(d, L1, W, a)
    for x in (L0, L1):
        for k in range(12): d.line((x, GY + k * 22, x, GY + k * 22 + 20), fill=(255, 255, 255, int(110 * a * (1 - k / 12))), width=2)
def bridge(d, n, a=1.):
    pw = (L1 - L0) / 8
    for k in range(8):
        f = max(0., min(1., n - k))
        if f <= 0: continue
        block(d, L0 + k * pw + 3, GY - 4, L0 + (k + 1) * pw - 3, GY + 26, a * f * 1.3, MINT)
def sc6(im, d, q, T, i):                                   # the bridge builds
    ledges(d); figure(d, 250, GY, .95); bridge(d, q / .9 * 8)
def sc7(im, d, q, T, i):                                   # cut the nicotine
    ledges(d); bridge(d, 8); hand, _, _ = figure(d, 300, GY, .95, 'hold')
    tc = wt(i, 2) - S0[i]; hx, hy = hand[0] + 6, hand[1] - 10
    if q < tc + .05:
        device(d, hx, hy, 1.); put(im, cached('nic', lambda: text_sprite('NICOTINE', 34, MB, RED)), hx, hy - 85, 1., eo(q / .2))
    if q >= tc - .05:
        k = q - (tc - .05); a = eo(k / .06) * (1 - eo((k - .25) / .2)); d.line((hx - 90, hy + 50, hx + 90, hy - 70), fill=RED + (int(255 * a),), width=7)
    if q >= tc + .05:
        k = q - tc - .05; g = 1800 * k * k
        for sgn in (-1, 1):
            x = hx + sgn * (20 + 120 * k); y = hy + g + sgn * -10
            if y < H: d.rounded_rectangle((x - 9, y - 18, x + 9, y + 18), 5, outline=RED + (int(255 * max(0, 1 - k)),), width=4)
        pa = eo((k - .25) / .2)
        if pa > 0: device(d, hx, hy, 1., MINT, int(255 * pa))
def sc8(im, d, q, T, i):                                   # survive the urge: cross against the wind
    ledges(d); bridge(d, 8); p = min(1., q / T); fx = 300 + 500 * p
    hand, _, _ = figure(d, fx, GY, .95, 'hold', lean=.45, walk=q * 9); device(d, hand[0] + 6, hand[1] - 10, 1., MINT)
    rng = random.Random(3)
    for j in range(26):
        y = rng.uniform(GY - 560, GY - 40); sp = rng.uniform(900, 1500); L = rng.uniform(80, 220)
        x = (W + 300) - ((q * sp + rng.uniform(0, W + 600)) % (W + 600)); d.line((x, y, x + L, y), fill=(255, 255, 255, 70), width=3)
def lungs(d, cx, cy, s, a):
    c = MINT + (int(255 * a),); f = MINT + (int(70 * a),)
    for sg in (-1, 1):
        d.rounded_rectangle((cx + sg * 10 * s - (46 * s if sg < 0 else 0), cy - 40 * s, cx + sg * 10 * s + (46 * s if sg > 0 else 0), cy + 58 * s), 22 * s, outline=c, width=max(2, int(4 * s)), fill=f)
    d.line((cx, cy - 70 * s, cx, cy - 30 * s), fill=c, width=max(2, int(4 * s)))
def sc9(im, d, q, T, i):                                   # throw it away, own your lungs
    tt0 = wt(i, 1) - S0[i]; tl = wt(i, 9) - S0[i]
    ledges(d); bridge(d, 8, 1 - eo((q - tt0 - .3) / .6))
    th = eo((q - tt0 + .25) / .3) if q < tt0 + .4 else 1.
    s = .95 + .2 * eo((q - tl) / .5)
    hand, neck, hip = figure(d, 830, GY, s, 'throw' if q < tt0 + 1. else 'down', th=th)
    if q < tt0 + .05: device(d, hand[0], hand[1] - 10, 1., MINT)
    else:
        k = q - tt0 - .05; x = hand[0] - 900 * k; y = hand[1] - 700 * k + 1500 * k * k
        if y < H and x > -50: device(d, x, y, 1., MINT, int(255 * max(0, 1 - k / 1.2)))
    if q >= tl:
        a = eo((q - tl) / .3); lungs(d, (neck[0] + hip[0]) / 2, (neck[1] + hip[1]) / 2 - 5 * s, s * .62, a)
        d.ellipse((830 - 260, GY - 30, 830 + 260, GY + 30), fill=MINT + (int(40 * a),))
SCENES = [sc0, sc1, sc2, sc3, sc4, sc5, sc6, sc7, sc8, sc9]

# ------------------------------------------------------------------ compose
def glowify(lay):
    small = lay.resize((W // 4, H // 4), Image.BILINEAR)
    g1 = np.asarray(lay.filter(ImageFilter.GaussianBlur(7))).astype(np.float32)
    g2 = np.asarray(small.filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BILINEAR)).astype(np.float32)
    A = np.asarray(lay).astype(np.float32)
    pm = lambda X: X[..., :3] * X[..., 3:] / 255.
    return pm(A) + pm(g1) * .65 + pm(g2) * .85
def bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((xx - W / 2) / W, (yy - GY) / H * 1.6)
    return (np.array([9, 9, 10], np.float32) * np.clip(1.4 - 2.2 * r, 0, 1.4))[..., None].squeeze()[..., None] * np.ones(3) if False else \
        np.clip(14 * (1.3 - 2.0 * r), 0, 18)[..., None] * np.array([1, 1, 1.05], np.float32)
def scene_at(t):
    for i in range(len(LN) - 1, -1, -1):
        if t >= S0[i]: return i
    return 0
def frame(fi):
    t = fi / FPS
    if t >= T_END:
        k = t - T_END; im = cached('end', Cf.end_static).copy(); header2(im, k - .2, disclaimer=False); pill(im, k - .75, 'ZERO NICOTINE. ZERO SMOKE.', cy=600)
        a = np.asarray(im.convert('RGB')).astype(np.float32); fla = max(0., 1 - k / .22) ** 1.5; a = a * (1 - fla) + 255 * fla
    else:
        i = scene_at(t); q = t - S0[i]; T = S0[i + 1] - S0[i]
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        SCENES[i](lay, d, q, T, i)
        keyword(lay, LN[i]['kw'], q)
        a = cached('bg', bg).copy() + glowify(lay)
        z = 1 + .045 * min(1, q / T)                         # slow push-in per scene
        if z > 1.001:
            im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); cw, ch = W / z, H / z; cx, cy = W / 2, GY - 250
            x0 = min(max(0, cx - cw / 2), W - cw); y0 = min(max(0, cy - ch / 2), H - ch)
            a = np.asarray(im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))).astype(np.float32)
        a *= eo(q / .12)                                     # fade up from black on every cut
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB').save(f'{OUT}/f{fi:04d}.jpg', quality=92)
    return fi
def cues():
    return dict(dur=END, frames=N, end=T_END, hits=HITS, lines=LN, name=NAME, starts=[l['v_start'] for l in LN], labels=[])
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    json.dump(cues(), open(f'{D}/cues.json', 'w'), indent=1)
    if len(sys.argv) > 2:
        for x in sys.argv[2:]: frame(int(round(float(x) * FPS)))
        sys.exit()
    with Pool(4) as p:
        for _ in p.imap_unordered(frame, range(N), chunksize=6): pass
    print(NAME, 'frames', N, 'dur', round(END, 2))
