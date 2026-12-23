import sys; sys.path.insert(0,__file__.rsplit('/',1)[0]); from hm import *
S=[np.load('/tmp/play/heart.npy'),np.load('/tmp/play/who.npy'),frames(s(120))]
def cell(px,k=4):
    im=pal[px%224].astype('uint8'); im[px==0]=(80,80,110); return Image.fromarray(im).resize((32*k,32*k),0)
o=Image.new('RGB',(11*130,3*130),(80,80,110))
for j,q in enumerate(S):
    for i,f in enumerate((0,3,6,9,12,15,18,21,24,27,30)): o.paste(cell(q[f]),(i*130,j*130))
o.save('/tmp/play/z.png')

import re
W=[(30,8),(15,8),(18,8),(21,8),(24,8),(27,8)]; IDLE=[(0,70),(3,6),(0,60),(3,5),(0,6),(3,5),(0,30)]; NO=[(9,7),(0,6),(12,7),(0,6),(9,7),(0,6),(12,7),(0,10)]
def at(seq,t):
    t%=sum(n for _,n in seq)
    for f,n in seq:
        if t<n: return f
        t-=n
from PIL import ImageDraw, ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
seqs=[('idle',IDLE,0),('nod',[(0,40),(6,16)],0),('head shake',NO+[(0,40)],0),('walk: front',W,0),('walk: side',W,1),('walk: back',W,2)]
fr=[]
for t in range(0,192,4):
    g=Image.new('RGB',(6*134,300),(80,80,110)); d=ImageDraw.Draw(g)
    for i,(nm,q,k) in enumerate(seqs):
        d.text((i*134+18,4),nm,fill=(255,255,255),font=F)
        for j in range(2): g.paste(cell(S[j][at(q,t)+k]),(i*134,24+j*136))
    fr.append(g.quantize(64))
fr[0].save('/tmp/play/heart_and_who_moving.gif',save_all=True,append_images=fr[1:],duration=67,loop=0)
