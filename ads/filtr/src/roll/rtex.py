import os, sys
from PIL import Image, ImageDraw
h = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [h + '/../casefile', h + '/../filtr']
from cf import F, FB
im = Image.new('L', (1920, 1320), 0); d = ImageDraw.Draw(im)                              # x along the tube, y around it
for y in (330, 990): d.text((470, y), 'VAPE', font=F(270, FB), fill=255, anchor='mm'); d.text((1340, y), '20mg nicotine', font=F(108, FB), fill=230, anchor='mm')
im.save('tube_ink.png')
