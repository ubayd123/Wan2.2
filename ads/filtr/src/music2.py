"""Original backing tracks for the viral batch. Styles: drive, hard, soft, loopsoft."""
import numpy as np
from scipy.signal import lfilter
import music as M
SR = 44100
PROGS = [
    [[0, 3, 7], [-4, 0, 3], [3, 7, 10], [-2, 2, 5]],     # i  VI III VII
    [[0, 3, 7], [-2, 2, 5], [-4, 0, 3], [-5, -2, 2]],    # i  VII VI v
    [[0, 3, 7], [5, 8, 12], [3, 7, 10], [-2, 2, 5]],     # i  iv III VII
]
def lpf(x, a): return lfilter([a], [1, a - 1], x)

def gen(dur, bpm, style, root=57, end_beats=6, prog=0, muffle=False, seed=3):
    B = 60 / bpm; N = int((dur + 3) * SR); L = np.zeros(N); np.random.seed(seed)
    chords = PROGS[prog % len(PROGS)]; nb = int(np.ceil(dur / B)) + 1
    loop = style == 'loopsoft'
    def mx(x, t, g=1.): M.mix(L, x, t, g)
    def note(n): return 440 * 2 ** ((root - 69 + n) / 12)
    if style in ('drive', 'hard'): mx(M.impact(), 0, .85)
    for b in range(nb):
        t = b * B; ch = chords[(b // 4) % 4]
        endz = (not loop) and b >= nb - 1 - end_beats
        if style in ('soft', 'loopsoft'):
            if b >= 2 and not endz: mx(M.kick(), t, .3)
            if b % 4 == 0:
                pad = sum(M.tone(note(n), 4 * B + .8, 'saw') for n in ch) / 3
                pad = M.lpv(pad, .035); pt = np.arange(len(pad)) / SR
                mx(pad * np.minimum(1, pt / .5) * np.exp(-pt / 5), t, .5)
            for j, n in enumerate([ch[0], ch[1], ch[2], ch[1]]):
                pl = M.tone(note(n + 12), .45, 'sin'); mx(pl * M.env(len(pl), .004, .2), t + j * B / 4, .11 if not endz else .05)
            continue
        hard = style == 'hard'
        mx(M.kick(), t, (1.0 if hard else .9) if not endz else .4)
        if b % 2 == 1 and not endz: mx(M.clap(), t, .72)
        if not endz:
            for q in ((.25, .5, .75) if not hard else (.125, .25, .375, .5, .625, .75, .875)):
                mx(M.hat(), t + q * B, .8 if q == .5 else .32)
        for e in (0, .5):
            bs = M.tone(note(ch[0] - 12), B * .45, 'saw'); bs = M.lpv(bs, .07) * M.env(len(bs), .004, .12)
            mx(bs, t + e * B, .55 if not endz else .28)
        if not endz:
            st = sum(M.lpv(M.tone(note(n + 12), B * .4), .22) for n in ch) / 3
            mx(st * M.env(len(st), .003, .08), t + .5 * B, .25)
    if not loop:
        te = max(0, (nb - 1 - end_beats) * B)
        mx(M.impact(), te, .55)
        pad = sum(M.tone(note(n), end_beats * B + 2, 'sin') for n in [0, 3, 7, 12]) / 4
        pt = np.arange(len(pad)) / SR; mx(pad * np.minimum(1, pt / .3) * np.exp(-pt / 3) * .25, te)
    L = L[:int(dur * SR)]
    if muffle:   # "music through the wall" for the smoking-area video
        L = lpf(lpf(L, .045), .07) * 2.4
        crowd = lpf(np.random.randn(len(L)), .03); crowd = (crowd - lpf(crowd, .004)) * 1.6
        L = L + crowd * (1 + .3 * np.sin(np.arange(len(L)) / SR * 1.3))
    if loop:
        f = int(.04 * SR); L[:f] *= np.linspace(0, 1, f); L[-f:] *= np.linspace(1, 0, f)
    else:
        f = int(.45 * SR); L[-f:] *= np.linspace(1, 0, f)
    L = np.tanh(L * 1.3); L /= np.abs(L).max() * 1.12
    return L
