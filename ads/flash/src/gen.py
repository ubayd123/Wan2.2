import sys, os, math, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
D = os.path.dirname(os.path.abspath(__file__))
FR = '/tmp/claude-0/s/980674709195/scratchpad/ad2/frames'
W, H, FPS, BPM = 1080, 1920, 30, 120
BEAT = 60 / BPM
FB = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
if not os.path.exists(FB): FB = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
FM = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
def F(s, p=FB): return ImageFont.truetype(p, s)
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
CACHE = {}
def img(name):
    if name not in CACHE:
        p = name if name.startswith('/') else f'{D}/{name}'
        CACHE[name] = Image.open(p).convert('RGBA')
    return CACHE[name]

ORANGE = (232, 118, 34); ORANGE2 = (150, 62, 10); GOLD = (255, 196, 40)
PURPLE = (138, 43, 226); PURPLE2 = (58, 16, 102); LILAC = (205, 160, 255)
WHITE = (255, 255, 255); BLACK = (10, 8, 8)

def bg_grad(c1, c2, glow=True):
    y = np.linspace(0, 1, H)[:, None, None]; x = np.linspace(-1, 1, W)[None, :, None]
    a = np.array(c1)[None, None]; b = np.array(c2)[None, None]
    r = np.sqrt(x ** 2 + ((y - .45) * 1.6) ** 2)
    m = np.clip(r / 1.3, 0, 1)
    out = a * (1 - m) + b * m
    return Image.fromarray(out.astype('uint8'), 'RGB').convert('RGBA')
BGS = {}
def bg(key):
    if key not in BGS:
        BGS[key] = {'orange': lambda: bg_grad(ORANGE, ORANGE2), 'purple': lambda: bg_grad(PURPLE, PURPLE2),
                    'black': lambda: bg_grad((40, 34, 30), BLACK), 'white': lambda: bg_grad((255, 255, 255), (225, 222, 218)),
                    'cream': lambda: bg_grad((255, 240, 220), (240, 200, 160)), 'lilac': lambda: bg_grad((240, 225, 255), (190, 160, 235))}[key]()
    return BGS[key].copy()

def paste_center(base, im, cx, cy, scale, rot=0):
    w, h = int(im.width * scale), int(im.height * scale)
    if w < 2 or h < 2: return
    t = im.resize((w, h), Image.LANCZOS)
    if rot: t = t.rotate(rot, Image.BICUBIC, expand=True)
    base.alpha_composite(t, (int(cx - t.width / 2), int(cy - t.height / 2)))

def cover(im, zoom=1.0, fx=.5, fy=.5):
    s = max(W / im.width, H / im.height) * zoom
    t = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x = int((t.width - W) * fx); y = int((t.height - H) * fy)
    return t.crop((x, y, x + W, y + H))

def shadow_paste(base, im, cx, cy, scale, rot=0, sh=True):
    if sh:
        w, h = int(im.width * scale), int(im.height * scale)
        a = im.getchannel('A').resize((w, h)).filter(ImageFilter.GaussianBlur(28))
        s = Image.new('RGBA', (w, h), (0, 0, 0, 0)); s.putalpha(a.point(lambda v: int(v * .55)))
        if rot: s = s.rotate(rot, Image.BICUBIC, expand=True)
        base.alpha_composite(s, (int(cx - s.width / 2 + 18), int(cy - s.height / 2 + 34)))
    paste_center(base, im, cx, cy, scale, rot)

def text_block(base, lines, cy, size, k, colors=None, stroke=0, box=None, slam=True):
    """lines: list of str; colors: list of rgb per line"""
    f = F(size); lh = int(size * 1.08)
    s = (1.6 - .6 * ease(k / .16)) if slam else 1
    lay = Image.new('RGBA', (W, len(lines) * lh + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i, t in enumerate(lines):
        c = (colors[i] if colors else WHITE)
        if box:
            tw = f.getlength(t); d.rounded_rectangle((W / 2 - tw / 2 - 34, 40 + i * lh - 6, W / 2 + tw / 2 + 34, 40 + i * lh + lh - 4), 22, fill=box)
        d.text((W / 2 + 6, 40 + i * lh + 8), t, font=f, fill=(0, 0, 0, 120), anchor='mt')
        d.text((W / 2, 40 + i * lh), t, font=f, fill=c + (255,), anchor='mt', stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
    if s != 1:
        lay = lay.resize((int(lay.width * s), int(lay.height * s)), Image.LANCZOS)
    a = ease(k / .08)
    if a < 1: lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(lay, (int(W / 2 - lay.width / 2), int(cy - lay.height / 2)))

def rgb_split(im, amt):
    if amt < 1: return im
    r, g, b, a = im.split()
    r = ImageChops.offset(r, int(amt), 0); b = ImageChops.offset(b, -int(amt), 0)
    return Image.merge('RGBA', (r, g, b, a))

def char_frame(idx):
    p = f'{FR}/f{idx:05d}.png'
    return Image.open(p).convert('RGBA')

# ---------- SHOT LIBRARY: each shot fn(base_frame_time k within shot, dur) -> Image ----------
def shot_text(bgk, lines, colors, size=150, prod=None, prod_scale=.0):
    def f(k, d):
        im = bg(bgk)
        if prod:
            shadow_paste(im, img(prod), W / 2, 1300, prod_scale * (1.08 - .08 * ease(k / .4)))
        text_block(im, lines, 560 if prod else H / 2, size, k, colors)
        return im
    return f

def shot_hero(bgk, prod, scale, lines=None, colors=None, size=120, ty=330, py=1080, rot0=-6):
    def f(k, d):
        im = bg(bgk)
        z = 1.18 - .18 * ease(k / .35) + .03 * k / d
        shadow_paste(im, img(prod), W / 2, py, scale * z, rot0 * (1 - ease(k / .4)))
        if lines: text_block(im, lines, ty, size, k, colors)
        return im
    return f

def shot_card(name, bgk, wfrac=.9):
    def f(k, d):
        im = bg(bgk); c = img(name); s = W * wfrac / c.width * (1.25 - .2 * ease(k / .3))
        shadow_paste(im, c, W / 2, H / 2, s, 4 * (1 - ease(k / .3)))
        return im
    return f

def shot_crop(name, lines=None, colors=None, size=120, ty=1560, fx=.5, fy=.5, box=(0, 0, 0, 150)):
    def f(k, d):
        im = cover(img(name), 1.25 - .15 * ease(k / d), fx, fy).convert('RGBA')
        if lines: text_block(im, lines, ty, size, k, colors, box=box)
        return im
    return f

def shot_char(idx, lines=None, colors=None, size=120, ty=330, zoom=1.0):
    def f(k, d):
        fr = char_frame(idx + int(k * 24) // 2 * 2)
        im = cover(fr, zoom * (1.12 - .1 * ease(k / .3))).convert('RGBA')
        if lines: text_block(im, lines, ty, size, k, colors, box=(0, 0, 0, 140))
        return im
    return f

def shot_list(bgk, header, items, col, prod=None):
    def f(k, d):
        im = bg(bgk)
        if prod: shadow_paste(im, img(prod), W * .5, 1500, .62, 0)
        text_block(im, [header], 250, 104, 99, [col], slam=False)
        n = len(items); per = d / n
        fnt = F(100)
        dd = ImageDraw.Draw(im)
        for i, it in enumerate(items):
            t0 = i * per
            if k >= t0:
                kk = k - t0; x = W / 2 + (1 - ease(kk / .18)) * 400
                a = int(255 * ease(kk / .12))
                dd.text((x + 5, 400 + i * 128 + 6), it, font=fnt, fill=(0, 0, 0, a // 2), anchor='mt')
                dd.text((x, 400 + i * 128), it, font=fnt, fill=WHITE + (a,), anchor='mt')
        return im
    return f

def shot_end(bgk, prod, scale, logo_col, line2):
    """Like the reel: product hero darkens, logo + handle fade in centre."""
    def f(k, d):
        im = bg(bgk)
        shadow_paste(im, img(prod), W / 2, 1050, scale * (1.0 + .04 * k / d))
        dim = ease((k - .4) / .6) * .62
        im.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * dim))))
        a = ease((k - .6) / .5)
        if a > 0:
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
            lotus = img('lotus.png'); s = 1.0 + .06 * math.sin(k * 2 * math.pi * .9)
            paste_center(lay, lotus, W / 2, 700, s)
            dl.text((W / 2, 900), 'ATOANY', font=F(110), fill=WHITE + (255,), anchor='mt')
            dl.text((W / 2, 1040), line2, font=F(58, FM), fill=logo_col + (255,), anchor='mt')
            p = 1 + .05 * math.sin(k * 2 * math.pi * 1.0)
            bw, bh = 640 * p, 140 * p; cy = 1330
            dl.rounded_rectangle((W / 2 - bw / 2, cy - bh / 2, W / 2 + bw / 2, cy + bh / 2), bh / 2, fill=logo_col + (255,))
            dl.text((W / 2, cy), 'LINK IN BIO', font=F(int(80 * p)), fill=BLACK + (255,), anchor='mm')
            dl.text((W / 2, 1520), 'Nicotine-free herbal aroma diffuser', font=F(34, FM), fill=(255, 255, 255, 210), anchor='mt')
            lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a)))
            im.alpha_composite(lay)
        return im
    return f

# ---------- VIDEO DEFINITIONS: list of (beats, shot) ----------
E_CUT, C_CUT = 'energy_cut.png', 'calm_cut.png'
VIDEOS = {
 'energy': [
  (2, shot_text('black', ['DRAGGING', 'BY 3PM?'], [WHITE, GOLD], 165)),
  (3, shot_char(350, ['MEET', 'ENERGY'], [WHITE, GOLD], 130, 1580)),
  (3, shot_hero('orange', E_CUT, 1.0, ['ENERGY'], [WHITE], 170, 260, 1130)),
  (1, shot_card('e_logo.png', 'black', .62)),
  (1, shot_crop('e_beans.png')),
  (1, shot_crop('e_mint.png')),
  (1, shot_crop('e_tea.png')),
  (4, shot_list('orange', 'WHAT\'S INSIDE', ['Caffeine', 'Green Tea', 'Peppermint', 'Menthol', 'Vitamin B12'], GOLD, E_CUT)),
  (1, shot_text('white', ['ZERO', 'NICOTINE'], [ORANGE, BLACK], 165)),
  (1, shot_text('orange', ['NO', 'SMOKE'], [WHITE, BLACK], 190)),
  (1, shot_text('black', ['NO', 'BATTERIES'], [WHITE, GOLD], 165)),
  (2, shot_card('e_600.png', 'orange', .92)),
  (2, shot_hero('cream', E_CUT, .95, ['KEEP THE HABIT.', 'DROP THE NICOTINE.'], [BLACK, ORANGE], 88, 250, 1150, 6)),
  (5, shot_end('orange', E_CUT, .95, GOLD, 'ENERGY  ·  AROMA DIFFUSER')),
 ],
 'calm': [
  (2, shot_text('black', ['STRESSFUL', 'DAY?'], [WHITE, LILAC], 165)),
  (3, shot_char(240, ['MEET', 'CALM'], [WHITE, LILAC], 130, 1580)),
  (3, shot_hero('purple', C_CUT, .97, ['CALM'], [WHITE], 190, 260, 1130)),
  (1, shot_card('c_logo.png', 'black', .62)),
  (1, shot_crop('c_lav.png')),
  (1, shot_crop('c_balm.png')),
  (1, shot_card('c_pens.png', 'lilac', .5)),
  (4, shot_list('purple', 'WHAT\'S INSIDE', ['Lavender', 'Ashwagandha', 'L-Theanine', 'Lemon Balm'], LILAC, C_CUT)),
  (1, shot_text('white', ['ZERO', 'NICOTINE'], [PURPLE, BLACK], 165)),
  (1, shot_text('purple', ['NO', 'SMOKE'], [WHITE, BLACK], 190)),
  (1, shot_text('black', ['NO', 'BATTERIES'], [WHITE, LILAC], 165)),
  (2, shot_card('c_600.png', 'purple', .92)),
  (2, shot_hero('lilac', C_CUT, .93, ['SAME HABIT.', 'NONE OF THE JUNK.'], [BLACK, PURPLE], 92, 250, 1150, 6)),
  (5, shot_end('purple', C_CUT, .9, LILAC, 'CALM  ·  AROMA DIFFUSER')),
 ],
 'duo': [
  (2, shot_text('black', ['ONE FOR', 'THE DAY.'], [WHITE, GOLD], 150)),
  (2, shot_text('black', ['ONE FOR', 'THE EVENING.'], [WHITE, LILAC], 150)),
  (3, shot_char(40, ['ENERGY', '+ CALM'], [GOLD, LILAC], 130, 1580)),
  (2, shot_hero('orange', E_CUT, 1.0, ['ENERGY'], [WHITE], 170, 260, 1130)),
  (2, shot_hero('purple', C_CUT, .97, ['CALM'], [WHITE], 190, 260, 1130)),
  (1, shot_crop('e_beans.png')),
  (1, shot_crop('c_lav.png')),
  (1, shot_crop('e_mint.png')),
  (1, shot_crop('c_balm.png')),
  (1, shot_text('white', ['ZERO', 'NICOTINE'], [ORANGE, PURPLE], 165)),
  (1, shot_text('black', ['NO', 'SMOKE'], [GOLD, LILAC], 190)),
  (1, shot_text('white', ['NO', 'BATTERIES'], [PURPLE, ORANGE], 165)),
  (1, shot_text('black', ['600 USES', 'EACH'], [GOLD, LILAC], 165)),
  (2, shot_text('cream', ['GET THE', '2-PACK DUO'], [BLACK, PURPLE], 150)),
  (5, shot_end('black', 'duo_cut.png', .52, GOLD, 'ENERGY  ·  CALM  ·  2-PACK DUO')),
 ],
}

def render(name):
    shots = VIDEOS[name]; out = f'{D}/out_{name}'; os.makedirs(out, exist_ok=True)
    total = sum(b for b, _ in shots) * BEAT; N = int(round(total * FPS))
    starts = []; t = 0
    for b, s in shots: starts.append((t, b * BEAT, s)); t += b * BEAT
    cuts = [s for s, _, _ in starts]
    random.seed(1)
    for i in range(N):
        tt = i / FPS
        for s0, d, fn in starts:
            if s0 <= tt < s0 + d: k = tt - s0; break
        im = fn(k, d)
        # beat punch + flash on cuts (max ~2 flashes/sec)
        since = tt - max(c for c in cuts if c <= tt + 1e-6)
        fl = max(0, 1 - since / .14)
        if fl > 0:
            im = rgb_split(im, 14 * fl)
            sh = int(10 * fl); im = ImageChops.offset(im, random.randint(-sh, sh), random.randint(-sh, sh))
            im.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(200 * fl ** 1.5))))
        im.convert('RGB').save(f'{out}/f{i:04d}.jpg', quality=92)
    return total

if __name__ == '__main__':
    for n in sys.argv[1:]:
        dur = render(n); print(n, dur, flush=True)
