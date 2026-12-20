GLD = (255, 205, 100); GRN = (70, 240, 170); WML = (255, 80, 110)
def confetti(d, q, n=40, seed=7, cols=(GLD, PINK, WH)):
    rng = random.Random(seed)
    for k in range(n):
        x = rng.uniform(0, W) + math.sin(q * 2 + k) * 30; y = (rng.uniform(0, H) + q * rng.uniform(120, 260)) % (GY + 40); a = q * 4 + k; s = 9
        pts = [(x + s * math.cos(a + t), y + s * .5 * math.sin(a + t)) for t in (0, 1.57, 3.14, 4.71)]; d.polygon(pts, fill=cols[k % len(cols)] + (200,))
def we0(im, d, q, T, i):                                   # your best mate's wedding
    c = WH + (230,); cx = 540; d.arc((cx - 300, 420, cx + 300, 1020), 180, 360, fill=c, width=10); d.line((cx - 300, 720, cx - 300, GY), fill=c, width=10); d.line((cx + 300, 720, cx + 300, GY), fill=c, width=10)
    for k in range(22): a = math.pi + k * math.pi / 21; x, y = cx + 300 * math.cos(a), 720 + 300 * math.sin(a); d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(PINK if k % 2 else GLD) + (230,))
    ground(d); fig2(d, 450, GY, 1.0, ra=-20); f = fig2(d, 630, GY, .95, la=-160)
    hx, hy = f['head']; d.polygon([(hx - 10, hy - 30), (hx + 50, hy + 30), (hx + 90, GY - 10), (hx + 20, GY - 10)], fill=(255, 255, 255, 50), outline=(255, 255, 255, 140))
    confetti(d, q)
def we1(im, d, q, T, i):                                   # checking the watch every twenty minutes
    cx, cy, R = 540, 740, 260; c = WH + (240,)
    d.rounded_rectangle((cx - 130, 200, cx + 130, cy - R + 20), 30, outline=c, width=8); d.rounded_rectangle((cx - 130, cy + R - 20, cx + 130, 1300), 30, outline=c, width=8)
    ring(d, cx, cy, R, WH, 1., 12); ring(d, cx, cy, R - 30, WH, .4, 4)
    for k in range(12): a = math.radians(k * 30 - 90); d.line((cx + (R - 70) * math.cos(a), cy + (R - 70) * math.sin(a), cx + (R - 40) * math.cos(a), cy + (R - 40) * math.sin(a)), fill=WH + (230,), width=8 if k % 4 == 0 else 4)
    mn = q * 140; seg = int(mn // 120) % 3; d.pieslice((cx - R + 45, cy - R + 45, cx + R - 45, cy + R - 45), -90 + seg * 120, -90 + seg * 120 + 120, fill=RED + (60,))
    am = math.radians(mn - 90); ah = math.radians(mn / 12 - 90 + 120); d.line((cx, cy, cx + (R - 80) * math.cos(am), cy + (R - 80) * math.sin(am)), fill=RED + (255,), width=10); d.line((cx, cy, cx + (R - 140) * math.cos(ah), cy + (R - 140) * math.sin(ah)), fill=WH + (255,), width=14)
    d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=WH + (255,))
def we2(im, d, q, T, i):                                   # waiting for the speeches to end: the endless scroll
    ground(d); f = fig2(d, 360, GY, 1.15, la=10, ra=30); hx, hy = f['hands'][1]
    L = 200 + q * 900; pts = [(hx + 20, hy)]; x, y = hx + 20, hy
    for k in range(int(L / 20)):
        t = k * 20
        if y < GY - 10: y += 20
        else: x += 20
        pts.append((x, min(y, GY - 10)))
    d.line(pts, fill=(255, 255, 255, 220), width=40); d.line(pts, fill=(0, 0, 0, 255), width=28)
    for k in range(1, len(pts) - 1, 3): px, py = pts[k]; d.line((px - 10, py - 6, px + 10, py - 6), fill=(255, 255, 255, 120), width=3)
    ex, ey = pts[-1]; ring(d, ex, ey - 22, 30 + 4 * math.sin(q * 20), WH, .9, 7)
    for k in range(3):
        u = (q * 1.4 + k / 3) % 1; sput(im, cached('blah', lambda: text_sprite('blah', 44, FB, WH)), hx - 40 + k * 70, hy - 300 - u * 160, 1., math.sin(math.pi * u) * .8)
def we3(im, d, q, T, i):                                   # leg it out to the smoking area
    ground(d); p = eo((q - .1) / (T * .75)); x = 120 + 640 * p
    for k in range(3): tx = 260 + k * 260; d.ellipse((tx - 90, GY - 190, tx + 90, GY - 160), outline=(255, 255, 255, 120), width=4); d.line((tx, GY - 160, tx, GY), fill=(255, 255, 255, 120), width=4)
    hip = (x, GY - 130); c = WH + (255,); nk = (x + 50, GY - 225); d.line([hip, nk], fill=c, width=9); d.ellipse((nk[0] + 10 - 31, nk[1] - 45 - 31, nk[0] + 10 + 31, nk[1] - 45 + 31), fill=c)
    ring(d, x, GY - 60, 70, WH, .7, 6)
    for k in range(4): a = q * 30 + k * 1.57; d.line((x, GY - 60, x + 66 * math.cos(a), GY - 60 + 66 * math.sin(a)), fill=WH + (200,), width=6)
    for k in range(2): a = math.radians(200 + 140 * math.sin(q * 25 + k * 3.14)); d.line((nk[0] - 6, nk[1] + 14, nk[0] - 6 + 80 * math.cos(a), nk[1] + 14 - 80 * math.sin(a)), fill=c, width=9)
    for k in range(5):
        u = (q * 3 + k / 5) % 1; px = x - 80 - u * 200; d.ellipse((px - 20 - u * 30, GY - 30 - u * 30, px + 20 + u * 30, GY + 10), fill=(200, 200, 200, int(100 * (1 - u))))
    dx = 880; d.rectangle((dx, GY - 460, dx + 200, GY), outline=WH + (230,), width=7); d.rounded_rectangle((dx - 130, GY - 600, dx + 190, GY - 510), 12, outline=ORG + (255,), width=5)
    sput(im, cached('smk', lambda: text_sprite('SMOKING AREA', 34, FB, ORG)), dx + 30, GY - 555, 1., 1.)
def flute(d, x, y, s, a=255, fill=.5):
    c = WH + (a,); d.polygon([(x - 34 * s, y - 200 * s), (x + 34 * s, y - 200 * s), (x + 10 * s, y - 60 * s), (x - 10 * s, y - 60 * s)], outline=c, width=max(2, int(5 * s)), fill=GLD + (int(a * .35),))
    d.line((x, y - 60 * s, x, y), fill=c, width=max(2, int(5 * s))); d.line((x - 30 * s, y, x + 30 * s, y), fill=c, width=max(2, int(5 * s)))
def we4(im, d, q, T, i):                                   # can't sit through a toast
    ground(d); up = eo((q - .2) / .3); clk = q > .55
    for k, x in enumerate((140, 330, 540, 750, 940)):
        me = k == 2; sh = math.sin(q * 60) * 10 if me else 0; y = 1000 - 180 * up + (-40 if clk and not me else 0) * eo((q - .55) / .1); xx = x + sh + (0 if me else (540 - x) * .08 * up)
        flute(d, xx, y, 1.3, 255 if not me else 200)
        if me:
            for j in range(3):
                u = (q * 2 + j / 3) % 1; d.ellipse((xx + 60 + j * 10 - 6, y - 260 + u * 200 - 10, xx + 60 + j * 10 + 6, y - 260 + u * 200 + 10), fill=(120, 190, 255, int(220 * (1 - u))))
    if clk:
        u = q - .55
        for x in (235, 645, 845): burst(d, x, 1000 - 180 - 230 * 1.3, u, 10, int(x), 400, .4, GLD)
def we5(im, d, q, T, i):                                   # sweating for a puff of fake watermelon
    cx, cy, R = 600, 700, 300; rot = math.sin(q * 2) * .08
    d.pieslice((cx - R, cy - R, cx + R, cy + R), 0, 180, fill=(70, 200, 110, 230)); d.pieslice((cx - R + 36, cy - R + 36, cx + R - 36, cy + R - 36), 0, 180, fill=WML + (230,))
    d.rectangle((cx - R - 5, cy - 10, cx + R + 5, cy), fill=(0, 0, 0, 255))
    rng = random.Random(171)
    for k in range(14): a = rng.uniform(.25, 2.9); r = rng.uniform(60, R - 80); x, y = cx + r * math.cos(a), cy + r * math.sin(a); d.ellipse((x - 9, y - 14, x + 9, y + 14), fill=(0, 0, 0, 255))
    tx, ty = cx + R - 40, cy + 120; sw = math.sin(q * 5) * .3; ex, ey = tx + 160 * math.sin(sw), ty + 160 * math.cos(sw)
    d.line((tx, ty, ex, ey), fill=WH + (200,), width=3); d.rounded_rectangle((ex - 80, ey, ex + 80, ey + 70), 10, outline=WH + (255,), width=5, fill=(0, 0, 0, 255)); sput(im, cached('fake', lambda: text_sprite('FAKE', 40, FB, RED)), ex, ey + 35, 1., 1.)
    ground(d); f = fig2(d, 200, GY, 1.1, la=-130, ra=-50); hx, hy = f['head']
    for j in range(6):
        u = (q * 1.6 + j / 6) % 1; a = -1.0 - j * .4; d.ellipse((hx + math.cos(a) * 70 * u - 6, hy - 20 + math.sin(a) * 70 * u + 250 * u * u - 10, hx + math.cos(a) * 70 * u + 6, hy - 20 + math.sin(a) * 70 * u + 250 * u * u + 10), fill=(120, 190, 255, int(220 * (1 - u))))
def we6(im, d, q, T, i):                                   # every major memory, interrupted
    c = WH + (220,); d.line([(x, 380 + 70 * (1 - ((x - 540) / 540) ** 2)) for x in range(0, 1081, 30)], fill=(255, 255, 255, 120), width=3)
    icons = ['ring', 'cake', 'cap', 'car']
    for k in range(4):
        x = 150 + k * 260; y = 380 + 70 * (1 - ((x - 540) / 540) ** 2) + 20; sw = math.sin(q * 2 + k) * .05; px0, py0 = x - 105, y + 10
        d.rectangle((px0, py0, px0 + 210, py0 + 250), fill=(0, 0, 0, 255), outline=c, width=6); d.rectangle((px0 + 18, py0 + 18, px0 + 192, py0 + 190), outline=(255, 255, 255, 120), width=3)
        ix, iy = px0 + 105, py0 + 104
        if icons[k] == 'ring': ring(d, ix, iy + 10, 40, GLD, 1., 8); d.polygon([(ix - 18, iy - 30), (ix + 18, iy - 30), (ix, iy - 55)], outline=WH + (255,), width=4)
        elif icons[k] == 'cake': [d.rectangle((ix - 60 + j * 15, iy + 40 - j * 35, ix + 60 - j * 15, iy + 40 - j * 35 + 35), outline=WH + (255,), width=4) for j in range(3)]
        elif icons[k] == 'cap': d.polygon([(ix - 70, iy - 10), (ix, iy - 45), (ix + 70, iy - 10), (ix, iy + 25)], outline=WH + (255,), width=5); d.line((ix + 50, iy - 2, ix + 50, iy + 50), fill=GLD + (255,), width=4)
        else: [ring(d, ix + dx, iy + 10, 35, WH, 1., 5) for dx in (-40, 40)]
        tk = .3 + k * .35; u = q - tk
        if u > 0: s = 1 + .6 * (1 - eo(u / .12)); rdev(d, px0 + 170, py0 + 60, .4, 1.0 * s, PINK); ring(d, px0 + 105, py0 + 125, 130 * eo(u / .2), RED, .9, 6) if u < .5 else None
def we7(im, d, q, T, i):                                   # a timer ticking down in the back of your skull
    c = WH + (240,); hx, hy = 520, 700
    pts = [(hx + 230 * math.cos(t), hy + 270 * math.sin(t)) for t in np.linspace(-math.pi * .95, math.pi * .4, 50)]
    pts += [(hx + 230 * math.cos(math.pi * .4) - 20, hy + 330), (hx + 60, hy + 470)]; d.line(pts, fill=c, width=10, joint='curve')
    d.line([(hx - 220, hy - 60), (hx - 300, hy + 60), (hx - 230, hy + 90), (hx - 240, hy + 180), (hx - 160, hy + 230)], fill=c, width=10, joint='curve')
    d.ellipse((hx - 150, hy - 40, hx - 120, hy - 10), fill=c)
    tx, ty = hx + 110, hy - 20; secs = max(0, 59 - int(q * 6)); bl = (q % 1) < .5
    d.rounded_rectangle((tx - 110, ty - 60, tx + 110, ty + 60), 14, outline=RED + (255,), width=6, fill=(0, 0, 0, 255)); sput(im, text_sprite(f'00:{secs:02d}', 58, MB, RED), tx, ty, 1., 1. if bl else .55)
    for k in range(2): d.line((tx - 80 + k * 160, ty + 60, tx - 60 + k * 120, ty + 140), fill=(255, 255, 255, 120), width=4)
    u = q % 1; ring(d, tx, ty, 80 + u * 260, RED, .5 * (1 - u), 5)
def we8(im, d, q, T, i):                                   # kill the reflex: the knee stops kicking
    ground(d); c = WH + (255,); sx, sy = 300, GY - 300; d.line((sx - 40, sy + 30, sx + 140, sy + 30), fill=WH + (200,), width=10); d.line((sx - 20, sy + 30, sx - 20, GY), fill=WH + (200,), width=8); d.line((sx + 120, sy + 30, sx + 120, GY), fill=WH + (200,), width=8)
    hip = (sx + 60, sy - 14); knee = (sx + 240, sy - 14); taps = [.25, T * .62]; kick = 0
    if taps[0] < q < taps[0] + .45: kick = math.sin(math.pi * (q - taps[0]) / .45)
    ang = math.radians(-90 + 70 * kick); ft = (knee[0] + 190 * math.cos(ang), knee[1] - 190 * math.sin(ang))
    d.line([hip, knee], fill=c, width=10); d.line([knee, ft], fill=c, width=10); d.line([hip, (hip[0] - 20, hip[1] - 220)], fill=c, width=10); d.ellipse((hip[0] - 50, hip[1] - 290, hip[0] + 10, hip[1] - 230), fill=c)
    for k, t in enumerate(taps):
        u = q - t + .2; a = math.radians(40 - 50 * math.sin(math.pi * min(1, max(0, u) / .3)))
        if -0.1 < u < .5: hx, hy = knee[0] + 60 + 200 * math.cos(a), knee[1] + 40 - 200 * math.sin(a); d.line((knee[0] + 60, knee[1] + 40, hx, hy), fill=WH + (200,), width=8); d.polygon([(knee[0] + 30, knee[1] + 20), (knee[0] + 90, knee[1] + 10), (knee[0] + 80, knee[1] + 60)], fill=WH + (230,))
    if kick > .3: [d.line((ft[0] + 30, ft[1] - 30 + j * 30, ft[0] + 90, ft[1] - 50 + j * 30), fill=RED + (200,), width=5) for j in range(3)]
    if q > T * .4: rdev(d, 820, 600, 0, 1.8, MINT); ring(d, 820, 600, 150, MINT, .5 + .3 * math.sin(q * 6), 5)
    if q > taps[1] + .3: u = q - taps[1] - .3; d.line([(820, GY - 420), (820 + 30 * eo(u / .1), GY - 390 * 1), (870, GY - 470)], fill=GRN + (255,), width=12) if u > .05 else None
def we9(im, d, q, T, i):                                   # the addiction starves out: the hourglass empties
    cx, cy = 540, 760; c = WH + (240,); d.line((cx - 230, cy - 400, cx + 230, cy - 400), fill=c, width=12); d.line((cx - 230, cy + 400, cx + 230, cy + 400), fill=c, width=12)
    for sg in (-1, 1): d.line([(cx + sg * 190, cy - 400), (cx + sg * 170, cy - 200), (cx + sg * 20, cy - 20), (cx + sg * 20, cy + 20), (cx + sg * 170, cy + 200), (cx + sg * 190, cy + 400)], fill=c, width=8, joint='curve')
    p = min(1, q / (T * .85)); top = (1 - p); hh = 360 * top
    if top > 0.02: w = 150 * top + 20; d.polygon([(cx - w, cy - 40 - hh * .9), (cx + w, cy - 40 - hh * .9), (cx + 20, cy - 30), (cx - 20, cy - 30)], fill=RED + (200,))
    if p < 1: d.line((cx, cy - 30, cx, cy + 390), fill=RED + (200,), width=6)
    bh = 330 * p; d.polygon([(cx - 175, cy + 390), (cx + 175, cy + 390), (cx + 40, cy + 390 - bh), (cx - 40, cy + 390 - bh)], fill=(RED if p < 1 else GRN) + (170,))
    if p >= 1: burst(d, cx, cy, q - T * .85, 20, 191, 500, .5, GRN)
def tiles(d, q, on=True):
    for r in range(3):
        for k in range(-4, 5):
            y0, y1 = GY + r * 34, GY + (r + 1) * 34; s0, s1 = 1 + r * .25, 1 + (r + 1) * .25
            pts = [(540 + k * 110 * s0, y0), (540 + (k + 1) * 110 * s0, y0), (540 + (k + 1) * 110 * s1, y1), (540 + k * 110 * s1, y1)]
            lit = on and (int(q * 5) + r * 3 + k * 7) % 4 == 0; col = [PINK, GLD, (80, 160, 255), GRN][(r + k) % 4]
            d.polygon(pts, fill=col + (75 if lit else 12,), outline=(255, 255, 255, 40))
def we10(im, d, q, T, i):                                  # leave it behind on the table
    tiles(d, q); c = WH + (230,); tx = 260; d.ellipse((tx - 200, GY - 260, tx + 200, GY - 200), outline=c, width=6, fill=(0, 0, 0, 255)); d.line((tx, GY - 200, tx, GY), fill=c, width=8)
    d.polygon([(tx + 40, GY - 260), (tx + 140, GY - 260), (tx + 120, GY - 320), (tx + 60, GY - 320)], outline=GLD + (255,), width=4)
    tp = .3; f = fig2(d, 330 + 520 * eo((q - tp - .1) / (T * .7)) if q > tp else 330, GY, 1.05, ra=-20 if q < tp else -70 + 30 * math.sin(q * 10), la=-110 + 30 * math.sin(q * 10))
    if q < tp: rdev(d, f['hands'][1][0], f['hands'][1][1] - 10, 0, 1.0, MINT)
    else: rdev(d, tx - 80, GY - 270, math.pi / 2, 1.0, MINT); ring(d, tx - 80, GY - 270, (q - tp) * 400, MINT, 1 - (q - tp) / .4, 5)
def we11(im, d, q, T, i):                                  # stop excusing yourself from your own life
    tiles(d, q); bx, by = 540, 330; d.line((bx, 0, bx, by - 70), fill=(255, 255, 255, 150), width=3); ring(d, bx, by, 70, WH, 1., 6)
    for k in range(-2, 3): d.line((bx + k * 26, by - 64 + abs(k) * 6, bx + k * 26, by + 64 - abs(k) * 6), fill=(255, 255, 255, 120), width=2); d.line((bx - 64 + abs(k) * 6, by + k * 26, bx + 64 - abs(k) * 6, by + k * 26), fill=(255, 255, 255, 120), width=2)
    for k in range(8):
        a = q * 1.5 + k * math.pi / 4; L = 900; col = [PINK, GLD, (80, 160, 255), GRN][k % 4]
        d.polygon([(bx, by), (bx + L * math.cos(a - .04), by + L * math.sin(a - .04)), (bx + L * math.cos(a + .04), by + L * math.sin(a + .04))], fill=col + (30,))
    for k, x in enumerate((200, 380, 700, 880)):
        b = abs(math.sin(q * 7 + k)); fig2(d, x, GY - 20 * b, .9, la=120 + 40 * b, ra=60 - 40 * b, lean=.2 * math.sin(q * 7 + k))
    b = abs(math.sin(q * 8)); fig2(d, 540, GY - 50 * b, 1.2, la=150 - 40 * b, ra=30 + 40 * b, crouch=.2 * (1 - b)); confetti(d, q, 30, 9)
SC = [we0, we1, we2, we3, we4, we5, we6, we7, we8, we9, we10, we11]
