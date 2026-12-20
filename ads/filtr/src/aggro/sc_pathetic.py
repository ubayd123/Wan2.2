GRN = (70, 240, 170); AMB = (255, 190, 60); RB = (120, 170, 255)
def pa0(im, d, q, T, i):                                   # STOP: pure black, giant word slams in
    u = q / .18; s = 1 + 2.2 * (1 - eo(u)); a = eo(q / .06)
    sput(im, cached('STOPBIG', lambda: text_sprite('STOP', 230, FB, RED)), 540, 860, s, a)
    if q > .18: ring(d, 540, 860, (q - .18) * 1800, RED, 1 - (q - .18) / .35, 10)
def pa1(im, d, q, T, i):                                   # caught on camera: viewfinder tightens on a slouched figure
    z = eo(q / (T * .8)); x0, y0, x1, y1 = 120 + 200 * z, 300 + 260 * z, 960 - 200 * z, 1200 - 40 * z; L_ = 90; c = WH + (240,)
    for (cx, cy, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)): d.line([(cx, cy + sy * L_), (cx, cy), (cx + sx * L_, cy)], fill=c, width=8)
    if int(q * 3) % 2 == 0: d.ellipse((x0 + 20, y0 + 22, x0 + 50, y0 + 52), fill=RED + (255,))
    sput(im, cached('rec', lambda: text_sprite('REC', 40, FB, WH)), x0 + 100, y0 + 37, 1., 1.)
    d.rounded_rectangle((330, GY - 170, 750, GY - 70), 26, outline=c, width=7, fill=(0, 0, 0, 255)); d.rounded_rectangle((330, GY - 330, 750, GY - 170), 30, outline=c, width=7, fill=(0, 0, 0, 255))
    for x in (320, 760): d.line((x, GY - 70, x, GY), fill=c, width=7)
    f = fig2(d, 540, GY - 120, 1.0, la=-100, ra=-85, crouch=.9, lean=.55, hdy=22); hx, hy = f['head']
    j = 6 * math.sin(q * 23); d.rectangle((hx - 70 + j, hy - 70, hx + 70 + j, hy + 70), outline=AMB + (230,), width=4)
def pa2(im, d, q, T, i):                                   # PAUSE: life on a playback bar, freeze-frame
    tp = wl(i, 1); fr = q > tp; tt = min(q, tp); c = WH + (240,)
    ph = 140 + 800 * min(1, tt / (T * .9)); d.line((140, 1080, 940, 1080), fill=(255, 255, 255, 90), width=10); d.line((140, 1080, ph, 1080), fill=RED + (255,), width=10); d.ellipse((ph - 18, 1062, ph + 18, 1098), fill=WH + (255,))
    sw = math.sin(tt * 9); fig2(d, 540, 1050, 1.05, la=-90 - 50 * sw, ra=-90 + 50 * sw, lean=.1, a=150 if fr else 255)
    if fr:
        u = q - tp; s = 1 + .6 * (1 - eo(u / .15)); a = eo(u / .08)
        for sg in (-1, 1): d.rounded_rectangle((540 + sg * 75 * s - 38 * s, 560 - 120 * s, 540 + sg * 75 * s + 38 * s, 560 + 120 * s), 16, fill=WH + (int(235 * a),))
        ring(d, 540, 560, 200 + u * 900, WH, 1 - u / .3, 7)
    ground(d)
def pa3(im, d, q, T, i):                                   # grown adult sucking scented plastic, every four minutes
    ground(d); f = fig2(d, 360, GY, 1.25, la=-75, ra=58); hx, hy = f['hands'][1]; rdev(d, hx + 4, hy - 6, -1.0, .8, PINK)
    nk = f['neck']; d.polygon([(nk[0] - 12, nk[1] + 22), (nk[0] + 12, nk[1] + 22), (nk[0] + 18, nk[1] + 110), (nk[0], nk[1] + 135), (nk[0] - 18, nk[1] + 110)], fill=RB + (230,))
    cx, cy, R = 790, 640, 190; ring(d, cx, cy, R, WH, 1., 8); lit = int(q / T * 15) + 1
    for k in range(15):
        a = math.radians(-90 + k * 24); col = RED if k < lit else (255, 255, 255)
        d.line((cx + (R - 40) * math.cos(a), cy + (R - 40) * math.sin(a), cx + (R - 12) * math.cos(a), cy + (R - 12) * math.sin(a)), fill=col + (255 if k < lit else 90,), width=12)
        if k == lit - 1: burst(d, hx + 10, hy - 20, (q % (T / 15)), 10, 300 + k, 240, .4, PINK, size=6)
    a = math.radians(-90 + q / T * 360); d.line((cx, cy, cx + (R - 55) * math.cos(a), cy + (R - 55) * math.sin(a)), fill=WH + (255,), width=10)
    sput(im, cached('4m', lambda: text_sprite('EVERY 4 MIN', 50, FB, AMB)), cx, cy + R + 70, 1., 1.)
def hand(d, cx, cy, s, flip, col, a=255):
    c = col + (a,); w = int(9 * s); d.rounded_rectangle((cx - 70 * s, cy - 40 * s, cx + 70 * s, cy + 110 * s), 40 * s, outline=c, width=w)
    for k in range(4):
        x = cx - 52 * s + k * 35 * s; d.line((x, cy - 40 * s, x + (k - 1.5) * 6 * s, cy - (150 + 18 * (k in (1, 2))) * s), fill=c, width=w)
    tx = cx + flip * 70 * s; d.line((tx, cy + 30 * s, tx + flip * 70 * s, cy - 40 * s), fill=c, width=w)
def pa4(im, d, q, T, i):                                   # the hands shake
    rng = random.Random(int(q * 30)); amp = 14 + 10 * math.sin(q * 3) ** 2
    for sg, x in ((-1, 330), (1, 750)):
        jx, jy = rng.uniform(-amp, amp), rng.uniform(-amp, amp); hand(d, x + jx, 760 + jy, 1.5, sg, WH)
        for k in range(3):
            r = 230 + k * 28; a0 = 200 if sg < 0 else -20; d.arc((x - r, 760 - r, x + r, 760 + r), a0 + rng.uniform(-8, 8), a0 + 40 + rng.uniform(-8, 8), fill=RED + (int(200 - 50 * k),), width=6)
def pa5(im, d, q, T, i):                                   # don't even enjoy it: flat face, joy meter dead at zero
    cx, cy = 540, 640; ring(d, cx, cy, 250, WH, 1., 10)
    for sg in (-1, 1): d.ellipse((cx + sg * 90 - 18, cy - 70, cx + sg * 90 + 18, cy - 34), fill=WH + (255,))
    d.line((cx - 110, cy + 110, cx + 110, cy + 110), fill=WH + (255,), width=12)
    bx0, bx1, by = 200, 880, 1040; d.rounded_rectangle((bx0, by - 30, bx1, by + 30), 30, outline=WH + (230,), width=6)
    lv = .06 + .03 * math.sin(q * 20); d.rounded_rectangle((bx0 + 8, by - 22, bx0 + 8 + (bx1 - bx0 - 16) * lv, by + 22), 22, fill=RED + (230,))
    sput(im, cached('joy', lambda: text_sprite('ENJOYMENT', 44, FB, (200, 200, 200))), 540, by - 80, 1., 1.)
    t0 = wl(i, 3)
    if q > t0: u = q - t0; sput(im, cached('0p', lambda: text_sprite('0%', 120, FB, RED)), 800, 380, 1 + 1.2 * (1 - eo(u / .15)), eo(u / .06))
def pa6(im, d, q, T, i):                                   # terrified of silence: the noise dies, the head gets loud
    amp = 120 * max(0, 1 - q / (T * .55)); pts = [(x, 330 + amp * math.sin(x * .05 + q * 14) * math.sin(x * .011)) for x in range(60, 1021, 12)]
    d.line(pts, fill=(RB if amp > 2 else WH) + (230,), width=6)
    ground(d); f = fig2(d, 540, GY, 1.1, la=-30, ra=-150, crouch=1., lean=.4, hdy=30); hx, hy = f['head']
    rng = random.Random(61); n = int(30 + q / T * 260); x, y = hx, hy - 230; pts = [(x, y)]; R = 60 + 170 * eo(q / T)
    for k in range(n):
        x += rng.uniform(-38, 38); y += rng.uniform(-38, 38); dx, dy = x - hx, y - (hy - 230); r = math.hypot(dx, dy)
        if r > R: x, y = hx + dx / r * R, hy - 230 + dy / r * R
        pts.append((x, y))
    d.line(pts, fill=(RED if q > wl(i, 7) else WH) + (220,), width=4)
def pa7(im, d, q, T, i):                                   # cut the nicotine out completely: tank slashed, drains to zero
    ts = wl(i, 0) + .15; u = q - ts; x0, x1, y0, y1 = 380, 700, 380, 1100; c = WH + (240,)
    lv = 1. if u < 0 else max(0., 1 - eo(u / (T * .6))); d.rounded_rectangle((x0, y0, x1, y1), 40, outline=c, width=9)
    if lv > .01: d.rounded_rectangle((x0 + 14, y1 - 14 - (y1 - y0 - 28) * lv, x1 - 14, y1 - 14), 28, fill=RED + (200,))
    sput(im, cached('nic', lambda: text_sprite('NICOTINE', 52, FB, WH)), 540, y0 - 60, 1., 1.)
    sput(im, text_sprite(f'{int(round(lv * 100))}%', 90, FB, GRN if lv < .01 else WH), 540, 740, 1., 1.)
    if u > 0:
        s = eo(u / .1); d.line((x0 - 120, y1 + 40, x0 - 120 + (x1 - x0 + 240) * s, y1 + 40 - (y1 - y0 + 80) * s), fill=WH + (255,), width=14); burst(d, 540, 740, u, 28, 707, 650, .5, ORG)
        for k in range(8):
            uu = u - k * .06
            if uu > 0: d.ellipse((540 - 9, y1 + 10 + uu * 900, 540 + 9, y1 + 28 + uu * 900), fill=RED + (int(220 * max(0, 1 - uu / .5)),))
    if lv < .01: ring(d, 540, 740, 100 + (u - T * .6) * 600, GRN, 1 - (u - T * .6) / .4, 8)
def pa8(im, d, q, T, i):                                   # hand-to-mouth itch: the loop, then the inhaler rides it calm
    ground(d); f = fig2(d, 540, GY, 1.3, la=-70, ra=-60); hd = f['head']; p0 = (f['hands'][1][0] + 30, f['hands'][1][1]); p2 = (hd[0] + 35, hd[1] + 10); p1 = (p0[0] + 260, (p0[1] + p2[1]) / 2)
    for k in range(18):
        u = k / 17; x, y = bez(p0, p1, p2, u); d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=WH + (130,))
    cal = eo((q - T * .45) / (T * .3)); col = tuple(int(r * (1 - cal) + g * cal) for r, g in zip(RED, GRN))
    rng = random.Random(int(q * 20))
    for k in range(5):
        a = k * 1.25 + q * 4; r = 70 + 10 * rng.random(); x, y = p0[0] + r * math.cos(a), p0[1] + r * math.sin(a)
        d.line([(x - 14, y - 10), (x - 4, y + 10), (x + 6, y - 10), (x + 16, y + 10)], fill=col + (int(240 * (1 - .7 * cal)),), width=5)
    u = (q * 1.6) % 1; x, y = bez(p0, p1, p2, eo(u)); rdev(d, x, y, -.6 * u, .85, MINT)
    if cal > .5: ring(d, p0[0], p0[1], 60 + 80 * cal, GRN, cal * .7, 6)
def pa9(im, d, q, T, i):                                   # the cravings die: a spiked thing withers and crumbles
    cx, cy = 540, 700; p = q / T; td = .78; R = 260 * (1 - .55 * eo(p / td)); sp = 1 - eo(p / td)
    col = tuple(int(a * (1 - eo(p / td)) + b * eo(p / td)) for a, b in zip(RED, (110, 110, 110)))
    if p < td:
        pts = []
        for k in range(44):
            a = k / 44 * 2 * math.pi; rr = R * (1 + (.35 * sp if k % 2 else 0) + .04 * math.sin(q * 20 + k)); pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        d.polygon(pts, fill=col + (60,), outline=col + (255,), width=7)
        for sg in (-1, 1): d.line((cx + sg * 60 - 25, cy - 40 - sg * 0, cx + sg * 60 + 25, cy - 40 + 22), fill=col + (255,), width=8)
    else: burst(d, cx, cy, q - td * T, 60, 909, 500, .7, (150, 150, 150), g=900, size=9)
    ground(d); fig2(d, 170, GY, .9, la=-110, ra=-70); rdev(d, 225, GY - 205, .2, .6, MINT)
def pa10(im, d, q, T, i):                                  # bin the inhaler too: lid flips, it drops in, slam
    ground(d); c = WH + (240,); bx = 760; d.polygon([(bx - 140, GY - 420), (bx + 140, GY - 420), (bx + 115, GY), (bx - 115, GY)], outline=c, width=8, fill=(0, 0, 0, 255))
    for k in range(3): d.line((bx - 60 + k * 60, GY - 360, bx - 52 + k * 52, GY - 50), fill=(255, 255, 255, 90), width=5)
    to, tc = .1, .7; op = eo((q - to) / .12) * (1 - eo((q - tc) / .08)); ang = -op * 1.9; hx, hy = bx + 150, GY - 425
    pts = [(hx + px * math.cos(ang) - py * math.sin(ang), hy + px * math.sin(ang) + py * math.cos(ang)) for px, py in ((-300, -26), (0, -26), (0, 6), (-300, 6))]; d.polygon(pts, outline=c, width=8, fill=(0, 0, 0, 255))
    d.line((bx - 40, GY + 4, bx - 70, GY + 4), fill=c, width=10)
    f = fig2(d, 260, GY, 1.1, ra=40 - 90 * eo((q - .15) / .15)); u = (q - .25) / .4
    if u < 0: rdev(d, f['hands'][1][0], f['hands'][1][1] - 10, 0, .8, MINT)
    elif u < 1: x, y = bez((f['hands'][1][0], f['hands'][1][1] - 10), (520, GY - 900), (bx, GY - 380), u); rdev(d, x, y, u * 12, .8, MINT)
    if q > tc + .05: uu = q - tc - .05; burst(d, bx, GY - 430, uu, 22, 1010, 500, .45, GRN); sput(im, cached('too', lambda: text_sprite('GONE.', 110, FB, GRN)), bx, GY - 620, 1 + .6 * (1 - eo(uu / .15)), eo(uu / .06))
def pa11(im, d, q, T, i):                                  # take your life back: catch the light, raise it
    ground(d); tg = T * .38; g = q > tg; u = q - tg
    if g:
        for k in range(16):
            a = k / 16 * 2 * math.pi + q * .4; r0, r1 = 180, 180 + 700 * eo(u / .4); d.line((540 + r0 * math.cos(a), 460 + r0 * math.sin(a), 540 + r1 * math.cos(a), 460 + r1 * math.sin(a)), fill=AMB + (int(120 * (1 - .4 * eo(u / .6))),), width=6)
    f = fig2(d, 540, GY, 1.25, la=(100 if not g else 125 + 10 * math.sin(q * 3)), ra=(80 if not g else 55 - 10 * math.sin(q * 3)), lean=0)
    oy = (200 + 260 * eo(q / tg)) if not g else 460 - 30 * eo(u / .3); ox = 540
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((ox - 150, oy - 150, ox + 150, oy + 150), fill=GRN + (110,)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(40)))
    d.ellipse((ox - 85, oy - 85, ox + 85, oy + 85), fill=GRN + (230,), outline=WH + (255,), width=6); sput(im, cached('life', lambda: text_sprite('LIFE', 54, FB, (0, 0, 0))), ox, oy, 1., 1.)
    if g: burst(d, ox, oy, u, 30, 1111, 700, .6, GRN)
SC = [pa0, pa1, pa2, pa3, pa4, pa5, pa6, pa7, pa8, pa9, pa10, pa11]
