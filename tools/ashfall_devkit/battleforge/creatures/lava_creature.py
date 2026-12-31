"""The lava creature: the author's yes, 30 December 2026: a body of cooled crust with fire under it, sculpted as distances, lit from the upper left and made small. Twenty frames in the battle sheets' order (front, back)."""
import numpy as np
from PIL import Image
N=128
def rot(p,ax,a):
    c,s=np.cos(a),np.sin(a); x,y,z=p[...,0],p[...,1],p[...,2]
    if ax=='x': return np.stack([x,c*y-s*z,s*y+c*z],-1)
    if ax=='y': return np.stack([c*x+s*z,y,-s*x+c*z],-1)
    return np.stack([c*x-s*y,s*x+c*y,z],-1)
def ell(p,c,r): q=(p-np.array(c))/np.array(r); k=np.linalg.norm(q,axis=-1); return (k-1)*min(r)
def cap(p,a,b,ra,rb):
    a,b=np.array(a,float),np.array(b,float); d=b-a; t=np.clip(((p-a)@d)/(d@d),0,1); return np.linalg.norm(p-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
rng=np.random.default_rng(11); CELLS=rng.uniform(-1,1,(90,3)); CELLS/=np.linalg.norm(CELLS,axis=1,keepdims=True); 
SEED=rng.uniform(-3,3,(420,3))
def cracks(p):
    """how near a point is to the seam between two plates of crust"""
    s=p.shape[:-1]; q=p.reshape(-1,3); out=np.empty(len(q))
    for i in range(0,len(q),4000):
        d=np.sort(np.linalg.norm(q[i:i+4000,None]-SEED[None],axis=-1),axis=1); out[i:i+4000]=d[:,1]-d[:,0]
    return out.reshape(s)
class Pose:
    def __init__(s,lean=0,la=(0,0,0),ra=(0,0,0),jaw=.12,sink=0,turn=0,swell=0,side=0): s.__dict__.update(locals())
def body(p,o):
    # y up; it leans forward (+z is toward whoever faces it)
    q=p-np.array([o.side,-o.sink,0]); u=q-np.array([0,-.5,0]); u=rot(u,'x',o.lean); q=u+np.array([0,-.5,0])
    d=ell(q,(0,-.62,0),(.86+o.swell*.4,.42,.62)); d=smin(d,ell(q,(0,-.10,.02),(.66+o.swell,.56,.50)),.25)          # a mound for a foot, a chest
    d=smin(d,ell(q,(0,.40,.06),(.80,.34,.46)),.20)                                                   # shoulders wider than the rest
    for sx,A in ((-1,o.la),(1,o.ra)):
        sh=np.array([sx*.74,.42,.06]); el=sh+np.array([sx*(.34+A[0]*.3),-.42+A[1]*.9,.10+A[2]*.4]); ha=el+np.array([sx*(-.02+A[0]*.2),-.46+A[1]*1.25,.20+A[2]*.8])
        d=smin(d,cap(q,sh,el,.24,.18),.12); d=smin(d,cap(q,el,ha,.19,.27),.08); d=smin(d,ell(q,ha,(.33,.31,.31)),.08)
        for k in range(3): f=ha+np.array([sx*.02+(k-1)*.17,-.16+A[1]*.35,.20+A[2]*.1]); d=smin(d,ell(q,f,(.10,.20,.11)),.04)
    hd=np.array([0,.60,.42]); d=smin(d,ell(q,hd,(.33,.27,.32)),.12)                                     # a low head, thrust out of the shoulders
    d=np.minimum(d,smin(ell(q,hd+[0,-.20-o.jaw*.5,.06],(.27,.12,.28)),9,.01))
    for sx in (-1,1):                                                                               # spikes of glass up the back and the shoulders
        for c,t,r in (((sx*.62,.60,-.05),(sx*.92,1.10,-.22),.15),((sx*.32,.66,-.22),(sx*.42,1.22,-.50),.14),((sx*.80,.40,-.18),(sx*1.22,.66,-.40),.12)): d=np.minimum(d,cap(q,c,t,r,.01))
    m=ell(q,hd+[0,-.13,.22],(.20,.03+o.jaw*.34,.30)); d=np.maximum(d,-m)
    return d,q,hd,m
def draw(o,yaw,glow=1.,flash=0):
    V,U=np.mgrid[0:N,0:N]; s=3.78; x=(U+.5)/N*s-s/2+.10*(1 if np.cos(yaw)>0 else -1); y=2.12-(V+.5)/N*s; O=np.stack([x,y,np.full_like(x,3.)],-1); D=np.array([0,-.30,-1.]); D/=np.linalg.norm(D); O=O+np.array([0,.9,0])
    R=lambda p:rot(p,'y',-yaw-o.turn); t=np.zeros((N,N)); on=np.ones((N,N),bool)
    for i in range(54): d=body(R(O+D*t[...,None]),o)[0]; t=np.where(on,t+d*.82,t); on&=t<7
    p=O+D*t[...,None]; w=R(p); d,q,hd,m=body(w,o); hit=on&(d<.03); e=.012; g=np.stack([body(R(p+np.eye(3)[i]*e),o)[0]-body(R(p-np.eye(3)[i]*e),o)[0] for i in range(3)],-1); g/=np.linalg.norm(g,axis=-1,keepdims=True)+1e-9
    k=np.full((N,N),9.); k[hit]=cracks(q[hit]*1.32); rough=np.sin(q[...,0]*23)*np.sin(q[...,1]*19+1)*np.sin(q[...,2]*21+2)
    lit=np.clip(g@(np.array([-.52,.70,.50])/1.0),0,1); sky=np.clip(g[...,1]*.5+.5,0,1); under=np.clip(-g[...,1],0,1)
    crust=np.array([66,54,62.])*(.34+lit[...,None]*1.45+sky[...,None]*.22)*(1+rough[...,None]*.16)
    spike=(q[...,1]>.72)&(q[...,2]<.12); crust=np.where(spike[...,None],np.array([54,44,78.])*(.3+lit[...,None]*1.9)+(lit[...,None]>.86)*70,crust)
    heat=np.clip(1-k/(.10*glow),0,1)*np.where(spike,.25,1); low=np.clip((-.15-q[...,1])/.9,0,1); heat=np.clip(heat*(1.0+low*.6),0,1); mouth=np.clip(1-np.abs(m)/.03,0,1)*(q[...,2]>hd[2]-.05)*(q[...,1]<hd[1]+.12); inm=(m<.02); heat=np.maximum(heat,mouth*.95); heat=np.where(inm,.78+.25*np.clip(-m*8,0,1),heat)
    for sx in (-1,1): r=np.linalg.norm((q-(hd+np.array([sx*.15,.115,.25])))*[1,1.5,1],axis=-1); heat=np.maximum(heat,np.where(r<.072,1.3,np.where(r<.135,-1,0))); crust=np.where(((r>=.072)&(r<.15))[...,None],crust*.35,crust)
    ramp=np.array([[70,16,12],[150,36,8],[228,88,12],[252,168,40],[255,232,132],[255,255,232]],float); at=np.linspace(0,1.2,6); h=np.clip(heat,0,1.2); fire=np.stack([np.interp(h,at,ramp[:,i]) for i in range(3)],-1); mix=np.clip(heat*2.2,0,1)[...,None]
    c=crust*(1-mix)+fire*mix; c+=np.array([120,40,8.])*(under*.42*glow+low*.16)[...,None]; c=c*(1-flash)+255*flash; return np.clip(c,0,255)*hit[...,None],hit
def small(c,hit,size=64):
    f=N//size; a=hit.reshape(size,f,size,f).mean((1,3)); im=(c.reshape(size,f,size,f,3).sum((1,3)))/np.maximum(hit.reshape(size,f,size,f).sum((1,3)),1)[...,None]; o=np.zeros((size,size,4),np.uint8); on=a>.45
    from scipy.ndimage import gaussian_filter as gf
    s=np.stack([gf(im[...,i],.8) for i in range(3)],-1); im=np.clip(im+(im-s)*.5,0,255); o[on,:3]=im[on]; o[on,3]=255; return o
F,B=np.pi*.20,np.pi*1.18
def P(**k): return Pose(**k)
POSES=[(P(),0),(P(swell=.02,sink=.02,la=(0,-.03,0),ra=(0,-.03,0)),0),(P(swell=.035,sink=.035,la=(.03,-.05,0),ra=(.03,-.05,0),jaw=.16),0),
 (P(lean=-.12,sink=.10,ra=(.25,.78,-.1),la=(.1,.1,.2),jaw=.22),0),(P(lean=.34,ra=(-.3,-.05,.75),la=(.2,.1,-.1),jaw=.30),0),(P(lean=-.20,la=(.3,.70,.1),ra=(.3,.70,.1),jaw=.42,sink=.06),.0),(P(lean=.20,la=(-.1,.35,.7),ra=(-.35,.30,.7),jaw=.46),0),(P(lean=-.26,la=(.35,.2,-.3),ra=(.35,.25,-.3),jaw=.30,side=-.10),0)]
def sheet():
    out=[]
    for n,sx,g in ((0,0,1.),(2,0,1.15),(3,0,1.),(4,0,1.2),(6,0,1.3),(5,0,1.45),(7,0,.8)):
        for yaw in (F,B): out.append(small(*draw(POSES[n][0],yaw,g)))
    return np.stack(out)
def write():
    import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent)); import namaris_four as N_
    pal=Image.open(N_.MON/'nemesis.png').getpalette(); f=sheet(); low=max(int(np.nonzero(q[...,3].any(1))[0].max()) for q in f[:4]); f=np.stack([np.roll(q,61-low,0) for q in f])
    rgb=f.reshape(-1,64,4).copy(); rgb[...,:3]=rgb[...,:3]//12*12; o=Image.fromarray(N_.paletted(rgb,pal).astype('uint8'),'P'); o.putpalette(pal); o.save(N_.MON/'cinderback.png')
if __name__=='__main__':
    import sys
    if sys.argv[1:]==['write']: write(); sys.exit()
    o=Image.new('RGB',(64*4*4,64*4*2),(52,48,76))
    for i,(k,yaw) in enumerate(((0,F),(3,F),(4,F),(6,F),(0,B),(4,B),(5,F),(7,F))):
        im=Image.fromarray(small(*draw(POSES[k][0],yaw,1.25 if k in(5,6) else 1.))).resize((256,256),0); o.paste(im,(i%4*256,i//4*256),im)
    o.save('/tmp/lava/look.png')
