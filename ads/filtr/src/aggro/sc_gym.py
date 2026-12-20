YEL = (255, 210, 60); GRN = (70, 240, 170)
def gy0(im, d, q, T, i):                                   # forty quid a month: card swipes, money pops
    c = WH + (230,); rx, ry = 540, 820; d.rounded_rectangle((rx - 260, ry - 60, rx + 260, ry + 240), 30, outline=c, width=7, fill=(0, 0, 0, 255)); d.rectangle((rx - 200, ry - 70, rx + 200, ry - 50), fill=c)
    for k in range(3):
        for j in range(3): d.rounded_rectangle((rx - 150 + j * 110, ry + 30 + k * 60, rx - 70 + j * 110, ry + 70 + k * 60), 8, outline=(255, 255, 255, 120), width=3)
    per = .55; u = (q % per) / per; n = int(q / per); y = ry - 330 + 250 * eo(u / .5) - 250 * eo((u - .55) / .4)
    d.rounded_rectangle((rx - 190, y - 120, rx + 190, y + 120), 22, outline=ORG + (255,), width=7, fill=(0, 0, 0, 255)); sput(im, cached('gcard', lambda: text_sprite('GYM', 70, FB, WH)), rx - 60, y - 20, 1., 1.)
    d.line((rx + 60, y - 10, rx + 160, y - 10), fill=WH + (255,), width=10); [d.rectangle((rx + x - 10, y - 40, rx + x + 10, y + 20), fill=WH + (255,)) for x in (70, 150)]
    d.rectangle((rx - 280, ry - 60, rx + 280, ry - 40), fill=(0, 0, 0, 255))
    for k in range(min(n + 1, 8)):
        uu = q - k * per - per * .5
        if 0 < uu < .8: sput(im, cached('m40', lambda: text_sprite('-£40', 64, FB, RED)), rx + 260 + (k % 2) * 60 - 120, ry - 420 - uu * 260, 1 + .4 * (1 - eo(uu / .15)), 1 - uu / .8)
def gy1(im, d, q, T, i):                                   # gasping after two flights of stairs
    c = WH + (220,); steps = []
    for k in range(9): x, y = 120 + k * 70, GY - k * 55; steps += [(x, y), (x + 70, y), (x + 70, y - 55)]
    for k in range(9): x, y = 750 - k * 0 + 0, GY - 495; 
    d.line([(120, GY)] + steps, fill=c, width=6)
    p = min(1, eo(q / (T * .7))); k = p * 8.6; x = 155 + k * 70; y = GY - k * 55
    if p < 1: fig2(d, x, y, .9, la=-120 + 40 * math.sin(q * 9), ra=-60 - 40 * math.sin(q * 9), lean=.2 + .2 * p)
    else:
        f = fig2(d, 155 + 8.6 * 70, GY - 8.6 * 55, .9, la=-70, ra=-110, lean=.8, crouch=.3, hdy=20); hx, hy = f['head']
        for j in range(4):
            u = (q * 1.8 + j / 4) % 1; d.ellipse((hx + 40 + u * 140 - 15 - u * 20, hy - u * 40 - 15 - u * 20, hx + 40 + u * 140 + 15 + u * 20, hy - u * 40 + 15 + u * 20), fill=(255, 255, 255, int(160 * (1 - u))))
        for j in range(5):
            u = (q * 1.3 + j / 5) % 1; a = -1.2 - j * .5; sx, sy = hx + math.cos(a) * 90 * u, hy - 30 + math.sin(a) * 90 * u + 200 * u * u; d.ellipse((sx - 5, sy - 8, sx + 5, sy + 8), fill=(120, 190, 255, int(220 * (1 - u))))
def gy2(im, d, q, T, i):                                   # like a pug in a heatwave
    sx, sy = 820, 420; ring(d, sx, sy, 120, YEL, 1., 10)
    for k in range(12): a = k * math.pi / 6 + q * .5; d.line((sx + 150 * math.cos(a), sy + 150 * math.sin(a), sx + 200 * math.cos(a), sy + 200 * math.sin(a)), fill=YEL + (230,), width=8)
    for k in range(4):
        y = 1100 - k * 40; d.line([(x, y + 10 * math.sin(x * .03 + q * 8 + k)) for x in range(80, 1000, 20)], fill=ORG + (90,), width=4)
    cx, cy = 460, 760; c = WH + (255,); d.ellipse((cx - 210, cy - 190, cx + 210, cy + 190), outline=c, width=9, fill=(0, 0, 0, 255))
    for sg in (-1, 1): d.polygon([(cx + sg * 150, cy - 150), (cx + sg * 260, cy - 60), (cx + sg * 170, cy + 10)], outline=c, fill=(0, 0, 0, 255), width=8); ring(d, cx + sg * 80, cy - 40, 38, WH, 1., 8); d.ellipse((cx + sg * 80 - 14, cy - 54, cx + sg * 80 + 14, cy - 26), fill=c)
    d.ellipse((cx - 40, cy + 10, cx + 40, cy + 60), fill=c); d.arc((cx - 90, cy + 40, cx, cy + 120), 0, 180, fill=c, width=7); d.arc((cx, cy + 40, cx + 90, cy + 120), 0, 180, fill=c, width=7)
    tl = 60 + 30 * abs(math.sin(q * 11)); d.rounded_rectangle((cx - 30, cy + 90, cx + 30, cy + 90 + tl), 26, fill=PINK + (255,))
    for j in range(4):
        u = (q * 2.2 + j / 4) % 1; x = cx + 220 + u * 60; y = cy - 200 + j * 25 + 300 * u * u; d.ellipse((x - 6, y - 10, x + 6, y + 10), fill=(120, 190, 255, int(220 * (1 - u))))
    ground(d)
def gy3(im, d, q, T, i):                                   # pre-workout, lifting heavy, tracking protein
    ground(d); ts = [wl(i, 1), wl(i, 4), wl(i, 6)]; xs = [190, 540, 890]; c = WH + (235,)
    for k in range(3):
        u = q - ts[k] + .1
        if u < 0: continue
        a = eo(u / .15); x = xs[k]; yo = 80 * (1 - eo(u / .2))
        if k == 0:
            sh = math.sin(q * 30) * 20; d.rounded_rectangle((x - 60 + sh * .3, 760 + yo + sh, x + 60 + sh * .3, 1040 + yo + sh), 20, outline=c, width=7, fill=ORG + (60,)); d.rectangle((x - 50 + sh * .3, 720 + yo + sh, x + 50 + sh * .3, 760 + yo + sh), outline=c, width=6)
        elif k == 1:
            up = abs(math.sin(q * 5)); f = fig2(d, x, GY, .95, la=110 + 20 * up, ra=70 - 20 * up); hy = f['hands'][0][1]
            d.line((x - 170, hy, x + 170, hy), fill=c, width=10); [d.rounded_rectangle((x + sg * 150 - 18, hy - 60, x + sg * 150 + 18, hy + 60), 8, fill=c) for sg in (-1, 1)]
        else:
            d.rounded_rectangle((x - 100, 680 + yo, x + 100, 1060 + yo), 26, outline=c, width=7, fill=(0, 0, 0, 255))
            for j in range(4): h = 40 + 60 * eo((u - j * .08) / .3) * (j + 1) / 4 * 2; d.rectangle((x - 70 + j * 38, 1020 + yo - h, x - 44 + j * 38, 1020 + yo), fill=GRN + (230,))
        if u > .3: tk = eo((u - .3) / .12); d.line([(x - 30, 600), (x - 30 + 25 * tk, 600 + 25 * tk), (x - 5 + 45 * tk, 625 - 50 * tk)], fill=GRN + (255,), width=10)
def gy4(im, d, q, T, i):                                   # straight out the fire exit
    c = WH + (235,); dx0, dx1, dy0 = 560, 860, GY - 560; op = eo((q - .25) / .3)
    if op > 0:
        gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).polygon([(dx0, dy0), (dx0 + (dx1 - dx0) * op, dy0), (dx0 + (dx1 - dx0) * op + 260 * op, GY), (dx0 - 80, GY)], fill=(255, 255, 255, int(40 * op))); im.alpha_composite(gl)
    d.rectangle((dx0, dy0, dx1, GY), outline=c, width=8); dw = (dx1 - dx0) * (1 - op * .85)
    d.polygon([(dx0, dy0), (dx0 + dw, dy0 + 20 * op), (dx0 + dw, GY - 20 * op), (dx0, GY)], outline=c, fill=(0, 0, 0, 255), width=6); d.line((dx0 + dw * .1, dy0 + 260, dx0 + dw * .85, dy0 + 260), fill=c, width=8)
    sx, sy = 710, dy0 - 90; d.rounded_rectangle((sx - 150, sy - 50, sx + 150, sy + 50), 10, fill=GRN + (230,)); sput(im, cached('fexit', lambda: text_sprite('EXIT', 56, FB, (0, 0, 0))), sx, sy, 1., 1.)
    ground(d); p = eo((q - .35) / (T * .8)); fig2(d, 260 + 470 * p, GY, 1.05, la=-110 + 20 * math.sin(q * 9), ra=-70 - 20 * math.sin(q * 9), a=int(255 * (1 - max(0, p - .85) / .15)))
def flame(d, cx, by, w, h, q, k):
    pts = [(cx - w, by)]
    for j in range(7): t = j / 6; pts.append((cx - w + 2 * w * t, by - h * (.6 + .4 * math.sin(math.pi * t)) * (.8 + .25 * math.sin(q * 14 + j * 2 + k))))
    pts.append((cx + w, by)); d.polygon(pts, fill=ORG + (150,), outline=RED + (230,), width=4)
def gy5(im, d, q, T, i):                                   # torch your lungs in the car park
    for k in range(6): x = 120 + k * 170; d.line((x, GY, x + (x - 540) * .4, GY + 200), fill=(255, 255, 255, 120), width=5)
    ground(d); fig2(d, 210, GY, .9, ra=55)
    cx, cy = 600, 700; c = WH + (230,)
    for sg in (-1, 1): d.chord((cx + sg * 140 - 130, cy - 230, cx + sg * 140 + 130, cy + 230), 0, 360, outline=c, width=8)
    d.line((cx, 380, cx, 560), fill=c, width=10)
    for k in range(6): x = cx - 230 + k * 92; flame(d, x, cy + 230 - 40 * math.sin(k), 60, 200 + 120 * eo(q / T), q, k)
    rng = random.Random(105)
    for k in range(18):
        u = (q * rng.uniform(.6, 1.2) + rng.random()) % 1; x = cx + rng.uniform(-260, 260); y = cy + 100 - u * 600; d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=ORG + (int(230 * (1 - u)),))
def gy6(im, d, q, T, i):                                   # sabotaging the hard work: progress gets cut
    x0, x1, y0, y1 = 100, 980, 700, 820; c = WH + (235,); d.rounded_rectangle((x0, y0, x1, y1), 30, outline=c, width=8)
    tcut = T * .55; p = .92 * eo(q / tcut) if q < tcut else .92 - .8 * eo((q - tcut) / .4); xx = x0 + 14 + (x1 - x0 - 28) * p
    d.rounded_rectangle((x0 + 14, y0 + 14, xx, y1 - 14), 20, fill=(GRN if q < tcut else RED) + (230,)); sput(im, text_sprite(f'GAINS {int(p * 100)}%', 60, FB, WH), 540, 600, 1., 1.)
    u = q - tcut
    if u > -.3:
        sx = 540 + 700 * (u / .35) if u < .35 else 1300; rdev(d, min(sx, 1300) - 400 * 0, 760, math.pi / 2, 2.2, PINK)
    if u > 0:
        burst(d, x0 + 14 + (x1 - x0) * .92, 760, u, 30, 106, 700, .6, GRN, 900); ring(d, 540, 760, u * 900, RED, 1 - u / .35, 8)
    ground(d)
def gy7(im, d, q, T, i):                                   # a buzz shorter than your rest timer
    x0 = 160; c = WH + (230,); p = min(1, q / (T * .85))
    sput(im, cached('rest', lambda: text_sprite('REST', 50, FB, WH)), 260, 560, 1., 1.); d.rounded_rectangle((x0, 610, 920, 690), 20, outline=c, width=6); d.rounded_rectangle((x0 + 10, 620, x0 + 10 + 750 * p, 680), 14, fill=WH + (200,))
    sput(im, text_sprite(f'0:{int(90 * (1 - p)):02d}', 54, MB, WH), 860, 560, 1., 1.)
    sput(im, cached('buzz2', lambda: text_sprite('BUZZ', 50, FB, PINK)), 260, 830, 1., 1.); d.rounded_rectangle((x0, 880, 920, 960), 20, outline=c, width=6)
    bp = max(0, 1 - q / .5); fl = 1 if q < .5 else 0; d.rounded_rectangle((x0 + 10, 890, x0 + 10 + 90 * bp + 2, 950), 14, fill=PINK + (int(230 * fl),))
    burst(d, x0 + 30, 920, q - .5, 14, 107, 250, .4, PINK); ground(d)
def gy8(im, d, q, T, i):                                   # get through the cravings: hurdles
    ground(d); per = .55; ph = (q % per) / per; jump = math.sin(math.pi * min(1, ph / .6)) if ph < .6 else 0
    for k in range(4):
        hx = 300 + (k - ph) * 300 * 1.0 + 130
        if -50 < hx < 1130: d.line((hx - 50, GY - 170, hx + 50, GY - 170), fill=RED + (255,), width=12); d.line((hx - 45, GY - 170, hx - 45, GY), fill=RED + (200,), width=6); d.line((hx + 45, GY - 170, hx + 45, GY), fill=RED + (200,), width=6)
    f = fig2(d, 330, GY - 240 * jump, 1.0, la=150 - 60 * math.sin(q * 20), ra=40 + 60 * math.sin(q * 20), lean=.3, crouch=.3 * jump)
    rdev(d, f['hands'][1][0], f['hands'][1][1] - 10, .3, .9, MINT)
    for k in range(5): y = GY - 260 + k * 40; d.line((80, y - 240 * jump, 220, y - 240 * jump), fill=(255, 255, 255, 60), width=3)
def gy9(im, d, q, T, i):                                   # stamina comes back: HUD bar fills, jumping jacks speed up
    ground(d); p = eo(q / (T * .8)); sp = 4 + 12 * p; ph = abs(math.sin(q * sp)); x0 = 190
    fig2(d, 540, GY - 30 * ph, 1.3, la=-110 - 100 * ph, ra=-70 + 100 * ph, crouch=.1)
    sput(im, cached('stam', lambda: text_sprite('STAMINA', 46, FB, WH)), 540, 440, 1., 1.)
    for k in range(10):
        on = k < int(p * 10 + .5); x = x0 + k * 72; d.rounded_rectangle((x, 490, x + 60, 560), 10, outline=WH + (200,), width=4, fill=(GRN + (230,)) if on else None)
    if p > .95: burst(d, 540, 525, q - T * .8, 20, 109, 500, .5, GRN)
def gy10(im, d, q, T, i):                                  # leave it behind: locker clangs shut
    c = WH + (235,); x0, x1, y0 = 380, 640, GY - 760
    for xx in (x0 - 260, x0, x0 + 260): d.rectangle((xx, y0, xx + 260, GY), outline=(255, 255, 255, 150 if xx != x0 else 255), width=6)
    for xx in (x0 - 260, x0 + 260): [d.line((xx + 60, y0 + 60 + j * 22, xx + 200, y0 + 60 + j * 22), fill=(255, 255, 255, 90), width=4) for j in range(3)]
    d.line((x0 + 10, y0 + 400, x1 - 10, y0 + 400), fill=c, width=6); tp, tc = .35, .75
    if q > tp - .2: rdev(d, (x0 + x1) / 2, y0 + 400 - 42, 0, 1.2, MINT)
    op = eo(q / .15) * (1 - eo((q - tc) / .1)); dw = 260 * (1 - op * .9)
    d.polygon([(x0, y0), (x0 + dw, y0 + 40 * op), (x0 + dw, GY - 40 * op), (x0, GY)], outline=c, fill=(0, 0, 0, 255), width=6)
    for j in range(3): d.line((x0 + dw * .25, y0 + 60 + j * 22, x0 + dw * .75, y0 + 60 + j * 22 + 10 * op), fill=(255, 255, 255, 90), width=4)
    ring(d, 510, y0 + 380, (q - tc - .1) * 900, WH, 1 - (q - tc - .1) / .3 if q > tc + .1 else 0, 7)
    ground(d); wx = 820 + 300 * eo((q - tc) / (T - tc)) if q > tc else 820; fig2(d, wx, GY, 1.0, la=-110 + 20 * math.sin(q * 10), ra=-70 - 20 * math.sin(q * 10))
def gy11(im, d, q, T, i):                                  # earn your breath: through the finish tape
    ground(d); p = eo(q / (T * .7)); x = 120 + 520 * p; tb = T * .55; u = q - tb
    for k in range(6): y = GY - 250 + k * 35; d.line((x - 260, y, x - 120, y), fill=(255, 255, 255, 70), width=3)
    fig2(d, x, GY, 1.15, la=150 - 70 * math.sin(q * 22), ra=30 + 70 * math.sin(q * 22), lean=.35 if u < 0 else .35 - .35 * eo(u / .3))
    tx = 760; d.line((tx, GY, tx, GY - 360), fill=WH + (200,), width=8)
    if u < 0: d.line((tx - 400, GY - 180, tx, GY - 180), fill=GRN + (255,), width=6)
    else:
        for sg, L in ((-1, 200), (1, 200)): d.line([(tx - 400 * (sg < 0) - 0, GY - 180), (tx - 400 * (sg < 0) + sg * -1 * 0 + (L * eo(u / .3) * .2), GY - 180 + 160 * eo(u / .3))], fill=GRN + (255,), width=6)
        burst(d, x + 40, GY - 260, u, 36, 111, 900, .8, GRN, 600, 8)
SC = [gy0, gy1, gy2, gy3, gy4, gy5, gy6, gy7, gy8, gy9, gy10, gy11]
