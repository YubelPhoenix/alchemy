"""Persephone's battle pictures, finished as the others' were (the author, 30 December 2026: "Her sprites need polish. the lack the quality of every one else", "espcically the eyes"): her face and eyes set again in every front pose,
light and ribs in the skin of her wings, a shine on her hair, and wings, hair and tail that move while she hangs there. She casts from behind with the arm her own sheet stretches out toward the party.
Works on persephone.png's own colour numbers; called by kaelen_persephone.py write."""
import numpy as np
S,D,L,W,R,B=138,10,38,138,41,40                                           # skin, its shade, lash, beside the iris (no white: it stood out as a dot, the author, 30 December 2026), the red of her eyes, and its darker foot
_=None
EYE=[(S,S,L,L,S,L),(S,S,W,R,S,R),(D,S,W,B,S,S)]                             # the near eye two by two, the far one a lash and a glint, as Golden Sun draws a face turned aside
FACES={0:(28,13,[(81,S,82,81,S,82,81),(81,S,L,L,S,L,81),(S,S,W,R,S,R,38),(D,S,W,B,S,S,38),(38,D,S,S,S,D,38)]),
 8:(36,15,EYE+[(38,D,S,S,S,D),(81,38,D,S,D,38)]),
 10:(28,14,EYE+[(38,D,S,S,S,D)]),
 6:(51,27,EYE+[(82,D,S,S,S,D),(81,38,D,S,D,38)]),
 16:(24,14,[(82,S,S,S,S,81),(D,L,L,S,L,81),(81,S,S,S,S,38),(38,D,S,S,D,38)])}
for k,up in ((2,1),(4,2),(18,1)): x,y,r=FACES[0]; FACES[k]=(x,y-up,r)
for k in (12,14): x,y,r=FACES[10]; FACES[k]=(x,y-(k==12),r)
def wings(f):
    """the skin of the wings: bright under the bone, duller toward the hanging edge, and a rib or two let into it"""
    from scipy.ndimage import label
    o=f.copy(); m=np.isin(f,(89,)); grown=m|np.isin(f,(9,)); n,k=label(grown,np.ones((3,3)))
    for i in range(1,k+1):
        w=n==i
        if w.sum()<14: continue
        ys,xs=np.nonzero(w); top={x:ys[xs==x].min() for x in set(xs)}; low={x:ys[xs==x].max() for x in set(xs)}; cx=xs.mean(); left=cx<32
        for y,x in zip(ys,xs):
            d,t=y-top[x],(y-top[x])/max(1,low[x]-top[x]); o[y,x]=132 if d==0 and low[x]-top[x]>=3 else 88 if t>.72 and low[x]-top[x]>=4 else 89
        x0,x1,y0=xs.min(),xs.max(),ys.min(); root=(x1,y0) if left else (x0,y0)
        for far in (.38,.72):                                               # ribs run from the root of the bone out to the hanging edge
            tx=x0+(x1-x0)*(1-far) if left else x0+(x1-x0)*far; c=[x for x in range(int(tx)-1,int(tx)+2) if x in low]
            if not c: continue
            ty=low[c[len(c)//2]]; N=int(max(abs(tx-root[0]),abs(ty-root[1])))+1
            for q in range(N+1):
                x,y=round(root[0]+(tx-root[0])*q/N),round(root[1]+(ty-root[1])*q/N)
                if 0<=x<64 and 0<=y<64 and w[y,x] and o[y,x]!=132: o[y,x]=82
    return o
def shine(f,k):
    """a light on the crown of her hair"""
    o=f.copy(); ys,xs=np.nonzero(f==82)
    if not len(ys): return o
    y=ys.min()+2; row=[x for x in range(64) if f[y,x]==82 and f[y-1,x]>0]
    if row: c=row[len(row)//2]; o[y,[x for x in (c-1,c,c+1) if f[y,x]==82]]=9
    return o
def beat(f,n,pivot,reach=12,foot=34):
    """the wings lift: every column beyond `reach` from her middle goes up, the tips most. n 0 to 2."""
    o=f.copy()
    if not n: return o
    for x in range(64):
        d=abs(x-pivot)-reach
        if d<=0: continue
        u=round(n*1.3*min(1.,d/14))
        if u<=0: continue
        c=f[:,x].copy(); ys=np.nonzero(c[:foot+4])[0]
        if not len(ys): continue
        o[:foot+4-u,x]=c[u:foot+4]
        if not c[foot+4]: o[foot+4-u:foot+4,x]=0
        else: o[foot+4-u:foot+4,x]=c[foot+3]
    return o
def tail(f,n,side):
    """the tail's end swings: the bright red leaf and what is next to it"""
    o=f.copy(); red=f==41; red[:28]=False; Y,X=np.mgrid[0:64,0:64]
    if red.sum()<5: return o
    from scipy.ndimage import label
    l,k=label(red,np.ones((3,3))); c=np.bincount(l.ravel()); c[0]=0; leaf=l==c.argmax(); ys,xs=np.nonzero(leaf); y0,x0=ys.min(),xs.mean(); q=(np.hypot(X-x0,Y-ys.mean())<4.6)&(f>0)&np.isin(f,(41,38,82,40))&((X<x0+4) if x0<32 else (X>x0-4))&(Y<=ys.max()+0)
    o[q]=0; yy,xx=np.nonzero(q)
    for y,x in zip(yy,xx):
        t=x+side*n
        if 0<=t<64 and o[y,t]==0: o[y,t]=f[y,x]
    return o
def ends(f,n,side):
    """the loose ends of her long hair, left and right, drift over"""
    o=f.copy(); Y,X=np.mgrid[0:64,0:64]; h=np.isin(f,(81,82,38))&(Y>=27)&(Y<=40)&(abs(X-31)>=14)&(abs(X-31)<=21); 
    ys,xs=np.nonzero(h); o[h]=0; move=[(y,x+side*round(n*(y-26)/13),f[y,x]) for y,x in zip(ys,xs)]
    for y,x,c in move:
        if 0<=x<64 and (o[y,x]==0): o[y,x]=c
    for y,x in zip(ys,xs):
        if o[y,x]==0 and sum(o[min(63,max(0,y+a)),min(63,max(0,x+b))]>0 for a,b in ((1,0),(-1,0),(0,1),(0,-1)))>=3: o[y,x]=38
    return o
def finish(a):
    a=a.copy(); rear=a[9].copy()
    for k in (11,13,15): a[k]=rear
    a[13]=np.roll(rear,-1,0); a[15]=np.roll(rear,-1,0)
    for k,(x,y,rows) in FACES.items():
        for j,r in enumerate(rows):
            for i,c in enumerate(r):
                if c is not None: a[k,y+j,x+i]=c
    a=np.stack([shine(wings(f),k) for k,f in enumerate(a)])
    for k,n in ((2,1),(4,2),(18,1)): a[k]=beat(tail(ends(a[k],n,-1),n,1),n,31)
    for k,n in ((3,1),(5,2),(19,1)): a[k]=beat(ends(a[k],n,1),n,33,12,28)
    for k,n in ((12,1),(14,2)): a[k]=beat(a[k],n,32,12,30)
    for k,n in ((13,1),(15,2)): a[k]=beat(a[k],n,30,16,30)
    return a
