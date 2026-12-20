NEO = (190, 100, 255); GRN = (70, 240, 170); AMB = (255, 190, 60)
def ho0(im, d, q, T, i):                                   # six hours in the terminal: the departures board flips
    c = WH + (220,); d.rectangle((80, 360, 1000, 900), outline=c, width=7, fill=(0, 0, 0, 255)); sput(im, cached('dep', lambda: text_sprite('DEPARTURES', 46, FB, AMB)), 540, 410, 1., 1.)
    rows = [('MAD', '09:40'), ('IBZ', '10:15'), ('FAO', '11:05'), ('ALC', '12:30'), ('PMI', '13:10')]
    for k, (dst, tm) in enumerate(rows):
        y = 490 + k * 82; fl = ((q * 2.5 + k * .37) % 1) < .12
        sput(im, cached(('dst', dst), lambda dst=dst: text_sprite(dst, 44, MB, AMB)), 190, y, 1., 1.); sput(im, cached(('tm', tm), lambda tm=tm: text_sprite(tm, 44, MB, AMB)), 400, y, 1., 1.)
        st = 'DELAYED' if (k + int(q * 2)) % 2 == 0 else 'WAIT'; sput(im, cached(('st', st), lambda st=st: text_sprite(st, 44, MB, RED)), 780, y, 1., .3 if fl else 1.)
        if fl: d.line((640, y, 920, y), fill=(255, 255, 255, 200), width=4)
    hrs = min(6., q * 2.2); sput(im, text_sprite(f'{int(hrs)}:{int(hrs % 1 * 60):02d}:{int(q * 37) % 60:02d}', 70, MB, WH), 540, 960, 1., 1.)
    ground(d)
    for k in range(4): x = 260 + k * 170; d.line((x - 70, GY - 110, x + 70, GY - 110), fill=(255, 255, 255, 150), width=6); d.line((x - 70, GY - 110, x - 70, GY - 220), fill=(255, 255, 255, 150), width=5)
    fig2(d, 430, GY - 20, .8, la=-100, ra=-60, crouch=.9, lean=.3, hdy=10)
def ho1(im, d, q, T, i):                                   # solitary confinement: the room closes in
    p = eo(q / T); s = 1 - .35 * p; cx, cy = 540, 760; c = WH + (200,)
    for (a, b) in (((-1, -1), (-1, 1)), ((1, -1), (1, 1))): pass
    o = (cx - 460 * s, cy - 480 * s, cx + 460 * s, cy + 480 * s); inn = (cx - 200 * s, cy - 220 * s, cx + 200 * s, cy + 260 * s)
    d.rectangle(inn, outline=c, width=5)
    for (ox, oy), (ix, iy) in zip(((o[0], o[1]), (o[2], o[1]), (o[0], o[3]), (o[2], o[3])), ((inn[0], inn[1]), (inn[2], inn[1]), (inn[0], inn[3]), (inn[2], inn[3]))): d.line((ox, oy, ix, iy), fill=c, width=5)
    sw = math.sin(q * 2.5) * .35; bx, by = cx + 160 * s * math.sin(sw), inn[1] + 160 * s * math.cos(sw); d.line((cx, inn[1], bx, by), fill=(255, 255, 255, 140), width=3)
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((bx - 160, by - 160, bx + 160, by + 160), fill=AMB + (60,)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(40))); d.ellipse((bx - 16, by - 10, bx + 16, by + 22), fill=AMB + (255,))
    fig2(d, inn[0] + 90 * s, inn[3], .9 * s, la=-60, ra=-120, crouch=.9, lean=.4, hdy=12)
def nosign(d, cx, cy, r, a=1.):
    ring(d, cx, cy, r, RED, a, 18); d.line((cx - r * .7, cy - r * .7, cx + r * .7, cy + r * .7), fill=RED + (int(255 * a),), width=18)
def ho2(im, d, q, T, i):                                   # no drags near the departure gate
    ground(d); c = WH + (230,); d.rounded_rectangle((560, 380, 1000, 520), 14, fill=AMB + (230,)); sput(im, cached('gate', lambda: text_sprite('GATE 23', 70, FB, (0, 0, 0))), 780, 450, 1., 1.)
    d.line((640, 520, 640, GY), fill=c, width=6); d.line((920, 520, 920, GY), fill=c, width=6)
    p = eo((q - .25) / .25); rdev(d, 300, 640, 0, 2.4, PINK); 
    if p > 0: nosign(d, 300, 640, 170 * (1 + .3 * (1 - p)), p)
    fig2(d, 780, GY, 1.0, la=-110 + 25 * math.sin(q * 11), ra=-70 + 25 * math.sin(q * 13), lean=.1 * math.sin(q * 5))
def ho3(im, d, q, T, i):                                   # planning layovers, checking terminal maps
    pts = [(150, 900), (380, 620), (620, 780), (860, 520), (960, 860)]
    for k in range(4):
        u = eo((q - k * .25) / .35)
        if u <= 0: continue
        a, b = pts[k], pts[k + 1]; mx, my = (a[0] + b[0]) / 2, min(a[1], b[1]) - 160; seg = [bez(a, (mx, my), b, t * u) for t in np.linspace(0, 1, 20)]
        for j in range(0, len(seg) - 1, 2): d.line((seg[j], seg[j + 1]), fill=AMB + (230,), width=5)
        px, py = seg[-1]; d.polygon([(px + 18, py), (px - 12, py - 12), (px - 6, py), (px - 12, py + 12)], fill=WH + (255,)) if u < 1 else None
    for k, (x, y) in enumerate(pts):
        ring(d, x, y, 16, WH, 1., 6)
        u = q - k * .25 - .3
        if u > 0 and k > 0: s = 1 + .5 * (1 - eo(u / .15)); d.ellipse((x - 26 * s, y - 90 * s, x + 26 * s, y - 38 * s), fill=PINK + (230,)); d.polygon([(x - 22 * s, y - 56 * s), (x + 22 * s, y - 56 * s), (x, y - 24)], fill=PINK + (230,))
    ground(d)
def ho4(im, d, q, T, i):                                   # sneaking pulls like a fugitive
    ground(d); c = WH + (230,); dx = 760; d.rectangle((dx - 130, GY - 520, dx + 130, GY), outline=c, width=7, fill=(0, 0, 0, 255)); d.rounded_rectangle((dx - 50, GY - 600, dx + 50, GY - 545), 10, outline=c, width=4)
    sput(im, cached('wc', lambda: text_sprite('WC', 40, FB, WH)), dx, GY - 572, 1., 1.); d.ellipse((dx - 100, GY - 280, dx - 80, GY - 260), fill=c)
    p = eo(q / (T * .8)); x = 200 + 380 * p; tip = abs(math.sin(q * 6))
    f = fig2(d, x, GY - 14 * tip, 1.05, la=170, ra=130, crouch=.45, lean=.35); hx, hy = f['head']
    for sg in (-1, 1): d.line((hx + sg * 50, hy - 50, hx + sg * 70, hy - 80), fill=WH + (int(200 * tip),), width=4)
    te = wl(i, 9); u = q - te
    if u > -.1:
        s = 1 + .6 * (1 - eo((u + .1) / .2)); px, py = 330, 500; d.rectangle((px - 150 * s, py - 190 * s, px + 150 * s, py + 190 * s), fill=(40, 30, 20, 255), outline=AMB + (255,), width=6)
        sput(im, cached('wanted', lambda: text_sprite('WANTED', 50, FB, AMB)), px, py - 140 * s, s, 1.); d.ellipse((px - 40 * s, py - 90 * s, px + 40 * s, py - 10 * s), fill=WH + (255,)); d.line((px, py - 10 * s, px, py + 90 * s), fill=WH + (255,), width=max(2, int(9 * s)))
def ho5(im, d, q, T, i):                                   # hundreds on flights: boarding passes fan out
    cx, cy = 540, 1000; prices = ['£189', '£240', '£312', '£276']; p = eo(q / .6)
    for k in range(4):
        a = math.radians((-30 + k * 20) * p); w, h = 520, 210; pts = [(-w / 2, -h - 300), (w / 2, -h - 300), (w / 2, -300), (-w / 2, -300)]
        P = [(cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)) for x, y in pts]; d.polygon(P, fill=(0, 0, 0, 255), outline=WH + (240,), width=6)
        tx, ty = (P[0][0] + P[2][0]) / 2, (P[0][1] + P[2][1]) / 2; sput(im, cached(('pr', k), lambda k=k: text_sprite(prices[k], 52, FB, AMB)), tx + 120 * math.cos(a), ty + 120 * math.sin(a), 1., p)
        for j in range(8): bx = -200 + j * 16; b0 = (cx + bx * math.cos(a) - (-h - 260) * math.sin(a), cy + bx * math.sin(a) + (-h - 260) * math.cos(a)); b1 = (cx + bx * math.cos(a) - (-340) * math.sin(a), cy + bx * math.sin(a) + (-340) * math.cos(a)); d.line((b0, b1), fill=(255, 255, 255, 200), width=3 + (j % 3))
    tot = int(min(1, q / (T * .8)) * 1017); sput(im, text_sprite(f'£{tot:,}', 110, FB, RED), 540, 1200, 1., 1.)
def ho6(im, d, q, T, i):                                   # itching for a piece of neon plastic
    fl = 1 if (int(q * 23) % 7) else .35; cx, cy = 680, 700
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).rounded_rectangle((cx - 110, cy - 330, cx + 110, cy + 330), 90, fill=NEO + (int(90 * fl),)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(45)))
    d.rounded_rectangle((cx - 70, cy - 290, cx + 70, cy + 290), 60, outline=NEO + (int(255 * fl),), width=16); d.rounded_rectangle((cx - 70, cy - 290, cx + 70, cy - 170), 60, outline=WH + (int(220 * fl),), width=8)
    ground(d); f = fig2(d, 270, GY, 1.15, la=-30 + 40 * math.sin(q * 26), ra=150 + 30 * math.sin(q * 24), lean=.15)
    for k in range(3): x, y = f['hands'][k % 2]; d.line([(x + j * 12 - 20, y + 30 + (10 if j % 2 else -10)) for j in range(5)], fill=RED + (200,), width=4)
def ho7(im, d, q, T, i):                                   # shut the noise up: volume slider to zero
    p = eo((q - .2) / (T * .6)); rng = random.Random(331); f = fig2(d, 330, GY, 1.4, la=-120 + 60 * (1 - p) * abs(math.sin(q * 9)), ra=-60); hx, hy = f['head']
    for k in range(int(18 * (1 - p)) + 1):
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(140, 330); x, y = hx + r * math.cos(a) + math.sin(q * 30 + k) * 8, hy + r * math.sin(a); L = rng.uniform(30, 60)
        d.line([(x + j * L / 5, y + (14 if j % 2 else -14)) for j in range(6)], fill=RED + (230,), width=5)
    sx = 800; d.line((sx, 450, sx, 1100), fill=WH + (160,), width=10); ky = 450 + 650 * p; d.rounded_rectangle((sx - 60, ky - 30, sx + 60, ky + 30), 16, fill=WH + (255,))
    d.line((sx, ky + 30, sx, 1100), fill=GRN + (230,), width=10); sput(im, text_sprite(f'{int(100 * (1 - p))}', 54, FB, WH), sx + 130, ky, 1., 1.)
    rdev(d, f['hands'][1][0] + 10, f['hands'][1][1] - 20, -.3, 1.3, MINT); ground(d)
def ho8(im, d, q, T, i):                                   # while the cravings die: the flies drop
    ground(d); fig2(d, 540, GY, 1.3, la=-110, ra=-70); rng = random.Random(341)
    for k in range(12):
        bx, by = 540 + rng.uniform(-300, 300), GY - 420 + rng.uniform(-200, 160); td = .2 + k * (T * .7 / 12); u = q - td
        if u < 0: x = bx + 60 * math.sin(q * 7 + k); y = by + 40 * math.cos(q * 9 + k * 2); wing = abs(math.sin(q * 60 + k))
        else: x = bx; y = min(GY - 10, by + 1800 * u * u); wing = 0
        d.ellipse((x - 12, y - 8, x + 12, y + 8), fill=RED + (255,)); [d.ellipse((x + sg * 6 - 10, y - 18 - 6 * wing, x + sg * 6 + 10, y - 4), outline=(255, 255, 255, 160), width=2) for sg in (-1, 1)] if u < 0 else d.line((x - 10, y - 10, x + 10, y + 10), fill=WH + (200,), width=3)
def ho9(im, d, q, T, i):                                   # ditch it too: the security tray rolls into the scanner
    c = WH + (230,); ground(d); belt = GY - 300; d.line((60, belt, 1080, belt), fill=c, width=6); d.line((60, belt + 40, 1080, belt + 40), fill=c, width=6)
    for k in range(14): x = 60 + ((k * 80 - q * 300) % 1040); ring(d, x, belt + 20, 14, WH, .6, 4)
    d.rectangle((700, belt - 360, 1080, belt + 40), outline=c, width=8, fill=(0, 0, 0, 255)); 
    for k in range(6): x = 720 + k * 20; d.line((710, belt - 300 + k * 50, 710 + 20 * math.sin(q * 6 + k), belt - 260 + k * 50), fill=(255, 255, 255, 90), width=8)
    sput(im, cached('xray', lambda: text_sprite('X-RAY', 50, FB, WH)), 890, belt - 410, 1., .9)
    td = .3; mv = max(0, q - td - .3) * 340; tx = 250 + mv
    if tx < 720:
        d.polygon([(tx - 150, belt - 8), (tx + 150, belt - 8), (tx + 130, belt - 70), (tx - 130, belt - 70)], outline=WH + (255,), fill=(120, 120, 130, 120), width=5)
        if q > td: rdev(d, tx, belt - 40, math.pi / 2, 1.2, MINT)
        elif q > td - .3: u = (q - td + .3) / .3; rdev(d, 250, belt - 40 - 300 * (1 - u * u), u * 3, 1.2, MINT)
def ho10(im, d, q, T, i):                                  # enjoy being somewhere new: arrivals into a new city
    rng = random.Random(351); p = eo(q / T)
    for k in range(12):
        x0 = 40 + k * 86; h = rng.uniform(160, 520); d.rectangle((x0, GY - h, x0 + 70, GY), outline=(255, 255, 255, 150), width=4, fill=(0, 0, 0, 255))
        for r in range(int(h / 50)):
            for cl in range(2): on = (k + r * 3 + cl + int(q * 3)) % 5 != 0; d.rectangle((x0 + 12 + cl * 28, GY - h + 20 + r * 50, x0 + 30 + cl * 28, GY - h + 38 + r * 50), fill=AMB + (200 if on else 30,))
    for k in range(3): u = (q * .3 + k / 3) % 1; x = -100 + u * 1300; y = 360 + k * 80; d.ellipse((x - 80, y - 25, x + 80, y + 25), fill=(255, 255, 255, 30))
    ground(d); f = fig2(d, 540, GY, 1.3, la=150 - 20 * math.sin(q * 3), ra=30 + 20 * math.sin(q * 3))
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((540 - 300, GY - 420, 540 + 300, GY + 40), fill=MINT + (int(60 * p),)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(40)))
SC = [ho0, ho1, ho2, ho3, ho4, ho5, ho6, ho7, ho8, ho9, ho10]
