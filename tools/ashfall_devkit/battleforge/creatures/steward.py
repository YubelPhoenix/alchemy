"""The steward of Varethia, a human woman (the author, 23 December): the Siren's frames without horns, ears or tail, in a court robe, a dress and gloves, with a sword of office.
Her sword is Veyra's kind (swordswoman.sword); nothing of Karst's figure is in her."""
import sys; sys.path.insert(0,__import__('os').path.dirname(__file__)); from palettes import *; import swordswoman as SW, heads as HD
STYLE='swept'
VV.R.update(silver=[(32,28,48),(80,80,112),(136,140,176),(216,220,240)],skin=[(96,56,56),(176,120,104),(232,184,152),(255,232,208)],robe=[(16,8,32),(48,24,80),(88,48,136),(144,104,192)],wine=[(32,4,16),(96,16,40),(160,40,64),(232,136,136)],hem=[(16,8,20),(56,16,36),(104,28,52),(160,72,88)],boot=[(8,8,16),(32,24,40),(68,52,76),(120,104,136)])
P=lambda *v:list(zip(v[::2],v[1::2]))
# what goes (horns, ears, tail), the hair on her head (a box), the sword's guard and tip; FAR: the blade is on the far side of her
F={0:([P(0,0,24,0,24,16,26,19,23,20,16,16),P(38,0,63,0,63,20,37,20,37,12),P(0,54,25,54,25,63,0,63)],(24,8,38,23),(17,48),(2,62)),
 1:([P(0,0,26,0,27,12,27,25,18,25),P(38,0,63,0,63,20,40,20,40,12,37,10),P(46,57,63,57,63,63,46,63),P(24,60,29,60,29,63,24,63)],(26,8,41,22),(50,46),(62,62)),
 2:([P(0,0,23,0,23,14,26,20,16,20),P(37,0,63,0,63,15,39,16,37,12),P(0,52,24,52,24,63,0,63)],(23,8,38,23),(16,47),(1,61)),
 3:([P(0,0,25,0,28,10,28,14,20,17,12,14),P(40,14,44,14,44,20,40,20),P(41,56,63,56,63,63,41,63)],(24,9,41,22),(49,45),(62,61)),
 4:([P(0,0,23,0,24,14,26,20,16,20),P(37,0,63,0,63,14,39,15,37,12),P(0,52,24,52,24,63,0,63)],(23,8,38,23),(16,47),(1,61)),
 5:([P(0,0,25,0,28,10,28,14,20,17,12,14),P(40,14,44,14,44,20,40,20),P(41,56,63,56,63,63,41,63)],(24,9,41,22),(49,45),(62,61)),
 6:([P(38,19,42,19,42,22,38,24),P(51,20,63,20,63,30,52,28),P(33,25,38,25,40,33,33,33),P(6,42,24,44,24,46,30,46,30,48,6,46)],(38,21,52,34),(53,40),(63,29)),
 7:([P(0,18,10,20,12,28,12,34,0,30),P(15,17,19,17,19,21,15,21),P(22,23,25,23,25,27,22,27),P(63,33,63,40,46,48,32,48,32,44,46,44)],(10,20,24,32),(9,40),(0,26)),
 8:([P(16,16,21,16,25,23,20,24,16,20),P(33,0,63,0,63,14,35,16,34,10),P(16,8,21,8,21,16,18,16)],(20,9,36,22),(14,37),(1,54)),
 9:([P(16,0,28,0,30,12,30,22,26,18),P(43,14,47,14,47,20,43,20),P(33,35,48,33,63,36,63,50,48,50,46,37,34,41)],(28,9,44,23),(24,24),(8,12)),
 10:([P(18,0,26,0,28,14,29,20,22,20),P(41,0,63,0,63,18,41,19,40,12),P(0,54,24,54,24,63,0,63)],(27,10,41,23),(40,36),(60,24)),
 11:([P(0,0,21,0,23,12,24,22,10,20),P(36,14,42,14,42,20,36,20),P(41,55,63,55,63,63,41,63)],(22,10,38,23),(24,36),(4,24)),
 12:([P(20,0,27,0,27,14,30,20,22,20),P(40,0,63,0,63,14,41,16,39,11),P(0,54,22,54,22,63,0,63)],(27,9,41,23),(45,24),(60,4)),
 13:([P(0,0,20,0,23,10,24,16,10,14),P(36,14,40,14,40,20,36,20),P(33,5,36,5,36,11,33,11),P(42,54,63,54,63,63,42,63)],(21,10,37,22),(16,23),(3,4)),
 14:([P(20,0,27,0,27,14,30,20,22,20),P(40,0,63,0,63,14,41,16,39,11),P(0,54,22,54,22,63,0,63)],(27,9,41,23),(45,24),(60,4)),
 15:([P(0,0,20,0,22,10,23,16,10,14),P(35,14,40,14,40,21,35,21),P(32,5,35,5,35,11,32,11),P(40,54,63,54,63,63,40,63)],(20,10,36,22),(15,23),(3,4)),
 16:([P(20,0,28,0,28,12,31,20,22,20),P(43,0,63,0,63,17,44,18,42,12)],(28,10,43,23),(45,21),(60,3)),
 17:([P(0,0,20,0,21,11,22,18,14,16,6,16),P(35,13,40,13,40,20,35,20),P(35,39,50,44,50,54,40,54,34,46)],(20,9,38,22),(17,19),(3,2))}
FAR={1,3,5}; FALL={6,7,8,9,16,17}
def body(k):
    er,(x0,y0,x1,y1),g,t=F[k]; a=sp('siren',k)
    for q in er: a=SW.cut_(a,q)
    robe=set()
    def f(x,y,h,s,v,l):
        cx=(x0+x1)/2; head=y0<=y<=y1 and x0<=x<=x1 or y1<y<=y1+7 and abs(x-cx)<(y1+8-y)*.9
        if k%2==0 and y0+8<=y<=y1 and x0+4<=x<=x1-3 and h>=60 and s>60: return 'boot',60                 # her eyes
        if (h<34 and s>90) or (h<40 and v<70 and s>60):                 # her long hair: silver on the head, below it a robe
            if not head: robe.add((x,y))
            return ('silver',l*1.15+10) if head else ('robe',l*.85+34)
        if 34<=h<60 and s>90 and v>90:
            if not head: robe.add((x,y))
            return ('silver',l*.8+40) if head else ('robe',l*.5+90)
        if 60<=h<135 and s>22: return 'wine',l*.92
        if 130<=h<=215 and s>70: return 'boot',l*1.05+12
        if s<60 and v>120 and k not in FALL and 39<=y<=46: return 'hem',l*.62      # the dress reaches her knee
        if s<60 and v>120 and k in(8,9,16) and y>=(31 if k<16 else 37): return 'hem',l*.62
        if k in(6,7) and s<60 and v>120 and y>=46: return 'hem',l*.62
        if s<60 and v>90 and (k==8 and x>44 or k==9 and x<20 or k==17 and y>38): return 'boot',l*.8
        if s<60 and v>90: return 'skin',l*.98+6
        return None
    b=HD.head(recol(a,f),k,STYLE) if k in HD.AT else recol(a,f); return HD.tidy(HD.cloth(b,robe) if STYLE=='swept' else HD.clean(b,k))
ROBE=None
def part(a,keep):
    o=a.copy()
    for y,x in zip(*np.nonzero(a)):
        if not keep(x,y,int(a[y,x])): o[y,x]=0
    return o
def move(a,dx,dy):
    o=np.zeros_like(a); y,x=np.nonzero(a); y2,x2=y+dy,x+dx; m=(y2>=0)&(y2<64)&(x2>=0)&(x2<64); o[y2[m],x2[m]]=a[y[m],x[m]]; return o
def trail(dx,dy):
    """the robe, hung from her shoulders and dragged out behind her by the step (seen from the front, she goes to the right)"""
    a=np.zeros((64,64),'uint8')
    for y in range(22+dy,58):
        t=(y-22-dy)/(35-dy); L=27+dx-19*t**1.25; R=36+dx-13*t**1.5; hem=54-4*abs(np.sin((L+y)*.6))
        for x in range(int(round(L)),int(round(R))+1):
            u=(x-L)/max(1,R-L)
            if y>hem-6*u: continue
            l=(112+42*np.sin(u*7+t*2.6)-22*t) if STYLE=='swept' else 120+80*np.sin(u*9.5+t*2.6)-34*t; a[y,x]=rc('robe',l*.4 if x in(int(round(L)),int(round(R))) else l)
    return a
def lunge(front,k,dx,dy):
    """feet apart and robe flying (frame 16, or 17 from behind) under the upper body of frame k, leaning into the blow"""
    global ROBE
    if ROBE is None: ROBE={rc('robe',l) for l in range(0,256,3)}
    low,up=body(16 if front else 17),body(k)
    legs=part(low,lambda x,y,c:y>=(38 if front else 39) and 18<=x<=48)
    top=part(up,lambda x,y,c:y<=(41 if front else 42) and not (c in ROBE and y>=24 and (x<=30 if front else x>=35)))
    if front: return stack(trail(dx,dy),legs,move(top,dx,dy))
    grey={rc('silver',l) for l in range(0,256,3)}; hair=part(up,lambda x,y,c:c in grey and y<=31 and x>=22)
    return stack(legs,move(top,dx,dy),trail(-dx,dy)[:,::-1],move(hair,dx,dy))
def sweep(cx,cy,r,a0,a1,left=False,wide=7):
    """the path of the blade: a bright crescent, thinner and fainter the longer ago it passed"""
    a=np.zeros((64,64),'uint8')
    for y in range(64):
        for x in range(64):
            q=np.degrees(np.arctan2(y-cy,(cx-x) if left else (x-cx))); d=np.hypot(x-cx,y-cy)
            if not a0<=q<=a1: continue
            t=(q-a0)/(a1-a0); w=wide*t**.8
            if r-w<=d<=r and (t>.45 or (x+y)%2==0 or d>r-1.2): a[y,x]=rc('blade',255 if d>r-1.6 else 215 if d>r-w*.6 else 150)
    return a
def steel(g,t):
    n=np.hypot(t[0]-g[0],t[1]-g[1]); return SW.sword(g,t,(g[0]-(t[0]-g[0])*4.5/n,g[1]-(t[1]-g[1])*4.5/n))
def hurt(k):
    """thrown back by a blow (16, 17): the Siren's hair stood out like wings here, and she is human"""
    global ROBE
    if ROBE is None: ROBE={rc('robe',l) for l in range(0,256,3)}
    f=k==16; b=body(k); out=part(b,lambda x,y,c:not (y<40 and (x<=27 if f else x>=36))); 
    return stack(trail(0,0),out) if f else stack(out,part(trail(0,0)[:,::-1],lambda x,y,c:x>=32 and y>=26))
def strike(k):
    """6 drawn back over her head, 18 the blade coming through, 8 the end of the blow; odd ones from behind"""
    f=k%2==0; m=lambda x:x if f else 62-x; n=k-(0 if f else 1)
    if n==6: b=lunge(f,12 if f else 13,-2,1); return stack(steel((m(43),24),(m(20),2)),b)
    if n==18: b=lunge(f,12 if f else 13,2,2); return stack(b,steel((m(47),27),(m(63),29)))
    b=lunge(f,10 if f else 11,4 if f else -4,2); return stack(b,steel((m(44),39),(m(57),56)))
FRAMES=20
def steward(k):
    if k in(2,3,4,5):
        n,b=k//2,k%2; g,t=F[b][2:]; body_=HD.alive(HD.chin(body(b),b),n,{rc('robe',l) for l in range(256)},{rc('boot',l) for l in range(256)},whole=b==1); up=n-1; w=steel((g[0],g[1]-up),(t[0]+(up if not b else -up),t[1]-up)); return stack(w,body_) if b in FAR else stack(body_,w)
    if k in(6,7,8,9,18,19): return strike(k)
    g,t=F[k][2:]; b,w=hurt(k) if k in(16,17) else HD.chin(body(k),k),steel(g,t); return stack(w,b) if k in FAR else stack(b,w)
if __name__=='__main__':
    z=5; o=Image.new('RGB',(6*325,4*330),(70,62,96)); d=ImageDraw.Draw(o)
    for k in range(FRAMES): show(o,steward(k),k%6*325,k//6*330,z); d.text((k%6*325+4,k//6*330+4),str(k),fill='yellow')
    o.save(sys.argv[1])
