"""iPhone Messages-style screenshot (light mode) of the 'Nan' chat. Writes nan_texts.png (1290x2796)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
D = '/tmp/claude-0/s/980674709195/scratchpad/nan'
W, H = 1290, 2796
IF = '/usr/share/fonts/opentype/inter/'
EMO = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
_F = {}
def F(s, w='Regular'):
    k = (s, w)
    if k not in _F: _F[k] = ImageFont.truetype(f'{IF}Inter-{w}.otf', s)
    return _F[k]
EF = ImageFont.truetype(EMO, 109)
_E = {}
def emoji(ch, h):
    k = (ch, h)
    if k not in _E:
        im = Image.new('RGBA', (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(im).text((10, 10), ch, font=EF, embedded_color=True)
        im = im.crop(im.getbbox()); s = h / im.height
        _E[k] = im.resize((max(1, int(im.width * s)), h), Image.LANCZOS)
    return _E[k]
def is_emo(c): return ord(c) >= 0x2600
def runs(text):
    out = []
    for c in text:
        if c == '\ufe0f': continue
        if is_emo(c): out.append(('e', c))
        elif out and out[-1][0] == 't': out[-1] = ('t', out[-1][1] + c)
        else: out.append(('t', c))
    return out
def tlen(text, f):
    return sum(f.getlength(s) if k == 't' else f.size * 1.2 + 4 for k, s in runs(text))
def tdraw(img, x, base, text, f, fill):
    d = ImageDraw.Draw(img)
    for k, s in runs(text):
        if k == 't': d.text((x, base), s, font=f, fill=fill, anchor='ls'); x += f.getlength(s)
        else:
            e = emoji(s, int(f.size * 1.12)); img.alpha_composite(e, (int(x + 2), int(base - f.size * .93))); x += f.size * 1.2 + 4
    return x

BLUE_T, BLUE_B = np.array([38, 148, 255.]), np.array([6, 118, 245.])
GREY = (233, 233, 235); BLACK = (0, 0, 0); WHITE = (255, 255, 255); SYS = (142, 142, 147); IOS = (0, 122, 255)
FS, LH, PADX, PADY, RAD = 51, 64, 40, 22, 54
MAXT = 790; RM, LM = 54, 54
HEADER_B, INPUT_T = 430, 2540

def wrap(text, f):
    words = text.split(' '); lines = ['']
    for w in words:
        t = (lines[-1] + ' ' + w).strip()
        if tlen(t, f) <= MAXT or not lines[-1]: lines[-1] = t
        else: lines.append(w)
    return lines

def blue_at(y): t = min(1, max(0, y / H)); return tuple(int(v) for v in BLUE_T * (1 - t) + BLUE_B * t)

def bubble(img, x0, y0, x1, y1, me, tail):
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    col = blue_at((y0 + y1) / 2) if me else GREY
    r = min(RAD, (y1 - y0) / 2)
    d.rounded_rectangle((x0, y0, x1, y1), r, fill=col + (255,))
    if tail:
        th = int(min(75, (y1 - y0) / 2))
        if me:
            d.rounded_rectangle((x1 - 39, y1 - th, x1 + 21, y1), min(45, th - 1), fill=col + (255,), corners=(False, False, False, True))
            d.rounded_rectangle((x1, y1 - th - 2, x1 + 78, y1 + 1), 30, fill=(0, 0, 0, 0), corners=(False, False, False, True))
        else:
            d.rounded_rectangle((x0 - 21, y1 - th, x0 + 39, y1), min(45, th - 1), fill=col + (255,), corners=(False, False, True, False))
            d.rounded_rectangle((x0 - 78, y1 - th - 2, x0, y1 + 1), 30, fill=(0, 0, 0, 0), corners=(False, False, True, False))
    img.alpha_composite(lay)

def layout(msgs):
    items = []; y = 0; prev = None
    for i, m in enumerate(msgs):
        kind = m[0]
        if kind == 'ts': items.append(('ts', y, None)); y += 104; prev = None; continue
        who = 'me' if kind.startswith('me') else 'nan'
        nxt = msgs[i + 1][0] if i + 1 < len(msgs) else None
        nwho = ('me' if nxt.startswith('me') else 'nan') if nxt and nxt != 'ts' else None
        if prev is not None: y += 8 if prev == who else 30
        if kind.endswith('_photo'):
            if len(m) > 2 and m[2]: y += 26
            pw, ph = CFG.get('photo', (736, 552)); items.append(('photo', y, (who, m[1], pw, ph, m[2] if len(m) > 2 else None))); y += ph
        else:
            lines = wrap(m[1], F(FS)); h = len(lines) * LH + 2 * PADY
            tail = nwho != who
            items.append(('b', y, (who, lines, h, tail))); y += h
        prev = who
    return items, y

def draw_conv(img, msgs, oy):
    items, total = layout(msgs); f = F(FS)
    for kind, y, data in items:
        y += oy
        if kind == 'ts':
            d = ImageDraw.Draw(img)
            d.text((W / 2, y + 40), 'iMessage', font=F(33, 'SemiBold'), fill=SYS, anchor='ms')
            tw1 = F(33, 'SemiBold').getlength('Today '); tw2 = F(33).getlength(CFG['ts']); x = W / 2 - (tw1 + tw2) / 2
            d.text((x, y + 84), 'Today ', font=F(33, 'SemiBold'), fill=SYS, anchor='ls'); d.text((x + tw1, y + 84), CFG['ts'], font=F(33), fill=SYS, anchor='ls')
        elif kind == 'photo':
            who, fn, pw, ph, tap = data; x0, x1 = (W - RM - pw, W - RM) if who == 'me' else (LM, LM + pw)
            p = Image.open(f'{D}/{fn}').convert('RGBA').resize((pw, ph), Image.LANCZOS)
            m = Image.new('L', (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw - 1, ph - 1), RAD, fill=255)
            img.paste(p, (x0, int(y)), m)
            if tap:
                d = ImageDraw.Draw(img); cx, cy, r = x0 + 8, y + 4, 50
                d.ellipse((cx - r - 7, cy - r - 7, cx + r + 7, cy + r + 7), fill=WHITE)
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GREY)
                d.ellipse((cx + 30 - 11, cy + 44 - 11, cx + 30 + 11, cy + 44 + 11), fill=WHITE); d.ellipse((cx + 30 - 7, cy + 44 - 7, cx + 30 + 7, cy + 44 + 7), fill=GREY)
                e = emoji('❤', 52); img.alpha_composite(e, (int(cx - e.width / 2), int(cy - e.height / 2 + 2)))
        else:
            who, lines, h, tail = data; me = who == 'me'
            tw = max(tlen(l, f) for l in lines); bw = tw + 2 * PADX
            if me: x1 = W - RM; x0 = x1 - bw
            else: x0 = LM; x1 = x0 + bw
            bubble(img, x0, y, x1, y + h, me, tail)
            for i, l in enumerate(lines):
                tdraw(img, x0 + PADX, y + PADY + i * LH + 48, l, f, WHITE if me else BLACK)
    return total

def chevron(d, x, y, s, col, w, left=True):
    if left: d.line([(x + s * .5, y - s), (x - s * .5, y), (x + s * .5, y + s)], fill=col, width=w, joint='curve')
    else: d.line([(x - s * .5, y - s), (x + s * .5, y), (x - s * .5, y + s)], fill=col, width=w, joint='curve')

def status_bar(img):
    d = ImageDraw.Draw(img)
    d.text((196, 112), CFG['clock'], font=F(51, 'SemiBold'), fill=BLACK, anchor='ms')
    # signal bars
    bx, by = 958, 112
    for i in range(4):
        h = 14 + i * 9; d.rounded_rectangle((bx + i * 17, by - h, bx + i * 17 + 11, by), 3, fill=BLACK)
    # wifi
    cx, cy = 1062, 113
    for r, w in ((40, 8), (26, 8)):
        d.arc((cx - r, cy - r, cx + r, cy + r), 225, 315, fill=BLACK, width=w)
    d.pieslice((cx - 12, cy - 12, cx + 12, cy + 12), 225, 315, fill=BLACK)
    # battery
    x0, y0 = 1112, 86; d.rounded_rectangle((x0, y0, x0 + 76, y0 + 36), 11, outline=(150, 150, 150), width=3)
    d.rounded_rectangle((x0 + 6, y0 + 6, x0 + 6 + 46, y0 + 30), 6, fill=BLACK)
    d.rounded_rectangle((x0 + 80, y0 + 12, x0 + 85, y0 + 24), 2, fill=(150, 150, 150))

def header(img):
    reg = img.crop((0, 0, W, HEADER_B)).filter(ImageFilter.GaussianBlur(28))
    reg.alpha_composite(Image.new('RGBA', reg.size, (248, 248, 248, 236)))
    img.paste(reg, (0, 0))
    d = ImageDraw.Draw(img)
    d.line((0, HEADER_B, W, HEADER_B), fill=(214, 214, 218), width=2)
    status_bar(img)
    # back button with unread badge
    chevron(d, 58, 262, 34, IOS, 10)
    d.rounded_rectangle((96, 236, 160, 290), 27, fill=IOS)
    d.text((128, 274), CFG['badge'], font=F(36, 'SemiBold'), fill=WHITE, anchor='ms')
    # avatar
    cx, cy, r = W / 2, 250, 72
    av = Image.new('RGBA', (2 * r, 2 * r)); ad = ImageDraw.Draw(av)
    for i in range(2 * r):
        t = i / (2 * r); c = tuple(int(a * (1 - t) + b * t) for a, b in zip((170, 173, 180), (132, 135, 143)))
        ad.line((0, i, 2 * r, i), fill=c + (255,))
    m = Image.new('L', (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
    img.paste(av, (int(cx - r), int(cy - r)), m)
    d.text((cx, cy + 22), CFG['initial'], font=F(64, 'SemiBold'), fill=WHITE, anchor='ms')
    name = CFG['name']; f = F(36); tw = tlen(name, f)
    x = cx - (tw + 26) / 2; tdraw(img, x, 378, name, f, BLACK)
    chevron(d, x + tw + 18, 366, 11, (170, 170, 175), 5, left=False)
    # facetime
    x0, y0 = 1150, 238
    d.rounded_rectangle((x0, y0, x0 + 64, y0 + 46), 11, outline=IOS, width=7)
    d.polygon([(x0 + 72, y0 + 23), (x0 + 96, y0 + 8), (x0 + 96, y0 + 38)], fill=IOS)

def input_bar(img):
    d = ImageDraw.Draw(img); cy = 2612
    d.ellipse((50, cy - 50, 150, cy + 50), fill=(233, 233, 237))
    d.line((100, cy - 24, 100, cy + 24), fill=(128, 128, 134), width=7); d.line((76, cy, 124, cy), fill=(128, 128, 134), width=7)
    d.rounded_rectangle((176, cy - 54, 1244, cy + 54), 54, outline=(205, 205, 210), width=3, fill=WHITE)
    d.text((222, cy + 18), 'iMessage', font=F(51), fill=(196, 196, 201), anchor='ls')
    mx = 1190
    d.rounded_rectangle((mx - 11, cy - 28, mx + 11, cy + 8), 11, fill=(150, 150, 156))
    d.arc((mx - 20, cy - 16, mx + 20, cy + 18), 0, 180, fill=(150, 150, 156), width=5)
    d.line((mx, cy + 18, mx, cy + 28), fill=(150, 150, 156), width=5)

CONFIGS = {
    'nan': dict(name='Nan ❤️', initial='N', badge='3', clock='14:09', ts='14:02', out='nan_texts.png', msgs=[
        ('ts',),
        ('me', 'Nan look what I got'),
        ('me_photo', 'pens_photo.jpg', 'heart'),
        ('nan', 'Is that one of them vapes'),
        ('me', 'No Nan it’s herbal'),
        ('me', 'No nicotine, no battery, nothing'),
        ('nan', 'So its a pen'),
        ('me', 'Kind of'),
        ('nan', 'Does it write'),
        ('me', 'No'),
        ('nan', 'Then whats the point love'),
        ('nan', 'Get me the purple one. Matches my coat. Love Nan xx 💜')]),
    'dad': dict(name='Dad', initial='D', badge='12', clock='18:52', ts='18:47', out='dad_texts.png', photo=(592, 444), msgs=[
        ('ts',),
        ('nan_photo', 'dad_photo.jpg'),
        ('nan', 'Whats this in your room'),
        ('nan', 'Why you been vaping'),
        ('me', 'It’s not a vape Dad 😭'),
        ('me', 'Herbal. No nicotine. No battery'),
        ('nan', 'I wasn’t born yesterday'),
        ('me', 'Go on then, puff it'),
        ('nan', 'Wheres the smoke'),
        ('me', 'There’s no smoke Dad, it’s an aroma inhaler'),
        ('nan', 'Right. Keeping the orange one'),
        ('me', 'DAD'),
        ('nan', 'You’re 27. Tidy your room')]),
}

if __name__ == '__main__':
    import sys
    for key in sys.argv[1:] or ['nan']:
        CFG = CONFIGS[key]; MSGS = CFG['msgs']
        items, total = layout(MSGS)
        oy = min((INPUT_T - 34) - total, HEADER_B + 40)
        img = Image.new('RGBA', (W, H), WHITE + (255,))
        draw_conv(img, MSGS, oy)
        header(img); input_bar(img)
        img.convert('RGB').save(f'{D}/{CFG["out"]}', optimize=True)
        print(key, 'total', total, 'oy', oy)
