def car2(d, x, y, s, q, spin=1., col=WH, drv=True, a=255):
    c = col + (a,); P = [(-210, -40), (-215, -92), (-150, -102), (-92, -162), (78, -162), (140, -102), (208, -92), (216, -40)]
    d.polygon([(x + px * s, y + py * s) for px, py in P], fill=(0, 0, 0, 255), outline=c, width=max(2, int(6 * s)))
    d.polygon([(x + px * s, y + py * s) for px, py in ((-80, -150), (-10, -150), (-10, -104), (-130, -104))], outline=col + (int(a * .7),), width=max(2, int(4 * s)))
    d.polygon([(x + px * s, y + py * s) for px, py in ((6, -150), (70, -150), (120, -104), (6, -104))], outline=col + (int(a * .7),), width=max(2, int(4 * s)))
    if drv: r = 18 * s; hx, hy = x + 40 * s, y - 126 * s; d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=c)
    for wx in (-130, 130):
        cx, cy, r = x + wx * s, y - 40 * s, 38 * s; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(0, 0, 0, 255), outline=c, width=max(2, int(6 * s)))
        for k in range(3): an = q * spin * 20 + k * 2.09; d.line((cx, cy, cx + r * .8 * math.cos(an), cy + r * .8 * math.sin(an)), fill=c, width=max(2, int(4 * s)))
    d.ellipse((x + 196 * s, y - 84 * s, x + 214 * s, y - 70 * s), fill=ORG + (a,)); d.rectangle((x - 214 * s, y - 86 * s, x - 204 * s, y - 70 * s), fill=RED + (a,))
def road(d, q, sp, y0=GY, a=1.):
    d.line((0, y0, W, y0), fill=(255, 255, 255, int(150 * a)), width=3)
    off = (q * sp) % 220
    for x in range(-220, W + 220, 220): d.line((x - off, y0 + 60, x - off + 110, y0 + 60), fill=(255, 255, 255, int(170 * a)), width=8)
def wheel(d, cx, cy, r, rot, a=255):
    c = WH + (a,); d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=c, width=22); d.ellipse((cx - 60, cy - 60, cx + 60, cy + 60), outline=c, width=8)
    for k in (0, 1, 2):
        an = rot + math.radians(90 + 120 * k); d.line((cx + 60 * math.cos(an), cy + 60 * math.sin(an), cx + (r - 10) * math.cos(an), cy + (r - 10) * math.sin(an)), fill=c, width=16)
def pov(d, q, sp):
    vx, vy = 540, 640; d.line((0, 640, W, 640), fill=(255, 255, 255, 50), width=2)
    for sx in (-1, 1): d.line((vx, vy, vx + sx * 900, 1300), fill=(255, 255, 255, 140), width=4)
    for k in range(6):
        u = ((q * sp + k / 6) % 1) ** 2; y = vy + (1300 - vy) * u; h = 10 + 120 * u; d.line((vx, y, vx, y + h), fill=(255, 255, 255, int(220 * min(1, u * 3))), width=int(3 + 16 * u))
    d.rounded_rectangle((-20, 360, W + 20, 1500), 80, outline=(255, 255, 255, 140), width=10)
def dr0(im, d, q, T, i):                                   # seventy down the motorway
    road(d, q, 2600)
    for k in range(4):
        x = W + 200 - ((q * 2600 + k * 420) % 1700); d.line((x, GY, x, GY - 620), fill=(255, 255, 255, 120), width=6); d.line((x, GY - 620, x - 90, GY - 620), fill=(255, 255, 255, 120), width=6)
        gl = 90; d.ellipse((x - 90 - gl / 3, GY - 610, x - 90 + gl / 3, GY - 590), fill=ORG + (200,))
    bob = math.sin(q * 30) * 3; car2(d, 520, GY - 10 + bob, 1.45, q, 2.5)
    for k in range(9): y = GY - 380 + k * 38; L = 120 + 80 * math.sin(k * 1.7 + q * 3); d.line((60, y, 60 + L, y), fill=(255, 255, 255, 70), width=3)
    cx, cy = 880, 430; ring(d, cx, cy, 120, WH, .8, 6); ang = math.radians(200 - 140 * eo(q / .6) + math.sin(q * 40) * 2)
    d.line((cx, cy, cx + 95 * math.cos(ang), cy - 95 * math.sin(ang)), fill=RED + (255,), width=8); sput(im, cached('d70', lambda: text_sprite('70', 60, FB, WH)), cx, cy + 60, 1., 1.)
def dr1(im, d, q, T, i):                                   # one hand on the wheel (driver's view)
    pov(d, q, 1.6); rot = math.sin(q * 2.3) * .12; wheel(d, 540, 1010, 280, rot)
    ang = rot - math.pi / 2; hx, hy = 540 + 280 * math.cos(ang), 1010 + 280 * math.sin(ang); d.line((hx, hy, 700, 1600), fill=WH + (255,), width=26); d.ellipse((hx - 34, hy - 34, hx + 34, hy + 34), fill=WH + (255,))
    rng = random.Random(61)
    for k in range(5): x = 540 + rng.uniform(-400, 400) * (1 + (q * 2 + k * .2) % 1); y = 640 + 300 * ((q * 2 + k * .2) % 1); d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=ORG + (200,))
def dr2(im, d, q, T, i):                                   # digging under the seat like a crackhead
    c = WH + (230,); fl = GY
    d.line((120, fl, 1000, fl), fill=c, width=6); d.polygon([(300, fl - 220), (640, fl - 220), (640, fl - 260), (300, fl - 250)], outline=c, width=6, fill=(0, 0, 0, 255))
    d.line((300, fl - 220, 330, fl), fill=c, width=6); d.line((620, fl - 220, 600, fl), fill=c, width=6); d.line((640, fl - 250, 700, fl - 660), fill=c, width=10)
    em = wl(i, 9); sh = 1 + (2.5 if q > em else 0); s = 1.2; hip = (560, fl - 270); neck = (390, fl - 360 + math.sin(q * 25) * 6 * sh)
    d.line([hip, neck], fill=WH + (255,), width=10); d.ellipse((neck[0] - 70, neck[1] - 30, neck[0] - 8, neck[1] + 32), fill=WH + (255,))
    d.line([hip, (680, fl - 270), (690, fl - 40)], fill=WH + (255,), width=10, joint='curve')
    for k in range(2):
        a = math.radians(-100 + 30 * math.sin(q * 22 * sh + k * 2)); d.line((neck[0] + 10, neck[1] + 10, neck[0] + 10 + 230 * math.cos(a), neck[1] + 10 - 230 * math.sin(a)), fill=WH + (255,), width=10)
    for k in range(4):
        u = (q * 1.5 + k / 4) % 1; sput(im, cached(('qd', k), lambda: text_sprite('?', 70, FB, ORG)), 250 + k * 70, fl - 400 - u * 200, 1., 1 - u)
def dr3(im, d, q, T, i):                                   # slipped between the cushions
    c = WH + (230,)
    d.rounded_rectangle((60, 520, 520, 1180), 60, outline=c, width=8, fill=(255, 255, 255, 10)); d.rounded_rectangle((560, 520, 1020, 1180), 60, outline=c, width=8, fill=(255, 255, 255, 10))
    for x in (190, 390, 690, 890): d.ellipse((x - 8, 700 - 8, x + 8, 700 + 8), fill=(255, 255, 255, 120)); d.ellipse((x - 8, 960 - 8, x + 8, 960 + 8), fill=(255, 255, 255, 120))
    u = eo(q / (T * .7)); y = 380 + 520 * u; wob = math.sin(q * 20) * 8 * (1 - u); rdev(d, 540 + wob, y, wob * .02, 2.0, PINK, 255)
    d.rectangle((524, 560, 556, 1180), fill=(0, 0, 0, 255)); d.line((520, 540, 520, 1180), fill=c, width=8); d.line((560, 540, 560, 1180), fill=c, width=8)
    for k in range(3):
        fx = 480 + k * 40 + math.sin(q * 15 + k) * 10; d.line((fx, 300, fx + 10, 470 + 20 * math.sin(q * 12 + k)), fill=WH + (255,), width=16)
def dr4(im, d, q, T, i):                                   # risk a pile-up (top-down motorway)
    for x in (180, 900): d.line((x, 300, x, GY), fill=(255, 255, 255, 160), width=6)
    off = (q * 1400) % 160
    for x in (420, 660):
        for y in range(300 - 160, GY, 160): d.line((x, y + off, x, y + off + 70), fill=(255, 255, 255, 140), width=6)
    sw = math.sin(q * 6) * 160 * eo(q / .4); cars = [(300 + sw, 760, True), (540, 520, False), (780, 960, False), (540, 1080, False), (300, 1100, False)]
    for k, (x, y, me) in enumerate(cars):
        br = not me and q > .3; d.rounded_rectangle((x - 60, y - 100, x + 60, y + 100), 26, outline=(PINK if me else WH) + (255,), width=6, fill=(0, 0, 0, 255))
        d.rounded_rectangle((x - 40, y - 60, x + 40, y - 10), 10, outline=(255, 255, 255, 120), width=3)
        if br and int(q * 8) % 2 == 0:
            for sx in (-40, 40): d.ellipse((x + sx - 14, y + 90 - 8, x + sx + 14, y + 90 + 8), fill=RED + (255,)); d.line((x + sx, y + 100, x + sx, y + 220), fill=RED + (120,), width=10)
    p = eo((q - .5) / .2); cx, cy = 540, 420
    if p > 0: d.polygon([(cx, cy - 120 * p), (cx + 130 * p, cy + 100 * p), (cx - 130 * p, cy + 100 * p)], outline=RED + (255,), fill=(0, 0, 0, 255), width=12); sput(im, cached('exc', lambda: text_sprite('!', 120, FB, RED)), cx, cy + 25 * p, p, 1.)
def hexmol(d, cx, cy, r, ang, col, a):
    pts = [(cx + r * math.cos(ang + k * math.pi / 3), cy + r * math.sin(ang + k * math.pi / 3)) for k in range(6)]; d.polygon(pts, outline=col + (a,), width=5)
    return pts
def dr5(im, d, q, T, i):                                   # three seconds of warm chemical air
    ground(d); f = fig2(d, 260, GY, 1.1, ra=58); hx, hy = f['hands'][1]; device(d, hx + 6, hy - 10, 1., PINK)
    rng = random.Random(71)
    for k in range(7):
        u = (q * .45 + k / 7) % 1; x = 420 + rng.uniform(0, 520) + math.sin(u * 6 + k) * 30; y = GY - 300 - u * 700; a = int(230 * math.sin(math.pi * u))
        p = hexmol(d, x, y, 40, q * 1.5 + k, ORG, a); x2, y2 = p[0][0] + 40, p[0][1]; d.line((p[0][0], p[0][1], x2 + 20, y2 - 20), fill=ORG + (a,), width=4); ring(d, x2 + 30, y2 - 30, 12, ORG, a / 255, 4)
    cx, cy = 820, 1040; ring(d, cx, cy, 110, WH, .9, 7); d.rectangle((cx - 15, cy - 140, cx + 15, cy - 115), fill=WH + (230,))
    pr = min(1, q / 3); d.pieslice((cx - 92, cy - 92, cx + 92, cy + 92), -90, -90 + 360 * pr, fill=RED + (140,)); sput(im, text_sprite(f'{min(3, int(q) + 1)}s', 64, FB, WH), cx, cy, 1., 1.)
def dr6(im, d, q, T, i):                                   # priorities: the scales tip the wrong way
    c = WH + (235,); cx, top = 540, 500; tilt = math.radians(-22 * eo((q - .3) / .5) + math.sin(q * 6) * 2 * eo((q - .8) / .3))
    d.line((cx, GY, cx, top), fill=c, width=12); d.polygon([(cx - 120, GY), (cx + 120, GY), (cx, GY - 60)], outline=c, width=6)
    L = 360; lx, ly = cx - L * math.cos(tilt), top + L * math.sin(tilt); rx, ry = cx + L * math.cos(tilt), top - L * math.sin(tilt); d.line((lx, ly, rx, ry), fill=c, width=10)
    for (px, py, k) in ((lx, ly, 0), (rx, ry, 1)):
        d.line((px, py, px - 110, py + 240), fill=(255, 255, 255, 140), width=3); d.line((px, py, px + 110, py + 240), fill=(255, 255, 255, 140), width=3); d.arc((px - 130, py + 180, px + 130, py + 300), 0, 180, fill=c, width=7)
        if k == 0:
            car2(d, px, py + 236, .4, 0, 0, drv=False)
            for j in range(3): r = 12; d.ellipse((px - 40 + j * 30 - r, py + 175 - r, px - 40 + j * 30 + r, py + 175 + r), fill=WH + (255,))
        else: rdev(d, px, py + 200, 0, 1.0, PINK)
def dr7(im, d, q, T, i):                                   # keep the inhaler in the cup holder
    c = WH + (230,); d.rounded_rectangle((200, 700, 880, GY + 60), 40, outline=c, width=7, fill=(255, 255, 255, 10))
    for x in (390, 690): d.ellipse((x - 110, 820, x + 110, 940), outline=c, width=7, fill=(0, 0, 0, 255)); d.arc((x - 110, 840, x + 110, 960), 0, 180, fill=(255, 255, 255, 80), width=4)
    tl = .55; u = min(1, q / tl); b = 0 if q < tl else abs(math.sin((q - tl) * 14)) * 50 * math.exp(-(q - tl) * 6)
    y = 200 + (840 - 200) * u * u - b; rdev(d, 690, y, (1 - u) * 1.5, 2.6, MINT)
    d.chord((690 - 110, 820, 690 + 110, 940), 0, 180, fill=(0, 0, 0, 255), outline=c, width=7)
    ring(d, 690, 880, (q - tl) * 600, MINT, 1 - (q - tl) / .35 if q > tl else 0, 6)
    d.rounded_rectangle((260, 1080, 820, 1150), 20, outline=(255, 255, 255, 120), width=4)
def dr8(im, d, q, T, i):                                   # kill the urge: a mint sweep flattens the red signal
    p = eo((q - .1) / (T * .8)); sx = 60 + 960 * p; pts_r, pts_g = [], []
    for x in range(60, 1021, 8):
        y = 800 + (math.sin(x * .045 + q * 9) * 150 + math.sin(x * .13 - q * 13) * 60) * (1 if x > sx else 0)
        (pts_g if x <= sx else pts_r).append((x, y))
    if len(pts_r) > 1: d.line(pts_r, fill=RED + (255,), width=8, joint='curve')
    if len(pts_g) > 1: d.line(pts_g, fill=MINT + (255,), width=8)
    d.line((sx, 520, sx, 1080), fill=MINT + (200,), width=6); rdev(d, sx, 470, 0, 1.6, MINT)
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).rectangle((sx - 40, 520, sx + 40, 1080), fill=MINT + (80,)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(25)))
    ground(d)
def dr9(im, d, q, T, i):                                   # toss it out when the itch dies
    c = WH + (230,); x0, y0, x1, y1 = 140, 480, 360, 1100; d.rounded_rectangle((x0, y0, x1, y1), 30, outline=c, width=7); d.rectangle((210, 450, 290, 480), fill=c)
    td = wl(i, 7); lv = max(0, 1 - q / max(td, .3)); h = (y1 - y0 - 30) * lv; col = RED if lv > .25 else ORG
    if lv > 0: d.rounded_rectangle((x0 + 15, y1 - 15 - h, x1 - 15, y1 - 15), 18, fill=col + (230,))
    sput(im, cached('itch', lambda: text_sprite('ITCH', 48, FB, WH)), 250, 1150, 1., 1.)
    d.line((560, 380, 960, 380), fill=c, width=8); d.polygon([(620, 380), (900, 380), (880, 900), (640, 900)], outline=c, width=6, fill=(255, 255, 255, 18))
    for k in range(5): d.line((650 + k * 55, 420, 660 + k * 50, 880), fill=(255, 255, 255, 40), width=3)
    u = (q - td) / .45; ry = 200 + 520 * min(1, max(0, u)) ** 2
    if u < 1.05: rdev(d, 760, ry, max(0, u) * 4, 1.6, MINT)
    burst(d, 760, 700, (u - 1) * .45, 16, 72, 400, .4, MINT)
    if u > 1: ring(d, 760, 700, (u - 1) * 300, MINT, 1 - (u - 1) / .6, 6)
def dr10(im, d, q, T, i):                                  # drive like a normal human being
    road(d, q, 700); x = W + 300 - ((q * 700) % 1700); d.line((x, GY, x, GY - 620), fill=(255, 255, 255, 120), width=6)
    gx = 540 - 200 * q; d.rectangle((gx - 300, 300, gx + 300, 330), outline=(255, 255, 255, 120), width=4)
    d.rounded_rectangle((gx - 220, 340, gx + 220, 520), 16, outline=(70, 240, 170, 230), width=6); sput(im, cached('ok', lambda: text_sprite('✓', 120, F, (70, 240, 170)) if False else text_sprite('OK', 100, FB, (70, 240, 170))), gx, 430, 1., 1.)
    car2(d, 520, GY - 10, 1.45, q, .7); gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((200, GY - 40, 840, GY + 40), fill=MINT + (70,)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(20)))
SC = [dr0, dr1, dr2, dr3, dr4, dr5, dr6, dr7, dr8, dr9, dr10]
