"""Plain two-tone coin face: a big pound sign, no real coin design. Colour (metal mask) + height for bump."""
import sys, os, numpy as np, cv2
from PIL import Image, ImageDraw
h = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [h + '/../casefile', h + '/../filtr']
from cf import F, FB
S = 1024; yy, xx = np.mgrid[0:S, 0:S]; r = np.hypot(xx - S / 2 + .5, yy - S / 2 + .5) / (S / 2); an = np.arctan2(yy - S / 2, xx - S / 2)
im = Image.new('L', (S, S), 0); ImageDraw.Draw(im).text((S / 2, S / 2 - 8), '£', font=F(560, FB), fill=255, anchor='mm'); g = np.asarray(im) / 255.
hgt = .35 + .5 * g + .55 * np.clip((r - .90) / .02, 0, 1) - .3 * np.exp(-((r - .68) / .012) ** 2) + .32 * ((r > .73) & (r < .86) & (np.abs(((an / (2 * np.pi) * 24) % 1) - .5) < .12))
cv2.imwrite('coin_h.png', (np.clip(cv2.GaussianBlur(hgt, (0, 0), 3), 0, 1.3) / 1.3 * 65535).astype(np.uint16))
m = (r < .68).astype(float); gold, silv = np.array([255, 190, 70.]), np.array([225, 226, 232.]); c = gold * (1 - m[..., None]) + silv * m[..., None]; c = c * (1 - .72 * g[..., None]) + np.array([70, 44, 12.]) * .72 * g[..., None]; c *= (1 - .35 * np.exp(-((r - .68) / .014) ** 2))[..., None]
cv2.imwrite('coin_c.png', cv2.GaussianBlur(c, (0, 0), 1.2)[..., ::-1].astype(np.uint8))
