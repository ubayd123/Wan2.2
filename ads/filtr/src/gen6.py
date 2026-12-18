"""filtr viral batch: ideas 01,03,04,05,06,07,08,09,10 x hooks A/B/C. Both pens drop at the end of every video."""
import sys, os, math, random, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance
import gen4 as G
from gen4 import (W, H, FPS, F, FB, FXB, FM, FL, ease, eio, eio5, bg, img, glow, shadow, TRANS,
                  DG, DG2, OFF, MINT, ORANGE, GOLD, PURPLE, LILAC, MINTL, LILACL, PEACH, WHITE)
from gen5 import t_flip, t_doors, t_fade
D = G.D
RED = (238, 74, 60); TEAL = (30, 118, 100); GREY = (104, 122, 116); ARROW = (120, 150, 142)
E, C = 'pen_energy.png', 'pen_calm.png'
TR = dict(TRANS, flip=t_flip, doors=t_doors, fade=t_fade)

def ebk(x):
    x = max(0., min(1., x)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def ex_all(*fs):
    def ex(lay, k, d):
        for f in fs: f(lay, k, d)
    return ex

# ====================== text engine ======================
def parse(text):
    out = []; state = 0
    for w in text.split():
        if w == '/': out.append(('/', 0)); continue
        st = state
        if w[0] in '*^': st = 1 if w[0] == '*' else 2; w = w[1:]
        end = False
        if w and w[-1] in '*^': w = w[:-1]; end = True
        out.append((w, st)); state = 0 if end else st
    return out
_LC = {}
def layout(text, size, maxw, path):
    key = (text, size, int(maxw), path)
    if key in _LC: return _LC[key]
    f = F(size, path); sp = f.getlength(' ')
    lines = [[]]; cur = 0
    for w, st in parse(text):
        if w == '/':
            if lines[-1]: lines.append([]); cur = 0
            continue
        wl = f.getlength(w)
        if lines[-1] and cur + sp + wl > maxw: lines.append([]); cur = 0
        cur += (sp if lines[-1] else 0) + wl
        lines[-1].append((w, st, wl))
    lines = [l for l in lines if l]
    _LC[key] = (lines, sp); return lines, sp
_AC = {}
def autosize(text, maxw, maxlines, smax, smin=34, path=FB):
    key = (text, int(maxw), maxlines, smax, path)
    if key in _AC: return _AC[key]
    s = smax
    while True:
        L, sp = layout(text, s, maxw, path)
        ok = len(L) <= maxlines and all(sum(x[2] for x in l) + sp * (len(l) - 1) <= maxw + 1 for l in L)
        if ok or s <= smin: break
        s -= 4
    _AC[key] = (s, L, sp); return s, L, sp

def autolines(text, maxlines):
    if maxlines: return maxlines
    return text.split().count('/') + 1 if '/' in text.split() else 5
def block(lay, text, cy, smax, cols, maxw=W * .8, maxlines=None, path=FB, gap=1.08, cx=W / 2, align='c', x0=None,
          reveal=None, k=0., alpha=1.):
    s, L, sp = autosize(text, maxw, autolines(text, maxlines), smax, 34, path)
    f = F(s, path); lh = s * gap; y = cy - lh * len(L) / 2
    d = ImageDraw.Draw(lay); idx = 0
    for li, line in enumerate(L):
        lw = sum(x[2] for x in line) + sp * (len(line) - 1)
        x = cx - lw / 2 if align == 'c' else x0
        for w, st, wl in line:
            a = alpha; dy = 0
            if reveal:
                kind, t0, iv = reveal
                e = ease((k - t0 - (idx if kind == 'words' else li) * iv) / .16); a *= e; dy = (1 - e) * 22
            if a > .01:
                d.text((x, y + dy), w, font=f, fill=cols[st] + (int(255 * min(1, a)),), anchor='la')
            x += wl + sp; idx += 1
        y += lh
    return s, lh * len(L)
def bheight(text, smax, maxw=W * .8, maxlines=None, path=FB, gap=1.08):
    s, L, sp = autosize(text, maxw, autolines(text, maxlines), smax, 34, path); return s * gap * len(L)
def nwords(text): return len([w for w, _ in parse(text) if w != '/'])

def zoom_layer(lay, z, cx=W / 2, cy=H / 2):
    if abs(z - 1) < .002: return lay
    w, h = int(W * z), int(H * z); t = lay.resize((w, h), Image.BICUBIC)
    ox = int(cx * z - cx); oy = int(cy * z - cy)
    return t.crop((ox, oy, ox + W, oy + H))
def BG(bgc): return bgc if callable(bgc) else (lambda k: bg(bgc))

# ====================== generic pages ======================
def hook(bgc, text, smax=130, cols=(OFF, MINT, LILAC), label=None, lcol=None, cy=None, extra=None, shake=False,
         maxlines=None, path=FB, evs=None):
    """frame 0 = fully readable hook; punch-settle zoom + optional buzz shake"""
    bgf = BG(bgc)
    def f(k, d):
        im = bgf(k); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        if extra: extra(lay, k, d)
        yc = cy or H * .46
        if label:
            h = bheight(text, smax, maxlines=maxlines, path=path)
            ImageDraw.Draw(lay).text((W / 2, yc - h / 2 - 34), label, font=F(66, FXB), fill=(lcol or cols[1]) + (255,), anchor='ms')
        block(lay, text, yc, smax, cols, maxlines=maxlines, path=path)
        lay = zoom_layer(lay, 1 + .05 * (1 - ease(k / .32)))
        if shake and k < .45:
            dx = int(16 * (1 - k / .45) * math.sin(k * 95)); lay = ImageChops.offset(lay, dx, 0)
        im.alpha_composite(lay); return im
    f.events = lambda s0, d: [(s0, 'hit', None)] + ([(s0, 'buzz', None)] if shake else []) + (evs(s0, d) if evs else [])
    return f

def say(bgc, text, smax=120, cols=(OFF, MINT, LILAC), mode='words', cy=None, extra=None, maxlines=None, path=FB,
        label=None, lcol=None, iv=None):
    bgf = BG(bgc); nw = nwords(text)
    def ivv(d): return iv or min(.13, d * .42 / max(1, nw))
    def f(k, d):
        im = bgf(k); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        if extra: extra(lay, k, d)
        yc = cy or H * .46
        if label:
            h = bheight(text, smax, maxlines=maxlines, path=path)
            ImageDraw.Draw(lay).text((W / 2, yc - h / 2 - 34), label, font=F(60, FXB), fill=(lcol or cols[1]) + (int(255 * ease(k / .2)),), anchor='ms')
        if mode == 'words': block(lay, text, yc, smax, cols, maxlines=maxlines, path=path, reveal=('words', .05, ivv(d)), k=k)
        elif mode == 'lines': block(lay, text, yc, smax, cols, maxlines=maxlines, path=path, reveal=('lines', .05, iv or .3), k=k)
        else: block(lay, text, yc, smax, cols, maxlines=maxlines, path=path)
        lay = zoom_layer(lay, 1.03 - .03 * eio(k / max(d, .01)))
        im.alpha_composite(lay); return im
    f.events = lambda s0, d: ([(s0 + .05 + i * ivv(d), 'wpop', None) for i in range(nw)] if mode == 'words' else [])
    return f

# ====================== icons / extras ======================
def battery(dl, cx, cy, w, level, fillc, outc=OFF, a=1., strike=False):
    h = w * .5; x0 = cx - w / 2 - w * .04; y0 = cy - h / 2; A = int(255 * a)
    dl.rounded_rectangle((x0, y0, x0 + w, y0 + h), h * .24, outline=outc + (A,), width=max(3, int(w * .055)))
    dl.rounded_rectangle((x0 + w + w * .02, cy - h * .2, x0 + w + w * .09, cy + h * .2), w * .025, fill=outc + (A,))
    p = w * .09
    if level > 0: dl.rounded_rectangle((x0 + p, y0 + p, x0 + p + max(w * .05, (w - 2 * p) * level), y0 + h - p), h * .1, fill=fillc + (A,))
    if strike: dl.line((x0 - w * .1, y0 + h + w * .1, x0 + w + w * .18, y0 - w * .1), fill=RED + (A,), width=max(5, int(w * .075)))
def bat_extra(level, cy=560, w=240, blink=True, fillc=RED, strike=False, label=None):
    def ex(lay, k, d):
        a = 1. if (not blink or (k % .7) < .46) else .28
        dl = ImageDraw.Draw(lay); battery(dl, W / 2, cy, w, level, fillc, OFF, a, strike)
        if label: dl.text((W / 2, cy + w * .38), label, font=F(int(w * .3), FB), fill=fillc + (int(255 * a),), anchor='ma')
    return ex
def warn(dl, cx, cy, s, col):
    dl.polygon([(cx, cy - s * .55), (cx + s * .62, cy + s * .48), (cx - s * .62, cy + s * .48)], fill=col + (255,))
    dl.text((cx, cy + s * .36), '!', font=F(int(s * .62), FB), fill=DG2 + (255,), anchor='ms')
def alert_extra(title, sub):
    def ex(lay, k, d):
        dl = ImageDraw.Draw(lay); x0, y0, x1, y1 = 60, 250, 1020, 445
        dl.rounded_rectangle((x0, y0, x1, y1), 46, fill=(46, 52, 50, 248))
        warn(dl, x0 + 100, (y0 + y1) / 2 + 4, 96, ORANGE)
        dl.text((x0 + 190, y0 + 50), title, font=F(54, FXB), fill=OFF + (255,), anchor='la')
        dl.text((x0 + 190, y0 + 122), sub, font=F(38, FM), fill=(196, 206, 202, 255), anchor='la')
        dl.text((x1 - 46, y0 + 56), 'now', font=F(32, FM), fill=(160, 172, 168, 255), anchor='ra')
    return ex
def arrow_extra(cy=1400, col=MINT):
    def ex(lay, k, d):
        dl = ImageDraw.Draw(lay); y = cy + 12 * math.sin(k * 7)
        dl.rectangle((W / 2 - 15, y - 90, W / 2 + 15, y + 4), fill=col + (255,))
        dl.polygon([(W / 2 - 58, y), (W / 2 + 58, y), (W / 2, y + 66)], fill=col + (255,))
    return ex
def subtitle(text, y, col=OFF, size=48, path=FM):
    def ex(lay, k, d): ImageDraw.Draw(lay).text((W / 2, y), text, font=F(size, path), fill=col + (235,), anchor='mm')
    return ex

# ====================== ending: both pens + filtr header + comment prompt ======================
FLOOR, PHT = 1590, 840
def pen_img(fn, scale, sy=1., sx=1., rot=0.):
    p = img(fn); t = p.resize((max(2, int(p.width * scale * sx)), max(2, int(p.height * scale * sy))), Image.LANCZOS)
    return t.rotate(rot, Image.BICUBIC, expand=True) if abs(rot) > .05 else t
def header2(im, k0, ink=OFF, name_col=MINT, logo='logo_light.png'):
    a = ease(k0 / .45)
    if a <= 0: return
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); dy = (1 - a) * 26
    lg = img(logo); s = 430 / lg.width; t = lg.resize((430, int(lg.height * s)), Image.LANCZOS)
    lay.alpha_composite(t, (int(W / 2 - 215), int(205 + dy)))
    dl.text((W / 2, 418 + dy), 'ENERGY  ·  CALM', font=F(60, FXB), fill=name_col + (255,), anchor='ma')
    dl.text((W / 2, 496 + dy), 'Nicotine-free herbal aroma diffuser', font=F(36, FM), fill=ink + (235,), anchor='ma')
    dl.text((W / 2, 542 + dy), 'Not a stop-smoking product', font=F(27, FM), fill=ink + (175,), anchor='ma')
    lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a))); im.alpha_composite(lay)
def pill(im, k0, text, fill=MINT, tc=DG2, cy=642):
    if k0 <= 0 or not text: return
    s = max(.05, ebk(k0 / .38)); a = ease(k0 / .2)
    f = F(40, FXB); tw = int(f.getlength(text) + 80); h = 82
    p = Image.new('RGBA', (tw + 4, h + 4), (0, 0, 0, 0)); dp = ImageDraw.Draw(p)
    dp.rounded_rectangle((2, 2, tw + 2, h + 2), h / 2, fill=fill + (255,))
    dp.text(((tw + 4) / 2, (h + 4) / 2 + 2), text, font=f, fill=tc + (255,), anchor='mm')
    if abs(s - 1) > .01: p = p.resize((max(2, int(p.width * s)), max(2, int(p.height * s))), Image.BICUBIC)
    p.putalpha(p.getchannel('A').point(lambda v: int(v * a)))
    im.alpha_composite(p, (int(W / 2 - p.width / 2), int(cy - p.height / 2)))
def sunmoon_bg():
    x = np.linspace(0, 1, W)[None, :, None]; y = np.linspace(0, 1, H)[:, None, None]
    a = np.array(ORANGE, float) * .55; b = np.array(PURPLE, float) * .45
    arr = (a * (1 - x) + b * x) * (1 - .35 * y)
    im = Image.fromarray(np.broadcast_to(arr, (H, W, 3)).astype('uint8'), 'RGB').convert('RGBA')
    g = Image.new('RGBA', (W, H)); dg = ImageDraw.Draw(g)
    dg.ellipse((W * .38 - 260, 1000 - 260, W * .38 + 260, 1000 + 260), fill=(255, 200, 90, 110))
    dg.ellipse((W * .62 - 200, 900 - 200, W * .62 + 200, 900 + 200), fill=(235, 230, 255, 80))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(60))); return im

LAND = {'centre': .5, 'firework': .5, 'sunmoon': .5, 'roll': 1.15, 'catch': 1.4, 'spin': .62}
DELAY = {'centre': .15, 'firework': .22, 'sunmoon': .22, 'roll': 0., 'catch': .18, 'spin': .2}
def end_pens(kind='centre', prompt=None, bgc=DG, bgfn=None, ink=OFF, name_col=MINT, logo='logo_light.png', pfill=MINT, ptc=DG2):
    rnd = random.Random(11)
    burst = [(rnd.uniform(0, 6.283), rnd.uniform(280, 600), rnd.choice([GOLD, MINT, ORANGE, LILAC, OFF]), rnd.uniform(5, 11)) for _ in range(70)]
    pens = [(E, .38, 0., -1), (C, .62, DELAY[kind], 1)]
    last = DELAY[kind] + LAND[kind]; cache = {}
    def base(k):
        if bgfn: return bgfn(k)
        if 'b' not in cache:
            if kind == 'sunmoon': cache['b'] = sunmoon_bg()
            else: b = bg(bgc); glow(b, bgc); cache['b'] = b
        return cache['b'].copy()
    def f(k, d):
        im = base(k); dr = ImageDraw.Draw(im)
        for fn, xf, dl_, side in pens:
            t = k - dl_; cx = W * xf
            if t < 0: continue
            p0 = img(fn); sc = PHT / p0.height
            if kind in ('centre', 'firework', 'sunmoon', 'spin'):
                lift, sy, rot, _ = G.drop_state('spin' if kind == 'spin' else 'gravity', t)
                shadow(im, cx, FLOOR, p0.width * sc * 1.9, min(1, 1 - lift / 1700) ** 2)
                pi = pen_img(fn, sc, sy, 1 + (1 - sy) * .6, rot)
                ccy = FLOOR - lift - PHT * sy / 2
                im.alpha_composite(pi, (int(cx - pi.width / 2), int(ccy - pi.height / 2)))
                u = t - .5
                if kind == 'firework' and 0 < u < 1.4:
                    for ang, sp, col, r in burst:
                        px = cx + math.cos(ang) * sp * ease(u); py = FLOOR - 560 + math.sin(ang) * sp * ease(u) + 260 * u * u
                        al = int(255 * max(0, 1 - u / 1.4)); rr = r * (1 - u / 2)
                        dr.ellipse((px - rr, py - rr, px + rr, py + rr), fill=col + (al,))
            elif kind == 'roll':
                ph1 = .75
                if t < ph1:
                    e = ease(t / ph1); x = cx + side * (1 - e) * (W * .75); ang = 90; bob = abs(math.sin(t * 18)) * 10 * (1 - e)
                else:
                    x = cx; ang = 90 * (1 - ebk((t - ph1) / .4)); bob = 0
                p = pen_img(fn, sc); th = math.radians(ang)
                half = (p.height / 2) * abs(math.cos(th)) + (p.width / 2) * abs(math.sin(th))
                r_ = p.rotate(ang * side, Image.BICUBIC, expand=True)
                shadow(im, x, FLOOR, max(p.width * 1.9, 2 * half * abs(math.sin(th)) * 1.1), 1)
                im.alpha_composite(r_, (int(x - r_.width / 2), int(FLOOR - bob - half - r_.height / 2)))
            elif kind == 'catch':
                tf = 1.4; hov = 40
                lift = hov + (1700 - hov) * (1 - ease(t / tf) ** .9) if t < tf else hov + 14 * math.sin((t - tf) * 2.6 + side)
                rot = 3 * side * math.sin(t * 1.7)
                shadow(im, cx, FLOOR, p0.width * sc * 1.9, .55 * min(1, 1 - lift / 1700) ** 2)
                pi = pen_img(fn, sc, rot=rot); ccy = FLOOR - lift - PHT / 2
                im.alpha_composite(pi, (int(cx - pi.width / 2), int(ccy - pi.height / 2)))
        if kind == 'spin':
            u = k - last
            if 0 < u < .18: im.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(160 * (1 - u / .18)))))
        header2(im, k - last - .1, ink, name_col, logo)
        pill(im, k - last - .5, prompt, pfill, ptc)
        return im
    def evs(s0, d):
        e = [(s0 + dl_ + LAND[kind], 'shimmer' if kind == 'catch' else 'land', None) for _, _, dl_, _ in pens]
        if kind == 'firework': e += [(s0 + dl_ + .55, 'firework', None) for _, _, dl_, _ in pens]
        if prompt: e.append((s0 + last + .5, 'pop', None))
        return e
    f.events = evs
    return f

# ====================== 01 VAPE DIED ======================
def flat_page():
    def f(k, d):
        im = Image.new('RGBA', (W, H), (5, 8, 7, 255))
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); cy = 1000
        P = [(0, cy)]
        for bx in (W * .28, W * .6):
            P += [(bx - 50, cy), (bx - 28, cy - 40), (bx - 10, cy + 50), (bx + 12, cy - 230), (bx + 36, cy + 95), (bx + 56, cy - 20), (bx + 75, cy)]
        P.append((W, cy)); prog = min(1, k / 1.0) * W; pts = [P[0]]
        for i in range(1, len(P)):
            if P[i][0] <= prog: pts.append(P[i])
            else:
                a, b = P[i - 1], P[i]; t = (prog - a[0]) / max(1e-6, b[0] - a[0]); pts.append((prog, a[1] + (b[1] - a[1]) * t)); break
        if len(pts) > 1:
            dl.line(pts, fill=MINT + (255,), width=9, joint='curve')
            hx, hy = pts[-1]; dl.ellipse((hx - 14, hy - 14, hx + 14, hy + 14), fill=(225, 255, 246, 255))
        g = lay.resize((W // 3, H // 3)).filter(ImageFilter.GaussianBlur(6)).resize((W, H))
        im.alpha_composite(g); im.alpha_composite(g); im.alpha_composite(lay)
        a = 1. if (k % .5) < .32 else .3
        ImageDraw.Draw(im).text((W / 2, 560), '0%', font=F(190), fill=RED + (int(255 * a),), anchor='mm')
        t0 = 1.05
        if k > t0:
            u = k - t0
            if u >= .3: return Image.new('RGBA', (W, H), (0, 0, 0, 255))
            if u < .16: sy, sx = max(.006, 1 - eio(u / .16)), 1.
            else: sy, sx = .006, max(.004, 1 - eio((u - .16) / .14))
            w, h = max(2, int(W * sx)), max(2, int(H * sy)); t = im.resize((w, h), Image.BILINEAR)
            t = ImageEnhance.Brightness(t.convert('RGB')).enhance(1 + 2.2 * (1 - sy)).convert('RGBA')
            if sy < .2: t.alpha_composite(Image.new('RGBA', t.size, (235, 255, 250, int(255 * (1 - sy / .2)))))
            o = Image.new('RGBA', (W, H), (0, 0, 0, 255)); o.paste(t, ((W - w) // 2, (H - h) // 2))
            if u >= .16: ImageDraw.Draw(o).rectangle(((W - w) // 2, H // 2 - 3, (W + w) // 2, H // 2 + 3), fill=(235, 255, 250, 255))
            return o
        return im
    f.events = lambda s0, d: [(s0 + .29, 'beep', None), (s0 + .61, 'beep', None), (s0 + .72, 'flat', .33), (s0 + 1.05, 'crt', None)]
    return f

def idea_01(v):
    cols = (OFF, RED, MINT)
    hk = {
        'A': hook(DG2, "WHERE WERE / YOU WHEN / *YOURS DIED?*", 124, cols, extra=alert_extra('VAPE BATTERY: 0%', 'Connect a charger.'), cy=1010, shake=True),
        'B': hook(DG2, "NAME A / *WORSE PLACE* / FOR YOUR VAPE / TO DIE", 120, cols, extra=ex_all(bat_extra(.06, cy=470, w=230, label='1%'), arrow_extra(1420)), cy=960, shake=True),
        'C': hook(DG2, "THE *1% VAPE / PANIC* / IS REAL.", 140, cols, extra=bat_extra(.06, cy=560, w=380, label='1%'), cy=1170, shake=True),
    }[v]
    shots = [(4, hk, None),
             (2, say(DG2, "LAST TRAIN / *HOME.*", 140, cols, extra=bat_extra(.06, cy=560, w=200, label='1%'), cy=1000), 'swipeup'),
             (2, say(DG, "MIDDLE OF / A *NIGHT OUT.*", 140, cols, extra=bat_extra(.06, cy=560, w=200, label='1%'), cy=1000), 'swipeup'),
             (3, say(DG2, "CHARGER: / AT HOME. / *OBVIOUSLY.*", 124, cols, extra=bat_extra(0, cy=540, w=200, label='0%'), cy=1010), 'swipeup'),
             (3, flat_page(), None),
             (3, say(DG2, "IMAGINE / NEVER SEEING / *1%* AGAIN.", 130, (OFF, RED, MINT), extra=bat_extra(0, cy=560, w=240, blink=False, strike=True), cy=1030), 'fade'),
             (3, say(OFF, "NO BATTERY. / NO CHARGING. / *ZERO NICOTINE.*", 128, (DG2, ORANGE, PURPLE)), 'sweep'),
             (8, end_pens('centre', 'WHERE DID YOURS DIE? ↓'), 'circle')]
    return dict(bpm=120, td=.32, style='drive', root=57, prog=0, shots=shots)

# ====================== 03 BREATH TEST ======================
BCY = 1150
def ring_extra(num='7'):
    def ex(lay, k, d):
        dl = ImageDraw.Draw(lay); r = 170
        dl.ellipse((W / 2 - 440, BCY - 440, W / 2 + 440, BCY + 440), outline=TEAL + (70,), width=14)
        dl.ellipse((W / 2 - r, BCY - r, W / 2 + r, BCY + r), fill=MINT + (235,))
        dl.text((W / 2, BCY), num, font=F(200), fill=DG2 + (255,), anchor='mm')
    return ex
def breath_page():
    T_IN0, T_IN1, T_H1, T_OUT1 = 1.0, 3.6, 5.0, 7.0
    cues = [(0, 'HAND TO / YOUR MOUTH.'), (T_IN0, 'BREATHE IN… / SLOWLY.'), (T_IN1, 'HOLD.'), (T_H1, 'AND OUT.'), (T_OUT1, 'NICE.')]
    def f(k, d):
        im = bg(MINTL)
        if k < T_IN0: r = 170
        elif k < T_IN1: r = 170 + 230 * eio((k - T_IN0) / (T_IN1 - T_IN0))
        elif k < T_H1: r = 400 + 5 * math.sin((k - T_IN1) * 9)
        elif k < T_OUT1: r = 400 - 230 * eio((k - T_H1) / (T_OUT1 - T_H1))
        else: r = 170
        g = Image.new('RGBA', (W // 4, H // 4), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse((W / 8 - r / 4 * 1.25, BCY / 4 - r / 4 * 1.25, W / 8 + r / 4 * 1.25, BCY / 4 + r / 4 * 1.25), fill=TEAL + (50,))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BILINEAR))
        dl = ImageDraw.Draw(im)
        dl.ellipse((W / 2 - 440, BCY - 440, W / 2 + 440, BCY + 440), outline=TEAL + (70,), width=14)
        pr = min(1, k / 7.0)
        if pr > 0: dl.arc((W / 2 - 440, BCY - 440, W / 2 + 440, BCY + 440), -90, -90 + 360 * pr, fill=TEAL + (255,), width=14)
        dl.ellipse((W / 2 - r, BCY - r, W / 2 + r, BCY + r), fill=MINT + (235,))
        n = max(0, 7 - int(k))
        dl.text((W / 2, BCY), str(n), font=F(200), fill=DG2 + (255,), anchor='mm')
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        for i, (t0, txt) in enumerate(cues):
            t1 = cues[i + 1][0] if i + 1 < len(cues) else 99
            a = (1 if i == 0 else ease((k - t0) / .25)) * (1 - ease((k - t1) / .2))
            if a > .01: block(lay, txt, 420, 104, (DG2, TEAL, PURPLE), maxlines=2, alpha=a)
        im.alpha_composite(lay); return im
    f.events = lambda s0, d: [(s0 + i, 'tick', None) for i in range(1, 8)] + [(s0 + T_IN0, 'inhale', T_IN1 - T_IN0 + .3), (s0 + T_H1, 'exhale', T_OUT1 - T_H1 + .2)]
    return f
def idea_03(v):
    cols = (DG2, TEAL, PURPLE)
    hk = {'A': hook(MINTL, "DO THIS / WITH ME. / *7 SECONDS.*", 110, cols, extra=ring_extra(), cy=470),
          'B': hook(MINTL, "YOU'LL FEEL / THIS IN / *7 SECONDS.*", 110, cols, extra=ring_extra(), cy=470),
          'C': hook(MINTL, "TRY THIS / *BEFORE* / YOU SCROLL.", 110, cols, extra=ring_extra(), cy=470)}[v]
    shots = [(3, hk, None),
             (10, breath_page(), 'fade'),
             (2, say(OFF, "FELT GOOD, / *DIDN'T IT?*", 140, cols), 'blur'),
             (4, say(MINTL, "THAT'S WHAT / YOU MISS. / NOT THE / NICOTINE. / *THE BREATH.*", 118, cols), 'blur'),
             (6, end_pens('catch', 'TAG SOMEONE WHO NEEDS THIS', bgc=OFF, ink=DG2, name_col=TEAL, logo='logo_dark.png', pfill=DG2, ptc=OFF), 'circle')]
    return dict(bpm=80, td=.45, style='soft', root=52, prog=1, shots=shots)

# ====================== 04 UNPOPULAR OPINION ======================
def idea_04(v):
    cols = (OFF, MINT, LILAC)
    hk = {'A': hook(DG2, "YOU NEVER / EVEN *LIKED* / VAPING.", 150, cols, label='UNPOPULAR OPINION:', cy=980),
          'B': hook(DG2, "IT WAS / NEVER ABOUT / *THE VAPE.*", 150, cols, label='HOT TAKE:', cy=980),
          'C': hook(DG2, "NOBODY / WANTS TO / *ADMIT THIS* / ABOUT VAPING.", 134, cols, cy=960)}[v]
    shots = [(4, hk, None),
             (3, say(ORANGE, "YOU LIKED / *THE BREAK.*", 160, (WHITE, DG2, DG2)), 'split'),
             (3, say(DG2, "THE EXCUSE / TO *STEP / OUTSIDE.*", 145, cols), 'swipeup'),
             (4, say(MINT, "*30 SECONDS* / THAT WERE / JUST YOURS.", 150, (DG2, PURPLE, ORANGE)), 'sweep'),
             (3, say(DG2, "KEEP THE / *30 SECONDS.*", 160, cols), 'zoom'),
             (3, say(OFF, "LOSE THE / *NICOTINE.*", 170, (DG2, ORANGE, PURPLE)), 'swipe'),
             (8, end_pens('centre', 'AGREE OR NAH? ↓'), 'circle')]
    return dict(bpm=112, td=.34, style='drive', root=55, prog=2, shots=shots)

# ====================== 05 SMOKING AREA (neon) ======================
_BK = {}
def bokeh_bg(k, dim=1.):
    if 'b' not in _BK:
        rnd = random.Random(5); BW, BH = int(W * 1.25), int(H * 1.25)
        y = np.linspace(0, 1, BH)[:, None, None]
        arr = np.array([16, 22, 24.]) * (1 - y) + np.array([5, 7, 8.]) * y
        im = Image.fromarray(np.broadcast_to(arr, (BH, BW, 3)).astype('uint8'), 'RGB').convert('RGBA')
        lay = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        cols = [(255, 170, 90), (255, 110, 150), (168, 213, 203), (190, 150, 255), (255, 214, 140)]
        for i in range(44):
            x, yy = rnd.uniform(0, BW), rnd.uniform(0, BH * .85); r = rnd.uniform(40, 170)
            dl.ellipse((x - r, yy - r, x + r, yy + r), fill=rnd.choice(cols) + (rnd.randint(45, 105),))
            dl.ellipse((x - r * .8, yy - r * .8, x + r * .8, yy + r * .8), fill=rnd.choice(cols) + (rnd.randint(8, 22),))
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(22)))
        yy = np.linspace(0, 1, BH)[:, None]; band = np.exp(-((yy - .47) / .2) ** 2) * 120
        sh = np.zeros((BH, BW, 4), 'uint8'); sh[..., 3] = np.broadcast_to(band, (BH, BW)).astype('uint8')
        im.alpha_composite(Image.fromarray(sh, 'RGBA')); _BK['b'] = im
    b = _BK['b']; ox = int(60 + 45 * math.sin(k * .3)); oy = int(80 + 40 * math.cos(k * .22))
    o = b.crop((ox, oy, ox + W, oy + H))
    if dim < 1: o.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * (1 - dim)))))
    return o
def tint(c, t=.55): return tuple(int(c[i] + (255 - c[i]) * t) for i in range(3))
NEON = ((235, 245, 240), MINT, (255, 150, 70))
def neon(text, smax=130, label=None, instant=False, cy=None):
    nw = nwords(text)
    def f(k, d):
        im = bokeh_bg(k)
        if instant: a = .93 + .07 * math.sin(k * 40)
        else:
            seq = [1, .12, 1, .35, 1]; a = seq[min(4, int(k / .06))] if k < .3 else .95 + .05 * math.sin(k * 37)
        glo = Image.new('RGBA', (W, H), (0, 0, 0, 0)); core = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        yc = cy or H * .46
        if label:
            h = bheight(text, smax)
            for L_, c in ((glo, NEON[1]), (core, tint(NEON[1]))):
                ImageDraw.Draw(L_).text((W / 2, yc - h / 2 - 36), label, font=F(70, FXB), fill=c + (255,), anchor='ms')
        block(glo, text, yc, smax, NEON); block(core, text, yc, smax, tuple(tint(c) for c in NEON))
        g = glo.resize((W // 3, H // 3)).filter(ImageFilter.GaussianBlur(7)).resize((W, H), Image.BILINEAR)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); lay.alpha_composite(g); lay.alpha_composite(g); lay.alpha_composite(core)
        lay = zoom_layer(lay, (1 + .07 * (1 - ease(k / .32))) if instant else (1.03 - .03 * eio(k / max(d, .01))))
        if a < 1: lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a)))
        im.alpha_composite(lay); return im
    f.events = lambda s0, d: [(s0, 'hit', None)] if instant else [(s0, 'wpop', None)]
    return f
def idea_05(v):
    hk = {'A': neon("YOU DON'T EVEN / SMOKE BUT / YOU'RE IN / *THE SMOKING / AREA* AGAIN", 116, label='POV:', instant=True, cy=980),
          'B': neon("THE SMOKING / AREA IS THE / *BEST PART* OF / ANY NIGHT OUT. / ^FIGHT ME.^", 112, instant=True),
          'C': neon("NON-SMOKERS / IN THE / SMOKING AREA… / *WE SEE YOU.*", 124, instant=True)}[v]
    shots = [(5, hk, None),
             (3, neon("BECAUSE / THAT'S WHERE / *THE BEST / CHATS* ARE", 124), 'fade'),
             (3, neon("THE *2AM* / DEEP TALKS", 160), 'fade'),
             (3, neon("THE MATE / YOU MET / *IN THE QUEUE*", 128), 'fade'),
             (3, neon("KEEP / *YOUR SPOT.*", 180), 'fade'),
             (3, neon("WITHOUT / *LIGHTING UP.*", 170), 'fade'),
             (8, end_pens('centre', 'TAG YOUR SMOKING AREA MATE', bgfn=lambda k: bokeh_bg(k, .55)), 'fade')]
    return dict(bpm=124, td=.3, style='hard', root=53, prog=1, muffle=True, shots=shots)

# ====================== 06 RATING EXCUSES ======================
def badge_extra(cy=1230):
    def ex(lay, k, d):
        dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle((W / 2 - 250, cy - 160, W / 2 + 250, cy + 160), 64, fill=OFF + (255,))
        n = [3, 7, 1, 9, 5, 10, 2, 8][int(k * 12) % 8]
        dl.text((W / 2 + 30, cy + 78), str(n), font=F(210, FB), fill=ORANGE + (255,), anchor='rs')
        dl.text((W / 2 + 50, cy + 78), '/10', font=F(96, FB), fill=DG2 + (255,), anchor='ls')
    return ex
def rating_page(no, quote, sub, score):
    rnd = random.Random(no); seq = [rnd.randint(1, 10) for _ in range(60)]
    T0, T1 = .12, .75
    col = GOLD if score == 10 else (TEAL if score >= 8 else ORANGE)
    def f(k, d):
        im = bg(OFF); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.text((W / 2, 330), f'EXCUSE {no}/5', font=F(46, FXB), fill=TEAL + (255,), anchor='mm')
        block(lay, quote, 600, 116, (DG2, ORANGE, PURPLE))
        sa = ease((k - T1 - .08) / .22)
        if sa > 0: dl.text((W / 2, 850 + (1 - sa) * 16), sub, font=F(52, FM), fill=GREY + (int(255 * sa),), anchor='mm')
        if k >= T0:
            n = seq[int((k - T0) / .05) % 60] if k < T1 else score
            s = 1 + .28 * max(0, 1 - (k - T1) / .25) if k >= T1 else 1
            c = DG2 if k < T1 else col
            dl.text((W / 2 + 30, 1250), str(n), font=F(int(250 * s), FB), fill=c + (255,), anchor='rs')
            dl.text((W / 2 + 50, 1250), '/10', font=F(100, FB), fill=DG2 + (255,), anchor='ls')
        fill_n = score * ease((k - T1) / .35) if k > T1 else 0
        for i in range(10):
            x = 146 + i * 80; on = i < fill_n
            dl.rounded_rectangle((x, 1330, x + 68, 1378), 12, fill=(col + (255,)) if on else (218, 222, 216, 255))
        if score == 10 and k > T1:
            u = k - T1
            for j in range(18):
                ang = j / 18 * 6.283; r = 160 + 260 * ease(u / .6)
                px, py = W / 2 + math.cos(ang) * r, 1180 + math.sin(ang) * r * .7
                al = int(255 * max(0, 1 - u / .8)); dl.ellipse((px - 9, py - 9, px + 9, py + 9), fill=GOLD + (al,))
        im.alpha_composite(lay); return im
    f.events = lambda s0, d: [(s0 + T0 + i * .05, 'slot', None) for i in range(int((T1 - T0) / .05))] + [(s0 + T1, 'ding', 'big' if score == 10 else None)]
    return f
def idea_06(v):
    cols = (OFF, ORANGE, MINT)
    hk = {'A': hook(DG2, "RATING EVERY / *SMOKE BREAK* / EXCUSE", 132, cols, extra=badge_extra(), cy=720),
          'B': hook(DG2, "SMOKE BREAK / EXCUSES, / *RANKED.*", 140, cols, extra=badge_extra(), cy=720),
          'C': hook(DG2, "YOUR BOSS / *KNOWS.*", 200, cols, extra=ex_all(subtitle('rating every smoke break excuse /10', 1010, OFF, 46), badge_extra(1290)), cy=690)}[v]
    shots = [(4, hk, None),
             (4, rating_page(1, "‘JUST GETTING / SOME AIR.’", 'in the rain.', 6), 'zoom'),
             (4, rating_page(2, "‘POPPING TO / THE SHOP.’", 'came back with nothing.', 8), 'swipe'),
             (4, rating_page(3, "‘TAKING / A CALL.’", 'nobody called.', 9), 'swipe'),
             (4, rating_page(4, "‘MY MATE NEEDED / A CHAT.’", 'every day. at 3pm.', 7), 'swipe'),
             (4, rating_page(5, "*HERBAL STICK* / AT YOUR DESK.", 'no vapour. no excuse needed.', 10), 'swipe'),
             (8, end_pens('centre', "WHAT'S YOUR EXCUSE? ↓"), 'circle')]
    return dict(bpm=120, td=.3, style='drive', root=60, prog=0, shots=shots)

# ====================== 07 READ IN 3 SECONDS ======================
PARA = ("you don't actually miss the nicotine. you miss the pause. the hand. the breath. the thirty seconds that are "
        "just yours. the walk outside. the little reset in the middle of a long day. it was never about the vape. it was "
        "about the break. so take a breather, keep your hands busy, and leave the nicotine out of it.")
TARGET = 'KEEP THE HABIT'
_PL = {}
def para_layout(size=48, maxw=880, x0=100, y0=560, lhf=1.42):
    if 'p' in _PL: return _PL['p']
    f = F(size, FM); words = PARA.split(' '); lines = []; cur = ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if f.getlength(t) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur)
    chars = []; gi = 0
    for li, ln in enumerate(lines):
        y = y0 + li * size * lhf
        for ci, ch in enumerate(ln):
            chars.append((ch, x0 + f.getlength(ln[:ci]), y, gi)); gi += 1
        gi += 1
    # hidden letters: spread search
    need = [c.lower() for c in TARGET if c != ' ']; n = len(chars); pos = []; prev = -1
    for j, c in enumerate(need):
        start = max(prev + 3, int(n * (.06 + .9 * j / len(need))))
        idx = next((i for i in range(start, n) if chars[i][0] == c), None)
        if idx is None: idx = next(i for i in range(prev + 3, n) if chars[i][0] == c)
        pos.append(idx); prev = idx
    _PL['p'] = (lines, chars, f, pos, y0 + len(lines) * size * lhf); return _PL['p']
def draw_para(lay, alpha=1., dim=None, hl=None, hide=None):
    lines, chars, f, pos, yb = para_layout(); dl = ImageDraw.Draw(lay)
    hs = set(pos)
    if hl:
        for i in hs:
            if hl.get(i, 0) > 0:
                ch, x, y, gi = chars[i]; cw = f.getlength(ch) / 2; r = 32
                dl.ellipse((x + cw - r, y + 29 - r, x + cw + r, y + 29 + r), fill=TEAL + (int(200 * alpha),))
    for i, (ch, x, y, gi) in enumerate(chars):
        if ch == ' ' or (hide and i in hs): continue
        a = alpha * (dim if dim is not None else 1.)
        c = OFF
        if hl is not None and i in hs and hl.get(i, 0) > 0:
            dl.text((x, y), ch, font=F(48, FB), fill=(236, 255, 248, int(255 * a)), anchor='la'); continue
        if a > .01: dl.text((x, y), ch, font=f, fill=c + (int(255 * a),), anchor='la')
def challenge_page(label):
    def f(k, d):
        im = bg(DG2); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        block(lay, label, 380, 86, (OFF, MINT, LILAC))
        if k < 3.0: draw_para(lay, .95)
        dl = ImageDraw.Draw(lay); pr = max(0, 1 - k / 3.0)
        dl.rounded_rectangle((100, 1330, 980, 1356), 13, fill=(60, 80, 74, 255))
        if pr > 0: dl.rounded_rectangle((100, 1330, 100 + 880 * pr, 1356), 13, fill=(RED if pr < .34 else MINT) + (255,))
        num = max(1, 3 - int(k))
        dl.text((W / 2, 1450), str(num) if k < 3 else '0', font=F(110), fill=OFF + (255,), anchor='mm')
        lay = zoom_layer(lay, 1 + .05 * (1 - ease(k / .3)))
        im.alpha_composite(lay); return im
    f.events = lambda s0, d: [(s0, 'hit', None)] + [(s0 + i, 'tick', None) for i in (1, 2)] + [(s0 + 3.0, 'beep', None)]
    return f
def reveal_page():
    lines, chars, f, pos, yb = para_layout()
    TS = fit_px(TARGET + '.', 860, 124, FB); F2 = F(TS, FB); tx0 = W / 2 - F2.getlength(TARGET + '.') / 2
    tpos = []; ti = 0
    for ci, ch in enumerate(TARGET):
        if ch != ' ': tpos.append((tx0 + F2.getlength(TARGET[:ci]), 880, ch))
    def g(k, d):
        im = bg(DG2); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dim = 1 - .85 * ease((k - .1) / .3)
        lit = {p: 1 for j, p in enumerate(pos) if k > .45 + j * .07}
        fly = ease((k - 1.45) / .6)
        if fly <= 0: draw_para(lay, 1., dim, lit)
        else:
            draw_para(lay, max(0, 1 - fly * 1.6), dim, None, hide=True)
            for j, p in enumerate(pos):
                ch, x, y, gi = chars[p]; X, Y, CH = tpos[j]
                ee = eio(min(1, max(0, (k - 1.45 - j * .025) / .6)))
                s = int(48 + (TS - 48) * ee); cx = x + (X - x) * ee; cy = y + (Y - y) * ee
                dl.text((cx, cy), CH if ee > .5 else ch, font=F(s, FB if ee > .5 else FM), fill=MINT + (255,), anchor='la')
            if k > 2.15:
                a = ease((k - 2.15) / .2); dl.text((tx0 + F2.getlength(TARGET), 880), '.', font=F2, fill=MINT + (int(255 * a),), anchor='la')
        if k > 2.3:
            block(lay, "LOSE THE *NICOTINE.*", 1110, 84, (OFF, ORANGE, LILAC), alpha=ease((k - 2.3) / .3))
        im.alpha_composite(lay); return im
    g.events = lambda s0, d: [(s0 + .45 + j * .07, 'tick', None) for j in range(len(pos))] + [(s0 + 1.45, 'whoosh', .6), (s0 + 2.1, 'ding', None)]
    return g
def idea_07(v):
    label = {'A': "BET YOU CAN'T READ / THIS IN *3 SECONDS*", 'B': "PAUSE IF YOU *CAN* / READ THIS", 'C': "ONLY *1%* CAN READ / THIS IN TIME"}[v]
    shots = [(6, challenge_page(label), None),
             (3, say(MINT, "TOO FAST? / HERE IT IS / *SLOWLY.*", 136, (DG2, PURPLE, ORANGE)), 'blur'),
             (8, say(DG2, "you don't miss / *the nicotine.* / you miss / *the pause.* / the hand. / *the breath.*", 112, (OFF, MINT, LILAC), mode='lines', iv=.5), 'swipeup'),
             (2, say(DG2, "NOW / *LOOK AGAIN.*", 170, (OFF, MINT, LILAC)), 'zoom'),
             (6, reveal_page(), 'fade'),
             (8, end_pens('centre', 'DID YOU SPOT IT FIRST TIME? ↓'), 'circle')]
    return dict(bpm=116, td=.3, style='drive', root=58, prog=2, shots=shots)

# ====================== 08 HANDS DIARY ======================
_PP = {}
def paper():
    if 'p' not in _PP:
        im = bg(PEACH); dl = ImageDraw.Draw(im)
        for y in range(330, 1560, 96): dl.line((70, y, 1010, y), fill=(222, 202, 186, 255), width=3)
        dl.line((150, 240, 150, 1650), fill=MINT + (255,), width=6); _PP['p'] = im
    return _PP['p'].copy()
def diary_page(day, text):
    nw = nwords(text)
    def f(k, d):
        im = paper(); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        a = ease(k / .18); fnt = F(58, FXB); pw = fnt.getlength(day) + 76
        dl.rounded_rectangle((200, 340, 200 + pw, 432), 46, fill=DG2 + (int(255 * a),))
        dl.text((200 + pw / 2, 388), day, font=fnt, fill=OFF + (int(255 * a),), anchor='mm')
        block(lay, text, 830, 124, (DG2, ORANGE, PURPLE), maxw=780, align='l', x0=200, reveal=('words', .12, .1), k=k)
        im.alpha_composite(zoom_layer(lay, 1.02 - .02 * eio(k / d))); return im
    f.events = lambda s0, d: [(s0 + .12 + i * .1, 'wpop', None) for i in range(nw)]
    return f
def idea_08(v):
    cols = (OFF, ORANGE, MINT)
    hk = {'A': hook(DG2, "WHAT MY HANDS / DID THE WEEK I / *DITCHED / THE VAPE*", 128, cols, cy=900),
          'B': hook(DG2, "NOBODY WARNS / YOU ABOUT / *THE HANDS.*", 140, cols, cy=900),
          'C': hook(DG2, "THE VAPE'S / GONE. / *MY HANDS / DIDN'T GET / THE MEMO.*", 124, cols, cy=900)}[v]
    shots = [(4, hk, None),
             (3, diary_page('MON', "held a pen / like a vape. / *in a meeting.*"), 'flip'),
             (3, diary_page('TUE', "patted my / pockets / *40 times.*"), 'flip'),
             (3, diary_page('WED', "tried to hit / *a highlighter.*"), 'flip'),
             (3, diary_page('THU', "reached for it / *in the shower.*"), 'flip'),
             (3, diary_page('FRI', "my hands / *needed a job.*"), 'flip'),
             (3, say(DG2, "SO I GAVE / *THEM ONE.*", 170, (OFF, MINT, LILAC)), 'zoom'),
             (8, end_pens('roll', 'WHAT DID YOUR HANDS DO? ↓'), 'circle')]
    return dict(bpm=116, td=.34, style='drive', root=62, prog=1, shots=shots)

# ====================== 09 THE LOOP ======================
RC = (W / 2, 1130); RR = 285
_WI = {}
def word_img(w, col, size=58):
    key = (w, col, size)
    if key not in _WI:
        f = F(size, FB); tw = int(f.getlength(w)) + 24; th = int(size * 1.5)
        im = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); ImageDraw.Draw(im).text((tw / 2, th / 2), w, font=f, fill=col + (255,), anchor='mm')
        _WI[key] = im
    return _WI[key]
RING1 = [('CRAVING', OFF), ('→', ARROW), ('REACH', OFF), ('→', ARROW), ('NICOTINE', RED), ('→', ARROW)] * 2
RING2 = [('REACH', MINT), ('→', ARROW), ('BREATHE', MINT), ('→', ARROW), ('PAUSE', MINT), ('→', ARROW)] * 2
HK, FA, SH, CA = 2.4, 4.8, 5.4, 7.2
def loop_page(hook_text):
    rnd = random.Random(9); nic = word_img('NICOTINE', RED, 54)
    shards = []
    for gx in range(8):
        for gy in range(2):
            bw, bh = nic.width // 8, nic.height // 2
            shards.append((nic.crop((gx * bw, gy * bh, gx * bw + bw, gy * bh + bh)), (gx + .5) * bw - nic.width / 2, (gy + .5) * bh - nic.height / 2,
                           rnd.uniform(-300, 300), rnd.uniform(-500, -100), rnd.uniform(-400, 400)))
    def ang(k):
        if k < HK: return 18 * k
        if k < FA: u = (k - HK) / (FA - HK); return 18 * k + 280 * u ** 3
        return 18 * FA + 280
    def ring(lay, words, th, alpha, skip_nic=False):
        for i, (w, col) in enumerate(words):
            if skip_nic and w == 'NICOTINE': continue
            t = math.radians(th + i * 30); x = RC[0] + RR * math.sin(t); y = RC[1] - RR * math.cos(t)
            im = word_img(w, col, 60 if w == '→' else 54)
            if w == '→': im = im.rotate(-(th + i * 30), Image.BICUBIC, expand=True)
            if alpha < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
            lay.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))
    def f(k, d):
        im = bg(DG2); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        th = ang(min(k, FA))
        if k < SH:
            a1 = 1 - ease((k - FA - .15) / .45) if k > FA else 1
            ring(lay, RING1, th, a1, skip_nic=k >= FA)
            if FA <= k < SH + .2:
                u = k - FA
                for i, (w, col) in enumerate(RING1):
                    if w != 'NICOTINE': continue
                    t = math.radians(th + i * 30); x0 = RC[0] + RR * math.sin(t); y0 = RC[1] - RR * math.cos(t)
                    for sh, ox, oy, vx, vy, vr in shards:
                        px = x0 + ox + vx * u * (1 + abs(ox) / 120); py = y0 + oy + vy * u + 1600 * u * u
                        s2 = sh.rotate(vr * u, expand=True); al = max(0, 1 - u / .6)
                        s2.putalpha(s2.getchannel('A').point(lambda v: int(v * al)))
                        lay.alpha_composite(s2, (int(px - s2.width / 2), int(py - s2.height / 2)))
        if k >= SH - .15:
            a2 = ease((k - SH + .15) / .45); ring(lay, RING2, th + 14 * max(0, k - SH), a2)
        # top text
        def tb(txt, a, cols=(OFF, MINT, LILAC), sm=118):
            if a > .01: block(lay, txt, 470, sm, cols, alpha=a)
        if k < HK + .25: tb(hook_text, 1 - ease((k - HK) / .25), sm=106)
        if HK <= k < SH + .2: tb("SOUND / *FAMILIAR?*", ease((k - HK) / .25) * (1 - ease((k - FA) / .3)), sm=130)
        if k >= SH - .1: tb("SAME LOOP. / *ZERO NICOTINE.*", ease((k - SH + .1) / .3), sm=130)
        lay = zoom_layer(lay, 1 + .07 * (1 - ease(k / .32)))
        im.alpha_composite(lay)
        if FA <= k < FA + .1: im.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(120 * (1 - (k - FA) / .1)))))
        return im
    f.events = lambda s0, d: [(s0 + HK, 'rise', FA - HK), (s0 + FA, 'shatter', None), (s0 + SH, 'whoosh', .4)]
    return f
def loop_return(endf, end_d, first):
    def f(k, d): return t_fade(endf(end_d, end_d), first(0, CA), eio(min(1, k / d)))
    f.events = lambda s0, d: [(s0, 'whoosh', .6)]
    return f
def idea_09(v):
    txt = {'A': "THIS VIDEO / NEVER ENDS. / *TRY TO LEAVE.*", 'B': "YOU'VE BEEN / STUCK IN / *THIS LOOP* / FOR YEARS.", 'C': "WATCH IT / TWICE. / *YOU'LL SEE IT.*"}[v]
    lp = loop_page(txt); endp = end_pens('centre', 'HOW MANY TIMES DID YOU WATCH? ↓')
    shots = [(('s', CA), lp, None), (('s', 4.0), endp, 'fade'), (('s', .8), loop_return(endp, 4.0, lp), None)]
    return dict(bpm=100, td=.4, style='loopsoft', root=57, prog=0, shots=shots, shared=(HK + .5, CA + 4.0))

# ====================== 10 QUIZ ======================
_SB = {}
def split_bg():
    if 's' not in _SB:
        im = Image.new('RGBA', (W, H)); im.paste(bg(ORANGE).crop((0, 0, W // 2, H)), (0, 0)); im.paste(bg(PURPLE).crop((W // 2, 0, W, H)), (W // 2, 0)); _SB['s'] = im
    return _SB['s'].copy()
def chips_extra(cy=1250):
    def ex(lay, k, d):
        dl = ImageDraw.Draw(lay)
        for txt, col, cx in (('ENERGY', ORANGE, W / 2 - 215), ('CALM', PURPLE, W / 2 + 215)):
            f = F(66, FB); tw = f.getlength(txt) + 84
            dl.rounded_rectangle((cx - tw / 2, cy - 64, cx + tw / 2, cy + 64), 64, fill=col + (255,))
            dl.text((cx, cy + 2), txt, font=f, fill=WHITE + (255,), anchor='mm')
        dl.text((W / 2, cy), 'or', font=F(56, FM), fill=OFF + (255,), anchor='mm')
    return ex
def quiz_page(qn, q, left, right):
    def f(k, d):
        im = split_bg(); dl = ImageDraw.Draw(im)
        dl.rounded_rectangle((80, 250, 1000, 600), 48, fill=DG2 + (250,))
        dl.text((W / 2, 318), f'QUESTION {qn}/3', font=F(42, FXB), fill=MINT + (255,), anchor='mm')
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); block(lay, q, 460, 120, (OFF, MINT, LILAC), maxw=820, maxlines=2)
        pr = max(0, 1 - k / 1.6)
        ImageDraw.Draw(lay).rounded_rectangle((80, 640, 1000, 664), 12, fill=(0, 0, 0, 60))
        if pr > 0: ImageDraw.Draw(lay).rounded_rectangle((80, 640, 80 + 920 * pr, 664), 12, fill=OFF + (240,))
        e = ebk(k / .35); dlay = ImageDraw.Draw(lay)
        OY = 900
        for txt, cx in ((left, 272 - (1 - e) * 420), (right, 808 + (1 - e) * 420)):
            s = fit_px(txt, 370, 124, FB)
            dlay.text((cx, OY), txt, font=F(s, FB), fill=WHITE + (255,), anchor='mm')
        dlay.ellipse((W / 2 - 58, OY - 58, W / 2 + 58, OY + 58), fill=DG2 + (255,))
        dlay.text((W / 2, OY + 2), 'OR', font=F(44, FB), fill=OFF + (255,), anchor='mm')
        im.alpha_composite(lay); return im
    f.events = lambda s0, d: [(s0 + t, 'tick', None) for t in (.4, .95, 1.5)]
    return f
def results_page():
    def f(k, d):
        im = split_bg(); dl = ImageDraw.Draw(im)
        for cx, small, big, t0 in ((270, 'MOSTLY LEFT?', 'ENERGY.', .05), (810, 'MOSTLY RIGHT?', 'CALM.', .5)):
            a = ease((k - t0) / .3)
            if a <= 0: continue
            s = max(.1, ebk((k - t0) / .4)); A = int(255 * a)
            dl.text((cx, 800), small, font=F(fit_px(small, 440, 56, FXB), FXB), fill=OFF + (A,), anchor='mm')
            dl.text((cx, 910), "YOU'RE", font=F(64, FXB), fill=WHITE + (A,), anchor='mm')
            bs = int(fit_px(big, 460, 132, FB) * s)
            dl.text((cx, 1050), big, font=F(max(10, bs), FB), fill=WHITE + (A,), anchor='mm')
        return im
    f.events = lambda s0, d: [(s0 + .05, 'pop', None), (s0 + .5, 'pop', None)]
    return f
def fit_px(t, maxw, s, path):
    while F(s, path).getlength(t) > maxw and s > 30: s -= 4
    return s
def idea_10(v):
    hk = {'A': hook(DG2, "ANSWER 3 / QUESTIONS. / I'LL TELL YOU / *WHICH ONE / YOU ARE.*", 112, (OFF, MINT, LILAC), extra=chips_extra(), cy=760),
          'B': hook(DG2, "ARE YOU AN / *ENERGY* / OR A ^CALM?^", 150, (OFF, ORANGE, LILAC), extra=subtitle('3 questions. be honest.', 1200, OFF, 50), cy=760),
          'C': hook(DG2, "THIS QUIZ IS / *SCARILY / ACCURATE.*", 140, (OFF, MINT, LILAC), extra=chips_extra(), cy=760)}[v]
    shots = [(4, hk, None),
             (4, quiz_page(1, 'MORNINGS?', 'ZOMBIE', 'WIRED'), 'doors'),
             (4, quiz_page(2, '3PM?', 'CRASH', 'STRESSED'), 'swipeup'),
             (4, quiz_page(3, 'FRIDAY NIGHT?', 'OUT-OUT', 'SOFA'), 'swipeup'),
             (5, results_page(), 'flip'),
             (8, end_pens('sunmoon', 'COMMENT WHICH ONE YOU GOT ↓', name_col=OFF), 'circle')]
    return dict(bpm=124, td=.34, style='drive', root=59, prog=2, shots=shots)

IDEAS = {'01_died': idea_01, '03_breath': idea_03, '04_opinion': idea_04, '05_smokingarea': idea_05, '06_excuses': idea_06,
         '07_read': idea_07, '08_hands': idea_08, '09_loop': idea_09, '10_quiz': idea_10}

# ====================== renderer ======================
def timeline(cfg):
    beat = 60 / cfg['bpm']; st = []; t = 0
    for dur, fn, tr in cfg['shots']:
        secs = dur[1] if isinstance(dur, tuple) else dur * beat
        st.append((t, secs, fn, tr)); t += secs
    return st, t
def render(idea, v, only=None):
    cfg = IDEAS[idea](v); st, total = timeline(cfg); td = cfg['td']
    key = f'{idea}_{v}'; out = f'{D}/vv/{key}'; os.makedirs(out, exist_ok=True)
    A = f'{D}/vv/{idea}_A'
    shared = cfg.get('shared') or (st[1][0] + td + .05, total + 1)
    N = int(round(total * FPS))
    frames = only if only is not None else range(N)
    for i in frames:
        tt = i / FPS; dst = f'{out}/f{i:04d}.jpg'
        if v != 'A' and shared[0] <= tt < shared[1] and os.path.exists(f'{A}/f{i:04d}.jpg'):
            if os.path.exists(dst): os.remove(dst)
            os.link(f'{A}/f{i:04d}.jpg', dst); continue
        j = max(n for n, s in enumerate(st) if s[0] <= tt + 1e-6)
        s0, d, fn, tr = st[j]; k = tt - s0
        im = fn(k, d)
        if j > 0 and tr and k < td:
            a = st[j - 1][2](st[j - 1][1] + k * .3, st[j - 1][1])
            im = TR[tr](a, im, k / td)
        im.convert('RGB').save(dst, quality=92)
    ev = []
    for s0, d, fn, tr in st:
        if hasattr(fn, 'events'): ev += fn.events(s0, d)
        if tr: ev.append((s0, 'whoosh', td))
    end_beats = cfg['shots'][-1][0] if not isinstance(cfg['shots'][-1][0], tuple) else 6
    json.dump(dict(dur=total, bpm=cfg['bpm'], style=cfg['style'], root=cfg['root'], prog=cfg.get('prog', 0), muffle=cfg.get('muffle', False),
                   end_beats=end_beats, events=sorted(ev, key=lambda e: e[0]), frames=N), open(f'{D}/vv/{key}.json', 'w'))
    return total

if __name__ == '__main__':
    for a in sys.argv[1:]:
        idea, v = a.rsplit('_', 1); print(a, round(render(idea, v), 2), flush=True)
