import sys, json, numpy as np, soundfile as sf
from faster_whisper import WhisperModel
p = sys.argv[1]
a, sr = sf.read(p); a = a.mean(1) if a.ndim > 1 else a
m = WhisperModel('/tmp/claude-0/s/980674709195/scratchpad/models/whisper', device='cpu', compute_type='int8')
t16 = np.arange(0, len(a) / sr, 1 / 16000); a16 = np.interp(t16, np.arange(len(a)) / sr, a).astype(np.float32)
segs, _ = m.transcribe(a16, word_timestamps=True, beam_size=5, language='en')
segs = list(segs); ws = [w for s in segs for w in s.words]
print('TEXT:', ' '.join(s.text.strip() for s in segs))
print('wordprob %.3f  logprob %.3f' % (np.mean([w.probability for w in ws]), np.mean([s.avg_logprob for s in segs])))
def yin(x, sr, fmin=55, fmax=450, th=.10):
    n = len(x); tmax = int(sr / fmin); tmin = int(sr / fmax)
    d = np.array([np.sum((x[:n - tmax] - x[tau:n - tmax + tau]) ** 2) for tau in range(tmax + 1)])
    cm = d.copy(); cm[1:] = d[1:] * np.arange(1, tmax + 1) / np.maximum(1e-12, np.cumsum(d[1:])); cm[0] = 1
    for tau in range(tmin, tmax):
        if cm[tau] < th and cm[tau] <= cm[tau + 1]:
            return sr / tau, cm[tau]
    return None, None
# downsample to 16k for pitch work
b = a16.astype(np.float64); s16 = 16000
rms_ref = np.sqrt(np.mean(b ** 2))
f0s = []; frm = int(.06 * s16)
for w in ws:
    for i in range(int(w.start * s16), int(w.end * s16) - frm, int(.015 * s16)):
        x = b[i:i + frm]; x = x - x.mean()
        if np.sqrt((x ** 2).mean()) < rms_ref * .5: continue
        f, c = yin(x, s16)
        if f: f0s.append(f)
f0s = np.array(f0s)
h, e = np.histogram(f0s, bins=np.arange(50, 460, 20))
print('voiced frames', len(f0s), 'median f0 %.0f' % np.median(f0s), 'p5/p25/p75/p95', np.percentile(f0s, [5, 25, 75, 95]).round(0))
print('f0 histogram (20 Hz bins from 50):', ' '.join(f'{int(e[k])}:{h[k]}' for k in range(len(h)) if h[k]))
# subharmonic check: is there real energy at f0/2? -> compare spectral energy at f0/2 vs f0 in voiced frames
sub = []
for w in ws[:60]:
    i = int((w.start + w.end) / 2 * s16) - 512
    if i < 0: continue
    x = b[i:i + 1024] * np.hanning(1024)
    if np.sqrt((x ** 2).mean()) < rms_ref * .3: continue
    f, _ = yin(b[i:i + frm] - b[i:i + frm].mean(), s16)
    if not f: continue
    X = np.abs(np.fft.rfft(x, 8192)); fr = np.fft.rfftfreq(8192, 1 / s16)
    def at(f): k = np.argmin(abs(fr - f)); return X[max(0, k - 3):k + 4].max()
    sub.append(20 * np.log10(at(f / 2) / at(f) + 1e-9))
print('energy at f0/2 relative to f0 (dB, median over words): %.1f  (>-10 would mean octave error)' % np.median(sub))
# pacing
dur = ws[-1].end - ws[0].start
sp = sum(w.end - w.start for w in ws)
gaps = np.array([ws[k + 1].start - ws[k].end for k in range(len(ws) - 1)])
print('words %d  span %.1fs  overall %.0f wpm  in-speech %.2f words/s' % (len(ws), dur, len(ws) / dur * 60, len(ws) / sp))
print('pauses >0.25s: n=%d median %.2f p75 %.2f max %.2f' % ((gaps > .25).sum(), np.median(gaps[gaps > .25]), np.percentile(gaps[gaps > .25], 75), gaps.max()))
# long-term average spectrum of speech (voice only) at full rate
mask = np.zeros(len(a), bool)
for w in ws: mask[int(w.start * sr):int(w.end * sr)] = True
sp_a = a[mask]; n = 4096
fr = np.fft.rfftfreq(n, 1 / sr); P = np.zeros(len(fr)); c = 0
for i in range(0, len(sp_a) - n, n // 2):
    P += np.abs(np.fft.rfft(sp_a[i:i + n] * np.hanning(n))) ** 2; c += 1
P = 10 * np.log10(P / c + 1e-20); P -= P[(fr > 300) & (fr < 3000)].mean()
bands = [(50, 100), (100, 150), (150, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 6000), (6000, 8000), (8000, 10000), (10000, 11000), (11000, 12000), (12000, 14000), (14000, 16000), (16000, 20000)]
print('LTAS dB rel 300-3k:', ' '.join(f'{lo//1000 if lo>=1000 else lo}{"k" if lo>=1000 else ""}-{hi//1000 if hi>=1000 else hi}{"k" if hi>=1000 else ""}:{P[(fr>=lo)&(fr<hi)].mean():.0f}' for lo, hi in bands))
cen = (10 ** (P / 10) * fr)[(fr > 80) & (fr < 8000)].sum() / (10 ** (P / 10))[(fr > 80) & (fr < 8000)].sum()
print('voice spectral centroid (80-8k) %.0f Hz' % cen)
# tail after long pauses -> reverb decay
tails = []
for k in range(len(ws) - 1):
    if gaps[k] > .5:
        e0 = ws[k].end; i0 = int(e0 * sr)
        env = [20 * np.log10(np.sqrt(np.mean(a[i0 + int(t * sr): i0 + int((t + .02) * sr)] ** 2)) + 1e-9) for t in np.arange(-.06, .4, .02)]
        tails.append(env)
T = np.median(np.array(tails), 0)
print('median envelope around word end (dB, 20ms steps from -60ms):', ' '.join(f'{v:.0f}' for v in T))
# dynamics
fr_rms = np.array([np.sqrt(np.mean(sp_a[i:i + int(.05 * sr)] ** 2)) for i in range(0, len(sp_a) - int(.05 * sr), int(.05 * sr))])
fr_db = 20 * np.log10(fr_rms + 1e-9)
print('speech 50ms-RMS spread p10..p90 = %.1f dB; crest(peak/rms) %.1f dB' % (np.percentile(fr_db, 90) - np.percentile(fr_db, 10), 20 * np.log10(np.abs(sp_a).max() / np.sqrt(np.mean(sp_a ** 2)))))
json.dump([[w.word, w.start, w.end] for w in ws], open(p.replace('.wav', '_words.json'), 'w'))
