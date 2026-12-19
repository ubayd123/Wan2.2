"""filttr: HOLD YOUR BREATH FOR 35 SECONDS. Frames -> vv/hold/f%04d.jpg, events -> vv/hold.json"""
import sys, os, math, random, json
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import gen6 as V
from gen6 import (W, H, FPS, F, FB, FXB, FM, ease, eio, bg, block, end_pens, TR, ebk,
                  DG, DG2, OFF, MINT, GOLD, ORANGE, RED, TEAL)
D = V.D
HOLD = 35.0
CX, CY, RR = W / 2, 990, 280          # ring centre / outer radius
T_HOOK, T_PREP, T_REL, T_END = 2.6, 3.0, 2.6, 5.6

def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
def strain_col(u):                      # u = elapsed fraction of the hold
    if u < .55: return lerp(MINT, GOLD, u / .55)
    if u < .85: return lerp(GOLD, ORANGE, (u - .55) / .3)
    return lerp(ORANGE, RED, (u - .85) / .15)

S_PREP = T_HOOK; S_HOLD = T_HOOK + T_PREP; S_REL = S_HOLD + HOLD     # shot start times
# bottom band: a new line every 5 s, staggered against the cues at the top so something always changes
BAND = [(0.0,           'SMOKER? VAPER?',         'Keep the habit. Lose the nicotine.'),
        (S_HOLD + 2,    'ZERO NICOTINE.',         'Just a herbal aroma.'),
        (S_HOLD + 7,    'NO SMOKE. NO VAPOUR.',   'Not a single cloud.'),
        (S_HOLD + 12,   'NO BATTERY.',            'Nothing to charge. Ever.'),
        (S_HOLD + 17,   'KEEPS YOUR HANDS BUSY.', 'Same hand-to-mouth habit.'),
        (S_HOLD + 22,   'SAVES YOU MONEY.',       'Your wallet will thank you.'),
        (S_HOLD + 27,   'ENERGY OR CALM?',        'Orange or purple. Which one are you?'),
        (S_HOLD + 32,   'SMOKER? VAPER?',         'Keep the habit. Lose the nicotine.'),
        (S_REL + .4,    'SAME HABIT.',            'Zero nicotine. Zero smoke. No battery.')]
BX0, BY0, BX1, BY1 = 92, 1342, 988, 1482
_BM = {}
def band_mask():
    if 'm' not in _BM:
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rounded_rectangle((BX0 + 4, BY0 + 4, BX1 - 4, BY1 - 4), 36, fill=255); _BM['m'] = m
    return _BM['m']
def fitf(txt, size, path, maxw=836):
    while size > 20 and F(size, path).getlength(txt) > maxw: size -= 2
    return F(size, path)
def band_text(d, head, sub, dy, a):
    if a <= .01: return
    d.text((W / 2, 1400 + dy), head, font=fitf(head, 50, FB), fill=GOLD + (int(255 * a),), anchor='ms')
    d.text((W / 2, 1456 + dy), sub, font=fitf(sub, 40, FM), fill=OFF + (int(255 * a),), anchor='ms')
def band(im, t):
    i = max(n for n, b in enumerate(BAND) if b[0] <= t + 1e-6)
    p = (t - BAND[i][0]) / .45                       # 0..1 over the change
    fl = max(0., 1 - p / 1.4) if i > 0 else 0.      # border flashes gold on each change
    box = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(box).rounded_rectangle((BX0, BY0, BX1, BY1), 40, fill=(10, 22, 19, 235),
                                          outline=lerp(MINT, GOLD, fl) + (int(150 + 105 * fl),), width=3 + int(2 * fl))
    im.alpha_composite(box)
    txt = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(txt)
    if i > 0 and p < 1:                              # slot-machine roll: both lines move one band-height together, never overlapping
        x = min(1., max(0., p)) - 1; e = 1 + 1.9 * x ** 3 + .9 * x ** 2; SH = 132     # ease-out with a ~4px settle
        band_text(d, *BAND[i - 1][1:], -SH * e, max(0., 1 - p * 1.6))
        band_text(d, *BAND[i][1:], SH * (1 - e), min(1., p * 1.6))
    else:
        band_text(d, *BAND[i][1:], 0, 1.)
    txt.putalpha(ImageChops.multiply(txt.getchannel('A'), band_mask()))
    im.alpha_composite(txt)

def dizzy(im, a=150):
    ImageDraw.Draw(im).text((W / 2, 1316), 'Stop if you feel dizzy.', font=F(30, FM), fill=(200, 214, 208, a), anchor='ms')

def ring(im, r_in, col, num, prog=None, pcol=None, nsize=230, ncol=DG2, glow_a=0, dx=0, dy=0):
    cx, cy = CX + dx, CY + dy
    tr = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(tr).ellipse((cx - RR, cy - RR, cx + RR, cy + RR), outline=(255, 255, 255, 34), width=16)
    im.alpha_composite(tr); d = ImageDraw.Draw(im)
    if prog is not None and prog > 0:
        d.arc((cx - RR, cy - RR, cx + RR, cy + RR), -90, -90 + 360 * prog, fill=(pcol or col) + (255,), width=16)
    if glow_a:
        g = Image.new('RGBA', (W // 4, H // 4), (0, 0, 0, 0)); rr = r_in / 4 * 1.3
        ImageDraw.Draw(g).ellipse((cx / 4 - rr, cy / 4 - rr, cx / 4 + rr, cy / 4 + rr), fill=col + (glow_a,))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(12)).resize((W, H), Image.BILINEAR))
        d = ImageDraw.Draw(im)
    d.ellipse((cx - r_in, cy - r_in, cx + r_in, cy + r_in), fill=col + (255,))
    if num is not None: d.text((cx, cy + nsize * .36), str(num), font=F(nsize, FB), fill=ncol + (255,), anchor='ms')

def hook():
    def f(k, d):
        im = bg(DG2); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        block(lay, "HOLD YOUR / BREATH FOR / *35 SECONDS.*", 400, 112, (OFF, MINT, GOLD))
        ImageDraw.Draw(lay).text((W / 2, 668), "I bet you can't.", font=F(46, FM), fill=MINT + (255,), anchor='ms')
        lay = V.zoom_layer(lay, 1 + .05 * (1 - ease(k / .32)))
        im.alpha_composite(lay)
        ring(im, 170, MINT, 35, nsize=170, glow_a=60)
        dizzy(im); band(im, k); return im
    f.events = lambda s0, d: [(s0, 'hit', None)]
    return f

def prep():
    def f(k, d):
        im = bg(DG2); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        r = 170 + 100 * eio(k / 2.4)
        txt, a = ("DEEP BREATH / *IN…*", 1.) if k < 2.4 else ("*HOLD!*", 1.)
        block(lay, txt, 430, 120, (OFF, MINT, GOLD), alpha=a)
        im.alpha_composite(lay)
        if k < 2.4:
            n = 3 - int(k / .8); ring(im, r, MINT, n, nsize=int(170 + 50 * (r - 170) / 100 + 30 * (1 - (k % .8) / .8)), glow_a=70)
        else:
            ring(im, r, MINT, 35, nsize=int(230 * max(.3, ebk((k - 2.4) / .25))), glow_a=70)
        dizzy(im); band(im, S_PREP + k); return im
    f.events = lambda s0, d: [(s0, 'inhale', 2.5)] + [(s0 + i * .8, 'tick', None) for i in range(3)] + [(s0 + 2.4, 'hit', None)]
    return f

CUES = [(0, 'HOLD IT…'), (4, 'EASY START.'), (9, 'STILL WITH ME?'), (14, 'NO CHEEKY / LITTLE BREATHS.'),
        (19, 'GO ON… / GO ON…'), (25, '10 SECONDS. / *DON\'T YOU DARE.*'), (30, '*NEARLY / THERE…*')]
def hb_rate(k): return 66 + 46 * (k / HOLD) ** 1.5          # heartbeat bpm
def hb_phase(k):                                               # integrated beats
    n = 400; s = 0.; dt = k / n
    for i in range(n): s += hb_rate((i + .5) * dt) / 60 * dt
    return s
def pulse(k):
    ph = hb_phase(k) % 1.
    return math.exp(-((ph - .05) / .05) ** 2) + .6 * math.exp(-((ph - .3) / .05) ** 2)

def hold():
    rnd = random.Random(3)
    def f(k, d):
        u = min(1., k / HOLD); col = strain_col(u)
        im = bg(DG2)
        if u > .7:          # strain vignette pulsing with the heartbeat
            a = int((u - .7) / .3 * 95 * (.55 + .45 * pulse(k)))
            v = Image.new('RGBA', (W // 8, H // 8), (0, 0, 0, 0)); dv = ImageDraw.Draw(v)
            dv.rectangle((0, 0, W // 8, H // 8), fill=(200, 40, 30, a)); dv.ellipse((-20, 10, W // 8 + 20, H // 8 - 10), fill=(0, 0, 0, 0))
            im.alpha_composite(v.filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BILINEAR))
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        for i, (t0, txt) in enumerate(CUES):
            t1 = CUES[i + 1][0] if i + 1 < len(CUES) else 99
            a = (1 if i == 0 else ease((k - t0) / .3)) * (1 - ease((k - t1 + .15) / .2))
            if a > .01: block(lay, txt, 430, 120, (OFF, GOLD, MINT), alpha=a)
        im.alpha_composite(lay)
        sh = 0 if u < .7 else (u - .7) / .3 * 7
        dx, dy = (rnd.uniform(-sh, sh), rnd.uniform(-sh, sh)) if sh else (0, 0)
        n = max(0, int(math.ceil(HOLD - k - 1e-6))) if k > 0 else 35
        frac = (HOLD - k) % 1.; pop = 1 + .12 * max(0, (frac - .85) / .15) if n <= 10 else 1
        r = 270 * (1 + .03 * pulse(k))
        ring(im, r, col, n, prog=u, pcol=col, nsize=int((230 if n > 9 else 260) * pop), glow_a=70, dx=dx, dy=dy)
        dizzy(im, 120); band(im, S_HOLD + k); return im
    def ev(s0, d):
        e = [(s0 + i, 'tick', 'loud' if HOLD - i <= 5 else None) for i in range(1, int(HOLD))]
        e += [(s0 + HOLD - 6, 'rise', 6.0)]
        return e
    f.events = ev
    return f

def release():
    rnd = random.Random(8)
    parts = [(rnd.uniform(0, 6.283), rnd.uniform(500, 1100), rnd.choice([MINT, GOLD, OFF, ORANGE]), rnd.uniform(6, 12)) for _ in range(90)]
    def f(k, d):
        im = bg(DG2); dr = ImageDraw.Draw(im)
        e = ease(k / .7)
        rr = RR + 900 * e; a = int(255 * (1 - e))
        if a > 0: dr.ellipse((CX - rr, CY - rr, CX + rr, CY + rr), outline=MINT + (a,), width=int(16 + 40 * (1 - e)))
        for ang, sp, c, s in parts:
            px = CX + math.cos(ang) * sp * ease(k / .9); py = CY + math.sin(ang) * sp * ease(k / .9) + 500 * k * k
            al = int(255 * max(0, 1 - k / 1.6))
            if al: dr.ellipse((px - s, py - s, px + s, py + s), fill=c + (al,))
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        if k < 1.0:
            s = ebk(k / .3); block(lay, '*BREATHE!*', 900, int(190 * max(.2, s)), (OFF, MINT, GOLD))
        else:
            block(lay, 'MADE IT TO 0? / *LEGEND.*', 820, 140, (OFF, MINT, GOLD), alpha=ease((k - 1.0) / .25))
            ImageDraw.Draw(lay).text((W / 2, 1080), "Didn't? Comment the number", font=F(48, FM), fill=OFF + (int(230 * ease((k - 1.3) / .25)),), anchor='ms')
            ImageDraw.Draw(lay).text((W / 2, 1144), 'you breathed on ↓', font=F(48, FM), fill=OFF + (int(230 * ease((k - 1.3) / .25)),), anchor='ms')
        im.alpha_composite(lay)
        band(im, S_REL + k)
        if k < .12: im.alpha_composite(Image.new('RGBA', (W, H), (230, 255, 246, int(200 * (1 - k / .12)))))
        return im
    f.events = lambda s0, d: [(s0, 'exhale', 1.6), (s0, 'whoosh', .5), (s0, 'hit', None), (s0 + 1.0, 'ding', None)]
    return f

SHOTS = [(T_HOOK, hook(), None), (T_PREP, prep(), None), (HOLD, hold(), None), (T_REL, release(), None),
         (T_END, end_pens('centre', 'WHAT NUMBER DID YOU GET TO? ↓'), 'circle')]
ST = []; _t = 0
for dur, fn, tr in SHOTS: ST.append((_t, dur, fn, tr)); _t += dur
TOTAL = _t; N = int(round(TOTAL * FPS)); TD = .4
OUT = f'{D}/vv/hold'

def frame(i):
    tt = i / FPS
    j = max(n for n, s in enumerate(ST) if s[0] <= tt + 1e-6)
    s0, d, fn, tr = ST[j]; k = tt - s0; im = fn(k, d)
    if j > 0 and tr and k < TD:
        a = ST[j - 1][2](ST[j - 1][1] + k * .3, ST[j - 1][1]); im = TR[tr](a, im, k / TD)
    im.convert('RGB').save(f'{OUT}/f{i:04d}.jpg', quality=92)
    return i

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [int(x) for x in sys.argv[1:]] if len(sys.argv) > 1 else None
    if only is not None:
        for i in only: frame(i)
        sys.exit()
    with Pool(4) as p:
        for _ in p.imap_unordered(frame, range(N), chunksize=12): pass
    ev = []
    for s0, d, fn, tr in ST:
        if hasattr(fn, 'events'): ev += fn.events(s0, d)
        if tr: ev.append((s0, 'whoosh', TD))
    json.dump(dict(dur=TOTAL, frames=N, hold0=ST[2][0], rel=ST[3][0], end=ST[4][0], events=sorted(ev, key=lambda e: e[0])),
              open(f'{D}/vv/hold.json', 'w'))
    print('frames', N, 'dur', TOTAL)
