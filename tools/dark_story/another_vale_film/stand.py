import sys; sys.path.insert(0,'/tmp/v')
import math,random,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
from cut import CUT,TREE,HB
d=[s for _,s in CUT['dry']]; pz=[s for _,s in CUT['plaza']]; fl=lambda s:s.transpose(0)
USE={'dry':[d[0],d[1],d[2],fl(d[0]),d[1],d[5],d[6]],'plaza':[fl(d[0]),d[5],pz[2],d[5],d[5],d[1],pz[6]]}
TS=[TREE['dry'][0][1],TREE['dry'][1][1],fl(TREE['dry'][0][1]),TREE['dry'][2][1],fl(TREE['dry'][1][1])]
TX={'dry':[(20,205),(62,212),(100,242),(20,300),(15,375),(20,508),(34,548),(312,398),(216,543),(265,770),(440,832),(425,868),(105,958),(265,942),(298,942),(20,872),(50,902),(20,942),(425,944),(465,985),(455,1028),(470,1062),(72,1098),(264,1145),(300,1312),(327,1318),(357,1312),(60,1300),(92,1312),(425,1342),(470,1250),(466,342),(470,390),(470,545),(152,915),(38,160),(168,168)],
 'plaza':[(15,402),(45,422),(82,395),(136,432),(245,386),(328,462),(425,412),(455,542),(440,332),(88,712),(217,606),(305,812),(146,832),(390,802),(428,782),(25,742),(25,832),(60,872),(105,884),(250,894),(325,884),(420,892),(110,62),(62,66),(40,142),(86,156),(168,188),(296,184),(405,212)]}
def clear(src,key,grass):
    """the map without its houses and lone trees, so nothing is painted flat under the standing ones"""
    o=src.copy(); g=np.tile(grass,(8,8,1))
    for (b,s) in CUT[key]+TREE[key]:
        m=nd.binary_dilation(np.array(s)[...,3]>0,iterations=3); x0,y0,x1,y1=b; h=min(y1,o.shape[0])-y0; w=min(x1,o.shape[1])-x0; o[y0:y0+h,x0:x0+w][m[:h,:w]]=g[y0%40:y0%40+h,x0%40:x0%40+w][m[:h,:w]]
    return o
UP=26
def prep(s,ash,dead,seed,house=True):
    a=np.array(s).astype(float); rgb=a[...,:3]; al=a[...,3]; h,w=al.shape; Y=(rgb[...,0]>170)&(rgb[...,1]>120)&(rgb[...,2]<110)&(al>0) if house else np.zeros((h,w),bool)
    pad=lambda q:np.concatenate([np.zeros((UP,)+q.shape[1:]),q],0)
    dk=ash(rgb,1,.62)*.8; gy=dead(rgb); lit=ash(rgb,1,.62)*np.array([1.5,1.0,.8])+np.array([26,6,0]); L_=rgb.mean(-1,keepdims=True)/150; nz=nd.gaussian_filter(np.random.default_rng(seed).random((h,w)),2.2); nz=np.clip((nz-nz.mean())/nz.std()*.5+.5,0,1)[...,None]; lit[Y]=((np.array([92,34,20])*(1-nz)+np.array([244,120,30])*nz)*L_**1.6)[Y]
    fr=[]; r=random.Random(seed); ys,xs=np.where(Y); pts=[]
    if len(xs):
        for x in range(int(xs.min())+5,int(xs.max())-4,8): 
            q=ys[xs==x]
            if len(q): pts.append((x+r.randrange(-2,3),int(q.min())+UP+5,r.randrange(15,27),r.random()*6))
        pts+=[(xs[i],ys[i]+UP,r.randrange(9,15),r.random()*6) for i in r.sample(range(len(xs)),min(len(xs),7))]; pts.sort(key=lambda p:p[1])
    for k in range(6 if house else 1):
        im=Image.fromarray(np.dstack([np.clip(pad(lit),0,255),pad(al)]).astype('uint8')); dr=ImageDraw.Draw(im)
        for x,y,q,ph in pts:
            q2=q*(.75+.35*math.sin(k*2*math.pi/6+ph)); lean=2*math.sin(k*2*math.pi/6+ph*1.7)
            dr.polygon([(x-6,y),(x-5,y-q2*.35),(x+lean,y-q2),(x+5,y-q2*.3),(x+6,y)],fill=(226,84,24,255)); dr.polygon([(x-3,y),(x-3,y-q2*.25),(x+lean*.7,y-q2*.65),(x+3,y-q2*.2),(x+3,y)],fill=(255,206,84,255))
        fr.append(np.array(im))
    mk=lambda q:np.dstack([np.clip(pad(q),0,255),pad(al)]).astype('uint8')
    return dict(fire=fr,dark=mk(dk),grey=mk(gy),w=w,h=h+UP)
def build(key,ash,dead):
    it=[]
    for i,((b,_),s) in enumerate(zip(CUT[key],USE[key])): it.append(((b[0]+b[2])/2,b[3]-6,prep(s,ash,dead,i,i!=6 or key!='dry'),i))
    tp=[prep(s,ash,dead,50+j,False) for j,s in enumerate(TS)]
    for j,(x,y) in enumerate(TX[key]): it.append((x,y,tp[j%len(tp)],None))
    return it
def stand(a,items,cx,cy,ang,hgt,hor,f,lv,cold,fog,f0=130,fz=(150,330),vs=.8,ts=1.15):
    """upright pictures on the perspective ground: far ones first, larger as they come near"""
    H,W=a.shape[:2]; c,s=math.cos(ang),math.sin(ang); L=[]
    for X,Y,p,i in items:
        dx,dy=X-cx,Y-cy; z=s*dx-c*dy
        if 42<z<900: L.append((z,c*dx+s*dy,p,i))
    for z,xs,p,i in sorted(L,key=lambda q:-q[0]):
        k=f0/z*(1 if i is not None else ts); w=max(1,int(round(p['w']*k))); h=max(1,int(round(p['h']*k*vs))); x=int(round(W/2+xs*f0/z-w/2)); y=int(round(hor+hgt*f0/z-h))
        if x>=W or x+w<=0 or y>=H or y+h<=0: continue
        l=0 if i is None else lv[i]
        X_=np.clip(((np.arange(max(0,x),min(W,x+w))-x)*p['w']/w).astype(int),0,p['w']-1); Y_=np.clip(((np.arange(max(0,y),min(H,y+h))-y)*p['h']/h).astype(int),0,p['h']-1); ix=np.ix_(Y_,X_)
        base=p['dark'][ix].astype(float); g=p['grey'][ix].astype(float); col=base[...,:3]*(1-cold)+g[...,:3]*cold; al=base[...,3]/255
        if l>0: 
            q=p['fire'][(f//4+i)%len(p['fire'])][ix].astype(float); col=col*(1-min(1,l))+q[...,:3]*min(1,l); al=np.maximum(al*1.,q[...,3]/255*(l>.35))
        t=min(1,max(0,(z-fz[0])/fz[1]))*(.6+.4*min(1,max(0,(z-330)/200)) if l>0 else 1); col=col*(1-t)+np.array(fog)*t; al=al*min(1,(z-42)/34)
        sl=(slice(max(0,y),min(H,y+h)),slice(max(0,x),min(W,x+w))); a[sl]=a[sl]*(1-al[...,None])+col*al[...,None]
    return a
