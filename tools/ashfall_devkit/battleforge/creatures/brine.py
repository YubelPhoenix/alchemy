"""The Salt-Vein Catacombs' creatures: Saltmaw (the Lost Age's sea beast, blind, under a crust of salt) and the salt louse (its crawler).
Crystals of rose salt stand along the backs, fixed to the same place on the body in every frame. Run with `write` to save the sheets."""
import sys; sys.path.insert(0,__import__('os').path.dirname(__file__)); from five import *
VV.R.update(rose=[(72,32,64),(168,88,120),(232,160,176),(255,240,240)],crust=[(56,52,80),(136,132,160),(208,208,224),(255,255,255)],drowned=[(20,16,48),(64,56,120),(112,108,176),(184,192,232)],gum=[(56,16,48),(128,48,88),(192,96,128),(240,176,184)])
HUE=np.array([VV.PH[i] if i<224 else (0,0,0) for i in range(256)])
def crystal(w,base,d,L,wide=2.2):
    """a salt crystal: straight sides, a cut point, one lit face"""
    d=np.array(d,float); d/=np.hypot(*d); base=np.array(base,float); tip=base+d*L; n=np.array((-d[1],d[0]))
    for y in range(w.shape[0]):
        for x in range(w.shape[1]):
            q=np.array((x+.0,y+.0))-base; s=q@d/L; c=q@n
            if -.08<=s<=1 and abs(c)<=wide*(1 if s<.62 else max(.12,(1-s)/.38)): w[y,x]=rc('rose',70 if c>wide*.62 else 238 if c<-wide*.1 else 165)
def crust(a,b,seed,thick,skip):
    """salt lying along the upper edge of the body"""
    r=np.random.RandomState(seed); lum=r.randint(0,3,64)
    for x in range(a.shape[1]):
        ys=np.nonzero(a[:,x])[0]
        if not len(ys): continue
        y0=ys[0]
        for k in range(thick+lum[x//3]-1):
            y=y0+k
            if y<a.shape[0] and a[y,x] and not skip(x,y): b[y,x]=rc('crust',250-34*k)
def maw(k):
    a=sp('sea_beast',k); back=k%2==1 and k<10; h=HUE[a]; H,S,V=h[...,0],h[...,1],h[...,2]; warm=(a>0)&((H<45)|(H>230))&(S>110)
    spike=np.zeros_like(warm); from scipy.ndimage import label
    n,c=label(warm,np.ones((3,3)))
    for i in range(1,c+1):
        ys,xs=np.nonzero(n==i)
        if len(ys)>5 and ys.min()<22: spike|=n==i
    body=np.where(spike,0,a)
    def f(x,y,hh,s,v,l):
        if 110<=hh<185 and s>40: return 'drowned',l*1.12
        if (hh>=185 or hh<8) and s>70: return 'gum',l*1.1
        if hh<60 and s>90 and v>150: return ('crust',235) if y<34 and not back else ('rose',l*.95)      # the eyes are white: it never sees light
        if s<=60: return 'crust',l*1.02
        return 'drowned',l
    b=recol(body,f); ys,xs=np.nonzero(spike); w=np.zeros((64,64),'uint8')
    if len(xs)>4:
        x0,x1=xs.min(),xs.max()
        for t,L,W in ((.04,9,2.0),(.28,14,2.6),(.52,17,2.9),(.76,13,2.5),(.98,8,2.0)):
            X=int(round(x0+(x1-x0)*t)); col=[np.nonzero(body[:,i])[0] for i in range(max(0,X-1),min(64,X+2))]; col=[c[0] for c in col if len(c)]
            if col: Y=min(col); crystal(w,(X,Y+3),((t-.5)*.9,-1),min(L,Y+2),W)
    crust(body,b,3,2,lambda x,y:y>30 or (not back and H[y,x]<60 and S[y,x]>90)); return stack(w,b)
def louse(k):
    a=sp('crawler',k); h=HUE[a]
    def f(x,y,hh,s,v,l):
        if (hh>225 or hh<14) and s>90: return 'gum',l*1.05
        if 14<=hh<60 and s>140 and v>180: return 'crust',240
        if 100<hh<200 and s>80: return 'violet',l
        return 'crust',l*.96
    b=recol(a,f); w=np.zeros((64,64),'uint8'); ys,xs=np.nonzero(a); x0,x1=xs.min(),xs.max()
    for t,L,W in (((.18,8,1.8),(.36,12,2.3),(.56,10,2.1)) if k%2==0 else ((.40,8,1.8),(.60,12,2.3),(.78,9,2.0))):
        X=int(round(x0+(x1-x0)*t)); c=np.nonzero(a[:,X])[0]
        if len(c): crystal(w,(X,c[0]+2),((t-.45)*1.1,-1),min(L,c[0]+1),W)
    return stack(w,b)
BRINE=(('sea_beast',maw,'saltmaw'),('crawler',louse,'salt_louse'))
if __name__=='__main__':
    o=Image.new('RGB',(1800,1100),(70,62,96)); y=6
    for n,f,out in BRINE:
        src=Image.open(M+n+'.png'); w=src.width; F=[f(k) for k in range(src.height//w)]
        for k in range(min(12,len(F))): show(o,F[k],(k%6)*296,y+(k//6)*270,4)
        y+=540
        if sys.argv[1:]==['write']: im=Image.fromarray(np.vstack(F),'P'); im.putpalette(src.getpalette()); im.save(f'games/tbs/src/graphics/monster/{out}.png')
    o.resize((1800,1100)).save('/tmp/play/y.png')
