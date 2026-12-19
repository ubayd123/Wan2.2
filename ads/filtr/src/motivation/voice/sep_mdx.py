import sys, numpy as np, soundfile as sf, onnxruntime as ort
N, HOP, DF, DT = 7680, 1024, 3072, 256
CH = HOP * (DT - 1)               # 261120 samples per chunk
NB = N // 2 + 1
w = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(N) / N)  # periodic hann

def stft(x):                       # x (C, L) -> (C, NB, T) complex, torch.stft center=True reflect
    xp = np.pad(x, ((0, 0), (N // 2, N // 2)), mode='reflect')
    T = 1 + x.shape[1] // HOP
    idx = np.arange(N)[None, :] + HOP * np.arange(T)[:, None]
    fr = xp[:, idx] * w             # (C, T, N)
    return np.fft.rfft(fr, axis=-1).transpose(0, 2, 1)

def istft(X):                      # (C, NB, T) -> (C, HOP*(T-1))
    T = X.shape[-1]
    fr = np.fft.irfft(X.transpose(0, 2, 1), n=N, axis=-1) * w   # (C, T, N)
    L = N + HOP * (T - 1)
    y = np.zeros((X.shape[0], L)); ws = np.zeros(L)
    for t in range(T):
        y[:, t * HOP:t * HOP + N] += fr[:, t]; ws[t * HOP:t * HOP + N] += w ** 2
    y /= np.maximum(ws, 1e-11)
    return y[:, N // 2:N // 2 + HOP * (T - 1)]

def run(sess, part):               # part (2, CH)
    S = stft(part)[:, :DF]          # (2, DF, T)
    x = np.stack([S[0].real, S[0].imag, S[1].real, S[1].imag])[None].astype(np.float32)
    x[:, :, :3] = 0
    o = sess.run(None, {'input': x})[0][0]
    Y = np.zeros((2, NB, DT), complex)
    Y[0, :DF] = o[0] + 1j * o[1]; Y[1, :DF] = o[2] + 1j * o[3]
    return istft(Y)

mix, sr = sf.read(sys.argv[1], dtype='float64'); assert sr == 44100
mix = mix.T
sess = ort.InferenceSession(sys.argv[3], providers=['CPUExecutionProvider'])
trim = N // 2
L = mix.shape[1]
step = CH // 2
pad_end = CH + step
m = np.concatenate([np.zeros((2, trim)), mix, np.zeros((2, pad_end))], 1)
res = np.zeros_like(m); div = np.zeros(m.shape[1])
win = np.hanning(CH)
for s in range(0, trim + L, step):
    part = m[:, s:s + CH]
    if part.shape[1] < CH: break
    y = run(sess, part)
    res[:, s:s + CH] += y * win; div[s:s + CH] += win
voc = (res / np.maximum(div, 1e-8))[:, trim:trim + L] * 1.009
sf.write(sys.argv[2], voc.T.astype(np.float32), sr)
sf.write(sys.argv[2].replace('.wav', '_music.wav'), (mix - voc).T.astype(np.float32), sr)
print('done', L / sr)
