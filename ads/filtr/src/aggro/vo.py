import sys, json, numpy as np, soundfile as sf
sys.path.insert(0, '/tmp/claude-0/s/980674709195/scratchpad/four')
from cfg import VIDEOS
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
S = '/tmp/claude-0/s/980674709195/scratchpad'
k = Kokoro(f'{S}/models/kokoro/model.onnx', f'{S}/models/kokoro/voices.npz')
STY = k.get_voice_style('bf_emma').copy(); STY[..., 128:] = (.65 * k.get_voice_style('af_heart') + .35 * k.get_voice_style('af_bella'))[..., 128:]
asr = WhisperModel(f'{S}/models/whisper', device='cpu', compute_type='int8')
def to16(a, sr):
    t16 = np.arange(0, len(a) / sr, 1 / 16000); return np.interp(t16, np.arange(len(a)) / sr, np.convolve(a, np.ones(3) / 3, 'same')).astype(np.float32)
STYC = .55 * k.get_voice_style('af_heart') + .45 * k.get_voice_style('af_bella')     # Voice C: 239 Hz median, dark
STYD = k.get_voice_style('bf_lily').copy(); STYD[..., :128] = .6 * k.get_voice_style('bf_lily')[..., :128] + .4 * k.get_voice_style('af_bella')[..., :128]   # Voice D
VSEL = {'sty': STY, 'shift': 0.}
def synth(text, sp):
    a, sr = k.create(text, voice=VSEL['sty'], speed=sp, lang='en-gb')
    if VSEL['shift']:
        r = 2 ** (VSEL['shift'] / 12); n = int(len(a) / r); a = np.interp(np.arange(n) * r, np.arange(len(a)), a)
    env = np.abs(a) > .012; i0 = max(0, np.argmax(env) - int(.015 * sr)); i1 = min(len(a), len(a) - np.argmax(env[::-1]) + int(.06 * sr))
    a = a[i0:i1]; n = len(a); return a * np.minimum(1, np.arange(n) / (.004 * sr)) * np.minimum(1, (n - np.arange(n)) / (.025 * sr)), sr
for name in sys.argv[1:]:
    cfg = VIDEOS[name]; VSEL.update(sty={'C': STYC, 'D': STYD}.get(cfg.get('voice'), STY), shift=1.5 if cfg.get('voice') in ('C', 'D') else 0.); PM = cfg.get('pause_mul', 1.)
    t = .05; clips = []; out = []; sr = 24000
    for i, ln in enumerate(cfg['lines']):
        l0 = l1 = t
        if ln['lsp']:
            la, sr = synth(ln['lsp'], 1.15); clips.append((t, la)); l1 = t + len(la) / sr; t = l1 + .12
        va, sr = synth(ln['sp'], ln.get('speed', cfg.get('speed', 1.1)))
        if ln.get('cut'): va = va[:int(ln['cut'] * sr)]; va = va * np.minimum(1, (len(va) - np.arange(len(va))) / (.02 * sr))
        v0 = t; v1 = t + len(va) / sr; clips.append((v0, va))
        segs, _ = asr.transcribe(to16(va, sr), word_timestamps=True, beam_size=5, language='en')
        ws = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]; cw = ln['text'].split()
        if len(ws) == len(cw): vw = [dict(w=c, s=round(v0 + x[1], 3)) for c, x in zip(cw, ws)]
        else:
            print('  !! fallback', name, ln['text'], [x[0] for x in ws])
            L_ = np.cumsum([0] + [len(c) + 1 for c in cw]); L_ = L_ / L_[-1] * (v1 - v0); vw = [dict(w=c, s=round(v0 + L_[j], 3)) for j, c in enumerate(cw)]
        for j in ln.get('emph', []):                       # punch the swear words: +5 dB with short ramps
            i0 = int((vw[j]['s'] - v0 - .02) * sr); i1 = int(((vw[j + 1]['s'] - v0) if j + 1 < len(vw) else (v1 - v0)) * sr)
            g = np.ones(len(va)); g[max(0, i0):i1] = 1.8; g = np.convolve(g, np.ones(240) / 240, 'same'); va *= g
        out.append(dict(ln, l_start=round(l0, 3), l_end=round(l1, 3), v_start=round(v0, 3), v_end=round(v1, 3), v_words=vw))
        t = v1 + ln['pause'] * PM
    V = np.zeros(int((t + .5) * sr))
    for t0, a in clips: j = int(t0 * sr); V[j:j + len(a)] += a
    V *= .89 / np.abs(V).max()
    import os; os.makedirs(f'{S}/four/{name}', exist_ok=True)
    sf.write(f'{S}/four/{name}/voice.wav', V, sr); json.dump(dict(dur=round(t, 3), lines=out), open(f'{S}/four/{name}/voice.json', 'w'), indent=1)
    print(name, 'total', round(t, 2))
