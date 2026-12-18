import sys, numpy as np, soundfile as sf
SR=44100; BPM=120; B=60/BPM
STYLE='punch'
def tone(f,d,typ='saw'):
    t=np.arange(int(d*SR))/SR
    if typ=='sin': return np.sin(2*np.pi*f*t)
    ph=(f*t)%1; return 2*ph-1
def env(n,a=.005,r=.2):
    t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/r)
def lp(x,k):
    y=np.zeros_like(x); s=0
    for i in range(len(x)): s+= k*(x[i]-s); y[i]=s
    return y
def lpv(x,a=.15):
    from scipy.signal import lfilter
    return lfilter([a],[1,a-1],x)
def kick():
    n=int(.35*SR); t=np.arange(n)/SR; f=48+120*np.exp(-t*30)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*7)*1.0
def clap():
    n=int(.25*SR); return np.random.randn(n)*env(n,.001,.06)*.5
def hat():
    n=int(.06*SR); x=np.random.randn(n); x=x-lpv(x,.5); return x*env(n,.001,.015)*.35
def impact():
    n=int(2.2*SR); t=np.arange(n)/SR
    boom=np.sin(2*np.pi*np.cumsum(35+80*np.exp(-t*8))/SR)*np.exp(-t*2.2)
    nz=lpv(np.random.randn(n),.08)*np.exp(-t*3)*1.5
    return (boom+nz)*.9
def riser(d):
    n=int(d*SR); t=np.arange(n)/SR; x=np.random.randn(n)
    k=.02+.5*(t/d)**2
    from scipy.signal import lfilter
    y=np.concatenate([lfilter([kk],[1,kk-1],seg) for kk,seg in zip(np.linspace(.02,.6,20),np.array_split(x,20))])
    return y*(t/d)**2*.5
def mix(out,x,t,g=1):
    i=int(t*SR); j=min(len(out),i+len(x))
    if i<len(out): out[i:j]+=x[:j-i]*g
def main(dur,path,hook=2,end_beats=5,root=57):
    N=int((dur+2.5)*SR); L=np.zeros(N); np.random.seed(3)
    chords=[[0,3,7],[-4,0,3],[3,7,10],[-2,2,5]]
    nb=int(round(dur/B)); soft=STYLE=='soft'; hard=STYLE=='hard'
    if STYLE=='punch':
        mix(L,riser(hook*B),0,.8); mix(L,impact(),hook*B,1.0)
    if hard: hook=0; mix(L,impact(),0,.9)
    if soft: hook=0
    for b in range(hook,nb):
        t=b*B; drop_end=b>=nb-end_beats; ch=chords[(b-hook)//4%4]
        if soft:
            if b>=4 and not drop_end: mix(L,kick(),t,.35)
            if b%4==0:
                pad=sum(tone(440*2**((root-69+n)/12),4*B+.5,'saw') for n in ch)/3
                pad=lpv(pad,.04); pt=np.arange(len(pad))/SR
                mix(L,pad*np.minimum(1,pt/.6)*np.exp(-pt/4),t,.55)
            for j,n in enumerate([ch[0],ch[1],ch[2],ch[1]]):
                pl=tone(440*2**((root-69+n+12)/12),.4,'sin'); mix(L,pl*env(len(pl),.004,.18),t+j*B/4,.13 if not drop_end else .07)
            continue
        mix(L,kick(),t,(1.0 if hard else .9) if not drop_end else .5)
        if b%2==1 and not drop_end: mix(L,clap(),t,.8)
        if not drop_end:
            for q in ((0.25,.5,.75) if not hard else (0.25,.5,.75,.125,.375,.625,.875)): mix(L,hat(),t+q*B,.9 if q==.5 else .4)
        f0=440*2**((root-69+ch[0]-12)/12)
        bass=tone(f0,B*.9,'saw'); bass=lpv(bass,.06 if not hard else .1)*env(len(bass),.005,.25)
        mix(L,bass,t,.5 if not hard else .65)
        for e in (0,.5) if not drop_end else (0,):
            st=sum(lpv(tone(440*2**((root-69+n+12)/12),B*.45),.25) for n in ch)/3
            mix(L,st*env(len(st),.003,.09),t+e*B,.28)
    if not soft: mix(L,impact(),(nb-end_beats)*B,.7)
    pad=sum(tone(440*2**((root-69+n)/12),end_beats*B+1.5,'sin') for n in [0,3,7,12])/4
    pt=np.arange(len(pad))/SR; mix(L,pad*np.minimum(1,pt/.3)*np.exp(-pt/3)*.25,(nb-end_beats)*B)
    L=L[:int(dur*SR)]
    fade=int(.4*SR); L[-fade:]*=np.linspace(1,0,fade)
    L=np.tanh(L*1.3); L/=np.abs(L).max()*1.12
    st=np.stack([L,np.roll(L,60)],1)
    sf.write(path,st,SR)
if __name__=='__main__':
    if len(sys.argv)>3: BPM=float(sys.argv[3]); B=60/BPM; STYLE=sys.argv[4]
    main(float(sys.argv[1]),sys.argv[2],end_beats=int(sys.argv[5]) if len(sys.argv)>5 else 5)
