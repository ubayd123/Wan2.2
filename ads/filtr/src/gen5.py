"""filtr batch 2: New Year, Swap It, Day to Night, Won't Miss, POV. All end with BOTH pens."""
import sys, os, math, random, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import gen4 as G
from gen4 import (W, H, FPS, F, FB, FXB, FM, FL, ease, eio, eio5, bg, img, fit, page, TRANS, glow, shadow,
                  DG, DG2, OFF, MINT, ORANGE, GOLD, PURPLE, LILAC, MINTL, LILACL, PEACH, WHITE)
D = G.D
E, C = 'pen_energy.png', 'pen_calm.png'
EVENTS = []   # (time, kind) collected per render for sound effects
def ev(kind, t): EVENTS.append((round(t, 3), kind))

def lin(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

# ---------------- extra transitions ----------------
def t_flip(a, b, p, c=None):
    o = Image.new('RGBA', (W, H), DG2 + (255,))
    if p < .5:
        s = max(.01, math.cos(eio(p * 2) * math.pi / 2)); src = a
    else:
        s = max(.01, math.sin(eio((p - .5) * 2) * math.pi / 2)); src = b
    h = max(2, int(H * s)); t = src.resize((W, h), Image.BICUBIC)
    o.paste(t, (0, (H - h) // 2))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, int(120 * (1 - s)))); o.alpha_composite(sh)
    return o
def t_doors(a, b, p, c=None):
    e = eio5(p); o = b.copy()
    o.paste(a.crop((0, 0, W // 2, H)), (int(-e * W / 2), 0)); o.paste(a.crop((W // 2, 0, W, H)), (int(W // 2 + e * W / 2), 0))
    return o
def t_fade(a, b, p, c=None):
    z = 1 + .04 * eio(p)
    A = a.resize((int(W * z), int(H * z)), Image.BICUBIC).crop((int(W * (z - 1) / 2), int(H * (z - 1) / 2), int(W * (z - 1) / 2) + W, int(H * (z - 1) / 2) + H))
    return Image.blend(A, b, eio(p))
TR = dict(TRANS, flip=t_flip, doors=t_doors, fade=t_fade)

# ---------------- page types ----------------
def loading_page():
    def f(k, d, T0=0):
        im = bg(DG2); dl = ImageDraw.Draw(im)
        a = ease(k / .4)
        dl.text((W / 2, 700 + (1 - a) * 40), '2027', font=F(300), fill=MINT + (int(255 * a),), anchor='mm')
        dots = '.' * (1 + int(k * 4) % 3)
        dl.text((W / 2 - 150, 930), 'LOADING' + dots, font=F(64, FXB), fill=OFF + (int(255 * a),), anchor='lm')
        pr = min(.99, eio(k / (d * .9)))
        x0, x1, y = 170, W - 170, 1060
        dl.rounded_rectangle((x0, y, x1, y + 46), 23, outline=OFF + (200,), width=5)
        if pr > .02: dl.rounded_rectangle((x0 + 8, y + 8, x0 + 8 + (x1 - x0 - 16) * pr, y + 38), 15, fill=MINT + (255,))
        dl.text((W / 2, 1150), f'{int(pr * 100)}%', font=F(56, FXB), fill=OFF + (230,), anchor='mt')
        return im
    return f

def count_page(n, bgc, fg):
    def f(k, d):
        im = bg(bgc); dl = ImageDraw.Draw(im)
        s = 1.25 - .25 * ease(k / .25)
        R = 300 * s; dl.ellipse((W / 2 - R, H / 2 - R, W / 2 + R, H / 2 + R), outline=fg + (255,), width=14)
        sweep = 360 * min(1, k / d)
        dl.arc((W / 2 - R - 40, H / 2 - R - 40, W / 2 + R + 40, H / 2 + R + 40), -90, -90 + sweep, fill=fg + (160,), width=10)
        dl.text((W / 2, H / 2), str(n), font=F(int(420 * s)), fill=fg + (255,), anchor='mm')
        return im
    return f

def confetti(base_fn, n=150, seed=3):
    rnd = random.Random(seed); cols = [GOLD, MINT, ORANGE, LILAC, OFF, PURPLE]
    ps = [(rnd.uniform(0, W), rnd.uniform(-900, -50), rnd.uniform(-160, 160), rnd.uniform(500, 900), rnd.uniform(0, 6.28), rnd.uniform(4, 11), rnd.choice(cols), rnd.uniform(16, 30)) for _ in range(n)]
    def f(k, d):
        im = base_fn(k, d); dl = ImageDraw.Draw(im)
        if k < .02: return im
        for x0, y0, vx, vy, a0, w, c, sz in ps:
            x = x0 + vx * k + 40 * math.sin(k * 3 + a0); y = y0 + vy * k * 1.4 + 300 * min(k, .3)
            if y > H + 40: continue
            ang = a0 + k * w; cs, sn = math.cos(ang), math.sin(ang) * .5 + .5
            hw, hh = sz / 2, sz / 4 * (abs(math.sin(ang * 1.3)) + .2)
            pts = [(x + dx * cs - dy * math.sin(ang), y + dx * math.sin(ang) + dy * cs) for dx, dy in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))]
            dl.polygon(pts, fill=c + (255,))
        return im
    return f

def swap_board(rows):
    T0 = .7; per = 1.25
    def f(k, d):
        im = Image.new('RGBA', (W, H)); im.paste(bg(DG2).crop((0, 0, W // 2, H)), (0, 0)); im.paste(bg(MINT).crop((W // 2, 0, W, H)), (W // 2, 0))
        dl = ImageDraw.Draw(im)
        dl.line((W / 2, 220, W / 2, H - 260), fill=OFF + (230,), width=6)
        a = ease(k / .35)
        dl.text((W / 4, 330), 'OLD HABIT', font=F(58, FXB), fill=OFF + (int(255 * a),), anchor='mm')
        dl.text((3 * W / 4, 330), 'THE SWAP', font=F(58, FXB), fill=DG + (int(255 * a),), anchor='mm')
        for i, (old, new) in enumerate(rows):
            t = k - T0 - i * per; y = 620 + i * 280
            if t <= 0: continue
            a1 = ease(t / .3); s1 = fit(old, W * .42, 92, FB)
            dl.text((W / 4 - (1 - a1) * 80, y), old, font=F(s1), fill=OFF + (int(255 * a1),), anchor='mm')
            st = ease((t - .35) / .3)
            if st > 0:
                tw = F(s1).getlength(old) + 30
                dl.line((W / 4 - tw / 2, y + 4, W / 4 - tw / 2 + tw * st, y + 4), fill=ORANGE + (255,), width=12)
            a2 = ease((t - .55) / .35)
            if a2 > 0:
                s2 = fit(new, W * .42, 80, FXB)
                dl.text((3 * W / 4 + (1 - a2) * 120, y), new, font=F(s2, FXB), fill=DG + (int(255 * a2),), anchor='mm')
        return im
    f.events = lambda s0: [(s0 + T0 + i * per + .35, 'swipe') for i in range(len(rows))] + [(s0 + T0 + i * per + .55, 'pop') for i in range(len(rows))]
    return f

def clock_page(bgc, ink, acc, time_txt, word, h_from, h_to):
    def f(k, d):
        im = bg(bgc); dl = ImageDraw.Draw(im)
        cx, cy, R = W / 2, 560, 170
        dl.ellipse((cx - R, cy - R, cx + R, cy + R), outline=ink + (255,), width=12)
        for i in range(12):
            a = i / 12 * 2 * math.pi
            dl.line((cx + math.sin(a) * (R - 34), cy - math.cos(a) * (R - 34), cx + math.sin(a) * (R - 14), cy - math.cos(a) * (R - 14)), fill=ink + (255,), width=6)
        hv = h_from + (h_to - h_from) * eio(k / .9)
        ha = (hv % 12) / 12 * 2 * math.pi; ma = (hv % 1) * 2 * math.pi
        dl.line((cx, cy, cx + math.sin(ha) * R * .5, cy - math.cos(ha) * R * .5), fill=ink + (255,), width=14)
        dl.line((cx, cy, cx + math.sin(ma) * R * .78, cy - math.cos(ma) * R * .78), fill=acc + (255,), width=9)
        dl.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=acc + (255,))
        a = ease((k - .2) / .4)
        dl.text((W / 2, 930 + (1 - a) * 40), time_txt, font=F(200), fill=ink + (int(255 * a),), anchor='mt')
        a = ease((k - .4) / .4)
        dl.text((W / 2, 1170 + (1 - a) * 40), word, font=F(fit(word, W * .88, 130, FB)), fill=acc + (int(255 * a),), anchor='mt')
        return im
    return f

def checklist(items):
    T0 = .8; per = 1.3
    def f(k, d):
        im = bg(DG2); dl = ImageDraw.Draw(im)
        a = ease(k / .4)
        dl.text((W / 2, 300 + (1 - a) * 30), 'THINGS YOU', font=F(110), fill=OFF + (int(255 * a),), anchor='mt')
        dl.text((W / 2, 430 + (1 - a) * 30), "WON'T MISS:", font=F(110), fill=MINT + (int(255 * a),), anchor='mt')
        for i, it in enumerate(items):
            t = k - T0 - i * per; y = 720 + i * 220
            if t <= 0: continue
            a = ease(t / .35); x = 110 + (1 - a) * 200
            tk = ease((t - .6) / .2)
            pop = 1 + .35 * math.sin(math.pi * min(1, max(0, (t - .6) / .3)))
            bs = 92 * pop; bx, by = x + 46, y
            dl.rounded_rectangle((bx - bs / 2, by - bs / 2, bx + bs / 2, by + bs / 2), 18, outline=OFF + (int(255 * a),), width=7,
                                 fill=(MINT + (int(255 * tk),)) if tk > 0 else None)
            if tk > 0:
                p1, p2, p3 = (bx - bs * .26, by), (bx - bs * .06, by + bs * .2), (bx + bs * .28, by - bs * .22)
                seg = tk * 2
                if seg <= 1: dl.line((p1, (p1[0] + (p2[0] - p1[0]) * seg, p1[1] + (p2[1] - p1[1]) * seg)), fill=DG2 + (255,), width=11)
                else:
                    dl.line((p1, p2), fill=DG2 + (255,), width=11); s = seg - 1
                    dl.line((p2, (p2[0] + (p3[0] - p2[0]) * s, p2[1] + (p3[1] - p2[1]) * s)), fill=DG2 + (255,), width=11)
            sz = fit(it, W - 360, 70, FXB); fa = 1 - .45 * tk
            dl.text((x + 140, y), it, font=F(sz, FXB), fill=OFF + (int(255 * a * fa),), anchor='lm')
            if tk > 0:
                tw = F(sz, FXB).getlength(it)
                dl.line((x + 140, y + 4, x + 140 + tw * tk, y + 4), fill=MINT + (220,), width=6)
        return im
    f.events = lambda s0: [(s0 + T0 + i * per + .6, 'tick') for i in range(len(items))]
    return f

def pov_page(line, cps=20):
    def f(k, d):
        im = bg(DG2)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.text((110, 700), 'POV:', font=F(76, FXB), fill=MINT + (255,), anchor='ls')
        n = int(max(0, k - .35) * cps); shown = line[:n]
        fnt = F(104); words = line.split(' '); lines = []; cur = ''
        for w_ in words:
            t = (cur + ' ' + w_).strip()
            if fnt.getlength(t) > W - 220: lines.append(cur); cur = w_
            else: cur = t
        lines.append(cur)
        # map shown chars onto wrapped lines
        rem = len(shown); y = 820
        for li, ln in enumerate(lines):
            part = ln[:max(0, rem)]; rem -= len(ln) + 1
            dl.text((110, y), part, font=fnt, fill=OFF + (255,), anchor='lt')
            if 0 <= rem + len(ln) + 1 - len(part) and len(part) < len(ln) and len(part) > 0 or (rem < 0 and len(part) == len(ln) and li == len(lines) - 1) or (len(part) == 0 and rem + len(ln) + 1 > -1 and li == 0 and n == 0):
                pass
            y += 128
        # cursor
        tot = len(line); done = n >= tot
        if (int(k * 2.4) % 2 == 0) or not done:
            # cursor after last shown char
            rem = len(shown); y = 820; cx = 110
            for ln in lines:
                if rem <= len(ln): cx = 110 + fnt.getlength(ln[:rem]); break
                rem -= len(ln) + 1; y += 128
            dl.rectangle((cx + 8, y + 8, cx + 20, y + 112), fill=MINT + (255,))
        z = 1 + .1 * eio(k / d)
        lay = lay.resize((int(W * z), int(H * z)), Image.BICUBIC).crop((int(W * (z - 1) / 2), int(H * (z - 1) / 2), int(W * (z - 1) / 2) + W, int(H * (z - 1) / 2) + H))
        im.alpha_composite(lay)
        return im
    f.events = lambda s0: [(s0 + .35 + i / cps, 'type') for i in range(len(line)) if line[i] != ' ']
    return f

# ---------------- ending: BOTH pens ----------------
def pen_img(fn, scale, sy=1, sx=1, rot=0):
    p = img(fn); t = p.resize((max(2, int(p.width * scale * sx)), max(2, int(p.height * scale * sy))), Image.LANCZOS)
    return t.rotate(rot, Image.BICUBIC, expand=True) if rot else t

def header(im, k0, ink=OFF, name_col=MINT, logo='logo_light.png'):
    a = ease(k0 / .5)
    if a <= 0: return
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); dy = (1 - a) * 30
    lg = img(logo); s = 560 / lg.width
    t = lg.resize((int(lg.width * s), int(lg.height * s)), Image.LANCZOS); lay.alpha_composite(t, (int(W / 2 - t.width / 2), int(120 + dy)))
    dl.text((W / 2, 400 + dy), 'ENERGY  ·  CALM', font=F(66, FXB), fill=name_col + (255,), anchor='mt')
    dl.text((W / 2, 488 + dy), 'Nicotine-free herbal aroma diffuser', font=F(38, FM), fill=ink + (235,), anchor='mt')
    dl.text((W / 2, 540 + dy), 'Not a stop-smoking product', font=F(28, FM), fill=ink + (170,), anchor='mt')
    lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a))); im.alpha_composite(lay)

FLOOR, PH = 1660, 1010
def end_both(kind, bgc=DG, ink=OFF, name_col=MINT, logo='logo_light.png'):
    rnd = random.Random(11)
    burst = [(rnd.uniform(0, 6.283), rnd.uniform(300, 650), rnd.choice([GOLD, MINT, ORANGE, LILAC, OFF]), rnd.uniform(5, 11)) for _ in range(70)]
    def bgimg():
        if kind != 'sunmoon': im = bg(bgc); glow(im, bgc); return im
        x = np.linspace(0, 1, W)[None, :, None]; y = np.linspace(0, 1, H)[:, None, None]
        a = np.array(ORANGE, float) * .55; b = np.array(PURPLE, float) * .45
        arr = (a * (1 - x) + b * x) * (1 - .35 * y)
        im = Image.fromarray(np.broadcast_to(arr, (H, W, 3)).astype('uint8'), 'RGB').convert('RGBA')
        g = Image.new('RGBA', (W, H)); dg = ImageDraw.Draw(g)
        dg.ellipse((W * .38 - 260, 860 - 260, W * .38 + 260, 860 + 260), fill=(255, 200, 90, 120))
        dg.ellipse((W * .62 - 200, 760 - 200, W * .62 + 200, 760 + 200), fill=(235, 230, 255, 90))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(60)))
        return im
    BG = {}
    pens = [(E, .38, 0.0, -1), (C, .62, .22 if kind in ('firework', 'sunmoon') else (.0 if kind in ('centre', 'roll') else .18), 1)]
    def land_t(dl):
        return dl + {'firework': .5, 'centre': .5, 'sunmoon': .5, 'roll': 1.15, 'catch': 1.4}[kind]
    def f(k, d):
        if 'b' not in BG: BG['b'] = bgimg()
        im = BG['b'].copy(); dr = ImageDraw.Draw(im)
        last = max(land_t(dl) for _, _, dl, _ in pens)
        for fn, xf, dl, side in pens:
            t = k - dl; cx = W * xf
            if t < 0: continue
            sc = PH / img(fn).height
            if kind in ('firework', 'centre', 'sunmoon'):
                lift, sy, _, _ = G.drop_state('gravity', t)
                shadow(im, cx, FLOOR, img(fn).width * sc * 1.9, min(1, 1 - lift / 1700) ** 2)
                p = pen_img(fn, sc, sy, 1 + (1 - sy) * .6); im.alpha_composite(p, (int(cx - p.width / 2), int(FLOOR - lift - p.height)))
                u = t - .5
                if kind == 'firework' and 0 < u < 1.4:
                    for ang, sp, col, r in burst:
                        px = cx + math.cos(ang) * sp * ease(u / 1.0); py = FLOOR - 520 + math.sin(ang) * sp * ease(u / 1.0) + 260 * u * u
                        al = int(255 * max(0, 1 - u / 1.4)); rr = r * (1 - u / 2)
                        dr.ellipse((px - rr, py - rr, px + rr, py + rr), fill=col + (al,))
            elif kind == 'roll':
                ph1 = .75
                if t < ph1:
                    e = ease(t / ph1); x = cx + side * (1 - e) * (W * .75); ang = 90; bob = abs(math.sin(t * 18)) * 10 * (1 - e)
                else:
                    u = (t - ph1) / .4; c1 = 1.70158 * 1.3; c3 = c1 + 1
                    e = 1 + c3 * (min(u, 1) - 1) ** 3 + c1 * (min(u, 1) - 1) ** 2 if u < 1 else 1
                    x = cx; ang = 90 * (1 - e); bob = 0
                p = img(fn).resize((max(2, int(img(fn).width * sc)), int(img(fn).height * sc)), Image.LANCZOS)
                th = math.radians(ang); half = (p.height / 2) * abs(math.cos(th)) + (p.width / 2) * abs(math.sin(th))
                r_ = p.rotate(ang * side, Image.BICUBIC, expand=True)
                shadow(im, x, FLOOR, max(p.width * 1.9, 2 * half * abs(math.sin(th)) * 1.1), 1)
                im.alpha_composite(r_, (int(x - r_.width / 2), int(FLOOR - bob - half - r_.height / 2)))
            elif kind == 'catch':
                tf = 1.4; hov = 90
                if t < tf: lift = hov + (1700 - hov) * (1 - ease(t / tf) ** .9)
                else: lift = hov + 14 * math.sin((t - tf) * 2.6 + side)
                rot = 3 * side * math.sin(t * 1.7)
                shadow(im, cx, FLOOR, img(fn).width * sc * 1.9, .55 * min(1, 1 - lift / 1700) ** 2)
                p = pen_img(fn, sc, rot=rot); im.alpha_composite(p, (int(cx - p.width / 2), int(FLOOR - lift - p.height)))
        header(im, k - last - .1, ink, name_col, logo)
        return im
    f.events = lambda s0: [(s0 + land_t(dl), 'land' if kind != 'catch' else 'shimmer') for _, _, dl, _ in pens] + ([(s0 + land_t(dl) + .05, 'firework') for _, _, dl, _ in pens] if kind == 'firework' else [])
    return f

def P(bgc, lines, size=150, **kw): return page(bgc, lines, size, **kw)
def L(*a): return list(a)

VIDEOS = {
 '5_newyear': dict(bpm=124, td=.34, music='punch', shots=[
    (4, loading_page(), None),
    (2, P(MINT, L(('NEW', DG), ('YEAR.', DG)), 230), 'zoom'),
    (3, P(DG2, L(('SAME', OFF), ('HAND-TO-MOUTH', MINT), ('HABIT.', OFF)), 160), 'swipeup'),
    (2, P(ORANGE, L(('ZERO', WHITE), ('NICOTINE.', DG2)), 180), 'sweep'),
    (2, P(PURPLE, L(('ZERO', WHITE), ('SMOKE.', LILACL)), 200), 'swipeup'),
    (3, P(DG2, L(('START 2027', OFF), ('WITH…', MINT)), 160), 'sweep'),
    (2, count_page(3, DG2, OFF), 'flip'),
    (2, count_page(2, DG2, MINT), 'flip'),
    (2, count_page(1, DG2, GOLD), 'flip'),
    (4, confetti(P(DG, L(('ENERGY', GOLD), ('+', OFF), ('CALM', LILAC)), 240)), 'flip'),
    (8, end_both('firework'), 'circle'),
 ]),
 '6_swap': dict(bpm=120, td=.4, music='punch', shots=[
    (3, P(DG2, L(('SMOKING', OFF), ('OR VAPING?', MINT)), 190), None),
    (2, P(MINT, L(('TRY THE', DG), ('SWAP.', DG)), 220), 'swipe'),
    (12, swap_board([('SMOKE', 'NO SMOKE'), ('NICOTINE', 'ZERO NICOTINE'), ('BATTERIES', 'NO BATTERIES'), ('ASH', 'NO ASH')]), 'sweep'),
    (3, P(DG2, L(('SAME HABIT.', OFF), ('BETTER SWAP.', MINT)), 150), 'swipeup'),
    (8, end_both('centre'), 'doors'),
 ]),
 '7_daytonight': dict(bpm=100, td=.6, music='soft', shots=[
    (3, clock_page((252, 222, 186), DG, ORANGE, '7AM.', 'DRAGGING.', 5, 7), None),
    (3, clock_page((244, 160, 70), DG2, WHITE, '3PM.', 'THE WALL.', 7, 15), 'fade'),
    (3, P(ORANGE, L(('ENERGY', WHITE), ('for the day.', DG2)), 230), 'fade'),
    (3, clock_page((176, 84, 112), OFF, GOLD, '6PM.', 'STRESSED.', 15, 18), 'fade'),
    (3, clock_page((70, 30, 110), OFF, LILAC, '10PM.', 'WINDING DOWN.', 18, 22), 'fade'),
    (3, P(PURPLE, L(('CALM', WHITE), ('for the night.', LILACL)), 260), 'fade'),
    (4, P(DG2, L(('ONE FOR', OFF), ('THE DAY.', GOLD), ('ONE FOR', OFF), ('THE NIGHT.', LILAC)), 150), 'fade'),
    (8, end_both('sunmoon', name_col=OFF), 'fade'),
 ]),
 '8_wontmiss': dict(bpm=118, td=.36, music='punch', shots=[
    (13, checklist(['smelling like smoke', 'a dead vape at 1%', 'buying lighters', 'ash everywhere']), None),
    (3, P(MINT, L(('THINGS', DG), ('YOU KEEP:', DG)), 200), 'swipeup'),
    (3, P(DG2, L(('THE', OFF), ('HABIT.', MINT)), 260), 'swipe'),
    (3, P(ORANGE, L(('MINUS THE', WHITE), ('NICOTINE.', DG2)), 170), 'sweep'),
    (8, end_both('roll'), 'circle'),
 ]),
 '9_pov': dict(bpm=96, td=.55, music='soft', shots=[
    (5, pov_page('you ditched the vape.'), None),
    (6, pov_page('but your hand still reaches for it.'), 'blur'),
    (5, pov_page('so you kept the habit.'), 'blur'),
    (5, pov_page('and lost the nicotine.'), 'blur'),
    (9, end_both('catch'), 'zoom'),
 ]),
}

def render(key):
    cfg = VIDEOS[key]; beat = 60 / cfg['bpm']; td = cfg['td']; shots = cfg['shots']
    out = f'{D}/v_{key}'; os.makedirs(out, exist_ok=True)
    for x in os.listdir(out): os.remove(f'{out}/{x}')
    st = []; t = 0
    for b, fn, tr in shots: st.append((t, b * beat, fn, tr)); t += b * beat
    total = t; N = int(round(total * FPS)); EVENTS.clear()
    for s0, d, fn, tr in st:
        if hasattr(fn, 'events'): EVENTS.extend(fn.events(s0))
        if tr: EVENTS.append((s0, 'whoosh'))
    for i in range(N):
        tt = i / FPS
        j = max(n for n, s in enumerate(st) if s[0] <= tt + 1e-6)
        s0, d, fn, tr = st[j]; k = tt - s0
        im = fn(k, d)
        if j > 0 and tr and k < td:
            a = st[j - 1][2](st[j - 1][1] + k * .3, st[j - 1][1])
            im = TR[tr](a, im, k / td)
        im.convert('RGB').save(f'{out}/f{i:04d}.jpg', quality=92)
    json.dump(dict(dur=total, bpm=cfg['bpm'], music=cfg['music'], end_beats=shots[-1][0], td=td, events=sorted(EVENTS)), open(f'{out}.json', 'w'))
    return total

if __name__ == '__main__':
    for k in sys.argv[1:]: print(k, round(render(k), 3), flush=True)
