import sys, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import lfilter
from sfx import whoosh, thud, shimmer, add, lp, SR
def click(loud=.25):
    n=int(.04*SR); x=np.random.randn(n); x=x-lp(x,.3); return x*np.exp(-np.arange(n)/SR*140)*loud
def pop(loud=.5):
    n=int(.12*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*(600+900*np.exp(-t*40))*t)*np.exp(-t*30)*loud
def tick(loud=.45):
    n=int(.25*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*1320*t)+.5*np.sin(2*np.pi*1980*t))*np.exp(-t*14)*loud
def crackle():
    n=int(1.3*SR); y=np.zeros(n)
    for _ in range(60):
        i=np.random.randint(0,n-2000); m=np.random.randint(200,900); y[i:i+m]+=np.random.randn(m)*np.exp(-np.arange(m)/m*5)*np.random.uniform(.1,.4)
    return y*np.exp(-np.arange(n)/SR*1.5)
if __name__=='__main__':
    key=sys.argv[1]; m=json.load(open(f'v_{key}.json'))
    subprocess.run(['python3','music.py',str(m['dur']),f'm_{key}.wav',str(m['bpm']),m['music'],str(m['end_beats'])],check=True)
    a,_=sf.read(f'm_{key}.wav'); np.random.seed(2); M=a*(.8 if m['music']!='soft' else .9)
    soft=m['music']=='soft'
    for t,k in m['events']:
        if k=='whoosh': x=whoosh(m['td']+.1,.3 if soft else .45); t-=.05
        elif k=='land': x=thud(1.0)
        elif k=='shimmer': x=shimmer()*1.5
        elif k=='firework': x=crackle()
        elif k=='swipe': x=whoosh(.25,.3)
        elif k=='pop': x=pop()
        elif k=='tick': x=tick()
        elif k=='type': x=click()
        else: continue
        add(M[:,0],x,t); add(M[:,1],x,t+.002)
    M=np.tanh(M*1.1); M/=np.abs(M).max()*1.1
    sf.write(f'a_{key}.wav',M,SR)
    