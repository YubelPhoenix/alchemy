s=open('/tmp/v/gba/gen.py').read(); cut=s.index("def ground(nm,img):"); exec(s[:cut])
G2='/tmp/v/r622/games/tbs/src/graphics/another_vale_film/'
def w(n,a): open(G2+n.replace('.bin','.gfx'),'wb').write(np.asarray(a).tobytes())
def pic4(nm,a,mask,n=15,hold=None):
    """4bpp tiles with a map of the ones that differ; index 0 is clear"""
    ix,pal=quant(a,n,mask); ix=ix+1; ix[~mask]=0; T=pack4(tiles8(ix)); u,inv=np.unique(T,axis=0,return_inverse=True); inv=inv.reshape(-1)
    z=np.where((u==0).all(1))[0]
    if len(z): # the clear tile first
        o=np.concatenate([z,[i for i in range(len(u)) if i!=z[0]]]); u=u[o]; inv=np.argsort(o)[inv]
    w(nm+'_til.bin',u); w(nm+'_map.bin',inv.reshape(a.shape[0]//8,a.shape[1]//8).astype('<u2')); w(nm+'_pal.bin',c15(np.vstack([[0]*3,pal]))); print(nm,len(u),'tiles')
def fit(a,h,w_): 
    o=np.zeros((h,w_,3)); o[:min(h,a.shape[0]),:min(w_,a.shape[1])]=a[:h,:w_]; return o
# shot 2
dk=np.array(Image.open(G+'battle_bg/dusk_clouds.png').convert('RGB').crop((0,0,256,112))).astype('float32'); a=cv2.resize(dk,(256,216),interpolation=cv2.INTER_LINEAR)*np.array([1.15,.5,.44]); pic4('c2sky',a,np.ones(a.shape[:2],bool))
p=np.zeros((168,184,3)); p[:,:180]=pk; mm=np.zeros((168,184),bool); mm[:,:180]=m; pic4('c2peak',p,mm)
z=np.zeros((96,256,3)); zm=np.zeros((96,256),bool); wv=np.arange(256)*2*np.pi/256; bt=(26+10*np.sin(wv*2)+5*np.sin(wv*8)).astype(int); cc=cv2.resize(c[:90].astype('float32'),(256,96),interpolation=cv2.INTER_LINEAR)
for j in range(96): on=j>bt; z[j][on]=np.stack([cc[j]*.62+30,cc[j]*.24+8,cc[j]*.25+12],-1)[on]; zm[j]=on
pic4('c2bank',z,zm)
v=veil[:224,:512]; v=cv2.resize(v.astype('float32'),(256,128),interpolation=cv2.INTER_AREA); v=v[:,40:168]; v=v*np.sin(np.linspace(0,np.pi,128))[:,None]**1.2; v=(v-v.min())/(v.max()-v.min())
B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.; th=np.tile(B4,(32,32)); vm=v*1.5>th*.75+.12
def cloud(nm,lo,hi): pic4(nm,np.array(lo)+(np.array(hi)-np.array(lo))*np.clip(v*1.2,0,1)[...,None],vm,7)
cloud('veil',(110,36,34),(226,96,66)); cloud('veilg',(176,174,182),(246,246,248))
# title: the logo on nothing; the door: one picture, burnt and unburnt
lg=np.array(Image.open(G+'title/golden_sun.png').convert('RGB')).astype(float); lm=lg.sum(-1)>24; ix,pal=quant(lg,120,lm); ix=ix+1; ix[~lm]=0; T=tiles8(ix); u,inv=np.unique(T,axis=0,return_inverse=True); inv=inv.reshape(-1); z0=np.where((u==0).all(1))[0][0]; o=np.concatenate([[z0],[i for i in range(len(u)) if i!=z0]]); u=u[o]; inv=np.argsort(o)[inv]; w('logo_til.bin',u); w('logo_map.bin',inv.astype('<u2')); w('logo_pal.bin',c15(np.vstack([[0]*3,pal]))); print('logo',len(u))
c5=plaza[62:222,205:445]; g5=ash(c5,1,.5)*.9+20; col=c5*np.array([.42,.5,.78]); bo=np.concatenate([g5,col],-1).reshape(-1,6).astype('float32'); cv2.setRNGSeed(5); _,_,ce=cv2.kmeans(bo[np.random.default_rng(1).permutation(len(bo))[:30000]],200,None,(3,20,.5),1,cv2.KMEANS_PP_CENTERS); ix=np.concatenate([((bo[i:i+8000,None]-ce[None])**2).sum(-1).argmin(1) for i in range(0,len(bo),8000)]).reshape(160,240)+1; w('door_til.bin',tiles8(ix)); w('door_palA.bin',c15(np.vstack([[0]*3,ce[:,:3]]))); w('door_palB.bin',c15(np.vstack([[0]*3,ce[:,3:]])))

def skyset(nm,img,fog):
    q=np.concatenate([img,img[:,::-1]],1)[:56,:]; q=cv2.resize(q.astype('float32'),(256,56),interpolation=cv2.INTER_LINEAR); k=np.clip((np.arange(56)-30)/25.,0,1)[:,None,None]; q=q*(1-k)+np.array(fog)*k; ix,pal=quant(q,14); pal=np.vstack([pal,np.array(fog)[None]]); px=q.reshape(-1,3); ix=((px[:,None]-pal[None])**2).sum(-1).argmin(1).reshape(56,256); w(nm+'_til.bin',pack4(tiles8(ix+1))); w(nm+'_pal.bin',c15(np.vstack([[0]*3,pal])))
sk=sky(64,cut=90); skyset('sky',sk,(90.5,41,41)); s1=sk@np.array([.3,.59,.11]); skyset('skyg',np.stack([s1*.75+52,s1*.75+50,s1*.75+58],-1),(131.6,123.4,131.6))
