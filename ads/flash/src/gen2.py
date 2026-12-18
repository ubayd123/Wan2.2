"""Three styles x two products (Energy, Calm). No cartoon characters, no link-in-bio, no 2-pack.
A = PUNCH (white-flash beat cuts, 120bpm)
B = STROBE (fast kinetic type, colour-invert flashes, 140bpm)
C = CLEAN (minimal luxe, soft dips, slow push-ins, 100bpm)"""
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageOps
import gen as G
from gen import (W, H, F, FB, FM, ease, img, bg, paste_center, cover, shadow_paste, text_block, rgb_split,
                 shot_text, shot_hero, shot_crop, shot_card, shot_list,
                 ORANGE, ORANGE2, GOLD, PURPLE, PURPLE2, LILAC, WHITE, BLACK)
D = G.D; FPS = 30
FL = '/usr/share/fonts/opentype/inter/Inter-Light.otf'
FMED = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'

# ---------- shared end card (no link) ----------
def shot_end(bgk, prod, scale, col, name, dark=True):
    def f(k, d):
        im = bg(bgk)
        shadow_paste(im, img(prod), W / 2, 1100, scale * (1.0 + .04 * k / d))
        veil = (0, 0, 0) if dark else (255, 255, 255)
        im.alpha_composite(Image.new('RGBA', (W, H), veil + (int(255 * ease((k - .4) / .6) * (.62 if dark else .82)),)))
        a = ease((k - .6) / .5)
        if a > 0:
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
            tc = WHITE if dark else BLACK
            lotus = img('lotus.png')
            if not dark: lotus = Image.merge('RGBA', (*Image.new('RGB', lotus.size, col).split(), lotus.getchannel('A')))
            paste_center(lay, lotus, W / 2, 720, 1.0 + .05 * math.sin(k * 2 * math.pi * .9))
            dl.text((W / 2, 900), 'ATOANY', font=F(120), fill=tc + (255,), anchor='mt')
            dl.text((W / 2, 1050), name, font=F(64, FM), fill=col + (255,), anchor='mt')
            dl.text((W / 2, 1150), 'Nicotine-free herbal aroma diffuser', font=F(38, FMED), fill=tc + (220,), anchor='mt')
            lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a)))
            im.alpha_composite(lay)
        return im
    return f

# ---------- STYLE B shots ----------
def fit_font(word, maxw, start=420, path=FB):
    s = start
    while F(s, path).getlength(word) > maxw and s > 40: s -= 8
    return F(s, path)

def shot_word(word, bgc, fg, k_shake=True):
    """one giant word filling the screen"""
    def f(k, d):
        im = Image.new('RGBA', (W, H), bgc + (255,)); dd = ImageDraw.Draw(im)
        fnt = fit_font(word, W * .9)
        s = 1.25 - .25 * ease(k / .1)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.text((W / 2, H / 2), word, font=fnt, fill=fg + (255,), anchor='mm')
        if s != 1:
            lay = lay.resize((int(W * s), int(H * s)), Image.LANCZOS).crop((int((W * s - W) / 2), int((H * s - H) / 2), int((W * s - W) / 2) + W, int((H * s - H) / 2) + H))
        im.alpha_composite(lay)
        return im
    return f

def shot_stack(words, bgc, cols):
    """words stack in one per sub-beat"""
    def f(k, d):
        im = Image.new('RGBA', (W, H), bgc + (255,)); dd = ImageDraw.Draw(im)
        n = len(words); per = d / n; y0 = H / 2 - (n - 1) * 130
        for i, w in enumerate(words):
            if k >= i * per:
                fnt = fit_font(w, W * .86, 230)
                kk = k - i * per; x = W / 2 + (1 - ease(kk / .1)) * (W if i % 2 else -W)
                dd.text((x, y0 + i * 260), w, font=fnt, fill=cols[i % len(cols)] + (255,), anchor='mm')
        return im
    return f

def shot_slide(bgk, prod, scale, word, col):
    """product whips in from the side with a giant word behind it"""
    def f(k, d):
        im = bg(bgk); dd = ImageDraw.Draw(im)
        fnt = fit_font(word, W * .92, 460)
        dd.text((W / 2 - k * 30, H * .3), word, font=fnt, fill=col + (255,), anchor='mm')
        x = W / 2 + (1 - ease(k / .25)) * W * 1.1
        shadow_paste(im, img(prod), x, H * .6, scale, -8 * (1 - ease(k / .3)))
        return im
    return f

def shot_grid(names, bgc):
    """2x2 grid of detail crops, popping in one per quarter"""
    def f(k, d):
        im = Image.new('RGBA', (W, H), bgc + (255,))
        cw, ch = W // 2 - 15, H // 2 - 15
        for i, n in enumerate(names):
            if k >= i * d / 4:
                kk = k - i * d / 4; s = 1.15 - .15 * ease(kk / .12)
                c = img(n); sc = max(cw / c.width, ch / c.height) * s
                t = c.resize((int(c.width * sc) + 1, int(c.height * sc) + 1), Image.LANCZOS)
                t = t.crop(((t.width - cw) // 2, (t.height - ch) // 2, (t.width - cw) // 2 + cw, (t.height - ch) // 2 + ch))
                im.alpha_composite(t, (10 + (i % 2) * (cw + 10), 10 + (i // 2) * (ch + 10)))
        return im
    return f

# ---------- STYLE C shots ----------
def light_text(base, lines, cy, size, a, col, track=8, path=FL):
    fnt = F(size, path); dd = ImageDraw.Draw(base)
    for i, t in enumerate(lines):
        t2 = (' ' * 0).join(t)
        widths = [fnt.getlength(ch) + track for ch in t]; tw = sum(widths) - track
        x = W / 2 - tw / 2; y = cy + i * size * 1.25
        for ch, w in zip(t, widths):
            dd.text((x, y), ch, font=fnt, fill=col + (int(255 * a),), anchor='lm'); x += w

def shot_lux(bgk, prod, scale, lines, col, size=78, ty=330, py=1150, sub=None):
    def f(k, d):
        im = bg(bgk)
        z = 1.0 + .07 * k / d
        shadow_paste(im, img(prod), W / 2, py, scale * z)
        a = ease((k - .15) / .6)
        light_text(im, lines, ty, size, a, col)
        if sub: light_text(im, [sub], ty + size * 1.25 * len(lines) + 30, 40, ease((k - .5) / .6), col, 4, FMED)
        return im
    return f

def circle(name, size):
    c = img(name); s = max(size / c.width, size / c.height)
    t = c.resize((int(c.width * s) + 1, int(c.height * s) + 1), Image.LANCZOS)
    t = t.crop(((t.width - size) // 2, (t.height - size) // 2, (t.width - size) // 2 + size, (t.height - size) // 2 + size))
    m = Image.new('L', (size * 4, size * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
    t.putalpha(m.resize((size, size), Image.LANCZOS)); return t

def shot_botanicals(bgk, names, labels, col):
    """ingredient circles float in one by one with thin labels"""
    pos = [(.34, .25), (.66, .47), (.34, .69)]
    def f(k, d):
        im = bg(bgk); n = len(names); per = d * .7 / n
        for i, (nm, lb) in enumerate(zip(names, labels)):
            a = ease((k - i * per) / .5)
            if a <= 0: continue
            cx, cy = pos[i][0] * W, pos[i][1] * H - (1 - a) * 60 + math.sin(k * 1.5 + i) * 8
            c = circle(nm, 470); c.putalpha(c.getchannel('A').point(lambda v: int(v * a)))
            sh = Image.new('RGBA', (520, 520), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((25, 40, 495, 510), fill=(0, 0, 0, int(70 * a)))
            im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)), (int(cx - 260), int(cy - 250)))
            im.alpha_composite(c, (int(cx - 235), int(cy - 235)))
            fnt = F(50, FMED); ImageDraw.Draw(im).text((cx, cy + 265), lb.upper(), font=fnt, fill=col + (int(255 * a),), anchor='mt')
        return im
    return f

def shot_lux_card(bgk, lines, col, size=96):
    def f(k, d):
        im = bg(bgk); n = len(lines)
        for i, l in enumerate(lines):
            a = ease((k - i * .35) / .5)
            light_text(im, [l], H / 2 - (n - 1) * size * .75 + i * size * 1.5, size, a, col, 10, FL if i == 0 else FMED)
        return im
    return f

# ---------- product detail shots (replace solo-ingredient pics) ----------
def shot_detail(bgk, prod, zoom, fx, fy, drift=(0, -40), punch=True):
    def f(k, d):
        im = bg(bgk); p = img(prod)
        z = zoom * (1.15 - .15 * ease(k / .2) if punch else 1.0 + .06 * k / d)
        sc = W / p.width * z
        px, py = fx * p.width * sc, fy * p.height * sc
        cx = W / 2 - px + p.width * sc / 2 + drift[0] * k / d
        cy = H / 2 - py + p.height * sc / 2 + drift[1] * k / d
        shadow_paste(im, p, cx, cy, sc)
        return im
    return f

def shot_lux_detail(bgk, prod, zoom, fx, fy, lines, col):
    det = shot_detail(bgk, prod, zoom, fx, fy, (0, -70), punch=False)
    def f(k, d):
        im = det(k, d)
        im.alpha_composite(Image.new('RGBA', (W, 520), (255, 255, 255, 170)), (0, 0))
        for i, l in enumerate(lines):
            light_text(im, [l], 150 + i * 105, 66, ease((k - .2 - i * .45) / .5), col, 6, FL if i else FMED)
        return im
    return f

EP = {'logo': (.52, .12), 'pen': (.83, .2), 'ingr': (.5, .82), 'name': (.53, .3), '600': (.5, .93)}
CP = {'logo': (.40, .12), 'pen': (.66, .15), 'ingr': (.37, .80), 'name': (.39, .27), '600': (.37, .93)}

E, C = 'energy_cut.png', 'calm_cut.png'
# crop images for circles (energy: beans, mint, tea ; calm: lavender, balm)
V = {}
# ----- A: PUNCH -----
for p in ('energy', 'calm'):
    e = p == 'energy'
    cut, bgk, acc, nm = (E, 'orange', GOLD, 'ENERGY') if e else (C, 'purple', LILAC, 'CALM')
    V[f'{p}_A'] = dict(bpm=120, flash='white', music='punch', shots=[
        (2, shot_text('black', ['DRAGGING', 'BY 3PM?'] if e else ['STRESSFUL', 'DAY?'], [WHITE, acc], 165)),
        (2, shot_text(bgk, ['MEET'], [WHITE], 200, )),
        (3, shot_hero(bgk, cut, 1.0 if e else .97, [nm], [WHITE], 180, 260, 1130)),
        (1, shot_card('e_logo.png' if e else 'c_logo.png', 'black', .62)),
        (1, shot_detail('black', cut, 2.6, *(EP if e else CP)['logo'])),
        (1, shot_detail(bgk, cut, 2.4, *(EP if e else CP)['pen'])),
        (1, shot_detail('black', cut, 2.6, *(EP if e else CP)['ingr'])),
        (4, shot_list(bgk, "WHAT'S INSIDE", ['Caffeine', 'Green Tea', 'Peppermint', 'Menthol', 'Vitamin B12'] if e else ['Lavender', 'Ashwagandha', 'L-Theanine', 'Lemon Balm'], acc, cut)),
        (1, shot_text('white', ['ZERO', 'NICOTINE'], [ORANGE if e else PURPLE, BLACK], 165)),
        (1, shot_text(bgk, ['NO', 'SMOKE'], [WHITE, BLACK], 190)),
        (1, shot_text('black', ['NO', 'BATTERIES'], [WHITE, acc], 165)),
        (2, shot_card('e_600.png' if e else 'c_600.png', bgk, .92)),
        (2, shot_hero('cream' if e else 'lilac', cut, .95 if e else .93, ['KEEP THE HABIT.', 'DROP THE NICOTINE.'] if e else ['SAME HABIT.', 'NONE OF THE JUNK.'], [BLACK, ORANGE if e else PURPLE], 88, 250, 1150, 6)),
        (5, shot_end(bgk, cut, .9, acc, f'{nm}  ·  AROMA DIFFUSER')),
    ])
# ----- B: STROBE -----
for p in ('energy', 'calm'):
    e = p == 'energy'
    cut, bgk, acc, base, nm = (E, 'orange', GOLD, ORANGE, 'ENERGY') if e else (C, 'purple', LILAC, PURPLE, 'CALM')
    V[f'{p}_B'] = dict(bpm=140, flash='invert', music='hard', shots=[
        (1, shot_word('NO', BLACK, WHITE)),
        (1, shot_word('NICOTINE', base, WHITE)),
        (1, shot_word('NO', BLACK, WHITE)),
        (1, shot_word('SMOKE', WHITE, base)),
        (1, shot_word('NO', BLACK, WHITE)),
        (1, shot_word('BATTERIES', acc, BLACK)),
        (2, shot_word('JUST', BLACK, acc)),
        (4, shot_slide(bgk, cut, .95, nm, (255, 255, 255))),
        *[(1, shot_detail(b_, cut, 2.7, *(EP if e else CP)[pt])) for b_, pt in (('black', 'logo'), (bgk, 'name'), ('black', 'pen'), (bgk, 'ingr'))],
        (4, shot_stack(['CAFFEINE', 'GREEN TEA', 'PEPPERMINT', 'VITAMIN B12'] if e else ['LAVENDER', 'ASHWAGANDHA', 'L-THEANINE', 'LEMON BALM'], BLACK, [WHITE, acc])),
        (2, shot_word('600', base, WHITE)),
        (2, shot_word('USES', BLACK, acc)),
        (2, shot_stack(['SAME HABIT.', 'NO NICOTINE.'], base, [WHITE, BLACK])),
        (6, shot_end(bgk, cut, .9, acc, f'{nm}  ·  AROMA DIFFUSER')),
    ])
# ----- C: CLEAN -----
for p in ('energy', 'calm'):
    e = p == 'energy'
    cut, acc, nm = (E, ORANGE, 'ENERGY') if e else (C, PURPLE, 'CALM')
    lbg = 'cream' if e else 'lilac'
    V[f'{p}_C'] = dict(bpm=100, flash='soft', music='soft', shots=[
        (4, shot_lux_card('white', ['the 3pm wall.' if e else 'long day.', 'you know the one.'], (40, 34, 30), 100)),
        (4, shot_lux('white', cut, .95 if e else .92, [nm], acc, 120, 300, 1150, 'AROMA DIFFUSER')),
        (6, shot_lux_detail('white', cut, 2.3, *(EP if e else CP)['ingr'], ['what\'s inside'] + (['caffeine · green tea', 'peppermint · menthol · B12'] if e else ['lavender · ashwagandha', 'l-theanine · lemon balm']), (40, 34, 30))),
        (4, shot_lux_card('white', ['zero nicotine.', 'zero smoke.', 'no batteries.'], (40, 34, 30), 100)),
        (3, shot_lux(lbg, cut, 1.0 if e else .97, ['600 USES'], (40, 34, 30), 96, 300, 1180)),
        (5, shot_end('white', cut, .85, acc, f'{nm}  ·  AROMA DIFFUSER', dark=False)),
    ])

# ----- B: STROBE, both products together -----
V['both_B'] = dict(bpm=140, flash='invert', music='hard', shots=[
    (1, shot_word('NO', BLACK, WHITE)),
    (1, shot_word('NICOTINE', ORANGE, WHITE)),
    (1, shot_word('NO', BLACK, WHITE)),
    (1, shot_word('SMOKE', PURPLE, WHITE)),
    (1, shot_word('NO', BLACK, WHITE)),
    (1, shot_word('BATTERIES', GOLD, BLACK)),
    (2, shot_word('JUST', BLACK, LILAC)),
    (4, shot_slide('orange', E, .95, 'ENERGY', WHITE)),
    (4, shot_slide('purple', C, .92, 'CALM', WHITE)),
    (1, shot_detail('black', E, 2.7, *EP['logo'])),
    (1, shot_detail('black', C, 2.7, *CP['logo'])),
    (1, shot_detail('orange', E, 2.5, *EP['pen'])),
    (1, shot_detail('purple', C, 2.5, *CP['pen'])),
    (4, shot_stack(['ENERGY', 'FOR THE DAY.', 'CALM', 'FOR THE NIGHT.'], BLACK, [GOLD, WHITE, LILAC, WHITE])),
    (2, shot_word('600', ORANGE, WHITE)),
    (2, shot_word('USES', PURPLE, WHITE)),
    (2, shot_stack(['SAME HABIT.', 'NO NICOTINE.'], BLACK, [GOLD, LILAC])),
    (6, shot_end('black', 'duo_cut.png', .52, GOLD, 'ENERGY  ·  CALM')),
])

def render(key):
    cfg = V[key]; beat = 60 / cfg['bpm']; shots = cfg['shots']
    out = f'{D}/v_{key}'; os.makedirs(out, exist_ok=True)
    for f_ in os.listdir(out): os.remove(f'{out}/{f_}')
    starts = []; t = 0
    for b, s in shots: starts.append((t, b * beat, s)); t += b * beat
    total = t; N = int(round(total * FPS)); cuts = [s for s, _, _ in starts]
    random.seed(1)
    for i in range(N):
        tt = i / FPS
        for s0, d, fn in starts:
            if s0 <= tt < s0 + d: k = tt - s0; break
        im = fn(k, d)
        since = tt - max(c for c in cuts if c <= tt + 1e-6)
        if cfg['flash'] == 'white':
            fl = max(0, 1 - since / .14)
            if fl > 0:
                im = rgb_split(im, 14 * fl); sh = int(10 * fl)
                im = ImageChops.offset(im, random.randint(-sh, sh), random.randint(-sh, sh))
                im.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(200 * fl ** 1.5))))
        elif cfg['flash'] == 'invert':
            if since < 1.5 / FPS:   # 1 frame invert on cut
                im = Image.merge('RGBA', (*ImageOps.invert(im.convert('RGB')).split(), im.getchannel('A')))
            fl = max(0, 1 - since / .12)
            if fl > 0:
                im = rgb_split(im, 22 * fl); z = 1 + .04 * fl
                im = im.resize((int(W * z), int(H * z))).crop((int((W * z - W) / 2), int((H * z - H) / 2), int((W * z - W) / 2) + W, int((H * z - H) / 2) + H))
        else:  # soft dip-to-white crossfade
            fl = max(0, 1 - since / .35) if since > 0 or tt > 0 else 0
            if fl > 0: im.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(255 * fl ** 2))))
        im.convert('RGB').save(f'{out}/f{i:04d}.jpg', quality=92)
    return total, cfg

if __name__ == '__main__':
    for k in sys.argv[1:]:
        tot, cfg = render(k); print(k, round(tot, 3), cfg['bpm'], cfg['music'], flush=True)
