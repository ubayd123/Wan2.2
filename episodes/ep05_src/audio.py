"""Episode 2 soundtrack (VO + SFX + lo-fi podcast music) and timeline.js."""
import json, wave
import numpy as np

SR = 44100; FPS = 30
rng = np.random.default_rng(11)

def load(p):
    w = wave.open(p)
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768

import subprocess
def dur(i): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'vo/{i}.wav']))
START={}; EV={}; T=[0.0]
def say(i,gap=0.5):
    T[0]+=gap; START[i]=round(T[0],2); T[0]+=dur(i)
EV['door']=0.2; EV['hallcough']=0.9; T[0]=1.5
say('b1',0.5); EV['wheeze']=round(T[0]+0.1,2); say('c1',0.8); say('s1',0.6); say('c2',0.7); EV['cough2']=round(T[0]+0.1,2)
say('b2',0.9); EV['park0']=round(START['b2']+1.3,2); EV['park1']=round(T[0]+0.45,2)
say('b3',0.9); say('s2',0.7); say('s3',0.7); say('d1',0.7); EV['yawn']=round(T[0]+0.1,2); T[0]+=1.3
say('c3',0.8); say('s4',0.4); say('b4',0.8); say('s5',0.6); EV['sting']=round(T[0]+0.6,2)
DUR=round(T[0]+4.2,2)
print('DUR',DUR,EV)
CH = {}
for line in open('lines.tsv'):
    i, c, txt = line.rstrip('\n').split('\t'); CH[i] = (c, txt)
N = int(SR * DUR)
vo = np.zeros(N); music = np.zeros(N); sfx = np.zeros(N)
def put(buf, x, t, g=1.0):
    a = int(t * SR); b = min(len(buf), a + len(x))
    if b > a: buf[a:b] += x[:b - a] * g
lines = []
for i, t in START.items():
    x = load(f'vo/{i}.wav'); x = x / (np.abs(x).max() + 1e-9) * 0.9
    put(vo, x, t)
    hop = SR // FPS
    env = [float(np.sqrt(np.mean(x[k:k + hop] ** 2))) for k in range(0, len(x), hop)]
    m = max(env) or 1
    lines.append(dict(id=i, ch=CH[i][0], text=CH[i][1], start=t, dur=len(x) / SR,
                      env=[round(min(1, e / m * 1.4), 2) for e in env]))
def tt(d): return np.arange(int(d * SR)) / SR
def adsr(n, a=0.01, r=0.1):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e
def lowpass(x, k):
    c = np.cumsum(np.insert(x, 0, 0)); y = (c[k:] - c[:-k]) / k
    return np.pad(y, (0, len(x) - len(y)))
def noise(d): return rng.standard_normal(int(d * SR))
def tone(f, d, g=1.0): return np.sin(2 * np.pi * f * tt(d)) * g
def sweep(f0, f1, d):
    f = np.geomspace(f0, f1, int(d * SR)); return np.sin(2 * np.pi * np.cumsum(f) / SR)

def ring():
    d = 0.9; t = tt(d)
    x = (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * (np.sin(2 * np.pi * 20 * t) > 0)
    return x * adsr(len(t), 0.01, 0.05) * 0.18
def click(): d = 0.05; return noise(d) * np.exp(-tt(d) * 120) * 0.6 + tone(1800, d) * np.exp(-tt(d) * 90) * 0.3
def thump(f=80, d=0.3): t = tt(d); return np.sin(2 * np.pi * f * t * (1 - .4 * t)) * np.exp(-t * 14)
def airhorn():
    d = 0.75; t = tt(d); x = sum(np.sign(np.sin(2 * np.pi * f * t)) for f in (466, 587, 698)) / 3
    return lowpass(x, 6) * adsr(len(t), 0.02, 0.15) * 0.22
def splash(): d = 0.35; return lowpass(noise(d), 25) * np.exp(-tt(d) * 7) * 1.4
def whoosh(d=0.3):
    n = noise(d); n = n - lowpass(n, 30); return n * np.sin(np.pi * tt(d) / d) ** 2 * 0.2
def callwait():
    return np.concatenate([tone(620, .12, .2) * adsr(int(.12 * SR), .005, .03), np.zeros(int(.1 * SR)),
                           tone(620, .12, .2) * adsr(int(.12 * SR), .005, .03), np.zeros(int(.08 * SR)),
                           (lowpass(noise(.2), 2) * .15)])
def dialtone(d=0.7): t = tt(d); return (np.sin(2 * np.pi * 350 * t) + np.sin(2 * np.pi * 440 * t)) * 0.08 * adsr(len(t), .01, .05)
def snore():
    d = 1.0; t = tt(d); return (lowpass(noise(d), 25) * 2 + .4 * np.sin(2 * np.pi * 85 * t) * np.sign(np.sin(2 * np.pi * 42 * t))) * np.sin(np.pi * t / d) ** 2 * 0.3
def doorbell():
    out = np.zeros(int(1.2 * SR))
    for k, f in enumerate([1318, 1046]):
        x = (tone(f, 1.0) + .3 * tone(f * 2.7, 1.0)) * np.exp(-tt(1.0) * 4) * 0.2
        a = int(k * .18 * SR); out[a:a + len(x)] += x[:len(out) - a]
    return out
def dings():
    out = np.zeros(int(1.0 * SR))
    for k, f in enumerate([1046, 1318, 1568, 2093]):
        x = tone(f, .5) * np.exp(-tt(.5) * 8) * .2; a = int(k * .09 * SR); out[a:a + len(x)] += x[:len(out) - a]
    return out
def tick(): return tone(2400, .03) * np.exp(-tt(.03) * 150) * .4
def glitch(d=0.4):
    x = np.sign(np.sin(2 * np.pi * 90 * tt(d))) * (rng.random(int(d * SR)) > .5)
    return lowpass(x.astype(float), 3) * 0.08
def dun(): return sum(np.sign(np.sin(2 * np.pi * f * tt(.6))) for f in (110, 131)) / 2 * np.exp(-tt(.6) * 4) * .25

st=lambda i:START[i]
en=lambda i:START[i]+dur(i)
def coin():
    out=np.zeros(int(.6*SR))
    for k,f in enumerate([2093,2637]):
        x=(tone(f,.4)+.4*tone(f*2.4,.4))*np.exp(-tt(.4)*9)*.18; a=int(k*.07*SR); out[a:a+len(x)]+=x[:len(out)-a]
    return out
def pop(): return sweep(300,900,.09)*adsr(int(.09*SR),.003,.05)*.35
def snap_(): d=.12; return lowpass(noise(d),2)*np.exp(-tt(d)*40)*.5+tone(1400,d)*np.exp(-tt(d)*50)*.2
def cough():
    out=[]
    for d in (0.16,0.14,0.22):
        n=lowpass(noise(d),6)*np.exp(-tt(d)*14)*1.2+0.3*np.sin(2*np.pi*140*tt(d))*np.exp(-tt(d)*20)
        out+=[n,np.zeros(int(0.07*SR))]
    return np.concatenate(out)
def echo(x,dl=.12,g=.4):
    y=np.concatenate([x,np.zeros(int(dl*3*SR))]); 
    for k in (1,2): a=int(dl*k*SR); y[a:a+len(x)]+=x*g**k
    return y
def creak():
    d=1.0; t=tt(d); f=180+60*np.sin(2*np.pi*1.3*t)+30*rng.standard_normal(len(t)).cumsum()/600
    x=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*lowpass(np.abs(noise(d)),40)*.6
    return lowpass(x,4)*adsr(len(t),.05,.3)*.35
def wheeze(d=1.0):
    n=noise(d); n=n-lowpass(n,6); e=np.abs(np.sin(np.pi*tt(d)/d*2))
    return lowpass(n,2)*e*.18
def tap(): return thump(220,.08)*.5
def bird(f=3200):
    out=np.zeros(int(.6*SR))
    for k in range(3):
        x=sweep(f,f*1.3,.07)*adsr(int(.07*SR),.005,.03)*.12; a=int(k*.11*SR); out[a:a+len(x)]+=x
    return out
def step(): d=.08; return lowpass(noise(d),3)*np.exp(-tt(d)*40)*.25
def inhale(): d=.9; n=noise(d); n=n-lowpass(n,40); return n*np.linspace(0,1,len(n))**1.5*adsr(len(n),.05,.1)*.22
def exhale(): d=1.0; n=noise(d); n=n-lowpass(n,60); return n*np.linspace(1,0,len(n))**1.2*adsr(len(n),.08,.2)*.16
put(sfx, creak(), EV['door'])
put(sfx, echo(cough()*.7), EV['hallcough'])
put(sfx, wheeze(1.1), EV['wheeze'], 1); put(sfx, wheeze(1.0), en('c1')+.05, .8)
for k in range(5): put(sfx, tap(), st('c1')+k*.9, .7)
for k in range(4): put(sfx, tap(), st('s1')+.1+k*.6, .6)
put(sfx, cough(), EV['cough2'], .8)
for i in ('s1','c2','b2','b3','s2','s3','d1','c3','b4','s5'): put(sfx, whoosh(.25), st(i)-.3, .3)
put(sfx, whoosh(.5), EV['park0']-.2, .6); put(sfx, whoosh(.5), EV['park1']-.2, .6)
for k in range(int((EV['park1']-EV['park0'])/.42)): put(sfx, step(), EV['park0']+k*.42, .8)
for k,f in enumerate([3200,2700,3600,3000]): put(sfx, bird(f), EV['park0']+.3+k*.9, .9)
put(sfx, lowpass(noise(EV['park1']-EV['park0']),80)*1.5*adsr(int((EV['park1']-EV['park0'])*SR),.3,.3)*.15, EV['park0'])
put(sfx, inhale(), st('b3')+2.0); put(sfx, dings()*.5, st('b3')+2.8)
put(sfx, inhale(), st('s3')+1.6, 1.0); put(sfx, exhale(), st('s3')+2.6, 1.0)
y=load('vo/yawn.wav'); y=y/np.abs(y).max()*.7; put(sfx, y[:int(1.2*SR)]*adsr(min(len(y),int(1.2*SR)),.02,.3), EV['yawn'])
put(sfx, cough()[:int(.25*SR)], en('c3')+.1, .6)
put(sfx, dings(), st('b4')+5.3, .8)
put(sfx, whoosh(.4), EV['sting']-.1, .7); put(sfx, dings(), EV['sting']+.1, .6)

def ep(f, d, g=.2):  # electric piano
    t = tt(d); x = (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * 2 * f * t) + .1 * np.sin(2 * np.pi * 3 * f * t))
    return x * np.exp(-t * 2.2) * (1 + .15 * np.sin(2 * np.pi * 5 * t)) * g
def nh(n): return 440 * 2 ** ((n - 69) / 12)
def kick(): t = tt(.25); return np.sin(2 * np.pi * 55 * t * (1 + 2 * np.exp(-t * 30))) * np.exp(-t * 14) * .7
def snare(): d = .18; return lowpass(noise(d), 3) * np.exp(-tt(d) * 22) * .35
def hat(): d = .05; n = noise(d); return (n - lowpass(n, 4)) * np.exp(-tt(d) * 70) * .18
CH_ = [[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]]  # Am7 Fmaj7 G7 Em7

def groove(t0, t1, bpm, gain=1.0, drums=True):
    b = 60 / bpm; t = t0; k = 0
    while t < t1:
        bar = (k // 8) % 4
        if k % 8 == 0:
            for j, n in enumerate(CH_[bar]): put(music, ep(nh(n), b * 4), t + j * .01, .55 * gain)
            put(music, ep(nh(CH_[bar][0] - 24), b * 4, .5), t, gain)
        if drums:
            if k % 8 in (0, 5): put(music, kick(), t, gain)
            if k % 8 in (2, 6): put(music, snare(), t, gain)
            put(music, hat(), t + (b / 2 * .12 if k % 2 else 0), gain * (.7 if k % 2 else 1))
        t += b / 2; k += 1

def pad(fs, d):
    t = tt(d); x = sum(np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * 2 * f * t) for f in fs)
    return x / len(fs) * adsr(len(t), .9, .9) * .35
groove(0.0, EV['park0']-.2, 84, .45, drums=False)
def bright(t0,t1):
    b_=60/112; t=t0; k=0
    prog=[[60,64,67,72],[55,59,62,67],[57,60,64,69],[53,57,60,65]]
    while t<t1:
        c=prog[(k//8)%4]; n=c[[0,2,1,3,2,1,3,2][k%8]]
        put(music, ep(nh(n+12), .5, .12), t, 1)
        if k%8==0: put(music, ep(nh(c[0]-12), 1.8, .25), t, 1)
        t+=b_/2; k+=1
bright(EV['park0']-.2, EV['park1'])
groove(EV['park1'], st('s2')-.4, 90, .55)
put(music, pad([nh(n) for n in (53, 57, 60, 64)], en('s3')-st('s2')+1.0), st('s2')-.4, .65)
for j, n in enumerate([79, 76, 72, 76, 74, 71]): put(music, ep(nh(n), 1.2, .1), st('d1')+j*.6, 1)
put(music, pad([nh(n) for n in (50, 57, 60, 65)], en('s4')-st('c3')+.8), st('c3')-.4, .5)
groove(st('b4')-.3, EV['sting'], 96, .6)
for j, n in enumerate([72, 76, 79, 84]): put(music, ep(nh(n), 2.4, .2), EV['sting']+j*.08, 1)
put(music, pad([nh(n) for n in (48, 55, 60, 64, 67)], 3.6), EV['sting'], .8)

venv = lowpass(np.abs(vo), 4000) * 8
duck = 1 - .75 * np.clip(venv, 0, 1)
mix = vo * .95 + sfx * .7 + music * duck * .3
fade = np.ones(N); fade[-int(.5 * SR):] = np.linspace(1, 0, int(.5 * SR)); mix *= fade
mix = np.tanh(mix * 1.1) * .92
with wave.open('soundtrack.wav', 'w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
open('timeline.js', 'w').write('window.TL=' + json.dumps(dict(dur=DUR, fps=FPS, lines=lines, ev=EV)) + ';')
for L in lines: print(L['id'], L['start'], round(L['start'] + L['dur'], 2))
