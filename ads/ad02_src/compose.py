import os, sys, json, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D=os.path.dirname(os.path.abspath(__file__))
TL=json.load(open(f'{D}/timeline.json')); FPS=24; N=int(round(TL['dur']*FPS))
L={l['id']:(l['start'],l['start']+l['dur']) for l in TL['lines']}
END=TL['ev']['end']
W,H=1080,1920
FB='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
FM='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
GOLD=(247,194,0); PLUM=(150,96,210); WHITE=(255,255,255)
def F(p,s): return ImageFont.truetype(p,s)

# caption cues: (t0,t1,[lines of (text,colour)])
def mid(a,b): return (a+b)/2
b1=L['b1']; b2=L['b2']
CUES=[
 (b1[0],mid(*b1)-.4,[[('Still smoking',WHITE)],[('and vaping?',WHITE)]]),
 (mid(*b1)-.4,b1[1]+.5,[[("It's almost ",WHITE),('2027.',GOLD)]]),
 (L['s1'][0],L['s1'][1]+.5,[[('No nicotine. No smoke.',WHITE)],[('Just the habit.',GOLD)]]),
 (b2[0],mid(*b2)+.6,[[("It's not just the",WHITE)],[('nicotine you miss.',WHITE)]]),
 (mid(*b2)+.6,b2[1]+.6,[[("It's the ",WHITE),('routine.',GOLD)]]),
 (L['b3'][0],L['b3'][1]+.6,[[('ENERGY',GOLD)],[('dragging mornings &',WHITE)],[('the mid-afternoon wall',WHITE)]]),
 (L['s2'][0],L['s2'][1]+.6,[[('CALM',PLUM)],[('stressful moments',WHITE)],[('& nights out',WHITE)]]),
 (L['b4'][0],L['s3'][1]+.6,[[('No batteries.',WHITE)],[('No charging.',GOLD)]]),
 (L['b5'][0],L['b5'][1]+.5,[[('Keep the habit.',WHITE)],[('Drop the junk before ',WHITE),('2027.',GOLD)]]),
]
CTA0=L['s4'][0]

def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def pill(img,box,r,fill):
    d=ImageDraw.Draw(img); d.rounded_rectangle(box,r,fill=fill)

def caption(base,lines,k,y=420,size=70):
    f=F(FB,size); lh=int(size*1.22)
    ws=[sum(f.getlength(t) for t,_ in ln) for ln in lines]
    bw=int(max(ws))+90; bh=lh*len(lines)+50
    lay=Image.new('RGBA',(bw,bh),(0,0,0,0)); d=ImageDraw.Draw(lay)
    d.rounded_rectangle((0,0,bw-1,bh-1),34,fill=(18,12,10,185))
    for i,ln in enumerate(lines):
        x=(bw-ws[i])/2; yy=25+i*lh
        for t,c in ln:
            d.text((x+3,yy+4),t,font=f,fill=(0,0,0,160)); d.text((x,yy),t,font=f,fill=c+(255,)); x+=f.getlength(t)
    s=.82+.18*ease(k/.18) if k<.18 else 1.0
    a=ease(k/.12)
    if s!=1: lay=lay.resize((max(1,int(bw*s)),max(1,int(bh*s))),Image.LANCZOS)
    if a<1: lay.putalpha(lay.getchannel('A').point(lambda v:int(v*a)))
    base.alpha_composite(lay,((W-lay.width)//2,int(y-lay.height/2)))

def cta(base,t):
    k=t-CTA0
    a=ease(k/.35)
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    f1=F(FB,62); f2=F(FB,78); f3=F(FB,44)
    # product row
    row=[('ENERGY',GOLD),('  ·  ',WHITE),('CALM',PLUM),('  ·  ',WHITE),('2-PACK DUO',WHITE)]
    rw=sum(f1.getlength(s) for s,_ in row); x=(W-rw)/2; y=1330
    d.rounded_rectangle(((W-rw)/2-40,y-26,(W+rw)/2+40,y+92),30,fill=(18,12,10,190))
    for s,c in row: d.text((x+3,y+4),s,font=f1,fill=(0,0,0,150)); d.text((x,y),s,font=f1,fill=c+(255,)); x+=f1.getlength(s)
    # pulsing button
    p=1+.05*math.sin(k*2*math.pi*1.4)
    bt='LINK IN BIO'; tw=f2.getlength(bt); bw=(tw+150)*p; bh=130*p; cy=1520
    d.rounded_rectangle(((W-bw)/2,cy-bh/2,(W+bw)/2,cy+bh/2),bh/2,fill=GOLD+(255,))
    d.text((W/2,cy),bt,font=F(FB,int(78*p)),fill=(30,18,6,255),anchor='mm')
    # arrow under
    d.polygon([(W/2-22,cy+bh/2+22),(W/2+22,cy+bh/2+22),(W/2,cy+bh/2+48)],fill=WHITE+(230,))
    if t>=END-.2:
        sub='Zero nicotine · Zero smoke · No batteries'
        d.text((W/2,420),sub,font=f3,fill=WHITE+(235,),anchor='mm',stroke_width=3,stroke_fill=(0,0,0,170))
    small='Nicotine-free herbal aroma inhaler'
    d.text((W/2,1655),small,font=F(FM,26),fill=(255,255,255,200),anchor='mm',stroke_width=2,stroke_fill=(0,0,0,150))
    if a<1: lay.putalpha(lay.getchannel('A').point(lambda v:int(v*a)))
    base.alpha_composite(lay)

def src(i):
    for j in (i,i-1,i+1,i-2):
        p=f"{os.environ.get('FRAMES',D+'/frames')}/f{j:05d}.png"
        if 0<=j<N and os.path.exists(p): return p
    return None

def frame(i):
    t=i/FPS
    im=Image.open(src(i)).convert('RGB').resize((W,H),Image.LANCZOS)
    im=im.filter(ImageFilter.UnsharpMask(1.2,40,2)).convert('RGBA')
    # subtle vignette-free top/bottom gradient for legibility
    if t>=CTA0: cta(im,t)
    else:
        for t0,t1,lines in CUES:
            if t0<=t<t1: caption(im,lines,t-t0)
    return im.convert('RGB')

if __name__=='__main__':
    out=sys.argv[1] if len(sys.argv)>1 else f'{D}/comp'
    os.makedirs(out,exist_ok=True)
    only=[float(x) for x in os.environ.get('TIMES','').split(',') if x]
    idx=[int(round(x*FPS)) for x in only] if only else range(N)
    for i in idx:
        if src(i) is None: continue
        frame(i).save(f'{out}/c{i:05d}.jpg',quality=93)
