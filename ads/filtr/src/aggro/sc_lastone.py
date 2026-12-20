RB = (120, 170, 255); GRN = (70, 240, 170); AMB = (255, 190, 60)
def bubble(im, d, x, y, s, txt, a=1.):
    w, h = 190 * s, 70 * s; d.rounded_rectangle((x - w, y - h, x + w, y + h), 30 * s, outline=WH + (int(240 * a),), width=max(2, int(6 * s)), fill=(0, 0, 0, 255)); d.polygon([(x - 20 * s, y + h - 2), (x + 20 * s, y + h - 2), (x - 30 * s, y + h + 40 * s)], fill=WH + (int(240 * a),))
    sput(im, cached(('bub', txt), lambda: text_sprite(txt, 44, FB, WH)), x, y, s, a)
def la0(im, d, q, T, i):                                   # "this is the last one" so many times
    rng = random.Random(401); n = int(q * 7) + 1
    for k in range(min(n, 18)):
        x, y = rng.uniform(220, 860), rng.uniform(380, 1080); u = q - k / 7; s = (.7 + .3 * rng.random()) * (1 + .4 * (1 - eo(u / .12)))
        bubble(im, d, x, y, s, 'LAST ONE', .5 + .5 * (k == n - 1))
    sput(im, text_sprite(f'x{n * 7}', 90, FB, RED), 880, 320, 1., 1.); ground(d)
def la1(im, d, q, T, i):                                   # practically a catchphrase: sitcom applause
    c = WH + (235,); d.rounded_rectangle((120, 420, 960, 1000), 40, outline=c, width=10, fill=(0, 0, 0, 255)); d.line((420, 1000, 360, 1100), fill=c, width=8); d.line((660, 1000, 720, 1100), fill=c, width=8)
    fig2(d, 540, 960, .9, la=150, ra=30 + 20 * math.sin(q * 8)); sput(im, cached('lo', lambda: text_sprite('"LAST ONE!"', 60, FB, AMB)), 540, 560, 1. + .06 * math.sin(q * 10), 1.)
    on = (int(q * 6) % 2 == 0) and q > .3; d.rounded_rectangle((300, 240, 780, 340), 16, outline=RED + (255,), width=6, fill=RED + (140 if on else 20,)); sput(im, cached('app', lambda: text_sprite('APPLAUSE', 56, FB, WH)), 540, 290, 1., 1. if on else .4)
    ground(d)
def la2(im, d, q, T, i):                                   # finish the pod, swear you're done
    ground(d); lv = max(0, 1 - q / (T * .4)); px, py = 300, 760
    d.rounded_rectangle((px - 70, py - 200, px + 70, py + 200), 30, outline=WH + (240,), width=8); d.rounded_rectangle((px - 52, py + 180 - 360 * lv, px + 52, py + 182), 20, fill=PINK + (200,)) if lv > .02 else None
    d.rectangle((px - 25, py - 260, px + 25, py - 200), outline=WH + (240,), width=6)
    sw = eo((q - wl(i, 4) + .1) / .2); f = fig2(d, 700, GY, 1.2, ra=-70 + 160 * sw)
    if sw > 0: sput(im, cached('done', lambda: text_sprite('DONE.', 120, FB, WH)), 700, 520, 1 + .5 * (1 - sw), sw)
def la3(im, d, q, T, i):                                   # throw it in the kitchen bin (under the sink)
    c = WH + (230,); d.line((80, GY - 420, 1000, GY - 420), fill=c, width=12); d.rectangle((120, GY - 410, 980, GY), outline=(255, 255, 255, 140), width=5)
    for x in (120, 410, 700): d.line((x, GY - 410, x, GY), fill=(255, 255, 255, 140), width=5)
    d.arc((330, GY - 620, 470, GY - 420), 180, 300, fill=c, width=10); d.ellipse((300, GY - 435, 520, GY - 415), outline=c, width=5)
    op = eo((q - .1) / .15) * (1 - eo((q - .75) / .1)); x0 = 410; w = 290 * (1 - op * .85)
    d.rectangle((x0 + 20, GY - 300, x0 + 260, GY - 20), outline=(255, 255, 255, 160), width=5); d.rounded_rectangle((x0 + 60, GY - 260, x0 + 220, GY - 30), 20, outline=c, width=5, fill=(0, 0, 0, 255))
    d.polygon([(x0, GY - 410), (x0 + w, GY - 410 + 30 * op), (x0 + w, GY - 30 * op), (x0, GY)], fill=(0, 0, 0, 255), outline=c, width=6)
    if .2 < q < .62: u = (q - .2) / .42; rdev(d, 900 + (x0 + 140 - 900) * u, GY - 700 + (GY - 280 - GY + 700) * u - 200 * math.sin(math.pi * u), u * 9, 1.2, PINK)
    ring(d, x0 + 140, GY - 200, (q - .85) * 700, WH, 1 - (q - .85) / .3 if q > .85 else 0, 6)
def la4(im, d, q, T, i):                                   # three hours later, digging it back out
    ground(d); tf = .6; c = WH + (240,)
    if q < tf:
        cx, cy = 540, 720; ring(d, cx, cy, 230, WH, 1., 10); a = math.radians(q * 1800); d.line((cx, cy, cx + 180 * math.sin(a), cy - 180 * math.cos(a)), fill=WH + (255,), width=10); d.line((cx, cy, cx + 120 * math.sin(a / 12), cy - 120 * math.cos(a / 12)), fill=WH + (255,), width=14)
        sput(im, cached('3h', lambda: text_sprite('+3 HRS', 80, FB, AMB)), cx, cy + 330, 1., 1.)
    else:
        bx = 540; d.rounded_rectangle((bx - 150, GY - 420, bx + 150, GY), 24, outline=c, width=8, fill=(0, 0, 0, 255))
        hip = (bx + 10, GY - 430); kick = math.sin(q * 18)
        for k in range(2): d.line([hip, (hip[0] + (k * 2 - 1) * 60 + kick * 30 * (k * 2 - 1), hip[1] - 160 - kick * 20)], fill=WH + (255,), width=10)
        d.line([hip, (bx - 20, GY - 360)], fill=WH + (255,), width=10)
        items = ['peel', 'can', 'paper']
        for k in range(6):
            u = (q - tf) * 1.6 - k * .15
            if u < 0: continue
            u = u % 1.2; x = bx + (k - 2.5) * 90 * u * 3; y = GY - 430 - 500 * u + 900 * u * u; kind = items[k % 3]; an = u * 8 + k
            if kind == 'can': d.rounded_rectangle((x - 18, y - 30, x + 18, y + 30), 6, outline=RED + (230,), width=5)
            elif kind == 'peel': d.arc((x - 40, y - 40, x + 40, y + 40), math.degrees(an), math.degrees(an) + 120, fill=AMB + (230,), width=10)
            else: d.polygon([(x - 26, y - 20), (x + 20, y - 26), (x + 26, y + 20), (x - 20, y + 26)], outline=WH + (200,), width=3)
def la5(im, d, q, T, i):                                   # walking to the shop in the rain
    rng = random.Random(451); fl = 1 if abs(q - T * .4) < .05 else 0
    if fl: d.rectangle((0, 0, W, H), fill=(255, 255, 255, 40)); d.line([(820, 0), (760, 160), (840, 240), (770, 420)], fill=WH + (255,), width=8)
    for k in range(120): x = rng.uniform(-200, W); y = (rng.uniform(0, H) + q * 2200) % (GY + 60); d.line((x + y * .25, y, x + y * .25 + 14, y + 50), fill=RB + (110,), width=2)
    ground(d); sx = 900; d.rectangle((sx - 120, GY - 380, sx + 160, GY), outline=(255, 255, 255, 160), width=5); d.rounded_rectangle((sx - 130, GY - 470, sx + 170, GY - 390), 10, fill=AMB + (220,))
    sput(im, cached('open', lambda: text_sprite('OPEN 24/7', 40, FB, (0, 0, 0))), sx + 20, GY - 430, 1., 1.)
    p = q / T; x = 160 + 380 * p; f = fig2(d, x, GY, 1.05, la=-130 + 20 * math.sin(q * 9), ra=-60 + 20 * math.sin(q * 9), lean=.35, hdy=10); hx, hy = f['head']; d.arc((hx - 44, hy - 44, hx + 44, hy + 44), 180, 360, fill=WH + (255,), width=8)
    for k in range(3): u = (q * 2 + k / 3) % 1; px = x - 30 + k * 30; d.arc((px - 40 * u - 10, GY - 10 * u - 4, px + 40 * u + 10, GY + 10 * u + 4), 180, 360, fill=RB + (int(220 * (1 - u)),), width=4)
def la6(im, d, q, T, i):                                   # promises you don't keep: the contract tears
    tr = T * .45; u = q - tr; c = WH + (240,)
    for sg in (-1, 1):
        off = 0 if u < 0 else sg * (60 + 500 * u * u); rot = 0 if u < 0 else sg * u * .5; yy = 0 if u < 0 else 900 * u * u
        x0 = 540 + off; P = [(x0 - 280 * (sg < 0), 420), (x0 + 280 * (sg > 0), 420), (x0 + 280 * (sg > 0), 1100), (x0 - 280 * (sg < 0), 1100)]
        zig = [(x0 + (12 if k % 2 else -12), 420 + k * 34) for k in range(21)]
        pts = ([P[0]] + zig + [P[3]]) if sg < 0 else ([P[1]] + zig + [P[2]])
        cx0, cy0 = x0, 760; pts = [(cx0 + (px - cx0) * math.cos(rot) - (py - cy0) * math.sin(rot), cy0 + yy + (px - cx0) * math.sin(rot) + (py - cy0) * math.cos(rot)) for px, py in pts]
        fa = 1. if u < 0 else max(0., 1 - u / .7); d.polygon(pts, fill=(20, 20, 24, int(255 * fa)), outline=WH + (int(240 * fa),), width=5)
    if u < 0:
        sput(im, cached('prom', lambda: text_sprite('I PROMISE', 64, FB, WH)), 540, 520, 1., 1.)
        for k in range(5): d.line((330, 620 + k * 60, 750, 620 + k * 60), fill=(255, 255, 255, 110), width=4)
        d.line([(340, 1000), (400, 960), (440, 1010), (500, 950), (560, 1000)], fill=RB + (255,), width=5)
    else: ring(d, 540, 760, u * 1000, RED, 1 - u / .35, 8)
def la7(im, d, q, T, i):                                   # survive the first brutal week
    days = ['M', 'T', 'W', 'T', 'F', 'S', 'S']; p = min(7, q / (T * .85) * 7)
    for k in range(7):
        x = 110 + k * 125; d.rounded_rectangle((x - 50, 860, x + 50, 960), 14, outline=WH + (230,), width=5); sput(im, cached(('dy', k), lambda k=k: text_sprite(days[k], 46, FB, WH)), x, 830 - 20, 1., 1.)
        if p > k + .5: d.line([(x - 26, 910), (x - 6, 932), (x + 30, 884)], fill=GRN + (255,), width=10)
    hits = [.15, .55, .95, 1.3]
    for t in hits:
        u = q - t
        if 0 < u < .15: x = 300 + (t * 900) % 500; d.line([(x, 300), (x - 40, 450), (x + 30, 480), (x - 20, 640)], fill=RED + (int(255 * (1 - u / .15)),), width=8)
    ground(d); fig2(d, 540, GY, 1.05, la=-120, ra=-60, lean=.1 * math.sin(q * 5)); gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((360, GY - 330, 720, GY + 20), fill=MINT + (50,)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(35)))
def la8(im, d, q, T, i):                                   # cut the nicotine dead: snip
    ts = wl(i, 0) + .25; u = q - ts; cy = 780; c = WH + (255,)
    if u < 0: d.line([(x, cy + 20 * math.sin(x * .02 + q * 3)) for x in range(0, W + 1, 20)], fill=RED + (255,), width=14)
    else:
        for sg in (-1, 1):
            pts = [(x, cy + 20 * math.sin(x * .02 + q * 3) + (900 * u * u) * (abs(x - 540) / 540) ** .3) for x in (range(0, 541, 20) if sg < 0 else range(540, W + 1, 20))]
            pts = [(x + sg * 80 * u, y) for x, y in pts]; d.line(pts, fill=RED + (int(255 * max(.2, 1 - u)),), width=14)
        burst(d, 540, cy, u, 26, 481, 600, .5, ORG, 600)
    op = .45 if u < 0 else .45 * (1 - eo(u / .08)); px, py = 540, cy
    for sg in (-1, 1):
        a = math.pi / 2 + sg * op; d.line((px, py, px + 300 * math.cos(a), py - 300 * math.sin(a)), fill=c, width=16)
        hx, hy = px - 110 * math.cos(a), py + 110 * math.sin(a); ring(d, hx - sg * 30, hy + 50, 55, WH, 1., 12)
    d.ellipse((px - 14, py - 14, px + 14, py + 14), fill=(0, 0, 0, 255), outline=c, width=5)
def la9(im, d, q, T, i):                                   # throw the inhaler out: miles out the window
    c = WH + (230,); d.rectangle((60, 380, 520, GY), outline=c, width=7); d.rectangle((300, 560, 500, 820), outline=c, width=7, fill=(0, 0, 0, 255))
    d.line((520, 900, W, 900), fill=(255, 255, 255, 90), width=3); f = fig2(d, 360, 820 + 200, .85, ra=(150 - 110 * eo((q - .2) / .15)))
    d.rectangle((60, 820, 520, GY), fill=(0, 0, 0, 255), outline=c, width=7)
    u = (q - .3) / (T * .6)
    if u < 0: rdev(d, f['hands'][1][0], f['hands'][1][1] - 10, 0, .9, MINT)
    elif u < 1:
        x = 470 + 560 * u; y = 700 - 420 * math.sin(math.pi * u * .8) + 200 * u; s = .9 * (1 - .8 * u); rdev(d, x, y, u * 20, s, MINT)
        for k in range(1, 6): uu = max(0, u - k * .03); xx = 470 + 560 * uu; yy = 700 - 420 * math.sin(math.pi * uu * .8) + 200 * uu; d.ellipse((xx - 5, yy - 5, xx + 5, yy + 5), fill=MINT + (int(150 * (1 - k / 6)),))
    else: uu = q - .3 - T * .6; [d.line((1030, 900 - 60, 1030 + 40 * math.cos(a), 900 - 60 + 40 * math.sin(a)), fill=WH + (int(255 * max(0, 1 - uu / .3)),), width=4) for a in np.linspace(0, 6.28, 8)]
def la10(im, d, q, T, i):                                  # keep your word: the seal stamps down
    ground(d); c = WH + (240,); cx, cy = 540, 720; d.rounded_rectangle((cx - 300, cy - 300, cx + 300, cy + 300), 20, outline=c, width=8, fill=(0, 0, 0, 255))
    sput(im, cached('mw', lambda: text_sprite('MY WORD', 80, FB, WH)), cx, cy - 190, 1., 1.)
    for k in range(4): d.line((cx - 220, cy - 80 + k * 60, cx + 220, cy - 80 + k * 60), fill=(255, 255, 255, 110), width=4)
    ts = .35; u = q - ts; s = 1 + 2.5 * (1 - eo(q / ts)) if u < 0 else 1.; sx, sy = cx + 160, cy + 200
    d.ellipse((sx - 80 * s, sy - 80 * s, sx + 80 * s, sy + 80 * s), fill=GRN + (230,)); ring(d, sx, sy, 56 * s, WH, .9, 5); d.line([(sx - 28 * s, sy), (sx - 6 * s, sy + 24 * s), (sx + 32 * s, sy - 22 * s)], fill=WH + (255,), width=max(3, int(9 * s)))
    if u > 0: ring(d, sx, sy, 80 + u * 700, GRN, 1 - u / .35, 8); burst(d, sx, sy, u, 24, 501, 600, .6, GRN)
SC = [la0, la1, la2, la3, la4, la5, la6, la7, la8, la9, la10]
