import sys
from PIL import Image
ts=sys.argv[1:]; n=len(ts); cols=min(6,n); rows=(n+cols-1)//cols
W=Image.new('RGB',(360*cols,640*rows))
for i,t in enumerate(ts): W.paste(Image.open(f'snap_{t}.png').resize((360,640)),((i%cols)*360,(i//cols)*640))
W.save('contact.png')
