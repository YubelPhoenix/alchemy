"""Archon Vaelen, the final enemy of Nereth: a woman in white and gold with a sword of light (the author, 23 December).
Made as the steward was (steward.py: the Siren's figure, human, with her own sword attack), then set apart from her: her hair is long and
loose where the steward wears a robe, her gown reaches the ground, she wears a crown of rays, and her blade is lit.
In the game her front frames stand one dot further right than here: at nine tenths, Menardi's size, the engine skips every tenth column, and it had been the middle ray and the light in her eye."""
import sys; sys.path.insert(0,__import__('os').path.dirname(__file__)); import steward as T; from steward import *
SUN=[(112,72,24),(200,144,56),(248,216,128),(255,252,224)]; IVORY=[(88,72,112),(168,152,184),(232,224,232),(255,255,255)]; GOLD=[(88,48,16),(176,112,32),(240,192,72),(255,248,184)]
LIGHT=[(200,128,40),(248,200,96),(255,244,176),(255,255,255)]
NEW=dict(silver=SUN,robe=SUN,wine=IVORY,hem=IVORY,boot=IVORY,blade=LIGHT,skin=[(112,72,56),(184,128,104),(248,216,176),(255,240,216)],iris=[(0,24,80),(32,88,200),(112,176,248),(208,232,255)])
class dressed:
    """her colours, for as long as one of her frames is being made; the steward keeps her own"""
    def __enter__(s): s.old={k:VV.R.get(k) for k in NEW}; VV.R.update(NEW); T.ROBE=None; T.STYLE='part'
    def __exit__(s,*a): VV.R.update(s.old); T.ROBE=None; T.STYLE='swept'
def gown(xl,xr,hl,hr,y0=39,y1=61,ph=0):
    """from the belt to the ground, in long folds, gold at the belt and the hem"""
    a=np.zeros((64,64),'uint8')
    for y in range(y0,y1+1):
        t=(y-y0)/(y1-y0); e=t**.8; low=lambda u:y1-2.6*abs(u-.5)**1.5*2; L=xl+(hl-xl)*e; R=xr+(hr-xr)*e
        for x in range(int(round(L)),int(round(R))+1):
            u=(x-L)/max(1,R-L); l=178+62*np.sin(u*11+t*1.6+ph*t)-46*abs(u-.42)-18*t
            if y<=y0+1: a[y,x]=rc('gold2',215-70*abs(u-.4)); continue
            if y>low(u): continue
            if y>=low(u)-1.4-(int(x)%5==0): a[y,x]=rc('gold2',190-60*abs(u-.4)); continue
            a[y,x]=rc('wine',l*.5 if x in(int(round(L)),int(round(R))) else l)
    return a
def crown(cx,y):
    a=np.zeros((64,64),'uint8')
    for dx,h in ((-5,2),(-3,3),(0,6),(3,3),(5,2)):
        for k in range(h+1):
            if 0<=y-k<64: a[y-k,int(cx+dx)]=rc('gold2',250 if k>=h-1 else 190)
    for dx in range(-6,7):
        yy=y+1+(abs(dx)>4); a[min(63,yy),int(cx+dx)]=rc('gold2',170-8*abs(dx))
    return a
#        waist        hem       crown (centre, top of the brow)
G={0:(26,36,20,43,31,10),2:(26,36,20,43,31,10),4:(26,36,20,43,31,10),1:(27,38,22,46,34,10),3:(27,37,22,46,34,10),5:(27,37,22,46,34,10),10:(27,37,21,43,34,11),11:(25,33,20,41,30,12),
   12:(28,38,22,45,34,11),14:(28,38,22,45,34,11),13:(24,34,18,41,29,11),15:(24,34,18,41,29,11),16:(27,38,20,46,36,10),17:(24,36,17,44,30,10),
   6:(25,36,17,45,32,12),18:(28,39,18,47,36,13),8:(30,41,18,48,38,13),7:(26,37,18,46,31,12),19:(23,34,16,45,27,13),9:(20,31,14,45,26,13)}
def longer(g,t,f=1.18):
    for k in np.linspace(f,1,8):
        q=(g[0]+(t[0]-g[0])*k,g[1]+(t[1]-g[1])*k)
        if 0<=q[0]<=63 and 0<=q[1]<=63: return q
    return t
def seat(k):
    """where the crown sits: on the head heads.py gives this frame, moved as the blow moves it"""
    b,dx,dy={6:(12,-2,1),7:(13,-2,1),18:(12,2,2),19:(13,2,2),8:(10,4,2),9:(11,-4,2),20:(12,2,1),21:(13,-2,1)}.get(k,(k,0,0))
    x,y=T.HD.AT[b]; return x+dx+6,y+dy+2
def flown(front):
    """20, 21: in the air, the blade over her head in both hands, the gown and her hair streaming out behind, one foot under the hem"""
    m=(lambda x:x) if front else (lambda x:62-x); hairs={rc('robe',l) for l in range(0,256,3)}
    grey={rc('silver',l) for l in range(0,256,3)}
    top=T.move(part(body(12 if front else 13),lambda x,y,c:y<=(40 if front else 41) and not (c in hairs and y>=24 and (x<=30 if front else x>=35))),2 if front else -2,1)
    a=np.zeros((64,64),'uint8')                                                    # the gown, swept back and to the left as she goes right
    for i in range(0,241):
        t=i/240; cx,cy=33.5-17*t**1.3,41+15*t**.8; w=5.5+5.5*t**.8; nx,ny=1-.35*t,.75*t
        for j in range(-60,61):
            u=j/60; x,y=cx+nx*w*u,cy+ny*w*u*.9
            if t>.93+.06*np.sin(u*9): continue
            X,Y=int(round(m(x))),int(round(y))
            if not(0<=X<64 and 0<=Y<64): continue
            l=182+58*np.sin(u*6+t*2)-34*abs(u+.2)-22*t
            a[Y,X]=rc('gold2',215-60*abs(u)) if t<.035 or t>.85 else rc('wine',l*.55 if abs(u)>.95 else l)
    h=np.zeros((64,64),'uint8')                                                    # her hair, three long locks behind her
    for lock,(dy,ln) in enumerate(((-1,20),(4,25),(9,21))):
        for i in range(0,181):
            t=i/180; x=31-ln*t; y=21+dy*(.5+t)+4*t+1.8*np.sin(t*5+lock); w=3.4*(1-t)**.6+.4
            for j in range(-6,7):
                X,Y=int(round(m(x))),int(round(y+w*j/6))
                if 0<=X<64 and 0<=Y<64: h[Y,X]=rc('robe',130+80*np.sin(t*9+j*.6)-30*t)
    foot=np.zeros((64,64),'uint8')
    for x,y,l in ((33,50,200),(34,50,235),(35,50,160),(34,51,235),(35,51,215),(36,51,150),(34,52,235),(35,52,225),(36,52,160),(35,53,235),(36,53,215),(37,53,150),(35,54,235),(36,54,200),(37,54,140),(36,55,235),(37,55,190),(36,56,225),(37,56,170),(37,57,215),(38,57,150),(37,58,200),(38,58,150),(38,59,170)): foot[y,m(x)]=rc('wine',l)
    c=crown(*seat(20 if front else 21)); blade=steel((m(47),24),longer((m(47),24),(m(26),4)))
    o=stack(blade,h,foot,a,top,c) if front else stack(blade,foot,a,top,h,part(top,lambda x,y,c:c in grey and x<=30),c)
    near=lambda y,x:np.count_nonzero(o[max(0,y-2):y+3,max(0,x-2):x+3])
    return part(o,lambda x,y,c:near(y,x)>8 or c not in(1,13,217,218))
def vaelen(k):
    n=k//2 if k in(2,3,4,5) else 0; k=k%2 if n else k
    front=k%2==0
    with dressed():
        if k in(20,21): return flown(front)
        xl,xr,hl,hr=G[k][:4]; g=gown(xl,xr,hl-(n+1)//2*(1 if front else -1),hr-n//2*(1 if front else -1),ph=.55*n); c=crown(*seat(k)); hairs={rc('robe',l) for l in range(0,256,3)}
        if k in(6,7,8,9,18,19):
            m=(lambda x:x) if front else (lambda x:62-x); n=k-(0 if front else 1); up,dx,dy=(12 if n!=8 else 10)+(0 if front else 1),{6:(-2),18:2,8:4}[n],{6:1}.get(n,2)
            b=T.lunge(front,up,dx if front or n==6 else -dx if n==8 else 2,dy)
            if front: b=stack(b,part(g,lambda x,y,c:y>=39+dy))
            else: b=stack(b,part(g,lambda x,y,c:y>=39+dy),part(b,lambda x,y,c:c in hairs and x>=30))
            b=stack(b,c)
            if n==6: return stack(steel((m(43),24),longer((m(43),24),(m(20),2))),b)
            if n==18: return stack(b,steel((m(47),27),(m(63),29)))
            return stack(b,steel((m(44),39),(m(59),59)))
        t0,t1=F[k][2:]; b=T.hurt(k) if k in(16,17) else T.HD.chin(body(k),k); up=max(0,n-1); w=steel((t0[0],t0[1]-up),longer((t0[0],t0[1]-up),(t1[0]+(up if front else -up),t1[1]-up)))
        if front: b=stack(b,g,part(body(k),lambda x,y,c:x<xl-3 and y>=39 and k in(0,2,4)),c); return stack(live(b,n,hairs),w)
        b=stack(b,g,part(b,lambda x,y,c:c in hairs),c); b=live(b,n,hairs); return stack(w,b) if k in T.FAR else stack(b,w)
def live(b,n,hairs): return T.HD.alive(b,n,whole=True)
FRAMES=22
if __name__=='__main__':
    z=5; o=Image.new('RGB',(6*325,4*330),(70,62,96)); d=ImageDraw.Draw(o)
    for k in range(FRAMES): show(o,vaelen(k),k%6*325,k//6*330,z); d.text((k%6*325+4,k//6*330+4),str(k),fill='yellow')
    o.save(sys.argv[1])
