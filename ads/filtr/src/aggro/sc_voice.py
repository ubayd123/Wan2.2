GRN = (70, 240, 170); BEER = (240, 170, 60)
def vo0(im, d, q, T, i):                                   # listen to yourself laugh
    c = WH + (240,); ex, ey = 230, 720
    d.arc((ex - 120, ey - 200, ex + 120, ey + 200), 250, 110 + 360, fill=c, width=10); d.arc((ex - 60, ey - 100, ex + 60, ey + 80), 260, 100 + 360, fill=(255, 255, 255, 150), width=6)
    for k in range(4):
        u = (q * 1.3 + k / 4) % 1; r = 80 + (1 - u) * 480; d.arc((ex + 120 - r, ey - r, ex + 120 + r, ey + r), -30, 30, fill=WH + (int(200 * u),), width=6)
    for k in range(10):
        h = 40 + 220 * abs(math.sin(q * 9 + k * .8)) * abs(math.sin(q * 3.1 + k)); x = 520 + k * 50; d.rounded_rectangle((x - 16, ey - h / 2, x + 16, ey + h / 2), 14, fill=WH + (230,))
    ground(d)
def vo1(im, d, q, T, i):                                   # that isn't a laugh: the smile turns into a rattle
    cx, cy, R = 540, 720, 300; p = eo((q - .2) / .5); wob = math.sin(q * 30) * 8 * p
    ring(d, cx + wob, cy, R, WH if p < .5 else RED, 1., 10)
    for sg in (-1, 1): d.ellipse((cx + wob + sg * 100 - 22, cy - 110 - 22, cx + wob + sg * 100 + 22, cy - 110 + 22), fill=WH + (255,))
    pts = []
    for k in range(41):
        t = k / 40; x = cx + wob - 170 + 340 * t; smile = 90 * math.sin(math.pi * t); jag = (28 if k % 2 else -28) * p * (1 + .3 * math.sin(q * 40 + k))
        pts.append((x, cy + 60 + smile * (1 - p) + jag))
    d.line(pts, fill=(WH if p < .5 else RED) + (255,), width=10); ground(d)
def vo2(im, d, q, T, i):                                   # a wet rattle from a chest begging for mercy
    cx = 540; c = WH + (230,); tor = [(cx - 230, 1220), (cx - 250, 720), (cx - 180, 480), (cx + 180, 480), (cx + 250, 720), (cx + 230, 1220)]; d.line(tor, fill=c, width=8, joint='curve')
    sh = math.sin(q * 34) * .5; rx, ry = cx, 820; L = 200
    ex, ey = rx + L * math.sin(sh), ry - L * math.cos(sh); d.line((rx, ry + 60, ex, ey), fill=WH + (255,), width=12); d.ellipse((ex - 70, ey - 90, ex + 70, ey + 50), outline=WH + (255,), width=8, fill=(255, 255, 255, 30))
    for j in range(8):
        u = (q * 2 + j / 8) % 1; a = -math.pi / 2 + (j - 3.5) * .35; x, y = ex + math.cos(a) * 200 * u, ey - 20 + math.sin(a) * 200 * u + 300 * u * u; d.ellipse((x - 7, y - 11, x + 7, y + 11), fill=(120, 190, 255, int(220 * (1 - u))))
    fx, fy = cx + 170, 560; d.line((fx, fy, fx + 90, fy - 180), fill=WH + (230,), width=6)
    wv = [(fx + 90 + t * 150, fy - 180 + t * 20 + 16 * math.sin(t * 6 - q * 10)) for t in np.linspace(0, 1, 12)]; d.polygon(wv + [(x, y + 90) for x, y in wv[::-1]], fill=WH + (230,))
def vo3(im, d, q, T, i):                                   # you're twenty-five
    ground(d); c = WH + (240,); cx = 540
    d.rounded_rectangle((cx - 300, GY - 300, cx + 300, GY), 30, outline=c, width=8, fill=(0, 0, 0, 255)); d.line([(cx - 300 + k * 40, GY - 300 + (20 if k % 2 else 50)) for k in range(16)], fill=PINK + (230,), width=8)
    for k, dg in enumerate(('2', '5')):
        x = cx - 80 + k * 160; sput(im, cached(('cd', dg), lambda dg=dg: text_sprite(dg, 220, FB, WH)), x, GY - 430, 1., 1.)
        fl = 1 + .15 * math.sin(q * 25 + k * 2); d.polygon([(x, GY - 600 - 50 * fl), (x + 22, GY - 560), (x, GY - 535), (x - 22, GY - 560)], fill=ORG + (255,))
    for k in range(14): u = (q * .6 + k / 14) % 1; x = 100 + (k * 71) % 880; d.rectangle((x - 6, 300 + u * 900, x + 6, 312 + u * 900), fill=[PINK, ORG, GRN][k % 3] + (200,))
def vo4(im, d, q, T, i):                                   # sounding like a fifty-year-old pub landlord
    p = eo((q - .1) / (T * .6)); c = WH + (240,); ground(d)
    d.rectangle((560, GY - 330, 1040, GY), outline=c, width=7, fill=(0, 0, 0, 255)); d.line((540, GY - 330, 1060, GY - 330), fill=c, width=12)
    for k, x in enumerate((640, 760, 880)): d.line((x, GY - 330, x, GY - 470), fill=c, width=10); d.rounded_rectangle((x - 18, GY - 560, x + 18, GY - 460), 10, fill=(BEER if k != 1 else GRN) + (230,))
    x0 = 330; f = fig2(d, x0, GY, 1.25, la=-110, ra=-60 + 40 * p, hdy=10 * p)
    if p > 0:
        nk, hp = f['neck'], f['hip']; bw = 90 * p; d.chord((nk[0] - 40, nk[1] + 40, nk[0] + 40 + bw * 2, hp[1] + 10), 270, 90, outline=WH + (255,), width=9)
        hx, hy = f['head']; d.polygon([(hx - 40, hy - 18), (hx + 50, hy - 18), (hx + 60, hy - 34 - 6 * p), (hx - 35, hy - 40)], fill=WH + (int(255 * p),))
        d.line([(hx - 20, hy + 14), (hx + 10, hy + 6 + 4 * p), (hx + 40, hy + 14)], fill=(0, 0, 0, int(255 * p)), width=8)
        hx2, hy2 = f['hands'][1]; d.rounded_rectangle((hx2 - 26, hy2 - 80, hx2 + 26, hy2), 8, outline=WH + (int(255 * p),), width=5, fill=BEER + (int(160 * p),))
    sput(im, text_sprite(str(int(25 + 25 * p)), 90, FB, RED if p > .5 else WH), x0, GY - 520, 1., 1.)
def vo5(im, d, q, T, i):                                   # twenty a day since Thatcher: years spin, tally marks pile up
    n = int(q * 34); c = WH + (220,)
    for k in range(n):
        g, j = divmod(k, 5); col, row = g % 8, g // 8; x = 110 + col * 110 + j * 18; y = 640 + row * 120
        if y > 1180: continue
        if j < 4: d.line((x, y, x, y + 80), fill=c, width=6)
        else: d.line((x - 80, y + 70, x - 4, y + 10), fill=RED + (255,), width=6)
    yr = int(1979 + min(1, q / (T * .85)) * 47); sput(im, text_sprite(str(yr), 170, FB, WH), 540, 470, 1., 1.)
    sput(im, cached('since', lambda: text_sprite('SINCE', 40, FB, (200, 200, 200))), 540, 340, 1., 1.); ground(d)
def vo6(im, d, q, T, i):                                   # ruin your own vocal cords
    cx, top, bot = 540, 420, 1120; p = eo(q / (T * .9)); c = WH + (220,)
    d.ellipse((cx - 260, top - 40, cx + 260, bot + 40), outline=c, width=8)
    for sg in (-1, 1):
        pts = []
        for k in range(30):
            t = k / 29; y = top + 30 + (bot - top - 60) * t; x = cx + sg * (20 + 170 * t) + sg * 14 * math.sin(q * 60 + t * 8) * (1 - .5 * p)
            if p > .2 and k % 3 == 0: x += sg * 26 * p * ((k * 7) % 5 - 2) / 2
            pts.append((x, y))
        d.line(pts, fill=(PINK if p < .4 else RED) + (255,), width=14)
    rng = random.Random(222)
    for k in range(int(20 * p)): y = rng.uniform(top + 60, bot - 60); t = (y - top) / (bot - top); sg = 1 if k % 2 else -1; x = cx + sg * (20 + 170 * t); d.line((x, y, x + sg * rng.uniform(20, 50), y + rng.uniform(-20, 20)), fill=RED + (230,), width=4)
def vo7(im, d, q, T, i):                                   # stamina at the same time: a candle burning at both ends
    cy = 760; p = min(1, q / (T * .95)); L = 380 * (1 - .75 * p); c = WH + (240,)
    d.rounded_rectangle((540 - L, cy - 40, 540 + L, cy + 40), 16, outline=c, width=8, fill=(255, 255, 255, 25))
    for sg in (-1, 1):
        x = 540 + sg * L; fl = 1 + .2 * math.sin(q * 22 + sg); d.line((x, cy, x + sg * 30, cy), fill=c, width=5)
        d.polygon([(x + sg * 30, cy - 34), (x + sg * (30 + 90 * fl), cy), (x + sg * 30, cy + 34), (x + sg * 50, cy)], fill=ORG + (255,))
        for j in range(4): u = (q * 2 + j / 4) % 1; d.ellipse((x + sg * (80 + u * 30) - 6, cy - u * 200 - 6, x + sg * (80 + u * 30) + 6, cy - u * 200 + 6), fill=(200, 200, 200, int(150 * (1 - u))))
    sput(im, cached('vce', lambda: text_sprite('VOICE', 46, FB, WH)), 200, cy + 130, 1., 1.); sput(im, cached('stm', lambda: text_sprite('STAMINA', 46, FB, WH)), 880, cy + 130, 1., 1.)
    for j in range(6): u = (q * 1.5 + j / 6) % 1; x = 540 + (j - 2.5) * 100; d.ellipse((x - 8, cy + 40 + u * 300, x + 8, cy + 56 + u * 300), fill=(255, 255, 255, int(160 * (1 - u))))
def vo8(im, d, q, T, i):                                   # hold the line: tug of war
    ground(d); pull = math.sin(q * 4) * 14; x = 330 + pull
    f = fig2(d, x, GY, 1.2, la=8, ra=-8, lean=-.55, crouch=.35); hy = f['hands'][0][1]
    d.line((x + 40, hy, W + 50, hy + 30), fill=(255, 255, 255, 230), width=12)
    for k in range(10): xx = x + 80 + k * 80; d.line((xx, hy + 2 + k * 3 - 6, xx + 30, hy + 2 + k * 3 + 6), fill=(0, 0, 0, 160), width=4)
    for k in range(3): u = (q * 2 + k / 3) % 1; d.line((W - 60 - u * 40, hy - 40 + k * 40, W - 10, hy - 40 + k * 40), fill=RED + (int(220 * (1 - u)),), width=6)
    rdev(d, f['hip'][0] - 30, f['hip'][1] + 10, .3, 1.0, MINT); gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((x - 180, GY - 360, x + 120, GY + 20), fill=MINT + (55,)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(35)))
    for k in range(4): u = (q * 3 + k / 4) % 1; d.ellipse((x - 70 - u * 80 - 10, GY - 10 - u * 40, x - 70 - u * 80 + 10, GY + 10 - u * 40), fill=(200, 200, 200, int(130 * (1 - u))))
def vo9(im, d, q, T, i):                                   # the nicotine leaves your system: little red dots walk out
    c = WH + (230,); x0, y0, x1, y1 = 140, 560, 640, GY; p = eo(q / T)
    d.rectangle((x0, y0, x1, y1), outline=c, width=8, fill=MINT + (int(22 * p),)); d.rectangle((x1 - 8, y1 - 200, x1 + 8, y1), fill=(0, 0, 0, 255))
    sput(im, cached('sys', lambda: text_sprite('SYSTEM', 50, FB, WH)), (x0 + x1) / 2, y0 - 50, 1., 1.); ground(d)
    for k in range(9):
        st = k * .2; u = q - st
        if u < 0: x = x0 + 60 + (k % 4) * 110; y = y1 - 40 - (k // 4) * 70
        else: x = min(1180, x1 - 30 + u * 380); y = y1 - 30
        b = abs(math.sin(q * 14 + k)) * 10 * (u > 0); d.ellipse((x - 20, y - 50 - b, x + 20, y - 10 - b), fill=RED + (255,))
        if u > 0:
            for sg in (-1, 1): d.line((x, y - 14 - b, x + sg * 12 + 8 * math.sin(q * 14 + k), y + 6), fill=RED + (255,), width=5)
def vo10(im, d, q, T, i):                                  # bin it: dropped in a bag that ties itself
    ground(d); cx = 540; td = .35; tw = .7; c = WH + (240,)
    tie = eo((q - tw) / .35); nh = 120 * (1 - .6 * tie)
    body = [(cx - 230, GY), (cx - 260, GY - 250), (cx - 200, GY - 400), (cx - 60 * (1 - tie) - 30, GY - 430 - nh * .2), (cx + 60 * (1 - tie) + 30, GY - 430 - nh * .2), (cx + 200, GY - 400), (cx + 260, GY - 250), (cx + 230, GY)]
    d.polygon(body, fill=(20, 20, 24, 255), outline=c, width=8)
    if tie > 0:
        for sg in (-1, 1): d.polygon([(cx, GY - 450), (cx + sg * 90, GY - 540 - 20 * math.sin(q * 6)), (cx + sg * 40, GY - 470)], fill=(20, 20, 24, 255), outline=c, width=6)
        for k in range(3): a = q * 20 + k * 2.1; d.arc((cx - 40, GY - 470, cx + 40, GY - 430), math.degrees(a), math.degrees(a) + 90, fill=GRN + (230,), width=5)
    if q < td + .05: u = min(1, q / td); rdev(d, cx, 300 + (GY - 450 - 300) * u * u, u * 6, 1.4, MINT)
    burst(d, cx, GY - 430, q - td, 12, 241, 300, .4, MINT); ring(d, cx, GY - 430, (q - tw - .35) * 700, WH, 1 - (q - tw - .35) / .3 if q > tw + .35 else 0, 6)
def vo11(im, d, q, T, i):                                  # get your real voice back
    ground(d); f = fig2(d, 300, GY, 1.3, la=-140, ra=40, hdy=-8); hx, hy = f['head']
    for k in range(6):
        u = (q * 1.1 + k / 6) % 1; r = 60 + u * 760; d.arc((hx - r, hy - r, hx + r, hy + r), -35, 35, fill=GRN + (int(230 * (1 - u)),), width=int(10 - 6 * u))
    for k in range(4):
        u = (q * .7 + k / 4) % 1; x = hx + 150 + u * 520; y = hy - 60 - u * 260 + 30 * math.sin(u * 8 + k)
        d.ellipse((x - 20, y - 14, x + 20, y + 14), fill=WH + (int(230 * (1 - u)),)); d.line((x + 18, y, x + 18, y - 80), fill=WH + (int(230 * (1 - u)),), width=5)
SC = [vo0, vo1, vo2, vo3, vo4, vo5, vo6, vo7, vo8, vo9, vo10, vo11]
