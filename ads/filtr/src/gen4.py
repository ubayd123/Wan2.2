"""filtr x ATOANY: 4 text-page videos with smooth transitions and an inhaler drop at the end."""
import sys, os, math, random, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
D = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
FI = '/usr/share/fonts/opentype/inter/'
FB, FXB, FM, FL = FI + 'Inter-Black.otf', FI + 'Inter-ExtraBold.otf', FI + 'Inter-Medium.otf', FI + 'Inter-Light.otf'
if not os.path.exists(FB): FB = FXB
_F = {}
def F(s, p=FB):
    k = (int(s), p)
    if k not in _F: _F[k] = ImageFont.truetype(p, int(s))
    return _F[k]
def ease(x): x = max(0., min(1., x)); return 1 - (1 - x) ** 3
def eio(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x) if x < 1 else 1.
def eio5(x): x = max(0., min(1., x)); return 16 * x ** 5 if x < .5 else 1 - (-2 * x + 2) ** 5 / 2

# palette: filtr greens + product colours
DG = (31, 58, 52); DG2 = (16, 33, 29); OFF = (243, 246, 242); MINT = (168, 213, 203)
ORANGE = (236, 122, 38); GOLD = (255, 196, 60); PURPLE = (132, 48, 214); LILAC = (206, 168, 255)
MINTL = (226, 240, 236); LILACL = (238, 230, 250); PEACH = (252, 236, 222); WHITE = (255, 255, 255)

_BG = {}
def bg(c):
    if c not in _BG:
        y = np.linspace(0, 1, H)[:, None, None]; x = np.linspace(-1, 1, W)[None, :, None]
        r = np.clip(np.sqrt(x ** 2 + ((y - .45) * 1.5) ** 2) / 1.35, 0, 1)
        a = np.array(c, float); lum = a.mean()
        edge = a * (.72 if lum < 200 else .9)
        centre = np.minimum(255, a * 1.08 + 6)
        out = centre * (1 - r) + edge * r
        _BG[c] = Image.fromarray(out.astype('uint8'), 'RGB').convert('RGBA')
    return _BG[c].copy()
_I = {}
def img(n):
    if n not in _I: _I[n] = Image.open(n if n.startswith('/') else f'{D}/{n}').convert('RGBA')
    return _I[n]

def fit(text, maxw, size, path):
    while F(size, path).getlength(text) > maxw and size > 30: size -= 4
    return size

# ---------------- pages (text only) ----------------
def page(bgc, lines, size=150, path=FB, track=0, gap=1.12, cy=None):
    """lines: [(text, colour)] ; buttery staggered rise-in + slow settle zoom"""
    def f(k, d):
        im = bg(bgc)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        sizes = [fit(t, W * .86, size, path) for t, _ in lines]
        hs = [s * gap for s in sizes]; tot = sum(hs)
        y = (cy or H / 2) - tot / 2
        for i, ((t, c), s) in enumerate(zip(lines, sizes)):
            a = ease((k - .05 - i * .11) / .38); dy = (1 - a) * 46
            if a > 0:
                fnt = F(s, path)
                if track:
                    ws = [fnt.getlength(ch) + track for ch in t]; x = W / 2 - (sum(ws) - track) / 2
                    for ch, w_ in zip(t, ws):
                        dl.text((x, y + dy + s * .8), ch, font=fnt, fill=c + (int(255 * a),), anchor='ls'); x += w_
                else:
                    dl.text((W / 2, y + dy), t, font=fnt, fill=c + (int(255 * a),), anchor='mt')
            y += s * gap
        z = 1.035 - .035 * eio(k / max(d, .01))
        if abs(z - 1) > .001:
            lay = lay.resize((int(W * z), int(H * z)), Image.BICUBIC)
            lay = lay.crop(((lay.width - W) // 2, (lay.height - H) // 2, (lay.width - W) // 2 + W, (lay.height - H) // 2 + H))
        im.alpha_composite(lay)
        return im
    return f

def plist(bgc, header, hc, items, ic, size=104):
    def f(k, d):
        im = bg(bgc); dl = ImageDraw.Draw(im)
        n = len(items); y0 = H / 2 - (n * size * 1.22 + 150) / 2
        a = ease(k / .3); dl.text((W / 2, y0 + (1 - a) * 30), header, font=F(86), fill=hc + (int(255 * a),), anchor='mt')
        per = (d * .75) / n
        for i, it in enumerate(items):
            a = ease((k - .15 - i * per) / .35)
            if a <= 0: continue
            x = W / 2 + (1 - a) * 160
            dl.text((x, y0 + 150 + i * size * 1.22), it, font=F(fit(it, W * .86, size, FXB), FXB), fill=ic + (int(255 * a),), anchor='mt')
        return im
    return f

# ---------------- transitions: fn(a, b, p) -> img ----------------
def t_swipe(a, b, p, c=None, dirn=(-1, 0)):
    e = eio5(p); dx, dy = dirn; blur = math.sin(math.pi * p)
    def fr(ee):
        f_ = Image.new('RGBA', (W, H))
        f_.paste(a, (int(dx * ee * W), int(dy * ee * H))); f_.paste(b, (int(dx * (ee - 1) * W), int(dy * (ee - 1) * H)))
        return f_
    if blur < .15: return fr(e)
    sp = .03 * blur
    o = Image.blend(fr(max(0, e - sp)), fr(min(1, e + sp)), .5)
    return Image.blend(o, fr(e), .4)
def t_sweep(a, b, p, c=MINT):
    e = eio5(p); slope = .45; bw = 260
    pos = -H * slope - bw + e * (W + H * slope + 2 * bw)
    X = np.arange(W)[None, :] + np.arange(H)[:, None] * slope
    mb = (X < pos - bw).astype('uint8') * 255
    mc = ((X >= pos - bw) & (X < pos)).astype('uint8') * 255
    o = a.copy()
    o.paste(b, (0, 0), Image.fromarray(mb).filter(ImageFilter.GaussianBlur(2)))
    o.paste(Image.new('RGBA', (W, H), c + (255,)), (0, 0), Image.fromarray(mc).filter(ImageFilter.GaussianBlur(2)))
    return o
def _zoom(im, z, rot=0):
    w, h = int(W * z), int(H * z)
    t = im.resize((w, h), Image.BICUBIC)
    if rot: t = t.rotate(rot, Image.BICUBIC)
    o = Image.new('RGBA', (W, H), (0, 0, 0, 255)); o.paste(t, ((W - w) // 2, (H - h) // 2)); return o
def t_zoomthru(a, b, p, c=None):
    e = eio(p)
    A = _zoom(a, 1 + 3.2 * e ** 2); B = _zoom(b, .55 + .45 * ease(p))
    return Image.blend(A, B, eio(min(1, max(0, (p - .25) / .5))))
def t_spin(a, b, p, c=None):
    A = _zoom(a, 1 + .6 * eio(p), 18 * eio(p)); B = _zoom(b, .7 + .3 * ease(p), -18 * (1 - ease(p)))
    return Image.blend(A, B, eio(min(1, max(0, (p - .2) / .55))))
def t_blur(a, b, p, c=None):
    r = 26 * math.sin(math.pi * p)
    def bl(im):
        if r < .5: return im
        s = im.resize((W // 3, H // 3), Image.BILINEAR).filter(ImageFilter.GaussianBlur(r / 3))
        return s.resize((W, H), Image.BILINEAR)
    return Image.blend(bl(a), bl(b), eio(p))
def t_circle(a, b, p, c=None):
    e = eio5(p); R = e * math.hypot(W, H) * .55
    m = Image.new('L', (W // 2, H // 2), 0)
    if R > 1: ImageDraw.Draw(m).ellipse((W / 4 - R / 2, H / 4 - R / 2, W / 4 + R / 2, H / 4 + R / 2), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)
    o = a.copy(); o.paste(b, (0, 0), m); return o
def t_liquid(a, b, p, c=ORANGE):
    e = eio(p); x = np.arange(W)[None, :]; y = np.arange(H)[:, None]
    def edge(prog, ph):
        base = H * (1.12 - 1.3 * prog)
        return base + 70 * np.sin(x / W * 2 * math.pi * 1.3 + ph + p * 6) + 30 * np.sin(x / W * 2 * math.pi * 3.1 - p * 4)
    m1 = (y > edge(min(1, e * 1.15), 0)).astype('uint8') * 255          # colour wave (leads)
    m2 = (y > edge(max(0, e * 1.15 - .15), 1.7)).astype('uint8') * 255   # next page
    o = a.copy()
    o.paste(Image.new('RGBA', (W, H), c + (255,)), (0, 0), Image.fromarray(m1).filter(ImageFilter.GaussianBlur(1.5)))
    o.paste(b, (0, 0), Image.fromarray(m2).filter(ImageFilter.GaussianBlur(1.5)))
    return o
def t_split(a, b, p, c=None):
    e = eio5(p); gap = e * H * .62
    B = _zoom(b, .86 + .14 * ease(p)); o = B.copy()
    top = a.crop((0, 0, W, H // 2)); bot = a.crop((0, H // 2, W, H))
    o.paste(top, (0, int(-gap))); o.paste(bot, (0, int(H // 2 + gap)))
    return o
TRANS = dict(swipe=t_swipe, swipeup=lambda a, b, p, c=None: t_swipe(a, b, p, c, (0, -1)), sweep=t_sweep,
             zoom=t_zoomthru, spin=t_spin, blur=t_blur, circle=t_circle, liquid=t_liquid, split=t_split)

# ---------------- end page: inhaler drop ----------------
def shadow(im, cx, fy, w, a):
    if a <= .01: return
    s = Image.new('RGBA', (int(w * 2), 120), (0, 0, 0, 0))
    ImageDraw.Draw(s).ellipse((w * .5, 35, w * 1.5, 85), fill=(0, 0, 0, int(150 * a)))
    s = s.filter(ImageFilter.GaussianBlur(14)); im.alpha_composite(s, (int(cx - w), int(fy - 60)))

def put_pen(im, pen, cx, bottom_y, scale, sx=1, sy=1, rot=0):
    w, h = max(2, int(pen.width * scale * sx)), max(2, int(pen.height * scale * sy))
    t = pen.resize((w, h), Image.LANCZOS)
    if rot: t = t.rotate(rot, Image.BICUBIC, expand=True)
    im.alpha_composite(t, (int(cx - t.width / 2), int(bottom_y - h / 2 - t.height / 2)))

def drop_state(kind, t):
    """returns (lift above floor px, squash sy, rotation deg, landed_time)"""
    if kind in ('gravity', 'duo'):
        tf, H0 = .5, 1700.
        if t < tf: return H0 * (1 - (t / tf) ** 2), 1, 0, tf
        u = t - tf; bounces = [(.30, 110), (.17, 30), (.09, 8)]; sq = 0
        for dur, hgt in bounces:
            if u < dur:
                x = u / dur; lift = 4 * hgt * x * (1 - x)
                sq = .13 * (hgt / 110) * max(0, 1 - u / .07)
                return lift, 1 - sq, 0, tf
            u -= dur
        return 0, 1, 0, tf
    if kind == 'spin':
        tf, H0 = .62, 1750.
        if t < tf:
            x = t / tf; return H0 * (1 - x * x), 1, 720 * (1 - x) ** 1.4, tf
        u = t - tf
        return 0, 1 - .12 * max(0, 1 - u / .08), 9 * math.exp(-u * 5) * math.sin(u * 22), tf
    if kind == 'slow':
        tf, H0 = 1.5, 1500.
        if t < tf:
            x = t / tf; return H0 * (1 - ease(x) ** 1.0), 1, 4 * (1 - x), tf
        u = t - tf; return 0, 1 - .05 * max(0, 1 - u / .12), 0, tf

_G = {}
def glow(im, c):
    if c not in _G:
        y = np.linspace(0, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None, :]
        r = np.sqrt((x * 1.1) ** 2 + ((y - .62) * 2.2) ** 2)
        a = np.clip(1 - r, 0, 1) ** 2 * (110 if np.mean(c) < 150 else 60)
        g = np.zeros((H, W, 4), 'uint8'); g[..., :3] = (255, 255, 255) if np.mean(c) < 150 else (255, 255, 255); g[..., 3] = a.astype('uint8')
        _G[c] = Image.fromarray(g, 'RGBA')
    im.alpha_composite(_G[c])

def end_drop(bgc, pens, kind, name, name_col, logo='logo_light.png', ink=OFF):
    """pens: list of (file, x_frac, delay)"""
    rnd = random.Random(7); parts = [(rnd.uniform(-1, 1), rnd.uniform(.3, 1), rnd.uniform(4, 12)) for _ in range(34)]
    def f(k, d):
        im = bg(bgc); floor = 1660; ph = 1010
        glow(im, bgc)
        land_all = 0
        for fn, xf, dl in pens:
            pen = img(fn); sc = ph / pen.height
            lift, sy, rot, tf = drop_state(kind, max(0, k - dl))
            land_all = max(land_all, dl + tf)
            if k - dl < 0: continue
            cx = W * xf
            shadow(im, cx, floor, pen.width * sc * 1.9, min(1, 1 - lift / 1700) ** 2)
            put_pen(im, pen, cx, floor - lift, sc, 1 + (1 - sy) * .6, sy, rot)
            u = k - dl - tf
            if kind == 'slow' and u > 0:      # sparkle puff on landing
                for i, (vx, vy, r) in enumerate(parts):
                    life = u / 1.1
                    if life > 1: break
                    px = cx + vx * 420 * ease(life); py = floor - 10 - vy * 260 * ease(life)
                    a = int(230 * (1 - life))
                    ImageDraw.Draw(im).ellipse((px - r, py - r, px + r, py + r), fill=(255, 255, 255, a))
        if kind == 'spin':
            u = k - land_all
            if 0 < u < .18: im.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(170 * (1 - u / .18)))))
        # brand header after landing
        a = ease((k - land_all - .1) / .5)
        if a > 0:
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl_ = ImageDraw.Draw(lay)
            lg = img(logo); s = 560 / lg.width; dy = (1 - a) * 30
            t = lg.resize((int(lg.width * s), int(lg.height * s)), Image.LANCZOS); lay.alpha_composite(t, (int(W / 2 - t.width / 2), int(120 + dy)))
            dl_.text((W / 2, 400 + dy), name, font=F(fit(name, W * .9, 66, FXB), FXB), fill=name_col + (255,), anchor='mt')
            dl_.text((W / 2, 488 + dy), 'Nicotine-free herbal aroma diffuser', font=F(38, FM), fill=ink + (235,), anchor='mt')
            dl_.text((W / 2, 540 + dy), 'Not a stop-smoking product', font=F(28, FM), fill=ink + (170,), anchor='mt')
            lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a)))
            im.alpha_composite(lay)
        return im
    f.lands = lambda: [dl + drop_state(kind, 99)[3] for _, _, dl in pens]
    return f

# ---------------- videos ----------------
E, C = 'pen_energy.png', 'pen_calm.png'
def L(*pairs): return list(pairs)
VIDEOS = {
 '1_punch_energy': dict(bpm=120, td=.32, music='punch', trans=['swipe', 'sweep'], tc=[ORANGE, MINT], shots=[
    (2, page(DG, L(('STILL', OFF), ('SMOKING?', GOLD)), 170)),
    (2, page(ORANGE, L(('STILL', WHITE), ('VAPING?', DG)), 170)),
    (3, page(OFF, L(("IT'S NOT THE", DG), ('NICOTINE.', DG), ("IT'S THE", ORANGE), ('HABIT.', ORANGE)), 140)),
    (3, page(DG, L(('KEEP THE HABIT.', OFF), ('LOSE THE', MINT), ('NICOTINE.', MINT)), 120)),
    (2, page(ORANGE, L(('MEET', WHITE), ('ENERGY', DG)), 190)),
    (4, plist(DG, "WHAT'S INSIDE", MINT, ['Caffeine', 'Green Tea', 'Peppermint', 'Menthol', 'Vitamin B12'], OFF)),
    (1, page(OFF, L(('ZERO', ORANGE), ('NICOTINE', DG)), 170)),
    (1, page(DG, L(('ZERO', MINT), ('TOBACCO', OFF)), 170)),
    (1, page(ORANGE, L(('NO', WHITE), ('SMOKE', DG)), 200)),
    (1, page(OFF, L(('NO', ORANGE), ('BATTERIES', DG)), 170)),
    (2, page(DG, L(('600', GOLD), ('USES', OFF)), 240)),
    (3, page(ORANGE, L(('BIN THE CIGS.', WHITE), ('BIN THE VAPE.', DG)), 120)),
    (8, end_drop(DG, [(E, .5, .0)], 'gravity', 'ENERGY  ·  AROMA DIFFUSER', GOLD)),
 ]),
 '2_strobe_energy_calm': dict(bpm=140, td=.26, music='hard', trans=['zoom', 'spin'], tc=[None, None], shots=[
    (2, page(DG2, L(('SMOKING?', OFF),), 230)),
    (2, page(MINT, L(('VAPING?', DG),), 230)),
    (2, page(DG2, L(('DONE.', MINT),), 260)),
    (1, page(ORANGE, L(('NO', WHITE), ('NICOTINE', DG2)), 200)),
    (1, page(PURPLE, L(('NO', WHITE), ('TOBACCO', WHITE)), 200)),
    (1, page(DG2, L(('NO', MINT), ('SMOKE', OFF)), 230)),
    (1, page(OFF, L(('NO', DG), ('BATTERIES', DG)), 200)),
    (2, page(DG2, L(('JUST THE', OFF), ('HABIT.', MINT)), 200)),
    (2, page(ORANGE, L(('ENERGY',  WHITE),), 260)),
    (2, page(PURPLE, L(('CALM', WHITE),), 300)),
    (2, page(MINT, L(('600', DG), ('USES', DG)), 260)),
    (3, page(DG2, L(('BIN THE', OFF), ('VAPE.', MINT)), 220)),
    (9, end_drop(DG, [(E, .38, 0), (C, .62, .22)], 'spin', 'ENERGY  ·  CALM', MINT)),
 ]),
 '3_clean_calm': dict(bpm=100, td=.6, music='soft', trans=['blur', 'circle'], tc=[None, None], shots=[
    (3, page(OFF, L(('thinking of ditching', DG), ('the vape?', DG)), 86, FL, 5, 1.35)),
    (3, page(MINTL, L(("it's the habit", DG), ("you'd miss.", DG)), 86, FL, 5, 1.35)),
    (4, page(OFF, L(('the hand.', DG), ('the breath.', DG), ('the pause.', PURPLE)), 92, FL, 6, 1.35)),
    (3, page(LILACL, L(('keep that.', DG), ('lose the nicotine.', PURPLE)), 86, FL, 5, 1.35)),
    (3, page(OFF, L(('calm.', PURPLE), ('herbal aroma diffuser.', DG)), 74, FM, 4, 1.4)),
    (4, page(MINTL, L(("what's inside", PURPLE), ('lavender · ashwagandha', DG), ('l-theanine · lemon balm', DG)), 68, FL, 3, 1.5)),
    (4, page(OFF, L(('zero nicotine.', DG), ('zero tobacco.', DG), ('no batteries.', PURPLE)), 86, FL, 5, 1.4)),
    (2, page(LILACL, L(('600 uses.', DG),), 110, FL, 8)),
    (8, end_drop(OFF, [(C, .5, 0)], 'slow', 'CALM  ·  AROMA DIFFUSER', PURPLE, 'logo_dark.png', DG)),
 ]),
 '4_liquid_energy_calm': dict(bpm=120, td=.5, music='punch', trans=['liquid', 'split'], tc=[MINT, None], shots=[
    (2, page(DG, L(('SMOKING?', OFF),), 220)),
    (2, page(DG2, L(('VAPING?', MINT),), 220)),
    (3, page(OFF, L(("IT'S THE", DG), ('HABIT.', DG)), 200)),
    (2, page(DG, L(('KEEP THE', OFF), ('HABIT.', MINT)), 190)),
    (3, page(MINT, L(('LOSE THE', DG), ('NICOTINE.', DG)), 170)),
    (3, page(ORANGE, L(('ENERGY', WHITE), ('for the day.', DG)), 200)),
    (3, page(PURPLE, L(('CALM', WHITE), ('for the night.', LILACL)), 230)),
    (2, page(DG, L(('600 USES', OFF), ('EACH', MINT)), 180)),
    (3, page(OFF, L(('BIN THE VAPE.', DG), ('KEEP THE HABIT.', ORANGE)), 120)),
    (8, end_drop(DG, [(E, .38, 0), (C, .62, .38)], 'duo', 'ENERGY  ·  CALM', MINT)),
 ]),
}
LIQ_COLS = [MINT, ORANGE, PURPLE, MINT]

def render(key, out_root=None):
    cfg = VIDEOS[key]; beat = 60 / cfg['bpm']; shots = cfg['shots']; td = cfg['td']
    out = f'{out_root or D}/v_{key}'; os.makedirs(out, exist_ok=True)
    for x in os.listdir(out): os.remove(f'{out}/{x}')
    st = []; t = 0
    for b, s in shots: st.append((t, b * beat, s)); t += b * beat
    total = t; N = int(round(total * FPS))
    for i in range(N):
        tt = i / FPS
        j = max(n for n, (s0, _, _) in enumerate(st) if s0 <= tt + 1e-6)
        s0, d, fn = st[j]; k = tt - s0
        im = fn(k, d)
        if j > 0 and k < td and j < len(st):
            ps0, pd, pfn = st[j - 1]
            a = pfn(pd + k * .3, pd)
            kind = cfg['trans'][(j - 1) % len(cfg['trans'])]
            col = cfg['tc'][(j - 1) % len(cfg['tc'])]
            if kind == 'liquid': col = LIQ_COLS[(j // 2) % len(LIQ_COLS)]
            p = k / td
            im = TRANS[kind](a, im, p, col) if col is not None else TRANS[kind](a, im, p)
        im.convert('RGB').save(f'{out}/f{i:04d}.jpg', quality=92)
    cuts = [s0 for s0, _, _ in st[1:]]
    endf = shots[-1][1]; lands = [st[-1][0] + x for x in endf.lands()]
    json.dump(dict(dur=total, bpm=cfg['bpm'], cuts=cuts, lands=lands, music=cfg['music'], end_beats=shots[-1][0], td=td), open(f'{out}.json', 'w'))
    return total

if __name__ == '__main__':
    for k in sys.argv[1:]:
        print(k, round(render(k), 3), flush=True)
