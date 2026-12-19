"""A casual phone snap: both pens lying on a light oak table. Writes pens_photo.jpg (1600x1200)."""
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
from scipy.ndimage import gaussian_filter
PW, PH = 1600, 1200
FD = '/tmp/claude-0/s/980674709195/scratchpad/filtr'
rng = np.random.default_rng(7)

def wood():
    y, x = np.mgrid[0:PH, 0:PW].astype(float)
    img = np.zeros((PH, PW, 3))
    seams = [0, 330, 760, 1200]
    for i in range(3):
        y0, y1 = seams[i], seams[i + 1]; hgt = y1 - y0
        n1 = gaussian_filter(rng.standard_normal((hgt, PW)), (30, 180)) * 55
        n2 = gaussian_filter(rng.standard_normal((hgt, PW)), (6, 50)) * 6
        yy = y[y0:y1] - y0; xx = x[y0:y1]
        cx = rng.uniform(200, 1400); per = rng.uniform(20, 30)
        sp = per * (1 + .65 * gaussian_filter(rng.standard_normal((hgt, PW)), (14, 400)) * 9)
        sp = np.clip(sp, per * .35, per * 2.2)
        r = np.cumsum(1 / sp, axis=0) + n1 / per + n2 / per + ((xx - cx) / 900) ** 2 * rng.uniform(2, 5)
        fr = r - np.floor(r)
        k = .5 + .5 * np.clip(gaussian_filter(rng.standard_normal((hgt, PW)), (10, 120)) * 12, -1, 1)
        lines = (np.exp(-((fr - .5) / .07) ** 2) * .8 + np.exp(-((fr - .5) / .28) ** 2) * .2) * k
        blot = 1 + .09 * np.clip(gaussian_filter(rng.standard_normal((hgt, PW)), (60, 200)) * 40, -1, 1)
        fib = gaussian_filter(rng.standard_normal((hgt, PW)), (.8, 30)); fib = fib / (np.abs(fib).max() + 1e-6)
        base = np.array([224, 191, 147.]) * rng.uniform(.95, 1.04)
        dark = np.array([168, 124, 80.])
        t = np.clip(lines * .55 + fib * .12, 0, 1)[..., None]
        img[y0:y1] = (base * (1 - t) + dark * t) * blot[..., None]
    for sy in seams[1:-1]:
        band = np.exp(-((y - sy) / 2.0) ** 2)[..., None]; img = img * (1 - band * .6)
        hl = np.exp(-((y - sy - 5) / 2.0) ** 2)[..., None]; img = img * (1 + hl * .08)
    lx = np.exp(-(((x - PW * .25) / (PW * .9)) ** 2 + ((y - PH * .1) / (PH * 1.1)) ** 2))
    vig = 1 - .34 * (((x - PW / 2) / (PW * .7)) ** 2 + ((y - PH / 2) / (PH * .75)) ** 2)
    img = img * (.8 + .3 * lx[..., None]) * vig[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype('uint8'), 'RGB').convert('RGBA')

def pen(fn, length, ang):
    p = Image.open(f'{FD}/{fn}').convert('RGBA'); s = length / p.height
    p = p.resize((max(2, int(p.width * s)), int(length)), Image.LANCZOS)
    return p.rotate(ang, Image.BICUBIC, expand=True)

def place(base, p, cx, cy):
    a = p.getchannel('A')
    for off, blur, op in (((26, 34), 26, .42), ((6, 9), 5, .55)):
        sh = Image.new('RGBA', p.size, (40, 24, 10, 0)); sh.putalpha(a.point(lambda v: int(v * op)))
        pad = Image.new('RGBA', (p.width + 120, p.height + 120), (0, 0, 0, 0)); pad.alpha_composite(sh, (60, 60))
        pad = pad.filter(ImageFilter.GaussianBlur(blur))
        base.alpha_composite(pad, (int(cx - p.width / 2 - 60 + off[0]), int(cy - p.height / 2 - 60 + off[1])))
    base.alpha_composite(p, (int(cx - p.width / 2), int(cy - p.height / 2)))

if __name__ == "__main__":
    im = wood()
    place(im, pen('pen_energy.png', 1180, -81), 790, 505)
    place(im, pen('pen_calm.png', 1180, -75), 815, 745)
    # warm room light, slight softness, sensor noise
    arr = np.asarray(im.convert('RGB')).astype(float)
    arr = arr * np.array([1.03, 1.0, .95])
    arr += rng.normal(0, 3.2, arr.shape)
    out = Image.fromarray(np.clip(arr, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(.7))
    out.save('/tmp/claude-0/s/980674709195/scratchpad/nan/pens_photo.jpg', quality=82)
    print('photo ok')
