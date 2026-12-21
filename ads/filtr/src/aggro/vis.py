"""Renderer for the four aggressive filttr edits: big word-by-word captions, hits, glitch cuts, brand end card."""
import sys, os, math, json, random
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.dirname(HERE)
sys.path.insert(0, f'{SP}/casefile'); sys.path.insert(0, HERE)
import cf as Cf
from cf import (W, H, FPS, F, FB, ease, OFF, MINT, RED, GREYL, MB, MXB, text_sprite, glow_sprite, put, cached, header2, pill, glitch, grain)
from cfg import VIDEOS
NAME = sys.argv[1]; D = f'{HERE}/{NAME}'; OUT = f'{D}/frames'
PLAIN = VIDEOS[NAME].get('plain', False); SPLIT = VIDEOS[NAME].get('split', False)
VJ = json.load(open(f'{D}/voice.json')); LN = VJ['lines']; TINT = np.array(VIDEOS[NAME]['tint'], np.float32)
T_END = LN[-1]['v_end'] + .35; END = T_END + 3.0; N = int(round(END * FPS))
HITS = [(l['v_start'], 1.) for l in LN] + [(l['v_words'][j]['s'], .9) for l in LN for j in l.get('emph', [])] + [(T_END, 1.3)] + ([(l['l_start'], .8) for l in LN] if NAME == 'countdown' else [])
def line_at(t):
    cur = None
    for i, l in enumerate(LN):
        if t >= (l['l_start'] if l['label'] else l['v_start']) - .05: cur = i
    return cur
def bg_static():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((xx - W / 2) / W, (yy - (320 if SPLIT else H * .45)) / H * (2.2 if SPLIT else 1.1))
    a = TINT * np.clip(1.5 - 1.7 * r, .25, 1.35)[..., None]
    if NAME == 'paths':
        left = xx < W / 2; a = np.where(left[..., None], a * np.array([1.5, .7, .7]), a * np.array([.75, 1.25, 1.15]))
    if PLAIN: return a
    s = np.zeros((H, 1, 1), np.float32); s[::6] = 1; return a - s * 3
YY = np.arange(H, dtype=np.float32)[:, None, None]
def crack_layer():
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); rng = random.Random(3); c = (620, 760)
    for j in range(14):
        ang = j * 2 * math.pi / 14 + rng.uniform(-.2, .2); x, y = c; pts = [c]
        for s in range(rng.randint(4, 8)):
            ang += rng.uniform(-.35, .35); L = rng.uniform(40, 150); x += L * math.cos(ang); y += L * math.sin(ang); pts.append((x, y))
        d.line(pts, fill=(235, 240, 245, 150), width=3)
    for r in (60, 140, 230):
        pts = [(c[0] + r * math.cos(a) * rng.uniform(.85, 1.15), c[1] + r * math.sin(a) * rng.uniform(.85, 1.15)) for a in np.linspace(0, 2 * math.pi, 15)]
        d.line(pts, fill=(235, 240, 245, 70), width=2)
    return lay
CR0 = next((j for j, l in enumerate(LN) if l.get('fx') == 'crack'), None)
CR1 = next((j for j, l in enumerate(LN) if l.get('fx') == 'clear'), None)
def layout(i):
    key = ('lay', i)
    if key in Cf._C: return Cf._C[key]
    l = LN[i]; words = [w['w'] for w in l['v_words']]; side = l.get('side', 'C')
    mw = 460 if side in 'LR' else 920; cx0 = {'C': W / 2, 'L': W * .25, 'R': W * .75}[side]
    cy0 = (320 if SPLIT else {'countdown': 1230, 'rules': 1000}.get(NAME, 960)) if side == 'C' else 1000
    up = [w.upper() for w in words]
    for size in range((300 if l.get('big') else 170) if side == 'C' else 124, 50, -6):
        f = F(size, FB); sp = f.getlength(' '); lines = [[]]; wid = 0
        for j, w in enumerate(up):
            wl = f.getlength(w)
            if lines[-1] and wid + sp + wl > mw: lines.append([]); wid = 0
            wid += (sp if lines[-1] else 0) + wl; lines[-1].append(j)
        if len(lines) <= ((2 if size >= 110 else 4) if side == 'C' else 5) and max(f.getlength(w) for w in up) <= mw: break
    lh = size * 1.02; y0 = cy0 - lh * (len(lines) - 1) / 2; out = []
    for li, ln in enumerate(lines):
        lw = sum(f.getlength(up[j]) for j in ln) + sp * (len(ln) - 1); x = cx0 - lw / 2
        for j in ln:
            wl = f.getlength(up[j]); out.append((up[j], x + wl / 2, y0 + li * lh, size, l['v_words'][j]['s'], j in l.get('acc', []))); x += wl + sp
    Cf._C[key] = out; return out
def end_card(t):
    im = cached('end', Cf.end_static).copy(); k = t - T_END
    if VIDEOS[NAME].get('endcard') == 'exit': header2(im, k - .2, disclaimer=False); pill(im, k - .75, 'ZERO NICOTINE. ZERO SMOKE.', cy=600); return im
    header2(im, k - .2); pill(im, k - .75, 'KEEP THE HABIT. LOSE THE NICOTINE.'); return im
def shake(t):
    dx = dy = 0.
    for i, (th, s) in enumerate(HITS):
        if 0 <= t - th < .4:
            e = s * 22 * math.exp(-(t - th) / .08); ph = i * 2.39
            dx += e * math.sin(ph + (t - th) * 90); dy += e * math.cos(ph * 1.7 + (t - th) * 77)
    return int(dx), int(dy)
GR = None
def frame(i):
    global GR
    if GR is None: GR = [grain(s) for s in range(6)]
    t = i / FPS
    if t >= T_END:
        k = t - T_END; a = np.asarray(end_card(t).convert('RGB')).astype(np.float32)
        fla = max(0., 1 - k / .22) ** 1.5; a = a * (1 - fla) + 255 * fla + (0 if PLAIN else GR[i % 6] * .7)
    else:
        li = line_at(t)
        a = cached('bg', bg_static).copy() + (0 if PLAIN else 8 * np.exp(-((YY - ((t * 300) % (H + 400) - 200)) / 90) ** 2))
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB').convert('RGBA'); d = ImageDraw.Draw(im)
        if NAME == 'paths': d.line((W / 2, 0, W / 2, H), fill=(255, 255, 255, 90), width=3)
        if li is not None and CR0 is not None and li >= CR0 and (CR1 is None or li < CR1):
            q = t - LN[CR0]['v_start']
            if q >= 0: im.alpha_composite(Cf.alpha(cached('crack', crack_layer), min(1, q / .05)))
        if li is not None:
            l = LN[li]
            if NAME == 'mirror' and l.get('fx') == 'counter':
                n = min(20, 1 + int((t - l['v_start']) / max(.05, (l['v_end'] - l['v_start'])) * 19)) if t >= l['v_start'] else 1
                put(im, text_sprite(f'{n}×', 420, FB, (255, 255, 255, 30)), W / 2, 560)
            if l['label']:
                q = t - l['l_start']
                if NAME == 'countdown':
                    spr = text_sprite(l['label'], 560, FB, RED); s = 1 + .45 * (1 - ease(q / .12))
                    put(im, glow_sprite(spr, 40, RED, 1.1), W / 2, 700, s, .8 * ease(q / .06)); put(im, spr, W / 2, 700, s, ease(q / .06))
                elif NAME == 'rules':
                    lab = l['label']; n = len(lab) if q >= .3 else max(0, int(len(lab) * q / .3) + 1)
                    f = F(88, MXB); x0 = W / 2 - f.getlength(lab) / 2; d.text((x0, 800), lab[:n], font=f, fill=RED + (255,), anchor='ls')
                    d.line((W / 2 - 300, 830, W / 2 - 300 + 600 * ease(q / .3), 830), fill=RED + (255,), width=6)
                else:
                    cx = W * .25 if l.get('side') == 'L' else W * .75
                    put(im, text_sprite(l['label'], 92, MXB, RED if l.get('side') == 'L' else MINT), cx, 760, 1 + .4 * (1 - ease(q / .12)), ease(q / .06))
            acc_col = tuple(l['acol']) if l.get('acol') else (MINT if l.get('side') == 'R' else RED)
            if NAME == 'paths' and l.get('side') == 'R':                      # keep the left path on screen, dimmed
                LL = layout(li - 1); ytop = min(o[2] for o in LL) - LL[0][3] * .55
                for w, cx, cy, size, s, acc in LL: put(im, text_sprite(w, size, FB, RED if acc else OFF, pad=8), cx, cy, 1., .28)
                put(im, text_sprite('LEFT', 80, MXB, RED), W * .25, ytop - 60, 1., .28)
            for w, cx, cy, size, s, acc in layout(li):
                if t < s: continue
                q = t - s; spr = text_sprite(w, size, FB, acc_col if acc else OFF, pad=8); sc = 1 + .35 * (1 - ease(q / .1))
                if acc: put(im, glow_sprite(spr, 16, acc_col, .8), cx, cy, sc, .6 * ease(q / .05))
                put(im, spr, cx, cy, sc, ease(q / .05))
        dx, dy = shake(t)
        if dx or dy: sh = Image.new('RGBA', (W, H), (0, 0, 0, 255)); sh.paste(im, (dx, dy)); im = sh
        a = np.asarray(im.convert('RGB')).astype(np.float32)
        if li is not None:
            st = LN[li]['l_start'] if LN[li]['label'] else LN[li]['v_start']; k = t - st + .05
            if 0 <= k < 2.5 / FPS and li > 0: a = glitch(a, i)
        if t < .2 and not PLAIN: fla = .7 * (1 - t / .2) ** 1.6; a = a * (1 - fla) + 255 * fla
        if not PLAIN: a += GR[i % 6]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB').save(f'{OUT}/f{i:04d}.jpg', quality=92)
    return i
def cues():
    return dict(dur=END, frames=N, end=T_END, hits=HITS, lines=LN, name=NAME,
                starts=[(l['l_start'] if l['label'] else l['v_start']) for l in LN], labels=[l['l_start'] for l in LN if l['label']])
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    json.dump(cues(), open(f'{D}/cues.json', 'w'), indent=1)
    if len(sys.argv) > 2:
        for x in sys.argv[2:]: frame(int(round(float(x) * FPS)))
        sys.exit()
    with Pool(4) as p:
        for _ in p.imap_unordered(frame, range(N), chunksize=6): pass
    print(NAME, 'frames', N, 'dur', round(END, 2))
