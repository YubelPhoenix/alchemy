"""Corvus and his Salt-Wardens: The Lost Age's wizard and its gladiator, made into somebody else.
Corvus keeps the robe and every pose; the skull becomes a real head from the same game, the brawler's, gone white (a face drawn by hand did not fit: the author, 23 December), the bones hands, and the skull on the staff the lamp he brings people out by.
The warden keeps the helmet and gets the salt town's grey, and a long rake-spear for the short sword."""
import sys; sys.path.insert(0,__import__('os').path.dirname(__file__)); from palettes import *
from beasts import line
VV.R.update(navy=[(12,14,34),(30,38,84),(62,78,140),(140,156,204)],hair=[(72,72,104),(148,148,176),(208,208,224),(252,252,252)],skin=[(88,48,48),(168,108,88),(224,168,136),(252,216,184)],rust=[(48,20,24),(112,48,40),(176,88,64),(228,156,120)],
 iron=[(16,16,28),(52,52,68),(104,104,124),(176,176,192)],flame=[(168,72,24),(240,152,40),(252,224,96),(255,255,224)],salt=[(40,40,60),(96,96,124),(168,168,192),(240,240,248)],bone2=[(64,56,64),(132,120,124),(196,184,176),(244,236,220)])
HEAD=[(33,28),(33,28),(33,28),(33,28),(33,28),(33,28),(40,27),(35,28),(29.5,32),(26,29),(33.5,29),(27,29),(31.5,27.5),(29,29),(31.5,27),(28.5,29),(28.5,32),(28,29)]      # his chin
LAMP=[(13.7,11),(43,9.7),(13.7,10.6),(43.4,9),(13.7,9.4),(43,8.3),(31.4,8.6),(53.7,9),None,None,(27.7,35.4),(19,26),(21,11),(19.4,7.5),(21,11),(19.4,8),(11.4,27),(33.4,22.3)]       # the wizard's orb
HAND=[(10,23),(45,22),(10,23),(44,22),(10,24),(45,23),(31,22),(56,24)]
HANGS={8:(5,41),9:(14,34)}
WHITES={rc('hair',l) for l in range(256)}
def pale(i):
    h,s,v=VV.PH[i]; return s<75 and v>70
def tidy(a):
    """no crumbs: whatever hangs by itself and is smaller than ten pixels goes"""
    from scipy.ndimage import label
    n,c=label(a>0,np.ones((3,3))); b=np.bincount(n.ravel()); a=a.copy(); a[np.isin(n,np.nonzero(b<10)[0])]=0; return a
GIRL={0:(29,15,44,31),1:(19,15,35,30)}                             # the sword girl's head, from before and behind
def elder(back):
    """hair from the sword girl, strand for strand, gone white; face from the brawler, his own brow, eye and beard, the beard white too"""
    x0,y0,x1,y1=GIRL[back]; src=sp('sword_girl',back)[y0:y1,x0:x1]; h=np.zeros(src.shape,'uint8')
    for y,x in zip(*np.nonzero(src)):
        i=src[y,x]
        if i>223: continue
        H_,s,v=VV.PH[i]; c=VV.pal[i]; l=.3*c[0]+.59*c[1]+.11*c[2]
        if y>(12 if back else 11) and (H_>200 or 75<H_ or (H_<12 and v>150)) and s>90: continue            # her cape and collar
        if back and y>12: continue
        h[y,x]=rc('hair',88 if v<70 else min(252,96+l*1.12))
    if not back:
        b=sp('brawler',0)[17:27,28:41]; dx,dy=5,4                                       # laid so that his eye lies where hers was
        for y,x in zip(*np.nonzero(b)):
            i=b[y,x]; Y,X=y+dy,x+dx-3
            if i>223 or not(6<=X<=13 and Y<16): continue
            H_,s,v=VV.PH[i]; c=VV.pal[i]; l=.3*c[0]+.59*c[1]+.11*c[2]
            if s<60 and v>190 and y>5: continue
            if y>=5 and v<110 or y>=6: h[Y,X]=rc('hair',(214,244,190)[(X+Y//2)%3] if y<9 else 150)      # moustache and beard
            elif 150<H_<205 or s<60 and v>150: h[Y,X]=i                                 # the eye, as it was drawn
            elif v<90: h[Y,X]=rc('leather',70)
            else: h[Y,X]=rc('skin',l*.95+14)
        near=lambda c:int(((VV.pal[1:224]-np.array(c))**2*(.3,.59,.11)).sum(1).argmin())+1                      # the third line of Mia's eye, and no flat black in it (the author, 24 December)
        for y in range(h.shape[0]):
            for x in range(1,h.shape[1]-2):
                c,q=(VV.PH[h[y,x]],VV.PH[h[y,x-1]]) if h[y,x] else ((0,0,255),)*2
                if h[y,x] and c[2]<70 and h[y,x-1] and q[0]>140 and q[1]>60 and h[y,x+1] and VV.PH[h[y,x+1]][2]>150: h[y,x]=near((0,0,88)); h[y,x+1]=near((144,120,104))
    return h
def lantern(cx,cy):
    L=np.zeros((64,64),'uint8')                                          # cap, four panes, foot
    for y in range(-5,6):
        for x in range(-3,4):
            Yy,Xx=cy+y,cx+x
            if not(0<=Yy<64 and 0<=Xx<64): continue
            if y==-5 and abs(x)<=1 or y==-4 and abs(x)<=2: L[Yy,Xx]=rc('iron',150 if x<1 else 90)
            elif y==5 and abs(x)<=2 or y==4 and abs(x)<=3 or y==-3: L[Yy,Xx]=rc('iron',120 if x<1 else 70)
            elif abs(x)==3: L[Yy,Xx]=rc('iron',90)
            else: L[Yy,Xx]=rc('flame',250-22*np.hypot(x,y))
    return L
BLUE=[i for i in range(1,224) if 148<=VV.PH[i][0]<=182 and VV.PH[i][1]>70 and VV.PH[i][2]<215 or VV.PH[i][2]<34]
def blue(l):
    """cloth: the palette's own blues only, or the middle tones come out grey"""
    c=VV.ramp(VV.R['navy'],np.array([cl(l)]))[0]; return min(BLUE,key=lambda i:((VV.pal[i]-c)**2*(.3,.59,.11)).sum())
def corvus(k):
    a=sp('dark_wizard',k); front=k%2==0; hx,hy=HEAD[k]; Y,X=np.mgrid[:64,:64]; on=a>0; o=np.zeros_like(a)
    purple=lambda i:0<i<224 and 160<VV.PH[i][0]<235 and VV.PH[i][1]>70
    robe=np.vectorize(purple)(a); near=sum(np.roll(np.roll(robe,dy,0),dx,1) for dy in(-1,0,1) for dx in(-1,0,1))
    orb=np.zeros((64,64),bool)
    if LAMP[k]: orb=(np.hypot(X-LAMP[k][0],Y-LAMP[k][1])<=(9.6 if k in(6,7) else 7.8))&~((near>=6)|robe)
    hat=(np.abs(X-hx)<=9.5)&(Y<hy-2)&(robe|(near>=2)|(np.abs(X-hx)<=5))
    for y,x in zip(*np.nonzero(on&~orb&~hat)):
        i=a[y,x]
        if i>223: continue
        h,s,v=VV.PH[i]; c=VV.pal[i]; l=.3*c[0]+.59*c[1]+.11*c[2]; q=l*.55+v*.45
        if purple(i): o[y,x]=blue(q*1.18+4)
        elif s<80 and v>120: o[y,x]=blue(178) if near[y,x]>=6 else rc('skin',min(236,q*.98))            # stars on the cloth; hands
        elif 12<=h<50 and v>120: o[y,x]=rc('bone2',q*.9) if near[y,x]>=3 else rc('leather',q*.86)               # trim; the lining of the sleeves
        elif v<70: o[y,x]=blue(26+q*.4)
        else: o[y,x]=blue(q*.9)
    e=elder(k%2); h_,w_=e.shape; X0=int(round(hx-w_/2+(1 if front else -.5))); Y0=int(round(hy-h_+2.4)); H=np.zeros_like(o)
    for y in range(h_):
        for x in range(w_):
            if e[y,x] and 0<=Y0+y<64 and 0<=X0+x<64: H[Y0+y,X0+x]=e[y,x]
    if k<6: o[(Y<17)&(np.abs(X-LAMP[k%2][0])<12)]=0                         # nothing left of the orb round the lamp
    body=stack(o,H); pole=np.zeros_like(o); at=LAMP[k%2 if k<6 else k] or HANGS[k]; cx,cy=int(round(at[0])),int(round(at[1]))
    if k<6: cx=HAND[k%2][0]+(1 if front else -1)
    if k<6: line(pole,(cx,cy+5),(cx,60),lambda t:1.0,lambda t,j:rc('leather',190 if j<-.2 else 95))
    elif k in (6,7,12,13,14,15,16): line(pole,(cx,cy+5),(cx,cy+11),lambda t:1.0,lambda t,j:rc('leather',190 if j<-.2 else 95))
    hand=np.zeros_like(o)
    if k<8 or 12<=k<17:                                                           # the wizard's palm is open, under a floating orb: a closed fist instead
        hx_,hy_=cx,HAND[k%2][1]+3 if k<6 else cy+10
        side=((X<=cx+2) if front else (X>=cx-2)) if k<6 else (np.abs(X-cx)<7)&(Y>hy_-9)&(np.abs(X-hx)>5); body[side&(np.abs(X-cx)<9)&(Y<hy_+4)&np.isin(body,list(SKINS|{rc('leather',l) for l in range(256)}))]=0
        fist=FIST if front else FIST[:,::-1]; f=hand[hy_-3:hy_-3+fist.shape[0],hx_-3:hx_-3+fist.shape[1]]; f[fist>0]=fist[fist>0]
    L=lantern(cx,cy); out=tidy(stack(body,pole,hand,L) if front or k in (7,9,13,15) or k<6 else stack(pole,L,body))
    sink=k//2 if k<6 else 0                                                  # he breathes: all of him above the belt, and the staff with his arm
    if sink:
        still=stack(o,H); up=out.copy(); staff=(pole>0)|(L>0)|(hand>0); low=np.where(staff,0,still); low[:46]=0
        moved=np.zeros_like(out); moved[sink:]=out[:-sink]; mstaff=np.zeros_like(staff); mstaff[sink:]=staff[:-sink]
        out=np.where((Y<46)|mstaff,moved,low)
    return out
SKINS={rc('skin',l) for l in range(256)}
def _fist():
    """the sword girl's closed hand, in his own skin"""
    a=sp('sword_girl',0)[36:42,18:25].copy(); out=np.zeros_like(a)
    for y,x in zip(*np.nonzero(a)):
        if a[y,x]>223: continue
        c=VV.pal[a[y,x]]; l=.3*c[0]+.59*c[1]+.11*c[2]; h,sat,v=VV.PH[a[y,x]]
        if 75<h<235 and sat>80: continue
        out[y,x]=rc('skin',min(244,l*1.05+6)) if v>95 else rc('leather',60)
    return out
FIST=_fist()
# the warden: (hand, butt, tip) of the rake-spear
SPEAR={0:((19,41),(25,60),(9,8)),1:((43,39),(37,59),(53,7)),2:((19,42),(25,61),(9,9)),3:((43,40),(37,60),(53,8)),4:((19,43),(25,62),(9,10)),5:((43,40),(37,61),(53,8)),
 6:((8,8),(15,-8),(1,34)),7:((54,7),(48,-8),(62,33)),8:((41,45),(8,34),(63,52)),9:((24,42),(56,31),(0,50)),10:((8,46),(1,26),(15,63)),11:((55,45),(62,26),(48,63))}
SWORD={0:((16,43),(1,52)),1:((47,41),(61,51)),2:((16,44),(1,52)),3:((47,41),(61,51)),4:((16,45),(1,53)),5:((47,42),(61,52)),6:((5,10),(1,19)),7:((57,9),(63,20)),8:((45,47),(63,52)),9:((21,43),(0,52)),10:((10,49),(19,62)),11:((53,48),(44,62))}
def warden(k):
    a=sp('red_warrior',k); Y,X=np.mgrid[:64,:64]
    def f(x,y,h,s,v,l):
        if (h>232 or h<8) and s>120 and v>150 and y<24+(8 if k in(8,9) else 0): return 'salt',l*1.25+40             # the crest
        if v<95 and (h<30 or h>225): return 'leather',l*1.15                                        # boots and gloves
        if 18<=h<45 and s>120 and v>95: return 'iron',l*1.1+16                                      # brass to iron
        if 8<=h<30 and s<=130 and v>120: return 'skin',l*1.0
        if 130<=h<215: return 'navy',l*.95
        if h>=215 or h<8: return 'bone2',l*.95+6
        return None
    b=recol(a,f); (px,py),(qx,qy)=SWORD[k]; d=np.hypot(qx-px,qy-py); ux,uy=(qx-px)/d,(qy-py)/d
    along=(X-px)*ux+(Y-py)*uy; off=np.abs((X-px)*-uy+(Y-py)*ux)
    b[(along>-.5)&(off<4.2)&(along<d+5)&(np.hypot(X-SPEAR[k][0][0],Y-SPEAR[k][0][1])>2.6)]=0
    w=np.zeros((64,64),'uint8'); hand,butt,tip=(np.array(p,float) for p in SPEAR[k]); u=(tip-butt)/np.hypot(*(tip-butt)); n=np.array((-u[1],u[0]))
    line(w,butt,tip-u*6,lambda s:1.1,lambda s,j:rc('leather',200 if j<-.3 else 120 if j<.5 else 60)); line(w,tip-u*8,tip,lambda s:2.2*(1-s)+.4,lambda s,j:rc('salt',250 if j<.2 else 150))
    for t in (-1,1): line(w,tip-u*9,tip-u*9+n*4.4*t+u*2.2,lambda s:.8,lambda s,j:rc('salt',170)); line(w,tip-u*9+n*4.4*t,tip-u*3.5+n*4.4*t,lambda s:.75*(1-s)+.3,lambda s,j:rc('salt',235))
    fist=np.zeros_like(b); m=np.hypot(X-hand[0],Y-hand[1])<=3.2; fist[m]=b[m]
    return tidy(stack(b,w,fist) if k%2==0 else stack(w,b))
if __name__=='__main__':
    z=3; o=Image.new('RGB',(9*200,4*200),(70,62,96))
    for i,(f,k) in enumerate([(corvus,k) for k in range(18)]+[(warden,k) for k in range(12)]): show(o,f(k),i%9*200,i//9*200,z)
    o.save(sys.argv[1] if len(sys.argv)>1 else '/tmp/salt.png')
    if '--write' in sys.argv:
        for n,f,c,to in (('dark_wizard',corvus,18,'corvus'),('red_warrior',warden,12,'salt_warden')):
            im=Image.fromarray(np.vstack([f(k) for k in range(c)]),'P'); im.putpalette(Image.open(f'games/tla/src/graphics/monster/{n}.png').getpalette()); im.save(f'games/tbs/src/graphics/monster/{to}.png')
