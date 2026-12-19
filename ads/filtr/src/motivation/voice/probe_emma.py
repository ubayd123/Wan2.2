"""Voice 2 (bf_emma timbre) with different prosody styles: measure pace, pitch level/range and clarity vs the reference narrator."""
import json, re, sys, numpy as np, soundfile as sf
from phonemizer.backend.espeak.wrapper import EspeakWrapper
import espeakng_loader
EspeakWrapper.set_library(espeakng_loader.get_library_path()); EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
from phonemizer import phonemize
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
S = '/tmp/claude-0/s/980674709195/scratchpad'
k = Kokoro(f'{S}/models/kokoro/model.onnx', f'{S}/models/kokoro/voices.npz')
asr = WhisperModel(f'{S}/models/whisper', device='cpu', compute_type='int8')
VW = 'aeiouyɑɐɒæɔəɘɚɛɜɝɞɤɨɪʉʊʌʏøœɯɵɶ'
def syl(t): return len(re.findall(f'[{VW}]+', phonemize(t, language='en-gb', backend='espeak', strip=True, with_stress=False)))
def yin(x, sr, fmin=55, fmax=450, th=.10):
    n = len(x); tmax = int(sr / fmin); tmin = int(sr / fmax)
    d = np.array([np.sum((x[:n - tmax] - x[tau:n - tmax + tau]) ** 2) for tau in range(tmax + 1)])
    cm = d.copy(); cm[1:] = d[1:] * np.arange(1, tmax + 1) / np.maximum(1e-12, np.cumsum(d[1:])); cm[0] = 1
    for tau in range(tmin, tmax):
        if cm[tau] < th and cm[tau] <= cm[tau + 1]: return sr / tau
    return None
def f0stats(b, sr=16000):
    r = np.sqrt(np.mean(b[np.abs(b) > 1e-4] ** 2)); out = []; frm = int(.06 * sr)
    for i in range(0, len(b) - frm, int(.015 * sr)):
        x = b[i:i + frm] - b[i:i + frm].mean()
        if np.sqrt((x ** 2).mean()) < r * .5: continue
        f = yin(x, sr)
        if f: out.append(f)
    f = np.array(out); st = 12 * np.log2(f / np.median(f))
    return np.median(f), np.percentile(f, 5), np.percentile(f, 95), st.std()
def to16(a, sr):
    t16 = np.arange(0, len(a) / sr, 1 / 16000); return np.interp(t16, np.arange(len(a)) / sr, np.convolve(a, np.ones(3) / 3, 'same'))
if sys.argv[1:] == ['ref']:
    a, sr = sf.read(f'{S}/sep/voc.wav'); a = a.mean(1); ws = json.load(open(f'{S}/sep/voc_words.json'))
    m = np.zeros(len(a), bool)
    for w in ws: m[int(w[1] * sr):int(w[2] * sr)] = True
    md, p5, p95, sd = f0stats(to16(a * m, sr))
    g = np.array([ws[i + 1][1] - ws[i][2] for i in range(len(ws) - 1)])
    print(f'REF f0 med {md:.0f} p5 {p5:.0f} p95 {p95:.0f} range {12 * np.log2(p95 / p5):.1f}st sd {sd:.2f}st')
    print('gaps:', ' '.join(f'{lo}-{hi}:{((g >= lo) & (g < hi)).sum()}' for lo, hi in [(0, .1), (.1, .25), (.25, .5), (.5, .75), (.75, 1), (1, 2)]))
    sys.exit()
LINES = ["It was never about the smoke.", "Be honest.", "It was the five minutes.", "Stepping outside.", "Getting away from everyone.",
         "Five minutes where nobody needs anything from you.", "That's what you were after.", "Not the smoke.", "Not the nicotine.",
         "Not the money, gone every week.", "So keep the five minutes.", "Lose the rest.", "Zero nicotine.", "No smoke.", "No vapour.",
         "No battery.", "Filter.", "Keep the habit. Lose the nicotine."]
NS = sum(syl(t) for t in LINES)
E = k.get_voice_style('bf_emma')
def variant(name):
    if name == 'emma': return E
    if '+' in name:
        ps = [x.split('*') for x in name.split('+')]
        D = sum(float(w) * k.get_voice_style(v) for w, v in ps); st = E.copy(); st[..., 128:] = D[..., 128:]; return st
    if ':' in name: donor, w = name.split(':'); w = float(w)
    else: donor, w = name, 1.
    D = k.get_voice_style(donor); st = E.copy(); st[..., 128:] = (1 - w) * E[..., 128:] + w * D[..., 128:]; return st
for name in sys.argv[1:]:
    st = variant(name); clips = []; dur = 0
    for t in LINES:
        a, sr = k.create(t, voice=st, speed=1.0, lang='en-gb')
        env = np.abs(a) > .012; i0 = np.argmax(env); i1 = len(a) - np.argmax(env[::-1]); a = a[i0:i1]; dur += len(a) / sr
        clips += [a, np.zeros(int(.5 * sr))]
    A = np.concatenate(clips); b = to16(A, sr)
    md, p5, p95, sd = f0stats(b)
    segs, _ = asr.transcribe(b.astype(np.float32), word_timestamps=True, beam_size=5, language='en'); segs = list(segs)
    wp = np.mean([w.probability for s in segs for w in s.words]); txt = ' '.join(s.text.strip() for s in segs)
    ok = re.sub(r'[^a-z ]', '', txt.lower()).split() == re.sub(r'[^a-z ]', '', ' '.join(LINES).lower().replace('vapour', 'vapor')).split()
    print(f'{name:16s} {NS / dur:.2f} syl/s  f0 med {md:3.0f} p5 {p5:3.0f} p95 {p95:3.0f} range {12 * np.log2(p95 / p5):4.1f}st sd {sd:.2f}st  wordprob {wp:.3f} exact={ok}', flush=True)
    sf.write(f'{S}/vo/probe/{name.replace(":", "_")}.wav', A, sr)
