"""Shared colour ramps and layer tools for repainting real battle sprites on the battle palette."""
import sys; sys.path.insert(0,__import__('os').path.dirname(__file__))
from parts import *; import variants as VV
from PIL import ImageFont
VV.R.update(oldgold=[(32,20,24),(96,64,40),(160,120,64),(232,208,136)],royal=[(20,10,36),(52,26,80),(96,56,128),(152,112,176)],bonec=[(48,36,48),(120,100,100),(200,180,152),(248,240,216)],
 fur=[(48,40,64),(120,108,132),(192,180,196),(248,244,248)],flesh=[(80,56,72),(152,104,120),(208,160,168),(248,216,216)],leather=[(24,16,24),(64,44,48),(112,80,72),(168,136,112)],steel=[(24,24,40),(72,76,96),(136,144,160),(216,224,232)],
 stone=[(40,36,56),(104,100,124),(168,164,184),(236,236,244)],cry=[(24,40,80),(64,120,168),(144,208,224),(240,255,255)],membrane=[(56,28,56),(112,64,96),(168,112,136),(224,176,184)])
def near(c): return 1+int(np.argmin(((VV.pal[1:224]-np.array(c))**2*(.3,.59,.11)).sum(1)))
def rc(r,l): return near(VV.ramp(VV.R[r],np.array([cl(l)]))[0])
cl=lambda l:max(0,min(255,l))
def recol(a,f):
    """f(x,y,h,s,v,l) -> (ramp, light) or None"""
    o=a.copy()
    for y,x in zip(*np.nonzero(a)):
        i=a[y,x]
        if i>223: continue
        h,s,v=VV.PH[i]; c=VV.pal[i]; l=.3*c[0]+.59*c[1]+.11*c[2]; q=f(x,y,h,s,v,l*.55+v*.45)
        if q: o[y,x]=rc(*q)
    return o
rng=np.random.RandomState(4)
def cape(xl,xr,y0,y1,lean,flare,ramp='royal'):
    a=np.zeros((64,64),'uint8'); hem=rng.randint(0,7,40)
    for y in range(y0,64):
        t=(y-y0)/(y1-y0); L=xl-lean*t**1.3; R=xr+flare*t
        for x in range(int(L),int(R)+1):
            if y>y1-hem[int((x-L)//3)%40]-(abs(((x-L)%6)-3)): continue
            u=(x-L)/max(1,R-L); f=np.sin(u*13+t*2.2); l=150+75*f-50*t-(40 if u>.8 else 0)+(35 if t<.12 else 0); edge=x in(int(L),int(R))
            if 0<=x<64: a[y,x]=rc(ramp,l*.45 if edge else l)
    return a
def stack(*L):
    o=np.zeros((64,64),'uint8')
    for l in L: o=np.where(l>0,l,o)
    return o
