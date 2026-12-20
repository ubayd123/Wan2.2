STN = (225, 190, 80); GRN = (70, 240, 170); DEN = (70, 100, 170)
def fi0(im, d, q, T, i):                                   # look at your fingers: the magnifier finds the stains
    c = WH + (240,); y0 = 1250
    for k, (x, L) in enumerate(((260, 500), (420, 600), (580, 620), (740, 560))):
        d.rounded_rectangle((x - 58, y0 - L, x + 58, y0 + 60), 58, outline=c, width=9, fill=(0, 0, 0, 255)); d.line((x - 30, y0 - L * .55, x + 30, y0 - L * .55), fill=(255, 255, 255, 90), width=4)
    mx = 300 + 420 * (.5 - .5 * math.cos(q * 2.4)); my = 760 + 40 * math.sin(q * 3); R = 150
    mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).ellipse((mx - R, my - R, mx + R, my + R), fill=255)
    st = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    for x, L in ((420, 600), (580, 620)): sd.rounded_rectangle((x - 50, y0 - L + 8, x + 50, y0 - L + 230), 50, fill=STN + (200,)); sd.ellipse((x - 30, y0 - L + 60, x + 20, y0 - L + 120), fill=(160, 120, 40, 200))
    clear = Image.new('RGBA', (W, H), (0, 0, 0, 0)); im.alpha_composite(Image.composite(st, clear, mask))
    ring(d, mx, my, R, WH, 1., 12); d.line((mx + R * .7, my + R * .7, mx + R * 1.6, my + R * 1.6), fill=WH + (255,), width=26)
def fi1(im, d, q, T, i):                                   # look at your teeth: the shade chart slides to yellow
    cx, cy = 540, 640; c = WH + (240,); d.chord((cx - 330, cy - 160, cx + 330, cy + 220), 0, 180, outline=c, width=9, fill=(0, 0, 0, 255)); d.line((cx - 330, cy + 30, cx + 330, cy + 30), fill=c, width=9)
    p = eo((q - .2) / .6)
    for k in range(8):
        x = cx - 280 + k * 70; col = tuple(int(255 + (s - 255) * p * (.6 + .4 * ((k * 3) % 4) / 3)) for s in STN); d.rounded_rectangle((x, cy + 34, x + 62, cy + 120 - abs(k - 3.5) * 8), 10, fill=col + (230,), outline=WH + (200,), width=3)
    for k in range(10):
        t = k / 9; col = tuple(int(255 + (s - 255) * t) for s in STN); d.rectangle((140 + k * 80, 1000, 140 + k * 80 + 70, 1080), fill=col + (255,))
    px = 175 + 720 * p; d.polygon([(px, 990), (px - 26, 940), (px + 26, 940)], fill=RED + (255,)); ground(d)
def fi2(im, d, q, T, i):                                   # pat your jeans and feel nothing there
    c = DEN + (255,); d.rectangle((140, 380, 940, GY), fill=DEN + (40,), outline=c, width=6)
    for sg in (-1, 1):
        px = 540 + sg * 230; d.arc((px - 180, 360, px + 180, 760), 0 if sg < 0 else 90, 90 if sg < 0 else 180, fill=STN + (230,), width=5)
        for r in ((px - sg * 170, 420), (px, 560)): d.ellipse((r[0] - 9, r[1] - 9, r[0] + 9, r[1] + 9), fill=STN + (255,))
    for k in range(4):
        tp = .1 + k * .28; u = q - tp; x = 310 if k % 2 == 0 else 770
        if -.1 < u < .2: d.ellipse((x - 80, 520 - 60 + 40 * eo((u + .1) / .1), x + 80, 520 + 60 + 40 * eo((u + .1) / .1)), outline=WH + (255,), width=10)
        if 0 < u < .3: ring(d, x, 600, 60 + u * 500, WH, 1 - u / .3, 5)
    if q > T * .5:
        a = eo((q - T * .5) / .2)
        for sg in (-1, 1):
            px = 540 + sg * 230; [d.line((px - 20, 640 + j * 26, px + 20, 640 + j * 26), fill=(255, 255, 255, int(160 * a)), width=4) for j in range(0, 8, 2)]
        sput(im, cached('exc2', lambda: text_sprite('!', 200, FB, RED)), 540, 900, 1 + .3 * math.sin(q * 20), a)
def fi3(im, d, q, T, i):                                   # the mini heart attack: the heart drops
    ground(d); f = fig2(d, 540, GY, 1.6, la=-100, ra=-80); nk, hp = f['neck'], f['hip']; hx, hy = (nk[0] * .65 + hp[0] * .35) + 20, nk[1] * .65 + hp[1] * .35
    tj = wl(i, 2); u = q - tj; s = 3.0 * (1 + .25 * abs(math.sin(q * 9)) if u < 0 else 1 + .6 * math.exp(-u * 6))
    if u > .2: v = u - .2; hy = hy + 1600 * v * v; hy = min(hy, GY - 30 - 0); s = 3.0
    pts = [(hx + s * 16 * math.sin(t) ** 3, hy - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in np.linspace(0, 2 * math.pi, 50)]
    d.polygon(pts, fill=RED + (230,), outline=WH + (255,), width=4)
    if 0 < u < .25: [d.line((hx + 70 * math.cos(a), hy + 70 * math.sin(a), hx + 120 * math.cos(a), hy + 120 * math.sin(a)), fill=RED + (255,), width=6) for a in np.linspace(0, 6.2, 8)]
    if hy >= GY - 31 and .55 < u < .85: ring(d, hx, GY - 30, (u - .55) * 500, WH, 1 - (u - .55) / .3, 5)
def fi4(im, d, q, T, i):                                   # you're not using it: the power swaps
    ground(d); p = eo((q - .15) / (T * .75)); fs = 1.5 - 1.0 * p; ds = 1.0 + 5.0 * p
    f = fig2(d, 300, GY, fs, ra=40 if p < .5 else -60); hx, hy = f['hands'][1]
    if p < .5: rdev(d, hx + 10, hy - 20, 0, ds, PINK)
    else: rdev(d, 660, GY - 34 * ds, 0, ds, PINK)
def fi5(im, d, q, T, i):                                   # it's owning you: crowned vape, tagged human
    ground(d); ds = 6.0; vx = 660; rdev(d, vx, GY - 34 * ds, 0, ds, PINK); cy = GY - 74 * ds - 40
    d.polygon([(vx - 90, cy), (vx - 90, cy - 90), (vx - 45, cy - 40), (vx, cy - 110), (vx + 45, cy - 40), (vx + 90, cy - 90), (vx + 90, cy)], fill=STN + (230,), outline=WH + (255,), width=5)
    f = fig2(d, 300, GY, .55, la=-100, ra=-80, hdy=8); nk = f['neck']; sw = math.sin(q * 3) * 12
    d.line((nk[0], nk[1] + 4, nk[0] + 60 + sw, nk[1] + 90), fill=WH + (200,), width=3); d.rounded_rectangle((nk[0] + 20 + sw, nk[1] + 90, nk[0] + 200 + sw, nk[1] + 150), 10, outline=WH + (255,), width=4, fill=(0, 0, 0, 255))
    sput(im, cached('owned', lambda: text_sprite('OWNED', 34, FB, RED)), nk[0] + 110 + sw, nk[1] + 120, 1., 1.)
def fi6(im, d, q, T, i):                                   # no lecture: the board gets wiped clean
    c = WH + (230,); x0, y0, x1, y1 = 100, 420, 980, 1000; d.rectangle((x0, y0, x1, y1), outline=c, width=10, fill=(30, 60, 50, 140))
    p = eo((q - .1) / (T * .8)); ex = x0 + (x1 - x0) * p; rng = random.Random(261)
    for k in range(9):
        y = y0 + 60 + k * 58; pts = [(x0 + 50 + j * 30, y + rng.uniform(-14, 14)) for j in range(int(rng.uniform(10, 27)))]; pts = [pp for pp in pts if pp[0] > ex]
        if len(pts) > 1: d.line(pts, fill=(255, 255, 255, 200), width=4)
    if 0 < p < 1: d.rounded_rectangle((ex - 50, y0 + 100 + 300 * abs(math.sin(q * 6)), ex + 50, y0 + 220 + 300 * abs(math.sin(q * 6))), 14, fill=WH + (230,))
    ground(d)
MZ = ["#########", "S...#...#", "#.#.#.#.#", "#.#...#.#", "#.#####.#", "#...#...#", "###.#.###", "#.....#.E", "#########"]
MP = [(1, 0), (1, 1), (1, 2), (1, 3), (2, 3), (3, 3), (3, 2), (3, 1), (4, 1), (5, 1), (5, 2), (5, 3), (6, 3), (7, 3), (7, 4), (7, 5), (7, 6), (7, 7), (7, 8)]
def fi7(im, d, q, T, i):                                   # a clean way out: the maze solves itself
    cs = 100; ox, oy = 90, 380
    for r, row in enumerate(MZ):
        for k, ch in enumerate(row):
            if ch == '#': d.rectangle((ox + k * cs + 6, oy + r * cs + 6, ox + (k + 1) * cs - 6, oy + (r + 1) * cs - 6), outline=(255, 255, 255, 150), width=3, fill=(255, 255, 255, 14))
    p = min(1, q / (T * .85)); n = p * (len(MP) - 1); pts = [(ox + k * cs + cs / 2, oy + r * cs + cs / 2) for r, k in MP[:int(n) + 1]]
    if int(n) + 1 < len(MP): r1, k1 = MP[int(n) + 1]; r0, k0 = MP[int(n)]; fr = n - int(n); pts.append((ox + (k0 + (k1 - k0) * fr) * cs + cs / 2, oy + (r0 + (r1 - r0) * fr) * cs + cs / 2))
    if len(pts) > 1: d.line(pts, fill=GRN + (255,), width=14, joint='curve')
    hx, hy = pts[-1]; d.ellipse((hx - 22, hy - 22, hx + 22, hy + 22), fill=WH + (255,))
    if p >= 1: burst(d, hx, hy, q - T * .85, 20, 271, 500, .5, GRN)
def fi8(im, d, q, T, i):                                   # the hand-to-mouth itch
    ground(d); cyc = .5 - .5 * math.cos(q * 4.2); f = fig2(d, 460, GY, 1.4, ra=-60 + 175 * cyc); hx, hy = f['hands'][1]
    rdev(d, hx + 10, hy - 20, -.4 * cyc, 1.3, MINT); calm = eo(q / (T * .8)); rng = random.Random(281)
    for k in range(int(7 * (1 - calm)) + 1):
        pts = [(hx + rng.uniform(-60, 60) + math.sin(q * 50 + j) * 10, hy + rng.uniform(-60, 60)) for j in range(6)]; d.line(pts, fill=RED + (int(230 * (1 - calm)),), width=4)
    if calm > .5: ring(d, hx + 10, hy - 20, 90, MINT, (calm - .5) * 1.4, 5)
def fi9(im, d, q, T, i):                                   # break the dependency: the handcuffs crack off
    c = WH + (240,); tb = T * .45; u = q - tb
    d.line((140, 760, 1000, 760), fill=WH + (230,), width=70); d.line((140, 760, 1000, 760), fill=(0, 0, 0, 255), width=52)
    for k, cx in enumerate((420, 700)):
        off = (0, 0) if u < 0 else ((k * 2 - 1) * 400 * u, -300 * u + 1600 * u * u); ang = 0 if u < 0 else (k * 2 - 1) * u * 6
        x, y = cx + off[0], 760 + off[1]
        if u < 0: d.ellipse((x - 70, 760 - 70, x + 70, 760 + 70), outline=c, width=14)
        else: d.arc((x - 70, y - 70, x + 70, y + 70), math.degrees(ang), math.degrees(ang) + 300, fill=c, width=14)
    if u < 0:
        for j in range(4): d.ellipse((470 + j * 45 - 16, 760 - 12, 470 + j * 45 + 16, 760 + 12), outline=c, width=6)
    else: burst(d, 560, 760, u, 30, 291, 800, .55, ORG, 700); ring(d, 560, 760, u * 1200, WH, 1 - u / .35, 8)
    if u < 0: rdev(d, 560, 560, 0, 1.6, MINT); ring(d, 560, 560, 70 + 30 * eo(q / tb), MINT, eo(q / tb), 6)
def fi10(im, d, q, T, i):                                  # drop it in the bin (street bin on a post)
    ground(d); c = WH + (240,); bx = 620
    d.line((bx, GY, bx, GY - 260), fill=c, width=14); d.rounded_rectangle((bx - 120, GY - 620, bx + 120, GY - 260), 50, outline=c, width=8, fill=(0, 0, 0, 255)); d.rounded_rectangle((bx - 80, GY - 560, bx + 80, GY - 520), 14, fill=(255, 255, 255, 40), outline=c, width=5)
    f = fig2(d, 360, GY, 1.2, ra=40); hx, hy = f['hands'][1]; td = .3
    if q < td: rdev(d, hx + 10, hy - 20, 0, 1.2, MINT)
    else:
        u = min(1, (q - td) / .35); x = hx + 10 + (bx - hx - 10) * u; y = hy - 20 - 80 * math.sin(math.pi * u) + (GY - 540 - hy + 20) * u * u
        if u < 1: rdev(d, x, y, u * 2, 1.2, MINT)
        uu = q - td - .35; ring(d, bx, GY - 540, uu * 600, MINT, 1 - uu / .3 if uu > 0 else 0, 6)
        if uu > 0: sput(im, cached('clunk', lambda: text_sprite('CLUNK', 60, FB, WH)), bx, GY - 720 - uu * 50, 1 + .3 * (1 - eo(uu / .12)), max(0, 1 - uu / .5))
def fi11(im, d, q, T, i):                                  # walk away untouched
    vx, vy = 540, 640; c = WH + (200,)
    for sg in (-1, 1): d.line((vx + sg * 20, vy, vx + sg * 520, 1500), fill=c, width=5)
    for k in range(6): u = (k / 6 + q * .2) % 1; y = vy + (1500 - vy) * u ** 2; d.line((vx, y, vx, y + 10 + 60 * u ** 2), fill=(255, 255, 255, 120), width=int(2 + 8 * u))
    d.line((0, vy, W, vy), fill=(255, 255, 255, 60), width=2)
    p = eo(q / (T * .95)); s = 1.3 * (1 - .82 * p); y = GY - 40 - (GY - 40 - vy - 10) * p ** .7
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((vx - 200 * s, y - 330 * s, vx + 200 * s, y + 30 * s), fill=MINT + (60,)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30)))
    fig2(d, vx, y, s, la=-110 + 20 * math.sin(q * 8), ra=-70 - 20 * math.sin(q * 8))
    rng = random.Random(299)
    for k in range(20): u = (q * .8 + rng.random()) % 1; pp = max(0, p - u * .3); yy = GY - 40 - (GY - 40 - vy - 10) * pp ** .7; xx = vx + rng.uniform(-30, 30); d.ellipse((xx - 4, yy - 4, xx + 4, yy + 4), fill=GRN + (int(200 * (1 - u)),))
SC = [fi0, fi1, fi2, fi3, fi4, fi5, fi6, fi7, fi8, fi9, fi10, fi11]
