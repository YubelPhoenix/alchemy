"""Draw the Hollow Lands' rivers, roads, pools and woods over the map as it stood before them (commit c5c08faa); nereth_ways.install writes the result.
Usage: nereth_ways_draw.py [how far the lines wander, 20]. FAST=1 keeps the ground solved last time."""
import os
import sys; from pathlib import Path; HERE=Path(__file__).resolve().parent; OUT='/tmp/nereth_ways/'; os.makedirs(OUT,exist_ok=True); sys.path[:0]=[str(HERE),str(HERE.parent/'runner')]
import numpy as np, json, time, nereth_ways as Y, nereth_lands as N, beaches as B, nereth_tiles as T
from native import classify
import nereth_compose as NC, nereth_light as NL
from PIL import Image,ImageDraw
w=np.load(os.environ['BASE']) if 'BASE' in os.environ else B.load(); t=B.ExtendedTerrain(B.ROOT,block_rows=656); B.TERRAIN=t; n=os.environ.get('LAND','Hollow Lands'); x0,z0,x1,z1=N.BOX[n]; N.design(n,w); t0=time.time()
cls=classify(t,w[0],w[1])[z0:z1,x0:x1]; info=json.load(open(HERE/'nereth_tiles.json')); P=sorted(set(info['pits'].values()))

from scipy.ndimage import label,distance_transform_edt,binary_dilation
import geography as G
def round_pits(w,cls):
    """every square pit becomes an uneven round one in the same spot, clear of the shore, the hills and the places"""
    up=w[1,z0:z1,x0:x1]; old=np.isin(up,P); ids,k=label(binary_dilation(old,np.ones((3,3)))); h,wd=old.shape; Z,X=np.indices(old.shape); new=np.zeros_like(old)
    sea=np.isin(cls,(Y.OCEAN,Y.SHALLOWS)); far=distance_transform_edt(~sea); hill=distance_transform_edt(~((cls==Y.MOUNTAIN)&~old)); wob=G.noise(old.shape,2.2,404)
    pl=list(Y.WAYS[n]['places'].values()) if 'places' in Y.WAYS[n] else [tuple(int(v) for v in s_) for s_ in N.PLAN[n]['sites']]
    print('pit cells',old.sum(),'->',new.sum())
    from native import cell_collision
    ws,ct=np.unique(w[0,100:150,90:135][w[1,100:150,90:135]==B.EMPTY_UP],return_counts=True)
    g=next(int(v) for v in ws[ct.argsort()[::-1]] if np.isin(cell_collision(t,np.array([[v]]),np.array([[B.EMPTY_UP]])),(7,8,10,11)).all())
    w[:,z0:z1,x0:x1][0][old|new]=g; w[1,z0:z1,x0:x1][old]=B.EMPTY_UP; Q=np.pad(new,1)
    for z,x in np.argwhere(new):
        m=sum(int(Q[z+1+a,x+1+b])<<i for i,(a,b) in enumerate(((-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1)))); w[1,z0+z,x0+x]=info['pits'][str(m)]
    return [tuple(np.argwhere(old&(ids==i)).mean(0))+(int((old&(ids==i)).sum()),) for i in range(1,k+1) if (old&(ids==i)).any()]
Y.WAYS[n]['avoid']=np.isin(w[1,z0:z1,x0:x1],P); gone=round_pits(w,cls); cls=classify(t,w[0],w[1])[z0:z1,x0:x1]
stay=np.zeros(cls.shape,bool)                                                                   # water that is drawn whole already and stays as it is
import native as NV; anyw=np.isin(NV.cell_collision(t,w[0,z0:z1,x0:x1],w[1,z0:z1,x0:x1]),(1,2,3,4,6)).transpose(0,2,1,3).reshape((z1-z0)*8,(x1-x0)*8); ponds,_=label(anyw); anyw=(anyw&(ponds!=ponds[0,0])).reshape(z1-z0,8,x1-x0,8).any((1,3))
for a_,b_,c_,d_ in Y.WAYS[n].get('stay',()): stay[b_:d_,a_:c_]=(anyw&(distance_transform_edt(~np.isin(cls,(Y.OCEAN,)))>0))[b_:d_,a_:c_]
print('water kept',int(stay.sum()))
Y.WAYS[n]['lake']=stay.copy(); stay=binary_dilation(stay,np.ones((3,3)))
Y.WAYS[n]['words']=w; Y.WAYS[n]['pits']=P; c=cls.copy(); c[np.isin(c,(Y.RIVER,Y.LAKE,Y.BRIDGE,Y.PATH))]=Y.GRASS
import nereth_curves as C
from scipy.ndimage import binary_dilation, distance_transform_edt
import geography as G
pl,riv,rd,wet,road,pits,br=Y.plan(n,c); pits[:]=stay; print('bridges',br)
h,wd=c.shape; S=(h*2,wd*2); land=~np.isin(c,(Y.OCEAN,Y.SHALLOWS)); AMT=float(sys.argv[1]) if len(sys.argv)>1 else 11
pins=[(p[0]*2+1,p[1]*2+1,1) for p in pl.values()]+[(a,b,4) for a,b in br]+[(z*2+1,x*2+1,5) for z,x,_ in gone]; WAVE=9
def curve(lines,rad,seed,am,bridge_r):
    out=[]
    for k,(p,q) in enumerate(zip(lines,C.wander([[(y*8,x*8) for y,x in l] for l in lines],pins,am,WAVE,SEED,S))):
        still=[i for i,v in enumerate(p) if any(abs(v[0]-a)+abs(v[1]-b)<=2 and (v[0]==a or v[1]==b) for a,b in br)]
        d=C.smooth(q,still,2.4); m=len(d); f=G.noise((S[0],S[1]),5,seed)[np.clip((d[:,0]//8).astype(int),0,S[0]-1),np.clip((d[:,1]//8).astype(int),0,S[1]-1)]
        r=rad[0]+(rad[1]-rad[0])*np.clip(.5+f*1.1,0,1)
        for a,b in br: r=np.where(np.hypot(d[:,0]-a*8,d[:,1]-b*8)<22,bridge_r,r)
        out.append((d,r))
    return out
TARNS=[]; SEED=77
for z,x,size in gone:
    if n=='Hollow Lands' and (size>=9 or (z>50 and size>=6)): TARNS.append((z*16+8,x*16+8,15+2.1*size**.8))
print('tarns',[(int(a/16),int(b/16),int(k)) for a,b,k in TARNS])
def pool(y,x,R,sd):
    Yp,Xp=np.indices(S)*8.; ang=np.arctan2(Yp-y,Xp-x); g_=np.random.default_rng(sd); q=sum(a_/k_*np.cos(k_*ang+g_.random()*6.28) for k_,a_ in ((1,.12),(2,.4),(3,.3)))
    return R*(1+q)-np.hypot((Yp-y)*1.25,Xp-x)
def fields(AMT):
    """how far every point is inside a river and inside a road, for one way of bending them"""
    RV=curve(riv,(4.9,5.9),5,AMT,5); RO=curve(rd,(3.8,6),6,AMT,4.6)
    for d,r in RV: r[:60]=np.maximum(r[:60],np.linspace(7.5,5,60)[:len(r[:60])]); r[-70:]=np.maximum(r[-70:],np.linspace(5,8,70)[-len(r[-70:]):])
    sea2=np.repeat(np.repeat(~land,2,0),2,1); near_=distance_transform_edt(~sea2,return_indices=True)[1]
    for i_,(d,r_) in enumerate(RV):                                                               # on into open water, over the cliff if there is one
        e=d[-1]; v=e-d[-25]; v=v/np.hypot(*v); tail=e+v*np.arange(1,22)[:,None]; RV[i_]=(np.concatenate([d,tail]),np.concatenate([r_,np.full(21,7.)]))
    wr,wo=C.distance(S,RV),C.distance(S,RO); keepr=np.zeros(S,bool)
    for (a,b),v in br.items():
        if v=='down': keepr[a-3:a+4,b-1:b+2]=1
        else: keepr[a-1:a+2,b-3:b+4]=1
    for i_,(y,x,R) in enumerate(TARNS): wr=np.maximum(wr,pool(y,x,R,70+i_))
    for i_,(d,_) in enumerate(RV): wr=np.maximum(wr,pool(d[4,0],d[4,1],13.5,90+i_))
    wo=np.where((wr>-9)&~keepr,-7,wo);
    return wr,wo,RV,RO
wr,wo,RV,RO=fields(AMT)
from scipy.ndimage import label
t1=time.time()
def whole(L_,nm):
    m=C.STEP[L_]>0
    for a,b in br:
        if nm=='road': m[a-3:a+4,b]=1
        else: m[a,b-3:b+4]=1
    return label(m,np.ones((3,3)))[1]
def search(want,n,rad,nm,rt):
    top=None
    for sd in (range(1,20) if nm=='river' else range(1,20)):
        V=C.vocabulary(n,rad,seed=sd,also=[want],pools=12 if nm=='river' else 0)
        for i in range(3):
            L,bad=C.fit(want,V,seed=i); k=(bad+9*abs(whole(L,nm)-rt)+20*max(0,len(V)-n),float(((C.STEP[L]-np.clip(want,-7,7))[abs(want)<6]**2).mean()))
            if top is None or k<top[0]: top=(k,V,L)
        print(nm,sd,top[0],round(time.time()-t1),flush=True)
        if top[0][0]==0: break
    return top[1:]
if n=='Hollow Lands':
    VR,LR=search(wr,45,(5,5.8),'river',len(riv)+len(TARNS))
    VO,LO=search(wo,32,(3.8,6),'road',label(road,np.ones((3,3)))[1])
else:                                                                                         # only pieces the game already holds: there is no room for more
    J_=json.load(open(HERE/'nereth_ways.json')); VR,VO=J_['river'],J_['road']; top=None; rt=label(road,np.ones((3,3)))[1]
    for SEED in range(77,137):
        amt=AMT*(1-.012*(SEED-77)); wr,wo,rv_,ro_=fields(amt); a_,b1=C.fit(wr,VR,seed=SEED); b_,b2=C.fit(wo,VO,seed=SEED); k=b1+b2+9*abs(whole(a_,'river')-len(riv))+9*abs(whole(b_,'road')-rt)
        if top is None or k<top[0]: top=(k,SEED,a_,b_,rv_,ro_)
        if k==0: break
    print('pieces that do not fit',top[0],'bend',top[1]); LR,LO,RV,RO=top[2:]
cr,co=C.code(LR),C.code(LO); q={}
from native import cell_collision
wet4=np.isin(cell_collision(t,w[0,z0:z1,x0:x1],w[1,z0:z1,x0:x1]),(1,2,3,4,6)).transpose(0,2,1,3).reshape(h*8,wd*8).reshape(h*2,4,wd*2,4).all((1,3))&np.repeat(np.repeat(~land,2,0),2,1)      # 8 px squares that are all sea
for nm,cc in (('road',co),('river',cr)):
    for r_,c_ in np.argwhere(~np.isin(cc,C.BLANK)):
        cell=(r_//2,c_//2)
        if r_>=h*2 or c_>=wd*2 or wet4[r_,c_]: continue
        if any(cell==(a//2,b//2) for a,b in br): continue
        q.setdefault(cell,{})[r_%2,c_%2]=(nm,int(cc[r_,c_]))
need=np.zeros((h,wd),bool)
for k in q: need[k]=1
for a,b in br: need[a//2,b//2]=1
print('tiles used',len({v for x in q.values() for v in x.values()}),'on pits',int((need&pits).sum()),'in hills',int((need&(c==Y.MOUNTAIN)).sum()))
W2=np.zeros(S,bool); R2=np.zeros(S,bool)
for a,b in np.argwhere(need): (W2)[a*2:a*2+2,b*2:b*2+2]=1
import os
want=Y.fill(n,c,W2,R2,pl,pits); way=need; 
if Y.WAYS[n].get('wild'):
    import nereth_inland as I; w,want=I.ground(n,w,cls,need,stay,pl); np.save(OUT+'w_'+n.replace(' ','_')+'.npy',w); os.environ['FAST']='1'
if 'FAST' not in os.environ: st=B.Stacks(t,w); J=Y.joins(st)
w=np.load(OUT+'w_'+n.replace(' ','_')+'.npy') if 'FAST' in os.environ else Y.ground(n,w,st,J,cls,want,need,pits); print(round(time.time()-t0,1)); np.save(OUT+'w_'+n.replace(' ','_')+'.npy',w)
px=np.array(NC.render_words(t,w[0,z0:z1,x0:x1]&0xffffffff,w[1,z0:z1,x0:x1],scale=1))[...,:3]; pal=np.array(Image.open(NL.ROOT/NL.ART/'palette_a.png').getpalette(),np.uint8).reshape(-1,3)[:224]
met,ts=T.tables()
patch=px[40*16:60*16,38*16:40*16].reshape(-1,3); u_,n_=np.unique(patch,axis=0,return_counts=True); ix=[int(np.abs(pal.astype(int)-u_[i]).sum(1).argmin()) for i in n_.argsort()[::-1][:4]]; print('sea',ix); Y.COL['sea'],Y.COL['sea2']=ix[0],ix[1]
A={}
def draw(nm,cd):
    f=C.inside(cd); g=np.random.default_rng(cd*2+(nm=='road')); z=g.random((8,8)); z2=g.random((8,8)); im=np.zeros((8,8),int); K=Y.COL
    if nm=='river':
        bank=(f>-1.5)&(f<=.3); im[bank]=np.where(z<.3,K['stone2'],np.where(z<.8,K['stone'],K['stone3']))[bank]; im[bank&(f<-.6)&(z2<.5)]=0
        im[f>.3]=np.where(z<.3,K['water2'],K['water'])[f>.3]; im[(f>.3)&(f<1.3)]=K['water2']; im[(f>3)&(z2>.96)]=K['glint']
    else:
        on=f+2.6*(z-.5)>.2; im[on]=np.where(z2<.3,K['road2'],np.where(z2<.9,K['road'],K['road3']))[on]; im[on&(f<1)&(z2<.45)]=K['road2']; im[(f>.2)&(f<2.2)&(z<.07)]=0
    return im
for (a,b),tl in q.items():
    for (i,j),k in tl.items():
        if k not in A: A[k]=draw(*k)
        im=A[k]; y,x=a*16+i*8,b*16+j*8; px[y:y+8,x:x+8][im>0]=pal[im][im>0]
for (a,b),d in br.items():
    lo,up={'across':(0x497,0xeca),'down':(0x23d,0x491)}[d]; one=np.array(NC.render_words(t,np.array([[lo]]),np.array([[up]]),scale=1))[...,:3]; px[a//2*16:a//2*16+16,b//2*16:b//2*16+16]=one
light=NL.read()[3][NL.LANDS.index(n)]; lut={tuple(c):NL.rgb(v) for c,v in list(zip(pal.tolist(),light))[::-1]}; u,inv=np.unique(px.reshape(-1,3),axis=0,return_inverse=True); out=np.array([lut.get(tuple(c.tolist()),c) for c in u])[inv.ravel()].reshape(px.shape).astype(np.uint8); Image.fromarray(out).save(OUT+'wy3.png')

import pickle; pickle.dump(dict(VR=VR,VO=VO,A={k:draw(*k) for k in {v for x in q.values() for v in x.values()}},inside={k:C.inside(k[1]) for k in {v for x in q.values() for v in x.values()}},q=q,br=br,want=want,need=need,pl=pl,rd=RO,rv=RV),open(OUT+n.replace(' ','_')+'.pkl','wb'))
