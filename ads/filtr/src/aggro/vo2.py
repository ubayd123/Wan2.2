"""vo2.py NAME... : voice v2. Speaks whole sentences in one pass (natural intonation across line breaks), no pitch-resample,
sentence starts snapped to the 145 bpm 8th-note grid, word times from ASR aligned back onto the script's lines."""
import sys, json, re, difflib, numpy as np, soundfile as sf
sys.path.insert(0, '/tmp/claude-0/s/980674709195/scratchpad/four')
from cfg import VIDEOS
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
S = '/tmp/claude-0/s/980674709195/scratchpad'
k = Kokoro(f'{S}/models/kokoro/model.onnx', f'{S}/models/kokoro/voices.npz')
asr = WhisperModel(f'{S}/models/whisper', device='cpu', compute_type='int8')
def V(n): return k.get_voice_style(n)
def blend(spec): return sum(w * V(n) for n, w in spec)
VOICES = {
    'D2': lambda: np.concatenate([(.6 * V('bf_lily') + .4 * V('af_bella'))[..., :128], V('bf_lily')[..., 128:]], -1),
    'E': lambda: blend([('bf_isabella', .55), ('af_heart', .45)]),
    'M': lambda: blend([('am_onyx', .5), ('bm_george', .5)]),
    'F': lambda: blend([('bf_emma', .5), ('af_nicole', .2), ('af_heart', .3)]),
}
EIGHTH = 60 / 145 / 2
def to16(a, sr): t16 = np.arange(0, len(a) / sr, 1 / 16000); return np.interp(t16, np.arange(len(a)) / sr, a).astype(np.float32)
def norm(w): return re.sub(r"[^a-z0-9']", '', w.lower().replace('\u2019', "'"))
def synth(text, sty, sp):
    a, sr = k.create(text, voice=sty, speed=sp, lang='en-gb')
    env = np.abs(a) > .012; i0 = max(0, np.argmax(env) - int(.015 * sr)); i1 = min(len(a), len(a) - np.argmax(env[::-1]) + int(.06 * sr))
    a = a[i0:i1]; n = len(a); return a * np.minimum(1, np.arange(n) / (.004 * sr)) * np.minimum(1, (n - np.arange(n)) / (.025 * sr)), sr
def align(exp, got):
    """exp: [(token, line, j)], got: [(token, s, e)] -> per-exp (s, e) with interpolation for misses."""
    sm = difflib.SequenceMatcher(a=[x[0] for x in exp], b=[g[0] for g in got], autojunk=False); T = [None] * len(exp)
    for a0, b0, n in sm.get_matching_blocks():
        for q in range(n): T[a0 + q] = got[b0 + q][1:]
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op == 'replace' and a1 - a0 == b1 - b0:
            for q in range(a1 - a0): T[a0 + q] = got[b0 + q][1:]
        elif op in ('replace', 'insert', 'delete') and a1 > a0 and b1 > b0:
            s0, e1 = got[b0][1], got[b1 - 1][2]
            for q in range(a1 - a0): T[a0 + q] = (s0 + (e1 - s0) * q / (a1 - a0), s0 + (e1 - s0) * (q + 1) / (a1 - a0))
    idx = [i for i, x in enumerate(T) if x]
    for i, x in enumerate(T):
        if x is None:
            lo = max([j for j in idx if j < i], default=None); hi = min([j for j in idx if j > i], default=None)
            s = T[lo][1] if lo is not None else 0.; e = T[hi][0] if hi is not None else s + .25; T[i] = (s, (s + e) / 2)
    return T
for name in sys.argv[1:]:
    cfg = VIDEOS[name]; sty = VOICES[cfg.get('voice2', 'D2')](); PM = cfg.get('pause_mul', 1.); SPD = cfg.get('speed2', 1.08)
    lines = cfg['lines']; groups = [[]]
    for i, ln in enumerate(lines):
        groups[-1].append(i)
        if (re.search(r'[.?!]["\u201d]?$', ln['text'].strip()) or ln.get('cut')) and i < len(lines) - 1: groups.append([])
    t = .05; clips = []; out = [None] * len(lines); sr = 24000; g0 = None
    for gi, g in enumerate(groups):
        parts = []
        for q, i in enumerate(g):
            sp_ = lines[i]['sp'].strip()
            if q < len(g) - 1: sp_ = re.sub(r'[.!?\u2014-]+$', ',', sp_)
            parts.append(sp_)
        speed = lines[g[0]].get('speed', SPD) if len(g) == 1 else SPD
        a, sr = synth(' '.join(parts), sty, speed)
        if len(g) == 1 and lines[g[0]].get('cut'): a = a[:int(lines[g[0]]['cut'] * sr)]; a = a * np.minimum(1, (len(a) - np.arange(len(a))) / (.02 * sr))
        if g0 is not None:                                                   # snap sentence start onto the beat grid
            t = g0 + np.ceil((t - g0) / EIGHTH - .15) * EIGHTH
        segs, _ = asr.transcribe(to16(a, sr), word_timestamps=True, beam_size=5, language='en')
        got = [(norm(p), w.start, w.end) for s in segs for w in s.words for p in [w.word.strip()] for p in re.split(r'-', p) if norm(p)]
        exp = []
        for i in g:
            for j, w in enumerate(lines[i]['text'].split()):
                toks = [norm(p) for p in re.split(r'[-\u2014]', w) if norm(p)] or [norm(w) or 'x']
                for p in toks: exp.append((p, i, j))
        TT = align(exp, got)
        for i in g:
            ws = lines[i]['text'].split(); vw = []
            for j, w in enumerate(ws):
                ts = [TT[q] for q, x in enumerate(exp) if x[1] == i and x[2] == j]; vw.append(dict(w=w, s=round(t + ts[0][0], 3), e=round(t + ts[-1][1], 3)))
            v0 = max(t, vw[0]['s'] - .03); v1 = vw[-1]['e'] + .04
            for j in lines[i].get('emph', []):
                i0 = int((vw[j]['s'] - t - .02) * sr); i1 = int(((vw[j + 1]['s'] - t) if j + 1 < len(vw) else (vw[j]['e'] - t)) * sr)
                gg = np.ones(len(a)); gg[max(0, i0):i1] = 1.6; a *= np.convolve(gg, np.ones(240) / 240, 'same')
            out[i] = dict(lines[i], l_start=round(v0, 3), l_end=round(v0, 3), v_start=round(v0, 3), v_end=round(v1, 3), v_words=[dict(w=x['w'], s=x['s']) for x in vw])
        miss = sum(1 for x in TT if x is None); print(' ', gi, f'{len(got)} heard / {len(exp)} expected', ' '.join(x[0] for x in got)[:90])
        clips.append((t, a)); t += len(a) / sr
        if g0 is None and len(lines) > 1 and out[1] is not None: g0 = out[1]['v_start'] - .02 + .02
        t += lines[g[-1]]['pause'] * PM
    V_ = np.zeros(int((t + .5) * sr))
    for t0, a in clips: j = int(t0 * sr); V_[j:j + len(a)] += a
    V_ *= .89 / np.abs(V_).max()
    import os; os.makedirs(f'{S}/four/{name}', exist_ok=True)
    sf.write(f'{S}/four/{name}/voice.wav', V_, sr); json.dump(dict(dur=round(t, 3), lines=out), open(f'{S}/four/{name}/voice.json', 'w'), indent=1)
    print(name, 'total', round(t, 2))
