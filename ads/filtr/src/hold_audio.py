"""Soundtrack for the 35-second hold video.
a_hold.wav = tension bed + heartbeat + SFX + release groove; s_hold.wav = heartbeat + SFX only (no music)."""
import json, numpy as np, soundfile as sf
from scipy.signal import lfilter
from sfx import whoosh, thud, add, lp, SR
from sfx2 import click, pop, tick
from sfx3 import breath, ding, rise, beep, sine
import music as M
import music2
from hold import hb_rate, HOLD

m = json.load(open('vv/hold.json'))
DUR, H0, REL, END = m['dur'], m['hold0'], m['rel'], m['end']
N = int(DUR * SR); T = np.arange(N) / SR
rnd = np.random.RandomState(7); np.random.seed(7)

# ---------- heartbeat: lub at phase .05, dub at phase .30 (matches the on-screen pulse)
def thump(loud, f0=46, f1=70):
    n = int(.42 * SR); t = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(f0 + f1 * np.exp(-t * 32)) / SR) * np.exp(-t * 13) * (1 - np.exp(-t * 600))
    knock = lp(np.random.randn(n), .06) * np.exp(-t * 60) * .5
    return (body + knock) * loud
HB = np.zeros(N)
dt = 1 / 2000.; ph = 0.; k = 0.; nxt = [(0, .05, 'lub'), (0, .30, 'dub')]
beats = []
while k < HOLD:
    p2 = ph + hb_rate(k + dt / 2) / 60 * dt
    for b in range(int(ph), int(p2) + 1):
        for off, kind in ((.05, 'lub'), (.30, 'dub')):
            x = b + off
            if ph <= x < p2: beats.append((H0 + k + (x - ph) / (p2 - ph) * dt, kind))
    ph = p2; k += dt
for t, kind in beats:
    u = (t - H0) / HOLD
    g = (.55 + .5 * u) * (1. if kind == 'lub' else .62)
    add(HB, thump(g, 44 if kind == 'lub' else 50), t)

# ---------- SFX from the render's event list
S = np.zeros((N, 2))
for t, kind, arg in m['events']:
    if not (0 <= t < DUR): continue
    if kind == 'whoosh': x = whoosh((arg or .35) + .12, .38); t -= .06
    elif kind == 'hit': x = M.impact()[:int(1.2 * SR)] * .55
    elif kind == 'land': x = thud(1.)
    elif kind == 'pop': x = pop(.42)
    elif kind == 'tick':
        x = tick(.30)
        if arg == 'loud': x = tick(.5); y = beep() * .45; x = np.pad(x, (0, max(0, len(y) - len(x)))); x[:len(y)] += y
    elif kind == 'inhale': x = breath(arg or 2.5) * 1.1
    elif kind == 'exhale': x = breath(arg or 1.6) * 1.25
    elif kind == 'ding': x = ding() * 1.3
    elif kind == 'rise': x = rise(arg or 2.) * .8
    else: continue
    pan = rnd.uniform(-.15, .15)
    add(S[:, 0], x * (1 - pan), t); add(S[:, 1], x * (1 + pan), t)
S += HB[:, None]

# ---------- tension bed (0 -> release): sub drone + pad whose filter opens as the hold goes on
def note(n, root=57): return 440 * 2 ** ((root - 69 + n) / 12)
tens = np.clip((T - H0) / HOLD, 0, 1)                     # 0 before the hold, 1 at release
bed = np.sin(2 * np.pi * 55 * T) * (.30 + .25 * tens) + np.sin(2 * np.pi * 82.41 * T) * .10 * (.4 + tens)
chords = music2.PROGS[0]; CH = 4.0
pad = np.zeros(N)
for i in range(int(REL / CH) + 1):
    t0 = i * CH; seg = sum(M.tone(note(n), CH + .6, 'saw') + M.tone(note(n) * 1.004, CH + .6, 'saw') for n in chords[i % 4]) / 6
    e = np.minimum(1, np.arange(len(seg)) / SR / .4) * np.minimum(1, (len(seg) / SR - np.arange(len(seg)) / SR) / .6)
    add(pad, seg * e, t0)
dark, bright = lfilter([.02], [1, -.98], pad), lfilter([.12], [1, -.88], pad)
bed += (dark * (1 - tens) + bright * tens) * (.9 + .6 * tens)
# string tremolo for the last 10 seconds
tr_on = np.clip((T - (H0 + HOLD - 10)) / 10, 0, 1)
trem = (M.tone(note(12), DUR, 'saw')[:N] + M.tone(note(19), DUR, 'saw')[:N]) * .5
trem = lfilter([.08], [1, -.92], trem) * (.5 + .5 * np.sin(2 * np.pi * 9 * T)) * tr_on ** 1.5 * .9
bed += trem
# soft swell into "HOLD!"
sw = M.riser(2.4) * .6; add(bed, sw, H0 - .6 - 2.4)
# hook entry + suck-out before release
bed *= np.minimum(1, T / .25)
cut = np.clip((REL - T) / .25, 0, 1); bed *= cut
bed[T >= REL] = 0
bed = np.tanh(bed * .9) * .55

# ---------- release groove: kicks in on BREATHE!
g = music2.gen(DUR - REL, 120, 'drive', 57, 6, 0)
mus = bed.copy(); add(mus, g * 1.15, REL)

A = np.stack([mus, mus], 1) * .8 + S          # mono music bed: keeps AAC mid/side coding clean
A = np.tanh(A * 1.05); A /= np.abs(A).max() * 1.1
Sx = np.tanh(S * 1.2); Sx /= np.abs(Sx).max() * 1.25
f = int(.3 * SR); A[-f:] *= np.linspace(1, 0, f)[:, None]; Sx[-f:] *= np.linspace(1, 0, f)[:, None]
f0 = int(.012 * SR); A[:f0] *= np.linspace(0, 1, f0)[:, None]; Sx[:f0] *= np.linspace(0, 1, f0)[:, None]   # soft start: no codec overshoot on the first hit
sf.write('vv/a_hold.wav', A, SR); sf.write('vv/s_hold.wav', Sx, SR)
print('beats', len(beats), 'dur', DUR)
