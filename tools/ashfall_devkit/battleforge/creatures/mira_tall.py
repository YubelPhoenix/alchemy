"""Mira at a grown woman's height (the author, 25 December 2026: "mira definitely needs to be adjusted because she is short. you will probably need to redraw her"). Made as Vaelen was: a whole woman of the
games' own (Karst), a whole head of heads.py; and everything that makes her Mira is from his pictures: colours, the long hair and its side tail, the green piece in it, white top, belt, wine boots,
grey gloves, thin red-lined sword, held out to her side.      mira_tall.py SHEET.png"""
import sys,os; sys.path.insert(0,os.path.dirname(__file__)); from palettes import *; import swordswoman as SW, heads as HD, mira as MI, leda as LE, guards as G
VV.R.update(mhair=[(112,56,56),(176,112,56),(248,224,112),(248,248,176)],mwine=[(56,0,0),(112,0,56),(176,0,56),(224,112,112)],mtop=[(112,56,112),(176,176,224),(224,224,248),(255,255,255)],mbelt=[(56,56,112),(112,112,176),(176,176,176),(224,224,224)],
 mglove=[(24,24,24),(56,56,56),(96,96,96),(152,152,152)],mskin=[(112,56,56),(224,176,176),(248,200,160),(248,224,176)],eyem=[(56,0,24),(176,0,56),(224,112,176),(248,224,224)])
def head(style,x0,y0):
    old={k:VV.R[k] for k in('silver','iris','skin')}; VV.R.update(silver=VV.R['mhair'],iris=VV.R['eyem'],skin=VV.R['mskin'])
    try: return HD.draw(style,x0,y0)
    finally: VV.R.update(old)
def his(n,x0,y0,x1,y1,test=lambda c:True,back=False):
    """a piece of his own picture, on the battle palette"""
    a=MI.raw(n); a=a[:,::-1] if back else a; q=MI.battle(a)[y0:y1+1,x0:x1+1].copy(); s=a[y0:y1+1,x0:x1+1]
    for y,x in zip(*np.nonzero(q)):
        if not test(tuple(int(v) for v in s[y,x,:3])): q[y,x]=0
    return q
def lay(o,q,x,y):
    for j,i in zip(*np.nonzero(q)):
        if 0<=y+j<64 and 0<=x+i<64: o[y+j,x+i]=q[j,i]
    return o
def locks(points,y0,seed=0.):
    """long hair in strands: points are (row, middle, half width) down its length"""
    a=np.zeros((64,64),'uint8'); r,m,w=zip(*points)
    for y in range(r[0],r[-1]+1):
        mid,half=np.interp(y,r,m),np.interp(y,r,w)
        for x in range(64):
            u=(x-mid)/max(.5,half)
            if abs(u)>1: continue
            v=.56+.40*np.sin(u*6.6+seed+.10*(y-y0))-.18*abs(u)-.08*(y-r[0])/(r[-1]-r[0]); a[y,x]=(45,52,95,102,144)[int(np.clip(np.digitize(v,(.16,.36,.56,.78)),0,4))] if abs(u)*half<half-.7 else 45
    return a
green=lambda c:c[1]>c[0]+8 and c[1]>=c[2]
hairy=lambda c:MI.kind(c)=='hair'
def rapier(guard,tip,pommel):
    """his thin sword: white edge, red line, dark hilt"""
    a=np.zeros((64,64),'uint8'); g=np.array(guard,float); t=np.array(tip,float); L=np.hypot(*(t-g)); u=(t-g)/L; n=np.array((-u[1],u[0])); n=n if n[1]>0 else -n; e=(np.array(pommel)-g)@u
    for y in range(64):
        for x in range(64):
            v=np.array((x,y))-g; s=v@u; w=v@n
            if 0<=s<=L and -1.05<=w<=1.05*(1 if s<L-2 else .5): a[y,x]=180 if w<-.25 else 46 if w<.45 and s>4 else 14
            elif e<=s<0 and abs(w)<=.8: a[y,x]=13 if int(s)%2 else 219
            if abs(s+.4)<=.8 and abs(w)<=2.8: a[y,x]=130 if abs(w)<1.4 else 220
    return a
def kind(k):
    def f(x,y,h,s,v):
        q=G.karst(x,y,h,s,v)
        if y>=47: return 'far' if x<37+(y-48)*.18 and k==10 else 'boot'
        if q=='skin' and y>=42: return 'skin'
        if y<35: return 'top' if 30<=x<=40 else 'sleeve'
        if y<39: return 'belt' if 27<=x<=42 else 'glove'
        return 'skirt' if 28<=x<=43 else 'glove'
    return f
CLOTH=dict(top=('mtop',.95,34),sleeve=('mwine',1.0,50),belt=('mbelt',1.0,60),skirt=('mwine',1.1,30),glove=('mglove',1.1,40),skin=('mskin',.7,84),boot=('mwine',1.05,60),far=('mwine',.8,14))
# her own bangs, over heads.py's: swept to one side, a lock down each cheek
BANGS="""
.....34443......
...3444344433...
..344344344323..
.34443443443233.
.34434433443223.
344344323443323.
344234323344232.
34323.2.3344322.
2432....2334322.
243......233232.
242.......2323..
232.......2322..
.232......232...
.12.......221...
..1........2....
"""
TON={'1':45,'2':52,'3':102,'4':144}
def bangs(o,x0,y0):
    for y,row in enumerate(BANGS.split()):
        for x,c in enumerate(row):
            if c in TON and 0<=x0+x<64: o[y0+y,x0+x]=TON[c]
    return o
def shade(b,x0,y0,x1,y1):
    """her white top: light from the left, lilac underneath, a seam at the collar"""
    for y in range(y0,y1+1):
        for x in range(x0,x1+1):
            if not b[y,x]: continue
            u=(x-x0)/(x1-x0); t=(y-y0)/(y1-y0); l=1.05-.42*u-.52*max(0,t-.45)-.25*np.exp(-((u-.52)/.09)**2)*(t>.15); b[y,x]=(81,124,166,209,15)[int(np.clip(np.digitize(l,(.18,.34,.56,.74)),0,4))]
    for y in range(y0+5,y1+1): b[y,x0]=b[y,x1]=81                     # in at the waist
    for y in range(y1-1,y1+1): b[y,x0+1]=124; b[y,x1-1]=81
    b[y0,x0+2:x1-1]=124; return b
def front():
    a=G.blank(sp('sword_maiden',10),(24,0,47,25),[(8,8),(25,8),(25,24),(21,24),(8,22)],[(21,16),(27,16),(27,34),(24,34),(21,26)]); a=SW.cut_(a,[(41,24),(63,24),(63,50),(44,50),(43,36)])
    b=shade(G.dress(a,kind(10),CLOTH,.6),30,26,40,34); b[36:38,34:36]=102   # the buckle
    tail=his('idle',42,14,57,34,hairy); o=locks([(14,37,5),(22,40,6),(32,43,6.5),(42,45,4.6),(49,47,1)],14,.6); lay(o,tail,43,20)
    o=stack(o,rapier((24,37),(4,14),(27,41)),b,head(HD.PART+HD.EYES+HD.JAW,27,9)); return lay(bangs(o,26,8),his('idle',40,0,48,9,green),36,6)
def back():
    a=sp('sword_maiden',11)
    for q in SW.S[11][0]+[[(28,0),(50,0),(50,25),(28,25)],[(44,14),(63,14),(63,34),(50,38),(46,37)],[(8,20),(27,20),(27,50),(8,50)]]: a=SW.cut_(a,q)
    def f(x,y,h,s,v):
        if y>=47: return 'boot' if not(G.karst(x,y,h,s,v)=='skin' and y<50) else 'skin'
        return 'top' if y<35 else 'belt' if y<39 else 'skirt' if x<43 else 'glove'
    b=G.dress(a,f,CLOTH,.6)
    tail=his('idle',42,14,57,34,hairy)[:,::-1]; o=np.zeros((64,64),'uint8'); lay(o,tail,17,21)
    h=locks([(9,36,4),(11,36,6.5),(14,36,7.8),(20,36,7.6),(25,35.4,6.4),(32,34,8),(40,31.5,7.4),(47,29,4.6),(52,27.5,1)],9,.9)
    for y in range(9,18):                                            # over the crown the strands run out from the parting, with one band of light
        for x in range(64):
            if not h[y,x] or h[y,x]==45 and (x<30 or x>41) : continue
            f_=np.arctan2(x-36,(y-5)*.9); v=.5+.34*np.sin(f_*7.5+.4)+.34*np.exp(-((y-12.5)/1.5)**2)*(abs(x-34.5)<5)-.12*(x>40); h[y,x]=(52,95,102,144)[int(np.clip(np.digitize(v,(.24,.48,.80)),0,3))]
    o=stack(o,rapier((45,38),(63,17),(42,42)),b,h); return lay(o,his('idle',40,0,48,9,green)[:,::-1],27,7)
if __name__=='__main__':
    z=7; o=Image.new('RGB',(5*450,480),(70,62,96)); d=ImageDraw.Draw(o); f=ImageFont.load_default(24)
    for i,(t,a) in enumerate((('Mira, redrawn',front()),('from behind',back()),('your original',MI.pose('idle')),('Vaelen',sp('vaelen',0)),('Leda',LE.frame(LE.idle(),9)))): show(o,a,i*450,30,z); d.text((i*450+110,2),t,fill='white',font=f); [d.text((i*450+q*z,470),str(q),fill='white') for q in range(0,64,8)]; [d.text((i*450,30+q*z),str(q),fill='white') for q in range(0,64,8)]
    o.save(sys.argv[1])
