"""Dad's snap: both pens lying on a grey duvet. Writes dad_photo.jpg (1600x1200)."""
import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter
from nan_photo import pen, place, PW, PH
rng = np.random.default_rng(21)
y, x = np.mgrid[0:PH, 0:PW].astype(float)
# soft folds: warped diagonal ridges + broad undulation, lit from top-left
ang = np.deg2rad(28)
warp = gaussian_filter(rng.standard_normal((PH, PW)), 140) * 260
u = (x * np.cos(ang) + y * np.sin(ang)) / 150 + warp
hgt = np.sin(u) * 28 * (.5 + .5 * np.clip(gaussian_filter(rng.standard_normal((PH, PW)), 120) * 60, 0, 1)) \
      + gaussian_filter(rng.standard_normal((PH, PW)), 160) * 2600
gy, gx = np.gradient(hgt)
shade = np.clip(1 + (-gx * .55 - gy * .75) * .9, .72, 1.22)
weave = gaussian_filter(rng.standard_normal((PH, PW)), .7) * .028
base = np.array([196, 200, 206.])
light = np.exp(-(((x - PW * .3) / (PW * .9)) ** 2 + ((y - PH * .15) / (PH * 1.0)) ** 2))
vig = 1 - .36 * (((x - PW / 2) / (PW * .7)) ** 2 + ((y - PH / 2) / (PH * .75)) ** 2)
img = base * (shade + weave)[..., None] * (.8 + .3 * light)[..., None] * vig[..., None]
im = Image.fromarray(np.clip(img, 0, 255).astype('uint8'), 'RGB').convert('RGBA')
place(im, pen('pen_calm.png', 1120, -96), 760, 470)
place(im, pen('pen_energy.png', 1120, -84), 830, 720)
arr = np.asarray(im.convert('RGB')).astype(float) * np.array([1.02, 1.0, .97]) + rng.normal(0, 3.6, (PH, PW, 3))
Image.fromarray(np.clip(arr, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(.8)).save('/tmp/claude-0/s/980674709195/scratchpad/nan/dad_photo.jpg', quality=80)
print('ok')
