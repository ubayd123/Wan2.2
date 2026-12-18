"""Mix music + sound effects for one rendered variant. Writes a_<key>.wav (music+sfx) and s_<key>.wav (sfx only)."""
import sys, json, numpy as np, soundfile as sf
from scipy.signal import lfilter
from sfx import whoosh, thud, shimmer, add, lp, SR
from sfx2 import click, pop, tick, crackle
import music as M
import music2
def sine(f, d, dec=6.):
    t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * t) * np.exp(-t * dec)
def buzz():
    t = np.arange(int(.62 * SR)) / SR
    x = np.sign(np.sin(2 * np.pi * 165 * t)) * .5 + np.sin(2 * np.pi * 330 * t) * .3
    gate = ((t % .31) < .22).astype(float)
    return lp(x, .25) * gate * .5
def beep(): return sine(988, .14, 2) * .32
def flat(d): t = np.arange(int(d * SR)) / SR; x = np.sin(2 * np.pi * 988 * t) * .3; x[-int(.02 * SR):] *= np.linspace(1, 0, int(.02 * SR)); return x
def crt():
    t = np.arange(int(.3 * SR)) / SR; f = 3800 * np.exp(-t * 14) + 90
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * .35 + lp(np.random.randn(len(t)), .3) * .2) * np.exp(-t * 7)
def breath(d, rising=True):
    n = int(d * SR); t = np.arange(n) / SR; x = np.random.randn(n)
    x = lfilter([.12], [1, -.88], x) - lfilter([.02], [1, -.98], x)
    e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5
    return x * e * .9
def ding():
    y = sine(1568, 1.2, 3.5); y[:int(1.0 * SR)] += .6 * sine(2349, 1.0, 4.5); y[:int(.6 * SR)] += .3 * sine(3136, .6, 6)
    return y * .28
def slot(): return click(.18)
def shatter():
    n = int(.9 * SR); y = lp(np.random.randn(n), .5) * np.exp(-np.arange(n) / SR * 7) * .6
    for f in (2400, 3100, 4200, 5100): y += sine(f, .9, 5)[:n] * .08
    return y
def rise(d):
    n = int(d * SR); t = np.arange(n) / SR
    nz = np.random.randn(n); w = t / d
    return (lp(nz, .05) * (1 - w) + lp(nz, .35) * w) * w ** 2 * .7 + np.sin(2 * np.pi * np.cumsum(200 + 900 * (t / d) ** 2) / SR) * (t / d) ** 2 * .12

def render_audio(key):
    m = json.load(open(f'vv/{key}.json'))
    dur = m['dur']; n = int(dur * SR)
    S = np.zeros((n, 2))
    rnd = np.random.RandomState(4)
    for t, kind, arg in m['events']:
        if t < 0 or t >= dur: continue
        g = 1.
        if kind == 'whoosh': x = whoosh((arg or .35) + .12, .38); t -= .06
        elif kind == 'hit': x = M.impact()[:int(1.2 * SR)] * .55
        elif kind == 'land': x = thud(1.)
        elif kind == 'shimmer': x = shimmer() * 1.6
        elif kind == 'firework': x = crackle()
        elif kind == 'pop': x = pop(.42)
        elif kind == 'wpop': x = click(.08)
        elif kind == 'tick': x = tick(.3)
        elif kind == 'type': x = click(.22)
        elif kind == 'buzz': x = buzz()
        elif kind == 'beep': x = beep()
        elif kind == 'flat': x = flat(arg or .4)
        elif kind == 'crt': x = crt()
        elif kind == 'inhale': x = breath(arg or 2.5, True)
        elif kind == 'exhale': x = breath(arg or 2.0, False) * .8
        elif kind == 'slot': x = slot()
        elif kind == 'ding': x = ding() * (1.5 if arg == 'big' else 1.)
        elif kind == 'shatter': x = shatter()
        elif kind == 'rise': x = rise(arg or 2.)
        else: continue
        pan = rnd.uniform(-.15, .15)
        add(S[:, 0], x * (1 - pan), t); add(S[:, 1], x * (1 + pan), t + .0015)
    mu = music2.gen(dur, m['bpm'], m['style'], m['root'], m['end_beats'], m.get('prog', 0), m.get('muffle', False))
    A = np.stack([mu, np.roll(mu, 60)], 1) * .78 + S
    A = np.tanh(A * 1.05); A /= max(1e-6, np.abs(A).max()) * 1.1
    Sx = np.tanh(S * 1.2); Sx /= max(1e-6, np.abs(Sx).max()) * 1.25
    sf.write(f'vv/a_{key}.wav', A, SR); sf.write(f'vv/s_{key}.wav', Sx, SR)

if __name__ == '__main__':
    for k in sys.argv[1:]: render_audio(k); print('audio', k, flush=True)
