import sys; sys.path.insert(0,__import__('os').path.dirname(__file__)); from palettes import *
VV.R.update(gold2=[(72,40,24),(168,104,32),(240,192,64),(255,248,176)],black=[(8,8,16),(28,28,44),(60,60,84),(128,128,160)],blade=[(40,48,72),(120,136,160),(208,224,232),(255,255,255)])
H1=[(45,12),(63,12),(63,40),(51,40),(48,24),(45,20)]; ST=[(10,3),(23,3),(23,11),(10,11)]; SR=[(33,4),(45,4),(45,14),(35,11)]; O=[(43,0),(63,0),(63,14),(47,14),(52,9),(43,5)]
# erase, guard, tip, pommel, hair box (x0,y0,x1,y1); behind=blade drawn behind the body
S={0:([H1],(42,29),(13,46),(48,25),(20,8,42,27)),1:([[(0,16),(14,16),(14,40),(0,40)],[(15,12),(24,12),(23,17),(16,19)]],(18,22),(33,32),(13,18),(20,8,42,29)),
 6:([[(47,44),(63,44),(63,63),(47,63)]],(47,49),(63,59),(43,46),(17,16,38,33)),7:([[(4,50),(21,50),(16,63),(4,63)]],(22,51),(4,62),(26,48),(16,13,36,33)),
 8:([[(7,0),(35,0),(35,14),(7,12)],[(42,19),(48,19),(48,24),(42,24)]],(35,13),(8,1),(41,20),(14,18,32,34)),9:([[(33,0),(63,0),(63,14),(33,20)]],(31,20),(60,1),(26,25),(10,16,26,32)),
 10:([[(8,11),(25,11),(25,24),(21,24),(8,22)]],(25,34),(24,5),(26,40),(26,8,46,25)),11:([[(48,14),(63,14),(63,28),(54,36),(50,34)]],(49,39),(61,11),(46,46),(28,8,50,27)),
 12:([O,ST],(30,7),(61,6),(24,7),(28,8,46,25)),13:([SR,[(0,0),(18,0),(18,4),(8,11),(0,11)]],(22,4),(0,0),(29,6),(18,7,40,26)),
 16:([[(0,24),(14,24),(10,34),(24,42),(24,47),(10,42),(10,55),(0,55)]],(25,45),(3,33),(29,48),(28,8,48,24)),17:([[(50,22),(63,22),(63,56),(58,56),(55,40),(48,46),(50,36)]],(47,47),(61,27),(44,50),(26,10,56,31))}
S[17][0].append([(35,50),(43,50),(43,58),(35,58)])
FACE={0:(27,16,34,27),2:(27,16,34,27),4:(27,16,34,27),6:(23,22,30,32),8:(20,25,27,33),10:(29,14,36,24),12:(30,13,37,23),14:(30,13,37,23)}
for a,b in ((2,0),(4,0),(3,1),(5,1),(14,12),(15,13)): S[b if 0 else a]=S[b]
def sword(guard,tip,pommel):
    a=np.zeros((64,64),'uint8'); g=np.array(guard,float); t=np.array(tip,float); L=np.hypot(*(t-g)); u=(t-g)/L; n=np.array((-u[1],u[0])); n=n if n[1]>0 or (n[1]==0 and n[0]>0) else -n
    for y in range(64):
        for x in range(64):
            v=np.array((x,y))-g; s=v@u; w=v@n
            if 0<=s<=L:
                half=1.5 if s<L-4 else 1.5*(L-s)/4
                if -half<=w<=half+.35: a[y,x]=rc('blade',235 if w<-.3 else 170 if w<.75 else 70)
            pl=(np.array(pommel)-g)@u
            if pl<=s<0 and abs(w)<=.8: a[y,x]=rc('leather',120 if int(s)%2 else 60)
            if abs(s+.3)<=.75 and abs(w)<=3.4: a[y,x]=rc('gold2',200-abs(w)*25)
            if np.hypot(*(np.array((x,y))-np.array(pommel)))<1.3: a[y,x]=rc('gold2',190)
    return a
def look(a,hb,face=None):
    x0,y0,x1,y1=hb
    def f(x,y,h,s,v,l):
        hair=x0<=x<=x1 and y0<=y<=y1
        red=h>205 or h<14
        if face and face[0]<=x<=face[2] and face[1]<=y<=face[3] and (v<95 or s<110): return None
        if hair and red and s>70: return 'gold2',l*1.35+12
        if hair and v<95 and red: return 'gold2',l*1.1
        if s<70 and v>120: return None                         # skin and pale trim
        if 12<=h<45 and v>140 and s<150: return None
        if 130<h<=205: return 'black',l*.95
        if red and s>=70: return 'black',l*.8+(20 if v>200 else 0)
        return None
    return recol(a,f)
def whole(b,hb):
    """no see-through gaps in the crown of her hair: Karst's own art has them, and on fair hair they looked like missing pixels"""
    b=b.copy(); x0,y0,x1,_=hb; gold={rc('gold2',l) for l in range(256)}; is_=lambda y,x:0<=y<64 and 0<=x<64 and int(b[y,x]) in gold
    ys=[y for y in range(y0-3,y0+16) if sum(is_(y,x) for x in range(x0,x1+1))>=2]; top=ys[0]
    for y in range(top,top+7):
        for x in range(x0,x1+1):
            if b[y,x]: continue
            up=any(is_(y-d,x) for d in(1,2,3)); dn=any(is_(y+d,x) for d in(1,2,3)); lf=any(is_(y,x-d) for d in range(1,6)); rt=any(is_(y,x+d) for d in range(1,6))
            if (up and dn) or (lf and rt): b[y,x]=rc('gold2',150)
    row=[x for x in range(x0-2,x1+3) if is_(top+5,x)]; L,R=min(row),max(row)       # and a round crown, not a square one
    for i,d in enumerate((4,2,1)):
        for x in range(x0-3,x1+4):
            if (x<L+d or x>R-d) and is_(top+i,x): b[top+i,x]=0
    return b
VV.R.update(face=[(112,72,56),(184,128,104),(240,200,160),(252,232,208)],third=[(24,24,24),(96,96,96),(144,136,136),(208,200,192)],glow=[(56,0,88),(112,48,176),(176,88,248),(232,208,255)],eye=[(32,16,96),(72,48,168),(128,96,224),(232,224,252)],line=[(8,8,8),(32,20,32),(80,56,64),(160,130,130)])
INKS={'d':('face',100),'s':('face',165),'c':('face',215),'f':('face',248),'l':('line',95),'L':('line',30),'E':('glow',90),'e':('eye',185),'W':('eye',252),'m':('face',120),'D':('eye',30),'h':('third',112),'i':('third',150),'B':('glow',150),'P':('glow',225)}
# her face: the original's was two black bars on grey. No lid over the eyes (the author, 24 December): the pupil and its colour beside it, white under; a chin, and no mouth (the same day)
NEAR='''.cshfcsh
sEDhfEDh
sBDhfBDh
sPDifPDi
.cWcfcWs
.sccccs.
..sccs..
'''
LOW='''cshfcsh
EDhfEDh
BDhfBDh
PDifPDi
cWcfcWs
sccccs.
.sccs..
'''
WHERE={0:(NEAR,26,18),2:(NEAR,26,18),4:(NEAR,26,18),6:(LOW,24,26)}
def face_(b,k):
    if k not in WHERE: return b
    t,x0,y0=WHERE[k]; b=b.copy()
    for y,r in enumerate(t.split()):
        for x,c in enumerate(r):
            if c!='.': b[y0+y,x0+x]=rc(*INKS[c])
    for y in range(y0-4,y0+3):                                               # specks of Karst's own dark in the fringe, beside the eyes
        for x in range(x0-2,x0+9):
            c=t.split()[y-y0][x-x0] if y>=y0 and 0<=x-x0<len(t.split()[0]) else '.'
            if c=='.' and b[y,x] and VV.PH[b[y,x]][2]<100: b[y,x]=rc('gold2',120)
    return b
def woman(k):
    a=sp('sword_maiden',k); er,g,t,p,hb=S[k]
    for poly in er: a=cut_(a,poly)
    w=sword(g,t,p); b=look(a,hb,FACE.get(k))
    b=whole(b,hb); b=face_(b,k)
    if k in(4,5):                                                            # the top of the breath: all of her above the knees, and the sword with her
        u=b.copy(); u[:50]=b[1:51]; b=u; v=np.zeros_like(w); v[:63]=w[1:]; w=v
    return stack(w,b) if k in(1,3,5) else stack(b,w)
def cut_(a,poly):
    a=a.copy(); m=Image.new('L',(64,64)); ImageDraw.Draw(m).polygon(poly,fill=1); a[np.asarray(m)>0]=0; return a
if __name__=='__main__':
    z=5; o=Image.new('RGB',(6*325,3*330),(70,62,96)); d=ImageDraw.Draw(o)
    for k in range(18): show(o,woman(k),k%6*325,k//6*330,z); d.text((k%6*325+4,k//6*330+4),str(k),fill='yellow')
    src=Image.open('games/tla/src/graphics/monster/sword_maiden.png'); im=Image.fromarray(np.vstack([woman(k) for k in range(18)]),'P'); im.putpalette(src.getpalette()); im.save('games/tbs/src/graphics/monster/swordswoman.png'); print(im.size,src.size)
