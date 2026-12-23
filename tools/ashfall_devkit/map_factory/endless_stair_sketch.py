"""Sketch of the Endless Stair (23 December), waiting for the author. Art: Lost Age map 087, drawn to a picture first."""
import numpy as np, colorsys, random
from PIL import Image, ImageDraw, ImageFont
S=np.asarray(Image.open('/tmp/play/tla/087.png').convert('RGB')).astype(np.uint8)
def T(x,z,h=1): return S[z*16:(z+h)*16,x*16:x*16+16].copy()
W,H=17,18
W,H=17,19
def room(seed,plants,plan):
    """plan: ledges (row, from, to) and stairs (column, ledge above)"""
    r=random.Random(seed); im=np.zeros((H*16,W*16,3),np.uint8); ledges,stairs=plan
    def put(x,z,t):
        if 0<=x<W and z<H: t=t[:(H-z)*16]; im[z*16:z*16+t.shape[0],x*16:x*16+16]=t
    top=[10,11,13,14]; cl=[8,9,15,16]
    for i,(z,a,b) in enumerate(ledges):
        up=ledges[i-1] if i else None; dn=ledges[i+1] if i+1<len(ledges) else None
        for x in range(a,b+1):
            if not(up and up[1]<=x<=up[2]): put(x,z-3,T(top[(x+i)%4],3,3))
        for x in range(a,b+1):
            put(x,z,T((10,11,13,14)[(x*3+i)%4],6)); put(x,z+1,T(10+(x+i)%5,7)); c=cl[(x*3+i)%4]; put(x,z+2,T(c,9,2))
            if dn and dn[1]<=x<=dn[2]:
                for k in range(dn[0]-z-4): put(x,z+4+k,T(c,10))
            else:
                deep=r.randint(0,1)+(x%5==i)
                for k in range(deep): put(x,z+4+k,T(c,10))
                put(x,z+4+deep,T(c,11,2))
        for x,c in ((a-1,3),(b+1,21)):
            q=np.zeros((32,16,3),np.uint8)+T(c,13,2); 
            old=im[z*16:z*16+32,x*16:x*16+16]; m=q.sum(2)>0; old[m]=q[m]
    for x,i in stairs:
        z=ledges[i][0]+2
        for k in range(ledges[i+1][0]-z):
            for q in range(16): im[z*16+k*16+q,x*16:x*16+32]=[(196,164,156),(168,136,136),(140,108,116),(84,60,80)][q%4]
            for e in (x*16-2,x*16+32): im[z*16+k*16:z*16+k*16+16,e:e+2]=(150,80,180)
    pl=[(6,10),(8,7),(9,7),(17,7),(18,9),(19,10),(6,17),(18,17),(8,20),(17,20),(11,21)]
    glow=np.zeros((H*16,W*16),bool); used=set()
    while len(used)<plants:
        z0,a,b=r.choice(ledges); x=r.randint(a,b); z=z0+r.randint(0,1)
        if (x,z) in used: continue
        used.add((x,z)); t=T(*r.choice(pl)); m=(t[:,:,1].astype(int)>t[:,:,0].astype(int)+8)&(t[:,:,2]>70)
        A=im[z*16:z*16+16,x*16:x*16+16]; A[m]=t[m]; glow[z*16:z*16+16,x*16:x*16+16]|=m
    return im,glow
def stone(im,amt):
    """the same rock before the crystal has reached it"""
    f=im.astype(float); l=(f*[.35,.45,.2]).sum(2,keepdims=True); tan=l*np.array([1.10,1.02,.78]); return np.clip(f*(1-amt)+tan*amt,0,255)
def light(im,glow,level,at,lamp):
    f=im.astype(float); yy,xx=np.mgrid[0:im.shape[0],0:im.shape[1]]; d=np.hypot(xx-at[0],(yy-at[1])*1.15)
    L=np.full(d.shape,level); 
    for rad,v in ((56,.10),(49,.18),(42,.28),(34,.40),(26,.52)): L=np.where(d<rad,np.maximum(L,level+v*lamp),L)
    tint=np.array([.86,.88,1.08]); out=f*L[...,None]*np.where((L>level)[...,None],np.array([1.08,1,.86]),tint)
    out[glow]=np.maximum(out[glow],f[glow]*max(level,.78)); return np.clip(out,0,255).astype(np.uint8)
sp=Image.open('games/tbs/src/graphics/sprite/spr_000.png')
def isaac(im,x,y,f=1):
    c=sp.crop((0,f*32,32,f*32+32)); m=np.asarray(c)>0; a=np.asarray(c.convert('RGB')); im[y-28:y+4,x-16:x+16][m]=a[m]
def go():
    F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
    A=([(3,1,12),(8,5,15),(13,1,9)],[(10,0),(6,1)]); B=([(3,5,15),(8,1,11),(13,7,15)],[(6,0),(8,1)]); D=([(3,1,8),(8,3,13),(13,9,15)],[(5,0),(10,1)])
    P=[("First flight: the ruins' own stone, still lit from above",3,0,1.0,.80,0,(56,76),A),('Second flight: the violet begins',5,8,.5,.46,.62,(150,156),B),('Third flight: your lamp, and the crystal',11,17,0,.20,1,(170,236),D)]
    o=Image.new('RGB',(3*(W*32)+40,H*32+34),(24,22,34)); d=ImageDraw.Draw(o)
    for i,(nm,seed,pl,st,lv,lamp,at,plan) in enumerate(P):
        im,g=room(seed,pl,plan); f=stone(im,st); f[g]=im[g] if st<1 else f[g]
        if st==.5:  # the change runs down the room
            k=np.linspace(1,.0,f.shape[0])[:,None,None]; f=stone(im,1)*k+im*(1-k); f[g]=im[g]
        a=light(f,g,lv,at,lamp); isaac(a,*at,0 if i!=1 else 1)
        o.paste(Image.fromarray(a).resize((W*32,H*32),0),(i*(W*32+20),30)); d.text((i*(W*32+20)+6,5),nm,fill=(235,230,245),font=F)
    o.save('/tmp/play/stair.png'); print(o.size)
go()
