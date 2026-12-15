"""Builds the Episode 1 soundtrack (VO + SFX + music) and timeline.js for the animation."""
import json, wave
import numpy as np

SR = 44100
DUR = 38.8
FPS = 30
rng = np.random.default_rng(7)

def load(p):
    w = wave.open(p)
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return x

START = dict(c1a=0.35, c1b=1.95, p1=3.4, b1=6.85, c2=8.7, b2=10.15, b3=12.4, p2=16.2,
             b4=19.5, s1=21.35, s2=23.8, d1=28.9, b5=33.0, vo=34.9)
CH = {}
for line in open('lines.tsv'):
    i, c, txt = line.rstrip('\n').split('\t')
    CH[i] = (c, txt)

vo = np.zeros(int(SR * DUR))
music = np.zeros_like(vo)
sfx = np.zeros_like(vo)

def put(buf, x, t, g=1.0):
    a = int(t * SR); b = min(len(buf), a + len(x))
    buf[a:b] += x[:b - a] * g

lines = []
for i, t in START.items():
    x = load(f'vo/{i}.wav')
    x = x / (np.abs(x).max() + 1e-9) * 0.9
    g = 0.55 if i == 'b5' else 1.0  # whisper
    put(vo, x, t, g)
    hop = SR // FPS
    env = [float(np.sqrt(np.mean(x[k:k + hop] ** 2))) for k in range(0, len(x), hop)]
    m = max(env) or 1
    env = [round(min(1, e / m * 1.4), 2) for e in env]
    lines.append(dict(id=i, ch=CH[i][0], text=CH[i][1], start=t, dur=len(x) / SR, env=env))

# ---------------- SFX helpers ----------------
def tt(d): return np.arange(int(d * SR)) / SR
def adsr(n, a=0.01, r=0.1):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e
def lowpass(x, k):
    c = np.cumsum(np.insert(x, 0, 0)); y = (c[k:] - c[:-k]) / k
    return np.pad(y, (0, len(x) - len(y)))
def noise(d): return rng.standard_normal(int(d * SR))
def sweep(f0, f1, d, shape='sin'):
    t = tt(d); f = np.geomspace(f0, f1, len(t)); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) if shape == 'sin' else np.sign(np.sin(ph)) * 0.5

def cough():
    out = []
    for d in (0.16, 0.14, 0.22):
        n = lowpass(noise(d), 6) * np.exp(-tt(d) * 14) * 1.2
        n += 0.3 * np.sin(2 * np.pi * 140 * tt(d)) * np.exp(-tt(d) * 20)
        out += [n, np.zeros(int(0.06 * SR))]
    return np.concatenate(out)

def thud(f=70, d=0.35):
    t = tt(d); return (np.sin(2 * np.pi * f * t * (1 - 0.5 * t)) * np.exp(-t * 12) + lowpass(noise(d), 4) * np.exp(-t * 30) * 0.6)

def squeak():
    t = tt(0.5); f = 1500 + 400 * np.sin(2 * np.pi * 30 * t) - 600 * t
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * adsr(len(t), 0.02, 0.15) * 0.35

def slosh():
    d = 0.4; return lowpass(noise(d), 30) * np.exp(-tt(d) * 6) * np.abs(np.sin(2 * np.pi * 7 * tt(d))) * 1.5

def breath_in():
    d = 0.7; n = noise(d); n = n - lowpass(n, 40)
    return n * np.linspace(0, 1, len(n)) ** 1.5 * adsr(len(n), 0.05, 0.08) * 0.25

def sparkle(base=1568):
    out = np.zeros(int(0.9 * SR))
    for k, m in enumerate([1, 1.26, 1.5, 2, 2.52]):
        x = np.sin(2 * np.pi * base * m * tt(0.5)) * np.exp(-tt(0.5) * 9) * 0.18
        a = int(k * 0.07 * SR); out[a:a + len(x)] += x[:len(out) - a]
    return out

def pop():
    return sweep(300, 900, 0.09) * adsr(int(0.09 * SR), 0.003, 0.05) * 0.35

def beeps():
    seq = [(880, 0.12), (0, 0.08), (880, 0.12), (0, 0.08), (440, 0.25)]
    return np.concatenate([(np.sign(np.sin(2 * np.pi * f * tt(d))) * 0.12 * adsr(int(d * SR), 0.005, 0.02)) if f else np.zeros(int(d * SR)) for f, d in seq])

def powerdown():
    return sweep(900, 60, 0.8, 'sq') * np.linspace(1, 0, int(0.8 * SR)) * 0.3

def rattle(d=1.0):
    t = tt(d); return np.sign(np.sin(2 * np.pi * 38 * t)) * lowpass(noise(d), 3) * 0.12 * adsr(len(t), 0.05, 0.1)

def sproing():
    t = tt(0.7); f = 260 + 160 * np.sin(2 * np.pi * 11 * t) * np.exp(-t * 4)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4) * 0.4

def fwump():
    d = 0.4; return lowpass(noise(d), 60) * np.exp(-tt(d) * 10) * 2.5

def snore():
    d = 1.1; t = tt(d); n = lowpass(noise(d), 25) * 2
    env = np.sin(np.pi * t / d) ** 2
    return (n + 0.4 * np.sin(2 * np.pi * 85 * t) * np.sign(np.sin(2 * np.pi * 42 * t))) * env * 0.35

# wind bed for the grey opening
w = lowpass(noise(6.6), 80) * 3
put(sfx, w * adsr(len(w), 0.5, 1.0) * 0.25, 0)
put(sfx, cough(), 1.17, 0.9)
put(sfx, cough()[: int(0.4 * SR)], 9.95, 0.6)
put(sfx, thud(65), 6.2, 1.0)                   # door slam
put(sfx, squeak(), 6.3, 1.0)
put(sfx, slosh(), 6.8, 0.7)
put(sfx, breath_in(), 11.65, 1.0)
put(sfx, sparkle(), 12.2, 1.0)
for t in (12.45, 13.45, 14.25, 14.85, 15.3):
    put(sfx, pop(), t, 1.0)
put(sfx, beeps(), 17.95, 1.0)
put(sfx, powerdown(), 18.55, 1.0)
put(sfx, thud(50, 0.3), 19.15, 0.6)
put(sfx, rattle(1.3), 20.1, 1.0)
put(sfx, slosh(), 20.6, 0.5)
put(sfx, sparkle(1046), 19.5, 0.7)              # Sage arrival chime
put(sfx, sproing(), 22.25, 1.0)
yawn = load('vo/yawn.wav')[: int(1.15 * SR)]
yawn = yawn / np.abs(yawn).max() * 0.8 * adsr(len(yawn), 0.02, 0.35)
put(sfx, yawn, 27.7, 1.0)
put(sfx, sparkle(2093)[: int(0.5 * SR)] * 0.6, 31.25, 1.0)  # pillow slips
put(sfx, fwump(), 31.9, 1.0)
put(sfx, snore(), 32.35, 1.0)
put(sfx, snore(), 34.0, 0.6)

# ---------------- Music ----------------
def note_hz(n): return 440 * 2 ** ((n - 69) / 12)

def pluck(f, d=0.5, bright=0.5):
    n = int(d * SR); p = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = bright * 0.5 * (buf[i % p] + buf[(i + 1) % p]) + (1 - bright) * buf[i % p] * 0.996
    return out * 0.5

def bell(f, d=1.2):
    t = tt(d); return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.76 * t)) * np.exp(-t * 3.5) * 0.25

def pad(fs, d):
    t = tt(d); x = sum(np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2 * t) for f in fs)
    return x / len(fs) * adsr(len(t), 0.8, 0.8) * 0.35

cache = {}
def pl(n, d=0.45, b=0.6):
    k = (n, d, b)
    if k not in cache: cache[k] = pluck(note_hz(n), d, b)
    return cache[k]

# villain pizzicato 0 - 6.2 (D minor, sneaky)
beat = 60 / 112
seq = [50, 0, 53, 0, 57, 0, 56, 0, 55, 0, 53, 0, 50, 49, 50, 0]
t = 0.1; k = 0
while t < 6.0:
    n = seq[k % len(seq)]
    if n: put(music, pl(n, 0.35, 0.3), t, 0.9)
    if k % 4 == 0: put(music, pl(38, 0.5, 0.3), t, 0.8)
    t += beat / 2; k += 1

# bouncy ukulele 6.3 - 19.3 (C G Am F)
beat = 60 / 150
chords = [[60, 64, 67, 72], [59, 62, 67, 71], [57, 60, 64, 69], [57, 60, 65, 69]]
bass = [48, 43, 45, 41]
t = 6.35; k = 0
while t < 19.2:
    c = chords[(k // 8) % 4]
    if k % 2 == 0 or k % 8 in (3, 7):
        for j, n in enumerate(c):
            put(music, pl(n, 0.3, 0.55), t + j * 0.012, 0.45)
    if k % 4 == 0: put(music, pl(bass[(k // 8) % 4], 0.5, 0.4), t, 0.9)
    t += beat / 2; k += 1
# stop on power-down: small fall
for j, n in enumerate([67, 64, 60, 55]):
    put(music, pl(n, 0.4, 0.5), 18.6 + j * 0.15, 0.4)

# calm pad 19.4 - 31.2
for i, (fs, a) in enumerate([([174.6, 220, 261.6, 329.6], 19.4), ([130.8, 196, 246.9, 329.6], 22.4),
                               ([146.8, 220, 261.6, 349.2], 25.4), ([174.6, 220, 261.6, 329.6], 28.4)]):
    put(music, pad(fs, 3.4), a, 0.6)
for a, n in [(19.6, 76), (21.0, 79), (23.9, 84), (25.8, 79), (27.4, 76), (29.2, 72)]:
    put(music, bell(note_hz(n)), a, 0.5)

# lullaby music box 31.2 - 34.3
for j, n in enumerate([79, 76, 72, 76, 74, 71, 67, 72]):
    put(music, bell(note_hz(n), 0.9), 31.3 + j * 0.38, 0.45)

# end card resolve 34.4 -
put(music, pad([130.8, 164.8, 196, 261.6, 329.6], 4.3), 34.4, 0.8)
beat = 60 / 120; t = 34.45
for k in range(8):
    c = [60, 64, 67, 72] if k < 4 else [65, 69, 72, 77]
    if k == 7: c = [60, 64, 67, 72]
    for j, n in enumerate(c): put(music, pl(n, 0.4, 0.55), t + j * 0.015, 0.35)
    t += beat
put(music, bell(note_hz(84), 2.0), 37.9, 0.6)

# duck music under VO
venv = lowpass(np.abs(vo), 4000) * 8
duck = 1 - 0.55 * np.clip(venv, 0, 1)
mix = vo * 0.95 + sfx * 0.8 + music * duck * 0.42
fade = np.ones_like(mix); fade[-int(0.6 * SR):] = np.linspace(1, 0, int(0.6 * SR))
mix *= fade
mix = np.tanh(mix * 1.1) * 0.92
with wave.open('soundtrack.wav', 'w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())

with open('timeline.js', 'w') as f:
    f.write('window.TL=' + json.dumps(dict(dur=DUR, fps=FPS, lines=lines)) + ';')
print('ok', len(lines), 'lines')
