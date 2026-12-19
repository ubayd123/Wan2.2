"""filttr CASE FILE 001: classified-dossier edit, every field typed in white and answered in red.
Frames -> frames/f%04d.jpg, timeline + sound cues -> cf.json  (python3 cf.py [--json | t1 t2 ... for test frames])"""
import sys, os, math, json, random
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.dirname(HERE)
sys.path.insert(0, f'{SP}/filtr')
from gen6 import (W, H, FPS, F, FB, FXB, FM, ease, eio, ebk, DG, DG2, OFF, MINT, ORANGE, PURPLE, LILAC,
                  header2, pill, pen_img, shadow, img, FLOOR, PHT, E, C)
MONO = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-'
MB, MXB, MM = MONO + 'Bold.ttf', MONO + 'ExtraBold.ttf', MONO + 'Medium.ttf'
SERIF = '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
RED = (232, 36, 44); GREYL = (150, 160, 157); DENIM = (34, 52, 82)
OUT = f'{HERE}/frames'

# ---------------------------------------------------------------- timeline (all from the voiceover)
VJ = json.load(open(f'{HERE}/voice.json')); FS = VJ['fields']
def fl(n): return FS[n - 1]
def vw(n, j): return fl(n)['v_words'][j]['s']
SHOTS = [('mug', 0.), ('scan', fl(3)['l_start'] - .05), ('tiles', fl(4)['l_start'] - .05), ('variants', fl(8)['l_start'] - .05),
         ('print', fl(9)['l_start'] - .05), ('enemies', fl(10)['l_start'] - .05), ('pocket', fl(11)['l_start'] - .05),
         ('risk', fl(12)['l_start'] - .05), ('timer', fl(13)['l_start'] - .05), ('end', fl(13)['v_end'] + .22)]
SH = dict(SHOTS); T_END = SH['end']
END = T_END + 3.3
N = int(round(END * FPS))
DROP_T = .34                                             # pens fall into the pocket in this long
HITS = [(f['v_start'], 1.0) for f in FS] + [(vw(1, 0), .6), (vw(10, 1), .85), (vw(10, 2), .85), (vw(12, 2), .7), (vw(13, 3), .5),
        (vw(11, 1) + DROP_T, .7), (T_END, 1.3)]
def shot_at(t):
    cur = SHOTS[0]
    for s in SHOTS:
        if t >= s[1]: cur = s
    return cur
def field_at(t):
    cur = None
    for i, f in enumerate(FS):
        if t >= f['l_start'] - .05: cur = i
    return cur

# ---------------------------------------------------------------- helpers
_C = {}
def cached(key, fn):
    if key not in _C: _C[key] = fn()
    return _C[key]
def alpha(im, a):
    if a >= .999: return im
    im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * max(0., a)))); return im
def scaled(im, s):
    if abs(s - 1) < .005: return im
    return im.resize((max(2, int(im.width * s)), max(2, int(im.height * s))), Image.BICUBIC)
def put(dst, spr, cx, cy, s=1., a=1.):
    if a <= .01: return
    sp = alpha(scaled(spr, s), a); dst.alpha_composite(sp, (int(cx - sp.width / 2), int(cy - sp.height / 2)))
def text_sprite(txt, size, path, col, pad=10):
    key = ('ts', txt, size, path, col)
    if key not in _C:
        f = F(size, path); b = f.getbbox(txt)
        im = Image.new('RGBA', (b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), txt, font=f, fill=col + (255,) if len(col) == 3 else col)
        _C[key] = im
    return _C[key]
def glow_sprite(spr, rad, col, strength=1.):
    key = ('gl', id(spr), rad, col, strength)
    if key not in _C:
        pad = rad * 2; g = Image.new('RGBA', (spr.width + 2 * pad, spr.height + 2 * pad), (0, 0, 0, 0))
        m = Image.new('L', g.size, 0); m.paste(spr.getchannel('A'), (pad, pad))
        m = m.filter(ImageFilter.GaussianBlur(rad)).point(lambda v: min(255, int(v * strength)))
        g = Image.new('RGBA', g.size, col + (0,)); g.putalpha(m); _C[key] = g
    return _C[key]
def pen(fn, h, mode='col'):
    key = ('pen', fn, h, mode)
    if key not in _C:
        p0 = img(fn); p = pen_img(fn, h / p0.height)
        if mode == 'bw':
            a = np.asarray(p).astype(np.float32); l = a[..., :3] @ np.array([.3, .59, .11])
            l = np.clip((l - 128) * 1.35 + 128, 0, 255); a[..., :3] = l[..., None]
            p = Image.fromarray(a.astype(np.uint8), 'RGBA')
        _C[key] = p
    return _C[key]
def corners(d, x0, y0, x1, y1, ln, col, w):
    for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line((x, y, x + sx * ln, y), fill=col, width=w); d.line((x, y, x, y + sy * ln), fill=col, width=w)
def stamp_sprite(txt, size, col=RED, rot=-13, border=True, seed=1):
    key = ('st', txt, size, col, rot)
    if key not in _C:
        f = F(size, FB); tw = f.getlength(txt); pad = size * .28
        w, h = int(tw + pad * 2 + 20), int(size * 1.15 + pad * 2)
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        if border:
            d.rounded_rectangle((6, 6, w - 7, h - 7), size * .12, outline=col + (255,), width=max(6, size // 9))
        d.text((w / 2, h / 2 + size * .04), txt, font=f, fill=col + (255,), anchor='mm')
        rng = np.random.default_rng(seed); a = np.asarray(im.getchannel('A')).astype(np.float32)
        holes = rng.random((h // 4 + 1, w // 4 + 1)); holes = np.kron(holes, np.ones((4, 4)))[:h, :w]
        a *= np.where(holes > .86, .15, 1.) * (.82 + .18 * rng.random((h, w)))
        im.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
        _C[key] = im.rotate(rot, Image.BICUBIC, expand=True)
    return _C[key]

# ---------------------------------------------------------------- background + HUD
def bg_static():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((xx - W / 2) / W, (yy - H * .4) / H * 1.15)
    a = np.array([17, 22, 22], np.float32) * np.clip(1.4 - 1.7 * r, .3, 1.25)[..., None]
    g = np.zeros((H, W), np.float32); g[:, 30::60] = 1; g[30::60, :] = 1
    a += g[..., None] * 6
    s = np.zeros((H, 1, 1), np.float32); s[::6] = 1; a -= s * 3
    return a
YY = np.arange(H, dtype=np.float32)[:, None, None]
def background(t):
    a = cached('bg', bg_static).copy()
    yb = (t * 260) % (H + 400) - 200
    a += 9 * np.exp(-((YY - yb) / 90) ** 2)
    return a
def hud(im, t, fi):
    d = ImageDraw.Draw(im)
    d.text((64, 122), 'CASE FILE #001', font=F(31, MB), fill=OFF + (230,), anchor='ls')
    d.text((64, 160), f'FIELD {fi + 1:02d} / 13' if fi is not None else 'FIELD -- / 13', font=F(24, MM), fill=GREYL + (210,), anchor='ls')
    if int(t * 2.2) % 2 == 0: d.ellipse((W - 186, 99, W - 164, 121), fill=RED + (255,))
    d.text((W - 64, 122), 'REC', font=F(31, MB), fill=OFF + (230,), anchor='rs')
    d.text((W - 64, 160), f'00:00:{int(t):02d}:{int((t % 1) * 30):02d}', font=F(24, MM), fill=GREYL + (210,), anchor='rs')
    d.line((64, 184, W - 64, 184), fill=(255, 255, 255, 46), width=2)
def frame_corners(lay):
    corners(ImageDraw.Draw(lay), 58, 222, W - 58, 1162, 46, (255, 255, 255, 110), 3)

# ---------------------------------------------------------------- captions: label typed (white mono), value stamped (red serif)
CAP_LY, CAP_VY, CAP_MW = 1246, 1282, 900
def cap_back():
    a = np.zeros((H, W), np.float32); y = np.arange(H)[:, None]
    a[:] = np.clip((y - 1110) / 130, 0, 1) * np.clip((1720 - y) / 140, 0, 1) * 205
    im = Image.new('RGBA', (W, H), (4, 6, 6, 0)); im.putalpha(Image.fromarray(a.astype(np.uint8))); return im
def value_layout(fi):
    key = ('vl', fi)
    if key in _C: return _C[key]
    f = FS[fi]; words = [w['w'] for w in f['v_words']]
    sents = [[]]
    for w in words:
        sents[-1].append(w)
        if w.endswith('.') and w is not words[-1]: sents.append([])
    lines = None
    for size in range(104, 56, -4):                           # 1) whole value on one line, big
        fnt = F(size, SERIF); sp = fnt.getlength(' ')
        if size >= 84 and fnt.getlength(' '.join(words)) <= CAP_MW: lines = [words]; break
        if len(sents) == 2 and size >= 80 and all(fnt.getlength(' '.join(x)) <= CAP_MW for x in sents): lines = sents; break
    if lines is None:
        for size in range(104, 56, -4):                       # 2) greedy wrap
            fnt = F(size, SERIF); sp = fnt.getlength(' '); lines = [[]]; wid = 0
            for w in words:
                wl = fnt.getlength(w)
                if lines[-1] and wid + sp + wl > CAP_MW: lines.append([]); wid = 0
                wid += (sp if lines[-1] else 0) + wl; lines[-1].append(w)
            if len(lines) <= (2 if size >= 76 else 3): break
    out = []; k = 0; lh = size * 1.06
    for li, ln in enumerate(lines):
        lw = sum(fnt.getlength(w) for w in ln) + sp * (len(ln) - 1); x = W / 2 - lw / 2
        for w in ln:
            wl = fnt.getlength(w); out.append((w, x + wl / 2, CAP_VY + li * lh + size * .55, size, f['v_words'][k]['s'])); x += wl + sp; k += 1
    _C[key] = out; return out
def cap_mask():
    y = np.arange(H)[:, None] * np.ones((1, W)); return Image.fromarray((np.clip((1205 - y) / 45, 0, 1) * 255).astype(np.uint8))
def caption(im, t, fi):
    if fi is None: return
    f = FS[fi]
    im.alpha_composite(cached('capbg', cap_back))
    lab = f['label'] + ':'; fnt = F(44, MB); full = fnt.getlength(lab); x0 = W / 2 - full / 2
    k = t - f['l_start']; dur = max(.2, (f['l_end'] - f['l_start']) * .75)
    n = len(lab) if k >= dur else max(0, int(len(lab) * k / dur) + 1)
    d = ImageDraw.Draw(im)
    if n > 0: d.text((x0, CAP_LY), lab[:n], font=fnt, fill=OFF + (240,), anchor='ls')
    if n < len(lab) or (int(t * 3) % 2 == 0 and t < f['v_start']):
        cx = x0 + fnt.getlength(lab[:n]) + 6; d.rectangle((cx, CAP_LY - 34, cx + 22, CAP_LY + 4), fill=OFF + (220,))
    for w, cx, cy, size, s in value_layout(fi):
        if t < s: continue
        q = t - s; spr = text_sprite(w, size, SERIF, RED, pad=6)
        put(im, glow_sprite(spr, 14, RED, .9), cx, cy, 1 + .32 * (1 - ease(q / .12)), .55 * ease(q / .05))
        put(im, spr, cx, cy, 1 + .32 * (1 - ease(q / .12)), ease(q / .05))

# ---------------------------------------------------------------- shot 1+2: mugshot + target lock
def mug_static():
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((96, 250, W - 96, 1140), fill=(30, 34, 34, 255))
    for j in range(18):
        y = 1120 - j * 50; thick = j % 2 == 0
        d.line((110, y, W - 110, y), fill=(205, 212, 208, 120 if thick else 55), width=3 if thick else 2)
        if thick:
            d.line((110, y, 150, y), fill=(230, 235, 232, 200), width=4); d.line((W - 150, y, W - 110, y), fill=(230, 235, 232, 200), width=4)
    for fn, x in ((E, 470), (C, 610)):
        p = pen(fn, 720, 'bw'); lay.alpha_composite(p, (int(x - p.width / 2), 1120 - p.height))
    d.rectangle((318, 1032, 762, 1150), fill=(8, 9, 9, 255)); d.rectangle((318, 1032, 762, 1150), outline=(226, 230, 228, 210), width=3)
    d.text((540, 1080), 'FILTTR', font=F(54, MXB), fill=OFF + (255,), anchor='mm')
    d.text((540, 1127), 'CASE 001  ·  19.12.26', font=F(25, MM), fill=GREYL + (255,), anchor='mm')
    return lay
def zoom(lay, z, cx, cy):
    if z <= 1.001: return lay
    w, h = W / z, H / z; x0 = min(max(0, cx - w / 2), W - w); y0 = min(max(0, cy - h / 2), H - h)
    return lay.transform((W, H), Image.EXTENT, (x0, y0, x0 + w, y0 + h), Image.BICUBIC)
def mug(t):
    lay = cached('mug', mug_static).copy()
    s1 = fl(1)['v_start']
    if t >= s1:
        q = t - s1; st = stamp_sprite('CLASSIFIED', 82, seed=3)
        put(lay, st, 680, 500, 1 + .9 * (1 - ease(q / .1)), ease(q / .05))
    t2 = fl(2)['l_start']
    z = 1 + .035 * t / 2 if t < t2 else 1.07 + .2 * ease((t - t2) / .14) + .03 * (t - t2)
    lay = zoom(lay, z, 540, 640 if t < t2 else 560)
    if t >= t2 + .08:
        q = t - t2 - .08; s = 1 + .6 * (1 - ease(q / .22)); a = ease(q / .1)
        hw, hh = 215 * s, 330 * s; d = ImageDraw.Draw(lay)
        corners(d, 540 - hw, 640 - hh, 540 + hw, 640 + hh, 70, RED + (int(255 * a),), 7)
        d.line((540 - 34, 640, 540 + 34, 640), fill=RED + (int(200 * a),), width=3); d.line((540, 640 - 34, 540, 640 + 34), fill=RED + (int(200 * a),), width=3)
        if t >= fl(2)['v_start']:
            d.text((540 - hw, 640 - hh - 16), 'TARGET ACQUIRED', font=F(30, MB), fill=RED + (255,), anchor='ls')
    return lay

# ---------------------------------------------------------------- shot 3: scan + analysis panel
PANEL = [('COMPOSITION', 'HERBAL'), ('COMBUSTION', 'NONE'), ('POWER SOURCE', 'NONE'), ('ORIGIN', None), ('CLEARANCE', None)]
def scan_static():
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x in range(100, 560, 30): d.line((x, 260, x, 1130), fill=(120, 200, 190, 22), width=1)
    for y in range(260, 1131, 30): d.line((100, y, 560, y), fill=(120, 200, 190, 22), width=1)
    for fn, x in ((E, 270), (C, 390)):
        p = pen(fn, 720, 'bw'); lay.alpha_composite(p, (int(x - p.width / 2), 1110 - p.height))
    d.line((150, 390, 150, 1110), fill=(220, 225, 222, 150), width=2)
    for y in (390, 1110): d.line((136, y, 164, y), fill=(220, 225, 222, 150), width=2)
    d.rounded_rectangle((572, 330, 1010, 830), 10, fill=(10, 13, 13, 225), outline=(255, 255, 255, 70), width=2)
    d.text((598, 382), 'ANALYSIS', font=F(30, MB), fill=OFF + (235,), anchor='ls'); d.line((598, 398, 984, 398), fill=(255, 255, 255, 60), width=2)
    return lay
def scan(t):
    lay = cached('scan', scan_static).copy(); d = ImageDraw.Draw(lay)
    f = fl(3); t0 = SH['scan']; k = t - t0
    for j, (a_, b_) in enumerate(PANEL):
        tj = t0 + .12 + j * .16
        if t < tj: continue
        y = 452 + j * 62; d.text((598, y), a_, font=F(25, MM), fill=GREYL + (230,), anchor='ls')
        if b_: d.text((984, y), b_, font=F(25, MB), fill=OFF + (240,), anchor='rs')
        else:
            ww = int(150 * ease((t - tj) / .15)); d.rectangle((984 - ww, y - 22, 984, y + 4), fill=(0, 0, 0, 255)); d.rectangle((984 - ww, y - 22, 984, y + 4), outline=(80, 80, 80, 160), width=1)
    if t >= f['v_start']:
        q = t - f['v_start']; a = ease(q / .06); d.rounded_rectangle((598, 748, 984, 804), 6, outline=RED + (int(255 * a),), width=3)
        d.text((791, 785), 'MATCH: AROMA DIFFUSER', font=F(25, MB), fill=RED + (int(255 * a),), anchor='ms')
    y = 380 + (1110 - 380) * ((k / .85) % 1)                     # laser sweep
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for r_, al in ((40, 30), (18, 70), (6, 150)): gd.rectangle((110, y - r_, 560, y + r_), fill=RED + (al,))
    lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(10))); d.line((110, y, 560, y), fill=(255, 120, 110, 255), width=3)
    return lay

# ---------------------------------------------------------------- shot 4: four status tiles
def icon(kind, s=200, col=OFF):
    key = ('icon', kind, s)
    if key in _C: return _C[key]
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = col + (255,); w = max(5, s // 28); m = s / 2
    if kind == 'molecule':
        hx = [(m - 38 + 46 * math.cos(math.radians(30 + 60 * k)), m + 46 * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
        d.polygon(hx, outline=c, width=w)
        cxp = m + 58 + 4; pt = [(cxp + 36 * math.cos(math.radians(180 + 72 * k)), m + 36 * math.sin(math.radians(180 + 72 * k))) for k in range(5)]
        d.line((hx[0], pt[0]), fill=c, width=w); d.polygon(pt, outline=c, width=w)
        for p in (hx[2], hx[4], pt[2]): d.ellipse((p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9), fill=c)
        d.line((hx[3][0], hx[3][1], hx[3][0] - 22, hx[3][1] - 14), fill=c, width=w)
    elif kind == 'smoke':
        for j, x in enumerate((m - 44, m, m + 44)):
            pts = [(x + 16 * math.sin(yy / 22 + j * 1.7), s * .86 - yy) for yy in range(0, int(s * .72), 4)]
            d.line(pts, fill=c, width=w, joint='curve')
    elif kind == 'cloud':
        mk = Image.new('L', (s, s), 0); md = ImageDraw.Draw(mk)
        for cx_, cy_, r_ in ((m - 40, m + 14, 36), (m + 4, m - 10, 50), (m + 48, m + 16, 34)): md.ellipse((cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_), fill=255)
        md.rounded_rectangle((m - 76, m + 10, m + 82, m + 50), 20, fill=255)
        ring = ImageChops.subtract(mk, mk.filter(ImageFilter.MinFilter(2 * (w // 2) + 1)))
        im.paste(Image.new('RGBA', (s, s), c), (0, 0), ring)
        for j in range(3): d.line((m - 40 + j * 40, m + 66, m - 48 + j * 40, m + 84), fill=c, width=w)
    elif kind == 'battery':
        d.rounded_rectangle((m - 78, m - 42, m + 66, m + 42), 12, outline=c, width=w); d.rectangle((m + 66, m - 16, m + 80, m + 16), fill=c)
        for j in range(3): d.rectangle((m - 64 + j * 44, m - 28, m - 34 + j * 44, m + 28), fill=col + (150,))
    elif kind == 'lighter':
        d.rounded_rectangle((m - 36, m - 22, m + 36, m + 86), 12, outline=c, width=w)
        d.rectangle((m - 36, m - 64, m + 20, m - 22), outline=c, width=w); d.ellipse((m + 18, m - 66, m + 46, m - 38), outline=c, width=w)
        d.rectangle((m - 26, m - 82, m - 4, m - 64), fill=c)
    elif kind == 'plug':
        d.rounded_rectangle((m - 56, m - 40, m + 56, m + 46), 14, outline=c, width=w)
        d.rectangle((m - 9, m - 92, m + 9, m - 40), fill=c)
        for x in (m - 36, m + 20): d.rectangle((x, m - 70, x + 16, m - 40), fill=c)
        d.line([(m, m + 46), (m, m + 70), (m + 30, m + 90), (m + 70, m + 84)], fill=c, width=w, joint='curve')
    elif kind == 'ashtray':
        d.ellipse((m - 86, m - 30, m + 86, m + 40), outline=c, width=w); d.ellipse((m - 58, m - 14, m + 58, m + 26), outline=c, width=w)
        d.arc((m - 86, m - 6, m + 86, m + 64), 0, 180, fill=c, width=w)
        for x in (m - 10, m + 50, m - 70): d.rectangle((x, m - 34, x + 20, m - 20), fill=(0, 0, 0, 0)); d.line((x, m - 26, x + 20, m - 26), fill=(0, 0, 0, 0), width=1)
    _C[key] = im; return im
def no_sign(s=240):
    key = ('no', s)
    if key not in _C:
        im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = s // 13
        d.ellipse((w, w, s - w, s - w), outline=RED + (255,), width=w)
        r = s / 2 - w * 1.5; a = math.radians(45)
        d.line((s / 2 - r * math.cos(a), s / 2 - r * math.sin(a), s / 2 + r * math.cos(a), s / 2 + r * math.sin(a)), fill=RED + (255,), width=w)
        _C[key] = im
    return _C[key]
TILES = [(4, 'NICOTINE', 'molecule', 'ZERO', 330, 470), (5, 'SMOKE', 'smoke', 'NONE', 750, 470),
         (6, 'VAPOUR', 'cloud', 'NONE', 330, 880), (7, 'BATTERY', 'battery', 'NOT REQUIRED', 750, 880)]
def tile_img(name, kind):
    key = ('tile', name)
    if key not in _C:
        im = Image.new('RGBA', (380, 370), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, 379, 369), 18, fill=(12, 15, 15, 230), outline=(255, 255, 255, 60), width=2)
        im.alpha_composite(icon(kind), (90, 40)); d.text((190, 300), name, font=F(34, MB), fill=OFF + (240,), anchor='ms')
        _C[key] = im
    return _C[key]
def tiles(t):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for n, name, kind, val, cx, cy in TILES:
        f = fl(n); t0 = f['l_start'] - .04
        if t < t0: continue
        q = t - t0; put(lay, tile_img(name, kind), cx, cy + 30 * (1 - ease(q / .16)), .9 + .1 * ease(q / .16), ease(q / .1))
        if t >= f['v_start']:
            q = t - f['v_start']; put(lay, no_sign(), cx, cy - 45, 1 + .55 * (1 - ease(q / .1)), ease(q / .05))
            d = ImageDraw.Draw(lay); d.text((cx, cy + 168), val, font=F(28, MB), fill=RED + (int(255 * ease(q / .08)),), anchor='ms')
    return lay

# ---------------------------------------------------------------- shot 5: variants (first colour)
def variants_static():
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.ellipse((60, 300, 600, 1150), fill=ORANGE + (70,)); d.ellipse((480, 300, 1020, 1150), fill=PURPLE + (85,))
    lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(90)))
    ImageDraw.Draw(lay).line((540, 240, 540, 1140), fill=(255, 255, 255, 50), width=2)
    return lay
def variants(t):
    lay = cached('var', variants_static).copy(); f = fl(8); t0 = SH['variants']; q = t - t0
    for fn, x, side, wi, name, col in ((E, 300, -1, 0, 'ENERGY', ORANGE), (C, 780, 1, 1, 'CALM', LILAC)):
        p = pen(fn, 780); xx = x + side * 700 * (1 - ease(q / .24))
        tw = vw(8, wi)
        if t >= tw:
            k = t - tw; gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((x - 150, 380, x + 150, 1100), fill=col + (int(110 * (1 - .6 * ease(k / .5))),))
            lay.alpha_composite(gl.filter(ImageFilter.GaussianBlur(50)))
            spr = text_sprite(name, 78, FB, col); put(lay, spr, x, 300, 1 + .3 * (1 - ease(k / .12)), ease(k / .06))
        shadow(lay, xx, 1130, 150, .8)
        lay.alpha_composite(p, (int(xx - p.width / 2), 1130 - p.height))
    return lay

# ---------------------------------------------------------------- shot 6: fingerprint scan
def print_static():
    w, h = 600, 760; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); cx, cy = 300., 330.
    x0_, y0_ = xx - cx, yy - cy
    x = x0_ + 13 * np.sin(y0_ / 47) + 7 * np.sin(y0_ / 19 + x0_ / 53)        # organic warp
    y = y0_ + 11 * np.sin(x0_ / 41) + 6 * np.cos(x0_ / 23 - y0_ / 37)
    f_whorl = np.sqrt((x * 1.0) ** 2 + (y * .8) ** 2) * 1.0                     # core loop
    f_arch = (y - 60) - .0019 * x ** 2 + 165                                     # arches across the base
    f_top = -(y + 40) - .0012 * x ** 2 + 150                                      # arches over the top
    wb = 1 / (1 + np.exp(-(y - 120) / 38)); wt = 1 / (1 + np.exp((y + 150) / 40))
    f = f_whorl * (1 - wb - wt) + f_arch * wb + f_top * wt
    f += 4.5 * np.sin(x / 37 + y / 61) + 3 * np.cos(y / 29 - x / 83)
    v = .5 + .5 * np.cos(2 * np.pi * f / (15.5 * (1 + .08 * np.sin(x / 90 + y / 70))))
    ridge = np.clip((v - .58) / .2, 0, 1)
    rng = np.random.default_rng(4); br = Image.fromarray((rng.random((h // 12, w // 12)) * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)
    ridge *= np.where(np.asarray(br) > 236, .15, 1.)                              # a few ridge breaks
    m = np.clip((1 - np.hypot(x / 262, (y + 10) / 338)) * 7, 0, 1)
    a = ridge * m * 215
    im = Image.new('RGBA', (w, h), (225, 232, 228, 0)); im.putalpha(Image.fromarray(a.astype(np.uint8)))
    tint = Image.new('RGBA', (w, h), RED + (0,)); tint.putalpha(im.getchannel('A'))
    return im, tint
MARKS = [(0, 'HAND', 160, 250), (2, 'HABIT', 470, 420), (4, 'FIVE MINUTES', 200, 600)]
def fprint(t):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); pim, tint = cached('fp', print_static)
    f = fl(9); t0 = SH['print']; q = t - t0; ox, oy = 240, 300
    lay.alpha_composite(alpha(pim, ease(q / .15)), (ox, oy))
    y = (q / .9 % 1) * 760; part = tint.crop((0, 0, 600, max(1, int(y))))
    lay.alpha_composite(alpha(part, .55), (ox, oy))
    d = ImageDraw.Draw(lay); d.line((ox - 20, oy + y, ox + 620, oy + y), fill=(255, 110, 100, 230), width=4)
    for j, name, mx, my in MARKS:
        tj = vw(9, j)
        if t < tj: continue
        k = ease((t - tj) / .1); X, Y = ox + mx, oy + my; d.ellipse((X - 16, Y - 16, X + 16, Y + 16), outline=RED + (int(255 * k),), width=5)
        lx = X + (150 if mx < 300 else -150); d.line((X + (16 if lx > X else -16), Y, lx, Y), fill=RED + (int(255 * k),), width=3)
        d.text((lx + (8 if lx > X else -8), Y + 10), name, font=F(28, MB), fill=OFF + (int(255 * k),), anchor='ls' if lx > X else 'rs')
    st = 'MATCH  100%' if t >= vw(9, 6) else 'SCANNING' + '.' * (int(q * 6) % 4)
    d.text((540, 1120), st, font=F(34, MB), fill=(RED if t >= vw(9, 6) else GREYL) + (255,), anchor='ms')
    return lay

# ---------------------------------------------------------------- shot 7: known enemies
ENEM = [('LIGHTERS', 'lighter', 215), ('CHARGERS', 'plug', 540), ('ASHTRAYS', 'ashtray', 865)]
def enemy_card(name, kind):
    key = ('card', name)
    if key not in _C:
        im = Image.new('RGBA', (290, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, 289, 419), 16, fill=(12, 15, 15, 235), outline=(255, 255, 255, 60), width=2)
        d.text((145, 52), 'WANTED', font=F(26, MB), fill=GREYL + (230,), anchor='ms'); d.line((40, 68, 250, 68), fill=(255, 255, 255, 50), width=2)
        im.alpha_composite(icon(kind, 220), (35, 100)); d.text((145, 380), name, font=F(32, MB), fill=OFF + (240,), anchor='ms')
        _C[key] = im
    return _C[key]
def x_mark(s=250):
    key = ('x', s)
    if key not in _C:
        im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = s // 11
        d.line((w, w, s - w, s - w), fill=RED + (255,), width=w); d.line((s - w, w, w, s - w), fill=RED + (255,), width=w); _C[key] = im
    return _C[key]
def enemies(t):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); t0 = SH['enemies']
    for j, (name, kind, cx) in enumerate(ENEM):
        q = t - t0 - j * .07
        if q < 0: continue
        put(lay, enemy_card(name, kind), cx, 690 + 60 * (1 - ease(q / .2)), 1., ease(q / .12))
        tw = vw(10, j)
        if t >= tw:
            k = t - tw; put(lay, x_mark(), cx, 660, 1 + .6 * (1 - ease(k / .1)), ease(k / .05))
    return lay

# ---------------------------------------------------------------- shot 8: containment -> back pocket
PK = [(292, 520), (788, 520), (768, 968), (540, 1060), (312, 968)]
def pocket_static():
    rng = np.random.default_rng(5); yy, xx = np.mgrid[0:H, 0:W]
    tw = (np.sin((xx + yy) * .9) * .5 + .5) * 10 + rng.normal(0, 5, (H, W))
    den = np.array(DENIM, np.float32)[None, None] + tw[..., None] * np.array([.6, .7, 1.])
    base = Image.fromarray(np.clip(den, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    mk = Image.new('L', (W, H), 0); ImageDraw.Draw(mk).rounded_rectangle((80, 236, W - 80, 1146), 16, fill=255)
    back = Image.new('RGBA', (W, H), (0, 0, 0, 0)); back.paste(base, (0, 0), mk)
    front = Image.new('RGBA', (W, H), (0, 0, 0, 0)); pm = Image.new('L', (W, H), 0); ImageDraw.Draw(pm).polygon(PK, fill=255)
    lighter = Image.fromarray(np.clip(den * 1.22 + 6, 0, 255).astype(np.uint8), 'RGB').convert('RGBA'); front.paste(lighter, (0, 0), pm)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon([(x + 6, y + 10) for x, y in PK], fill=(0, 0, 0, 120))
    front = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), front)
    d = ImageDraw.Draw(front); st = (214, 150, 74, 235)
    def dashed(p0, p1, gap=16):
        L = math.dist(p0, p1); n = int(L / gap)
        for k in range(0, n, 2):
            a, b = k / n, min(1, (k + 1) / n); d.line((p0[0] + (p1[0] - p0[0]) * a, p0[1] + (p1[1] - p0[1]) * a, p0[0] + (p1[0] - p0[0]) * b, p0[1] + (p1[1] - p0[1]) * b), fill=st, width=4)
    for ins in (16, 30):
        q = [(292 + ins, 520 + 34), (788 - ins, 520 + 34), (768 - ins, 968 - ins * .4), (540, 1060 - ins), (312 + ins, 968 - ins * .4)]
        for k in range(1, 5): dashed(q[k], q[(k + 1) % 5] if k < 4 else q[0])
    for y in (536, 550): dashed((300, y), (780, y))
    for x in (300, 780): d.ellipse((x - 10, 512, x + 10, 532), fill=(196, 132, 70, 255))
    return back, front
def pocket(t):
    back, front = cached('pk', pocket_static); lay = back.copy(); f = fl(11)
    td = vw(11, 1); q = t - td
    for fn, x in ((E, 500), (C, 585)):
        p = pen(fn, 760); yb = 1056
        if q < 0: y = -100
        else: y = -100 + (yb - (-100)) * min(1., ebk(q / DROP_T) if q < DROP_T else 1.)
        if q >= 0: lay.alpha_composite(p, (int(x - p.width / 2), int(y - p.height)))
    lay.alpha_composite(front)
    if t >= vw(11, 0):
        k = t - vw(11, 0); put(lay, stamp_sprite('CONTAINMENT: NONE', 44, rot=-6, seed=5), 540, 1096, 1 + .7 * (1 - ease(k / .1)), ease(k / .05))
    return lay

# ---------------------------------------------------------------- shot 9: risk bars
def risk(t):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); t0 = SH['risk']; q = t - t0
    d.text((540, 360), 'RISK ASSESSMENT', font=F(34, MB), fill=GREYL + (240,), anchor='ms'); d.line((300, 384, 780, 384), fill=(255, 255, 255, 50), width=2)
    rows = [('HABIT', 520, MINT, vw(12, 0), vw(12, 1), 'KEPT', True), ('NICOTINE', 780, RED, vw(12, 2), vw(12, 3), 'LOST', False)]
    for j, (name, y, col, tf, tl, word, fill_up) in enumerate(rows):
        a = ease((q - j * .08) / .15)
        if a <= 0: continue
        d.text((130, y), name, font=F(42, MB), fill=OFF + (int(240 * a),), anchor='ls')
        d.rounded_rectangle((130, y + 26, 950, y + 92), 10, outline=(255, 255, 255, int(110 * a)), width=3)
        if fill_up: lv = ease((t - tf) / .35) if t >= tf else 0.
        else: lv = 1 - ease((t - tf) / .4) if t >= tf else 1.
        if not fill_up and t >= tf and lv > 0 and int(t * 24) % 3 == 0: lv *= .85
        if lv > .005: d.rounded_rectangle((138, y + 34, 138 + int(804 * lv), y + 84), 6, fill=col + (int(235 * a),))
        if t >= tl:
            k = t - tl; spr = text_sprite(word, 46, MXB, col); put(lay, spr, 950 - spr.width / 2 + 10, y - 14, 1 + .4 * (1 - ease(k / .1)), ease(k / .05))
        pct = f'{int(round(lv * 100)):3d}%'; d.text((950, y + 132), pct, font=F(28, MM), fill=GREYL + (int(220 * a),), anchor='rs')
    return lay

# ---------------------------------------------------------------- shot 10: five-minute timer
def timer(t):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); t0 = SH['timer']; q = t - t0
    d.text((540, 430), 'FINAL ADVISORY', font=F(36, MB), fill=GREYL + (240,), anchor='ms'); d.line((330, 456, 750, 456), fill=RED + (200,), width=3)
    tm = vw(13, 4); secs = 300 - (int((t - tm) / .45) + 1 if t >= tm else 0)
    txt = f'{secs // 60:02d}:{secs % 60:02d}'
    spr = text_sprite(txt, 250, MXB, RED); tp = vw(13, 3); s = 1 + .1 * (1 - ease((t - tp) / .25)) if t >= tp else 1.
    put(lay, glow_sprite(spr, 30, RED, 1.2), 540, 720, s, .7 * ease(q / .1)); put(lay, spr, 540, 720, s, ease(q / .1))
    d.text((540, 920), 'DO NOT UNDERESTIMATE', font=F(30, MB), fill=OFF + (int(200 * ease((q - .2) / .2)),), anchor='ms')
    return lay

# ---------------------------------------------------------------- end card
def end_static():
    yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx - W / 2) / W, (yy - H * .62) / H)
    base = np.array(DG2, np.float32) * np.clip(1.25 - 1.5 * r, .12, 1.)[..., None]
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    beam = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(beam).polygon([(W / 2 - 90, -40), (W / 2 + 90, -40), (W / 2 + 470, FLOOR + 30), (W / 2 - 470, FLOOR + 30)], fill=(190, 240, 226, 40))
    im.alpha_composite(beam.filter(ImageFilter.GaussianBlur(55)))
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
    for c, xf in ((ORANGE, .38), (PURPLE, .62)): gd.ellipse((W * xf - 170, FLOOR - PHT * .75, W * xf + 170, FLOOR - PHT * .1), fill=c + (90,))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(60)))
    for fn, xf in ((E, .38), (C, .62)):
        p = pen(fn, PHT); shadow(im, W * xf, FLOOR, p.width * 1.9, .9); im.alpha_composite(p, (int(W * xf - p.width / 2), FLOOR - p.height))
    return im
def end_card(t):
    im = cached('end', end_static).copy(); k = t - T_END
    header2(im, k - .2); pill(im, k - .75, 'KEEP THE HABIT. LOSE THE NICOTINE.')
    if k >= 1.3:
        q = k - 1.3; put(im, stamp_sprite('CASE CLOSED', 60, rot=-7, seed=9), 540, 1712, 1 + .8 * (1 - ease(q / .1)), ease(q / .05))
    return im

# ---------------------------------------------------------------- frame assembly
SHOT_FN = dict(mug=mug, scan=scan, tiles=tiles, variants=variants, print=fprint, enemies=enemies, pocket=pocket, risk=risk, timer=timer)
def grain(seed):
    g = np.random.default_rng(seed).normal(0, 1, (H // 3, W // 3)).astype(np.float32)
    g = np.asarray(Image.fromarray(g, 'F').resize((W, H), Image.BILINEAR)); return (g / g.std() * 4.2)[..., None]
GR = None
def shake(t):
    dx = dy = 0.
    for i, (th, s) in enumerate(HITS):
        if 0 <= t - th < .4:
            e = s * 20 * math.exp(-(t - th) / .08); ph = i * 2.39
            dx += e * math.sin(ph + (t - th) * 90); dy += e * math.cos(ph * 1.7 + (t - th) * 77)
    return int(dx), int(dy)
def glitch(a, seed):
    rng = np.random.default_rng(seed); out = a.copy()
    out[..., 0] = np.roll(a[..., 0], 16, axis=1); out[..., 2] = np.roll(a[..., 2], -16, axis=1)
    for _ in range(5):
        y0 = rng.integers(0, H - 120); h = rng.integers(20, 120); out[y0:y0 + h] = np.roll(out[y0:y0 + h], rng.integers(-60, 60), axis=1)
    return out
def frame(i):
    global GR
    if GR is None: GR = [grain(s) for s in range(6)]
    t = i / FPS; name, s0 = shot_at(t); k = t - s0
    if name == 'end':
        a = np.asarray(end_card(t).convert('RGB')).astype(np.float32)
        fla = max(0., 1 - k / .22) ** 1.5; a = a * (1 - fla) + 255 * fla
        a += GR[i % 6] * .7
    else:
        fi = field_at(t)
        im = Image.fromarray(np.clip(background(t), 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
        lay = SHOT_FN[name](t); frame_corners(lay)
        lay.putalpha(ImageChops.multiply(lay.getchannel('A'), cached('capmask', cap_mask))); im.alpha_composite(lay)
        caption(im, t, fi)
        dx, dy = shake(t)
        if dx or dy:
            sh = Image.new('RGBA', (W, H), (0, 0, 0, 255)); sh.paste(im, (dx, dy)); im = sh
        hud(im, t, fi)
        a = np.asarray(im.convert('RGB')).astype(np.float32)
        if 0 < k < 2.5 / FPS and s0 > 0: a = glitch(a, i)
        if t < .26: fla = .85 * (1 - t / .26) ** 1.6; a = a * (1 - fla) + 255 * fla
        a += GR[i % 6]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB').save(f'{OUT}/f{i:04d}.jpg', quality=92)
    return i

# ---------------------------------------------------------------- sound cues for cf_audio.py
def cues():
    ev = dict(dur=END, frames=N, shots=SHOTS, end=T_END, hits=HITS, fields=FS, drop=DROP_T)
    typ = []
    for f in FS:
        lab = f['label'] + ':'; dur = max(.2, (f['l_end'] - f['l_start']) * .75)
        typ += [round(f['l_start'] + dur * j / len(lab), 3) for j in range(len(lab)) if lab[j] != ' ']
    ev['typing'] = typ
    ev['stamps'] = [fl(1)['v_start'], vw(11, 0), T_END + 1.3]
    ev['xs'] = [vw(10, j) for j in range(3)]
    ev['marks'] = [vw(9, j) for j, *_ in MARKS]; ev['match'] = vw(9, 6)
    ev['lock'] = fl(2)['l_start'] + .08; ev['acq'] = fl(2)['v_start']
    ev['scan'] = [SH['scan'], fl(4)['l_start'] - .05]; ev['scan_match'] = fl(3)['v_start']
    ev['variants'] = [SH['variants'], vw(8, 0), vw(8, 1)]
    ev['print'] = [SH['print'], fl(10)['l_start'] - .05]
    ev['pocket'] = [vw(11, 1), vw(11, 1) + DROP_T]
    ev['risk'] = [vw(12, 0), vw(12, 1), vw(12, 2), vw(12, 3)]
    ev['timer'] = [SH['timer'], vw(13, 3), vw(13, 4)]
    ev['logo'] = T_END + .2; ev['pill'] = T_END + .75
    return ev

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1:] == ['--json']:
        json.dump(cues(), open(f'{HERE}/cf.json', 'w'), indent=1); print('frames', N, 'dur', round(END, 2)); sys.exit()
    if len(sys.argv) > 1:
        for x in sys.argv[1:]: frame(int(round(float(x) * FPS)))
        sys.exit()
    with Pool(4) as p:
        for _ in p.imap_unordered(frame, range(N), chunksize=6): pass
    json.dump(cues(), open(f'{HERE}/cf.json', 'w'), indent=1)
    print('frames', N, 'dur', round(END, 2))
