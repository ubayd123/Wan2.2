import sys, soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('../kok/kokoro-v1.0.onnx','../kok/voices-v1.0.bin')
V={'buzz':('am_puck',1.04),'sage':('am_onyx',0.93),'dozy':('af_nicole',0.92),'puff':('am_liam',0.95),'maya':('af_heart',0.98),'ciggy':('bm_lewis',0.84)}
only=sys.argv[1:]
for line in open('lines.tsv'):
    i,ch,txt=line.rstrip('\n').split('\t')
    if only and i not in only: continue
    v,sp=V[ch]
    a,sr=k.create(txt,voice=v,speed=sp,lang='en-us')
    sf.write(f'vo/raw_{i}.wav',a,sr); print(i,ch,round(len(a)/sr,2))
