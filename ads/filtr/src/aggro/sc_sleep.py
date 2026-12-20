NBL = (120, 130, 255)
def bed(d, x0, x1, y):
    c = WH + (225,); d.rounded_rectangle((x0, y, x1, y + 60), 14, outline=c, width=6, fill=(0, 0, 0, 255)); d.line((x0, y - 160, x0, GY), fill=c, width=10); d.line((x1, y + 60, x1, GY), fill=c, width=8)
    d.line((x0, y + 60, x0, GY), fill=c, width=8)
def dclock(im, d, cx, cy, txt, col, a=1.):
    d.rounded_rectangle((cx - 120, cy - 55, cx + 120, cy + 55), 16, outline=WH + (int(220 * a),), width=5, fill=(0, 0, 0, 255)); sput(im, text_sprite(txt, 64, MB, col), cx, cy, 1., a)
def nside(d, x0, y0):
    c = WH + (220,); d.rectangle((x0, y0, x0 + 170, GY), outline=c, width=6, fill=(0, 0, 0, 255)); d.line((x0, y0 + 90, x0 + 170, y0 + 90), fill=c, width=4); d.ellipse((x0 + 75, y0 + 40, x0 + 95, y0 + 60), fill=c)
def window(d, q, x0=640, y0=340):
    c = (255, 255, 255, 140); d.rectangle((x0, y0, x0 + 320, y0 + 360), outline=c, width=6); d.line((x0 + 160, y0, x0 + 160, y0 + 360), fill=c, width=4); d.line((x0, y0 + 180, x0 + 320, y0 + 180), fill=c, width=4)
    mx, my = x0 + 230, y0 + 90; d.ellipse((mx - 45, my - 45, mx + 45, my + 45), fill=(235, 235, 255, 230)); d.ellipse((mx - 25, my - 55, mx + 65, my + 35), fill=(0, 0, 0, 255))
    rng = random.Random(81)
    for k in range(8): x, y = x0 + rng.uniform(20, 300), y0 + rng.uniform(20, 340); r = 2 + 2 * abs(math.sin(q * 3 + k)); d.ellipse((x - r, y - r, x + r, y + r), fill=WH + (200,))
def lying(d, x, y, s=1., arm=0., col=WH, a=255):
    c = col + (a,); w = max(2, int(9 * s)); hd = (x, y - 34 * s); d.ellipse((hd[0] - 30 * s, hd[1] - 30 * s, hd[0] + 30 * s, hd[1] + 30 * s), fill=c)
    d.line((x + 30 * s, y - 20 * s, x + 240 * s, y - 20 * s), fill=c, width=w); d.line((x + 240 * s, y - 20 * s, x + 380 * s, y - 14 * s), fill=c, width=w)
    a2 = math.radians(160 - 70 * arm); d.line((x + 60 * s, y - 24 * s, x + 60 * s + 140 * s * math.cos(a2), y - 24 * s - 140 * s * math.sin(a2) * .6), fill=c, width=w)
    return (x + 60 * s + 140 * s * math.cos(a2), y - 24 * s - 140 * s * math.sin(a2) * .6)
def sl0(im, d, q, T, i):                                   # wake up at 3 AM
    window(d, q); ground(d); bed(d, 300, 960, GY - 220); nside(d, 80, GY - 230); fl = int(q * 3) % 2 == 0
    dclock(im, d, 165, GY - 300, '03:00', RED, 1. if fl else .4); tw = wl(i, 4); u = eo((q - tw) / .15)
    hy = GY - 220; s = 1.05
    if u < 1: lying(d, 360, hy, s, a=255)
    else:
        d.line((360, hy - 20, 600, hy - 20), fill=WH + (255,), width=9); d.line((360, hy - 20, 360, hy - 200), fill=WH + (255,), width=9); d.ellipse((330, hy - 270, 390, hy - 210), fill=WH + (255,))
        for k in range(3): a = math.radians(70 + k * 20); d.line((360 + 60 * math.cos(a), hy - 240 - 60 * math.sin(a), 360 + 110 * math.cos(a), hy - 240 - 110 * math.sin(a)), fill=RED + (230,), width=5)
    d.polygon([(560, hy - 10), (960, hy - 10), (960, hy + 10), (560, hy + 10)], fill=NBL + (60,))
def sl1(im, d, q, T, i):                                   # hit by a transit van
    ground(d); hit = wl(i, 4); vx = 1500 - 940 * min(1, q / max(hit, .2)) ** 2
    c = WH + (240,); d.rounded_rectangle((vx - 260, GY - 330, vx + 120, GY - 50), 14, outline=c, width=7, fill=(0, 0, 0, 255)); d.polygon([(vx - 260, GY - 330), (vx - 340, GY - 200), (vx - 340, GY - 50), (vx - 260, GY - 50)], outline=c, fill=(0, 0, 0, 255), width=7)
    d.polygon([(vx - 262, GY - 310), (vx - 325, GY - 205), (vx - 262, GY - 205)], outline=c, width=4)
    for wx in (vx - 220, vx + 40): ring(d, wx, GY - 45, 40, WH, 1., 8)
    sput(im, cached('van', lambda: text_sprite('MONDAY', 46, FB, WH)), vx - 60, GY - 200, 1., .9)
    u = q - hit
    if u < 0: fig2(d, 300, GY, 1.0, la=-100, ra=-80)
    else:
        x = 300 - 900 * u; y = GY - 600 * u + 1400 * u * u; ang = u * 14
        if y < GY + 300:
            for k in range(5): a = ang + k * 1.25; d.line((x, y - 140, x + 110 * math.cos(a), y - 140 + 110 * math.sin(a)), fill=WH + (255,), width=9)
            d.ellipse((x - 30, y - 170, x + 30, y - 110), fill=WH + (255,))
        pts = [(vx - 350 + (90 if k % 2 else 190) * math.cos(k * math.pi / 8), GY - 230 + (90 if k % 2 else 190) * math.sin(k * math.pi / 8)) for k in range(16)]
        if u < .3: d.polygon(pts, outline=ORG + (int(255 * (1 - u / .3)),), fill=ORG + (int(80 * (1 - u / .3)),), width=7)
def sl2(im, d, q, T, i):                                   # roll over and rip a hit off the bedside table
    ground(d); bed(d, 300, 960, GY - 220); nside(d, 80, GY - 230); dclock(im, d, 170, GY - 300, '03:01', RED, .8)
    rw = eo((q - wl(i, 6)) / .4); hx, hy = lying(d, 360, GY - 220, 1.05, arm=rw)
    tt = wl(i, 6) + .4; dx = 200 if q < tt else hx + (200 - hx) * 0; dy = GY - 250
    if q < tt: rdev(d, 230, GY - 262, 0, 1., PINK)
    else:
        u = eo((q - tt) / .3); px, py = 230 + (hx - 230) * u, GY - 262 + (hy - 20 - GY + 262) * u; rdev(d, px, py, u * .8, 1., PINK)
        gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((px - 120, py - 120, px + 120, py + 120), fill=PINK + (70,)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30)))
        for k in range(6):
            age = q - tt - .25 - k * .12
            if age > 0: r = 14 + age * 60; x = 360 + age * 80 + k * 10; y = GY - 300 - age * 420; d.ellipse((x - r, y - r, x + r, y + r), fill=PINK + (int(max(0, 120 * (1 - age / 1.8))),))
def nerve(d, x0, y0, ang, L, depth, q, seed, tw):
    if depth == 0 or L < 12: return
    x1, y1 = x0 + L * math.cos(ang), y0 + L * math.sin(ang); d.line((x0, y0, x1, y1), fill=(255, 255, 255, 110 + 30 * depth), width=max(2, depth + 1))
    ph = (q * 2.2 - seed * .07) % 1
    if q > tw: px, py = x0 + (x1 - x0) * ph, y0 + (y1 - y0) * ph; d.ellipse((px - 7, py - 7, px + 7, py + 7), fill=RED + (255,))
    for s in (-1, 1): nerve(d, x1, y1, ang + s * (.45 + .1 * depth), L * .68, depth - 1, q, seed * 2 + (s > 0), tw)
def sl3(im, d, q, T, i):                                   # dosing your nervous system, eyes still closed
    cx = 540; hy = 430; d.ellipse((cx - 70, hy - 70, cx + 70, hy + 70), outline=WH + (255,), width=8)
    for sg in (-1, 1): d.arc((cx + sg * 28 - 18, hy - 10, cx + sg * 28 + 18, hy + 14), 0, 180, fill=WH + (255,), width=5)
    d.line((cx, hy + 70, cx, 1060), fill=WH + (255,), width=10)
    for k, (y, ang) in enumerate(((560, .5), (560, math.pi - .5), (760, .9), (760, math.pi - .9), (1060, 1.25), (1060, math.pi - 1.25))): nerve(d, cx, y, ang, 150, 4, q, k + 1, .1)
    ground(d)
def sl4(im, d, q, T, i):                                   # calling it "morning anxiety": the label peels off
    ground(d); cx, cy = 540, 760; d.rounded_rectangle((cx - 120, cy - 360, cx + 120, cy + 320), 60, outline=PINK + (255,), width=10, fill=PINK + (40,))
    ts = .15; u = q - ts; pe = eo((q - T * .62) / .3)
    if u > 0:
        s = 1 + .5 * (1 - eo(u / .12)); lw, lh = 290 * s, 120 * s; rot = -.06 - .5 * pe; dy = 600 * pe ** 2
        lab = Image.new('RGBA', (int(lw) + 20, int(lh) + 20), (0, 0, 0, 0)); ld = ImageDraw.Draw(lab); ld.rounded_rectangle((10, 10, 10 + lw, 10 + lh), 10, fill=(10, 10, 14, 255), outline=(255, 255, 255, 255), width=5)
        t = text_sprite('MORNING ANXIETY', 34, FB, (255, 255, 255)); t = _scaled(t, s * min(1, (lw - 20) / (t.width * s))); lab.alpha_composite(t, (int(10 + lw / 2 - t.width / 2), int(10 + lh / 2 - t.height / 2)))
        if pe > 0: sput(im, cached('nicl', lambda: text_sprite('NICOTINE', 64, FB, RED)), cx, cy, 1., pe)
        lab = lab.rotate(math.degrees(rot), expand=True, resample=Image.BICUBIC); sput(im, lab, cx + 260 * pe, cy + dy, 1., 1 - pe * .7)
        ring(d, cx, cy, u * 900, WH, 1 - u / .25, 6)
def sl5(im, d, q, T, i):                                   # it's not stress from work: the arrow swings
    ground(d); c = WH + (230,); p = eo((q - .2) / .4); bx = 290 - 520 * eo((q - T * .5) / .3)
    d.rounded_rectangle((bx - 150, GY - 330, bx + 150, GY - 120), 18, outline=c, width=7, fill=(0, 0, 0, 255)); d.rounded_rectangle((bx - 55, GY - 380, bx + 55, GY - 330), 14, outline=c, width=6)
    sput(im, cached('work', lambda: text_sprite('WORK', 50, FB, WH)), bx, GY - 225, 1., 1.)
    rdev(d, 820, GY - 230, 0, 2.2, PINK); cx, cy = 540, 470; ang = math.radians(-130 + 90 * p + 6 * math.sin(q * 20) * (1 - p))
    ex, ey = cx + 260 * math.cos(ang) * -1 if False else cx - 260 * math.cos(math.radians(180) - ang) * -1, cy - 260 * math.sin(ang) * -1
    tx, ty = (bx, GY - 420) if p < .5 else (820, GY - 420); ex, ey = cx + (tx - cx) * .55, cy + (ty - cy) * .55
    d.line((cx, cy, ex, ey), fill=RED + (255,), width=14); ah = math.atan2(ey - cy, ex - cx); d.polygon([(ex + 40 * math.cos(ah), ey + 40 * math.sin(ah)), (ex + 30 * math.cos(ah + 2.2), ey + 30 * math.sin(ah + 2.2)), (ex + 30 * math.cos(ah - 2.2), ey + 30 * math.sin(ah - 2.2))], fill=RED + (255,))
    ring(d, cx, cy, 20, RED, 1., 8)
def sl6(im, d, q, T, i):                                   # twelve straight hours of poison
    cx, cy, R = 540, 720, 330; ring(d, cx, cy, R, WH, .9, 8)
    for k in range(12): a = math.radians(k * 30 - 90); d.line((cx + (R - 40) * math.cos(a), cy + (R - 40) * math.sin(a), cx + (R - 12) * math.cos(a), cy + (R - 12) * math.sin(a)), fill=WH + (230,), width=7)
    p = min(1, q / (T * .85)); d.pieslice((cx - R + 20, cy - R + 20, cx + R - 20, cy + R - 20), -90, -90 + 360 * p, fill=RED + (90,))
    a = math.radians(-90 + 360 * p); d.line((cx, cy, cx + (R - 60) * math.cos(a), cy + (R - 60) * math.sin(a)), fill=RED + (255,), width=10); d.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), fill=WH + (255,))
    sput(im, cached('12h', lambda: text_sprite('12', 90, FB, WH)), cx, cy - R + 90, 1., 1.)
    ground(d); kneel(d, 540, GY, .9, .5 + .5 * math.sin(q * 7))
def sl7(im, d, q, T, i):                                   # break the morning cycle
    cx, cy, R = 540, 720, 280; tb = wl(i, 4) - .1; u = q - tb; labels = ['WAKE', 'HIT', 'PANIC']
    for k in range(3):
        a0 = math.radians(k * 120 - 90 + q * 40); a1 = a0 + math.radians(95)
        off = (0, 0) if u < 0 else (math.cos(a0 + .8) * 700 * u, math.sin(a0 + .8) * 700 * u + 1200 * u * u)
        if u < .9:
            al = 1 if u < 0 else 1 - u / .9; d.arc((cx - R + off[0], cy - R + off[1], cx + R + off[0], cy + R + off[1]), math.degrees(a0), math.degrees(a1), fill=RED + (int(255 * al),), width=12)
            ex, ey = cx + off[0] + R * math.cos(a1), cy + off[1] + R * math.sin(a1); d.polygon([(ex + 30 * math.cos(a1 + 1.57), ey + 30 * math.sin(a1 + 1.57)), (ex - 22 * math.cos(a1), ey - 22 * math.sin(a1)), (ex + 22 * math.cos(a1), ey + 22 * math.sin(a1))], fill=RED + (int(255 * al),))
            la = a0 - math.radians(12); sput(im, cached(('cyc', k), lambda k=k: text_sprite(labels[k], 40, FB, WH)), cx + off[0] + (R + 70) * math.cos(la), cy + off[1] + (R + 70) * math.sin(la), 1., al)
    sx = -200 + 740 * eo((q - tb + .35) / .35); rdev(d, sx, cy, -.3 if u < 0 else .5 * u, 2.6, MINT)
    if u > 0: burst(d, cx, cy, u, 30, 91, 900, .6, MINT); ring(d, cx, cy, u * 1200, MINT, 1 - u / .4, 8)
    ground(d)
def sl8(im, d, q, T, i):                                   # let your chest actually clear
    cx = 540; c = WH + (235,); tor = [(cx - 230, 1200), (cx - 260, 700), (cx - 190, 470), (cx + 190, 470), (cx + 260, 700), (cx + 230, 1200)]
    d.line(tor, fill=c, width=8, joint='curve'); d.ellipse((cx - 70, 300, cx + 70, 440), outline=c, width=8)
    p = eo(q / (T * .9)); top = 520 + 640 * p
    hz = Image.new('RGBA', (W, H), (0, 0, 0, 0)); hd_ = ImageDraw.Draw(hz)
    rng = random.Random(95)
    for k in range(40):
        x, y, r = cx + rng.uniform(-200, 200), rng.uniform(520, 1180), rng.uniform(40, 80)
        if y > top: hd_.ellipse((x - r, y - r, x + r, y + r), fill=(150, 140, 135, 70))
    im.alpha_composite(hz.filter(ImageFilter.GaussianBlur(14)))
    if p > 0: gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).rectangle((cx - 200, 520, cx + 200, top), fill=MINT + (45,)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30)))
    d.line((cx - 230, top, cx + 230, top), fill=MINT + (230,), width=5); ground(d)
def sl9(im, d, q, T, i):                                   # drop that too: into the drawer, slam
    ground(d); c = WH + (230,); x0, y0, x1 = 300, GY - 520, 780; d.rectangle((x0, y0, x1, GY), outline=c, width=7, fill=(0, 0, 0, 255))
    to, tl, ts = .05, .4, .62; op = eo((q - to) / .2) * (1 - eo((q - ts) / .08)); dx = 300 * op
    if tl > q > .1:
        u = (q - .1) / (tl - .1); rdev(d, x1 + dx - 120, 300 + (y0 + 60 - 300) * u * u, u * 5, 1.4, MINT)
    d.rectangle((x0 + 20 + dx, y0 + 30, x1 - 20 + dx, y0 + 180), outline=c, width=6, fill=(0, 0, 0, 255)); d.rounded_rectangle((x0 + 230 + dx, y0 + 95, x0 + 330 + dx, y0 + 115), 8, fill=c)
    d.rectangle((x0 + 20, y0 + 220, x1 - 20, y0 + 370), outline=(255, 255, 255, 120), width=4)
    burst(d, x1, y0 + 100, q - ts - .08, 20, 96, 400, .45, (180, 180, 180), 300); ring(d, (x0 + x1) / 2, y0 + 100, (q - ts - .08) * 700, WH, 1 - (q - ts - .08) / .3 if q > ts + .08 else 0, 6)
def sl10(im, d, q, T, i):                                  # sleep like the dead
    window(d, q); ground(d); bed(d, 300, 960, GY - 220); nside(d, 80, GY - 230); dclock(im, d, 165, GY - 300, '07:00', (70, 240, 170), 1.)
    br = math.sin(q * 2.2) * 6; lying(d, 360, GY - 220 + br * .3, 1.05)
    d.polygon([(560, GY - 230 - br), (960, GY - 230), (960, GY - 210), (560, GY - 210)], fill=NBL + (70,))
    for k in range(4):
        u = (q * .5 + k / 4) % 1; sput(im, cached(('zz', k % 2), lambda k=k: text_sprite('Z', 60 if k % 2 else 44, FB, NBL)), 420 + u * 160 + 30 * math.sin(u * 6), GY - 330 - u * 400, .6 + .8 * u, math.sin(math.pi * u))
SC = [sl0, sl1, sl2, sl3, sl4, sl5, sl6, sl7, sl8, sl9, sl10]
