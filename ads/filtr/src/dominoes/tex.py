"""Textures: the real inhaler (from the product photo), a plain unbranded cigarette pack, a generic vape label."""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, '../casefile'); sys.path.insert(0, '../filtr')
from cf import F, FB
src = np.asarray(Image.open('../filtr/pen_energy.png')).astype(np.float32); S = 8; h, w = src.shape[:2]
sm = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
# --- body colour: the lit column of the photo, smoothed; the text zone continues the last clean colour
lut = np.stack([np.median(src[:, 42:50, c], 1) for c in range(3)], 1); lut[:376] = (247, 247, 247)
lut[880:] = lut[860:880].mean(0) * np.linspace(1, .93, h - 880)[:, None]
lut = np.stack([np.convolve(np.pad(lut[:, c], 14, 'edge'), np.ones(29) / 29, 'valid') for c in range(3)], 1); lut[:372] = (247, 247, 247); lut[1219:] = (246, 222, 200)
rows = np.linspace(0, h - 1, h * S); big = np.stack([np.interp(rows, np.arange(h), lut[:, c]) for c in range(3)], 1)
tex = np.repeat(big[:, None], w * S, 1)
up = lambda a: cv2.resize(a.astype(np.float32), None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
def over(a, y0, x0, col): H_, W_ = a.shape; p = tex[y0 * S:y0 * S + H_, x0 * S:x0 * S + W_]; p[:] = p * (1 - a[..., None]) + np.array(col, np.float32) * a[..., None]
lum = src[..., :3].mean(-1); y0, y1, x0, x1 = 24, 94, 24, 98
bg = np.median(lum[104:130, x0:x1], 0); a = np.clip((bg - lum[y0:y1, x0:x1]) / (bg - 92), 0, 1); over(sm(up(a), .38, .62), y0, x0, (150, 78, 28))          # lotus
y0, y1, x0, x1 = 948, 1165, 30, 96; b = src[y0:y1, x0:x1, 2]; over(sm(up(np.clip((b - 45) / 195, 0, 1)), .36, .64), y0, x0, (250, 247, 243))                    # wordmark
tex[:, :6 * S] = tex[:, 6 * S:6 * S + 1]; tex[:, -6 * S:] = tex[:, 6 * S:6 * S + 1]
Image.fromarray(np.clip(tex, 0, 255).astype(np.uint8)).save('pen_tex.png')
# --- pack atlas: 5.5 x 8.7 face | 2.2 x 8.7 side | 5.5 x 2.2 top, 130 px/cm. Drab plain-packaging colour, no brand.
P = 130; fw, fh, sw = int(5.5 * P), int(8.7 * P), int(2.2 * P); DR = (92, 84, 62)
im = Image.new('RGB', (fw + sw, fh + sw), DR); d = ImageDraw.Draw(im)
def label(box, text, size, gap=1.05):
    d.rectangle(box, fill=(238, 236, 230)); d.rectangle([box[0] + 9, box[1] + 9, box[2] - 9, box[3] - 9], outline=(18, 18, 18), width=9)
    f = F(size, FB); cy = (box[1] + box[3]) / 2 - (len(text) - 1) * size * gap / 2
    for i, s in enumerate(text): d.text(((box[0] + box[2]) / 2, cy + i * size * gap), s, font=f, fill=(14, 14, 14), anchor='mm')
label([26, 320, fw - 26, 800], ['SMOKING', 'KILLS'], 118, 1.18); d.text((fw / 2, 950), '20 cigarettes', font=F(62, FB), fill=(196, 190, 172), anchor='mm')
d.line([(0, 262), (fw, 262)], fill=(38, 34, 24), width=6); d.line([(0, 268), (fw, 268)], fill=(120, 112, 86), width=3)            # flip-top lid seam
sd = Image.new('RGB', (fh, sw), DR); d2 = ImageDraw.Draw(sd); d2.rectangle([330, 38, fh - 60, sw - 38], fill=(238, 236, 230)); d2.rectangle([338, 46, fh - 68, sw - 46], outline=(18, 18, 18), width=7)
d2.text(((330 + fh - 60) / 2, sw / 2), 'SMOKING KILLS', font=F(84, FB), fill=(14, 14, 14), anchor='mm'); d2.line([(262, 0), (262, sw)], fill=(38, 34, 24), width=6)
im.paste(sd.rotate(-90, expand=True), (fw, 0)); im.save('pack_tex.png')
# --- vape label (white = ink), face 4.1 x 7.3 and side 2.2 x 7.3
fw, fh, sw = int(4.1 * P), int(7.3 * P), int(2.2 * P); im = Image.new('L', (fw + sw, fh), 0); d = ImageDraw.Draw(im)
d.text((fw / 2, 330), 'VAPE', font=F(150, FB), fill=255, anchor='mm'); d.text((fw / 2, 455), '20mg nicotine', font=F(50, FB), fill=215, anchor='mm'); d.ellipse([fw / 2 - 13, 820, fw / 2 + 13, 846], fill=255)
sd = Image.new('L', (fh, sw), 0); ImageDraw.Draw(sd).text((fh * .47, sw / 2), '20mg nicotine', font=F(86, FB), fill=235, anchor='mm'); im.paste(sd.rotate(-90, expand=True), (fw, 0)); im.save('vape_tex.png')
v = Image.new('RGB', (1500, 1000), (60, 60, 60)); x = 10
for fn, r in (('pen_tex.png', None), ('pack_tex.png', None), ('vape_tex.png', None)):
    q = Image.open(fn).convert('RGB'); q.thumbnail((700, 960), Image.LANCZOS); v.paste(q, (x, 20)); x += q.width + 30
q = Image.open('pen_tex.png'); v.paste(q.crop((0, 0, 1040, 1040)).resize((330, 330), Image.LANCZOS), (x, 20)); v.paste(q.crop((0, 7400, 1040, 9816)).resize((200, 465), Image.LANCZOS), (x, 380)); v.save('tex_chk.png')
