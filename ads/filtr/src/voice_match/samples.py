import numpy as np, soundfile as sf, sys

from kokoro_onnx import Kokoro
S='/tmp/claude-0/s/980674709195/scratchpad'
k = Kokoro(f'{S}/models/kokoro/model.onnx', f'{S}/models/kokoro/voices.npz')
V = lambda n: k.get_voice_style(n)
LINES = ["Stop.", "What are you doing?", "It's nearly twenty twenty-seven.", "And you're still inhaling this fucking shit?", "It's time to make a change."]
CANDS = {
 'A': ('bf_lily', 'en-gb'),
 'B': ('bf_alice', 'en-gb'),
 'C': ('heartbella', 'en-gb'),
 'D': ('lilybella', 'en-gb'),
}
def style(n):
    if n == 'heartbella': return .55 * V('af_heart') + .45 * V('af_bella')
    if n == 'lilybella':
        s = V('bf_lily').copy(); s[..., :128] = .6 * V('bf_lily')[..., :128] + .4 * V('af_bella')[..., :128]; return s
    return V(n)
def shift(a, st):                       # small pitch lift toward the reference (239 Hz median)
    if not st: return a
    r = 2 ** (st / 12); up, dn = int(round(1000 / r)), 1000
    n = int(len(a) / r); return np.interp(np.arange(n) * r, np.arange(len(a)), a)
for key, (nm, lang) in CANDS.items():
    out = []
    for i, l in enumerate(LINES):
        sp = 'Stop right there.' if l == 'Stop.' else l
        a, sr = k.create(sp, voice=style(nm), speed=1.1, lang=lang)
        e = np.abs(a) > .012; a = a[max(0, np.argmax(e) - 300): len(a) - np.argmax(e[::-1]) + 1400]
        if l == 'Stop.': a = a[:int(.29 * sr)]; a *= np.minimum(1, (len(a) - np.arange(len(a))) / (.02 * sr))
        out += [a, np.zeros(int((.55 if i == 0 else .35) * sr))]
    a = np.concatenate(out); a = shift(a, 1.5); a /= np.abs(a).max() / .85
    sf.write(f'{S}/vmatch/{key}.wav', a, 24000)
    print(key, nm, round(len(a) / 24000, 2))
