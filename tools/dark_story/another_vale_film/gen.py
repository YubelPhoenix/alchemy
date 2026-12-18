import sys,math,os; sys.path.insert(0,'/tmp/v')
SRC=open('/tmp/v/film2.py').read(); a=SRC.index("sk=sky(64,cut=90); n=10*FPS"); exec(SRC[:a]); import cv2
out.clear(); D='/tmp/v/gba/d/'; os.makedirs(D,exist_ok=True)
def c15(c): c=np.clip(np.round(np.asarray(c,float)/255*31),0,31).astype(int); return (c[...,0]|c[...,1]<<5|c[...,2]<<10).astype('<u2')
def quant(a,n,mask=None):
    """nearest of n colours; returns index, palette"""
    px=np.clip(a,0,255).reshape(-1,3).astype('float32'); sel=px if mask is None else px[mask.reshape(-1)]
    u=np.unique(np.round(sel/8),axis=0); 
    if len(u)<=n: pal=u*8
    else: cv2.setRNGSeed(1); s=sel[np.random.default_rng(1).permutation(len(sel))[:30000]]; _,_,pal=cv2.kmeans(s,n,None,(3,25,.5),1,cv2.KMEANS_PP_CENTERS)
    ix=np.concatenate([((px[i:i+20000,None]-pal[None])**2).sum(-1).argmin(1) for i in range(0,len(px),20000)]); return ix.reshape(a.shape[:2]),pal
def tiles8(ix): h,w=ix.shape; return ix.reshape(h//8,8,w//8,8).swapaxes(1,2).reshape(-1,64).astype('u1')
def pack4(t): return (t[:,0::2]|t[:,1::2]<<4).astype('u1')
def w(n,a): open(D+n,'wb').write(np.asarray(a).tobytes())
def reduce_(T,pal,k):
    """keep k whole tiles of T, the ones that best stand for the rest"""
    u,inv=np.unique(T,axis=0,return_inverse=True); inv=inv.reshape(-1); n0=len(u)
    if n0<=k: return u,inv,n0,0
    f=pal[T].reshape(len(T),-1).astype('float32'); cv2.setRNGSeed(2); _,lab,cen=cv2.kmeans(f,k,None,(3,20,1),1,cv2.KMEANS_PP_CENTERS); lab=lab.reshape(-1)
    keep=np.zeros((k,64),'u1')
    for i in range(k):
        m=np.where(lab==i)[0]
        if len(m): keep[i]=T[m[((f[m]-cen[i])**2).sum(1).argmin()]]
    return keep,lab,n0,float(np.abs(pal[keep[lab]]-pal[T]).mean())
rep={}
def ground(nm,img):
    g=img[290:1314]; ix,pal=quant(g,120); T=tiles8(ix+1); pal1=np.vstack([[0,0,0],pal]); K,L_,n0,err=reduce_(T,pal1,255); K=np.vstack([np.ones((1,64),'u1'),K]); m=(L_+1).reshape(128,60); m=m[:,np.arange(128)%60].astype('u1'); w(nm+'_til.bin',K); w(nm+'_map.bin',m); w(nm+'_pal.bin',c15(pal1)); rep[nm]=(n0,round(err,1))
ground('fire',bigs[0]); gry=deadc(dryC); ground('grey',gry)
def skyset(nm,img):
    q=np.concatenate([img,img[:,::-1]],1)[:56,:]; q=cv2.resize(q.astype('float32'),(256,56),interpolation=cv2.INTER_NEAREST); ix,pal=quant(q,15); T=tiles8(ix+1); w(nm+'_til.bin',pack4(T)); w(nm+'_pal.bin',c15(np.vstack([[0,0,0],pal])))
s0=sky(64,cut=90); skyset('sky',s0); s1=sky(64,cut=90)@np.array([.3,.59,.11]); skyset('skyg',np.stack([s1*.75+52,s1*.75+50,s1*.75+58],-1))
# houses: source already squashed to the height it is drawn at
def obj(im,W2,H2,pal=None,n=15):
    """im RGBA -> 4bpp tiles of W2xH2 picture, anchored bottom centre"""
    h=int(round(im.shape[0]*.8)); s=cv2.resize(im,(im.shape[1],h),interpolation=cv2.INTER_NEAREST); c=np.zeros((H2,W2,4),'u1'); x=(W2-s.shape[1])//2
    sx0=max(0,-x); s=s[:,sx0:sx0+W2]; x=max(0,x); c[max(0,H2-h):,x:x+s.shape[1]]=s[-H2:]; m=c[...,3]>100
    if pal is None: _,pal=quant(c[...,:3].astype(float),n,m)
    px=c[...,:3].astype(float).reshape(-1,3); ix=((px[:,None]-pal[None])**2).sum(-1).argmin(1).reshape(H2,W2)+1; ix[~m]=0; return ix,pal
def parts(ix,cells):
    """1D OBJ tiles for each (x,y,w,h) cell in turn"""
    return np.concatenate([pack4(tiles8(ix[y:y+h,x:x+w_])) for x,y,w_,h in cells])
H_=[ST.USE['dry'][0],ST.USE['dry'][1],ST.USE['dry'][2],ST.USE['dry'][5]]; DIM=[(128,128),(128,128),(128,128),(64,128)]
CEL=[[(0,0,64,64),(64,0,64,64),(0,64,64,64),(64,64,64,64)]]*3+[[(0,0,64,64),(0,64,64,64)]]
for i,s in enumerate(H_):
    p=ST.prep(s,ash,deadc,i); ims=p['fire']; _,pal=quant(np.vstack([q[...,:3] for q in ims]).astype(float),15,np.vstack([q[...,3] for q in ims])>100)
    w(f'h{i}_fire.bin',np.concatenate([parts(obj(q,*DIM[i],pal)[0],CEL[i]) for q in ims])); w(f'h{i}_pal.bin',c15(np.vstack([[0]*3,pal])))
    ix,pal=obj(p['grey'],*DIM[i]); w(f'h{i}_grey.bin',parts(ix,CEL[i])); w(f'h{i}_gpal.bin',c15(np.vstack([[0]*3,pal])))
def tree(nm,key):
    a_=[ST.prep(s,ash,deadc,50,False)[key] for s in ST.TS[:2]]; a_=[cv2.resize(q,(int(q.shape[1]*1.15),int(q.shape[0]*1.15)),interpolation=cv2.INTER_NEAREST) for q in a_]; _,pal=quant(np.vstack([cv2.resize(q,(32,90),interpolation=cv2.INTER_NEAREST) for q in a_])[...,:3].astype(float),15,np.vstack([cv2.resize(q,(32,90),interpolation=cv2.INTER_NEAREST) for q in a_])[...,3]>100)
    w(nm+'.bin',np.concatenate([parts(obj(q,32,64,pal)[0],[(0,0,32,64)]) for q in a_])); w(nm+'_pal.bin',c15(np.vstack([[0]*3,pal])))
tree('tree','dark'); tree('treeg','grey')
def small(ix,pal,f):
    """the same picture at 1/f size, in the same colours"""
    H2,W2=ix.shape; c=np.zeros((H2,W2,4),'float32'); m=ix>0; c[m]=np.dstack([pal[ix[m]-1][None],np.full((1,m.sum(),1),1.)])[0]; s=cv2.resize(c,(W2//f,H2//f),interpolation=cv2.INTER_AREA); al=s[...,3]; rgb=s[...,:3]/np.maximum(al,.01)[...,None]; i=((rgb.reshape(-1,1,3)-pal[None])**2).sum(-1).argmin(1).reshape(al.shape)+1; i[al<.45]=0; return i
sq=lambda i,n:np.pad(i,((0,0),((n-i.shape[1])//2,)*2)) if i.shape[1]<n else i
F64=[[] for _ in range(6)]; F32=[[] for _ in range(6)]; G64=[]; G32=[]
for i,s in enumerate(H_):
    p=ST.prep(s,ash,deadc,i); ims=p['fire']; _,pal=quant(np.vstack([q[...,:3] for q in ims]).astype(float),15,np.vstack([q[...,3] for q in ims])>100)
    for k,q in enumerate(ims): z_=obj(q,*DIM[i],pal)[0]; F64[k].append(pack4(tiles8(sq(small(z_,pal,2),64)))); F32[k].append(pack4(tiles8(sq(small(z_,pal,4),32))))
    z_,pal=obj(p['grey'],*DIM[i]); G64.append(pack4(tiles8(sq(small(z_,pal,2),64)))); G32.append(pack4(tiles8(sq(small(z_,pal,4),32))))
w('l64_fire.bin',np.concatenate([np.concatenate(q) for q in F64])); w('l32_fire.bin',np.concatenate([np.concatenate(q) for q in F32])); w('l64_grey.bin',np.concatenate(G64)); w('l32_grey.bin',np.concatenate(G32))
def tsmall(nm,key):
    a_=[cv2.resize(q,(int(q.shape[1]*1.15),int(q.shape[0]*1.15)),interpolation=cv2.INTER_NEAREST) for q in [ST.prep(s,ash,deadc,50,False)[key] for s in ST.TS[:2]]]; b_=np.vstack([cv2.resize(q,(32,90),interpolation=cv2.INTER_NEAREST) for q in a_]); _,pal=quant(b_[...,:3].astype(float),15,b_[...,3]>100); w(nm+'.bin',np.concatenate([pack4(tiles8(small(obj(q,32,64,pal)[0],pal,2))) for q in a_]))
tsmall('treel','dark'); tsmall('treegl','grey')
KIND=[0,1,2,0,1,3]; items=[(X,Y,KIND[i],1 if i==3 else 0) for X,Y,_,i in IT['dry'] if i is not None and i<6]+[(X,Y,4+j%2,(j//2)%2) for j,(X,Y) in enumerate(ST.TX['dry'])]
w('items.bin',np.array([(int(X),int(Y),k,f) for X,Y,k,f in items],'<i2'))
NA,NE=540,600
cam=[]; sp=[]
for f in range(NA):
    t=f/NA; sp.append(1+1.5*math.exp(-((t-.36)/.13)**2))      # faster over the empty middle
cs=np.cumsum(sp); cs=cs/cs[-1]
for f in range(NA):
    t=f/NA; an_=.13*math.sin(t*4.2); cam.append((int((212+22*math.sin(t*4.4))*256),int((1390-600*cs[f])*256),int(math.sin(an_)*16384),int(math.cos(an_)*16384),int((186-14*ease(max(0,(t-.6)/.4)))*256),0))
w('camA.bin',np.array(cam,'<i4')); cam=[]
for f in range(NE):
    t=f/NE; e=ease(t); an_=.09*math.sin(t*3); cam.append((196*256,int((760+330*e)*256),int(math.sin(an_)*16384),int(math.cos(an_)*16384),int((184+90*e)*256),0))
w('camE.bin',np.array(cam,'<i4')); w('nitems.bin',np.array([len(items)],'<i4'))
# ---- B: turning sky
i0=SRC.index('def fr(path'); i1=SRC.index('def alpha(s,k)'); exec(SRC[i0:i1])
b1=SRC.index("CH=300; HOR=165"); b2=SRC.index("r=random.Random(9); parts="); exec([l for l in SRC.split('\n') if l.startswith("tx=np.array(Image")][0]+'\n'+SRC[b1:b2])
yy,xx=np.mgrid[:160,:160]; R_=np.hypot(xx-79.5,yy-79.5)*2; A_=np.arctan2(yy-79.5,xx-79.5); v_=np.clip(R_*.55,0,99).astype(int); u_=((A_/(2*math.pi)+.5)*512+900/(R_+30)).astype(int)%512; c_=tx[v_,u_]*.75+.12; q0=np.exp(-(R_/17)**2); c_=c_*(1-q0)+.6*q0; c_=c_+.85*.6*np.exp(-(R_/30)**2)
lum=np.clip(np.round(c_*46),0,46).astype(int); pr=np.stack([np.arange(47)/46.]*3,-1)*255; T=tiles8(lum+1); K,L_,n0,err=reduce_(T,np.vstack([[0]*3,pr]),255); K=np.vstack([np.full((1,64),9,'u1'),K]); m=np.zeros((32,32),'u1'); m[6:26,6:26]=(L_+1).reshape(20,20); rep['swirl']=(n0,round(err,1)); w('sw_til.bin',K+200); w('sw_map.bin',m)
pal=lambda tn:c15(np.vstack([[0]*3]+[[c*235*tn[0]+14,c*235*tn[1]+6,c*235*tn[2]+10] for c in np.arange(47)/46.])); w('sw_palA.bin',pal((1,.33,.27))); w('sw_palB.bin',pal((.62,.6,.64)))
A6=tall6(0,.9,[.95]*7,905)[140:300]; B6=tall6(0,.9,[0]*7,905,(.62,.6,.64),(104,100,106),1)[140:300]
pr_=(HOR-9-7*np.sin(np.arange(W)/23)-5*np.sin(np.arange(W)/9)).astype(int)-140; solid=np.arange(160)[:,None]>=pr_[None]
o0=np.zeros((CH,W,3)); ha=ST.stand(o0.copy()+1,[q for q in IT['plaza'] if q[3] is not None],250,905,0,74,HOR,130,[.95]*7,0,(250,0,250)); hm=(np.abs(ha-1).sum(-1)>3)[140:300]; solid|=hm; l3,n3=ST.nd.label(hm)
both=np.concatenate([A6,B6],-1); ix=np.zeros((160,240),int); P1=[[0]*3]; P2=[[0]*3]
def grp(mask,n):
    s=both[mask].astype('float32'); cv2.setRNGSeed(3); _,_,ce=cv2.kmeans(s,n,None,(3,20,.5),1,cv2.KMEANS_PP_CENTERS); ix[mask]=((s[:,None]-ce[None])**2).sum(-1).argmin(1)+len(P1); P1.extend(ce[:,:3]); P2.extend(ce[:,3:])
sizes=sorted(range(1,n3+1),key=lambda i:-(l3==i).sum())[:3]; used=np.zeros_like(hm); GR_=[]
for i in sizes: m_=(l3==i); GR_.append(len(P1)); grp(m_,28); used|=m_
GR_.append(len(P1)); grp(solid&~used,90); rep['Bgroups']=GR_+[len(P1)]; w('fgB_til.bin',tiles8(ix)); w('fgB_palA.bin',c15(np.array(P1))); w('fgB_palB.bin',c15(np.array(P2)))
def spr4(frames,n=15):
    a_=np.vstack([np.array(q) for q in frames]); m_=a_[...,3]>100; _,pal=quant(a_[...,:3].astype(float),n,m_); i_=((a_[...,:3].astype(float).reshape(-1,1,3)-pal[None])**2).sum(-1).argmin(1).reshape(m_.shape)+1; i_[~m_]=0; fh=frames[0].height; return np.concatenate([pack4(tiles8(i_[k*fh:(k+1)*fh])) for k in range(len(frames))]),c15(np.vstack([[0]*3,pal]))
a_,b_=spr4([WO(i) for i in (13,8,3,16)]); w('wo_til.bin',a_); w('wo_pal.bin',b_)
a_,b_=spr4([JEN(4)]+[JEN(WALK[i]+1,True) for i in range(6)]+[JEN(1,True)]); w('jen_til.bin',a_); w('jen_pal.bin',b_)
# ---- C pond, D ash people
i0=SRC.index("ox7,oy7=74,640"); i1=SRC.index("n=9*FPS",i0); exec(SRC[i0:i1]); m7=.5+.4*np.exp(-((xx7-232)**2+((yy7-30)*1.25)**2)/(2*64**2))+.28*np.exp(-((xx7-99)**2+((yy7-104)*1.25)**2)/(2*30**2)); g7=c7*m7[...,None]+m7[...,None]*np.array([16,4,0]); ix,pal=quant(g7,160,~wet); ix=ix+1; ix[wet]=0; w('pond_til.bin',tiles8(ix)); w('pond_pal.bin',c15(np.vstack([[0]*3,pal])))
v=np.clip(np.arange(104)*.75+12,0,99).astype(int); cl=np.concatenate([tx[:,:128],tx[:,:128][:,::-1]],1)[v]; s_=np.stack([cl*185+34,cl*60+10,cl*52+14],-1); ix,pal=quant(s_,15); w('wat_til.bin',pack4(tiles8(ix+1))); w('wat_pal.bin',c15(np.vstack([[0]*3,pal])))
fr_=[Image.fromarray(np.array(WO(i))[::-1].copy()) for i in (13,3)]; a_,b_=spr4(fr_); w('ref_til.bin',a_); w('ref_pal.bin',b_)
i0=SRC.index("def ashen("); i1=SRC.index("n=11*FPS",i0); exec(SRC[i0:i1]); from cut import cut as CT; a_=glow(c6,[(250,40,70,.55),(130,96,60,.45),(40,20,60,.25)],.5); a_bg=np.clip(a_,0,255).astype('u1'); ix,pal=quant(a_,180); w('ash_til.bin',tiles8(ix+1)); w('ash_pal.bin',c15(np.vstack([[0]*3,pal])))
FO=[(79,3,158,50,98),(118,0,164,94,92),(109,3,128,50,120),(58,3,104,98,146),(59,3,44,66,262),(81,3,62,73,268)]; r=random.Random(21); allf=[]
for q0,d0,*_ in FO:
    s=np.array(ashen(q0,d0)); pts=[(x_,y_,s[y_,x_],int(y_*.9+r.random()*9),.5+r.random(),r.random()*6.28) for y_,x_ in zip(*np.where(s[...,3]>80))]
    for k in range(20):
        f=k*4; c=np.zeros((64,64,4),'u1')
        for x_,y_,co,d0_,sp,ph in pts:
            q=f-d0_; X,Y=(x_+32,y_+32) if q<0 else (int(x_+32-q*sp*.9+2*math.sin(q/6+ph)),int(y_+32-q*sp*.55+q*q*.006))
            if q<46 and 0<=X<64 and 0<=Y<64 and not (q>20 and random.Random(int(x_*99+y_)).random()<(q-20)/30): c[Y,X]=co
        allf.append(Image.fromarray(c))
a_,b_=spr4(allf); w('folk_til.bin',a_); w('folk_pal.bin',b_); T4=np.zeros((64,64,4),'u1'); tb=np.array(CT(Image.fromarray(plaza.astype('uint8')),(282,744,328,816),False))  # the fir she walks behind
for y_ in range(72):
    for x_ in range(46):
        Y_,X_=744+y_-oy6-64,282+x_-ox6-176
        if tb[y_,x_,3] and 0<=Y_<64 and 0<=X_<64: T4[Y_,X_,:3]=a_bg[744+y_-oy6,282+x_-ox6]; T4[Y_,X_,3]=255
q1,q2=spr4([Image.fromarray(T4)]); w('fir_til.bin',q1); w('fir_pal.bin',q2)
w('folk.bin',np.array([(x_,y_,wh) for _,_,x_,y_,wh in FO],'<i2'))
print(rep); print(sum(os.path.getsize(D+f) for f in os.listdir(D)),len(items))
