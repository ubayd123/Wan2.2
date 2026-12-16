import json, wave, subprocess, numpy as np
SR=44100; FPS=24; rng=np.random.default_rng(7)
def load(p):
    w=wave.open(p); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
def dur(i): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'vo/{i}.wav']))
CH={}; 
for l in open('lines.tsv'): i,c,t=l.rstrip('\n').split('\t'); CH[i]=(c,t)
START={}; T=[0.0]; EV={}
def say(i,g): T[0]+=g; START[i]=round(T[0],3); T[0]+=dur(i)
say('b1',.6); say('s1',1.2); say('b2',1.0); say('b3',1.3); say('s2',1.2); say('b4',1.3); say('s3',1.1); say('b5',1.4); say('s4',.9)
EV['end']=round(T[0]+1.0,3); DUR=round(EV['end']+4.0,3)
N=int(SR*DUR); vo=np.zeros(N); sfx=np.zeros(N); mus=np.zeros(N); amb=np.zeros(N)
def put(b,x,t,g=1.):
    a=int(t*SR); e=min(len(b),a+len(x))
    if e>a: b[a:e]+=x[:e-a]*g
def tt(d): return np.arange(int(d*SR))/SR
def lp(x,k): c=np.cumsum(np.insert(x,0,0)); y=(c[k:]-c[:-k])/k; return np.pad(y,(0,len(x)-len(y)))
lines=[]
for i,t in START.items():
    x=load(f'vo/{i}.wav'); put(vo,x,t)
    hop=SR//FPS; env=[float(np.sqrt(np.mean(x[k:k+hop]**2))) for k in range(0,len(x),hop)]; m=max(env)
    lines.append(dict(id=i,ch=CH[i][0],text=CH[i][1],start=t,dur=len(x)/SR,env=[round(min(1,e/m*1.5),3) for e in env]))
# ambience: soft room tone + faint fridge hum
n=rng.standard_normal(N); amb+=lp(lp(n,40),40)*.5; amb+=np.sin(2*np.pi*50*np.arange(N)/SR)*.004+np.sin(2*np.pi*100*np.arange(N)/SR)*.002
# music: slow warm electric piano + soft bass, late-evening feel
def ep(f,d,g):
    t=tt(d); return (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t)+.08*np.sin(6*np.pi*f*t))*np.exp(-t*1.4)*(1+.12*np.sin(2*np.pi*4.5*t))*g
nh=lambda n:440*2**((n-69)/12)
CH_=[[53,57,60,64],[52,55,59,62],[50,53,57,60],[48,52,55,59]]
b=60/76; t=0.; k=0
while t<EV['end']:
    ch=CH_[(k//4)%4]
    if k%4==0:
        for j,nn in enumerate(ch): put(mus,ep(nh(nn),b*4.2,.11),t+j*.03)
        put(mus,ep(nh(ch[0]-24),b*4,.22),t)
    if k%4==2: put(mus,ep(nh(ch[2]+12),b*1.5,.05),t+.02)
    t+=b; k+=1
# end card chord
for j,nn in enumerate([60,64,67,72]): put(mus,ep(nh(nn),3.5,.14),EV['end']+j*.06)
# sfx: soft pops for on-screen panels
def pop(): d=.1; f=np.geomspace(500,1100,int(d*SR)); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt(d)*30); return x*.25
def whoosh(d=.45): n=rng.standard_normal(int(d*SR)); n=n-lp(n,25); return n*np.sin(np.pi*tt(d)/d)**2*.08
for i in ('b3','s2','b4','s4'): put(sfx,pop(),START[i]+.25)
put(sfx,whoosh(),EV['end']-.3,1.)
venv=lp(np.abs(vo),5000)*7; duck=1-.6*np.clip(venv,0,1)
mix=vo*.95+sfx*.6+mus*duck*.55+amb*.6
fi=int(.4*SR); mix[:fi]*=np.linspace(0,1,fi); fo=int(1.2*SR); mix[-fo:]*=np.linspace(1,0,fo)
mix=np.tanh(mix*1.05)*.95
with wave.open('soundtrack.wav','w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes())
json.dump(dict(dur=DUR,fps=FPS,lines=lines,ev=EV),open('timeline.json','w'))
print('DUR',DUR); [print(L['id'],round(L['start'],2),round(L['start']+L['dur'],2)) for L in lines]
