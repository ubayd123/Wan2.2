"""Voiceover for the filttr motivational edit: one clip per line, deep British voice, word timings from speech recognition."""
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
    ('l6', "Five minutes where nobody needs anything from you.", None, .85),
    ('l7', "That's what you were after.", None, 1.0),
    ('l8', "Not the smoke.", None, .3),
    ('l9', "Not the nicotine.", None, .3),
    ('l10', "Not the money, gone every week.", None, .9),
    ('l11', "So keep the five minutes.", None, .55),
    ('l12', "Lose the rest.", None, 1.3),
    ('l13', "Zero nicotine.", None, .25),
    ('l14', "No smoke.", None, .2),
    ('l15', "No vapour.", None, .2),
    ('l16', "No battery.", None, .8),
    ('l17', "Filter.", "filttr.", .5),
    ('l18', "Keep the habit. Lose the nicotine.", None, 0.),
]
k = Kokoro(f'{S}/models/kokoro/model.onnx', f'{S}/models/kokoro/voices.npz')
sty = (.6 * k.get_voice_style('bm_george') + .4 * k.get_voice_style('bm_lewis')).astype(np.float32)
SEMI = 1; R = 2 ** (-SEMI / 12)
asr = WhisperModel(f'{S}/models/whisper', device='cpu', compute_type='int8')
def to16(a, sr):
    t16 = np.arange(0, len(a) / sr, 1 / 16000); return np.interp(t16, np.arange(len(a)) / sr, np.convolve(a, np.ones(3) / 3, 'same')).astype(np.float32)
out, t, clips = [], .05, []
for lid, text, cap, pause in LINES:
    a, sr = k.create(text, voice=sty, speed=.9 / R, lang='en-gb')
    a = np.interp(np.arange(0, len(a) - 1, R), np.arange(len(a)), a)            # 1 semitone deeper
    env = np.abs(a) > .012; i0 = max(0, np.argmax(env) - int(.02 * sr)); i1 = len(a) - np.argmax(env[::-1]) + int(.06 * sr)
    a = a[i0:i1]; d = len(a) / sr
    segs, _ = asr.transcribe(to16(a, sr), word_timestamps=True, beam_size=5, language='en')
    words = [(w.word.strip(), w.start, w.end, w.probability) for s in segs for w in s.words]
    capw = (cap or text).split()
    if len(capw) != len(words): print('!! word count mismatch', lid, capw, [w[0] for w in words])
    ws = [dict(w=capw[j] if j < len(capw) else words[j][0], s=round(t + words[j][1], 3), e=round(t + words[j][2], 3), p=round(words[j][3], 3)) for j in range(len(words))]
    out.append(dict(id=lid, text=cap or text, start=round(t, 3), end=round(t + d, 3), words=ws))
    clips.append((t, a)); print(f'{lid:4s} {t:6.2f}-{t + d:6.2f}  ' + ' '.join(f"{w['w']}@{w['s']:.2f}" for w in ws), flush=True)
    t += d + pause
V = np.zeros(int((t + .5) * sr))
for t0, a in clips: i = int(t0 * sr); V[i:i + len(a)] += a
sf.write(f'{S}/vo/voice.wav', V, sr)
json.dump(dict(sr=sr, dur=round(t, 3), lines=out), open(f'{S}/vo/voice.json', 'w'), indent=1)
print('total', round(t, 2))
