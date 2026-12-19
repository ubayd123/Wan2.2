import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
S = '/tmp/claude-0/s/980674709195/scratchpad'
k = Kokoro(f'{S}/models/kokoro/model.onnx', f'{S}/models/kokoro/voices.npz')
LINES = ["It was never about the smoke.", "Be honest.", "It was the five minutes."]
CANDS = [('af_heart', 'en-us', 0), ('bf_emma', 'en-gb', 0), ('af_bella', 'en-us', 0), ('am_onyx', 'en-us', 1), ('am_michael', 'en-us', 1)]
for n, (v, lang, semi) in enumerate(CANDS, 1):
    R = 2 ** (-semi / 12); out = [np.zeros(int(.35 * 24000))]
    for ln in LINES:
        a, sr = k.create(ln, voice=v, speed=.84 / R, lang=lang)
        if semi: a = np.interp(np.arange(0, len(a) - 1, R), np.arange(len(a)), a)
        e = np.abs(a) > .012; a = a[max(0, np.argmax(e) - 480):len(a) - np.argmax(e[::-1]) + 1400]
        out += [a, np.zeros(int(.75 * 24000))]
    y = np.concatenate(out); y = y / np.abs(y).max() * .8
    sf.write(f'{S}/vo/samples/s{n}.wav', y, 24000); print(n, v, round(len(y) / 24000, 2), flush=True)
