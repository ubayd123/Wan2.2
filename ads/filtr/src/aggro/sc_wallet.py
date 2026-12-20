MNG = (255, 170, 40); GRN = (70, 240, 170)
def phone2(d, cx, cy, a=255):
    d.rounded_rectangle((cx - 200, cy - 380, cx + 200, cy + 380), 50, outline=WH + (a,), width=8, fill=(0, 0, 0, 255)); d.rounded_rectangle((cx - 45, cy - 360, cx + 45, cy - 340), 10, fill=WH + (int(a * .8),))
def wa0(im, d, q, T, i):                                   # open your banking app
    cx, cy = 540, 720; phone2(d, cx, cy); tap = .35; op = eo((q - tap) / .25)
    for r in range(3):
        for c in range(3):
            x, y = cx - 120 + c * 120, cy - 220 + r * 130
            if r == 1 and c == 1: continue
            d.rounded_rectangle((x - 40, y - 40, x + 40, y + 40), 16, outline=(255, 255, 255, int(140 * (1 - op))), width=4)
    ix, iy = cx, cy - 90; A = (ix - 40, iy - 40, ix + 40, iy + 40); B = (cx - 175, cy - 330, cx + 175, cy + 350); R = tuple(a + (b - a) * op for a, b in zip(A, B))
    d.rounded_rectangle(R, 16, outline=GRN + (255,), width=5, fill=(0, 0, 0, 255)); sput(im, cached('pnd', lambda: text_sprite('£', 60, FB, GRN)), ix, iy - 120 * op, 1 + op, 1.)
    if op > .8: sput(im, cached('bal', lambda: text_sprite('£ 0.00', 70, FB, RED)), cx, cy + 120, 1., eo((q - tap - .25) / .2))
    fx, fy = cx + 60 - 60 * eo(q / tap), cy + 380 - 280 * eo(q / tap)
    if q < tap + .3: d.line((fx, fy, fx + 120, fy + 400), fill=WH + (255,), width=30); d.ellipse((fx - 18, fy - 18, fx + 18, fy + 18), fill=WH + (255,))
    ring(d, ix, iy, (q - tap) * 500, WH, 1 - (q - tap) / .3 if q > tap else 0, 5)
def wa1(im, d, q, T, i):                                   # add up every tenner: the receipt keeps printing
    c = WH + (230,); d.rounded_rectangle((300, 380, 780, 470), 16, outline=c, width=7, fill=(0, 0, 0, 255)); d.rectangle((340, 440, 740, 456), fill=(0, 0, 0, 255), outline=c, width=3)
    L = min(820, q * 520); d.rectangle((360, 456, 720, 456 + L), fill=(235, 235, 235, 30), outline=(255, 255, 255, 150), width=3)
    n = int(L / 46)
    for k in range(n): y = 456 + L - 30 - k * 46; d.line((390, y, 560, y), fill=(255, 255, 255, 120), width=5); sput(im, cached('ten2', lambda: text_sprite('£10', 34, MB, WH)), 650, y, 1., .9)
    tot = int(q * 22) * 10 + 10; sput(im, text_sprite(f'£{tot * 7:,}', 120, FB, RED), 540, 290, 1. + .05 * math.sin(q * 30), 1.)
def palm(d, x, y, s, a):
    c = WH + (a,); d.line((x, y, x + 20 * s, y - 200 * s), fill=c, width=max(2, int(7 * s)))
    d.chord((x + 20 * s - 120 * s, y - 260 * s, x + 20 * s + 120 * s, y - 140 * s), 180, 360, outline=c, fill=PINK + (int(a * .35),), width=max(2, int(7 * s)))
    d.line([(x - 110 * s + j * 22 * s, y + 4 * s + (6 * s if j % 2 else -6 * s)) for j in range(11)], fill=(80, 160, 255, a), width=max(2, int(6 * s)))
def house(d, x, y, s, a):
    c = WH + (a,); d.rectangle((x - 80 * s, y - 120 * s, x + 80 * s, y), outline=c, width=max(2, int(7 * s))); d.polygon([(x - 110 * s, y - 115 * s), (x, y - 210 * s), (x + 110 * s, y - 115 * s)], outline=c, width=max(2, int(7 * s)))
    d.rectangle((x - 22 * s, y - 70 * s, x + 22 * s, y), outline=MNG + (a,), width=max(2, int(6 * s)))
def case(d, x, y, s, a):
    c = WH + (a,); d.rounded_rectangle((x - 100 * s, y - 140 * s, x + 100 * s, y), 16 * s, outline=c, width=max(2, int(7 * s))); d.rounded_rectangle((x - 35 * s, y - 175 * s, x + 35 * s, y - 140 * s), 8 * s, outline=c, width=max(2, int(6 * s)))
    for dx in (-50, 50): d.line((x + dx * s, y - 140 * s, x + dx * s, y), fill=(PINK + (a,)), width=max(2, int(6 * s)))
ICONS = [(palm, 200), (house, 540), (case, 880)]
def wa2(im, d, q, T, i):                                   # a holiday, a deposit, a weekend away
    ground(d); ts = [wl(i, 2), wl(i, 5), wl(i, 8)]
    for k, (fn, x) in enumerate(ICONS):
        u = q - ts[k] + .12
        if u < 0: continue
        s = 1.4 * (1 + .35 * (1 - eo(u / .2))); y = 900 + 30 * math.sin(q * 3 + k); ring(d, x, y - 90, 170 * eo(u / .2), MNG, .5, 5); fn(d, x, y, s * .8, 255)
def wa3(im, d, q, T, i):                                   # all of it turned into mango smoke in a wet car park
    rng = random.Random(121)
    for k in range(80): x = rng.uniform(0, W); y = (rng.uniform(0, H) + q * 1500) % (GY + 100); d.line((x, y, x - 8, y + 36), fill=(170, 190, 230, 90), width=2)
    for k in range(3): u = (q * .8 + k / 3) % 1; cx = 220 + k * 320; d.ellipse((cx - 120 * u, GY + 30 - 20 * u, cx + 120 * u, GY + 30 + 20 * u), outline=(170, 190, 230, int(150 * (1 - u))), width=3)
    ground(d); vx, vy = 540, GY - 200; rdev(d, vx, vy, 0, 2.0, MNG)
    p = eo(q / (T * .8))
    for k, (fn, x) in enumerate(ICONS):
        if p < .3: fn(d, x, 620, 1.1 * (1 - p / .3), int(255 * (1 - p / .3)))
        r2 = random.Random(130 + k)
        for j in range(26):
            st = r2.uniform(0, .5); u = max(0, min(1, (p - st) / .5))
            if u <= 0: continue
            sx, sy = x + r2.uniform(-110, 110), 620 + r2.uniform(-150, 30); ang = u * 6 + j
            px = sx + (vx - sx) * u + math.sin(ang) * 60 * (1 - u); py = sy + (vy - 80 - sy) * u + math.cos(ang) * 40 * (1 - u); r = 9 * (1 - u) + 3
            d.ellipse((px - r, py - r, px + r, py + r), fill=MNG + (int(230 * (1 - u * .5)),))
def wa4(im, d, q, T, i):                                   # not broke because of the economy
    x0, x1, y0, y1 = 140, 940, 380, 900; c = WH + (200,); d.line((x0, y0, x0, y1), fill=c, width=5); d.line((x0, y1, x1, y1), fill=c, width=5)
    p = eo(q / (T * .6)); pts = []
    for k in range(int(40 * p) + 1): x = x0 + (x1 - x0) * k / 40; pts.append((x, y1 - 40 - (k / 40) * 360 - 50 * math.sin(k * .9)))
    if len(pts) > 1: d.line(pts, fill=GRN + (255,), width=7)
    sput(im, cached('econ', lambda: text_sprite('ECONOMY', 46, FB, WH)), 300, 420, 1., 1.)
    ground(d); sh = eo((q - T * .55) / .2); fig2(d, 820, GY, 1.1, la=-110 + 230 * sh, ra=-70 - 100 * sh if sh < .01 else 50, hdy=0)
    if sh > 0: sput(im, cached('qq', lambda: text_sprite('?', 90, FB, ORG)), 820, GY - 420, sh, sh)
def wa5(im, d, q, T, i):                                   # a monthly subscription: months flip, card charged
    MON = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']; per = .2; n = min(11, int(q / per)); u = (q % per) / per
    cx, cy = 540, 760; c = WH + (235,); d.rounded_rectangle((cx - 230, cy - 260, cx + 230, cy + 260), 24, outline=c, width=8, fill=(0, 0, 0, 255)); d.rectangle((cx - 230, cy - 260, cx + 230, cy - 160), fill=RED + (200,))
    for x in (cx - 120, cx + 120): d.rounded_rectangle((x - 14, cy - 300, x + 14, cy - 220), 8, fill=c)
    sput(im, text_sprite(MON[n], 120, FB, WH), cx, cy + 40, 1., 1.)
    if n < 11:
        fl = eo(u); d.polygon([(cx - 230, cy - 160), (cx + 230, cy - 160), (cx + 230, cy - 160 + 420 * (1 - fl)), (cx - 230, cy - 160 + 420 * (1 - fl))], fill=(0, 0, 0, 255), outline=c)
    sput(im, cached('m20', lambda: text_sprite('-£', 70, FB, RED)), 870, 440 - 60 * u, 1., 1 - u)
    ground(d)
def lungicon(d, x, y, s, a=255):
    for sg in (-1, 1): d.chord((x + sg * 30 * s - 28 * s, y - 45 * s, x + sg * 30 * s + 28 * s, y + 45 * s), 0, 360, outline=PINK + (a,), width=max(2, int(5 * s)), fill=PINK + (int(a * .3),))
def wa6(im, d, q, T, i):                                   # cough up your own lungs: money and lungs fly out
    ground(d); cs = [.1, .5, .9]; cg = sum(math.exp(-(q - t) / .12) for t in cs if q >= t); f = fig2(d, 360, GY, 1.3, la=-140, ra=200, lean=.45 + .15 * min(1, cg), crouch=.2, hdy=10 * min(1, cg)); hx, hy = f['head']
    for k, t in enumerate(cs):
        u = q - t
        if u < 0: continue
        r2 = random.Random(140 + k)
        for j in range(7):
            vx, vy = r2.uniform(400, 900), r2.uniform(-500, -100); x, y = hx + 50 + vx * u, hy + vy * u + 1500 * u * u
            if y > GY - 20: y = GY - 20; x = hx + 50 + vx * ((GY - 20 - hy) / 900 + .3)
            if j == 0 and k == 2: lungicon(d, x, y - 30, 1.2)
            else: ring(d, x, y, 22, MNG, 1., 7)
def wa7(im, d, q, T, i):                                   # exit ramp
    c = WH + (220,); d.line((0, GY - 40, W, GY - 40), fill=c, width=6); d.line((0, GY + 60, W, GY + 60), fill=c, width=6)
    ramp = [(380 + t * 480, GY - 40 - 600 * (t ** 1.6)) for t in np.linspace(0, 1, 30)]; ramp2 = [(x + 90, y + 70) for x, y in ramp]
    d.line(ramp, fill=GRN + (230,), width=6); d.line(ramp2, fill=GRN + (230,), width=6)
    d.chord((880, GY - 200, 1180, GY + 120), 180, 360, fill=(0, 0, 0, 255), outline=RED + (220,), width=7)
    sput(im, cached('nicot', lambda: text_sprite('NICOTINE', 36, FB, RED)), 1000, GY - 240, 1., .9)
    sx, sy = 260, 520; d.rounded_rectangle((sx - 170, sy - 90, sx + 170, sy + 90), 16, fill=(30, 80, 200, 230), outline=WH + (255,), width=5); sput(im, cached('exitr', lambda: text_sprite('EXIT', 64, FB, WH)), sx - 30, sy, 1., 1.)
    d.line((sx + 70, sy + 40, sx + 130, sy - 30), fill=WH + (255,), width=10); d.polygon([(sx + 145, sy - 45), (sx + 105, sy - 38), (sx + 138, sy - 5)], fill=WH + (255,)); d.line((sx, sy + 90, sx, GY - 40), fill=c, width=8)
    p = eo((q - .15) / (T * .85)); idx = min(28, int(p * 29)); x, y = (ramp[idx][0] + ramp2[idx][0]) / 2, (ramp[idx][1] + ramp2[idx][1]) / 2 - 40
    if p <= 0: x, y = 80 + 300 * eo(q / .15), GY - 20 - 40
    rdev(d, x, y, -.7 * p, 1.2, MINT); gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((x - 90, y - 90, x + 90, y + 90), fill=MINT + (80,)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(25)))
def wa8(im, d, q, T, i):                                   # starve the nicotine out: the little monster shrinks
    ground(d); p = eo(q / (T * .9)); s = 1.6 * (1 - .75 * p); cx, by = 560, GY; c = RED + (int(255 * (1 - .5 * p)),)
    r = 170 * s; cy = by - r - 4 + math.sin(q * 9) * 6 * (1 - p); d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=c, width=8, fill=RED + (40,))
    for sg in (-1, 1): ring(d, cx + sg * 55 * s, cy - 40 * s, 26 * s, RED, 1 - .5 * p, max(2, int(6 * s))); d.ellipse((cx + sg * 55 * s - 9 * s, cy - 40 * s + 4 * s, cx + sg * 55 * s + 9 * s, cy - 40 * s + 22 * s), fill=c)
    mo = 30 * s * (.4 + .6 * abs(math.sin(q * 8)) * (1 - p)); d.chord((cx - 70 * s, cy + 20 * s - mo / 2, cx + 70 * s, cy + 20 * s + mo), 0, 180, outline=c, width=max(2, int(6 * s)))
    for j in range(5): x = cx - 50 * s + j * 25 * s; d.polygon([(x, cy + 20 * s + 2), (x + 12 * s, cy + 20 * s + 2), (x + 6 * s, cy + 40 * s)], fill=WH + (int(220 * (1 - .5 * p)),))
    bx = 220; d.chord((bx - 120, GY - 120, bx + 120, GY + 40), 0, 180, outline=WH + (220,), width=7); d.line((bx - 130, GY - 40, bx + 130, GY - 40), fill=WH + (220,), width=7)
    sput(im, cached('emp', lambda: text_sprite('EMPTY', 34, FB, WH)), bx, GY - 2, 1., .9)
def wa9(im, d, q, T, i):                                   # chuck it in the skip
    ground(d); c = WH + (240,); sx = 760; tt = wl(i, 1) + .05; tl = tt + .55
    d.polygon([(sx - 250, GY - 300), (sx + 250, GY - 300), (sx + 190, GY), (sx - 190, GY)], fill=(0, 0, 0, 255), outline=YEL + (255,) if 'YEL' in globals() else (255, 210, 60, 255), width=9)
    for k in range(3): d.line((sx - 160 + k * 160, GY - 290, sx - 130 + k * 130, GY - 10), fill=(255, 210, 60, 110), width=5)
    for dx, dy, an in ((-120, -320, .4), (60, -330, -.3), (150, -315, .9)): d.rounded_rectangle((sx + dx - 50, GY + dy - 20, sx + dx + 50, GY + dy + 20), 6, outline=(255, 255, 255, 120), width=4)
    th = eo((q - tt + .2) / .2) if q < tt + .1 else 1; f = fig2(d, 240, GY, 1.1, ra=(160 - 120 * th) if q < tt + .3 else 40)
    hx, hy = f['hands'][1]
    if q < tt: rdev(d, hx, hy - 10, 0, 1.1, MINT)
    elif q < tl: u = (q - tt) / (tl - tt); rdev(d, hx + (sx - hx) * u, hy + (GY - 330 - hy) * u - 500 * math.sin(math.pi * u), u * 12, 1.2, MINT)
    u = q - tl; burst(d, sx, GY - 320, u, 22, 151, 600, .5, (200, 200, 200), 1200, 9); ring(d, sx, GY - 320, u * 700, MINT, 1 - u / .3 if u > 0 else 0, 7)
    if u > 0: sput(im, cached('clang', lambda: text_sprite('CLANG', 70, FB, WH)), sx, GY - 520 - u * 60, 1 + .4 * (1 - eo(u / .15)), max(0, 1 - u / .6))
def wa10(im, d, q, T, i):                                  # keep your own fucking money
    ground(d); cx, cy = 540, 800; s = 1 + .12 * eo((q - wl(i, 4)) / .15) * math.exp(-max(0, q - wl(i, 4)) * 3)
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((cx - 320, cy - 320, cx + 320, cy + 320), fill=GRN + (60,)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(50)))
    d.rounded_rectangle((cx - 260 * s, cy - 170 * s, cx + 260 * s, cy + 170 * s), 30, outline=WH + (255,), width=9, fill=(0, 0, 0, 255)); d.rounded_rectangle((cx + 80 * s, cy - 60 * s, cx + 280 * s, cy + 60 * s), 20, outline=WH + (255,), width=7, fill=(0, 0, 0, 255))
    d.ellipse((cx + 140 * s, cy - 18 * s, cx + 176 * s, cy + 18 * s), fill=GRN + (255,))
    for k in range(4): d.rectangle((cx - 230 * s + k * 14, cy - 200 * s - k * 8, cx + 60 * s + k * 14, cy - 170 * s - k * 8), outline=GRN + (220,), width=4)
    for k in range(14):
        u = (q * 1.2 + k / 14) % 1; a = k * 2.4; x = cx + math.cos(a) * 520 * (1 - u); y = cy + math.sin(a) * 520 * (1 - u); ring(d, x, y, 18 * (1 - u * .5), MNG, u * 1.5, 6)
    sput(im, cached('mine', lambda: text_sprite('MINE', 80, FB, GRN)), cx - 80, cy + 40, s, 1.)
SC = [wa0, wa1, wa2, wa3, wa4, wa5, wa6, wa7, wa8, wa9, wa10]
