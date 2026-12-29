#!/usr/bin/env python3
"""The Vengeful Wraith on the map, drawn again (the author, 29 December 2026: "Her body looks short compared to her cloak … lacks a lot of detail. Compare her to Menardi Atropos").
The cloak now ends at her knees and hangs open over a purple lining, with her tunic, sleeves, belt, legs and boots to be seen; the hood has folds, a clasp and a face in its shadow.
Front and back are written as their left half and mirrored; the side looks right. Writes spr_559 (hooded) and gives spr_596 (hood down) the same body under its own head."""
import sys; from pathlib import Path; import numpy as np; from PIL import Image
S=Path(__file__).resolve().parents[3]/'games/tbs/src/graphics/sprite'
C={'.':0,'k':217,'d':13,'g':219,'G':87,'r':47,'P':203,'p':74,'v':154,'s':88,'S':45,'o':11,'y':59,'w':15,'l':209,'L':166,'n':82,'u':81,'U':80,'m':45,'M':88}
FRONT="""........kk ......kkdd .....kddgg ....kddgGr ....kdgGrP ...kddgkkr ...kdgkkkk ...kdgkppk ...kdgkPpk ...kddkvPk ...kddkSss ...kkddkSs ....oyddkk ..kkdggGdy .kddgdkkyw .kdgdkLLow kddgdkLLow
kdGgdklLow kdgdkulLnn kdgdkuwwyn kdgkUukwyw kdgkUukwwL kddkUukoyy kdkkUk.... k.kdk..... ..k.......""".split()
BACK="""........kk ......kkdd .....kddgg ....kddggG ....kdggGG ...kddggGg ...kdggggd ...kdgggdg ...kddggdg ...kddgdgg ...kdddggd ....kkdddk ....oykkkk ..kkdggddk .kddggddgk .kdggddgGk kddggdkgGd
kdggddkggd kdGgdkdggd kdGddkdgdk kdgddkggdk kdgdkdgddk kddgkdgdkd kdkgkddkkd k.kdk.dk.k ...k......""".split()
SIDE=""".......kkkkk........ .....kkdddddkk...... ....kddggggdddk..... ....kdgGGgggddkr.... ...kddgGGggggdkrP... ...kdggGgggddkkr.... ...kdgggggddkkkk.... ...kdggggddkkppk.... ...kdgggddkkkPpk....
...kddggdkkSsvPk.... ....kddgddkSsssk.... ....kkdddddkSssk.... .....kkkddoyykk..... ....kdgGggddyk...... ...kdgGddggGdyk..... ..kddgddggGddywk.... ..kdggddggdddLwk.... ..kdgddgGdddLLwk.... .kddgddggdkLLLnk.... .kdggdgGdkwlLkyk....
.kdgddggdukwkwwk.... kddgdgGduUukwwLk.... kdggdggdkuUkoyyk.... kdgkddgkkUkk........ kdk.kdk..k.......... kk...k..............""".split()
def grid(rows,mirror):
    a=np.zeros((32,32),'uint8')
    for j,r in enumerate(rows):
        r=r+r[::-1] if mirror else r; assert len(r)==20,(j,r)
        a[2+j,6:26]=[C[c] for c in r]
    return a
def leg(a,x,lift,back,side,under):
    """tights, then a tall boot; x is the left edge"""
    L=['mmmk','mMmk','wwl.','wwl.','wwl.','nnn.'] if not side else ['mmm.','mMm.','wwl.','wwl.','wwll','nnnn']
    for j,r in enumerate(L):
        y=25+j-lift
        for i,c in enumerate(r):
            v=C[c]
            if v and 0<=y<32 and (not under or a[y,x+i]==0): a[y,x+i]=v
def move(a,dy=0,dx=0): return np.roll(np.roll(a,dy,0),dx,1)
def frame(kind,view):
    """kind: stand, blink, nod, left, right (shaking the head), or a step 0-5"""
    a=grid((FRONT,SIDE,BACK)[view],view!=1); step=kind if isinstance(kind,int) else None; o=np.zeros_like(a)
    if step is not None:                                                 # the hem swings behind her
        sw=(1,2,1,0,2,1)[step]; b=a.copy()
        for y in range(19,28):
            n=round((y-18)/9*sw)
            if view==1: b[y,:15-0]=np.concatenate([a[y,n:15],a[y,15-n:15]]) if n else a[y,:15]
            elif step%3: b[y,6:12]=np.roll(a[y,6:12],-(n>0 and step<3)); b[y,20:26]=np.roll(a[y,20:26],(n>0 and step>2))
        a=b
    if kind=='blink' and view==0:
        for y in (9+0,10,11): a[y,12:20]=[C['k']]*8
        a[11,13:15]=C['p']; a[11,17:19]=C['p']
    if kind=='blink' and view==1: a[9:12,18:21]=C['k']; a[11,19:21]=C['p']
    dy,dx={'nod':(1,0),'left':(0,-1),'right':(0,1)}.get(kind,(0,0))
    if dy or dx: h=np.zeros_like(a); h[:14]=a[:14]; body=a.copy(); body[:14]=0; h=move(h,dy,dx); a=np.where(h>0,h,body)
    if view==1:
        f=(3,1,-1,-3,-1,1)[step] if step is not None else 0; fl=(0,0,0,0,1,1)[step] if step is not None else 0; b=-f; bl=(0,1,1,0,0,0)[step] if step is not None else 0
        if step is not None: leg(o,16+b,bl,0,1,0)
        leg(o,16+f+(0 if step is not None else 0),fl,0,1,0)
    else:
        l=(0,1,2,0,0,0)[step] if step is not None else 0; r=(0,0,0,0,1,2)[step] if step is not None else 0
        leg(o,12,l,view==2,0,0); m=np.zeros_like(o); leg(m,12,r,view==2,0,0); m=m[:,::-1]; o=np.where(m>0,m,o)
    a=np.where(a>0,a,o)
    if step in (1,4): a=move(a,-1)
    return a
KINDS=['stand','blink','nod','left','right',1,2,3,4,5,0]                 # by threes: front, side, back
def sheet(): return [frame(k,v) for k in KINDS for v in range(3)]
UP=4                                                                     # her head sat that much lower on the old body
def unhooded(old,F):
    out=[]; green=lambda q: np.isin(q,GREEN)
    for i in range(old.shape[0]//32):
        q=old[32*i:32*i+32]; f=F[i if i<33 else i-33].copy(); f[:14]=0; dark=np.isin(q,[0,1,217,13,219,87,218]); keep=q>0; yy=np.mgrid[:32,:32][0]
        keep&=(yy<=12)|((yy<=17)&~dark&~np.isin(q,[11,59]))|green(q); h=np.where(keep,q,0); h=np.vstack([h[UP:],np.zeros((UP,32),h.dtype)]); out.append(np.where(h>0,h,f))
    return out
if __name__=='__main__':
    im=Image.open(S/'spr_559.png'); pal=im.getpalette(); F=sheet(); assert len(F)*32==im.height
    P=np.array(pal).reshape(-1,3).astype(int); GREEN=[i for i in range(224) if P[i][1]>P[i][0]+25 and P[i][1]>P[i][2]]+[85,86,55,91,92]
    u=Image.open(S/'spr_596.png'); G=unhooded(np.array(u),F); D=Path(sys.argv[1]) if len(sys.argv)>1 else S
    for n,q in (('559',F),('596',G)): m=Image.fromarray(np.vstack(q),'P'); m.putpalette(pal); m.save(D/f'spr_{n}.png')
