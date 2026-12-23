import sys; sys.path.insert(0,__file__.rsplit('/',1)[0]); from hm import *
P=[(100,44,82),(152,76,118),(196,108,156),(228,148,190),(248,196,222)]
S=[(70,70,84),(108,108,122),(150,150,164),(196,196,208),(236,236,242)]
blue=ramp([(56,68,140),(88,108,196),(128,152,236),(176,196,252)]); black=ramp([(14,14,20),(28,28,38),(46,46,58),(72,72,86)])
ALEX=frames(('tbs',43)); GIRL=frames(s(120)); MAN=frames(s(150)); FACE=frames(a(129))
HN=[near(c) for c in ((26,24,30),(74,70,80),(122,116,126),(172,166,174))]; EY=near((40,80,216)); RED=near((216,24,40)); K,G,L,W=[near(c) for c in ((12,12,18),(52,52,64),(140,140,154),(236,236,240))]
def ishair(h,s_,v): return 170<=h<=212 and s_>.08 and v>.55
def neck_of(B,f,n0): return top(B[f])+n0-top(B[0])
def alexhead(cols,f):
    """the head without its tuft, hair recoloured; returns art and which pixels are hair"""
    r=ramp(cols); o=ALEX[f].copy(); hair=np.zeros((32,32),bool)
    n=top(o); w=(o>0).sum(1); k=next(y for y in range(n,n+9) if w[y]>=9); o[:k]=0; nk=k+13
    for y,x in np.argwhere(o>0):
        h,s_,v=hsv(o[y,x])
        if (165<=h<=218 and s_>.06 and v>.5) or (y<k+4 and h>150 and s_>.06): o[y,x]=r(min(.99,max(0,(v-.45)/.55*(1-.35*s_)+ (0.12 if v>.95 and s_<.2 else 0)))); hair[y,x]=True
        elif y<k+4 and v<.5: o[y,x]=r(0); hair[y,x]=True
    return o,hair,k,nk
def put(dst,src,mask,dy,dx=0):
    for y,x in np.argwhere(mask):
        if 0<=y+dy<32 and 0<=x+dx<32: dst[y+dy,x+dx]=src[y,x]
def heart():
    out=GIRL.copy(); 
    for f in range(FRAMES):
        d=f%3; B=GIRL[f]; o=out[f]; nb=neck_of(GIRL,f,17); o[:nb]=0
        for y,x in np.argwhere(o>0):
            h,s_,v=hsv(o[y,x]); skin=5<=h<=40 and v>.62 and .12<s_<.62
            if skin: o[y,x]=HN[1] if v>.8 else HN[0]
            elif y<nb+6: o[y,x]=blue(min(.99,v*1.1))
            else: o[y,x]=black(min(.99,v*1.1))
        A,hair,k,nk=alexhead(P,f); m=A>0; m[nk:]=False
        fall=hair.copy(); fall[:nk]=False; fall[nk+(3 if d==0 else 7):]=False
        if d==0:
            A,m,fall=A[:,::-1],m[:,::-1],fall[:,::-1]; bx=np.nonzero(B[nb-6:nb].any(0))[0]; ax=np.nonzero(m.any(0))[0]
            dx=int(round((bx[0]+bx[-1]-ax[0]-ax[-1])/2)); cx=(ax[0]+ax[-1])/2; fall=fall&(abs(np.arange(32)-cx)>3.5)
        else: dx=0
        put(o,A,fall,nb-nk,dx); put(o,A,m,nb-nk,dx)
        # the eye that shows
        for y in range(nb-7,nb):
            for x in range(32):
                if o[y,x]:
                    h,s_,v=hsv(o[y,x])
                    if 220<=h<=275 and s_>.4 : o[y,x]=EY
        HORN={0:["..001..",".01220.","0123310","0230.00","032....","0210...",".0220..","..000.."],
              1:[".0000..","0122210","1230021","120.012","010.020","....10.","...00.."],
              2:["..000..",".02210.","0133210","00.0320","....230","...0120","..0220.","..000.."]}
        xs=np.nonzero(o[nb-12:nb-3].any(0))[0]
        x0={0:xs[0]-3,1:xs[-1]-10,2:xs[-1]-3}[d]; y0=nb-12 if d!=1 else nb-10
        for y,row in enumerate(HORN[d]):
            for x,ch in enumerate(row):
                if ch!='.' and 0<=y0+y<32 and 0<=x0+x<32: o[y0+y,x0+x]=HN[int(ch)]
    return out
CAP={0:["...KKKKKK...",".KKGGGGGGKK.","KGGGGGGGGGGK","KGGGGWWGGGGK",".KKKKRRKKKK.",".KKKKKKKKKK."],
     1:["..KKKKKKK...",".KGGGGGGGKK.","KGGGGGGGGGGK","KGGGGGGGGWGK",".KKKKKKKKRKK","......KKKKKK"],
     2:["...KKKKKK...",".KKGGGGGGKK.","KGGGGGGGGGGK","KGGGGGGGGGGK",".KKKKKKKKKK.","............"]}
C=dict(K=K,G=G,W=W,R=RED)
def spear(px):
    m=np.zeros((32,32),bool)
    for y,x in np.argwhere(px>0):
        h,s_,v=hsv(px[y,x]); m[y,x]=50<=h<=64 and .2<s_<.75 and v>.8
    return m
def who():
    out=np.zeros_like(MAN)
    for f in range(FRAMES):
        d=f%3; B=MAN[f]; o=out[f]; nb=neck_of(MAN,f,18); sp=spear(B); lo=np.nonzero(B.any(1))[0][-1]
        # her coat: his body, blackened, with the gap between the legs filled
        body=(B>0)&~sp; body[:nb]=False
        if d==0: body[:, 22:]&=np.zeros((32,10),bool)|(np.arange(32)[:,None]>=nb+2)&(np.arange(32)[:,None]<=nb+7)
        for y,x in np.argwhere(body): o[y,x]=black(min(.99,hsv(B[y,x])[2]*.85))
        for y in range(nb+5,lo-1):
            xs=[x for x in range(8,23) if body[y,x]]
            if len(xs)>1:
                w=1 if y>nb+7 else 0
                for x in range(xs[0]-w,xs[-1]+1+w):
                    if not o[y,x]: o[y,x]=black(.3)
                if y>=lo-3: 
                    for x in (xs[0]-w,xs[-1]+w): o[y,x]=RED
        # white gloves: the brown fists at the ends of his arms
        for y in range(nb+3,min(nb+9,32)):
            for x in range(32):
                if body[y,x]:
                    h,s_,v=hsv(B[y,x])
                    if 8<=h<=38 and s_>.45 and v>.35 and (x<=10 or x>=20): o[y,x]=W if v>.55 else L
        A,hair,k,nk=alexhead(S,f)
        if d==0:
            F=FACE[f]; r=ramp(S); t=top(F); nk=t+13+(17-t-13 if f==0 else 0); nk=t+(17-top(FACE[0])); A=F.copy(); hair=np.zeros((32,32),bool)
            for y,x in np.argwhere(F>0):
                h,s_,v=hsv(F[y,x])
                if 25<=h<=70 and s_>.5: A[y,x]=r(min(.99,v*v)); hair[y,x]=True
        m=A>0; m[nk:]=False; fall=hair.copy(); fall[:nk]=False; fall[nk+(3 if d==0 else 8):]=False
        if d==0: fall&=abs(np.arange(32)-15.5)>3.5
        put(o,A,fall,nb-nk); put(o,A,m,nb-nk)
        if d==0:
            for y in range(nb-6,nb-1):
                for x in range(12,20):
                    if o[y,x]:
                        h,s_,v=hsv(o[y,x])
                        if f not in(6,7,8) and (s_>.4 and 75<=h<=280 or v<.35): o[y,x]=RED
            o[nb,15]=RED; o[nb,16]=RED; o[nb+1,15]=near((140,16,28))
        t=top(o); xs=np.nonzero(o[t:t+7].any(0))[0]; cx=(xs[0]+xs[-1]+1)//2
        for y,row in enumerate(CAP[d]):
            for x,ch in enumerate(row):
                if ch!='.' and 0<=t-2+y<32 and 0<=cx-6+x<32: o[t-2+y,cx-6+x]=C[ch]
        # the halberd, held where his spear is
        ys,xs=np.nonzero(sp)
        if len(ys):
            grip=nb+4
            for y,x in zip(ys,xs):
                if o[y,x] in (W,) : continue
                if d==2 and o[y,x]: continue
                o[y,x]=L if y>nb-2 else G
            i=ys.argmin(); ty,tx=ys[i],xs[i]
            BL=["...W.","..WW.",".WWL.","WWLK.","WWLK.",".WWKK","..WLK","...K."] 
            for y,row in enumerate(BL):
                for x,ch in enumerate(row):
                    Y=ty-5+y; X=tx-3+x if d!=2 else tx+3-x
                    if ch!='.' and 0<=Y<32 and 0<=X<32 and not(d==2 and o[Y,X]): o[Y,X]=dict(W=W,L=L,K=K)[ch]
    return out
if __name__=='__main__':
    h,w=heart(),who(); np.save('/tmp/play/heart.npy',h); np.save('/tmp/play/who.npy',w)
    fs=(0,1,2,15,16,17,6,9)
    o=Image.new('RGB',(8*196,2*196),(80,80,110))
    for j,q in enumerate((h,w)):
        for k,f in enumerate(fs):
            im=pal[q[f]%224].astype('uint8'); im[q[f]==0]=(80,80,110); o.paste(Image.fromarray(im).resize((192,192),0),(k*196,j*196))
    o.save('/tmp/play/z.png')
