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
    put(im, spr, W / 2, GY + 120, min(1., 960 / spr.width), a)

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
SC_LUNGS = [sc0, sc1, sc2, sc3, sc4, sc5, sc6, sc7, sc8, sc9]

# ================================================================== 'chain' scenes (all new visuals)
def snow(d, q, n=70, seed=5):
    rng = random.Random(seed)
    for j in range(n):
        x0 = rng.uniform(0, W); sp = rng.uniform(60, 140); ph = rng.uniform(0, H)
        y = (ph + q * sp) % (GY + 40); x = x0 + math.sin(q * 1.3 + j) * 18; r = rng.uniform(2, 5)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, int(rng.uniform(70, 160))))
def car(d, x0, a=1.):
    c = WH + (int(150 * a),)
    d.rounded_rectangle((x0, GY - 120, x0 + 330, GY - 34), 22, outline=c, width=4)
    d.polygon([(x0 + 70, GY - 120), (x0 + 110, GY - 190), (x0 + 230, GY - 190), (x0 + 275, GY - 120)], outline=c)
    d.line([(x0 + 70, GY - 120), (x0 + 110, GY - 190), (x0 + 230, GY - 190), (x0 + 275, GY - 120)], fill=c, width=4)
    for wx in (x0 + 75, x0 + 255): d.ellipse((wx - 36, GY - 72, wx + 36, GY), outline=c, width=4, fill=(0, 0, 0, 255))
def cc0(im, d, q, T, i):                                   # freezing car park
    ground(d)
    for k in range(6): d.line((80 + k * 170, GY + 6, 30 + k * 170, GY + 90), fill=(255, 255, 255, 80), width=4)
    car(d, 700)
    lx = 470; d.line((lx, GY, lx, GY - 760), fill=WH + (200,), width=8); d.line((lx, GY - 760, lx + 120, GY - 760), fill=WH + (200,), width=8)
    d.rounded_rectangle((lx + 90, GY - 772, lx + 150, GY - 744), 8, fill=WH + (255,))
    cone = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(cone).polygon([(lx + 100, GY - 744), (lx + 140, GY - 744), (lx + 330, GY), (lx - 90, GY)], fill=(255, 255, 255, 34))
    im.alpha_composite(cone.filter(ImageFilter.GaussianBlur(10)))
    jit = math.sin(q * 70) * 2.5; hand, neck, _ = figure(d, 560 + jit, GY, .9, 'hold', lean=.3); device(d, hand[0] + 6, hand[1] - 10, .9)
    for j in range(6):
        age = (q - .8 - j * 1.0)
        if 0 <= age < 1.4:
            for m in range(3):
                bx = hand[0] + 20 + m * 16 + age * 40; by = hand[1] - 50 - age * 120 - m * 10; rr = 14 + age * 30 + m * 6
                d.ellipse((bx - rr, by - rr, bx + rr, by + rr), fill=(255, 255, 255, int(40 * (1 - age / 1.4))))
    snow(d, q)
def cc1(im, d, q, T, i):                                   # ninety seconds: hourglass
    ground(d); figure(d, 230, GY, .8)
    cx, top, bot, hw = 600, GY - 760, GY - 40, 200; mid = (top + bot) / 2; c = WH + (220,)
    d.line([(cx - hw, top), (cx + hw, top), (cx + 14, mid), (cx + hw, bot), (cx - hw, bot), (cx - 14, mid), (cx - hw, top)], fill=c, width=5)
    d.line((cx - hw - 30, top, cx + hw + 30, top), fill=c, width=10); d.line((cx - hw - 30, bot, cx + hw + 30, bot), fill=c, width=10)
    p = min(1., q / T); ht = (mid - top - 30) * (1 - p) ** .7
    if ht > 4:
        w = (hw - 20) * ht / (mid - top); d.polygon([(cx - w, mid - ht), (cx + w, mid - ht), (cx, mid - 4)], fill=WH + (200,))
    hb = (bot - mid - 30) * p ** .8; wb = (hw - 20) * hb / (bot - mid)
    if hb > 3: d.polygon([(cx - wb * 1.6, bot - 4), (cx + wb * 1.6, bot - 4), (cx, bot - 4 - hb)], fill=WH + (200,))
    if p < .98: d.line((cx, mid, cx, bot - 4 - hb), fill=WH + (200,), width=3)
def cc2(im, d, q, T, i):                                   # dignity on the scales
    ground(d); px, py = 540, GY - 640; c = WH + (220,)
    d.line((px, GY, px, py), fill=c, width=8); d.polygon([(px - 80, GY), (px + 80, GY), (px, GY - 60)], outline=c)
    ang = math.radians(14 * eo((q - .3) / .6)); L = 330
    lx, ly = px - L * math.cos(ang), py + L * math.sin(ang); rx, ry = px + L * math.cos(ang), py - L * math.sin(ang)
    d.line((lx, ly, rx, ry), fill=c, width=7); d.ellipse((px - 14, py - 14, px + 14, py + 14), fill=c)
    for (x, y) in ((lx, ly), (rx, ry)):
        d.line((x, y, x - 90, y + 200), fill=WH + (150,), width=3); d.line((x, y, x + 90, y + 200), fill=WH + (150,), width=3)
        d.chord((x - 110, y + 150, x + 110, y + 250), 0, 180, outline=c, width=5)
    device(d, lx, ly + 170, .9)
    figure(d, rx, ry + 200, .42)
def ecg(d, q, chaos, y0=560):
    pts = []; 
    for x in range(40, W - 40, 6):
        u = (x / 260 + q * 1.6); ph = u % 1.
        v = 0.
        if .45 < ph < .5: v = -120
        elif .5 < ph < .55: v = 70
        v *= 1 + chaos * 1.2 * math.sin(u * 7.3)
        v += chaos * 60 * math.sin(x * .09 + q * 23) * math.sin(u * 3.1)
        pts.append((x, y0 + v))
    d.line(pts, fill=(255, 255, 255, 220), width=4, joint='curve')
def cc3(im, d, q, T, i):                                   # pocket before pulse
    ground(d); chaos = eo((q - T * .35) / (T * .4))
    ecg(d, q, chaos); put(im, cached('pulse', lambda: text_sprite('PULSE', 30, MB, (180, 180, 180))), 110, 420, 1., .8)
    hand, neck, hip = figure(d, 540, GY, 1.1, 'down')
    pat = math.sin(q * 26) * 14; d.ellipse((hip[0] + 40, hip[1] + 20 + pat, hip[0] + 64, hip[1] + 44 + pat), fill=WH + (255,))
    d.line((neck[0], neck[1] + 15, hip[0] + 52, hip[1] + 32 + pat), fill=WH + (255,), width=10)
    tp = wt(i, 9) - S0[i]
    if q >= tp and int(q * 8) % 2 == 0:
        for k, dx in enumerate((-70, 0, 70)): put(im, cached('ex', lambda: text_sprite('!', 90, FB, RED)), neck[0] + dx, neck[1] - 150 - abs(dx) * .3, 1., 1.)
def cc4(im, d, q, T, i):                                   # tight chest, trash sleep
    ground(d); c = WH + (230,)
    d.rounded_rectangle((260, GY - 150, 820, GY - 110), 10, outline=c, width=4); d.line((270, GY - 110, 270, GY), fill=c, width=5); d.line((810, GY - 110, 810, GY), fill=c, width=5)
    d.line((260, GY - 230, 260, GY), fill=c, width=6)
    hy = GY - 190; d.ellipse((310 - 30, hy - 30, 310 + 30, hy + 30), fill=c)
    d.line((345, hy, 560, hy), fill=c, width=9); d.line((560, hy, 760, hy - 4), fill=c, width=9); d.line((560, hy, 760, hy + 10), fill=c, width=9)
    d.line((420, hy, 520, hy + 18), fill=c, width=9)
    tc = wt(i, 2) - S0[i]
    if q >= tc:
        for k in range(3):
            r = 120 - 60 * eo((q - tc) / .8) + k * 26
            d.ellipse((450 - r * 1.3, hy - r * .6, 450 + r * 1.3, hy + r * .6), outline=RED + (int(170 - k * 45),), width=4)
    mx, my = 830, 470; d.ellipse((mx - 90, my - 90, mx + 90, my + 90), fill=WH + (235,)); d.ellipse((mx - 50, my - 120, mx + 130, my + 60), fill=(0, 0, 0, 255))
    ts = wt(i, 8) - S0[i]
    for k in range(3):
        age = (q - k * .45) % 2.2; zx = 360 + age * 90 + k * 30; zy = hy - 90 - age * 140
        if q > ts:
            fall = q - ts; zy += 900 * fall * fall; rot = fall
        a = .9 * (1 - age / 2.2) if q <= ts else max(0, 1 - (q - ts) / .8)
        put(im, cached(('z', k), lambda k=k: text_sprite('Z', 60 + k * 18, FB, WH)), zx, zy, 1., a)
def links(d, p0, p1, n, a=1.):
    for k in range(n):
        u0 = k / n; u1 = (k + 1) / n; x0 = p0[0] + (p1[0] - p0[0]) * u0; y0 = p0[1] + (p1[1] - p0[1]) * u0
        x1 = p0[0] + (p1[0] - p0[0]) * u1; y1 = p0[1] + (p1[1] - p0[1]) * u1; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        L = math.hypot(x1 - x0, y1 - y0) * .62; w = 11 if k % 2 == 0 else 4
        ang = math.atan2(y1 - y0, x1 - x0); ca, sa = math.cos(ang), math.sin(ang)
        pts = [(cx + L * math.cos(t) * ca - w * math.sin(t) * sa, cy + L * math.cos(t) * sa + w * math.sin(t) * ca) for t in np.linspace(0, 2 * math.pi, 18)]
        d.line(pts, fill=WH + (int(230 * a),), width=4)
def cc5(im, d, q, T, i):                                   # short chain with a mouthpiece
    ground(d); c = WH + (230,)
    d.rectangle((228, GY - 200, 252, GY), outline=c, width=4); d.ellipse((222, GY - 214, 258, GY - 186), outline=c, width=4)
    te = wt(i, 8) - S0[i]; yank = 26 * math.exp(-(q - te) / .12) if q >= te else 0.
    fx = 560 - yank + math.sin(q * 9) * 4
    hand, neck, hip = figure(d, fx, GY, 1., 'down', lean=.55, walk=q * 14 * .25)
    head = (fx + .55 * 62, GY - 272)
    device(d, head[0] + 4, head[1] + 44, .7)
    links(d, (240, GY - 200), (head[0] - 8, head[1] + 30), 9)
def cc6(im, d, q, T, i):                                   # cut nicotine off at the knees: pillar topples
    ground(d); figure(d, 240, GY, .8)
    x0, x1, top = 540, 760, GY - 900; tc = wt(i, 6) - S0[i]
    if q < tc + .08:
        d.rectangle((x0, top, x1, GY), outline=WH + (220,), width=5, fill=(255, 255, 255, 18))
        put(im, cached('nicv', lambda: text_sprite('NICOTINE', 56, FB, WH).rotate(90, expand=True)), (x0 + x1) / 2, (top + GY) / 2, 1., 1.)
    if q >= tc - .06:
        k = q - tc + .06; a = eo(k / .05) * (1 - eo((k - .3) / .2)); d.line((x0 - 120, GY - 150, x1 + 120, GY - 110), fill=RED + (int(255 * a),), width=8)
    if q >= tc + .08:
        k = q - tc - .08; ang = min(math.pi / 2, 3.2 * k * k); pv = (x1, GY - 130)
        d.rectangle((x0, GY - 130, x1, GY), outline=WH + (220,), width=5, fill=(255, 255, 255, 18))
        corners = [(x0, top), (x1, top), (x1, GY - 130), (x0, GY - 130)]
        rot = [(pv[0] + (x - pv[0]) * math.cos(ang) - (y - pv[1]) * math.sin(ang), pv[1] + (x - pv[0]) * math.sin(ang) + (y - pv[1]) * math.cos(ang)) for x, y in corners]
        a = 1 - eo((k - .9) / .4); d.line(rot + [rot[0]], fill=WH + (int(220 * a),), width=5)
def cc7(im, d, q, T, i):                                   # through the shakes and the noise, calm bubble
    ground(d); p = min(1., q / T); fx = 220 + 560 * p
    bx, by, br = fx + 10, GY - 170, 240 + 10 * math.sin(q * 5)
    bub = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(bub).ellipse((bx - br, by - br, bx + br, by + br), fill=MINT + (14,), outline=MINT + (170,), width=4); im.alpha_composite(bub)
    hand, neck, hip = figure(d, fx, GY, .95, 'hold', walk=q * 9); device(d, hand[0] + 6, hand[1] - 10, 1., MINT)
    rng = random.Random(int(q * 14))
    for j in range(46):
        x = rng.uniform(0, W); y = rng.uniform(GY - 900, GY - 20); pts = [(x, y)]
        for _ in range(5): x += rng.uniform(-50, 50); y += rng.uniform(-40, 40); pts.append((x, y))
        if any(math.hypot(px - bx, py - by) < br + 10 for px, py in pts): continue
        d.line(pts, fill=(255, 255, 255, 110), width=3)
def cc8(im, d, q, T, i):                                   # put it down, walk out free
    ground(d); dx0, dx1, dt = 800, 930, GY - 430
    beam = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(beam)
    lv = .6 + .4 * eo((q - (wt(i, 9) - S0[i])) / .5)
    bd.polygon([(dx0, GY), (dx1, GY), (dx0 - 520, GY + 260), (dx0 - 900, GY + 260)], fill=(255, 255, 255, int(40 * lv)))
    bd.rectangle((dx0, dt, dx1, GY), fill=(255, 255, 255, int(235 * lv))); im.alpha_composite(beam.filter(ImageFilter.GaussianBlur(6)))
    d.rectangle((dx0 - 8, dt - 8, dx1 + 8, GY), outline=WH + (230,), width=5)
    tp = wt(i, 1) - S0[i]; tw = wt(i, 6) - S0[i]
    fx = 300 if q < tw else 300 + (q - tw) * 330
    a = 255 if fx < dx0 + 10 else int(255 * max(0, 1 - (fx - dx0 - 10) / 60))
    arm = 'hold' if q < tp + .2 else 'down'
    if a > 0:
        hand, neck, hip = figure(d, min(fx, dx0 + 70), GY, .95, arm, walk=None if q < tw else q * 9, a=a)
        if q < tp: device(d, hand[0] + 6, hand[1] - 10, 1., MINT)
    if q >= tp:
        k = q - tp; y = min(GY - 30, (GY - 190) + 600 * k * k); device(d, 340, y, 1., MINT, 200)

# ================================================================== 'scam' scenes (all new visuals)
BLUE = (90, 160, 255); YEL = (255, 225, 120)
def battery(d, cx, cy, s, lvl_col, lvl, a=255):
    w, h = 64 * s, 120 * s; c = WH + (a,)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 8 * s, outline=c, width=max(2, int(5 * s)))
    d.rectangle((cx - w / 5, cy - h / 2 - 10 * s, cx + w / 5, cy - h / 2), fill=c)
    if lvl > 0: d.rectangle((cx - w / 2 + 9 * s, cy + h / 2 - 9 * s - (h - 18 * s) * lvl, cx + w / 2 - 9 * s, cy + h / 2 - 9 * s), fill=lvl_col + (a,))
def gummy(d, cx, cy, s, a):
    c = BLUE + (int(255 * a),); f = BLUE + (int(70 * a),); w = max(2, int(4 * s))
    for (x, y, rx, ry) in ((0, -95, 52, 48), (-40, -135, 18, 18), (40, -135, 18, 18), (0, 10, 62, 72), (-62, -10, 20, 26), (62, -10, 20, 26), (-34, 84, 24, 22), (34, 84, 24, 22)):
        d.ellipse((cx + (x - rx) * s, cy + (y - ry) * s, cx + (x + rx) * s, cy + (y + ry) * s), outline=c, fill=f, width=w)
def zig(d, x0, y0, x1, y1, n, amp, col, w, seed):
    rng = random.Random(seed); pts = [(x0, y0)]
    for k in range(1, n):
        u = k / n; pts.append((x0 + (x1 - x0) * u + rng.uniform(-amp, amp), y0 + (y1 - y0) * u + rng.uniform(-amp, amp)))
    pts.append((x1, y1)); d.line(pts, fill=col, width=w)
def ka0(im, d, q, T, i):                                   # dead battery, breakdown, gummy bear that doesn't exist
    ground(d); hand, neck, hip = figure(d, 380, GY, 1.1, 'hold')
    blink = 1 if int(q * 4) % 2 == 0 else 0; battery(d, hand[0] + 30, hand[1] - 40, 1., RED, .12 * blink)
    tc = wt(i, 14) - S0[i]
    if q >= tc:
        a = eo((q - tc) / .1); zig(d, neck[0] - 4, neck[1] + 20, hip[0] + 4, hip[1] - 10, 7, 16, RED + (int(255 * a),), 5, 4)
    tb = wt(i, 17) - S0[i]; te = wt(i, 25) - S0[i]
    if q >= tb:
        a = eo((q - tb) / .25); bx, by = 760, 640 + math.sin(q * 3) * 14
        if q < te: gummy(d, bx, by, 1., a)
        else:
            k = q - te; rng = random.Random(11)
            gummy(d, bx, by, 1., max(0, 1 - k / .25))
            for j in range(60):
                ang = rng.uniform(0, 2 * math.pi); sp = rng.uniform(80, 340); x = bx + math.cos(ang) * sp * k + rng.uniform(-60, 60); y = by + math.sin(ang) * sp * k + rng.uniform(-90, 90) + 80 * k * k
                r = rng.uniform(3, 7); d.ellipse((x - r, y - r, x + r, y + r), fill=BLUE + (int(220 * max(0, 1 - k / 1.0)),))
def ka1(im, d, q, T, i):                                   # tear the couch apart
    ground(d); c = WH + (220,)
    d.rounded_rectangle((420, GY - 260, 900, GY - 140), 14, outline=c, width=5); d.rounded_rectangle((380, GY - 170, 940, GY - 70), 14, outline=c, width=5)
    for x in (380, 900): d.rounded_rectangle((x, GY - 220, x + 40, GY - 70), 12, outline=c, width=5)
    for x in (410, 900): d.line((x, GY - 70, x, GY), fill=c, width=6)
    figure(d, 300, GY, 1., 'up', lean=.5)
    for k in range(3):
        st = .05 + k * .18; t0 = q - st; cx0 = 500 + k * 150
        if t0 < 0: d.rounded_rectangle((cx0 - 65, GY - 165, cx0 + 65, GY - 120), 10, fill=(255, 255, 255, 40), outline=c, width=4); continue
        vx = (-260, 120, 380)[k]; x = cx0 + vx * t0; y = GY - 140 - 1100 * t0 + 1400 * t0 * t0; ang = t0 * (5 + k * 2) * (1 if k % 2 else -1)
        pts = [(-65, -22), (65, -22), (65, 22), (-65, 22)]; rp = [(x + px * math.cos(ang) - py * math.sin(ang), y + px * math.sin(ang) + py * math.cos(ang)) for px, py in pts]
        d.polygon(rp, fill=(255, 255, 255, 40)); d.line(rp + [rp[0]], fill=c, width=4)
def kneel(d, x, gy, s=1., reach=0.):
    c = WH + (255,); w = max(2, int(9 * s))
    knee = (x + 20 * s, gy - 4); hip = (x - 30 * s, gy - 95 * s); foot = (x - 90 * s, gy)
    d.line([foot, knee], fill=c, width=w); d.line([hip, knee], fill=c, width=w)
    neck = (x - 10 * s, gy - 200 * s); d.line([hip, neck], fill=c, width=w)
    sh = (neck[0], neck[1] + 14 * s); d.line([sh, (sh[0] + (70 + 30 * reach) * s, sh[1] + (10 - 20 * reach) * s)], fill=c, width=w)
    d.line([sh, (sh[0] + 20 * s, sh[1] + 80 * s)], fill=c, width=w)
    r = 31 * s; hd = (neck[0] + 8 * s, neck[1] - 40 * s); d.ellipse((hd[0] - r, hd[1] - r, hd[0] + r, hd[1] + r), fill=c)
def ka2(im, d, q, T, i):                                   # beg a mate for a pull
    ground(d); hand, _, _ = figure(d, 720, GY, 1.05, 'hold'); device(d, hand[0] + 6, hand[1] - 10, 1.)
    kneel(d, 400, GY, 1.05, .5 + .5 * math.sin(q * 6))
    put(im, cached('please', lambda: text_sprite('please...', 40, MB, (200, 200, 200))), 380, GY - 330, 1., eo((q - .4) / .2))
def ka3(im, d, q, T, i):                                   # staring at nothing through the windscreen
    c = WH + (230,)
    ws = [(170, 470), (910, 470), (1000, 1080), (80, 1080)]; d.line(ws + [ws[0]], fill=c, width=8)
    d.line((60, 1080, 1020, 1080), fill=c, width=6)
    sil = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sil)
    sd.ellipse((540 - 85, 760 - 85, 540 + 85, 760 + 85), fill=(255, 255, 255, 60)); sd.chord((330, 860, 750, 1220), 180, 360, fill=(255, 255, 255, 60)); im.alpha_composite(sil)
    d.arc((540 - 230, 1000, 540 + 230, 1460), 200, 340, fill=c, width=14)
    rng = random.Random(2)
    for j in range(40):
        x = rng.uniform(190, 900); sp = rng.uniform(120, 260); y = 480 + (rng.uniform(0, 600) + q * sp) % 590; L = rng.uniform(12, 30)
        d.line((x, y, x + 2, y + L), fill=(255, 255, 255, 110), width=3)
def ka4(im, d, q, T, i):                                   # chasing a buzz that lasts less than a minute
    ground(d); p = min(1., q / T); fx = 180 + 440 * p; figure(d, fx, GY, .95, 'up', lean=.5, walk=q * 16)
    tm = wt(i, 10) - S0[i]; sx = fx + 240; sy = GY - 300 + math.sin(q * 9) * 30
    a = 1. if q < tm else max(0, 1 - (q - tm) / .35); sz = 1. if q < tm else max(.05, 1 - (q - tm) / .35)
    if a > 0:
        fl = .6 + .4 * abs(math.sin(q * 31))
        for k in range(8):
            ang = k * math.pi / 4 + q * 3; L = (40 + 30 * (k % 2)) * sz * fl
            d.line((sx, sy, sx + L * math.cos(ang), sy + L * math.sin(ang)), fill=YEL + (int(255 * a),), width=5)
        d.ellipse((sx - 14 * sz, sy - 14 * sz, sx + 14 * sz, sy + 14 * sz), fill=YEL + (int(255 * a),))
def ka5(im, d, q, T, i):                                   # back on edge, paying for the headache
    ground(d); tipx, tipy = 430, GY - 520
    d.polygon([(tipx - 46, GY), (tipx + 46, GY), (tipx, tipy)], outline=WH + (220,), fill=(255, 255, 255, 26))
    wob = math.sin(q * 5.5) * .35; hand, neck, hip = figure(d, tipx, tipy, .8, 'up', lean=wob)
    if int(q * 7) % 3 != 0:
        for k, (dx, dy) in enumerate(((-90, -60), (80, -80), (-60, -150), (70, -170))):
            hx, hy = neck[0] + dx, neck[1] + dy; zig(d, hx, hy - 30, hx + (12 if dx > 0 else -12), hy + 30, 3, 10, YEL + (230,), 5, k + int(q * 7))
    tp = wt(i, 9) - S0[i]
    if q >= tp:
        k = q - tp; ln = min(520, 60 + k * 260); rx0, rx1, ry0 = 700, 1000, 300
        d.rectangle((rx0, ry0, rx1, ry0 + ln), outline=WH + (220,), width=3, fill=(255, 255, 255, 22))
        for j, row in enumerate(['RECEIPT', '--------', 'HEADACHE    £', 'HEADACHE    £', 'HEADACHE    £', 'ON EDGE     £']):
            yy = ry0 + 40 + j * 70
            if yy < ry0 + ln - 20: put(im, cached(('rc', j), lambda row=row: text_sprite(row, 30, MB, (230, 230, 230))), (rx0 + rx1) / 2, yy, 1., 1.)
def ka6(im, d, q, T, i):                                   # a scam with your name on it
    ground(d); cx, cy, cw, ch = 540, 720, 780, 470; c = WH + (230,)
    d.rounded_rectangle((cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), 24, outline=c, width=5, fill=(255, 255, 255, 14))
    d.rectangle((cx - cw / 2 + 40, cy - 150, cx - cw / 2 + 260, cy + 130), outline=c, width=4)
    hx = cx - cw / 2 + 150; d.ellipse((hx - 45, cy - 100, hx + 45, cy - 10), fill=c); d.chord((hx - 95, cy + 10, hx + 95, cy + 210), 180, 360, fill=c)
    for j, row in enumerate(['NAME:  YOU', 'PLAN:  "COPING"', 'COST:  EVERYTHING']):
        put(im, cached(('id', j), lambda row=row: text_sprite(row, 36, MB, (235, 235, 235))), cx + 120, cy - 110 + j * 90, 1., eo((q - .1 - j * .15) / .2))
    ts = wt(i, 8) - S0[i]
    if q >= ts:
        k = q - ts; spr = cached('scamstamp', lambda: Cf.stamp_sprite('SCAM', 150, rot=-12, seed=4)); put(im, spr, cx + 40, cy + 40, 1 + 1.2 * (1 - eo(k / .1)), eo(k / .05))
def ka7(im, d, q, T, i):                                   # break the loop
    ground(d); cx, cy, R = 540, GY - 320, 320; tb = .12
    ang = q * 7.5
    if q < tb:
        d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=WH + (230,), width=10)
        figure(d, cx, cy + R - 8, .7, 'down', walk=q * 20)
    else:
        k = q - tb
        for j in range(10):
            a0 = j * 36; mid = math.radians(a0 + 18); off = 520 * k; rot = k * (60 if j % 2 else -60)
            ox, oy = cx + math.cos(mid) * off, cy + math.sin(mid) * off + 600 * k * k
            d.arc((ox - R, oy - R, ox + R, oy + R), a0 + rot + 3, a0 + 33 + rot, fill=WH + (int(230 * max(0, 1 - k / 1.)),), width=10)
        figure(d, cx + min(200, k * 400), GY, .9, 'down', walk=None if k > .5 else k * 18)
def ka8(im, d, q, T, i):                                   # past the cravings and the static
    ground(d); p = min(1., q / T); fx = 200 + 600 * p; LR = 270
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((fx - LR, GY - 170 - LR, fx + LR, GY - 170 + LR), fill=MINT + (40,)); im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))
    rng = random.Random(9)
    for j in range(11):
        x = 60 + j * 96 + rng.uniform(-20, 20); dist = abs(x - fx); h = (200 + rng.uniform(0, 160)) * (eo((dist - LR * .5) / (LR * .6)))
        sway = math.sin(q * 4 + j) * 20
        if h > 8:
            tip = (x + sway, GY - h); d.line((x, GY + 30, tip[0], tip[1]), fill=WH + (200,), width=7)
            for fa in (-35, 0, 35):
                aa = math.radians(-90 + fa); d.line((tip[0], tip[1], tip[0] + 26 * math.cos(aa), tip[1] + 26 * math.sin(aa)), fill=WH + (200,), width=5)
    hand, _, _ = figure(d, fx, GY, .95, 'hold', walk=q * 9); device(d, hand[0] + 6, hand[1] - 10, 1., MINT)
    rs = random.Random(int(q * 20))
    for j in range(70):
        x = rs.uniform(0, W); y = rs.uniform(250, GY - 450)
        if math.hypot(x - fx, y - (GY - 170)) < LR + 40: continue
        d.line((x, y, x + rs.uniform(8, 30), y), fill=(255, 255, 255, int(rs.uniform(40, 120))), width=3)
def ka9(im, d, q, T, i):                                   # drop it, breathe on your own, sunrise
    td = wt(i, 1) - S0[i]; tb = wt(i, 7) - S0[i]
    if q >= tb:
        k = q - tb; r = 230 * eo(k / 1.2); sun = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sun); sx = 790
        sd.ellipse((sx - r * 1.5, GY - r * 1.5, sx + r * 1.5, GY + r * 1.5), fill=(255, 190, 110, 14)); sd.pieslice((sx - r, GY - r, sx + r, GY + r), 180, 360, fill=(255, 190, 110, 95))
        im.alpha_composite(sun.filter(ImageFilter.GaussianBlur(3)))
    ground(d); s = 1.1 + .1 * eo((q - tb) / .8)
    hand, neck, hip = figure(d, 380, GY, s, 'hold' if q < td else 'down')
    if q < td: device(d, hand[0] + 6, hand[1] - 10, 1.1, MINT)
    else:
        k = q - td; y = min(GY - 30, hand[1] - 10 + 1500 * k * k); device(d, hand[0] + 6, y, 1.1, MINT, int(255 * max(.35, 1 - k)))
    if q >= tb:
        k = q - tb
        for sg in (-1, 1):
            for j in range(4):
                ph = (k * 1.2 + j * .25) % 1.
                pts = [(380 + sg * (300 - 250 * u), neck[1] - 30 - 120 * math.sin(u * math.pi) * (1 - j * .15) + 40 * j) for u in np.linspace(0, ph, 16)]
                if len(pts) > 1: d.line(pts, fill=(255, 255, 255, int(150 * (1 - ph))), width=3)

# ================================================================== 'runplace' scenes (all new visuals)
def seated(d, x, ty, s=1., a=255, lean=0.):
    c = WH + (a,); w = max(2, int(8 * s)); nk = (x + lean * 30 * s, ty - 120 * s)
    d.line((x, ty, nk[0], nk[1]), fill=c, width=w); r = 28 * s; hd = (nk[0] + lean * 10 * s, nk[1] - 36 * s)
    d.ellipse((hd[0] - r, hd[1] - r, hd[0] + r, hd[1] + r), fill=c)
    d.line((nk[0], nk[1] + 26 * s, x + 30 * s, ty - 40 * s), fill=c, width=w); d.line((x + 30 * s, ty - 40 * s, x + 70 * s, ty - 4), fill=c, width=w)
    return hd
def rp0(im, d, q, T, i):                                   # the thirty-minute meeting
    ground(d); c = WH + (220,); ty = GY - 330
    d.rectangle((120, ty, 960, ty + 26), fill=(0, 0, 0, 255), outline=c, width=6); d.line((170, ty, 170, GY), fill=c, width=6); d.line((910, ty, 910, GY), fill=c, width=6)
    for k, x in enumerate((260, 420, 660, 820)):
        if k == 2: continue
        seated(d, x, ty, .9, 160)
    jit = math.sin(q * 40) * 4; hd = seated(d, 660 + jit, ty, .9, 255, lean=.25 * math.sin(q * 3))
    for j in range(3):
        age = (q * 1.4 + j * .33) % 1.; dx = (-40, 0, 40)[j]
        d.ellipse((hd[0] + dx - 6, hd[1] + 30 + age * 90 - 10, hd[0] + dx + 6, hd[1] + 30 + age * 90 + 10), fill=(140, 200, 255, int(220 * (1 - age))))
    cx, cy, r = 540, 520, 90; d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=c, width=6)
    mn = math.radians(-90 + q * 160); hr = math.radians(-90 + 60 + q * 14)
    d.line((cx, cy, cx + 70 * math.cos(mn), cy + 70 * math.sin(mn)), fill=c, width=5); d.line((cx, cy, cx + 45 * math.cos(hr), cy + 45 * math.sin(hr)), fill=c, width=7)
def rp1(im, d, q, T, i):                                   # planning the day around where to disappear
    c = (255, 255, 255, 40)
    for x in range(100, 1000, 110): d.line((x, 420, x, GY), fill=c, width=2)
    for y in range(420, GY + 1, 110): d.line((100, y, 980, y), fill=c, width=2)
    pins = [(210, 1130), (420, 900), (300, 640), (650, 560), (820, 820), (900, 1100)]
    p = min(1., q / (T * .9)) * (len(pins) - 1)
    for k in range(len(pins) - 1):
        f = max(0., min(1., p - k))
        if f <= 0: continue
        x0, y0 = pins[k]; x1, y1 = pins[k + 1]; n = 14
        for j in range(int(n * f)):
            u = j / n; d.ellipse((x0 + (x1 - x0) * u - 5, y0 + (y1 - y0) * u - 5, x0 + (x1 - x0) * u + 5, y0 + (y1 - y0) * u + 5), fill=WH + (200,))
    for k, (x, y) in enumerate(pins):
        if p >= k - .05: d.line((x - 26, y - 26, x + 26, y + 26), fill=RED + (240,), width=8); d.line((x - 26, y + 26, x + 26, y - 26), fill=RED + (240,), width=8)
    k = min(len(pins) - 2, int(p)); f = p - k; x0, y0 = pins[k]; x1, y1 = pins[k + 1]
    figure(d, x0 + (x1 - x0) * f, y0 + (y1 - y0) * f - 20, .45, 'down', walk=q * 14)
def rp2(im, d, q, T, i):                                   # side-character in your own life
    c = WH + (220,); d.rectangle((140, 300, 940, GY + 40), outline=c, width=6)
    put(im, cached('mov', lambda: text_sprite('YOUR LIFE', 64, FB, WH)), 540, 390, 1., .9)
    sl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sl)
    sd.polygon([(440, 470), (640, 470), (820, GY + 30), (260, GY + 30)], fill=(255, 255, 255, 30)); im.alpha_composite(sl.filter(ImageFilter.GaussianBlur(12)))
    figure(d, 540, GY, 1.5, 'down')
    a = int(255 * (1 - .55 * eo((q - .5) / .8))); figure(d, 905 + 30 * eo(q / T), GY, .5, 'down', a=a)
def rp3(im, d, q, T, i):                                   # energy you waste: game stamina bar
    ground(d); hand, neck, _ = figure(d, 540, GY, 1.2, 'down', lean=.25 * eo(q / T))
    x0, x1, y0 = 300, 780, neck[1] - 220; lv = 1 - .85 * eo(q / (T * .9))
    d.rounded_rectangle((x0, y0, x1, y0 + 56), 14, outline=WH + (230,), width=5)
    segs = 10
    for k in range(segs):
        f = max(0., min(1., lv * segs - k))
        if f <= 0: continue
        col = MINT if lv > .5 else (ORG if lv > .25 else RED)
        sx0 = x0 + 10 + k * (x1 - x0 - 20) / segs; d.rectangle((sx0 + 2, y0 + 10, sx0 + 2 + ((x1 - x0 - 20) / segs - 6) * f, y0 + 46), fill=col + (235,))
    put(im, cached('en', lambda: text_sprite('ENERGY', 34, MB, (220, 220, 220))), 540, y0 - 40, 1., 1.)
def rp4(im, d, q, T, i):                                   # sneaking hits when nobody's looking
    ground(d); wx = 640; d.rectangle((wx, GY - 900, wx + 40, GY), fill=(255, 255, 255, 30), outline=WH + (200,), width=4)
    peek = .5 + .5 * math.sin(q * 2.2); fx = wx - 60 + 40 * peek
    hand, neck, _ = figure(d, fx, GY, 1., 'hold', lean=.55 * peek); device(d, hand[0] + 6, hand[1] - 10, 1.)
    rng = random.Random(6)
    for j in range(7):
        x = rng.uniform(80, 1000); y = rng.uniform(330, GY - 420)
        if abs(x - wx) < 120: x += 240
        bl = abs(math.sin(q * 1.7 + j * 1.3)) > .12
        if bl:
            for dx in (-22, 22): d.ellipse((x + dx - 12, y - 8, x + dx + 12, y + 8), fill=WH + (210,)); d.ellipse((x + dx - 4 + 4 * math.sin(q + j), y - 4, x + dx + 4 + 4 * math.sin(q + j), y + 4), fill=(0, 0, 0, 255))
def cloud(d, cx, cy, s, a=230):
    for (x, y, r) in ((-80, 10, 60), (-20, -30, 80), (60, -5, 70), (110, 25, 50), (0, 30, 60)):
        d.ellipse((cx + (x - r) * s, cy + (y - r) * s, cx + (x + r) * s, cy + (y + r) * s), fill=(110, 110, 120, a))
def rp5(im, d, q, T, i):                                   # exhausted, irritable: own storm cloud
    ground(d); hand, neck, hip = figure(d, 540, GY, 1.1, 'down', lean=.45)
    cx, cy = neck[0] + 20, neck[1] - 250; cloud(d, cx, cy, 1.)
    rng = random.Random(1)
    for j in range(22):
        x = cx + rng.uniform(-150, 170); y = cy + 60 + (rng.uniform(0, 300) + q * 700) % 300
        d.line((x, y, x - 6, y + 26), fill=(140, 200, 255, 180), width=3)
    if int(q * 6) % 5 == 0: zig(d, cx + 20, cy + 50, cx - 10, cy + 220, 4, 18, YEL + (240,), 6, int(q * 6))
def rp6(im, d, q, T, i):                                   # defending the thing that's draining you dry
    ground(d); fx = 380; hand, neck, hip = figure(d, fx, GY, 1.15, 'hold')
    sx = fx + 120; d.rounded_rectangle((sx - 20, GY - 330, sx + 20, GY - 110), 18, outline=WH + (230,), width=6, fill=(255, 255, 255, 30))
    dvx = 720; device(d, dvx, GY - 60, 1.4)
    lv = 1 - eo((q - .2) / (T * .85))
    body = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(body); top = neck[1] - 80; bot = GY
    bd.rectangle((fx - 70, top + (bot - top) * (1 - lv), fx + 70, bot), fill=(140, 200, 255, 70)); im.alpha_composite(body)
    pts = [(hip[0] + 10, hip[1]), (520, GY - 260), (640, GY - 200), (dvx, GY - 100)]; d.line(pts, fill=(140, 200, 255, 200), width=5, joint='curve')
    for j in range(5):
        u = ((q * 1.3 + j / 5) % 1.); k = min(2, int(u * 3)); f = u * 3 - k; x = pts[k][0] + (pts[k + 1][0] - pts[k][0]) * f; y = pts[k][1] + (pts[k + 1][1] - pts[k][1]) * f
        d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(140, 200, 255, 240))
def rp7(im, d, q, T, i):                                   # stop making room for it: shove the crate out
    c = WH + (220,); d.line((120, GY - 700, 120, GY), fill=c, width=6); d.line((120, GY - 700, 960, GY - 700), fill=c, width=6)
    d.line((960, GY - 700, 960, GY - 330), fill=c, width=6); d.line((60, GY, 1080, GY), fill=(255, 255, 255, 120), width=2)
    p = eo(q / (T * .8)); bx = 560 + 470 * p
    d.rectangle((bx - 150, GY - 300, bx + 150, GY), outline=c, width=6, fill=(255, 255, 255, 24)); d.line((bx - 150, GY - 300, bx + 150, GY), fill=(255, 255, 255, 80), width=3); d.line((bx + 150, GY - 300, bx - 150, GY), fill=(255, 255, 255, 80), width=3)
    put(im, cached('it', lambda: text_sprite('IT', 90, FB, WH)), bx, GY - 150, 1., .85)
    figure(d, bx - 230, GY, 1., 'up', lean=.7, walk=q * 10)
def weed(d, x, s, wilt, a=1.):
    c = (60, 60, 70, int(255 * a)); o = (150, 150, 160, int(230 * a)); h = 560 * s * (1 - .55 * wilt)
    for k, (dx, hh) in enumerate(((0, 1.), (-90, .8), (85, .75), (-40, .6), (50, .55))):
        bend = wilt * (1 if dx >= 0 else -1) * 220 * hh
        tip = (x + dx * s + bend, GY - h * hh + wilt * 120 * hh); mid = (x + dx * .4 * s + bend * .3, GY - h * hh * .55)
        d.line([(x, GY), mid, tip], fill=o, width=int(10 * s), joint='curve')
        for u in (.45, .75):
            lx = x + (tip[0] - x) * u; ly = GY + (tip[1] - GY) * u; ln = 70 * s * (1 - .6 * wilt)
            d.polygon([(lx, ly), (lx + ln, ly - 30 * s + wilt * 50), (lx + ln * .4, ly + 10)], fill=c, outline=o)
            d.polygon([(lx, ly), (lx - ln, ly - 30 * s + wilt * 50), (lx - ln * .4, ly + 10)], fill=c, outline=o)
def rp8(im, d, q, T, i):                                   # kill the urge, starve the addiction out
    ground(d); ts = wt(i, 9) - S0[i]; wilt = eo((q - ts + .3) / 1.2)
    weed(d, 700, 1., wilt, 1 - .5 * eo((q - ts - .6) / .6))
    put(im, cached('add', lambda: text_sprite('ADDICTION', 36, MB, (200, 200, 200))), 700, GY + 60, 1., .0)
    hand, _, _ = figure(d, 330, GY, 1.05, 'up'); device(d, hand[0] + 4, hand[1] - 14, 1.2, MINT)
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); r = 160 + 60 * eo(q / .6)
    ImageDraw.Draw(gl).ellipse((hand[0] - r, hand[1] - r, hand[0] + r, hand[1] + r), fill=MINT + (40,)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30)))
def rp9(im, d, q, T, i):                                   # leave it behind, keep walking (footprints)
    ground(d); px = 300; c = WH + (220,)
    d.rectangle((px - 50, GY - 130, px + 50, GY), outline=c, width=5, fill=(255, 255, 255, 20)); d.line((px - 70, GY - 130, px + 70, GY - 130), fill=c, width=6)
    tl = wt(i, 1) - S0[i]; tw = wt(i, 5) - S0[i]
    fx = px + 60 if q < tw else px + 60 + (q - tw) * 420
    if q < tl + .15: hand, _, _ = figure(d, fx, GY, 1., 'hold'); device(d, hand[0] + 6, hand[1] - 10, 1., MINT)
    else: figure(d, fx, GY, 1., 'down', walk=None if q < tw else q * 10)
    if q >= tl + .15: device(d, px, GY - 175, 1., MINT)
    if q >= tw:
        n = int((fx - px - 60) / 70)
        for k in range(n):
            x = px + 100 + k * 70; y = GY + 16 + (8 if k % 2 else -4); d.ellipse((x - 14, y - 6, x + 14, y + 6), fill=(255, 255, 255, 110))
def rp10(im, d, q, T, i):                                  # run the place: org chart lights up from you
    c = WH + (220,); bx, by = 540, 560
    d.rounded_rectangle((bx - 120, by - 180, bx + 120, by + 30), 14, outline=MINT + (240,), width=6, fill=MINT + (26,))
    figure(d, bx, by + 10, .6, 'down')
    kids = [(200, 1000), (430, 1000), (650, 1000), (880, 1000)]
    for k, (x, y) in enumerate(kids):
        a = eo((q - .25 - k * .18) / .25)
        if a <= 0: continue
        d.line((bx, by + 30, bx, by + 140), fill=WH + (int(200 * a),), width=4); d.line((bx, by + 140, x, by + 140), fill=WH + (int(200 * a),), width=4); d.line((x, by + 140, x, y - 200), fill=WH + (int(200 * a),), width=4)
        d.rounded_rectangle((x - 85, y - 200, x + 85, y - 30), 12, outline=WH + (int(200 * a),), width=4)
        figure(d, x, y - 40, .4, 'down', a=int(255 * a))
    ground(d)

# ================================================================== 'audition' scenes (all new visuals)
def au0(im, d, q, T, i):                                   # mate's charger dead, shop's closed
    ground(d); c = WH + (220,)
    bx, by = 200, GY - 420; d.rounded_rectangle((bx - 60, by - 45, bx + 60, by + 45), 12, outline=c, width=5)
    for dx in (-22, 22): d.line((bx + dx, by - 45, bx + dx, by - 85), fill=c, width=7)
    d.line([(bx, by + 45), (bx + 30, by + 160), (bx - 40, by + 260), (bx + 10, GY - 10)], fill=c, width=4, joint='curve')
    td = wt(i, 4) - S0[i]
    if q >= td:
        a = eo((q - td) / .1); d.line((bx - 50, by - 35, bx + 50, by + 35), fill=RED + (int(255 * a),), width=7); d.line((bx - 50, by + 35, bx + 50, by - 35), fill=RED + (int(255 * a),), width=7)
    sx0, sx1, st = 600, 980, GY - 520
    d.rectangle((sx0, st, sx1, GY), outline=c, width=5); d.rectangle((sx0 - 20, st - 70, sx1 + 20, st), outline=c, width=5)
    put(im, cached('shop', lambda: text_sprite('SHOP', 46, FB, WH)), (sx0 + sx1) / 2, st - 35, 1., 1.)
    tc = wt(i, 6) - S0[i]; f = eo((q - tc + .2) / .45)
    sh = st + (GY - st) * f
    for y in range(int(st), int(sh), 26): d.line((sx0 + 6, y, sx1 - 6, y), fill=(255, 255, 255, 120), width=3)
    if f > .95: put(im, cached('closed', lambda: text_sprite('CLOSED', 60, FB, RED)), (sx0 + sx1) / 2, (st + GY) / 2, 1., 1.)
    figure(d, 430, GY, .9, 'down')
def au1(im, d, q, T, i):                                   # wild animal in a cage over a mint fog
    ground(d); c = WH + (230,); x0, x1, top = 260, 760, GY - 720
    te = wt(i, 6) - S0[i]; amp = 4 + (22 * math.exp(-(q - te) / .3) if q >= te else 0)
    jx = math.sin(q * 38) * amp; hand, neck, hip = figure(d, 510 + jx, GY, 1.05, 'up', lean=.2 * math.sin(q * 9))
    for x in range(x0, x1 + 1, 62): d.line((x + (jx * .3 if abs(x - 510) < 120 else 0), top, x + (jx * .3 if abs(x - 510) < 120 else 0), GY), fill=c, width=7)
    d.line((x0 - 20, top, x1 + 20, top), fill=c, width=10); d.line((x0 - 20, GY, x1 + 20, GY), fill=c, width=10)
    fx, fy = 900, GY - 330 + math.sin(q * 2) * 20
    for (dx, dy, r) in ((-40, 0, 50), (10, -30, 60), (55, 10, 45), (0, 30, 50)):
        d.ellipse((fx + dx - r, fy + dy - r, fx + dx + r, fy + dy + r), fill=MINT + (50,))
def au2(im, d, q, T, i):                                   # hands shaking
    c = WH + (240,); amp = 10 + 6 * math.sin(q * 3); jx = math.sin(q * 47) * amp; jy = math.cos(q * 53) * amp * .6
    px, py = 540 + jx, 980 + jy
    d.rounded_rectangle((px - 150, py - 110, px + 150, py + 190), 60, outline=c, width=9)
    for k, (dx, L, ang) in enumerate(((-120, 210, -100), (-45, 270, -92), (35, 285, -86), (110, 250, -80))):
        bx = px + dx; by = py - 100; a = math.radians(ang); ex = bx + L * math.cos(a); ey = by + L * math.sin(a)
        d.line((bx, by, ex, ey), fill=c, width=44); d.line((bx, by, ex, ey), fill=(0, 0, 0, 255), width=28)
        d.ellipse((ex - 22, ey - 22, ex + 22, ey + 22), outline=c, width=8)
    tx, ty = px - 150, py + 60; d.line((tx, ty, tx - 160, ty - 160), fill=c, width=44); d.line((tx, ty, tx - 160, ty - 160), fill=(0, 0, 0, 255), width=28)
    for sg in (-1, 1):
        for k in range(3):
            r = 230 + k * 40; d.arc((540 - r, 960 - r, 540 + r, 960 + r), (0 if sg > 0 else 180) - 25 + k * 4, (0 if sg > 0 else 180) + 25 - k * 4, fill=(255, 255, 255, int(120 - k * 30)), width=4)
def au3(im, d, q, T, i):                                   # not personality, not focus, not strength
    words = [('PERSONALITY', 2, 560), ('FOCUS', 5, 800), ('STRENGTH', 10, 1040)]
    for k, (w, wi, y) in enumerate(words):
        ta = wt(i, wi) - S0[i] - .35
        if q < ta: continue
        spr = cached(('w3', w), lambda w=w: text_sprite(w, 96, FB, WH)); put(im, spr, 540, y, 1., eo((q - ta) / .15))
        tx = wt(i, wi) - S0[i] + .15
        if q >= tx:
            a = eo((q - tx) / .08); hw = spr.width / 2 + 20
            d.line((540 - hw, y - 50, 540 + hw, y + 50), fill=RED + (int(255 * a),), width=12); d.line((540 - hw, y + 50, 540 + hw, y - 50), fill=RED + (int(255 * a),), width=12)
def au4(im, d, q, T, i):                                   # full-blown tantrum wired to a chemist's bill
    ground(d); c = WH + (255,); hy = GY - 40; w = 9
    d.ellipse((220 - 31, hy - 31, 220 + 31, hy + 31), fill=c); d.line((255, hy, 440, hy), fill=c, width=w)
    for k in range(2):
        ang = math.radians(-20 - 50 * abs(math.sin(q * 11 + k * 1.7))); d.line((440, hy, 440 + 140 * math.cos(ang), hy + 140 * math.sin(ang)), fill=c, width=w)
        aa = math.radians(-60 - 70 * abs(math.sin(q * 13 + k * 2.1))); d.line((300, hy, 300 + 110 * math.cos(aa) * (1 if k else -1), hy + 110 * math.sin(aa)), fill=c, width=w)
    tx0 = 720; d.rectangle((tx0, GY - 300, tx0 + 260, GY), outline=WH + (220,), width=5); d.rectangle((tx0 + 30, GY - 270, tx0 + 230, GY - 190), outline=WH + (220,), width=4)
    for r in range(3):
        for cc in range(3): d.rectangle((tx0 + 40 + cc * 65, GY - 165 + r * 50, tx0 + 90 + cc * 65, GY - 130 + r * 50), outline=(255, 255, 255, 140), width=3)
    amt = int(4 + q * 37); put(im, text_sprite(f'£{amt}', 46, MB, RED), tx0 + 130, GY - 230, 1., 1.)
    pts = [(300, hy - 60)] + [(300 + (tx0 - 300) * u, hy - 160 + 60 * math.sin(u * 9 + q * 4)) for u in np.linspace(.1, .9, 10)] + [(tx0, GY - 230)]
    d.line(pts, fill=(255, 255, 255, 170), width=3, joint='curve')
def au5(im, d, q, T, i):                                   # pocket-sized tube pulling the strings
    c = WH + (230,); ground(d)
    rock = math.sin(q * 3.2) * .35; cx, cy = 540, 360
    d.rounded_rectangle((cx - 34, cy - 150, cx + 34, cy + 90), 22, outline=c, width=6, fill=(255, 255, 255, 40))
    bar = [(cx - 230 * math.cos(rock), cy + 120 - 230 * math.sin(rock)), (cx + 230 * math.cos(rock), cy + 120 + 230 * math.sin(rock))]
    d.line(bar, fill=c, width=9); d.line((cx, cy + 90, cx, cy + 120), fill=c, width=6)
    jerk = math.sin(q * 6.4); fx = 540 + jerk * 40
    hand, neck, hip = figure(d, fx, GY, 1.1, 'up' if jerk > 0 else 'down', lean=jerk * .4)
    head = (neck[0] + jerk * .4 * 62 * 1.1 / 45 * 45 * .0, neck[1] - 40 * 1.1)
    for (sx, sy), (ex, ey) in ((bar[0], (hand[0] - 2 * (hand[0] - neck[0]), hand[1])), (bar[1], hand), (((bar[0][0] + bar[1][0]) / 2, (bar[0][1] + bar[1][1]) / 2), (neck[0], neck[1] - 70))):
        d.line((sx, sy, ex, ey), fill=(255, 255, 255, 140), width=2)
def frost(d, x, y, r, a):
    for k in range(6):
        ang = k * math.pi / 3; ex, ey = x + r * math.cos(ang), y + r * math.sin(ang); d.line((x, y, ex, ey), fill=MINT + (int(255 * a),), width=3)
        for u in (.5, .75):
            mx, my = x + r * u * math.cos(ang), y + r * u * math.sin(ang)
            for sg in (-1, 1): b = ang + sg * .6; d.line((mx, my, mx + r * .25 * math.cos(b), my + r * .25 * math.sin(b)), fill=MINT + (int(255 * a),), width=3)
def au6(im, d, q, T, i):                                   # a cold pull of scent
    ground(d); hand, neck, hip = figure(d, 420, GY, 1.15, 'hold'); px, py = hand[0] + 6, hand[1] - 12; device(d, px, py, 1.2, MINT)
    rng = random.Random(4)
    for k in range(9):
        ang = rng.uniform(0, 2 * math.pi); dist = 60 + 260 * eo((q - k * .08) / .9); r = rng.uniform(18, 34)
        a = max(0., 1 - max(0, q - .8) / 1.2) * eo((q - k * .08) / .2)
        if a > 0: frost(d, px + math.cos(ang) * dist, py + math.sin(ang) * dist * .8, r, a)
    head = (neck[0], neck[1] - 45)
    for j in range(3):
        ph = (q * .9 + j / 3) % 1.; pts = []
        for u in np.linspace(0, ph, 14):
            pts.append((px + (head[0] - px) * u + 40 * math.sin(u * 8 + j), py + (head[1] - py) * u))
        if len(pts) > 1: d.line(pts, fill=MINT + (int(200 * (1 - ph)),), width=4)
def graph_y(x): return GY - 60 - 640 * math.exp(-((x - 560) / 110) ** 2)
def au7(im, d, q, T, i):                                   # ride out the spike until your head clears
    ground(d); pts = [(x, graph_y(x)) for x in range(60, 1030, 10)]; d.line(pts, fill=(255, 255, 255, 200), width=5)
    p = min(1., q / (T * .95)); fx = 160 + 760 * p; fy = graph_y(fx)
    hand, neck, hip = figure(d, fx, fy, .75, 'up', lean=(.4 if fx < 560 else -.2))
    fog = 1 - eo((p - .55) / .35)
    if fog > 0:
        rng = random.Random(2)
        for k in range(8):
            ang = rng.uniform(0, 2 * math.pi); r = rng.uniform(30, 55); dist = 60 + 160 * (1 - fog)
            x = neck[0] + math.cos(ang) * dist; y = neck[1] - 40 + math.sin(ang) * dist * .7
            d.ellipse((x - r, y - r, x + r, y + r), fill=(160, 160, 170, int(120 * fog)))
def au8(im, d, q, T, i):                                   # toss the tube in the bin
    ground(d); bx = 780; c = WH + (230,)
    d.polygon([(bx - 110, GY - 300), (bx + 110, GY - 300), (bx + 85, GY), (bx - 85, GY)], outline=c); d.line([(bx - 110, GY - 300), (bx + 110, GY - 300), (bx + 85, GY), (bx - 85, GY), (bx - 110, GY - 300)], fill=c, width=6)
    for dx in (-45, 0, 45): d.line((bx + dx, GY - 260, bx + dx * .8, GY - 30), fill=(255, 255, 255, 120), width=4)
    tt0 = wt(i, 1) - S0[i]; fl = .7
    land = tt0 + fl; open_ = eo((q - tt0) / .2) * (1 - eo((q - land - .05) / .12))
    la = math.radians(-75 * open_); lx0, ly0 = bx - 120, GY - 305
    d.line((lx0, ly0, lx0 + 240 * math.cos(la), ly0 + 240 * math.sin(la)), fill=c, width=10)
    th = eo((q - tt0 + .25) / .3) if q < tt0 + .5 else 1.
    hand, _, _ = figure(d, 300, GY, 1., 'throw' if q > tt0 - .3 else 'hold', th=th)
    if q < tt0: device(d, hand[0] + 6, hand[1] - 10, 1.)
    elif q < land:
        u = (q - tt0) / fl; sx, sy = hand[0], hand[1]; ex, ey = bx, GY - 260
        x = sx + (ex - sx) * u; y = sy + (ey - sy) * u - 420 * math.sin(math.pi * u); device(d, x, y, 1.)
def au9(im, d, q, T, i):                                   # stand on your own two feet
    ground(d); p = eo(q / (T * .7)); s = .62 + .5 * p; fx = 540
    for dx in (-26, 26):
        a = eo((q - .2) / .4); d.ellipse((fx + dx * s - 30, GY - 10, fx + dx * s + 30, GY + 14), fill=MINT + (int(200 * a),))
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((fx - 220, GY - 50, fx + 220, GY + 50), fill=MINT + (int(50 * p),)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(20)))
    figure(d, fx, GY, s, 'down', lean=.7 * (1 - p))
def au10(im, d, q, T, i):                                  # end the audition: curtains close
    c = WH + (220,); ground(d); d.rectangle((70, 320, 1010, GY), outline=c, width=6)
    put(im, cached('aud', lambda: text_sprite('AUDITION', 50, FB, WH)), 540, 370, 1., .9)
    fx = 540 + 600 * eo((q - .05) / .9); figure(d, fx, GY, .9, 'down', walk=q * 10)
    cl = eo((q - .15) / (T * .75)); w = 470 * cl
    for sg in (-1, 1):
        x0 = 76 if sg < 0 else 1004 - w; x1 = 76 + w if sg < 0 else 1004
        if w < 4: continue
        cur = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(cur); cd.rectangle((x0, 410, x1, GY), fill=(25, 25, 28, 255)); im.alpha_composite(cur)
        for k in range(int(w // 46) + 1):
            x = (x0 + 23 + k * 46) if sg < 0 else (x1 - 23 - k * 46); d.line((x, 410, x, GY), fill=(255, 255, 255, 70), width=4)
        d.line((x1 if sg < 0 else x0, 410, x1 if sg < 0 else x0, GY), fill=c, width=5)
    d.rectangle((70, 400, 1010, 420), fill=WH + (200,))

# ================================================================== 'leash' scenes + FX2 motion engine (all new visuals)
from cf import alpha as _alpha, scaled as _scaled
PINK = (255, 92, 150); GRAV = (150, 138, 124)
def wl(i, j): return wt(i, j) - S0[i]
def sput(dst, spr, cx, cy, s=1., a=1.):                    # put() that survives sprites hanging off the frame
    if a <= .01: return
    sp = _alpha(_scaled(spr, s), a); x0, y0 = int(cx - sp.width / 2), int(cy - sp.height / 2)
    cx0, cy0 = max(0, -x0), max(0, -y0); cx1, cy1 = min(sp.width, W - x0), min(sp.height, H - y0)
    if cx1 <= cx0 or cy1 <= cy0: return
    dst.alpha_composite(sp.crop((cx0, cy0, cx1, cy1)), (x0 + cx0, y0 + cy0))
def fig2(d, x, gy, s=1., la=-110, ra=-70, crouch=0., lean=0., col=WH, a=255, hdy=0.):
    c = col + (int(a),); w = max(2, int(9 * s)); hip = (x, gy - (130 - 55 * crouch) * s)
    for sg in (-1, 1):
        knee = (x + sg * (13 + 34 * crouch) * s, gy - (65 - 8 * crouch) * s); d.line([hip, knee, (x + sg * 26 * s, gy)], fill=c, width=w, joint='curve')
    neck = (x + lean * 46 * s, hip[1] - 102 * s); d.line([hip, neck], fill=c, width=w); sh = (neck[0], neck[1] + 14 * s); hands = []
    for ang in (la, ra):
        r = math.radians(ang); h = (sh[0] + 80 * s * math.cos(r), sh[1] - 80 * s * math.sin(r)); d.line([sh, h], fill=c, width=w); hands.append(h)
    hd = (neck[0] + lean * 16 * s, neck[1] - 40 * s + hdy * s); r = 31 * s; d.ellipse((hd[0] - r, hd[1] - r, hd[0] + r, hd[1] + r), fill=c)
    return dict(hands=hands, neck=neck, head=hd, hip=hip, sh=sh)
def burst(d, cx, cy, q, n, seed, sp=600, life=.7, col=WH, g=0., size=7, a0=255):
    if q < 0 or q > life: return
    rng = random.Random(seed); u = q / life
    for k in range(n):
        ang = rng.uniform(0, 2 * math.pi); v = sp * rng.uniform(.35, 1.); x = cx + math.cos(ang) * v * q; y = cy + math.sin(ang) * v * q + g * q * q
        r = size * rng.uniform(.5, 1.) * (1 - .6 * u); d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(a0 * (1 - u)),))
def ring(d, cx, cy, r, col=WH, a=1., w=5):
    if a > 0 and r > 0: d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col + (int(255 * max(0, min(1, a))),), width=w)
def rdev(d, x, y, ang, s=1., col=WH, a=255):
    ca, sa = math.cos(ang), math.sin(ang); pts = [(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in ((-10 * s, -40 * s), (10 * s, -40 * s), (10 * s, 32 * s), (-10 * s, 32 * s))]
    d.polygon(pts, fill=col + (int(a * .35),), outline=col + (a,), width=max(2, int(4 * s)))
def blobs(d, cx, cy, s, col, a, seed=1, n=7):
    rng = random.Random(seed)
    for k in range(n):
        dx, dy, r = rng.uniform(-1, 1) * 150 * s, rng.uniform(-.5, .5) * 70 * s, rng.uniform(55, 95) * s
        d.ellipse((cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r), fill=col + (int(a),))
def lz0(im, d, q, T, i):                                   # ten pounds burning into a strawberry cloud
    ground(d); f = fig2(d, 250, GY, 1.05, ra=58); hx, hy = f['hands'][1]; device(d, hx + 6, hy - 10, 1., PINK)
    for k in range(12):
        age = q - k * .17
        if age <= 0: continue
        x = f['head'][0] + 50 + age * 170 + k * 6; y = f['head'][1] - age * 210; r = 18 + age * 55
        d.ellipse((x - r, y - r, x + r, y + r), fill=PINK + (int(max(0, 150 * (1 - age / 2.4))),))
    x0, y0, x1, y1 = 600, 560, 970, 780; p = eo((q - .3) / (T * .85)); by = y0 + (y1 - y0) * p
    if by < y1 - 4:
        d.rectangle((x0, by, x1, y1), outline=WH + (230,), width=5, fill=(255, 255, 255, 14)); (d.rectangle((x0 + 18, max(by, y0 + 18), x1 - 18, y1 - 18), outline=(255, 255, 255, 90), width=2) if max(by, y0 + 18) < y1 - 18 else None)
        sput(im, cached('ten', lambda: text_sprite('£10', 110, FB, WH)), (x0 + x1) / 2, (y0 + y1) / 2, 1., max(0, min(1, ((y0 + y1) / 2 - by) / 50)))
        if p > 0: d.line([(x, by + math.sin(x * .25 + q * 22) * 7) for x in range(x0, x1 + 1, 14)], fill=ORG + (255,), width=6)
    rng = random.Random(3)
    for k in range(40):
        b = rng.uniform(.3, T); age = q - b
        if age < 0 or age > 1.2: continue
        x = rng.uniform(x0, x1) + math.sin(age * 6 + k) * 20; y = y0 + (y1 - y0) * eo((b - .3) / (T * .85)) - age * 380; r = 5 * (1 - age / 1.2) + 2
        d.ellipse((x - r, y - r, x + r, y + r), fill=(ORG if age < .4 else PINK) + (int(230 * (1 - age / 1.2)),))
    blobs(d, 785, 420 - 60 * p, .5 + .8 * p, PINK, 60 * p, seed=4)
def lz1(im, d, q, T, i):                                   # too weak to say no
    tw = wl(i, 4); k = eo((q - tw) / .25); cy = 260 + 330 * eo(q / T) + 90 * k
    blobs(d, 540, cy, 1.9, PINK, 85, seed=9, n=9); ground(d)
    f = fig2(d, 540, GY, 1.15, la=120 - 200 * k, ra=60 - 130 * k, crouch=.15 + .85 * k, lean=.35 * k, hdy=30 * k)
    if q < tw:
        bx, by = 540, f['head'][1] - 150; d.rounded_rectangle((bx - 110, by - 70, bx + 110, by + 70), 34, outline=WH + (240,), width=6); d.polygon([(bx - 20, by + 68), (bx + 10, by + 68), (bx - 10, by + 110)], fill=WH + (240,))
        sput(im, cached('nob', lambda: text_sprite('NO', 96, FB, WH)), bx, by, 1. - .25 * eo((q - tw + .35) / .35), 1.)
    else: burst(d, 540, f['head'][1] - 150, q - tw, 26, 5, 700, .6, WH, 900)
def lz2(im, d, q, T, i):                                   # phone buzzes
    on = q > .08 and (q % .5) < .3; jx = math.sin(q * 130) * 11 if on else 0; cx, cy = 540 + jx, 700
    for k in range(4):
        r = ((q - k * .5) % 2.) * 520
        if q - k * .5 > 0: ring(d, 540, 700, 200 + r, WH, .5 * (1 - r / 1040), 4)
    d.rounded_rectangle((cx - 190, cy - 360, cx + 190, cy + 360), 52, outline=WH + (255,), width=8, fill=(0, 0, 0, 255)); d.rounded_rectangle((cx - 50, cy - 340, cx + 50, cy - 318), 11, fill=WH + (200,))
    for k in range(5):
        tk = .15 + k * .3
        if q < tk: continue
        y = cy - 260 + k * 120; sl = 420 * (1 - eo((q - tk) / .18))
        d.rounded_rectangle((cx - 165 + sl, y, cx + 165 + sl, y + 96), 18, outline=WH + (200,), width=3, fill=(255, 255, 255, 25))
        d.ellipse((cx - 145 + sl, y + 22, cx - 93 + sl, y + 74), fill=PINK + (230,)); d.line((cx - 75 + sl, y + 36, cx + 120 + sl, y + 36), fill=WH + (200,), width=6); d.line((cx - 75 + sl, y + 62, cx + 60 + sl, y + 62), fill=(255, 255, 255, 120), width=6)
    if on:
        for sg in (-1, 1):
            for k in range(3): r = 230 + k * 45; d.arc((cx - r, cy - r, cx + r, cy + r), (0 if sg > 0 else 180) - 18, (0 if sg > 0 else 180) + 18, fill=WH + (220 - 60 * k,), width=7)
    ground(d)
def lz3(im, d, q, T, i):                                   # trained dog on a leash, waiting for a biscuit
    ground(d); c = WH + (255,); w = 9; bob = math.sin(q * 15) * 9 - 26 * eo((q - wl(i, 14) + .1) / .15)
    shd = (370, GY - 150 + bob * .3); hip = (590, GY - 140)
    d.line([shd, hip], fill=c, width=w)
    for (bx, fx) in ((shd[0], -14), (shd[0], 26), (hip[0], -14), (hip[0], 26)):
        st = math.sin(q * 15 + fx) * 8; d.line([(bx, shd[1] if bx == shd[0] else hip[1]), (bx + fx + st, GY)], fill=c, width=w)
    hd = (300, GY - 215 + bob); d.line([shd, hd], fill=c, width=w); d.ellipse((hd[0] - 33, hd[1] - 33, hd[0] + 33, hd[1] + 33), fill=c)
    wag = math.radians(55 + 38 * math.sin(q * 26)); d.line([hip, (hip[0] + 85 * math.cos(wag), hip[1] - 85 * math.sin(wag))], fill=c, width=7)
    ring(d, shd[0] - 34, shd[1] - 32, 20, ORG, 1., 6)
    vx, vy = 820, 330; d.rounded_rectangle((vx - 38, vy - 170, vx + 38, vy + 130), 24, outline=PINK + (255,), width=8, fill=PINK + (60,))
    sw = math.sin(q * 3.1); d.line([(vx, vy + 130), (vx - 40 + sw * 25, vy + 330), (shd[0] - 34, shd[1] - 32)], fill=WH + (200,), width=4, joint='curve')
    bx, by = 520 + sw * 60, 860; d.line([(vx - 38, vy + 40), (bx, by - 30)], fill=(255, 255, 255, 140), width=3)
    d.rounded_rectangle((bx - 50, by - 30, bx + 50, by + 30), 12, outline=ORG + (255,), width=6, fill=ORG + (50,))
    for dx, dy in ((-25, -8), (0, 8), (25, -8)): d.ellipse((bx + dx - 4, by + dy - 4, bx + dx + 4, by + dy + 4), fill=ORG + (255,))
def lz4(im, d, q, T, i):                                   # coughing in the shower
    for y in range(380, GY, 70): d.line((560, y, 1000, y), fill=(255, 255, 255, 22), width=2)
    for x in range(560, 1001, 70): d.line((x, 380, x, GY), fill=(255, 255, 255, 22), width=2)
    c = WH + (230,); d.line([(1000, 250), (700, 250), (700, 320)], fill=c, width=10, joint='curve'); d.chord((600, 300, 800, 400), 180, 360, fill=WH + (60,), outline=c, width=6)
    rng = random.Random(8)
    for k in range(70):
        x0 = rng.uniform(615, 785); sp = rng.uniform(1300, 1800); y = 360 + ((rng.uniform(0, 900) + q * sp) % (GY - 360)); x = 700 + (x0 - 700) * (1 + (y - 360) / 700)
        d.line((x, y, x, y + 34), fill=(200, 230, 255, 120), width=3)
    ground(d); cs = [.22, .62, 1.0]; cg = sum(math.exp(-(q - t) / .12) for t in cs if q >= t)
    f = fig2(d, 680, GY, 1.1, la=-150, ra=170, crouch=.25, lean=.55 + .15 * min(1, cg), hdy=12 * min(1, cg))
    for t in cs:
        u = q - t
        if 0 <= u < .45:
            hx, hy = f['head']
            for k in range(3): r = 50 + k * 34 + u * 260; d.arc((hx - r, hy - r, hx + r, hy + r), 150, 210, fill=WH + (int(230 * (1 - u / .45)),), width=7)
def lz5(im, d, q, T, i):                                   # hiding behind bins under a searchlight
    src = (1080, 120); ang = math.radians(118 + 22 * math.sin(q * 3.0 + .4)); L = 1800
    for half, al in ((7, 34), (4, 30)):
        a1, a2 = ang - math.radians(half), ang + math.radians(half); La, Lb = (GY - src[1]) / math.sin(a1), (GY - src[1]) / math.sin(a2); d.polygon([src, (src[0] + La * math.cos(a1), GY), (src[0] + Lb * math.cos(a2), GY)], fill=(255, 255, 255, al))
    ty = GY - 330; lx = src[0] + (ty - src[1]) / math.tan(ang); duck = 90 * max(0, 1 - abs(lx - 530) / 260)
    ground(d); fig2(d, 530, GY + duck, 1.1, la=60, ra=120, crouch=.3)
    for k in range(5):
        age = (q + k * .4) % 2.
        x = 560 + age * 40 + math.sin(age * 5) * 15; y = ty - 40 - age * 230; r = 14 + age * 30; d.ellipse((x - r, y - r, x + r, y + r), fill=PINK + (int(110 * (1 - age / 2)),))
    for bx in (395, 665):
        d.polygon([(bx - 120, ty), (bx + 120, ty), (bx + 104, GY - 26), (bx - 104, GY - 26)], fill=(0, 0, 0, 255), outline=WH + (240,), width=6)
        d.rounded_rectangle((bx - 132, ty - 34, bx + 132, ty), 8, fill=(0, 0, 0, 255), outline=WH + (240,), width=6)
        for dx in (-70, 70): ring(d, bx + dx, GY - 18, 18, WH, .9, 5)
        for dx in (-50, 0, 50): d.line((bx + dx, ty + 40, bx + dx * .9, GY - 60), fill=(255, 255, 255, 70), width=4)
def lz6(im, d, q, T, i):                                   # "just unwinding" with a growing nose
    ground(d); c = WH + (230,); ty = GY - 170
    d.rounded_rectangle((380, ty - 150, 820, ty - 120), 12, outline=c, width=5); d.rounded_rectangle((380, ty, 820, ty + 60), 12, outline=c, width=5)
    for x in (360, 820): d.rounded_rectangle((x, ty - 70, x + 40, ty + 60), 12, outline=c, width=5)
    hd = seated(d, 560, ty, 1.15, 255, -.1); d.line([(560 + 80, ty - 4), (560 + 95, GY)], fill=WH + (255,), width=9)
    for x, sc in ((150, .75), (260, .7)): fig2(d, x, GY, sc, la=-100, ra=-80, lean=-.15 * eo((q - wl(i, 4)) / .4))
    t4 = wl(i, 4); nl = 22 + 300 * eo((q - t4) / .9); y = hd[1] + 6; d.line([(hd[0] + 26, y), (hd[0] + 26 + nl, y + 6)], fill=WH + (255,), width=10)
    if nl > 220: lf = eo((nl - 220) / 80); d.ellipse((hd[0] + 26 + nl * .8 - 20 * lf, y - 30 * lf, hd[0] + 26 + nl * .8 + 20 * lf, y), fill=MINT + (220,))
    if q > t4 - .15:
        a = eo((q - t4 + .15) / .15); bx, by = 520, 560; d.rounded_rectangle((bx - 250, by - 80, bx + 250, by + 80), 40, outline=WH + (int(240 * a),), width=6)
        d.polygon([(bx + 20, by + 78), (bx + 60, by + 78), (bx + 30, by + 140)], fill=WH + (int(240 * a),))
        sput(im, cached('unw', lambda: text_sprite('"just unwinding"', 54, FB, WH)), bx, by, 1., a)
def lz7(im, d, q, T, i):                                   # chest like wet gravel
    br = 1 + .035 * math.sin(q * 5); cx = 540; c = WH + (220,)
    d.line((cx, 460, cx, 1080), fill=c, width=10)
    for k in range(7):
        y = 520 + k * 72; wd = (230 - k * 8) * br
        for sg in (-1, 1): d.line([(cx, y), (cx + sg * wd * .75, y + 18), (cx + sg * wd, y + 90)], fill=c, width=8, joint='curve')
    rng = random.Random(6)
    for sg in (-1, 1):
        lx, ly, rw, rh = cx + sg * 115 * br, 760, 95 * br, 230
        d.ellipse((lx - rw, ly - rh, lx + rw, ly + rh), outline=GRAV + (200,), width=5)
        for k in range(34):
            a = rng.uniform(0, 2 * math.pi); rr = math.sqrt(rng.random()) * .85; x = lx + math.cos(a) * rw * rr + math.sin(q * 41 + k) * 3; y = ly + math.sin(a) * rh * rr + math.cos(q * 37 + k * 2) * 3
            sz = rng.uniform(7, 14); pts = [(x + sz * math.cos(t + k), y + sz * .8 * math.sin(t + k)) for t in np.linspace(0, 2 * math.pi, 6)[:-1]]
            d.polygon(pts, fill=GRAV + (230,))
            if (k + int(q * 12)) % 9 == 0: d.ellipse((x - 3, y - 6, x + 3, y), fill=WH + (255,))
    pts = []
    for x in range(60, 1021, 12):
        j = x // 12 + int(q * 40); n = math.sin(j * 1.7) * math.sin(j * .31) + .5 * math.sin(j * 4.1); env = .4 + .6 * abs(math.sin(q * 6 + x * .004))
        pts.append((x, 1170 + n * 34 * env))
    d.line(pts, fill=GRAV + (255,), width=4); ground(d)
def lz8(im, d, q, T, i):                                   # the funniest part?
    fl = 0. if q < .05 else (1. if q > .3 else (1. if int(q * 40) % 3 else .25))
    d.polygon([(470, 0), (610, 0), (820, GY), (260, GY)], fill=(255, 255, 255, int(30 * fl))); d.ellipse((260, GY - 40, 820, GY + 40), fill=(255, 255, 255, int(45 * fl)))
    ground(d); c = WH + (240,); d.line((460, GY, 540, GY - 10), fill=c, width=6); d.line((620, GY, 540, GY - 10), fill=c, width=6); d.line((540, GY - 10, 540, GY - 330), fill=c, width=6)
    d.rounded_rectangle((520, GY - 400, 560, GY - 320), 18, outline=c, width=6, fill=WH + (80,))
    fig2(d, 650, GY, 1.05, la=170, ra=40 + 30 * math.sin(q * 8), a=int(255 * max(.25, fl)))
    if q < .3: y = -180 + 820 * (q / .3) ** 2
    else: u = q - .3; y = 640 - abs(math.sin(u * 11)) * 150 * math.exp(-u * 5)
    sput(im, cached('qm', lambda: text_sprite('?', 360, FB, ORG)), 290, y, 1., 1.)
def lz9(im, d, q, T, i):                                   # can't even feel the buzz
    cx, cy, R = 540, 960, 320; c = WH + (230,)
    d.arc((cx - R, cy - R, cx + R, cy + R), 180, 360, fill=c, width=8); d.arc((cx - R + 24, cy - R + 24, cx + R - 24, cy + R - 24), 180, 215, fill=RED + (230,), width=16)
    for k in range(11): a = math.radians(180 + k * 18); d.line((cx + (R - 40) * math.cos(a), cy + (R - 40) * math.sin(a), cx + (R - 10) * math.cos(a), cy + (R - 10) * math.sin(a)), fill=c, width=5)
    sput(im, cached('bzl', lambda: text_sprite('B U Z Z', 50, FB, WH)), cx, cy - 110, 1., 1.)
    tb = wl(i, 5); p = eo((q - tb + .25) / .45); ang = math.radians(310 - 120 * p + math.sin(q * 34) * 6 * (1 - p) + math.sin(q * 9) * 4 * p * math.exp(-(q - tb) * 3 if q > tb else 0))
    d.line((cx, cy, cx + (R - 60) * math.cos(ang), cy + (R - 60) * math.sin(ang)), fill=RED + (255,), width=10); d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=WH + (255,))
    fl = 0 if q > tb else (1 if (int(q * 31) % 4) else .1) * (1 - q / max(tb, .1) * .6)
    bolt = [(560, 300), (470, 470), (535, 470), (500, 610), (620, 410), (555, 410), (600, 300)]
    if fl > 0: d.polygon(bolt, fill=ORG + (int(200 * fl),), outline=WH + (int(255 * fl),), width=5)
    else: d.line(bolt + [bolt[0]], fill=(255, 255, 255, 50), width=3)
    ground(d); fig2(d, 140, GY, .7, la=-95, ra=-85, lean=.5, hdy=12)
def lz10(im, d, q, T, i):                                  # paying to stop the shakes for thirty seconds
    ground(d); c = WH + (235,); mx = 700
    d.line((mx, GY, mx, 860), fill=c, width=14); d.rounded_rectangle((mx - 150, 380, mx + 150, 860), 50, outline=c, width=8, fill=(0, 0, 0, 255))
    d.rounded_rectangle((mx - 110, 430, mx + 110, 560), 14, outline=RED + (230,), width=5); secs = max(0, 30 - int(q / (T * .9) * 30))
    sput(im, text_sprite(f'0:{secs:02d}', 80, MB, RED), mx, 495, 1., 1.); d.rounded_rectangle((mx - 40, 640, mx + 40, 656), 6, fill=WH + (255,))
    sput(im, cached('poundm', lambda: text_sprite('£', 70, FB, WH)), mx, 760, 1., .8)
    still = any(0 <= q - (.15 + k * .7 + .45) < .4 for k in range(4)); sh = 0 if still else math.sin(q * 55) * 9
    f = fig2(d, 330 + sh, GY, 1.05, ra=20); hx, hy = f['hands'][1]
    for k in range(4):
        u = (q - (.15 + k * .7)) / .45
        if 0 <= u <= 1: x = hx + (mx - hx) * u; y = hy + (648 - hy) * u - 260 * math.sin(math.pi * u); ring(d, x, y, 24, ORG, 1., 7)
        if 1 < u < 1.6: burst(d, mx, 648, (u - 1) * .45, 10, 20 + k, 300, .3, ORG)
def lz11(im, d, q, T, i):                                  # pull the inhaler out when the urge hits
    ground(d); dr = eo((q - .05) / .18); f = fig2(d, 420, GY, 1.2, ra=-70 + 130 * dr, la=-115)
    hx, hy = f['hands'][1]
    if q > .12: device(d, hx + 6, hy - 12, 1.3, MINT)
    if .05 < q < .4:
        for k in range(6): a = math.radians(-70 + 130 * max(0, dr - .08 * k)); sh = f['sh']; d.line((sh[0] + 60 * math.cos(a), sh[1] - 60 * math.sin(a), sh[0] + 120 * math.cos(a), sh[1] - 120 * math.sin(a)), fill=MINT + (int(160 * (1 - k / 6)),), width=5)
    burst(d, hx, hy - 12, q - .22, 22, 11, 700, .5, MINT)
    th = wl(i, 7); r = (q - (th - .34)) * 1700
    if r > 0:
        for k in range(3):
            rr = r - k * 70
            if 0 < rr < 640: d.arc((1120 - rr, GY - 260 - rr, 1120 + rr, GY - 260 + rr), 135, 225, fill=RED + (int(255 * (1 - rr / 640)),), width=10)
    hit = q - th; ra = 230 + 40 * eo(hit / .2) if hit > 0 else 230
    ring(d, 420, GY - 180, ra, MINT, .25 + (.75 * math.exp(-hit / .3) if hit > 0 else 0), 6)
    burst(d, 650, GY - 200, hit, 24, 12, 600, .55, RED, 600)
def bez(p0, p1, p2, u): return ((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0], (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1])
def lz12(im, d, q, T, i):                                  # hijack the hand-to-mouth reflex
    ground(d); f = fig2(d, 360, GY, 1.3, la=-110, ra=-60); hd = f['head']
    p0, p1, p2 = (f['hands'][1][0] + 30, f['hands'][1][1]), (820, GY - 520), (hd[0] + 44, hd[1] + 8)
    for k in range(26):
        u = k / 25; x, y = bez(p0, p1, p2, u); d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=WH + (int(110 + 100 * (((k / 25) - q * 1.4) % 1 < .15)),))
    ax, ay = bez(p0, p1, p2, .96); d.polygon([(p2[0], p2[1]), (ax + 10, ay - 26), (ax + 24, ay + 14)], fill=WH + (200,))
    tk = .38
    if q < tk: x, y = bez(p0, p1, p2, .45 * q / tk); rdev(d, x, y, 0, 1.3, PINK)
    else:
        u = q - tk; x0, y0 = bez(p0, p1, p2, .45); rdev(d, x0 + 900 * u, y0 - 700 * u + 1600 * u * u, u * 14, 1.3, PINK, int(255 * max(0, 1 - u / .8)))
        burst(d, x0, y0, u, 24, 13, 650, .5, PINK); ring(d, x0, y0, 40 + u * 600, WH, 1 - u / .4, 6)
        v = eo((q - tk - .05) / .9); x, y = bez(p0, p1, p2, v); rdev(d, x, y, 0, 1.3, MINT)
        for k in range(1, 6): xx, yy = bez(p0, p1, p2, max(0, v - k * .04)); d.ellipse((xx - 9 + k, yy - 9 + k, xx + 9 - k, yy + 9 - k), fill=MINT + (int(160 * (1 - k / 6)),))
def lz13(im, d, q, T, i):                                  # starve the nicotine out of your system
    p = eo(q / (T * .85)); ground(d)
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((540 - 260, GY - 520, 540 + 260, GY + 20), fill=MINT + (int(55 * p),)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(40)))
    f = fig2(d, 540, GY, 1.5, la=-115, ra=-65)
    segs = [(f['hip'], f['neck']), (f['sh'], f['hands'][0]), (f['sh'], f['hands'][1]), (f['hip'], (540 - 39, GY)), (f['hip'], (540 + 39, GY)), (f['head'], f['head'])]
    rng = random.Random(14)
    for k in range(110):
        (a0, a1) = segs[k % len(segs)]; u = rng.random(); x = a0[0] + (a1[0] - a0[0]) * u + rng.uniform(-8, 8); y = a0[1] + (a1[1] - a0[1]) * u + rng.uniform(-8, 8)
        if a0 == a1: x += rng.uniform(-24, 24); y += rng.uniform(-24, 24)
        tk = rng.uniform(.05, T * .8); age = q - tk; sz = rng.uniform(5, 9)
        if age > 0:
            y += 1400 * age * age; x += math.sin(age * 9 + k) * 12
            if y > GY: fa = 1 - (y - GY) / 160; y = GY + 4; x += (k % 7 - 3) * age * 40
            else: fa = 1.
            if fa <= 0: continue
        else: fa = 1.; x += math.sin(q * 30 + k) * 2
        d.ellipse((x - sz, y - sz, x + sz, y + sz), fill=RED + (int(240 * fa),))
def lz14(im, d, q, T, i):                                  # throw the inhaler in the bin too
    ground(d); bx = 790; c = WH + (240,); ty = GY - 290; tt = wl(i, 2); tl = wl(i, 7); tz = wl(i, 8)
    lid = 0 if q < tt else (eo((q - tt) / .2) if q < tz else 1 - eo((q - tz) / .1))
    if lid > .05: rdev(d, bx - 20, ty - 20, .5, 1.5, PINK)
    if tt < q < tz + .02:
        u = min(1, (q - tt) / (tl - tt + .05)); x = 300 + (bx - 300) * u; y = GY - 300 + (ty - 20 - GY + 300) * u - 560 * math.sin(math.pi * u)
        for k in range(1, 8):
            uu = max(0, u - k * .045); xx = 300 + (bx - 300) * uu; yy = GY - 300 + (ty - 20 - GY + 300) * uu - 560 * math.sin(math.pi * uu); d.ellipse((xx - 6, yy - 6, xx + 6, yy + 6), fill=MINT + (int(170 * (1 - k / 8)),))
        rdev(d, x, y, u * 4 * math.pi, 1.5, MINT)
    d.polygon([(bx - 130, ty), (bx + 130, ty), (bx + 110, GY), (bx - 110, GY)], fill=(0, 0, 0, 255), outline=c, width=7)
    hx, hy = bx + 140, ty - 4; a = math.radians(180 + 80 * lid); d.line((hx, hy, hx + 285 * math.cos(a), hy - 285 * math.sin(a) * -1 if False else hy + 285 * math.sin(a)), fill=c, width=12)
    d.line((bx + 60, GY - 4, bx + 110, GY - 30), fill=c, width=8)
    burst(d, bx, ty, q - tz, 30, 15, 500, .6, (180, 180, 180), 400, 9); ring(d, bx, ty, (q - tz) * 900, MINT, 1 - (q - tz) / .35 if q > tz else 0, 6)
    th = eo((q - tt + .2) / .25) if q < tt + .3 else 1.; cel = eo((q - tz) / .2)
    f = fig2(d, 260, GY, 1.05, la=-110 + 230 * cel, ra=(200 - 150 * th) if cel == 0 else 50 + 10 * math.sin(q * 20))
    if q < tt: device(d, f['hands'][1][0] + 6, f['hands'][1][1] - 10, 1., MINT)
def lz15(im, d, q, T, i):                                  # no more leash: the chain snaps
    ts = wl(i, 2); sn = q - ts; st = eo(sn / .3) if sn > 0 else 0
    ground(d); f = fig2(d, 520, GY, 1.2, la=-115 + 60 * st, ra=-65 - 60 * st, lean=.4 * (1 - st), hdy=18 * (1 - st))
    p0 = (f['neck'][0] + 10, f['neck'][1] - 4); p1 = (1000, 220); n = 16; ring(d, p0[0], p0[1] + 4, 22, ORG, 1., 6)
    for k in range(n):
        u = (k + .5) / n; x = p0[0] + (p1[0] - p0[0]) * u; y = p0[1] + (p1[1] - p0[1]) * u + 60 * math.sin(math.pi * u)
        if sn > 0:
            far = k - n / 2; v = 260 + 120 * abs(far) ** .5
            if k >= n // 2: x += v * sn * .8; y -= v * sn * 1.3
            else: x -= 140 * sn * (k / n); y += 1500 * sn * sn * (1 - k / n) - 200 * sn
            if abs(far + .5) < 1.6: x += (far + .5) * 400 * sn; y += -300 * sn + 1800 * sn * sn
        rx, ry = (26, 14) if k % 2 else (14, 22); d.ellipse((x - rx, y - ry, x + rx, y + ry), outline=WH + (230,), width=6)
    mx, my = p0[0] + (p1[0] - p0[0]) * .5, p0[1] + (p1[1] - p0[1]) * .5 + 60
    burst(d, mx, my, sn, 34, 16, 900, .55, ORG, 500, 6); ring(d, mx, my, max(0, sn) * 1300, WH, 1 - sn / .4 if sn > 0 else 0, 8)
def lz16(im, d, q, T, i):                                  # no more coughing: one clean deep breath
    ground(d); p = eo(q / T); f = fig2(d, 540, GY, 1.4, la=-140 + 20 * p, ra=-40 - 20 * p, hdy=-6 * p); hx, hy = f['head']
    cx, cy = (f['neck'][0] + f['hip'][0]) / 2, (f['neck'][1] + f['hip'][1]) / 2; r = 55 + 30 * p; d.ellipse((cx - r * 1.1, cy - r, cx + r * 1.1, cy + r), outline=MINT + (int(200 * p),), width=5)
    for k in range(6):
        u = (q * .9 + k / 6) % 1; rr = 520 * (1 - u); ring(d, hx, hy, rr, MINT, .6 * u * (1 - u) * 4 * .5, 4)
    rng = random.Random(17)
    for k in range(40):
        a = rng.uniform(0, 2 * math.pi); u = (q * rng.uniform(.5, .9) + rng.random()) % 1; dist = 600 * (1 - u)
        x, y = hx + math.cos(a) * dist, hy + math.sin(a) * dist * .8; s = 3 + 3 * u; d.ellipse((x - s, y - s, x + s, y + s), fill=MINT + (int(200 * u),))
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((540 - 380 * p, GY - 30, 540 + 380 * p, GY + 30), fill=MINT + (120,)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(18)))
def lz17(im, d, q, T, i):                                  # no more excuses: excuse cards shatter
    ground(d); cards = [('STRESS', 190, 520), ('JUST ONE', 540, 420), ('UNWINDING', 890, 520)]
    for k, (txt, cx, cy) in enumerate(cards):
        tb = wl(i, k); u = q - tb; hw, hh = 160, 85
        if u < 0:
            fl = 1 + .06 * math.sin(q * 3 + k); d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), 14, outline=WH + (230,), width=5, fill=(255, 255, 255, 18))
            spr = cached(('exc', txt), lambda txt=txt: text_sprite(txt, 46, FB, WH)); sput(im, spr, cx, cy, min(1., 280 / spr.width), 1.)
        elif u < .9:
            per = [(cx - hw + 2 * hw * t, cy - hh) for t in (0, .33, .66)] + [(cx + hw, cy - hh + 2 * hh * t) for t in (0, .5)] + [(cx + hw - 2 * hw * t, cy + hh) for t in (0, .33, .66)] + [(cx - hw, cy + hh - 2 * hh * t) for t in (0, .5)]
            rng = random.Random(30 + k); ctr = (cx + rng.uniform(-30, 30), cy + rng.uniform(-20, 20))
            for j in range(len(per)):
                tri = [ctr, per[j], per[(j + 1) % len(per)]]; gx = sum(p[0] for p in tri) / 3; gy = sum(p[1] for p in tri) / 3
                dx, dy = gx - cx, gy - cy; nrm = math.hypot(dx, dy) + 1e-3; sp = rng.uniform(500, 900); rot = rng.uniform(-8, 8) * u
                ox, oy = dx / nrm * sp * u, dy / nrm * sp * u + 1400 * u * u; cr, sr = math.cos(rot), math.sin(rot)
                pts = [(gx + ox + (px - gx) * cr - (py - gy) * sr, gy + oy + (px - gx) * sr + (py - gy) * cr) for px, py in tri]
                d.polygon(pts, outline=WH + (int(230 * (1 - u / .9)),), width=3, fill=(255, 255, 255, int(40 * (1 - u / .9))))
            ring(d, cx, cy, u * 700, WH, 1 - u / .3, 6)
    s = .55 + .85 * eo(q / T); fig2(d, 540, GY, s, la=-115, ra=-65 + 10 * math.sin(q * 9))
LZ = [lz0, lz1, lz2, lz3, lz4, lz5, lz6, lz7, lz8, lz9, lz10, lz11, lz12, lz13, lz14, lz15, lz16, lz17]
LZ_ACC = [RED] * 11 + [(70, 240, 170)] * 7
def keyword2(im, txt, q, acc):
    if not txt.strip(): return
    ws = txt.split(); sprs = [cached(('kw2', w, j == len(ws) - 1, acc), lambda w=w, j=j: text_sprite(' '.join(w), 60, FB, acc if j == len(ws) - 1 else (235, 235, 235), pad=8)) for j, w in enumerate(ws)]
    gap = 44; tot = sum(s.width for s in sprs) + gap * (len(ws) - 1); sc = min(1., 980 / tot); x = W / 2 - tot * sc / 2
    for j, spr in enumerate(sprs):
        st = .06 + j * .09; wx = x + spr.width * sc / 2; x += (spr.width + gap) * sc
        if q < st: continue
        u = (q - st) / .2; s = sc * (1 + .7 * (1 - eo(u))); sput(im, spr, wx, GY + 125 - 6 * (1 - eo(u)), s, eo((q - st) / .07))
def dust(d, t):
    rng = random.Random(99)
    for k in range(55):
        x = (rng.random() * W + t * rng.uniform(-14, 14)) % W; y = (rng.random() * H - t * rng.uniform(10, 34)) % H; r = rng.uniform(1.3, 3.2)
        a = int(rng.uniform(25, 75) * (.6 + .4 * math.sin(t * rng.uniform(1, 3) + k))); d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, a))
def impact(t):
    v = 0.
    for h, w in HITS:
        if 0 <= t - h < .6: v += w * math.exp(-(t - h) / .13)
    return min(1.4, v)

SCENES = {'lungs': SC_LUNGS, 'chain': [cc0, cc1, cc2, cc3, cc4, cc5, cc6, cc7, cc8], 'scam': [ka0, ka1, ka2, ka3, ka4, ka5, ka6, ka7, ka8, ka9], 'runplace': [rp0, rp1, rp2, rp3, rp4, rp5, rp6, rp7, rp8, rp9, rp10], 'audition': [au0, au1, au2, au3, au4, au5, au6, au7, au8, au9, au10], 'leash': LZ}.get(NAME)
FX2 = NAME in ('leash',)
_EXT = f'{HERE}/sc_{NAME}.py'
if os.path.exists(_EXT):
    exec(open(_EXT).read()); SCENES = SC; FX2 = True
    _sol = VIDEOS[NAME]['sol']; LZ_ACC = [RED] * _sol + [(70, 240, 170)] * (len(LN) - _sol)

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
        if FX2: dust(d, t)
        SCENES[i](lay, d, q, T, i)
        if FX2: keyword2(lay, LN[i]['kw'], q, LZ_ACC[i])
        else: keyword(lay, LN[i]['kw'], q)
        a = cached('bg', bg).copy() + glowify(lay)
        if FX2:                                              # punch-in cut, impact zoom, camera shake, chromatic split, flash
            im_ = impact(t); z = 1.05 + .06 * eo(q / T) + .06 * im_ + .14 * (1 - eo(q / .18)); sx = im_ * 20 * math.sin(t * 93.1); sy = im_ * 15 * math.cos(t * 71.3)
            im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); cw, ch = W / z, H / z; cx, cy = W / 2 + sx, GY - 250 + sy
            x0 = min(max(0, cx - cw / 2), W - cw); y0 = min(max(0, cy - ch / 2), H - ch)
            a = np.asarray(im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))).astype(np.float32)
            k = int(round(im_ * 8 + 10 * max(0, 1 - q / .14)))
            if k: a[..., 0] = np.roll(a[..., 0], k, axis=1); a[..., 2] = np.roll(a[..., 2], -k, axis=1)
            a = a * (.35 + .65 * eo(q / .05)) + 255 * .22 * max(0, 1 - q / .08)
            Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB').save(f'{OUT}/f{fi:04d}.jpg', quality=92); return fi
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
