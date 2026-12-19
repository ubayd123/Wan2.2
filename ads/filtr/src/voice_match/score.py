import numpy as np, sys
sys.argv=['x']
from kokoro_onnx import Kokoro
S='/tmp/claude-0/s/980674709195/scratchpad'
k = Kokoro(f'{S}/models/kokoro/model.onnx', f'{S}/models/kokoro/voices.npz')
TXT = "Subject. Codename, the habit keeper. Classification, daily ritual. Risk level, high. Final advisory, do not underestimate the subject."
def yin(x, sr, fmin=70, fmax=450, th=.1):
    n=len(x); tmax=int(sr/fmin); tmin=int(sr/fmax)
    d=np.array([np.sum((x[:n-tmax]-x[t:n-tmax+t])**2) for t in range(tmax+1)])
    cm=d.copy(); cm[1:]=d[1:]*np.arange(1,tmax+1)/np.maximum(1e-12,np.cumsum(d[1:])); cm[0]=1
    for t in range(tmin,tmax):
        if cm[t]<th and cm[t]<=cm[t+1]: return sr/t
def stats(a, sr):
    a16=np.interp(np.arange(0,len(a)/sr,1/16000),np.arange(len(a))/sr,a); r=np.sqrt((a16**2).mean()); f=[]
    for i in range(0,len(a16)-960,320):
        x=a16[i:i+960]; x=x-x.mean()
        if np.sqrt((x**2).mean())<r*.5: continue
        v=yin(x,16000); 
        if v: f.append(v)
    f=np.array(f); n=2048; fr=np.fft.rfftfreq(n,1/sr); P=np.zeros(len(fr))
    for i in range(0,len(a)-n,n//2): P+=np.abs(np.fft.rfft(a[i:i+n]*np.hanning(n)))**2
    m=(fr>80)&(fr<8000); cen=(P*fr)[m].sum()/P[m].sum()
    st=12*np.log2(f/np.median(f))
    return np.median(f), np.percentile(f,5), np.percentile(f,95), cen, st.std()
R=(239,205,327,563,None)
names=sorted(k.get_voices()); out=[]
for nm in names:
    if not nm[1]=='f': continue
    for lang in (['en-gb'] if nm[0]=='b' else ['en-us','en-gb']):
        a,sr=k.create(TXT, voice=nm, speed=.95, lang=lang)
        m,p5,p95,cen,sd=stats(a,sr)
        sc=abs(12*np.log2(m/239))+abs(12*np.log2(p95/327))*.5+abs(np.log2(cen/563))*6
        out.append((sc,nm,lang,round(m),round(p5),round(p95),round(cen),round(sd,2)))
for o in sorted(out): print(o)
