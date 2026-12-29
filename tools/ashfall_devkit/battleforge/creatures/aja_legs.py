"""Aja from behind: two legs and two heels, where her front legs had been turned round (the author, 29 December 2026). Run once on the sheet before aja_polish.py; kept for the record."""
from PIL import Image; import numpy as np
f='/tmp/demo/games/tbs/src/graphics/monster/aja.png'; im=Image.open(f); a=np.asarray(im).copy(); g=np.asarray(Image.open('/tmp/aj_d9b9f99283.png'))
G=g[64:128]; C={'m':G[48,36],'l':G[43,34],'d':G[42,36],'k':G[55,33],'b':G[57,34],'r':G[54,35]}; C['h']=a[64+45,41]   # greys, the boot's two blacks, its red edge
rows='''
..ddmmmmmmmdd..
.ddmmmmmmmmmdd.
.dmmhhmmmhhmmd.
.dmmhmmmmmhmmd.
.dmmmmmdmmmmmd.
.dmmmmmdmmmmmd.
.ddmmmddmmmmdd.
..dmmmdkdmmmmd.
..dmmmdkdmmmmd.
..dmhmdkdmhmmd.
..dmhmd.dmhmmd.
..dmhmd.dmhmd..
..dmmmd.dmmmd..
...dmmd.dmmd...
...dmmd.dmmd...
..dmhmd.dmhmd..
..dmhmd.dmhmd..
..rrrrr.rrrrr..
..kbbbk.kbbbk..
..kbdbk.kbdbk..
..kbdbk.kbdbk..
..kbdbk.kbdbk..
...kbk...kbk...
...kbk...kbk...
...kbk...kbk...
..kkbkk.kkbkk..
..kkkkk.kkkkk..'''.strip('\n').split('\n')
assert len(rows)==27,len(rows)
def leg(F,x,y,c,front):
    if c!='.' and 0<=x<64 and y<64: F[y,x]=C[c]
def is_leg(v): return v in LEG
OFF={1:0,7:-2,13:0,17:0,19:0,23:0,27:0}
for k,off in OFF.items():
    F=a[k*64:k*64+64]; N=g[k*64:k*64+64]
    # clear her front legs: all under the belt that is grey, black or dark red and not the braid's
    x0,x1=29+off,43+off
    for y in range(36,64):
        for x in range(x0,x1+(1 if y>41 else 0)):
            F[y,x]=0
        for x in range(x1,x1+7):
            if y>42: F[y,x]=0
    for j,r in enumerate(rows):
        for i,c in enumerate(r): 
            x=30+off+i
            if c!='.' and (F[36+j,x]==0): F[36+j,x]=C[c]
# the hurt pose: the same legs, the right one thrown out
F=a[9*64:10*64]
for y in range(37,64):
    for x in range(26,58):
        if y>=41 or x<42: F[y,x]=0
for j,r in enumerate(rows):
    y=37+j
    if y>63: break
    t=max(0,j-6)
    for i,c in enumerate(r):
        if c=='.': continue
        x=29+i-(t//10) if i<7 else 29+i+int(t*.42)
        if j<7: x=29+i
        if F[y,x]==0: F[y,x]=C[c]
o=Image.fromarray(a,'P'); o.putpalette(im.getpalette()); o.save('/tmp/aj_new.png')
from PIL import ImageDraw
Z=6; p=np.array(im.getpalette()[:768]).reshape(-1,3).astype('uint8'); o=Image.new('RGB',(64*Z*5,64*Z),(70,98,116))
for i,k in enumerate((1,7,9,13,27)):
    q=a[k*64:k*64+64]; o.paste(Image.fromarray(p[q]).resize((64*Z,64*Z),0),(i*64*Z,0),Image.fromarray(((q>0)*255).astype('uint8')).resize((64*Z,64*Z),0))
o.save('/tmp/s.png')
