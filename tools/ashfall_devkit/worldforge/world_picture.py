import os; src=open('/tmp/play/world3d.py').read(); cutA=src.split('# --- the picture')[0]; exec(cutA.replace('W,H=1700,2050','W,H=1800,2200'))
fn=src[src.index('def plane('):src.index("C=W/2; S=1540")]; exec(fn)
def norm(v): v=np.array(v,float); return v/np.linalg.norm(v)
Y,X=np.indices((H,W)).astype(np.float32); im=np.zeros((H,W,3),np.float32); im[:]=(9,8,24)
neb=gaussian_filter(rng.standard_normal((H//8,W//8)),14); neb=cv2.resize(neb.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); neb/=neb.std(); im+=np.clip(neb+.3,0,3)[...,None]*np.array([7,4,17])
for _ in range(1500):
    y,x=rng.integers(1,H-1),rng.integers(1,W-1); v=rng.integers(70,240); im[y,x]=v
    if rng.random()<.08: im[y-1:y+2,x-1:x+2]+=v*.35
# the sun
PX,PY,R=900,1490,520; a_=norm((.42,-.66,.62)); s=-a_; m=norm((.05,-.50,.865)); SX,SY,SR=255,2010,215
def tex(sh,sc,seed): r=np.random.default_rng(seed); o=np.zeros(sh,np.float32); amp=1
def noise3(P,f,seed,oct=5):
    r=np.random.default_rng(seed); o=0; A=1
    for k in range(oct):
        G=r.standard_normal((24,24,24)).astype(np.float32); Q=(P*f+100.37+7.3*k)%24; i=np.floor(Q).astype(int); t=Q-i; t=t*t*(3-2*t); c=0
        for dx in (0,1):
            for dy in (0,1):
                for dz in (0,1): c=c+G[(i[...,0]+dx)%24,(i[...,1]+dy)%24,(i[...,2]+dz)%24]*np.where(dx,t[...,0],1-t[...,0])*np.where(dy,t[...,1],1-t[...,1])*np.where(dz,t[...,2],1-t[...,2])
        o=o+A*c; A*=.55; f*=2.05
    return o
def ball(cx,cy,R):
    x0,x1,y0,y1=max(0,int(cx-R-2)),min(W,int(cx+R+3)),max(0,int(cy-R-2)),min(H,int(cy+R+3)); sl=np.s_[y0:y1,x0:x1]; x=(X[sl]-cx)/R; y=(Y[sl]-cy)/R; q=x*x+y*y; z=np.sqrt(np.clip(1-q,0,1)); return sl,np.stack([x,y,z],-1),np.clip((1-np.sqrt(q))*R+.5,0,1)
r=np.hypot(X-SX,Y-SY); 
for k,c,p in ((520,(120,62,14),1.0),(300,(150,96,30),1.0),(1100,(48,22,20),1.0)): im+=np.exp(-(np.clip(r-SR,0,None)/k)**p)[...,None]*np.array(c)
th=np.arctan2(Y-SY,X-SX); ray=gaussian_filter1d(np.random.default_rng(9).standard_normal(720),2.2,mode='wrap'); ray/=ray.std(); ra=ray[((th+np.pi)/(2*np.pi)*719).astype(int)]; im+=(np.clip(ra,0,3)*np.exp(-np.clip(r-SR,0,None)/260)*(r>SR))[...,None]*np.array([44,28,8])
sl,P,al=ball(SX,SY,SR); n=noise3(P,7,1); base=np.array([255,226,120])*(1+.07*n[...,None]); lim=(.80+.32*P[...,2])[...,None]; c=base*lim+np.array([60,40,20])*(P[...,2:3]); c[...,1]*=(.80+.20*P[...,2]); c[...,2]*=(.55+.6*P[...,2]); im[sl]=im[sl]*(1-al[...,None])+np.clip(c,0,300)*al[...,None]
# the moon: it hangs on the side away from the sun, so its lit face looks at Nereth
MX,MY,MR=1585,1010,92; r=np.hypot(X-MX,Y-MY); im+=np.exp(-(r/230)**2)[...,None]*np.array([52,44,80]); sl,P,al=ball(MX,MY,MR); n=noise3(P,3,5); h=np.ones(P.shape[:2],np.float32); g=np.random.default_rng(12)
for _ in range(60):
    d=norm(g.standard_normal(3)*(1,1,.8)+(0,0,.5)); w=.05+.20*g.random()**2.6; e=np.arccos(np.clip(P@d.astype(np.float32),-1,1))/w; h-=.13*np.clip(1-e,0,1)**.5*(e<1); h+=.05*np.exp(-((e-1.08)/.12)**2)
l=np.clip(P@norm((-.45,.35,.82)).astype(np.float32),0,1)**.7; h-=.20*np.clip(noise3(P,1.5,17,3)-.05,0,.9); c=np.array([244,238,252])*(h*(1+.04*n)*(.16+.9*l))[...,None]; im[sl]=im[sl]*(1-al[...,None])+np.clip(c,0,255)*al[...,None]
# the planet
sl,P,al=ball(PX,PY,R); east=norm(np.cross((0,-1,0),m)); east=east if east[0]>0 else -east; north=np.cross(m,east); north=north if north[1]<0 else -north
dm=np.arccos(np.clip(P@m.astype(np.float32),-1,1)); e1=P@east.astype(np.float32); n1=P@north.astype(np.float32); k=dm/np.maximum(np.hypot(e1,n1),1e-6); u=e1*k; v=-n1*k; SP=np.radians(45); hb,wb=b.shape[:2]
mpx=(1152+u/SP*1152).astype(np.float32); mpy=(830+v/SP*880).astype(np.float32); T=cv2.remap(cv2.GaussianBlur(b,(0,0),1.0),mpx,mpy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(20,16,46)).astype(np.float32); keep=cv2.remap(nb.astype(np.float32),mpx,mpy,cv2.INTER_LINEAR,borderValue=0); q=np.maximum(np.abs(mpx-1152)/1152,np.abs(mpy-830)/830); wild=noise3(P,4,21); keep*=np.clip((1.0+.045*wild-q)/.05,0,1)
sea=np.array([20,16,46])*(1+.10*noise3(P,9,3)[...,None]); far=noise3(P,3.1,63); out=np.clip((q-1.08+.10*wild)/.45,0,1)**.6; isl=np.clip((far-.62)*9,0,1)*out; shoal=np.clip((far-.44)*5,0,1)*out; sea=sea*(1-shoal[...,None])+np.array([44,34,98])*shoal[...,None]; sea=sea*(1-isl[...,None])+np.array([74,78,112])*(1+.25*noise3(P,14,64))[...,None]*isl[...,None]; T=sea*(1-keep[...,None])+T*keep[...,None]
sun=P@s.astype(np.float32); lit=np.clip((sun+.03)/.20,0,1); land=np.clip((noise3(P,2.4,31)+.15)*2.2,0,1)[...,None]; day=np.array([38,112,176])*(1-land)+np.array([214,166,84])*(1+.16*noise3(P,8,8)[...,None])*land; cl=np.clip((noise3(P*np.array([1,2.4,1]),2.6,41)-.15)*1.1,0,.92)[...,None]; day=day*(1-cl)+np.array([255,248,236])*cl; day=day*(.35+.95*np.clip(sun,0,1)**.6)[...,None]
dusk=np.exp(-((sun+.01)/.075)**2)[...,None]*np.array([190,84,70])*.62
moonl=np.clip(P@norm((.72,-.45,.55)).astype(np.float32),0,1); night=T*(.62+.62*moonl)[...,None]; night+=(np.clip(moonl,0,1)**26)[...,None]*np.array([120,108,170])*.55*(T.sum(-1,keepdims=True)<130)
c=night*(1-lit[...,None])+day*lit[...,None]+dusk; edge=(1-P[...,2])**3.2; c=c*(1-.55*edge[...,None])+edge[...,None]*(np.array([96,72,190])*(1-lit[...,None])*.8+np.array([255,214,160])*lit[...,None])
im[sl]=im[sl]*(1-al[...,None])+np.clip(c,0,255)*al[...,None]; r=np.hypot(X-PX,Y-PY); th=((X-PX)*s[0]+(Y-PY)*s[1])/np.maximum(r,1)/np.hypot(s[0],s[1]); air=np.exp(-np.clip(r-R,0,None)/17)*(r>R-.5); im+=air[...,None]*(np.array([84,60,170])*np.clip(.75-.4*th,0,1)[...,None]+np.array([255,196,120])*np.clip(th,0,1)[...,None]**1.5*1.1)
# Weyard, as it was drawn before: rock, crystal, falls; as a layer of its own
import types
def weyard(S,top,cx,falls=True):
    im=np.zeros((H,W,3),np.float32); A=np.zeros((H,W),np.float32); MW,tw,mw=plane(a,body,cx,top,S,.50,.80); f=S/1540
    strata=streak(60*f,2.2,5)*.5+streak(4,4,6)*.7; rocks=streak(7,13,8); d,on=wall(mw,int(430*f*1.5),None); d=d/f/1.0; T_=205+16*gaussian_filter1d(rng.standard_normal(W),5)/.3*.5; slab=on&(d<T_)
    c=np.array([126,92,64])*(1+.16*strata[...,None]+.2*rocks[...,None])*(1.05-.0028*np.minimum(d,220))[...,None]; im[slab]=np.clip(c,8,255)[slab]; A[slab]=1
    base=np.where(slab.any(0),H-1-slab[::-1].argmax(0),0); I=Image.fromarray(np.dstack([np.clip(im,0,255),A*255]).astype(np.uint8),'RGBA'); dr=ImageDraw.Draw(I)
    for x in sorted(range(0,W,6),key=lambda _:rng.random()):
        if not base[x]: continue
        h=int((rng.gamma(3,9)+12)*f*1.15); q=int(4+h*.16); y=base[x]-8; l=rng.random(); lean=int(rng.integers(-4,5)); k=np.array([112,72,186])*(.7+.6*l)
        dr.polygon([(x-q,y),(x,y),(x+lean,y+h)],fill=(*[int(v) for v in np.minimum(k*1.45,255)],255)); dr.polygon([(x,y),(x+q,y),(x+lean,y+h)],fill=(*[int(v) for v in k*.75],255))
    L=np.array(I).astype(np.float32); im=L[...,:3]; A=L[...,3]/255
    if falls:
        fall=streak(1.4,70,21)+.7*streak(4,90,22); al=on*np.clip(.62+.30*fall,0,1)*np.clip(1.08-d/560,0,1)**.9; fc=np.clip(np.array([120,182,240])+np.clip(fall,-1,2)[...,None]*np.array([48,34,12]),0,255); A2=al+A*(1-al); im=(fc*al[...,None]+im*(A*(1-al))[...,None])/np.maximum(A2,1e-4)[...,None]; A=A2
    A2=mw+A*(1-mw); im=(tw*1.04*mw[...,None]+im*(A*(1-mw))[...,None])/np.maximum(A2,1e-4)[...,None]; rim=np.clip(1-np.abs(mw-.5)*2,0,1)[...,None]; im=im*(1-rim*.8)+rim*.8*np.array([236,247,255]); return im,A2,MW
def orbit(dr,front):
    n=170
    for i in range(0,n,2):
        t0,t1=2*np.pi*i/n,2*np.pi*(i+1)/n
        if (np.sin((t0+t1)/2)>0)!=front: continue
        dr.line((OX+OA*np.cos(t0),OY+OB*np.sin(t0),OX+OA*np.cos(t1),OY+OB*np.sin(t1)),fill=(176,166,255,170),width=5)
OX,OY,OA,OB=900,640,800,150
I=Image.fromarray(np.clip(im,0,255).astype(np.uint8)).convert('RGBA'); lay=Image.new('RGBA',I.size); orbit(ImageDraw.Draw(lay),False); I=Image.alpha_composite(I,lay); im=np.array(I)[...,:3].astype(np.float32)
wi,wa,MW=weyard(1120,190,900); im=im*(1-wa[...,None])+wi*wa[...,None]
# where the water lands
hit=np.exp(-(((X-900)/330)**2+((Y-1010)/46)**2))[...,None]*(np.hypot(X-PX,Y-PY)<R+30)[...,None]; im+=cv2.GaussianBlur((hit*(1+.35*streak(9,5,77)[...,None])).astype(np.float32),(0,0),5).reshape(H,W,1)*np.array([74,104,140])
# steam from the sunlit edge
g=np.random.default_rng(5); st=np.zeros((H,W),np.float32); pa=np.array([[405,1690],[262,1510],[190,1330],[185,1150],[205,980],[250,830]],float); from scipy.interpolate import splprep,splev; tck,_=splprep(pa.T,s=0); us=np.linspace(0,1,1300); cx,cy=splev(us,tck)
for x,y,t in zip(cx,cy,us):
    w=16+62*t**.8; xx_,yy_=x+g.normal(0,w*.6),y+g.normal(0,w*.6); q=w*g.uniform(.16,.55); x0,x1,y0,y1=[int(z) for z in (max(0,xx_-3*q),min(W,xx_+3*q),max(0,yy_-3*q),min(H,yy_+3*q))]; st[y0:y1,x0:x1]+=.05*np.exp(-((X[y0:y1,x0:x1]-xx_)**2+(Y[y0:y1,x0:x1]-yy_)**2)/q**2)
wfree=1-wa; G=np.dstack([X/300,Y/300,X*0+.5]); nn=noise3(G,2.2,91,6); st=np.clip(np.clip(st*1.5-.18,0,9)*np.clip(1+.9*nn,0,3),0,1)**.8*.86; sh=1+.16*np.clip(noise3(G+np.float32([.02,.03,0]),2.2,91,6)*-1,-1,1);
for u,v_,q in [(80,800,70),(190,770,80),(320,790,85),(430,830,60),(130,860,60),(260,860,80),(380,740,50)]: st=np.maximum(st,.78*np.exp(-(((X-u)/q/1.5)**2+((Y-v_)/q)**2))*np.clip(1+.9*nn,0,2.2)**.7*wfree)
st=np.clip(st,0,.9); STEAM=(st,sh); im=im*(1-st[...,None])+np.clip(np.array([236,230,248])*sh[...,None],0,255)*st[...,None]
# Weyard again, small, out in the light with its face to the sun
wi2,wa2,_=weyard(1120,500,900,False); L=np.dstack([wi2,wa2*255]).astype(np.float32); M=cv2.getRotationMatrix2D((900,860),200,.27); M[:,2]+=np.array([150,800])-np.array([900,860]); M[:,2]+=(48,-52); L[...,:3]*=L[...,3:]/255; L=cv2.warpAffine(L,M,(W,H),flags=cv2.INTER_AREA); w2=L[...,3:]/255; im=im*(1-w2)+np.clip(L[...,:3]*np.array([1.18,1.1,.95]),0,255)
st2=np.clip(STEAM[0]*np.clip((Y-770)/90,0,1),0,.85)[...,None]*w2; im=im*(1-st2)+np.clip(np.array([236,230,248])*STEAM[1][...,None],0,255)*st2
I=Image.fromarray(np.clip(im,0,255).astype(np.uint8)).convert('RGBA'); lay=Image.new('RGBA',I.size); dr=ImageDraw.Draw(lay); orbit(dr,True); lay=np.array(lay); lay[...,3]=(lay[...,3]*(1-wa*.999)).astype(np.uint8); I=Image.alpha_composite(I,Image.fromarray(lay)); I.convert('RGB').save('/tmp/globe_base.png')
np.save('/tmp/globe_m.npy',np.array([m,east,north])); import pickle; pickle.dump(dict(BOX={**N.BOX,'Varethia':(83,104,138,163)},SP=SP,PX=PX,PY=PY,R=R),open('/tmp/globe.pkl','wb'))
