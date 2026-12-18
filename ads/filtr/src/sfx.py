import sys, json, numpy as np, soundfile as sf, subprocess
from scipy.signal import lfilter
SR=44100
def lp(x,a): return lfilter([a],[1,a-1],x)
def whoosh(d, loud=.5):
    n=int(d*SR); t=np.arange(n)/SR; x=np.random.randn(n)
    env=np.sin(np.pi*np.clip(t/d,0,1))**2
    segs=np.array_split(x,24); y=np.concatenate([lp(s,a) - lp(s,a*.3) for s,a in zip(segs,np.concatenate([np.linspace(.04,.5,12),np.linspace(.5,.04,12)]))])
    return y*env*loud*3
def thud(loud=1):
    n=int(.5*SR); t=np.arange(n)/SR
    return (np.sin(2*np.pi*np.cumsum(45+90*np.exp(-t*25))/SR)*np.exp(-t*9) + lp(np.random.randn(n),.1)*np.exp(-t*30)*.8)*loud
def shimmer():
    n=int(1.2*SR); t=np.arange(n)/SR; y=np.zeros(n)
    for f in (1760,2217,2637,3520): y+=np.sin(2*np.pi*f*t)*np.exp(-t*3)*(np.random.rand(n)>.4)
    return y*.12
def add(L,x,t,g=1):
    i=int(t*SR); j=min(len(L),i+len(x))
    if 0<=i<len(L): L[i:j]+=x[:j-i]*g
if __name__=='__main__':
    key=sys.argv[1]; meta=json.load(open(f'v_{key}.json'))
    sty={'punch':'punch','hard':'hard','soft':'soft'}[meta['music']]
    subprocess.run(['python3','music.py',str(meta['dur']),f'm_{key}.wav',str(meta['bpm']),sty,str(meta['end_beats'])],check=True)
    a,_=sf.read(f'm_{key}.wav'); np.random.seed(5)
    M=a.copy()
    td=meta['td']
    for c in meta['cuts'][:-1]:
        w=whoosh(td+.1,.35 if sty=='soft' else .5); add(M[:,0],w,c-.05); add(M[:,1],np.roll(w,80),c-.05)
    for l in meta['lands']:
        th=thud(1.0 if sty!='soft' else .6); add(M[:,0],th,l); add(M[:,1],th,l)
        if sty=='soft':
            s=shimmer(); add(M[:,0],s,l); add(M[:,1],s,l+.01)
    M=np.tanh(M*1.1); M/=np.abs(M).max()*1.1
    sf.write(f'a_{key}.wav',M,SR)
    