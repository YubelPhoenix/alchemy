import re,subprocess,os,sys
src=open('/tmp/v/sb.py').read().split('# 1 ')[0] if '# 1 ' in open('/tmp/v/sb.py').read() else open('/tmp/v/sb.py').read().split('# 2 descent')[0]
exec(src.replace('/tmp/v/r563','/tmp/v/r600/tree'))
FPS=30; ease=lambda t:t*t*(3-2*t); out=[]; refs={}
FT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
def emb(a,f,n,seed,vy,vx=.35,col=((255,176,64),(240,96,32),(150,140,145))):
    r=random.Random(seed)
    for _ in range(n):
        x0,y0,k,c,s=r.random()*W,r.random()*H,.6+r.random(),r.choice(col),r.choice((1,1,2))
        x=int(x0+f*vx*k+3*math.sin(f/17+x0))%(W-2); y=int(y0+f*vy*k)%H; a[y,x:x+s]=c
    return a
def put(a,name,key=None):
    a=np.clip(a,0,255).astype('uint8'); out.append((name,a))
    if key: refs[key]=a

# ---------- shot 1
for f in range(105):
    z=emb(np.zeros((H,W,3)),f,10,1,-.3,.3,((70,60,62),(96,60,40)))
    if 18<f<95: z=np.array(line(P(z),'I counted them. I kept counting.')).astype(float)
    put(z,'1  Black. Wind.')
# ---------- shot 2: 8 s
q=np.array(Image.open(G+'title/intro_peak.png').convert('RGB').resize((180,168),0)).astype(float); m=q.sum(-1)>30; g=q@np.array([.3,.6,.1]); pk=np.stack([g*.42+18,g*.2+8,g*.26+14],-1)
tall=sky(260,tint=(1.2,.5,.42),cut=110)
c=np.array(Image.open(G+'title/intro_clouds.png').convert('RGB').crop((0,150,240,264)).resize((W,90),0)).astype(float).mean(-1); fl=np.array([r[r>0].mean()*.9 if (r>0).any() else 120 for r in c]); c=np.where(c>0,c,fl[:,None]); c=np.concatenate([c,c[::-1]],0)
veil=np.array(Image.open(G+'battle_bg/dusk_clouds.png').convert('RGB').crop((0,0,256,112))).astype(float).mean(-1); veil=np.kron(veil,np.ones((2,2)))[:, :512]; veil=(veil-veil.min())/(veil.max()-veil.min())
prof=lambda sh:(26+10*np.sin((np.arange(W)+sh)/17)+5*np.sin((np.arange(W)+sh)/5)).astype(int)
def bank(o,y,sh):
    top=prof(sh); cc=np.roll(c[:90],-int(sh),1)
    for yy in range(max(0,int(y)),H):
        j=min(yy-int(y),89); on=j>top; o[yy][on]=np.stack([cc[j]*.62+30,cc[j]*.24+8,cc[j]*.25+12],-1)[on]
def sweep(o,y,sh,amt,col):
    """a cloud the camera falls through: half-transparent, thick in the middle, no hard edge"""
    ys=np.arange(H)-y; on=(ys>=0)&(ys<224)
    if not on.any(): return o
    al=np.zeros((H,W)); ii=ys[on].astype(int); al[on]=np.roll(veil,-int(sh),1)[ii][:, :W]*np.sin(np.pi*ii/224)[:,None]*amt; al=np.clip(np.round(al*16)/16,0,.9)[...,None]
    return o*(1-al)+np.array(col)*al
n=8*FPS
for f in range(n):
    t=f/n; e=ease(t); o=tall[int(95*e):int(95*e)+H].copy(); py=int(170-134*ease(min(1,max(0,(t-.15)/.8)))); yy,xx=np.where(m); ok=(yy+py<H); o[yy[ok]+py,xx[ok]+30]=pk[yy[ok],xx[ok]]
    bank(o,200-130*ease(min(1,max(0,(t-.2)/.8))),f*.35)
    for y0,v_,sh,am,cl in ((40,330,f*.6,1.15,(150,52,44)),(260,560,f*1.0+90,1.5,(206,84,60)),(620,760,f*1.3+200,1.6,(96,30,34))): o=sweep(o,y0-v_*t*1.25,sh,am,cl)
    o=glow(o,[(120,165,60,.5)],.9); o=emb(o,f,40,2,-1.1); k=min(1,f/24,(n-f)/18); put(o*k,'2  Down through burning cloud')
# ---------- shot 3: 10 s
sys.path.insert(0,'/tmp/v'); import stand as ST
def deadc(c_): g_=c_@np.array([2,4,1.])/7; return np.stack([g_*.5625+34,g_*.5625+26,g_*.5625+28],-1)*.92
GR=plaza[748:788,190:230].copy(); dryC=ST.clear(dry,'dry',GR); plazaC=ST.clear(plaza,'plaza',GR); IT={'dry':ST.build('dry',ash,deadc),'plaza':ST.build('plaza',ash,deadc)}
src=dry.copy(); base=ash(dryC,1,.62); Y=(src[...,0]>200)&(src[...,1]>150)&(src[...,2]<110); sm=np.array(Image.fromarray((Y*255).astype('uint8')).filter(ImageFilter.GaussianBlur(16))).astype(float)/255
bigs=[]
for lv in (1.0,1.18,.9,1.1):
    b=base*(.55+sm[...,None]*1.5*lv); b[...,0]+=sm*110*lv; b[...,1]+=sm*34*lv; bigs.append(b)
sk=sky(64,cut=90); n=10*FPS
for f in range(n):
    t=f/n; e=ease(t)*.35+t*.65; CX,CY,AN,HG=212+26*math.sin(t*4.4),1350-560*e,.15*math.sin(t*4.2),150-22*ease(max(0,(t-.5)/.5)); a=mode7(bigs[(f//5)%4],CX,CY,AN,HG,50,130)
    a[:53]=np.roll(sk,-int(f*.15),1)[:53]; a[46:56]=a[46:56]*.5+np.array([150,62,40])*.5; a=ST.stand(a,IT['dry'],CX,CY,AN,HG,50,f,[1]*6+[0],0,(96,42,38))
    a=emb(a,f,60,3,-.7); k=min(1,f/18,(n-f)/18); put(a*k,'3  Low flight over burning Vale')

def fr(path,i,w,flip=False):
    s=Image.open(path).convert('RGBA').crop((0,i*w,w,i*w+w)); a=np.array(s); a[(a[...,:3]==0).all(-1)]=0; s=Image.fromarray(a); return s.transpose(0) if flip else s
FS=G+'sprite/'; JEN=lambda i,fl=False:fr(FS+'spr_005.png',i,32,fl); WO=lambda i:fr(FS+'spr_252.png',i,32); BW=lambda i:fr(G+'monster/wise_one.png',i,64); BJ=lambda i:fr(FS+'spr_513.png',i,64); BAR=lambda i:fr(FS+'spr_514.png',i,64)
WALK=[50,25,30,35,40,45]; walkf=lambda f,d:WALK[(f//6)%6]+d
def alpha(s,k):
    a=np.array(s).astype(float); a[...,3]*=k; return Image.fromarray(a.astype('uint8'))
def warm(s,k,tint=(1.0,.72,.6),add=(40,12,0)):
    a=np.array(s).astype(float); a[...,:3]=np.clip(a[...,:3]*np.array(tint)*k+np.array(add)*k,0,255); return Image.fromarray(a.astype('uint8'))
def shadow(im,s,x,y,ln,dx,k=.55):
    """her long shadow: the sprite itself, sheared away from the fire"""
    a=np.array(im).astype(float); m=np.array(s)[...,3]>80; h,w=m.shape
    for j in range(h):
        yy=int(y+h-2+(h-j)*ln)
        if 0<=yy<H:
            xs=np.where(m[j])[0]+int(x+(h-j)*dx); xs=xs[(xs>=0)&(xs<W)]; a[yy,xs]*=k; 
            if yy+1<H and ln>.9: a[yy+1,xs]*=k
    return P(a)
PATH=[]
# ---------- shot 4: firelight, 6 s
n=6*FPS; big4=plaza
for f in range(n):
    # from the inn, then down the east bank: never over the pond
    wx=max(314,412-.8*f); wy=697+max(0,f-122)*.8; down=f>=122; ox=int(min(240,max(190,wx-140))); oy=int(565+max(0,wy-712)*.7); cc=plaza[oy:oy+H,ox:ox+W]; ff=fires(plaza,ox,oy); fk=1+.14*math.sin(f*.9)+.08*math.sin(f*2.3); sx=int(wx-ox)-16; sy=int(wy-oy)-28
    im=P(glow(ash(cc),[(x_,y_,r_,s_*fk) for x_,y_,r_,s_ in ff]+[(sx+16,sy+20,30,.35)],.32)); im=flames(im,ff,seed=f//4); PATH.append(('4',f,wx,wy)); s=JEN(walkf(f,3)) if down else JEN(walkf(f,1),True); im=shadow(im,s,sx,sy,.62,-.35); im=paste(im,warm(s,.95,(1,.86,.78),(22,6,0)),sx,sy)
    k=min(1,f/15,(n-f)/12); put(emb(np.array(im).astype(float),f,40,4,-.7)*k,'4  You have control. Her shadow moves with the fires.')
# ---------- shot 5: the door, 5 s. The same frame comes back in shot 12.
ox5,oy5=205,62; c5=plaza[oy5:oy5+H,ox5:ox5+W]; n=5*FPS; f5=fires(plaza,ox5,oy5)
for f in range(n):
    stop=False; g_=.75 if not stop else .75*max(.25,1-(f-95)/14); fk=0 if stop else .1*math.sin(f*.8)
    im=P(glow(ash(c5,1,.62),[(147,104,36,g_+fk)],.4)); sy=int(106-18*min(1,f/22)); i=walkf(f,4) if f<22 else 4; kn=1 if 34<f<38 or 44<f<48 or 54<f<58 else 0
    PATH.append(('5',f,ox5+147,oy5+sy+28)); im=paste(im,JEN(i),131,sy-kn); ff=f if not stop else 95
    put(emb(np.array(im).astype(float),ff,22,5,-.5,.3,((150,140,145),(110,100,105)))*min(1,f/12),'5  A door. Nobody answers.')

tx=np.array(Image.open(G+'battle_bg/dusk_clouds.png').convert('RGB').crop((0,0,256,100))).astype(float).mean(-1); tx=np.concatenate([tx,tx[:,::-1]],1); tx=(tx-tx.min())/(tx.max()-tx.min())
# ---------- shot 6: the people of ash, 11 s
def ashen(i,d=3):
    s=fr(FS+f'spr_{i:03d}.png',d,32); a=np.array(s).astype(float); g_=a[...,:3]@np.array([.3,.59,.11]); g_=70+g_*.42; a[...,0],a[...,1],a[...,2]=g_*1.03,g_*.97,g_; return Image.fromarray(a.astype('uint8'))
ox6,oy6=100,684; c6=ash(plaza[oy6:oy6+H,ox6:ox6+W],1,.72); n=11*FPS; r=random.Random(21)
from cut import cut as CT
TB6=(282,744,328,816); T6=CT(Image.fromarray(plaza.astype('uint8')),TB6,False); T6a=np.array(T6); T6m=Image.fromarray((T6a[...,3]>0).astype('uint8')*255)
# sprite, direction, screen x, screen y (its top left), frame in which it goes
FOLK=[(79,3,158,50,98),(118,0,164,94,92),(109,3,128,50,120),(58,3,104,98,146),(59,3,44,66,262),(81,3,62,73,268)]
dust=[]
for i_,(q0,d0,x0,y0,when) in enumerate(FOLK):
    a=np.array(ashen(q0,d0)); 
    for yy,xx in zip(*np.where(a[...,3]>80)): dust.append((i_,x0+xx,y0+yy,a[yy,xx,:3].astype(float),when+int(yy*.9+r.random()*9),.5+r.random(),r.random()*6.28))
for f in range(n):
    t_=f/n; go=f<176; jx=232-.8*f if go else 91.2; fk=.1*math.sin(f*.8)+.05*math.sin(f*2.1)
    a=glow(c6,[(250,40,70,.5+fk),(jx+16,96,44,.45),(40,20,60,.25+fk)],.5); im=P(a)
    im=P(shadow(im,JEN(walkf(f,1) if go else 1,True),jx,78,.5,-.5)); d=ImageDraw.Draw(im)
    solid=np.array(im).astype(float)
    for i_,x_,y_,c_,w_,sp,ph in dust:
        q_=f-w_; l_=.75+.25*min(1,1.2-abs(x_-jx-16)/160)
        if q_<0: X_,Y_=x_,y_; k_=1
        elif q_<46: X_=int(x_-q_*sp*.9+2*math.sin(q_/6+ph)); Y_=int(y_-q_*sp*.55+q_*q_*.006); k_=1-q_/46
        else: continue
        if 0<=X_<W and 0<=Y_<H: solid[Y_,X_]=solid[Y_,X_]*(1-k_)+c_*l_*k_
    im=P(solid); im=paste(im,warm(JEN(walkf(f,1) if go else (1 if f<296 else 10),True),.95,(1,.88,.82),(16,4,0)),jx,78); PATH.append(('6',f,ox6+jx+16,oy6+106)); b6=P(glow(c6,[(250,40,70,.5+fk),(jx+16,96,44,.45),(40,20,60,.25+fk)],.5)).crop((TB6[0]-ox6,TB6[1]-oy6,TB6[2]-ox6,TB6[3]-oy6)); im.paste(b6,(TB6[0]-ox6,TB6[1]-oy6),T6m)
    k=min(1,f/14,(n-f)/14); put(emb(np.array(im).astype(float),f,34,4,-.5,.4,((255,176,64),(240,96,32),(150,140,145),(150,140,145)))*k,'6  The people of ash. Each one goes as she passes.')
# ---------- shot 7: the pond, 9 s
ox7,oy7=74,640; o7=plaza[oy7:oy7+H,ox7:ox7+W]; c7=ash(o7,1,.62); yy7,xx7=np.mgrid[:H,:W]; wet=(o7[...,2]>o7[...,0]+35)&(o7[...,2]>110)&(yy7<100)&(xx7>66)&(xx7<222); n=9*FPS; WX,WY=99,62     # where his reflection lies
for f in range(n):
    stop=f>=112; ff=min(f,112); sh_=.55+.45*min(1,max(0,(f-60)/50)); rp=0 if f<52 else max(0,1-(f-52)/80)
    d_=np.hypot(xx7-(WX+4),(yy7-WY)*1.5); wave=rp*2.2*np.sin(d_*.55-(f-52)*.42)*np.exp(-((d_-(f-52)*1.25)/16)**2)+.7*np.sin(yy7*.7+f*.07); 
    v7=np.clip(yy7*.75+12,0,99).astype(int); u7=(xx7*1.1+ff*.25+wave*2).astype(int)%512; cl=tx[v7,u7]; sky7=np.stack([cl*185+34,cl*60+10,cl*52+14],-1)
    a=c7.copy(); w3=wet[...,None]; a=np.where(w3,sky7*.82+c7*.22,a)
    if f>=96:
        ap=ease(min(1,(f-96)/60)); ei=13 if f<186 else 8 if f<198 else 3; s=np.array(WO(ei))[::-1].astype(float)
        hl=np.exp(-(np.hypot(xx7-WX,(yy7-WY)*1.2)/24)**2)*ap*.55; a=np.where(w3,a+hl[...,None]*np.array([150,60,50]),a)
        sx7=(xx7-(WX-16)+np.round(wave*1.2+.8*np.sin(yy7*.9+f*.11))).astype(int); sy7=yy7-(WY-16); ok=(sx7>=0)&(sx7<32)&(sy7>=0)&(sy7<32)&wet
        al=np.zeros((H,W)); al[ok]=s[sy7[ok],sx7[ok],3]/255*ap*.8; col7=np.zeros((H,W,3)); col7[ok]=s[sy7[ok],sx7[ok],:3]*(.3 if ei==13 else .75)*np.array([1.05,.82,.85]); a=a*(1-al[...,None])+col7*al[...,None]
    m7=.42+(.5+.08*math.sin(ff*.8))*np.exp(-((xx7-232)**2+((yy7-30)*1.25)**2)/(2*64**2))+.28*np.exp(-((xx7-WX)**2+((yy7-104)*1.25)**2)/(2*30**2)); a=np.where(w3,a,a*m7[...,None]+m7[...,None]*np.array([16,4,0])); im=P(a)
    jy=int(132-46*min(1,f/46)); i=walkf(f,4) if f<46 else 4
    PATH.append(('7',f,ox7+WX,oy7+jy+28)); im=paste(im,warm(JEN(i),.9,(1,.88,.84),(14,4,0)),WX-16,jy); a=np.array(im).astype(float); k=min(1,f/14); w_=max(0,(f-(n-7))/7)
    a=emb(a,ff,34,4,-.5,.4); put(a*k*(1-w_),'7  The pond. She sees him in the water first.')
# ---------- shot 6: he is watching. 15 s
CH=300; HOR=165; HX,HY=120,118        # his place in the tall picture
pbase=ash(plazaC,1,.62); PY=(plaza[...,0]>200)&(plaza[...,1]>150)&(plaza[...,2]<110)
HOUSES=[(640-490,460,765-490,545),(545-490,495,625-490,610),(770-490,545,920-490,660),(655-490,40,775-490,145),(805-490,55,885-490,160),(680-490,165,785-490,275),(825-490,210,895-490,325)]
lay=[]
for x0,y0,x1,y1 in HOUSES:
    mk=np.zeros(PY.shape,bool); mk[y0:y1,x0:x1]=PY[y0:y1,x0:x1]; s_=np.array(Image.fromarray((mk*255).astype('uint8')).filter(ImageFilter.GaussianBlur(16))).astype(float)/255; lay.append((mk,s_))
def village(lv,cold=0):
    """lv: how alight each house is"""
    b=pbase*(1-cold*.1)*.55
    for (mk,s_),l in zip(lay,lv):
        b=b+(pbase*(s_[...,None]*1.5)+s_[...,None]*np.array([110,34,0]))*l
    return b
def ground(b,cy,cx=250,hgt=74,f=130,fog=(92,40,38)):
    o=np.zeros((CH-HOR,W,3)); 
    for j in range(1,CH-HOR):
        z=hgt*f/j; xs=(np.arange(W)-W/2)*z/f; X=np.clip(cx+xs,0,479).astype(int); Yr=int(cy-z); q_=min(1,max(0,(z-260)/520)); 
        o[j]=(b[max(0,Yr),X] if Yr>=0 else np.array(fog))*(1-q_)+np.array(fog)*q_
    o[0]=fog; return o
sy_,sx_=np.mgrid[:HOR,:W]; RR=np.hypot(sx_-HX,(sy_-HY)*1.25); AA=np.arctan2((sy_-HY)*1.25,sx_-HX)
def swirl(rot,open_,tint):
    """clouds turning round the place where he is; open_ clears a bright ring behind him"""
    u=((AA/(2*math.pi)+.5)*512+rot+900/(RR+30)).astype(int)%512; v=np.clip(RR*.55,0,99).astype(int); c_=tx[v,u]; c_=c_*.75+.12; q0=np.exp(-(RR/17)**2); c_=c_*(1-q0)+.6*q0; c_=c_+open_*np.exp(-(RR/30)**2)*.6
    return np.stack([c_*235*tint[0]+14,c_*235*tint[1]+6,c_*235*tint[2]+10],-1)
HN=[5,4,6,0,1,2,3]
def tall6(rot,open_,lv,cy,tint=(1,.33,.27),fog=(92,40,38),cold=0,f=0):
    o=np.zeros((CH,W,3)); o[:HOR]=swirl(rot,open_,tint); o[HOR:]=ground(village(lv,cold),cy,fog=fog); pr=(HOR-9-7*np.sin(np.arange(W)/23)-5*np.sin(np.arange(W)/9)).astype(int)
    for x_ in range(W): o[pr[x_]:HOR+1,x_]=np.array(fog)*.62
    for k_ in range(6): o[HOR+k_-3]=o[HOR+k_-3]*(.55+.07*k_)+np.array(fog)*(.45-.07*k_)
    l2=[0]*7
    for q_,l_ in zip(HN,lv): l2[q_]=l_
    return ST.stand(o,IT['plaza'],250,cy,0,74,HOR,f,l2,cold,fog)
r=random.Random(9); parts=[[r.random()*W,r.random()*CH,.5+r.random(),r.choice(((255,176,64),(255,140,48),(240,96,32),(190,150,130))),r.random()*6.28] for _ in range(95)]
JY=184; JEND=lambda lit: Image.blend(rim(JEN(4),1,(52,34,42),lit),warm(JEN(4),.62),.5); n=15*FPS; rot=0
for f in range(45,n):
    stop=45<=f<84; pull=max(0,min(1,(f-84)/150)); rot+=0 if f<84 else 2.4*pull+.3; cam=int(136-76*ease(max(0,min(1,(f-95)/130)))); op=ease(max(0,min(1,(f-130)/90)))
    fl_=[.85+(0 if f>=45 else .15*math.sin(f*.7+i*2)) for i in range(7)]; a=tall6(rot,op*.9,fl_,905,f=0 if 45<=f<84 else f)
    for p_ in parts:
        if f<45: p_[0]=(p_[0]+.35*p_[2])%W; p_[1]=(p_[1]-.8*p_[2])%CH
        elif not stop:
            dx,dy=HX-p_[0],HY-p_[1]; d_=math.hypot(dx,dy)+1; sp=(.4+pull*3.2)*p_[2]; p_[0]+=dx/d_*sp-dy/d_*sp*.9*pull; p_[1]+=dy/d_*sp+dx/d_*sp*.9*pull
            if d_<24: 
                if f<330: ang_=r.random()*6.28; p_[0],p_[1]=HX+math.cos(ang_)*190,HY+math.sin(ang_)*170
                else: p_[0],p_[1]=-50,-50
        X_,Y_=int(p_[0]),int(p_[1])
        if 0<=X_<W-1 and 0<=Y_<CH: a[Y_,X_:X_+1+(p_[2]>1.1)]=p_[3]
    im=P(a)
    if f>=150:
        bob=1.6*math.sin((f-150)/16); ap=ease(min(1,(f-150)/50)); s=WO(13 if f<262 else 8 if f<272 else 3 if f<345 else 16); 
        if f<250: s=rim(s,1,(20,10,18),(255,150,90)) if f<205 else Image.blend(rim(s,1,(20,10,18),(255,150,90)),s,(f-205)/45)
        im=paste(im,alpha(s,ap),HX-16,HY-16+bob)
    pass
    k=min(1,(f-44)/8,max(0,(n-f)/6)); put(np.array(im).astype(float)[cam:cam+H]*k+(0 if n-f>6 else 255*(1-(n-f)/6)),'8  The fires bend toward him. He has been there the whole time.')

# ---------- Ayre's battle plays here
for f in range(60):
    a=np.array(line(P(np.zeros((H,W,3))),"Ayre's battle plays here.",74,(150,146,156))).astype(float); w_=max(0,1-f/10)+max(0,(f-48)/12); put(a*(1-min(1,w_))+255*min(1,w_),"Ayre's battle (not part of this preview)")
# ---------- shot 9: the fires go out, 13 s
n=13*FPS; rot=0; order=[3,4,6,5,0,1,2]
for f in range(n):
    t=f/n; lv=[max(0,min(1,(60+order.index(i)*15-f)/10)) for i in range(7)]; cold=ease(max(0,min(1,(f-60)/110))); tint=tuple(x_*(1-cold)+y_*cold for x_,y_ in zip((1,.33,.27),(.62,.6,.64))); fog=tuple(x_*(1-cold)+y_*cold for x_,y_ in zip((92,40,38),(104,100,106))); rot+=1.6*(1-cold)
    a=tall6(rot,.9,lv,905,tint,fog,cold,f); im=P(a); bob=1.6*math.sin(f/16)
    ei=3 if f<185 else 16 if f<238 else 8 if f<252 else 13; ga=1 if f<285 else max(0,1-(f-285)/30)
    if ga>0: im=paste(im,alpha(WO(ei),ga),HX-16,HY-16+bob)
    pass; a=np.array(im).astype(float)[60:220]
    a=emb(a,f,int(10+60*cold),10,.55,.2,((206,202,204),(176,170,174),(230,228,228))); wh=max(0,1-f/34); put(a*(1-wh)+255*wh if f<n-12 else a*(n-f)/12,'9  The fires go out, one house at a time. He closes his eye, and is gone.')
yg,xg=np.mgrid[:H,:W]
# ---------- shot 10: she calls out; the rain, 16 s
r=random.Random(5); DR=[(r.randrange(W+60),r.randrange(H),3+r.random()*2) for _ in range(90)]
def rain(a,f,k,c_=(176,186,206),al=.7):
    im=P(a); L2=im.copy(); d=ImageDraw.Draw(L2)
    for X_,Y_,v_ in DR[:int(90*k)]: y_=(Y_+f*v_*2.4)%(H+14)-12; x_=(X_-f*v_*.8)%(W+12); d.line((x_,y_,x_-4,y_+11),fill=c_)
    return np.array(Image.blend(im,L2,al)).astype(float)
def box(a,txt,cx,y0,show=99):
    im=P(a); d=ImageDraw.Draw(im); d.fontmode='1'; ls=txt.split('\n'); w_=int(max(d.textlength(l_,font=F) for l_ in ls))+14; h_=13*len(ls)+9; x0=int(cx-w_/2)
    d.rectangle((x0-1,y0-1,x0+w_+1,y0+h_+1),fill=(16,16,24)); d.rectangle((x0,y0,x0+w_,y0+h_),outline=(236,236,240),fill=(0,98,132)); d.rectangle((x0+1,y0+1,x0+w_-1,y0+h_-1),outline=(200,204,216)); left=show
    for i_,l_ in enumerate(ls): 
        s_=l_[:max(0,left)]; left-=len(l_); d.text((x0+8,y0+4+13*i_),s_,font=F,fill=(16,40,60)); d.text((x0+7,y0+3+13*i_),s_,font=F,fill=(250,250,250))
    return np.array(im).astype(float)
def deadc(c_): g_=c_@np.array([2,4,1.])/7; return np.stack([g_*.5625+34,g_*.5625+26,g_*.5625+28],-1)*.92
oxA,oyA=96,665; cA=deadc(plaza[oyA:oyA+H,oxA:oxA+W]); n=16*FPS
SAY=[(30,78,'...Anyone?',104,0),(92,158,"It's over.\nYou can come out now.",104,0),(170,220,'Garet?\nIsaac?',104,0),(232,304,"Please...\nSomebody answer me.",104,0),(368,418,'Isaac, wake up!',16,0),(430,472,'...Isaac?',104,0)]
for f in range(n):
    di=3 if f<80 or 222<f<425 else (1 if f<130 else 1) if f<222 else 4; fl__=f<200 and f>=130
    PATH.append(('10',f,oxA+120,oyA+94)); im=paste(P(cA),JEN(di if di!=1 else 1,not fl__ and di==1),104,66); kr=min(1,max(0,(f-314)/40)); a=np.array(im).astype(float)
    if kr<1: a=emb(a,f,int(40*(1-kr)),10,.55,.2,((206,202,204),(176,170,174),(230,228,228)))
    if kr>0:
        a=rain(a,f,kr); im=P(a); d=ImageDraw.Draw(im)
        for q_ in range(int(9*kr)): rr=random.Random(q_*77+f//9); X_,Y_=rr.randrange(W),rr.randrange(40,H); s_=1+(f%9)//3; d.ellipse((X_-s_*2,Y_-s_,X_+s_*2,Y_+s_),outline=(176,178,190))
        a=np.array(im).astype(float)
    for f0,f1,tx_,y0,_ in SAY:
        if f0<=f<f1: a=box(a,tx_,120,y0,(f-f0)//1)
    put(a*min(1,f/16),'10  She calls out. The rain begins. A voice that is not here.')
# ---------- shot 10b: up and away through the rain, 10 s. The flight of shot 3, backwards, with nobody in it
gry=deadc(dryC); n=10*FPS; skg=sky(64,cut=90)@np.array([.3,.59,.11]); skg=np.stack([skg*.75+52,skg*.75+50,skg*.75+58],-1); big_v=veil
for f in range(n):
    t_=f/n; e=ease(t_); hg=128+110*e; a=np.zeros((H,W,3)); hor=50; FG=np.array([128,124,132.])
    cy=720+330*e; ang=.10*math.sin(t_*3)
    for y_ in range(hor+1,H):
        z=hg*130/(y_-hor); xs=(np.arange(W)-W/2)*z/130; X=np.clip(190+math.cos(ang)*xs+math.sin(ang)*z,0,479).astype(int); Yv=(cy+math.sin(ang)*xs-math.cos(ang)*z); Y_=np.clip(Yv,0,gry.shape[0]-1).astype(int); q_=min(1,max(0,(z-190)/420)); a[y_]=gry[Y_,X]*(1-q_)+FG*q_
    a[:hor+1]=np.roll(skg,-int(f*.15),1)[:hor+1]
    for k_ in range(12): a[hor-6+k_]=a[hor-6+k_]*(abs(k_-6)/6)+FG*(1-abs(k_-6)/6)
    a=ST.stand(a,IT['dry'],190,cy,ang,hg,hor,f,[0]*7,1,(128,124,132),fz=(190,420))
    a=rain(a,f+480,1)
    for y0,v_,sh,am in ((-240,230,f*.5,1.1),(-420,520,f*.8+90,1.5),(-760,860,f*1.1+200,1.9)): a=sweep(a,y0+v_*t_*1.05,sh,am,(226,226,230))
    wh=ease(max(0,min(1,(f-(n-70))/66))); put((a*(1-wh)+255*wh)*min(1,(f+4)/10),'11  Up through the rain and cloud. Empty Vale falls away.')
# ---------- shot 11: title, 5 s
tt=np.array(Image.open(G+'title/golden_sun.png').convert('RGB')).astype(float); tm=tt.sum(-1)>24; n=5*FPS
for f in range(n):
    a=np.full((H,W,3),226.)-np.linspace(0,46,H)[:,None,None]; a=a+(255-a)*max(0,1-f/40); q_=np.round(ease(max(0,min(1,(f-30)/35)))*16)/16; a[tm]=a[tm]*(1-q_)+tt[tm]*q_; put(rain(a,f+780,.8,(120,130,150),.55),'12  White, still raining. The title.')
# ---------- shot 12: the same door, 6 s: ash becomes rain, grey becomes colour
n=6*FPS; g5=ash(c5,1,.5)*.9+20; col=c5*np.array([.42,.5,.78]); r=random.Random(5); drops=[(r.randrange(W+40),r.randrange(H),3+r.random()*2) for _ in range(90)]
for f in range(n):
    q_=ease(max(0,min(1,(f-45)/55))); a=g5*(1-q_)+col*q_
    if 118<=f<122 or 126<=f<136: a=a*1.5+30
    im=P(a); d=ImageDraw.Draw(im)
    if False: im=P(emb(np.array(im).astype(float),f,int(50*(1-q_)),10,.55,.2,((206,202,204),(176,170,174)))); d=ImageDraw.Draw(im)
    for i,(X_,Y_,v_) in enumerate(drops): y_=(Y_+f*v_*2.4)%(H+12)-10; x_=(X_-f*v_*.8)%(W+10); d.line((x_,y_,x_-3,y_+9),fill=(150,170,210))
    a=np.array(im).astype(float); wh=max(0,1-f/20); put((a*(1-wh)+255*wh)*min(1,(n-f)/14),'13  The same door as shot 5, unburnt. Then the story as it is now.')

WATER=(plaza[...,2]>plaza[...,0]+35)&(plaza[...,2]>110)&(plaza[...,1]<190); yy_,xx_=np.mgrid[:plaza.shape[0],:plaza.shape[1]]; WATER&=(yy_>615)&(yy_<745)&(xx_>135)&(xx_<300)
from collections import Counter
print('feet over water:',Counter(p[0] for p in PATH if WATER[int(p[3])-3:int(p[3])+2,int(p[2])-5:int(p[2])+6].any()),'checked',Counter(p[0] for p in PATH))
print(len(out),len(out)/30)
pr=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x544','-r','30','-i','-','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart','/home/claude/out/Prologue-full-preview.mp4'],stdin=subprocess.PIPE)
bars={}; FB2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16)
import cv2
for nm,a in out:
    if nm not in bars:
        b=Image.new('RGB',(720,64),(20,18,24)); d=ImageDraw.Draw(b); d.text((12,10),nm,font=FB2,fill=(255,176,80)); d.text((12,36),'Moving concept preview. Not recorded from the game.',font=FT,fill=(200,196,204)); bars[nm]=np.array(b)
    pr.stdin.write(np.concatenate([cv2.resize(a,(720,480),interpolation=cv2.INTER_NEAREST),bars[nm]],0).tobytes())
pr.stdin.close(); pr.wait()
names=list(bars); S2=Image.new('RGB',(8*246+6,len(names)*184+6),(20,18,24)); d=ImageDraw.Draw(S2)
for i,nm in enumerate(names):
    fr_=[a for q_,a in out if q_==nm]; d.text((6,5+i*184),f'{nm}   ({len(fr_)/30:.1f} s)',font=FT,fill=(255,176,80))
    for j in range(8):
        k=int((j+.5)/8*len(fr_)); S2.paste(Image.fromarray(fr_[k]),(6+j*246,22+i*184)); d.text((10+j*246,26+i*184),f'{k/30:.1f}s',font=FT,fill=(255,255,120))
S2.save('/home/claude/out/Prologue-full-timing.png')

Z=Image.new('RGB',(4*484,3*324)); L_=[('4',5),('4',60),('4',110),('4',135),('4',170),('5',60),('6',10),('6',35),('6',60),('6',200),('7',200),('10',400)]
for i,(p_,k) in enumerate(L_):
    fr_=[a for q_,a in out if q_.split()[0]==p_]; Z.paste(Image.fromarray(fr_[min(k,len(fr_)-1)]).resize((480,320),0),(i%4*484,i//4*324))
Z.save('/tmp/v/zoom.png')
