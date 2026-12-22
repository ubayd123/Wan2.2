"""Afterimage reel. usage: gcomp.py DIR OUT.png at T.. | gcomp.py DIR OUT.mp4 seg I N | gcomp.py DIR OUT.png model"""
import os, sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw
HERE0 = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[:]
for p in ('/../ref6', '/..', '/../dom', '/../dominoes'):
    if os.path.isdir(HERE0 + p): sys.path.insert(0, HERE0 + p)
import comp as K, gsim as S
from comp import T, W, H, FPS, ACC, F, FB, ease, big, small, shot3, endcard
OUT = A[2]; T0, TB, TR, T3, T2, TX, TEND, SH = S.T0, S.TB, S.TR, S.T3, S.T2, S.TX, S.TEND, S.SH; CX, CY = S.CX, S.CY; INK = (14, 16, 22)
T.SCREENS[-1] = (8.0, [('No nicotine.', 78, None), ('Nothing to get hooked on.', 58, T.OR)], 'two')
def explain(t, i):
    if t - T2 < 8: return shot3(t - SH, i)
    T.SCREENS[-1] = (8.0, T.SCREENS[-1][1], 'plain'); return shot3(t - SH, i)
PEN = T.Cf.pen('pen_energy.png', S.PHT); YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def positive(h=None, glow=1.):
    p = PEN if h is None else T.Cf.pen('pen_energy.png', h); gl = np.exp(-(((XX - CX) / 330) ** 2 + ((YY - CY - 160) / 720) ** 2))[..., None]
    im = Image.fromarray(((.02 + gl * np.array((1., .42, .10)) * .42 * glow).clip(0, 1) * 255).astype(np.uint8)).convert('RGBA'); im.alpha_composite(p, (CX - p.width // 2, CY - p.height // 2)); return im
def negative():
    """photo negative, with the orange pushed to the cyan-blue whose afterimage the eye model puts nearest filttr's orange"""
    a = np.asarray(positive(glow=0.).convert('RGB')).astype(np.float32) / 255; q = ((a.max(-1) - a.min(-1)) / .80).clip(0, 1)[..., None]; n = (1 - a) * 238 / 255 / .98; tgt = np.array((0., 195., 255.), np.float32) / 255
    return Image.fromarray(((n * (1 - q) + tgt * q) * 255).clip(0, 255).astype(np.uint8)).convert('RGBA')
BLANK = Image.new('RGBA', (W, H), (226, 226, 226, 255)); NEG = negative()
def dot(im, t):
    d = ImageDraw.Draw(im); r = 36 + 3 * math.exp(-((t - T0) % 1) * 7) * (T0 <= t < TB)
    if t < TB:
        d.ellipse((CX - r - 13, CY - r - 13, CX + r + 13, CY + r + 13), fill=(255, 255, 255, 255)); fr = min(1., max(0., (TB - t) / (TB - T0)))
        d.arc((CX - r - 11, CY - r - 11, CX + r + 11, CY + r + 11), -90, -90 + 360 * fr, fill=INK + (255,), width=7); d.ellipse((CX - r, CY - r, CX + r, CY + r), fill=(235, 30, 30, 255))
        if t >= T0: d.text((CX, CY), str(math.ceil(TB - t - 1e-6)), font=F(44, FB), fill=(255, 255, 255, 255), anchor='mm')
    else: d.ellipse((CX - 13, CY - 13, CX + 13, CY + 13), fill=(235, 30, 30, 255))
def line(im, parts, y, size, a=1.):
    if a <= 0: return
    f = F(size, FB); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x = CX - sum(f.getlength(s) for s, _ in parts) / 2
    for s, c in parts: d.text((x, y), s, font=f, fill=c + (255,), anchor='lm'); x += f.getlength(s)
    if a < 1: lay.putalpha(lay.split()[3].point(lambda v: int(v * a)))
    im.alpha_composite(lay)
RED = (225, 25, 25)
def shot1(t, i):
    im = NEG.copy(); a = 1 - ease((t - 4.6) / .4); line(im, [('Stare at the ', INK), ('dot.', RED)], 160, 112, a); line(im, [("Don't look away.", INK)], 264, 58, a * ease((t - 1.1) / .15)); dot(im, t); return im
def shot2(t, i):
    im = BLANK.copy(); dot(im, t); line(im, [('Now ', INK), ('blink.', RED)], 170, 112, ease((t - TB - .25) / .12) * (1 - ease((t - 14.3) / .15))); line(im, [('See it?', INK)], 170, 112, ease((t - 14.5) / .12)); return im
_p = {}
def shot3r(t, i):
    k = ease((t - TR) / .5)
    if 'p' not in _p: _p['p'] = positive()
    im = Image.blend(BLANK, _p['p'], k)
    if t >= T3:
        small(im, 'Stay for 10 seconds', 158, T3, t, .12)
        if t >= T3 + .55: big(im, [('and let me ', None), ('explain.', ACC)], 264, T3 + .55, t)
    elif t >= TR + .3:
        small(im, 'That screen was blank.', 158, TR + .3, t, .1, 56)
        if t >= TR + .95: big(im, [('Your eyes ', None), ('made it.', ACC)], 268, TR + .95, t, 112)
    return im
def frame(i):
    t = i / FPS + 1e-9; return (shot1(t, i) if t < TB else shot2(t, i) if t < TR else shot3r(t, i) if t < T2 else explain(t, i) if t < TX else endcard(t - SH)).convert('RGB')
def model():
    """rough eye model: each cone type loses gain where it was stimulated, then sees the blank screen"""
    from scipy.ndimage import gaussian_filter
    lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); M = np.array([[.3139, .6395, .0465], [.1554, .7579, .0867], [.0178, .1094, .8726]])
    s = lin(np.asarray(NEG.convert('RGB')) / 255.) @ M.T; s = np.stack([gaussian_filter(s[..., c], 6) for c in range(3)], -1); g = 1 / (1 + .45 * s); e = (lin(np.array([226 / 255.] * 3)) @ M.T) * g; o = e @ np.linalg.inv(M).T; bg = o[60, 60]; o = o / bg * lin(226 / 255.) * .72
    return Image.fromarray((np.where(o <= .0031308, o * 12.92, 1.055 * np.maximum(o, 1e-9) ** (1 / 2.4) - .055).clip(0, 1) * 255).astype(np.uint8))
if __name__ == '__main__':
    if A[3] == 'model':
        m = model(); m.save(OUT); q = np.asarray(m).astype(int); print('body', q[CY + 250, CX], 'top', q[CY - 450, CX], 'background', q[60, 60])
    elif A[3] == 'at':
        ims = [frame(round(float(x) * FPS)) for x in A[4:]]; w = 320; c = Image.new('RGB', (w * len(ims), 569)); [c.paste(m.resize((w, 569), Image.LANCZOS), (k * w, 0)) for k, m in enumerate(ims)]; c.save(OUT)
    else:
        n, tot = int(A[4]), int(A[5]); N = round(TEND * FPS); a, b = N * n // tot, N * (n + 1) // tot
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-threads', '2', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', OUT], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(np.asarray(frame(i)).tobytes())
        p.stdin.close(); p.wait(); print('done', OUT, a, b)
