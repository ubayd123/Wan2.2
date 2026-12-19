"""Voiceover for filttr case file 001: Voice 2 (bf_emma timbre, livelier prosody), fast and clipped.
Each field = label (said alone, falling) + short beat + value. Word timings from ASR -> voice.json."""
import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
S = '/tmp/claude-0/s/980674709195/scratchpad'; OUT = f'{S}/casefile'
FIELDS = [  # label caption, label spoken, value caption, value spoken, pause after (s)
    ('SUBJECT', 'Subject.', 'filttr.', 'Filter.', .42),
    ('CODENAME', 'Codename.', 'The Habit Keeper.', 'The Habit Keeper.', .42),
    ('CLASSIFICATION', 'Classification.', 'Herbal aroma diffuser.', 'Herbal aroma diffuser.', .45),
    ('NICOTINE', 'Nicotine.', 'Zero.', 'Zero.', .3),
    ('SMOKE', 'Smoke.', 'None.', 'None.', .3),
    ('VAPOUR', 'Vapour.', 'None.', 'None.', .3),
    ('BATTERY', 'Battery.', 'Not required.', 'Not required.', .5),
    ('VARIANTS', 'Variants.', 'Energy. Calm.', 'Energy. Calm.', .42),
    ('IDENTIFIERS', 'Identifiers.', 'Same hand. Same habit. Same five minutes.', 'Same hand. Same habit. Same five minutes.', .45),
    ('KNOWN ENEMIES', 'Known enemies.', 'Lighters. Chargers. Ashtrays.', 'Lighters. Chargers. Ashtrays.', .45),
    ('CONTAINMENT PROTOCOL', 'Containment protocol.', 'None. Fits in your pocket.', 'None. Fits in your pocket.', .45),
    ('RISK LEVEL', 'Risk level.', 'Habit kept. Nicotine lost.', 'Habit kept. Nicotine lost.', .55),
    ('FINAL ADVISORY', 'Final advisory.', 'Do not underestimate five minutes.', 'Do not underestimate five minutes.', 0.),
]
SP_LABEL, SP_VALUE, BEAT, PZ = 1.2, 1.12, .12, .8
k = Kokoro(f'{S}/models/kokoro/model.onnx', f'{S}/models/kokoro/voices.npz')
STY = k.get_voice_style('bf_emma').copy()
STY[..., 128:] = (.65 * k.get_voice_style('af_heart') + .35 * k.get_voice_style('af_bella'))[..., 128:]
asr = WhisperModel(f'{S}/models/whisper', device='cpu', compute_type='int8')
def to16(a, sr):
    t16 = np.arange(0, len(a) / sr, 1 / 16000); return np.interp(t16, np.arange(len(a)) / sr, np.convolve(a, np.ones(3) / 3, 'same')).astype(np.float32)
def synth(text, sp):
    a, sr = k.create(text, voice=STY, speed=sp, lang='en-gb')
    env = np.abs(a) > .012; i0 = max(0, np.argmax(env) - int(.015 * sr)); i1 = min(len(a), len(a) - np.argmax(env[::-1]) + int(.06 * sr))
    a = a[i0:i1]; n = len(a)
    return a * np.minimum(1, np.arange(n) / (.004 * sr)) * np.minimum(1, (n - np.arange(n)) / (.025 * sr)), sr
def words(a, sr, cap):
    segs, _ = asr.transcribe(to16(a, sr), word_timestamps=True, beam_size=5, language='en')
    ws = [(w.word.strip(), w.start, w.end, w.probability) for s in segs for w in s.words]
    cw = cap.split(); d = len(a) / sr
    if len(ws) == len(cw): return [dict(w=c, s=x[1], e=x[2], p=round(x[3], 3)) for c, x in zip(cw, ws)], ws
    L = np.cumsum([0] + [len(c) + 1 for c in cw]); L = L / L[-1] * d              # fallback: by characters
    return [dict(w=c, s=L[i], e=L[i + 1], p=0.) for i, c in enumerate(cw)], ws
t, clips, out, sr = .05, [], [], 24000
for i, (lc, ls, vc, vs, pause) in enumerate(FIELDS):
    la, sr = synth(ls, SP_LABEL); va, _ = synth(vs, SP_VALUE)
    vw, raw = words(va, sr, vc)
    l0 = t; l1 = t + len(la) / sr; v0 = l1 + BEAT; v1 = v0 + len(va) / sr
    clips += [(l0, la), (v0, va)]
    out.append(dict(id=f'f{i + 1}', label=lc, value=vc, l_start=round(l0, 3), l_end=round(l1, 3), v_start=round(v0, 3), v_end=round(v1, 3),
                    v_words=[dict(w=x['w'], s=round(v0 + x['s'], 3), e=round(v0 + x['e'], 3), p=x['p']) for x in vw]))
    flag = '' if len(raw) == len(vc.split()) else '  !! ASR words: ' + ' '.join(r[0] for r in raw)
    print(f'f{i + 1:<2d} {l0:6.2f} {lc:22s} {v0:6.2f}-{v1:6.2f} {vc:42s} ' + ' '.join(f"{x['p']:.2f}" for x in vw) + flag, flush=True)
    t = v1 + pause * PZ
V = np.zeros(int((t + .5) * sr))
for t0, a in clips: j = int(t0 * sr); V[j:j + len(a)] += a
# tonal match to the reference narrator (same as the motivation edit): +-4 dB, keep top end within -2 dB
def ltas(x, fs, segs, n=4096):
    m = np.zeros(len(x), bool)
    for s0, s1 in segs: m[int(s0 * fs):int(s1 * fs)] = True
    y = x[m]; fr = np.fft.rfftfreq(n, 1 / fs); P = np.zeros(len(fr)); c = 0
    for j in range(0, len(y) - n, n // 2): P += np.abs(np.fft.rfft(y[j:j + n] * np.hanning(n))) ** 2; c += 1
    return fr, 10 * np.log10(P / c + 1e-20)
ref, rsr = sf.read(f'{S}/sep/voc.wav'); ref = ref.mean(1); rw = json.load(open(f'{S}/sep/voc_words.json'))
fr_r, Pr = ltas(ref, rsr, [(w[1], w[2]) for w in rw])
fr_v, Pv = ltas(V, sr, [(f['l_start'], f['l_end']) for f in out] + [(f['v_start'], f['v_end']) for f in out])
cf = 2 ** np.arange(np.log2(80), np.log2(10000), 1 / 6)
def band(fr, P, c): s = (fr >= c / 2 ** (1 / 6)) & (fr < c * 2 ** (1 / 6)); return 10 * np.log10(np.mean(10 ** (P[s] / 10)))
Dr = np.array([band(fr_r, Pr, c) for c in cf]); Dv = np.array([band(fr_v, Pv, c) for c in cf]); nm = (cf > 300) & (cf < 3000)
G = (Dr - Dr[nm].mean()) - (Dv - Dv[nm].mean()); G = np.convolve(np.pad(G, 2, mode='edge'), np.ones(5) / 5, 'valid')
G = np.clip(G, -4, 4); G[cf > 2000] = np.maximum(G[cf > 2000], -2); G[cf > 9000] *= np.clip((10000 - cf[cf > 9000]) / 1000, 0, 1)
nf = 1 << int(np.ceil(np.log2(len(V) + 4096))); fr = np.fft.rfftfreq(nf, 1 / sr)
gain = 10 ** (np.interp(np.log2(np.maximum(fr, 1)), np.log2(cf), G, left=G[0], right=0) / 20)
V = np.fft.irfft(np.fft.rfft(V, nf) * gain, nf)[:len(V)]; V *= .89 / np.abs(V).max()
sf.write(f'{OUT}/voice.wav', V, sr)
json.dump(dict(sr=sr, dur=round(t, 3), fields=out), open(f'{OUT}/voice.json', 'w'), indent=1)
print('total', round(t, 2))
