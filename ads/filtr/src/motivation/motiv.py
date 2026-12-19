"""filttr motivational edit: "It was never about the smoke."
Cinematic black-and-white window with big word-by-word captions, then a colour product reveal and end card.
Frames -> frames/f%04d.jpg, timeline -> motiv.json"""
import sys, os, math, json, random
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
SP = os.path.dirname(HERE)
sys.path.insert(0, f'{SP}/filtr')
import gen6 as V
from gen6 import (W, H, FPS, F, FB, FXB, FM, ease, eio, ebk, DG, DG2, OFF, MINT, GOLD, ORANGE, PURPLE,
                  header2, pill, pen_img, shadow, img, FLOOR, PHT, E, C)

FD = '/usr/share/fonts/opentype/inter/'
CAPF, THINF = FD + 'InterDisplay-Black.otf', FD + 'InterDisplay-Light.otf'
VJ = json.load(open(f'{SP}/vo/voice.json'))
L = {l['id']: l for l in VJ['lines']}
def T(lid): return L[lid]['start']
def WT(lid, j): return L[lid]['words'][j]['s']
WW, WH = 1080, 1350; WY = (H - WH) // 2                 # cinematic window
BW, BH = int(WW * 1.12), int(WH * 1.12)                 # scene canvas with zoom headroom
OUT = f'{HERE}/frames'

# ---------------------------------------------------------------- timeline
REST = WT('l12', 2)
SC = [('rain', 0.), ('clock', T('l3') - .13), ('lamp', T('l4') - .12), ('phone', T('l6') - .16),
      ('bench', T('l7') - .15), ('slam', T('l8') - .22), ('clockw', T('l11') - .18), ('black', T('l12') - .18),
      ('reveal', REST + .34)]
END = L['l18']['end'] + 2.6
N = int(round(END * FPS))
def scene_at(t):
    j = max(n for n, s in enumerate(SC) if s[1] <= t + 1e-6)
    s0 = SC[j][1]; s1 = SC[j + 1][1] if j + 1 < len(SC) else END
    return SC[j][0], t - s0, s1 - s0

# ---------------------------------------------------------------- helpers
def lerp(a, b, u): return a + (b - a) * u
def cam(im, z, fx=.5, fy=.5, dx=0., dy=0.):
    """crop a zoomed window out of a BW x BH scene (z=1 -> full WW x WH view)"""
    cw, ch = WW / z * (BW / WW) / 1.12, WH / z * (BH / WH) / 1.12
    cx = BW * fx + dx; cy = BH * fy + dy
    x0 = min(max(0, cx - cw / 2), BW - cw); y0 = min(max(0, cy - ch / 2), BH - ch)
    return im.resize((WW, WH), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
def drift(t, a=6., s=0.):
    return a * math.sin(t * .9 + s) + a * .5 * math.sin(t * 2.3 + 1.7 + s), a * .7 * math.sin(t * .7 + 2.1 + s)
_C = {}
def cached(key, fn):
    if key not in _C: _C[key] = fn()
    return _C[key]
def grad_v(w, h, top, bot):
    y = np.linspace(0, 1, h)[:, None, None]
    return (np.array(top, np.float32) * (1 - y) + np.array(bot, np.float32) * y) * np.ones((1, w, 1), np.float32)
def rgba(arr): return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')

# ---------------------------------------------------------------- scene: rain on a window, city bokeh behind
def rain_static():
    rnd = random.Random(5)
    base = rgba(grad_v(BW, BH, (6, 8, 13), (16, 18, 25)))
    cg = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); ImageDraw.Draw(cg).ellipse((-300, BH * .36, BW + 300, BH * .8), fill=(70, 60, 50, 80))
    base.alpha_composite(cg.filter(ImageFilter.GaussianBlur(110)))                 # soft city glow
    bok = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); d = ImageDraw.Draw(bok)
    for _ in range(85):
        x = rnd.uniform(-40, BW + 40); y = rnd.gauss(BH * .56, BH * .13); r = rnd.choice([rnd.uniform(14, 40)] * 3 + [rnd.uniform(45, 105)])
        c = rnd.choice([(255, 178, 92), (255, 196, 130), (170, 200, 255), (235, 235, 230), (255, 96, 70)])
        a = rnd.uniform(.14, .5)
        d.ellipse((x - r, y - r, x + r, y + r), fill=c + (int(255 * a),), outline=c + (int(min(255, 380 * a)),), width=3)
    for _ in range(26):                                                              # small bright lights
        x = rnd.uniform(0, BW); y = rnd.gauss(BH * .56, BH * .1); r = rnd.uniform(7, 16)
        d.ellipse((x - r, y - r, x + r, y + r), fill=rnd.choice([(255, 214, 150), (245, 245, 240)]) + (rnd.randint(150, 230),))
    bok = bok.filter(ImageFilter.GaussianBlur(9)); base.alpha_composite(bok)
    glass = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); g = ImageDraw.Draw(glass)
    for _ in range(520):
        x, y = rnd.uniform(0, BW), rnd.uniform(0, BH); r = rnd.choice([rnd.uniform(2, 6)] * 5 + [rnd.uniform(7, 16)])
        ry = r * rnd.uniform(1., 1.35)
        g.ellipse((x - r, y - ry, x + r, y + ry), fill=(0, 0, 0, 70))
        g.ellipse((x - r * .9, y - ry * .2, x + r * .9, y + ry), outline=(220, 220, 225, 60), width=max(1, int(r / 4)))
        g.ellipse((x - r * .45, y - ry * .65, x - r * .05, y - ry * .25), fill=(255, 255, 255, 150))
    glass = glass.filter(ImageFilter.GaussianBlur(.8))
    streaks = [(rnd.uniform(-100, BW + 100), rnd.uniform(0, BH + 300), rnd.uniform(40, 95), rnd.uniform(1500, 2100), rnd.uniform(25, 70)) for _ in range(150)]
    drips = [(rnd.uniform(60, BW - 60), rnd.uniform(-.5, 3.), rnd.uniform(60, 190), rnd.uniform(6, 10)) for _ in range(9)]
    return base, glass, streaks, drips
def rain(t, d):
    base, glass, streaks, drips = cached('rain', rain_static)
    im = base.copy(); lay = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    ang = math.radians(9)
    for x0, y0, ln, sp, a in streaks:
        y = (y0 + sp * t) % (BH + 300) - 150; x = x0 + y * math.tan(ang)
        dl.line((x, y, x + ln * math.sin(ang), y + ln), fill=(200, 205, 215, int(a)), width=2)
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.2)))
    im.alpha_composite(glass)
    dlay = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); dr = ImageDraw.Draw(dlay)
    for x, t0, sp, r in drips:
        k = t - t0
        if k < 0: continue
        y = -20 + sp * k + 20 * math.sin(k * 3); xx = x + 6 * math.sin(k * 2.2 + x)
        if y > BH + 40: continue
        dr.line((xx, max(-10, y - 110), xx, y - r), fill=(200, 205, 215, 12), width=int(r * .9))
        dr.ellipse((xx - r, y - r * 1.25, xx + r, y + r * 1.1), fill=(8, 8, 12, 80), outline=(210, 214, 222, 70), width=2)
        dr.ellipse((xx - r * .5, y - r * .85, xx - r * .1, y - r * .4), fill=(255, 255, 255, 140))
    im.alpha_composite(dlay)
    dx, dy = drift(t, 7)
    return cam(im, 1. + .075 * eio(t / d), .5, .52, dx, dy)

# ---------------------------------------------------------------- scene: wall clock (time-lapse, then real time)
CR = 395
def clock_static():
    wall = grad_v(BW, BH, (34, 34, 36), (14, 14, 16))
    yy, xx = np.mgrid[0:BH, 0:BW]; lx, ly = BW * .22, BH * .05
    wall *= (1.35 - .75 * np.clip(np.hypot(xx - lx, yy - ly) / (BH * 1.1), 0, 1))[..., None]
    im = rgba(wall); cx, cy = BW / 2, BH * .46
    sh = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((cx - CR + 26, cy - CR + 36, cx + CR + 26, cy + CR + 36), fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(28)))
    face = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); fd = ImageDraw.Draw(face)
    fd.ellipse((cx - CR, cy - CR, cx + CR, cy + CR), fill=(30, 30, 33, 255))
    fd.ellipse((cx - CR + 24, cy - CR + 24, cx + CR - 24, cy + CR - 24), fill=(214, 212, 205, 255))
    im.alpha_composite(face)
    fa = np.asarray(im).astype(np.float32); m = np.hypot(xx - cx, yy - cy) < CR - 24
    shade = (1.05 - .35 * np.clip(np.hypot(xx - (cx - CR * .4), yy - (cy - CR * .5)) / (CR * 2.1), 0, 1))
    fa[..., :3][m] *= shade[m][:, None]; im = Image.fromarray(fa.astype(np.uint8), 'RGBA')
    dd = ImageDraw.Draw(im)
    for i in range(60):
        a = math.radians(i * 6); big = i % 5 == 0; r1 = CR - 44; r0 = r1 - (52 if big else 20)
        dd.line((cx + r0 * math.sin(a), cy - r0 * math.cos(a), cx + r1 * math.sin(a), cy - r1 * math.cos(a)), fill=(24, 24, 26, 255), width=13 if big else 4)
    rim = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); rd = ImageDraw.Draw(rim)
    rd.arc((cx - CR + 4, cy - CR + 4, cx + CR - 4, cy + CR - 4), 195, 285, fill=(150, 150, 155, 170), width=10)
    im.alpha_composite(rim.filter(ImageFilter.GaussianBlur(3)))
    gl = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
    gd.polygon([(cx - CR, cy - CR * .2), (cx - CR * .2, cy - CR), (cx + CR * .1, cy - CR), (cx - CR, cy + CR * .1)], fill=(255, 255, 255, 26))
    msk = Image.new('L', (BW, BH), 0); ImageDraw.Draw(msk).ellipse((cx - CR + 24, cy - CR + 24, cx + CR - 24, cy + CR - 24), fill=255)
    gl.putalpha(Image.fromarray((np.asarray(gl.getchannel('A')).astype(np.float32) * (np.asarray(msk) / 255.)).astype(np.uint8)))
    return im, gl.filter(ImageFilter.GaussianBlur(6)), (cx, cy)
def hand(d, cx, cy, ang, ln, w, col, tail=0.):
    a = math.radians(ang); sx, sy = math.sin(a), -math.cos(a)
    d.line((cx - sx * tail, cy - sy * tail, cx + sx * ln, cy + sy * ln), fill=col, width=w)
def clock(t, d, mode):
    base, glass, (cx, cy) = cached('clock', clock_static)
    im = base.copy(); lay = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    if mode == 'lapse':                                  # five minutes fly past
        u = eio(t / d); mins = 5 + 5 * u; secs = (mins * 60) % 60
        blur = 9 if .08 < u < .92 else 1
    else:                                                # real time: the second hand ticks once a second
        mins = 10; blur = 1; secs = int(t) + min(1., ebk((t % 1) / .14))
    hr = 10 + mins / 60
    sh = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    for dd_, col in ((sd, (0, 0, 0, 120)), (dl, None)):
        ox, oy = (10, 14) if col else (0, 0)
        c1 = col or (22, 22, 24, 255); c2 = col or (22, 22, 24, 255)
        hand(dd_, cx + ox, cy + oy, hr * 30, CR * .48, 24, c1, 40)
        hand(dd_, cx + ox, cy + oy, mins * 6, CR * .74, 15, c2, 50)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7))); im.alpha_composite(lay)
    sl = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); sdl = ImageDraw.Draw(sl)
    for b in range(blur):
        aa = secs * 6 - b * 7; al = int(255 / (1 + b * .9)) if blur > 1 else 255
        hand(sdl, cx, cy, aa, CR * .84, 5, (170, 36, 30, al), 70)
    im.alpha_composite(sl)
    ImageDraw.Draw(im).ellipse((cx - 17, cy - 17, cx + 17, cy + 17), fill=(18, 18, 20, 255))
    im.alpha_composite(glass)
    dx, dy = drift(t, 4, 1.)
    return cam(im, 1.02 + .06 * eio(t / d), .5, .47, dx, dy)

# ---------------------------------------------------------------- scene: street lamp in the rain (+ empty bench)
def lamp_static(wide):
    rnd = random.Random(9 if wide else 7)
    arr = grad_v(BW, BH, (5, 6, 10), (12, 13, 18))
    im = rgba(arr); b = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
    x = -60
    while x < BW + 60:                                   # out-of-focus buildings with lit windows
        bw_ = rnd.uniform(140, 300); top = rnd.uniform(BH * .18, BH * .5)
        bd.rectangle((x, top, x + bw_, BH * .8), fill=(15, 16, 21, 255))
        for _ in range(int(bw_ * (BH * .8 - top) / 9000)):
            wx, wy = rnd.uniform(x + 10, x + bw_ - 30), rnd.uniform(top + 15, BH * .76)
            if rnd.random() < .45: bd.rectangle((wx, wy, wx + 18, wy + 26), fill=rnd.choice([(255, 190, 110), (210, 220, 255), (255, 214, 160)]) + (rnd.randint(50, 150),))
        x += bw_ + rnd.uniform(-20, 40)
    im.alpha_composite(b.filter(ImageFilter.GaussianBlur(10)))
    gy = BH * .8
    gnd = grad_v(BW, int(BH - gy), (22, 22, 26), (8, 8, 10)); im.alpha_composite(rgba(gnd), (0, int(gy)))
    lx = BW * (.5 if wide else .3); ly = BH * (.25 if wide else .19)
    lt = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); ld = ImageDraw.Draw(lt)
    ld.polygon([(lx - 30, ly + 20), (lx + 30, ly + 20), (lx + 360, gy + 40), (lx - 360, gy + 40)], fill=(255, 206, 140, 46))   # cone
    ld.ellipse((lx - 330, gy - 30, lx + 330, gy + 150), fill=(255, 200, 130, 60))                                              # pool on the ground
    im.alpha_composite(lt.filter(ImageFilter.GaussianBlur(40)))
    gl = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
    for r, a in ((340, 22), (190, 55), (80, 150), (26, 255)):
        gd.ellipse((lx - r, ly - r * .8, lx + r, ly + r * .8), fill=(255, 214, 160, a))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(46)))
    rf = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); rd = ImageDraw.Draw(rf)                                                     # wet reflection
    rd.ellipse((lx - 46, gy + 10, lx + 46, BH + 120), fill=(255, 205, 140, 70)); im.alpha_composite(rf.filter(ImageFilter.GaussianBlur(26)))
    p = ImageDraw.Draw(im); px = lx - (0 if wide else 110)
    p.rectangle((px - 9, ly + 10, px + 9, gy + 22), fill=(9, 9, 11, 255))                                                      # post
    if not wide: p.line((px, ly + 14, lx, ly + 14), fill=(9, 9, 11, 255), width=12)
    p.polygon([(lx - 38, ly + 4), (lx + 38, ly + 4), (lx + 22, ly - 26), (lx - 22, ly - 26)], fill=(10, 10, 12, 255))       # lamp head
    p.ellipse((lx - 26, ly - 2, lx + 26, ly + 16), fill=(255, 236, 200, 255))
    if wide:                                                                                                                   # empty bench under the lamp
        bx = lx + 150; by = gy + 8
        for j in range(3): p.rectangle((bx - 190, by - 150 + j * 30, bx + 190, by - 134 + j * 30), fill=(10, 10, 12, 255))
        p.rectangle((bx - 200, by - 64, bx + 200, by - 46), fill=(10, 10, 12, 255))
        for sx in (-170, 170): p.rectangle((bx + sx - 9, by - 64, bx + sx + 9, by + 4), fill=(9, 9, 11, 255))
    yy, xx = np.mgrid[0:BH:8, 0:BW:8]
    cone = np.clip(1 - np.abs(xx - lx) / (30 + (yy - ly).clip(0) * .62 + 1), 0, 1) * (yy > ly)
    glow = np.exp(-np.hypot(xx - lx, (yy - ly) * 1.2) / 230.)
    mask = np.clip(cone * .85 + glow, 0, 1)
    streaks = [(rnd.uniform(-150, BW + 150), rnd.uniform(0, BH + 300), rnd.uniform(35, 80), rnd.uniform(1500, 2200)) for _ in range(520)]
    return im, mask, streaks, (lx, ly, gy)
def lamp(t, d, wide=False):
    base, mask, streaks, (lx, ly, gy) = cached(('lamp', wide), lambda: lamp_static(wide))
    im = base.copy(); lay = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    ang = math.radians(-7)
    for x0, y0, ln, sp in streaks:
        y = (y0 + sp * t) % (BH + 300) - 150; x = x0 + y * math.tan(ang)
        if y > gy + 30: continue
        m = mask[int(min(BH - 1, max(0, y + ln / 2)) // 8), int(min(BW - 1, max(0, x)) // 8)]
        a = int(18 + 200 * m)
        dl.line((x, y, x + ln * math.sin(ang), y + ln), fill=(255, 232, 200, a), width=2)
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(.9)))
    rpl = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); rp = ImageDraw.Draw(rpl)
    for j in range(7):                                    # puddle ripples in the light pool
        ph = (t * 1.6 + j * .37) % 1.; rx = lx + ((j * 97) % 420 - 210) + 40 * math.sin(int(t * 1.6 + j * .37) * 3.1 + j)
        ry = gy + 45 + (j * 53) % 90; r = 6 + 60 * ph
        rp.ellipse((rx - r, ry - r * .22, rx + r, ry + r * .22), outline=(255, 220, 170, int(110 * (1 - ph))), width=2)
    im.alpha_composite(rpl)
    dx, dy = drift(t, 6, 2.)
    if wide: return cam(im, 1.09 - .07 * eio(t / d), .5, .55, dx, dy)
    return cam(im, 1.0 + .08 * eio(t / d), .38, .45, dx, dy)

# ---------------------------------------------------------------- scene: phone lock screen, notifications that disappear
NOTES = [('W', 'Work', 'Can you just jump on a quick call?'), ('M', 'Mum', 'Ring me when you get this x'),
         ('B', 'Bank', 'Your balance is running low'), ('G', 'The Lads (23)', "Who's driving Saturday?"),
         ('E', 'Email', '14 new messages')]
def phone_static():
    arr = grad_v(BW, BH, (14, 16, 22), (4, 5, 8)); im = rgba(arr)
    b = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); bd = ImageDraw.Draw(b); rnd = random.Random(3)
    for _ in range(14):
        x, y, r = rnd.uniform(0, BW), rnd.uniform(BH * .1, BH * .9), rnd.uniform(60, 200)
        bd.ellipse((x - r, y - r, x + r, y + r), fill=(90, 100, 130, rnd.randint(10, 30)))
    im.alpha_composite(b.filter(ImageFilter.GaussianBlur(50)))
    d = ImageDraw.Draw(im); ox = (BW - WW) / 2; oy = (BH - WH) / 2
    d.text((BW / 2, oy + 170), 'Friday 19 December', font=ImageFont.truetype(FM, 44), fill=(235, 238, 245, 230), anchor='ms')
    d.text((BW / 2, oy + 400), '23:47', font=ImageFont.truetype(THINF, 230), fill=(240, 242, 248, 245), anchor='ms')
    cards = []
    for k, (ic, ti, body) in enumerate(NOTES):
        c = Image.new('RGBA', (940, 150), (0, 0, 0, 0)); cd = ImageDraw.Draw(c)
        cd.rounded_rectangle((0, 0, 939, 149), 38, fill=(190, 195, 210, 62))
        cd.rounded_rectangle((28, 37, 104, 113), 20, fill=(235, 238, 244, 235))
        cd.text((66, 76), ic, font=ImageFont.truetype(FB, 42), fill=(30, 32, 40, 255), anchor='mm')
        cd.text((128, 64), ti, font=ImageFont.truetype(FXB, 36), fill=(245, 246, 250, 255), anchor='ls')
        cd.text((910, 64), 'now', font=ImageFont.truetype(FM, 30), fill=(215, 218, 228, 200), anchor='rs')
        cd.text((128, 112), body, font=ImageFont.truetype(FM, 34), fill=(232, 234, 240, 235), anchor='ls')
        cards.append(c)
    return im, cards, (ox, oy)
def phone(t, d):
    base, cards, (ox, oy) = cached('phone', phone_static)
    im = base.copy(); t_abs = SC[3][1] + t
    t_gone = WT('l6', 3)                                  # "nobody"
    for k, c in enumerate(cards):
        gap = min(.3, (t_gone - SC[3][1] - .3) / 4)          # all cards in before "nobody"
        ti = .05 + k * gap; to = t_gone + k * .12
        if t < ti: continue
        a = ease((t - ti) / .22) * (1 - ease((t_abs - to) / .35)); y = oy + 760 + k * 166 + 50 * (1 - ease((t - ti) / .25)) - 60 * ease((t_abs - to) / .35)
        if a <= .01: continue
        cc = c.copy(); cc.putalpha(cc.getchannel('A').point(lambda v: int(v * a)))
        im.alpha_composite(cc, (int((BW - 940) / 2), int(y)))
    dim = ease((t_abs - (t_gone + .9)) / 1.2) * .45
    if dim > 0: im.alpha_composite(Image.new('RGBA', (BW, BH), (0, 0, 0, int(255 * dim))))
    dx, dy = drift(t, 3, .5)
    return cam(im, 1.0 + .05 * eio(t / d), .5, .5, dx, dy)

# ---------------------------------------------------------------- scene: dark slams
SLAM_HITS = [L['l8']['words'][-1]['s'], L['l9']['words'][-1]['s'], L['l10']['words'][-1]['s']]
def slam(t, d):
    t_abs = SC[5][1] + t
    lk = cached('leak', lambda: Image.new('RGBA', (BW, BH), (0, 0, 0, 255)))
    im = lk.copy(); g = Image.new('RGBA', (BW // 4, BH // 4), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    x = BW / 8 + BW / 10 * math.sin(t * .5); y = BH / 8 + BH / 12 * math.cos(t * .37)
    gd.ellipse((x - 90, y - 70, x + 90, y + 70), fill=(70, 70, 78, 60))
    fl = max([0.] + [max(0., 1 - (t_abs - h) / .28) for h in SLAM_HITS if t_abs >= h])
    if fl > 0: gd.rectangle((0, 0, BW // 4, BH // 4), fill=(120, 120, 128, int(70 * fl)))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(18)).resize((BW, BH), Image.BILINEAR))
    return cam(im, 1.0, .5, .5)

def black(t, d): return cached('blk', lambda: Image.new('RGBA', (WW, WH), (0, 0, 0, 255)))

# ---------------------------------------------------------------- colour reveal + end card (full frame)
def reveal_static():
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.hypot((xx - W / 2) / W, (yy - H * .62) / H)
    base = np.array(DG2, np.float32) * np.clip(1.25 - 1.5 * r, .12, 1.)[..., None]
    im = rgba(base)
    beam = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(beam)
    bd.polygon([(W / 2 - 90, -40), (W / 2 + 90, -40), (W / 2 + 470, FLOOR + 30), (W / 2 - 470, FLOOR + 30)], fill=(190, 240, 226, 40))
    beam = beam.filter(ImageFilter.GaussianBlur(55))
    fl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(fl).ellipse((W / 2 - 520, FLOOR - 70, W / 2 + 520, FLOOR + 110), fill=(150, 220, 200, 45))
    fl = fl.filter(ImageFilter.GaussianBlur(40))
    pens = []
    for fn, xf in ((E, .38), (C, .62)):
        p0 = img(fn); sc = PHT / p0.height; pi = pen_img(fn, sc)
        pens.append((np.asarray(pi).astype(np.float32), xf))
    rnd = random.Random(4)
    dust = [(rnd.uniform(W * .2, W * .8), rnd.uniform(0, H), rnd.uniform(1.2, 3.2), rnd.uniform(-10, 10), rnd.uniform(-20, -5), rnd.uniform(0, 6.28)) for _ in range(90)]
    return im, beam, fl, pens, dust
def reveal(t_abs):
    t = t_abs - SC[8][1]
    base, beam, fl, pens, dust = cached('rev', reveal_static)
    im = base.copy()
    ba = ease(t / 1.1)
    if ba > 0:
        b = beam.copy(); b.putalpha(b.getchannel('A').point(lambda v: int(v * ba))); im.alpha_composite(b)
        f2 = fl.copy(); f2.putalpha(f2.getchannel('A').point(lambda v: int(v * ba))); im.alpha_composite(f2)
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl); ga = ease((t - .7) / .9)
    for c, xf in ((ORANGE, .38), (PURPLE, .62)):
        if ga > 0: gd.ellipse((W * xf - 170, FLOOR - PHT * .75, W * xf + 170, FLOOR - PHT * .1), fill=c + (int(95 * ga),))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(60)))
    sx = -250 + (W + 500) * eio((t - .15) / 1.5)          # light sweep left -> right
    for arr, xf in pens:
        h_, w_ = arr.shape[:2]; x0 = int(W * xf - w_ / 2); y0 = int(FLOOR - h_)
        shadow(im, W * xf, FLOOR, w_ * 1.9, .9 * ease(t / .8))
        xs = np.arange(w_)[None, :] + x0 + (np.arange(h_)[:, None] - h_ / 2) * .35
        lit = np.clip((sx - xs) / 220., 0, 1) * .92 + .08 + .55 * np.exp(-((xs - sx) / 70.) ** 2) * (t < 2.2)
        a = arr.copy(); a[..., :3] = np.clip(a[..., :3] * lit[..., None], 0, 255)
        im.alpha_composite(Image.fromarray(a.astype(np.uint8), 'RGBA'), (x0, y0))
    dly = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(dly)
    for x, y, r, vx, vy, ph in dust:
        px = (x + vx * t + 14 * math.sin(t * .8 + ph)) % W; py = (y + vy * t) % H
        inb = max(0., 1 - abs(px - W / 2) / (90 + max(0., py) * .25))
        al = int(255 * ba * (.02 + .75 * inb ** 1.5) * (.6 + .4 * math.sin(t * 2 + ph)))
        if al > 4: dl.ellipse((px - r, py - r, px + r, py + r), fill=(225, 250, 240, al))
    im.alpha_composite(dly)
    header2(im, t_abs - T('l17'))
    pill(im, t_abs - L['l18']['words'][0]['s'], 'KEEP THE HABIT. LOSE THE NICOTINE.')
    return im

# ---------------------------------------------------------------- grade, grain, captions
YY, XX = np.mgrid[0:WH, 0:WW]
VIG = (1.08 - .55 * np.clip(np.hypot((XX - WW / 2) / (WW * .62), (YY - WH / 2) / (WH * .62)) - .35, 0, 1) ** 1.4)[..., None].astype(np.float32)
def grain(seed):                                       # soft film grain: coarse noise, upscaled (compresses far better than per-pixel noise)
    g = np.random.default_rng(seed).normal(0, 1, (H // 3, W // 3)).astype(np.float32)
    g = np.asarray(Image.fromarray(g, 'F').resize((W, H), Image.BILINEAR)); return (g / g.std() * 4.)[..., None]
GR = [grain(s) for s in range(6)]
def grade(a, warm=False):
    lum = (a[..., :3] @ np.array([.299, .587, .114], np.float32))[..., None]
    s = .32 if warm else .14
    g = lum * (1 - s) + a[..., :3] * s
    g *= np.array([1.08, 1.0, .86] if warm else [.95, 1.0, 1.07], np.float32)
    g = 255 * (np.clip(g / 255, 0, 1) ** 1.12)
    return g * VIG

ACC = {('l1', 5), ('l3', 4), ('l6', 3), ('l11', 4), ('l12', 2)}         # mint accent words
SLAMW = {('l8', 2), ('l9', 2), ('l10', 5)}
FEAT = ['l13', 'l14', 'l15', 'l16']
CAPS = []
ids = [l['id'] for l in VJ['lines']]
for n, lid in enumerate(ids):
    if lid in ('l17', 'l18'): continue
    ln = L[lid]; nxt = L[ids[n + 1]]['start'] if n + 1 < len(ids) else END
    ws = ln['words']
    for j, w in enumerate(ws):
        e = ws[j + 1]['s'] if j + 1 < len(ws) else min(ln['end'] + .35, nxt - .03)
        if lid in FEAT: txt = ' '.join(x['w'] for x in ws[:j + 1]); e = min(ln['end'] + .3, nxt - .03) if j == len(ws) - 1 else ws[j + 1]['s']
        else: txt = w['w']
        if lid not in FEAT: e = min(e, SC[8][1])
        CAPS.append(dict(s=w['s'] - .02, e=e, txt=txt.upper(), acc=(lid, j) in ACC, slam=(lid, j) in SLAMW, feat=lid in FEAT))
CAPS[0]['s'] = 0.
_SP = {}
def sprite(txt, col, size):
    key = (txt, col, size)
    if key in _SP: return _SP[key]
    f = ImageFont.truetype(CAPF, size)
    while f.getlength(txt) > 930 and size > 60: size -= 6; f = ImageFont.truetype(CAPF, size)
    tw = int(f.getlength(txt)) + 80; th = int(size * 1.5)
    sh = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((tw / 2, th / 2), txt, font=f, fill=(0, 0, 0, 190), anchor='mm')
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    ImageDraw.Draw(sh).text((tw / 2, th / 2), txt, font=f, fill=col + (255,), anchor='mm')
    _SP[key] = sh; return sh
def draw_caps(im, t):
    for c in CAPS:
        if not (c['s'] <= t < c['e']): continue
        k = t - c['s']
        if c['slam']: s = 1 + .55 * (1 - ease(k / .1)); sh = 14 * max(0, 1 - k / .25)
        else: s = 1 + .2 * (1 - ease(k / .12)); sh = 0
        a = min(1., k / .05) * (1 - max(0., (t - (c['e'] - .06)) / .06))
        if c['s'] <= 0: s, a = 1., 1 - max(0., (t - (c['e'] - .06)) / .06)
        size = 118 if c['feat'] else 168
        sp = sprite(c['txt'], MINT if c['acc'] else (255, 255, 255), size)
        if abs(s - 1) > .01: sp = sp.resize((int(sp.width * s), int(sp.height * s)), Image.BILINEAR)
        if a < .99: sp = sp.copy(); sp.putalpha(sp.getchannel('A').point(lambda v: int(v * a)))
        cy = 470 if c['feat'] else H / 2
        jx = random.Random(int(t * 60)).uniform(-sh, sh); jy = random.Random(int(t * 60) + 7).uniform(-sh, sh)
        im.alpha_composite(sp, (int(W / 2 - sp.width / 2 + jx), int(cy - sp.height / 2 + jy)))
WM = None
def frame(i):
    global WM
    t = i / FPS
    name, k, d = scene_at(t)
    if name == 'reveal':
        im = reveal(t); a = np.asarray(im.convert('RGB')).astype(np.float32)
        fl = max(0., 1 - k / .3)
        if fl > 0: a = a * (1 - fl) + 255 * fl
        a += GR[i % 6] * .6
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    else:
        fn = {'rain': lambda: rain(k, d), 'clock': lambda: clock(k, d, 'lapse'), 'lamp': lambda: lamp(k, d),
              'phone': lambda: phone(k, d), 'bench': lambda: lamp(k, d, True), 'slam': lambda: slam(k, d),
              'clockw': lambda: clock(k, d, 'tick'), 'black': lambda: black(k, d)}[name]
        win = np.asarray(fn().convert('RGB')).astype(np.float32)
        win = grade(win, warm=name == 'clockw') * (1 + .018 * math.sin(t * 13) + .012 * math.sin(t * 31))
        a = np.zeros((H, W, 3), np.float32); a[WY:WY + WH] = win
        a += GR[i % 6]
        if name == 'black' and t >= REST:                 # hit on "rest."
            fl = max(0., 1 - (t - REST) / .25); a[WY:WY + WH] += 90 * fl
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
        if WM is None: WM = ImageFont.truetype(FB, 34)
        ImageDraw.Draw(im).text((W / 2, WY + WH - 44), 'filttr', font=WM, fill=(255, 255, 255, 80), anchor='ms')
    draw_caps(im, t)
    im.convert('RGB').save(f'{OUT}/f{i:04d}.jpg', quality=92)
    return i

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if len(sys.argv) > 1:
        for x in sys.argv[1:]: frame(int(round(float(x) * FPS)) if '.' in x else int(x))
        sys.exit()
    with Pool(4) as p:
        for _ in p.imap_unordered(frame, range(N), chunksize=8): pass
    json.dump(dict(dur=END, frames=N, scenes=SC, rest=REST, slams=SLAM_HITS, lines=VJ['lines']), open(f'{HERE}/motiv.json', 'w'), indent=1)
    print('frames', N, 'dur', round(END, 2))
