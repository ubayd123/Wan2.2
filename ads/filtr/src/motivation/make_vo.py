"""Voiceover v3 for the filttr motivational edit: Voice 2 (bf_emma timbre) with a livelier, punchier delivery
(prosody style .65 af_heart + .35 af_bella), the reference narrator's pace (4.83 syllables/s inside lines, ~0.6 s pauses),
tonal balance matched to the reference (top end kept for bite), word timings from ASR."""
import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
S = '/tmp/claude-0/s/980674709195/scratchpad'
LINES = [  # id, spoken text, caption text, pause after (s)
    ('l1', "It was never about the smoke.", None, .75),
    ('l2', "Be honest.", None, .55),
    ('l3', "It was the five minutes.", None, .7),
    ('l4', "Stepping outside.", None, .35),
    ('l5', "Getting away from everyone.", None, .45),
    ('l6', "Five minutes, where nobody needs anything from you.", "Five minutes where nobody needs anything from you.", .8),
    ('l7', "That's what you were after.", None, .95),
    ('l8', "Not the smoke.", None, .3),
    ('l9', "Not the nicotine.", None, .3),
    ('l10', "Not the money, gone every week.", None, .85),
    ('l11', "So keep the five minutes.", None, .5),
    ('l12', "Lose the rest.", None, 1.15),
    ('l13', "Zero nicotine.", None, .3),
    ('l14', "No smoke.", None, .25),
    ('l15', "No vapour.", None, .25),
    ('l16', "No battery.", None, .7),
    ('l17', "Filter.", "filttr.", .5),
    ('l18', "Keep the habit. Lose the nicotine.", None, 0.),
]
SPEED = 1.0
k = Kokoro(f'{S}/models/kokoro/model.onnx', f'{S}/models/kokoro/voices.npz')
STY = k.get_voice_style('bf_emma').copy()                      # timbre half stays Voice 2
STY[..., 128:] = (.65 * k.get_voice_style('af_heart') + .35 * k.get_voice_style('af_bella'))[..., 128:]   # livelier prosody
asr = WhisperModel(f'{S}/models/whisper', device='cpu', compute_type='int8')
def to16(a, sr):
    t16 = np.arange(0, len(a) / sr, 1 / 16000); return np.interp(t16, np.arange(len(a)) / sr, np.convolve(a, np.ones(3) / 3, 'same')).astype(np.float32)
out, t, clips = [], .05, []
for lid, text, cap, pause in LINES:
    a, sr = k.create(text, voice=STY, speed=SPEED, lang='en-gb')
    env = np.abs(a) > .012; i0 = max(0, np.argmax(env) - int(.02 * sr)); i1 = min(len(a), len(a) - np.argmax(env[::-1]) + int(.08 * sr))
    a = a[i0:i1]; a = a * np.minimum(1, np.arange(len(a)) / (.005 * sr)) * np.minimum(1, (len(a) - np.arange(len(a))) / (.03 * sr)); d = len(a) / sr
    segs, _ = asr.transcribe(to16(a, sr), word_timestamps=True, beam_size=5, language='en')
    words = [(w.word.strip(), w.start, w.end, w.probability) for s in segs for w in s.words]
    capw = (cap or text).split()
    if len(capw) != len(words): print('!! word count mismatch', lid, capw, [w[0] for w in words])
    ws = [dict(w=capw[j] if j < len(capw) else words[j][0], s=round(t + words[j][1], 3), e=round(t + words[j][2], 3), p=round(words[j][3], 3)) for j in range(len(words))]
    out.append(dict(id=lid, text=cap or text, start=round(t, 3), end=round(t + d, 3), words=ws))
    clips.append((t, a)); print(f'{lid:4s} {t:6.2f}-{t + d:6.2f}  ' + ' '.join(f"{w['w']}@{w['s']:.2f}({w['p']:.2f})" for w in ws), flush=True)
    t += d + pause
V = np.zeros(int((t + .5) * sr))
for t0, a in clips: i = int(t0 * sr); V[i:i + len(a)] += a

# ---- tonal match: smooth EQ curve = reference long-term spectrum minus ours (speech only, 1/3-octave smoothed, +-5 dB)
def ltas(x, fs, segs, n=4096):
    m = np.zeros(len(x), bool)
    for s0, s1 in segs: m[int(s0 * fs):int(s1 * fs)] = True
    y = x[m]; fr = np.fft.rfftfreq(n, 1 / fs); P = np.zeros(len(fr)); c = 0
    for i in range(0, len(y) - n, n // 2): P += np.abs(np.fft.rfft(y[i:i + n] * np.hanning(n))) ** 2; c += 1
    return fr, 10 * np.log10(P / c + 1e-20)
ref, rsr = sf.read(f'{S}/sep/voc.wav'); ref = ref.mean(1)
rw = json.load(open(f'{S}/sep/voc_words.json'))
fr_r, Pr = ltas(ref, rsr, [(w[1], w[2]) for w in rw])
fr_v, Pv = ltas(V, sr, [(w['s'], w['e']) for l in out for w in l['words']])
cf = 2 ** np.arange(np.log2(80), np.log2(10000), 1 / 6)          # 1/6-oct centres, 1/3-oct wide bands
def band(fr, P, c): s = (fr >= c / 2 ** (1 / 6)) & (fr < c * 2 ** (1 / 6)); return 10 * np.log10(np.mean(10 ** (P[s] / 10)))
Dr = np.array([band(fr_r, Pr, c) for c in cf]); Dv = np.array([band(fr_v, Pv, c) for c in cf])
norm = (cf > 300) & (cf < 3000)
G = (Dr - Dr[norm].mean()) - (Dv - Dv[norm].mean())
G = np.convolve(np.pad(G, 2, mode='edge'), np.ones(5) / 5, 'valid')   # smooth
G = np.clip(G, -4, 4); G[cf > 2000] = np.maximum(G[cf > 2000], -2); G[cf > 9000] *= np.clip((10000 - cf[cf > 9000]) / 1000, 0, 1)
print('EQ curve dB:', ' '.join(f'{c:.0f}:{g:+.1f}' for c, g in zip(cf[::3], G[::3])))
nf = 1 << int(np.ceil(np.log2(len(V) + 4096)))
fr = np.fft.rfftfreq(nf, 1 / sr)
gain = 10 ** (np.interp(np.log2(np.maximum(fr, 1)), np.log2(cf), G, left=G[0], right=0) / 20)
V = np.fft.irfft(np.fft.rfft(V, nf) * gain, nf)[:len(V)]
V *= .89 / np.abs(V).max()
sf.write(f'{S}/vo/voice.wav', V, sr)
json.dump(dict(sr=sr, dur=round(t, 3), lines=out), open(f'{S}/vo/voice.json', 'w'), indent=1)
print('total', round(t, 2))
