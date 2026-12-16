import sys, soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('../kok/kokoro-v1.0.onnx','../kok/voices-v1.0.bin')
V={'buzz':('bm_fable',0.92),'sage':('bm_george',0.86)}
for line in open('lines.tsv'):
    i,ch,txt=line.rstrip('\n').split('\t'); v,sp=V[ch]
    a,sr=k.create(txt,voice=v,speed=sp,lang='en-gb'); sf.write(f'vo/raw_{i}.wav',a,sr); print(i,round(len(a)/sr,2))
