import sys; sys.path.insert(0,__import__('os').path.dirname(__file__)); from five import *
VV.R.update(skin=[(24,20,52),(72,64,120),(136,128,184),(216,208,240)],lamp=[(120,56,24),(216,136,48),(255,216,112),(255,255,224)])
HP={0:((3,55),(39,34),1),2:((3,58),(41,33),1),4:((4,50),(42,30),1),6:((26,51),(2,34),1),7:((38,52),(61,35),1),8:((28,36),(62,36),1),9:((34,37),(2,37),1),10:((2,47),(38,25),1),1:((60,54),(43,46),0),3:((57,57),(42,49),0),5:((60,53),(43,41),0),11:((63,46),(47,37),0)}
def wrecker(k):
    a=sp('merman',k)
    def f(x,y,h,s,v,l):
        if 36<h<48 and s>200 and v>200: return 'lamp',250
        if 125<h<185 and s>70: return 'skin',l*.98
        if 60<h<=125 and s>60: return 'ember',l*1.05
        if h<30 and s>150 : return 'gold2',l
        if (h>225 or h<20) and 30<s<=150 and v>110: return 'crown',l*.95
        if s<60 and v>120: return 'bonec',l*.95
    b=recol(a,f); w=np.zeros((64,64),'uint8'); (p,q,tip)=HP[k]; p=np.array(p,float); q=np.array(q,float); u=(q-p)/np.hypot(*(q-p))
    line(w,p,q,lambda s:1.0,lambda s,d:rc('leather',240 if d<-.2 else 150))
    if tip: line(w,q-u*7,q+u*2,lambda s:.6+2.0*np.sin(np.pi*min(1,.25+s*.75)),lambda s,d:rc('cry',250 if d<0 else 150)); line(w,q-u*8,q-u*6.5,lambda s:2.2,lambda s,d:rc('gold2',200))
    o=stack(b,w) if tip else stack(w,b)
    for y,x in zip(*np.nonzero(a)):                         # his hand closes over the pole
        if tip and np.hypot(x-(p[0]+u[0]*13),y-(p[1]+u[1]*13))<2.4: o[y,x]=b[y,x] or o[y,x]
    return o
def reef(k):
    a=sp('sea_serpent',k); H=np.array([VV.PH[i] if i<224 else (0,0,0) for i in range(256)]); h=H[a]; shell=(a>0)&(h[...,0]>62)&(h[...,0]<122)&(h[...,1]>70)
    def f(x,y,hh,s,v,l):
        if 62<hh<122 and s>70: return 'teal',l*1.05
        if 122<=hh<200 and s>60: return 'skin',l*1.12
        if (hh<=62 or hh>200) and s>110: return ('ember',l*1.1) if y<26 or v<150 else ('bonec',l)
    b=recol(a,f); w=np.zeros((64,64),'uint8')
    ys,xs=np.nonzero(shell)
    if len(xs)>40:
        cx,cy=xs.mean(),ys.mean(); lo,hi=np.percentile(xs,(12,88))
        for t,L in ((.08,8),(.32,12),(.55,10),(.8,8)):
            X=int(lo+(hi-lo)*t); col=ys[abs(xs-X)<=1]
            if not len(col): continue
            Y=col.min(); d=np.array((X-cx,(Y-cy)-5.)); d/=np.hypot(*d)
            line(w,(X-d[0]*2,Y-d[1]*3),(X+d[0]*L,Y+d[1]*L),lambda s:2.4*(1-s)**.8+.3,lambda s,q:rc('cry',240 if q<0 else 135))
    return stack(w,b) if False else stack(b,w)
def jelly(k):
    im=Image.open(M+'jelly.png'); a=np.asarray(im.crop((0,32*k,32,32*k+32))).copy(); H=np.array([VV.PH[i] if i<224 else (0,0,0) for i in range(256)]); bell=(a>0)&(H[a][...,0]>100)&(H[a][...,0]<150); ys,xs=np.nonzero(bell); cx,cy=xs.mean(),ys.mean(); r=max(4,np.sqrt(len(xs)/3.14))
    def f(x,y,h,s,v,l):
        if 100<h<150: g=max(0,1-np.hypot(x-cx,y-cy)/(r*1.15)); return 'lamp',min(255,l*.62+150*g)
        if h>=150 and s>50: return 'skin',l*1.1
        if (h>225 or h<20) and s>90: return 'ember',l
    return recol(a,f)
SEA=(('merman',wrecker,'wrecker'),('sea_serpent',reef,'reefback'),('jelly',jelly,'lamp_jelly'))
if __name__=='__main__':
    o=Image.new('RGB',(10*170,560),(70,62,96)); y=6
    for n,f,out in SEA:
        src=Image.open(M+n+'.png'); w=src.width; c=src.height//w; F=[f(k) for k in range(c)]
        for k in range(min(20,c)):
            z=2 if w==64 else 4
            if k<12: show(o,F[k],k*142,y,z)
        y+=140
        im=Image.fromarray(np.vstack(F),'P'); im.putpalette(src.getpalette()); im.save(f'games/tbs/src/graphics/monster/{out}.png')
