"""Compare syllable rate of the reference narrator with af_heart at speed 1.0."""
import json, re, numpy as np, soundfile as sf
from phonemizer.backend.espeak.wrapper import EspeakWrapper
import espeakng_loader
EspeakWrapper.set_library(espeakng_loader.get_library_path()); EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
from phonemizer import phonemize
from kokoro_onnx import Kokoro
S = '/tmp/claude-0/s/980674709195/scratchpad'
V = 'aeiouyɑɐɒæɔəɘɚɛɜɝɞɤɨɪʉʊʌʏøœɯɵɶ'
def syl(text):
    ph = phonemize(text, language='en-us', backend='espeak', strip=True, with_stress=False)
    return len(re.findall(f'[{V}]+', ph))
ws = json.load(open(f'{S}/sep/voc_words.json'))
txt = ' '.join(w[0] for w in ws)
gaps = [ws[k + 1][1] - ws[k][2] for k in range(len(ws) - 1)]
speech = (ws[-1][2] - ws[0][1]) - sum(g for g in gaps if g > .25)
n = syl(txt); print(f'reference: {n} syllables in {speech:.1f}s of speech -> {n / speech:.2f} syl/s')
k = Kokoro(f'{S}/models/kokoro/model.onnx', f'{S}/models/kokoro/voices.npz')
LINES = ["It was never about the smoke.", "Be honest.", "It was the five minutes.", "Stepping outside.", "Getting away from everyone.",
         "Five minutes where nobody needs anything from you.", "That's what you were after.", "Not the smoke.", "Not the nicotine.",
         "Not the money, gone every week.", "So keep the five minutes.", "Lose the rest.", "Zero nicotine.", "No smoke.", "No vapor.",
         "No battery.", "Filter.", "Keep the habit. Lose the nicotine."]
tot_s = tot_d = 0
for t in LINES:
    a, sr = k.create(t, voice='af_heart', speed=1.0, lang='en-us')
    env = np.abs(a) > .012; i0 = np.argmax(env); i1 = len(a) - np.argmax(env[::-1]); d = (i1 - i0) / sr
    s = syl(t); tot_s += s; tot_d += d
print(f'af_heart @1.0: {tot_s} syllables in {tot_d:.1f}s -> {tot_s / tot_d:.2f} syl/s')
