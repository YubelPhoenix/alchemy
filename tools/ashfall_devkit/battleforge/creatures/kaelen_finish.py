"""Kaelen's battle pictures, finished (the author, 30 December 2026: "She lack human skin color and look robotic ... her hair isnt move with her idle. her back cast her arm up but her sword on the ground.
Her back cast only her upper body moves"). The sheet's skin and plum went grey in the battle colours: her faces are set again in skin with green eyes, her hair, sash and coat move as she breathes,
and as she casts the sword is up in her hand, from the front and from behind alike. Works on kaelen.png's own colour numbers; called by kaelen_persephone.py write."""
import numpy as np
SKIN,SHADE,LASH,WHITE,GREEN,LINE=138,10,217,138,85,218          # no white beside the iris: it stood out as a dot (the author, 30 December 2026)
HAIR=(11,60,102,211,10,180)
#   what each row of a face holds, from this square on; None leaves what is there
_=None
FACE=[(60,138,138,211,11,60,211),(60,138,LASH,LASH,138,LASH,211),(60,138,WHITE,GREEN,138,GREEN,218),(11,10,138,138,138,138,218),(60,211,10,138,10,11,211)]
FACES={0:(19,20,FACE),2:(19,19,FACE),4:(19,18,FACE),18:(19,19,FACE),10:(21,20,FACE),12:(21,20,FACE),14:(21,20,FACE),
 6:(45,21,[(11,138,LASH,LASH,138,LASH,211),(10,138,WHITE,GREEN,138,GREEN,218),(211,10,138,138,138,138,218),(10,10,138,138,10,211)]),
 8:(28,30,[(10,LASH,LASH,138,LASH,211),(138,WHITE,GREEN,138,GREEN,211),(138,138,138,138,10,211),(10,138,138,10,211)]),
 16:(22,22,[(10,138,LASH,LASH,138,LASH,219),(60,138,138,138,138,138,219),(10,138,138,138,138,138,219),(211,10,138,138,138,10,219),(11,_,10,138,138,10)])}
def line(o,p,q,width,ink,edge=None,only_empty=False):
    """a straight limb or blade: its ink from the light side to the dark, and a line round it"""
    Y,X=np.mgrid[0:64,0:64]; (x0,y0),(x1,y1)=p,q; dx,dy=x1-x0,y1-y0; n=np.hypot(dx,dy); t=((X-x0)*dx+(Y-y0)*dy)/n; s=((X-x0)*dy-(Y-y0)*dx)/n; s=s if dx<0 else -s
    on=(t>=-.3)&(t<=n+.3)&(abs(s)<=width/2)
    if edge is not None: r=(t>=-1.1)&(t<=n+1.1)&(abs(s)<=width/2+1)&~on&((o==0) if only_empty else True); o[r]=edge
    k=np.clip(((s+width/2)/width*len(ink)).astype(int),0,len(ink)-1); o[on]=np.array(ink)[k[on]]
def sword(o,hand,tip):
    (hx,hy),(tx,ty)=hand,tip; n=np.hypot(tx-hx,ty-hy); ux,uy=(tx-hx)/n,(ty-hy)/n; line(o,(hx+ux*3,hy+uy*3),tip,1.9,(138,14,87),219,True)
    line(o,(hx+ux*2.4-uy*2.6,hy+uy*2.4+ux*2.6),(hx+ux*2.4+uy*2.6,hy+uy*2.4-ux*2.6),1.1,(14,87),218,True); line(o,(hx-ux*2.5,hy-uy*2.5),(hx+ux,hy+uy),1.2,(87,219))
def hair(f): return np.isin(f,HAIR)
def flare(o,x0,side,y0,y1,most):
    """the coat's hem swings out: whole rows from x0 outward, each a little further than the one above, the cloth itself filling in behind"""
    for y in range(y0,y1+1):
        d=round(most*(y-y0+1)/(y1-y0+1)); r=o[y].copy()
        if d<=0: continue
        if side>0: o[y,x0+d:]=r[x0:64-d]; o[y,x0:x0+d]=r[x0]
        else: o[y,:x0-d+1]=r[d:x0+1]; o[y,x0-d+1:x0+1]=r[x0]
def sway(f,n,back,cast=False):
    """n: how far the breath has gone, 0 to 2. The ends of what hangs move the most; the roots stay."""
    o=f.copy(); Y,X=np.mgrid[0:64,0:64]; h=hair(f); on=f>0; dark=np.isin(f,(217,218,219)); beside=sum(np.roll(h,q,(0,1)) for q in ((0,1),(0,-1),(1,0),(-1,0)))>0
    if not back:
        x=24 if cast else 17; lock=(h|dark&beside)&(X<=(23 if cast else 17))&(Y>=(23 if cast else 19))&(Y<=32); parts=[(lock,lambda x_,y:(-round(n*(y-21)/8),0) if cast else (0,-round(n*(17-x_)/6.5)))]
        if not cast: parts.append((on&(X<=12)&(Y>=33)&(Y<=46),lambda x_,y:(0,-round(n*.8*(12-x_)/8))))
    else: parts=[((h|dark&beside)&(Y>=20)&(Y<=36)&(X>=29),lambda x_,y:(round(n*(y-19)/9),0))]
    for m,go in parts:
        ys,xs=np.nonzero(m); o[m]=0; new=[(y+go(x_,y)[1],x_+go(x_,y)[0],f[y,x_]) for y,x_ in zip(ys,xs)]
        for y,x_,c in new:
            if 0<=x_<64 and 0<=y<64: o[y,x_]=c
        for turn in range(3):                                           # what the lock has bared is her coat, or the root of the lock itself
            for y,x_ in zip(ys,xs):
                if o[y,x_]==0:
                    q=[(o[min(63,max(0,y+b)),min(63,max(0,x_+a))]) for a,b in ((1,0),(-1,0),(0,1),(0,-1))]
                    if sum(v>0 for v in q)>=3: o[y,x_]=218 if back else max(q)
        if back:                                                        # her shoulders, behind the lock
            for y in range(24,40):
                r=np.nonzero(o[y,30:44])[0]+30
                for u,v in zip(r,r[1:]):
                    if 1<v-u<=6: o[y,u+1:v]=218
    if back: flare(o,40,1,45,56,n*.8); flare(o,37,-1,48,56,n*.35) if cast else None
    else: flare(o,17,-1,48,58,n*.7)
    return o
def cast_front(f,up):
    o=f.copy(); Y,X=np.mgrid[0:64,0:64]; o[(X>=36)&(Y>=39)]=0; o[(X>=33)&(X<=36)&(Y>=39)&(Y<=48)&np.isin(o,(217,218,219,87))]=0; o[(X>=30)&(Y>=36)&(Y<=39)]=0; o[(X>=31)&(Y>=39)&(Y<=45)&np.isin(o,(217,218,219))]=0
    line(o,(30,31),(37,36),3.0,(87,219,218),217); line(o,(37,36),(43,30),2.8,(87,219,218),217); sword(o,(44,29),(61,9)); line(o,(43,30),(44.6,28.6),2.6,(219,218),217); return o
def cast_back(f):
    o=f.copy(); Y,X=np.mgrid[0:64,0:64]; o[(X<=26)&(Y>=39)]=0; o[(X<=30)&(Y>=36)&(Y<=47)]=0; o[(X<=31)&(Y>=41)&(Y<=46)&np.isin(o,(218,219,87))&(X<=30)]=0
    line(o,(32,33),(25,37),3.0,(87,219,218),217); line(o,(25,37),(19,31),2.8,(87,219,218),217); sword(o,(18,30),(2,10)); line(o,(19,31),(17.4,29.6),2.6,(219,218),217); return o
def finish(a):
    """a: the twenty pictures, 64 by 64, in palette numbers"""
    a=a.copy()
    for k,(x,y,rows) in FACES.items():
        for j,r in enumerate(rows):
            for i,c in enumerate(r):
                if c is not None: a[k,y+j,x+i]=c
    front=[a[k].copy() for k in (0,2,4,18)]; b=a[1].copy()
    for k,n,p in ((0,0,0),(2,1,1),(4,2,2),(18,1,3)): a[k]=sway(front[p],n,False)
    b2=a[3].copy(); a[3]=sway(b2,1,True); a[5]=sway(b2,2,True); a[19]=sway(b,1,True)
    f=cast_front(a[10],0); r=cast_back(a[11])
    for k,n in ((10,0),(12,1),(14,2)): a[k]=sway(f,n,False,True)
    for k,n in ((11,0),(13,2),(15,3)): a[k]=sway(r,n,True,True)
    return np.stack([alone(q) for q in a])
def alone(f):
    from scipy.ndimage import label
    n,k=label(f>0,np.ones((3,3))); c=np.bincount(n.ravel()); o=f.copy(); o[np.isin(n,[i for i in range(1,k+1) if c[i]<9])]=0; return o
