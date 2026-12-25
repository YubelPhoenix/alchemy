"""Vaelen's guard: four women, all human, all with swords, no two in the same stance (the author, 25 December 2026). Made as Vaelen was, which he likes: one whole woman of the
games' own (Karst or the Siren), a whole head of heads.py laid on her, few colours, soft folds. A first try out of parts of many sprites "looked very bad".      guards.py SHEET.png"""
import sys; sys.path.insert(0,__import__('os').path.dirname(__file__)); from palettes import *; import swordswoman as SW, heads as HD, steward as T
from scipy.ndimage import gaussian_filter, binary_erosion
VV.R.update(face=[(112,72,56),(184,128,104),(248,208,168),(255,240,216)],steel2=[(32,32,56),(96,104,136),(168,176,208),(248,252,255)],azure=[(16,16,56),(32,56,136),(72,120,208),(176,216,255)],night=[(8,8,24),(24,28,56),(48,56,96),(104,120,168)],
 raven=[(16,16,32),(40,40,72),(80,80,128),(160,168,216)],iron=[(48,48,64),(104,104,120),(168,168,184),(240,240,248)],flax=[(96,48,16),(176,104,40),(232,176,80),(255,240,168)],chest=[(48,16,16),(112,48,32),(176,96,56),(240,176,120)],
 violet=[(24,8,48),(72,32,112),(136,80,184),(216,176,248)],crim=[(40,0,16),(120,16,40),(192,48,64),(248,152,144)],pine=[(8,32,32),(24,80,72),(64,144,120),(176,232,200)],cream=[(88,72,104),(168,152,176),(232,224,232),(255,255,255)],
 eyeb=[(0,24,80),(32,88,200),(112,176,248),(208,232,255)],eyeg=[(0,48,32),(32,128,72),(112,208,136),(216,248,224)],eyea=[(72,32,0),(168,88,24),(232,168,72),(255,232,176)],eyev=[(56,0,88),(112,48,176),(176,88,248),(232,208,255)])
SWEPT,PART=HD.SWEPT+HD.EYES+HD.JAWS,HD.PART+HD.EYES+HD.JAW
def head(style,hair,iris,x0,y0):
    old={k:VV.R[k] for k in('silver','iris','skin')}; VV.R.update(silver=VV.R[hair],iris=VV.R[iris],skin=VV.R['face'])
    try: return HD.draw(style,x0,y0)
    finally: VV.R.update(old)
def dress(a,kind,ramps,soft=.7,steps=30):
    """each part of her clothes in one cloth: its light and shade are the sprite's own, evened out, its rim dark"""
    K={}; L=np.zeros((64,64))
    for y,x in zip(*np.nonzero(a)):
        h,s,v=VV.PH[a[y,x]]; c=VV.pal[a[y,x]]; L[y,x]=(.3*c[0]+.59*c[1]+.11*c[2])*.5+v*.5; K[y,x]=kind(x,y,h,s,v)
    for _ in range(2):
        n=dict(K)
        for (y,x),c in K.items():
            q=[K[p] for p in ((y+j,x+i) for j in(-1,0,1) for i in(-1,0,1) if i or j) if p in K]
            if q:
                best=max(set(q),key=q.count)
                if best!=c and q.count(c)<=2 and q.count(best)>=4: n[y,x]=best
        K=n
    o=np.zeros((64,64),'uint8'); on=a>0; rim=on&~binary_erosion(on)
    for n,(ramp,mul,add) in ramps.items():
        m=np.zeros((64,64),bool)
        for p,c in K.items(): m[p]=c==n
        w=gaussian_filter(m.astype(float),soft); l=gaussian_filter(np.where(m,L,0.),soft)/np.maximum(w,1e-6)
        for y,x in zip(*np.nonzero(m)): o[y,x]=rc(ramp,max(0,min(255,round((l[y,x]*mul+add)/steps)*steps))) if not rim[y,x] else rc(ramp,l[y,x]*mul*.45)
    return o
def blank(a,box,*polys):
    a=a.copy(); x0,y0,x1,y1=box; a[y0:y1+1,x0:x1+1]=0
    for p in polys: a=SW.cut_(a,p)
    return a
P=lambda *v:list(zip(v[::2],v[1::2]))
def karst(x,y,h,s,v):
    if (h>205 or h<14) and s>=70: return 'dress'
    if 130<h<=205 and s>60: return 'cape'
    if s<75 and v>120 or 12<=h<48 and v>140 and s<160: return 'skin'
    return 'dark'
def orla():
    """upright, the long sword held up before her"""
    a=blank(sp('sword_maiden',10),(24,0,47,25),P(8,8,25,8,25,24,21,24,8,22),P(21,16,27,16,27,34,24,34,21,26)); a=SW.cut_(a,P(40,24,50,24,50,35,46,35))
    b=dress(a,lambda x,y,h,s,v:'boot' if y>=52 else 'hose' if y>=47 else 'plate' if y<36 and karst(x,y,h,s,v)!='cape' and 27<=x<=40 else 'skirt' if 36<=y<44 and karst(x,y,h,s,v)!='cape' and x>=29 and x<=42 else karst(x,y,h,s,v) if karst(x,y,h,s,v)=='cape' else 'skin' if y>=43 and karst(x,y,h,s,v)=='skin' else 'glove' if x<29 else 'cape',
      dict(plate=('steel2',1.0,62),skirt=('azure',1.0,40),cape=('azure',.8,30),skin=('face',.7,80),glove=('steel2',.9,40),hose=('night',1.,24),boot=('steel2',.8,30)))
    return stack(SW.sword((25,35),(25,2),(26,42)),b,head(SWEPT,'raven','eyeb',26,9))
def seren():
    """low, leaning in, a short blade in each hand"""
    a=blank(sp('sword_maiden',6),(17,14,37,32),P(44,42,63,42,63,63,47,63,47,50,44,50))
    b=dress(a,lambda x,y,h,s,v:'boot' if y>=52 and karst(x,y,h,s,v)!='skin' else 'cape' if karst(x,y,h,s,v)=='cape' else 'skin' if karst(x,y,h,s,v)=='skin' and (y>=44 or x>=34 or x<22) else 'dress' if y<48 and 21<=x<=37 else 'glove' if y<50 else 'boot',
      dict(dress=('violet',1.0,40),cape=('crim',1.0,34),skin=('face',.7,80),glove=('night',1.2,30),boot=('night',1.1,26)))
    return stack(b,SW.sword((45,47),(60,56),(42,45)),SW.sword((19,42),(4,51),(22,40)),head(PART,'flax','eyea',21,17))
def halda():
    """the sword raised over her head, the white knight's shield on her other arm"""
    a=blank(sp('sword_maiden',12),(29,0,46,25),P(0,0,63,0,63,8,0,8),P(48,8,63,8,63,14,48,14))
    b=dress(a,lambda x,y,h,s,v:'boot' if y>=50 else 'skin' if y>=43 and karst(x,y,h,s,v)=='skin' else 'hose' if y>=47 else 'cape' if karst(x,y,h,s,v)=='cape' else 'sleeve' if x<28 else 'plate' if y<37 else 'skirt' if y<45 and x<42 else 'sleeve',
      dict(plate=('steel2',.95,46),skirt=('crim',1.0,30),cape=('crim',.9,24),skin=('face',.7,80),sleeve=('steel2',.9,30),hose=('night',1.,24),boot=('steel2',.75,24)))
    k=sp('white_knight',0); m=np.array([[a_ and np.hypot(x-31,y-37)<=8.7 for x,a_ in enumerate(r)] for y,r in enumerate(k)]); sh=np.where(m,k,0).astype('uint8'); sh=recol(sh,lambda x,y,h,s,v,l:('steel2',l*.85) if np.hypot(x-31,y-37)>6.4 else ('crim',l*.62+(31-x)*7+(37-y)*5)); s2=np.zeros_like(sh); s2[:,14:]=sh[:,:50]
    return stack(SW.sword((28,6),(61,4),(21,7)),b,head(SWEPT,'iron','eyeb',29,9),s2)
def nerys():
    """side on and still, a thin sword upright at her breast"""
    er=T.F[12][0]; a=sp('siren',12)
    for q in er: a=SW.cut_(a,q)
    a=blank(a,(28,0,44,24))
    def f(x,y,h,s,v):
        if h<40 and s>90 or h<60 and v<130 and x<33: return 'hair'
        if 60<=h<135 and s>22: return 'dress'
        if 130<=h<=215 and s>60: return 'boot'
        return 'gown' if 39<=y<=47 else 'skin'
    b=dress(a,f,dict(hair=('chest',1.1,24),dress=('pine',1.0,20),boot=('pine',.8,20),gown=('cream',.8,40),skin=('face',.7,74)),.5)
    g=np.zeros((64,64),'uint8')                                      # her robe goes on down to the ankle, in folds, from her belt
    for y in range(40,58):
        t=(y-40)/17; x0=27.5-3*t; x1=37+2.5*t
        for x in range(int(round(x0)),int(round(x1))+1): u=(x-x0)/(x1-x0); l=170+55*np.sin(u*9+t*1.4)-40*abs(u-.4); g[y,x]=rc('pine',150 if y==40 else 230) if y in(40,57) else rc('cream',l*.5 if x in(int(round(x0)),int(round(x1))) else l)
    thin=SW.sword((43,27),(46,0),(42,33)); return stack(b,g,thin,head(PART,'chest','eyeg',29,9))
ALL=dict(Orla=orla,Halda=halda,Seren=seren,Nerys=nerys)
if __name__=='__main__':
    z=6; f_=ImageFont.load_default(26); o=Image.new('RGB',(5*390,430),(70,62,96)); d=ImageDraw.Draw(o)
    for i,(n,a) in enumerate([(n,HD.tidy(f(),12)) for n,f in ALL.items()]+[('Vaelen, to compare',sp('vaelen',0))]): show(o,a,i*390,40,z); d.text((i*390+110,4),n,fill='white',font=f_)
    o.save(sys.argv[1])
