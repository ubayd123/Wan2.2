"""Info-page versions: every flashing page is text/info only; the product appears ONLY on the final page."""
import sys, math
from PIL import Image, ImageDraw
import gen2 as V2
from gen2 import (W, H, F, FM, FMED, FL, ease, img, bg, paste_center, shadow_paste, shot_text, shot_list,
                  shot_word, shot_stack, shot_lux_card, light_text,
                  ORANGE, GOLD, PURPLE, LILAC, WHITE, BLACK)
E, C = 'energy_cut.png', 'calm_cut.png'
INK = (40, 34, 30)

def shot_final(bgk, prod, scale, col, name, dark=True):
    """Last page: brand header + product reveal (the only product shot)."""
    def f(k, d):
        im = bg(bgk); tc = WHITE if dark else INK
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        lotus = img('lotus.png')
        if not dark: lotus = Image.merge('RGBA', (*Image.new('RGB', lotus.size, col).split(), lotus.getchannel('A')))
        paste_center(lay, lotus, W / 2, 250, .8)
        dl.text((W / 2, 340), 'ATOANY', font=F(104), fill=tc + (255,), anchor='mt')
        dl.text((W / 2, 470), name, font=F(58, FM), fill=col + (255,), anchor='mt')
        dl.text((W / 2, 555), 'Nicotine-free herbal aroma diffuser', font=F(36, FMED), fill=tc + (215,), anchor='mt')
        a = ease(k / .3)
        lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a)))
        im.alpha_composite(lay)
        s = scale * (1.25 - .25 * ease((k - .15) / .35)) * (1 + .03 * k / d)
        if k > .15:
            shadow_paste(im, img(prod), W / 2, 1230, s)
        return im
    return f

for p in ('energy', 'calm'):
    e = p == 'energy'
    cut, bgk, acc, base, nm = (E, 'orange', GOLD, ORANGE, 'ENERGY') if e else (C, 'purple', LILAC, PURPLE, 'CALM')
    ingr = ['Caffeine', 'Green Tea', 'Peppermint', 'Menthol', 'Vitamin B12'] if e else ['Lavender', 'Ashwagandha', 'L-Theanine', 'Lemon Balm']
    # ---- 1 PUNCH ----
    V2.V[f'{p}_A'] = dict(bpm=120, flash='white', music='punch', shots=[
        (2, shot_text('black', ['DRAGGING', 'BY 3PM?'] if e else ['STRESSFUL', 'DAY?'], [WHITE, acc], 165)),
        (2, shot_text(bgk, ['MEET'], [WHITE], 210)),
        (2, shot_text('black', [nm], [acc], 230)),
        (2, shot_text(bgk, ['HERBAL', 'AROMA', 'DIFFUSER'], [WHITE, WHITE, BLACK], 150)),
        (4, shot_list(bgk, "WHAT'S INSIDE", ingr, acc)),
        (1, shot_text('white', ['ZERO', 'NICOTINE'], [base, BLACK], 165)),
        (1, shot_text(bgk, ['NO', 'SMOKE'], [WHITE, BLACK], 190)),
        (1, shot_text('black', ['NO', 'BATTERIES'], [WHITE, acc], 165)),
        (2, shot_text(bgk, ['600', 'USES'], [WHITE, BLACK], 230)),
        (2, shot_text('cream' if e else 'lilac', ['KEEP THE HABIT.', 'DROP THE NICOTINE.'] if e else ['SAME HABIT.', 'NONE OF THE JUNK.'], [BLACK, base], 92)),
        (6, shot_final(bgk, cut, .82, acc, f'{nm}  ·  AROMA DIFFUSER')),
    ])
    # ---- 2 STROBE ----
    V2.V[f'{p}_B'] = dict(bpm=140, flash='invert', music='hard', shots=[
        (1, shot_word('NO', BLACK, WHITE)), (1, shot_word('NICOTINE', base, WHITE)),
        (1, shot_word('NO', BLACK, WHITE)), (1, shot_word('SMOKE', WHITE, base)),
        (1, shot_word('NO', BLACK, WHITE)), (1, shot_word('BATTERIES', acc, BLACK)),
        (2, shot_word('JUST', BLACK, acc)),
        (2, shot_word(nm, base, WHITE)),
        (1, shot_word('HERBAL', BLACK, WHITE)), (1, shot_word('AROMA', BLACK, acc)),
        (4, shot_stack([i.upper() for i in ingr[:4]], BLACK, [WHITE, acc])),
        (2, shot_word('600', base, WHITE)), (2, shot_word('USES', BLACK, acc)),
        (2, shot_stack(['SAME HABIT.', 'NO NICOTINE.'], base, [WHITE, BLACK])),
        (7, shot_final(bgk, cut, .82, acc, f'{nm}  ·  AROMA DIFFUSER')),
    ])
    # ---- 3 CLEAN ----
    V2.V[f'{p}_C'] = dict(bpm=100, flash='soft', music='soft', shots=[
        (4, shot_lux_card('white', ['the 3pm wall.' if e else 'long day.', 'you know the one.'], INK, 82)),
        (3, shot_lux_card('cream' if e else 'lilac', [nm.lower() + '.', 'herbal aroma diffuser.'], INK, 66)),
        (5, shot_lux_card('white', ["what's inside"] + ([' · '.join(ingr[:2]).lower(), ' · '.join(ingr[2:]).lower()] if e else [' · '.join(ingr[:2]).lower(), ' · '.join(ingr[2:]).lower()]), INK, 70)),
        (4, shot_lux_card('cream' if e else 'lilac', ['zero nicotine.', 'zero smoke.', 'no batteries.'], INK, 86)),
        (3, shot_lux_card('white', ['600 uses.'], INK, 110)),
        (6, shot_final('white', cut, .8, base, f'{nm}  ·  AROMA DIFFUSER', dark=False)),
    ])

V2.V['both_B'] = dict(bpm=140, flash='invert', music='hard', shots=[
    (1, shot_word('NO', BLACK, WHITE)), (1, shot_word('NICOTINE', ORANGE, WHITE)),
    (1, shot_word('NO', BLACK, WHITE)), (1, shot_word('SMOKE', PURPLE, WHITE)),
    (1, shot_word('NO', BLACK, WHITE)), (1, shot_word('BATTERIES', GOLD, BLACK)),
    (2, shot_word('JUST', BLACK, LILAC)),
    (2, shot_word('ENERGY', ORANGE, WHITE)), (2, shot_word('CALM', PURPLE, WHITE)),
    (4, shot_stack(['ENERGY', 'FOR THE DAY.', 'CALM', 'FOR THE NIGHT.'], BLACK, [GOLD, WHITE, LILAC, WHITE])),
    (2, shot_word('600', ORANGE, WHITE)), (2, shot_word('USES', PURPLE, WHITE)),
    (2, shot_stack(['SAME HABIT.', 'NO NICOTINE.'], BLACK, [GOLD, LILAC])),
    (7, shot_final('black', 'duo_cut.png', .5, GOLD, 'ENERGY  ·  CALM')),
])

if __name__ == '__main__':
    for k in sys.argv[1:]:
        tot, cfg = V2.render(k)
        print(k, round(tot, 3), cfg['bpm'], cfg['music'], sum(b for b, _ in cfg['shots'][-1:]), flush=True)
