BLU = (70, 150, 255)
def bench(d, x0, x1, ty):
    c = WH + (220,); d.rounded_rectangle((x0, ty, x1, ty + 22), 6, outline=c, width=5, fill=(0, 0, 0, 255))
    for x in (x0 + 50, x1 - 50): d.line((x - 30, GY, x + 30, ty + 22), fill=c, width=6); d.line((x + 30, GY, x - 30, ty + 22), fill=c, width=6)
def lights(d, q, y=330, sag=80):
    pts = [(x, y + sag * (1 - ((x - 540) / 540) ** 2)) for x in range(0, 1081, 30)]; d.line(pts, fill=(255, 255, 255, 90), width=2)
    for k, x in enumerate(range(45, 1080, 90)):
        yy = y + sag * (1 - ((x - 540) / 540) ** 2) + 14; fl = .7 + .3 * math.sin(q * 7 + k * 1.3); d.ellipse((x - 10, yy - 10, x + 10, yy + 10), fill=ORG + (int(230 * fl),))
def heart(d, cx, cy, s, col, a=255, fill=True):
    pts = [(cx + s * 16 * math.sin(t) ** 3, cy - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in np.linspace(0, 2 * math.pi, 60)]
    d.polygon(pts, fill=col + (int(a * .3),) if fill else None, outline=col + (int(a),), width=6)
def dt0(im, d, q, T, i):                                   # blue raspberry fog rolling across a pub beer garden
    lights(d, q); ground(d); bench(d, 200, 900, GY - 250)
    for k, x in enumerate((330, 560, 780)):
        p = eo((q - .5 - k * .25) / .3); fig2(d, x, GY - 40, .9, la=-110 + 200 * p * (k > 0), ra=-70 + 150 * p * (k > 0) + 25 * math.sin(q * 20) * p, crouch=.9)
    hx = 330 + 35; hy = GY - 40 - 260 * .9
    for k in range(14):
        age = q - k * .1
        if age <= 0: continue
        x = hx + 60 + age * 480; y = hy - 20 + math.sin(age * 3 + k) * 30 - age * 40; r = 25 + age * 110
        d.ellipse((x - r, y - r * .7, x + r, y + r * .7), fill=BLU + (int(max(0, 95 * (1 - age / 2.6))),))
def dt1(im, d, q, T, i):                                   # nobody takes you seriously: laughter pops
    ground(d); lights(d, q, 300, 60)
    for k, (x, lean) in enumerate(((620, .25), (780, .2), (930, .3))):
        sh = math.sin(q * 16 + k) * 6 * (q > .2); fig2(d, x, GY, .95, la=-120, ra=-60 + 40 * math.sin(q * 15 + k), lean=lean, hdy=sh)
        for j in range(3):
            tk = .15 + k * .2 + j * .45; u = q - tk
            if 0 <= u < .5: sput(im, cached(('ha', j % 2), lambda j=j: text_sprite('HA' if j % 2 == 0 else 'HA HA', 52, FB, WH)), x + 40 * (j - 1), GY - 330 - u * 160, 1 + .4 * (1 - eo(u / .12)), 1 - u / .5)
    fig2(d, 250, GY, 1.05, la=-100, ra=-80, lean=-.1); blobs(d, 250, GY - 280, .55, BLU, 45 + 15 * math.sin(q * 3), seed=21, n=5)
def dt2(im, d, q, T, i):                                   # kills attraction: heart balloon deflates
    ground(d); p = eo((q - .25) / (T * .7)); s = 7.5 * (1 - .5 * p); cx = 540 + math.sin(q * 9) * 30 * p; cy = 560 + 520 * p ** 3
    for k in range(6):
        age = (q * .8 + k / 6) % 1.5; x = 60 + age * 520; d.ellipse((x - 60 - age * 50, 760 - 40 - age * 40, x + 60 + age * 50, 760 + 40 + age * 40), fill=BLU + (int(70 * (1 - age / 1.5)),))
    heart(d, cx, cy, s, PINK, 255)
    d.line([(cx, cy + 14 * s), (cx + 30 * math.sin(q * 5), cy + 14 * s + 160), (540, min(GY, cy + 14 * s + 360))], fill=(255, 255, 255, 160), width=3, joint='curve')
    if p > .3:
        for k in range(3): r = 13 * s + 30 + k * 26; d.arc((cx - r, cy - r, cx + r, cy + r), 200 + k * 10, 240 + k * 10, fill=(255, 255, 255, 120), width=4)
def dt3(im, d, q, T, i):                                   # pausing a conversation: freeze frame
    tp = wl(i, 4); fr = q > tp; ground(d)
    a = 120 if fr else 255; fig2(d, 340, GY, 1.0, ra=20 + (0 if fr else 25 * math.sin(q * 12)), a=a); fig2(d, 740, GY, 1.2, la=200, a=a)
    if not fr:
        for k, (x, y) in enumerate(((420, 760), (660, 700))):
            if q > k * .3: d.rounded_rectangle((x - 80, y - 45, x + 80, y + 45), 30, outline=WH + (220,), width=5); [d.ellipse((x - 40 + j * 40 - 9, y - 9, x - 40 + j * 40 + 9, y + 9), fill=WH + (int(255 * (.4 + .6 * ((int(q * 6) + j) % 3 == 0))),)) for j in range(3)]
    else:
        u = eo((q - tp) / .12); s = 1.6 - .6 * u; cx, cy = 540, 640
        for dx in (-55, 55): d.rounded_rectangle((cx + dx * s - 30 * s, cy - 110 * s, cx + dx * s + 30 * s, cy + 110 * s), 10, fill=WH + (int(255 * u),))
        for y in range(380, GY, 12): d.line((0, y, W, y), fill=(255, 255, 255, 12), width=2)
def dt4(im, d, q, T, i):                                   # USB stick like a newborn: it turns into a dummy
    ground(d); f = fig2(d, 460, GY, 1.3, ra=118); hd = f['head']; mx, my = hd[0] + 52, hd[1] + 12; m = eo((q - wl(i, 8)) / .25)
    if m < 1:
        a = int(255 * (1 - m)); d.rounded_rectangle((mx, my - 22, mx + 150, my + 22), 8, outline=WH + (a,), width=6, fill=(255, 255, 255, int(a * .15)))
        d.rectangle((mx - 46, my - 15, mx, my + 15), outline=WH + (a,), width=5); [d.rectangle((mx - 36, my - 8 + j * 12, mx - 26, my - 2 + j * 12), fill=WH + (a,)) for j in range(2)]
    if m > 0:
        a = int(255 * m); ring(d, mx + 70, my, 46 * m, BLU, m, 9); d.ellipse((mx + 6, my - 30 * m, mx + 30, my + 30 * m), fill=BLU + (a,)); d.rounded_rectangle((mx - 30, my - 12, mx + 10, my + 12), 10, fill=WH + (a,))
        nk = f['neck']; d.chord((nk[0] - 70, nk[1] - 10, nk[0] + 70, nk[1] + 130), 0, 180, fill=PINK + (int(a * .5),), outline=PINK + (a,), width=5)
        burst(d, mx + 70, my, q - wl(i, 8), 18, 31, 500, .5, BLU)
def dt5(im, d, q, T, i):                                   # not mysterious, not cool: shades drop then shatter
    ground(d); f = fig2(d, 540, GY, 1.4, la=-100, ra=-80); hx, hy = f['head']; tc = wl(i, 5); u = q - tc
    yy = hy - 600 * (1 - eo(q / .35)) + 4
    if u < 0:
        for dx in (-26, 26): d.rounded_rectangle((hx + dx - 24, yy - 12, hx + dx + 24, yy + 18), 8, fill=(20, 20, 30, 255), outline=WH + (255,), width=4)
        d.line((hx - 2, yy - 2, hx + 2, yy - 2), fill=WH + (255,), width=4); d.line((hx - 70, yy - 4, hx + 70, yy - 4), fill=WH + (200,), width=3)
        d.polygon([(hx - 70, hy - 36), (hx + 70, hy - 36), (hx + 50, hy - 50), (hx + 40, hy - 95), (hx - 40, hy - 95), (hx - 50, hy - 50)], fill=(20, 20, 30, 255), outline=WH + (255,), width=4) if q > .5 else None
    else:
        rng = random.Random(41)
        for k in range(16):
            vx, vy = rng.uniform(-500, 500), rng.uniform(-600, -150); x = hx + vx * u; y = yy + vy * u + 2200 * u * u
            if y < GY: sz = rng.uniform(6, 14); d.polygon([(x, y - sz), (x + sz, y + sz * .6), (x - sz * .7, y + sz * .4)], outline=WH + (220,), fill=(255, 255, 255, 60), width=2)
        ring(d, hx, yy, u * 800, WH, 1 - u / .35, 6)
def dt6(im, d, q, T, i):                                   # not relaxed: twitchy in a hammock
    c = WH + (220,); ground(d)
    for x in (170, 910): d.line((x, GY, x, GY - 560), fill=c, width=12)
    sw = math.sin(q * 2.2) * 30; pts = [(x, GY - 520 + 190 * (1 - ((x - 540) / 370) ** 2) + sw * (1 - ((x - 540) / 370) ** 2)) for x in range(170, 911, 20)]
    d.line(pts, fill=c, width=8); d.line([(x, y - 30) for x, y in pts[3:-3]], fill=(255, 255, 255, 80), width=3)
    by = GY - 520 + 190 + sw - 40; jit = math.sin(q * 70) * 5; c2 = WH + (255,)
    d.ellipse((360 - 31, by - 31 + jit, 360 + 31, by + 31 + jit), fill=c2); d.line((390, by + 10 + jit, 680, by + 20), fill=c2, width=9)
    for k in range(2): d.line((680, by + 20, 760 + 20 * math.sin(q * 40 + k * 2), by - 30 + 60 * k), fill=c2, width=9)
    for k in range(3):
        zx = 330 + k * 40; zy = by - 110 - k * 30; d.line([(zx + j * 14, zy + (12 if j % 2 else -12) + math.sin(q * 50 + j) * 3) for j in range(6)], fill=RED + (230,), width=4)
def dt7(im, d, q, T, i):                                   # rattled the second the pockets go light
    ground(d); tl = wl(i, 7); u = q - tl; rat = eo(u / .15) if u > 0 else 0
    for g in range(3 if rat else 1):
        off = (g - 1) * 26 * rat * math.sin(q * 60 + g)
        f = fig2(d, 540 + off, GY, 1.4, la=-120 + 40 * math.sin(q * 14) * (1 - rat), ra=-60 - 40 * math.sin(q * 14) * (1 - rat), a=255 if g == 1 or not rat else 90, hdy=8 * rat * math.sin(q * 50))
    hp = f['hip']
    for sg in (-1, 1): d.polygon([(hp[0] + sg * 40, hp[1] + 10), (hp[0] + sg * 85, hp[1] + 10), (hp[0] + sg * 70, hp[1] + 70)], outline=WH + (200,), fill=(255, 255, 255, 40), width=3)
    fy = hp[1] - 40 - q * 260; fx = hp[0] + 110 + math.sin(q * 4) * 50; rdev(d, fx, fy, math.sin(q * 3) * .6, 1.2, BLU, int(255 * max(0, 1 - q / T)))
    if rat:
        for k in range(8): a = k * math.pi / 4 + q; d.line((540 + 260 * math.cos(a), GY - 260 + 260 * math.sin(a), 540 + 320 * math.cos(a), GY - 260 + 320 * math.sin(a)), fill=RED + (int(200 * rat),), width=5)
def dt8(im, d, q, T, i):                                   # aroma inhaler hero spin
    cx, cy = 540, 760; p = eo(q / .3)
    for k in range(16):
        a = k * math.pi / 8 + q * .6; r0, r1 = 150, 150 + 420 * p * (.6 + .4 * (k % 2)); d.line((cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + r1 * math.cos(a), cy + r1 * math.sin(a)), fill=MINT + (int(70 * p),), width=6)
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((cx - 230, cy - 230, cx + 230, cy + 230), fill=MINT + (int(80 * p),)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(40)))
    sx = abs(math.cos(q * 3.2)) * .8 + .2; s = 3.4 * (.7 + .3 * p)
    d.rounded_rectangle((cx - 12 * s * sx, cy - 52 * s, cx + 12 * s * sx, cy + 52 * s), int(10 * s * sx) + 1, outline=WH + (255,), width=8, fill=MINT + (90,))
    d.rounded_rectangle((cx - 12 * s * sx, cy - 52 * s, cx + 12 * s * sx, cy - 30 * s), int(10 * s * sx) + 1, fill=WH + (230,)); ground(d)
def dt9(im, d, q, T, i):                                   # nicotine flushes out: whirlpool
    cx, cy = 540, 760; c = WH + (200,)
    for k in range(5):
        pts = [(cx + (40 + t * 60) * math.cos(t * 1.1 + q * 5 + k * 1.26), cy + (40 + t * 60) * math.sin(t * 1.1 + q * 5 + k * 1.26) * .55) for t in np.linspace(0, 6, 60)]; d.line(pts, fill=(255, 255, 255, 110), width=4)
    rng = random.Random(51)
    for k in range(60):
        r0 = rng.uniform(150, 440); ph = rng.uniform(0, 2 * math.pi); u = max(0., q - rng.uniform(0, T * .5)); r = r0 * max(0, 1 - u * .9)
        if r < 20: continue
        a = ph + u * (8 + 900 / r); d.ellipse((cx + r * math.cos(a) - 7, cy + r * math.sin(a) * .55 - 7, cx + r * math.cos(a) + 7, cy + r * math.sin(a) * .55 + 7), fill=RED + (230,))
    d.ellipse((cx - 30, cy - 17, cx + 30, cy + 17), fill=(0, 0, 0, 255), outline=WH + (230,), width=4); ground(d)
def dt10(im, d, q, T, i):                                  # bin it too: flick into a swing-top bin
    ground(d); bx, top = 760, GY - 420; c = WH + (235,)
    d.rounded_rectangle((bx - 120, top + 60, bx + 120, GY), 30, outline=c, width=7, fill=(0, 0, 0, 255)); d.chord((bx - 120, top - 20, bx + 120, top + 140), 180, 360, outline=c, width=7, fill=(0, 0, 0, 255))
    tf = wl(i, 0) + .25; tl = tf + .45; sw = math.sin((q - tl) * 18) * 40 * math.exp(-(q - tl) * 4) if q > tl else 0
    d.rounded_rectangle((bx - 60, top + 10 + sw * .2, bx + 60, top + 46 - sw * .2), 8, outline=c, width=5, fill=(0, 0, 0, 255))
    f = fig2(d, 330, GY, 1.1, ra=10 + 50 * eo((q - tf + .1) / .1)); hx, hy = f['hands'][1]
    if q < tf: rdev(d, hx + 8, hy - 8, 0, 1.1, MINT)
    elif q < tl: u = (q - tf) / (tl - tf); rdev(d, hx + (bx - hx) * u, hy + (top + 28 - hy) * u - 220 * math.sin(math.pi * u), u * 9, 1.1, MINT)
    burst(d, bx, top + 28, q - tl, 16, 52, 400, .45, MINT)
def dt11(im, d, q, T, i):                                  # show up like an adult
    lights(d, q, 300, 60); ground(d); bench(d, 600, 1040, GY - 250); fig2(d, 860, GY - 40, .95, la=-100, ra=-80, crouch=.9)
    p = eo(q / (T * .8)); x = 160 + 440 * p; f = fig2(d, x, GY, 1.1, la=-105, ra=-75 + 30 * p, lean=-.05)
    nk = f['neck']; d.polygon([(nk[0], nk[1] + 14), (nk[0] - 12, nk[1] + 40), (nk[0], nk[1] + 110), (nk[0] + 12, nk[1] + 40)], fill=BLU + (255,))
    u = q - T * .75
    if u > 0: heart(d, 860, GY - 400 - u * 60, 3.5 * eo(u / .2), PINK, 255); burst(d, 860, GY - 400, u, 14, 53, 400, .5, PINK)
SC = [dt0, dt1, dt2, dt3, dt4, dt5, dt6, dt7, dt8, dt9, dt10, dt11]
