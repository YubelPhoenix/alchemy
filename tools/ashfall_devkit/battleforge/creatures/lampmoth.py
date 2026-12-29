"""The moth of the Rift-Scar Trench, made again (the author, 29 December 2026: "the moth isnt complete", its horns weren't on its head). The Lost Age's harpy gives the poses and the shading; the colours are four short ramps
picked by hand from the battle palette, so nothing speckles. A second pair of wings hangs behind the first, the body is banded, the beak and the claws are gone, the eyes are a moth's, and the feelers grow out of the fur of the head.
Run with `write` to save the sheet."""
import sys; ARGS=sys.argv[1:]; sys.argv=sys.argv[:1]; sys.path.insert(0,__import__('os').path.dirname(__file__)); from five import *
from scipy import ndimage as ND
TORSO={0:29,2:31,4:29,6:33,8:36,10:38,1:33,3:35,5:33,7:37,9:37,11:28}
WING=(217,211,211,52,52,95,138); EDGE=(217,217,218,45,46); BACK=(217,217,211,211,52); FUR=(219,87,14,223,180,15); BAND=(218,211,52,95); LEG=(217,211,45,52,95,138); COMB=(211,95,138)
# front (even) and back (odd): where the feelers leave the head, their tips, the eyes; and the eye on each open wing (x, y, rx, ry)
HEAD={0:((36,18),(24,5),(42,19),(52,6),[(37,27,3,3),(42,25,1.5,2.5)]),2:((37,14),(26,2),(42,15),(53,3),[(39,21,3,3),(44,20,1.5,2.5)]),4:((37,16),(26,3),(42,17),(53,5),[(38,25,3,3),(43,24,1.5,2.5)]),
 6:((27,10),(12,4),(36,9),(50,3),[(31,11,2.6,2.6),(36,11,1.8,2.4)]),8:((33,9),(21,1),(40,10),(53,3),[(38,17,3,3),(43,16,1.5,2.5)]),10:((44,20),(33,7),(49,21),(59,9),[(47,28,2.6,2.8)]),
 1:((29,18),(18,5),(34,18),(45,5),[]),3:((28,15),(16,2),(34,15),(46,2),[(25,20,1.4,2.2)]),5:((28,17),(17,4),(34,17),(45,4),[(23,24,1.4,2.2)]),7:((34,12),(21,3),(40,12),(53,2),[]),9:((32,11),(20,2),(38,11),(50,3),[(27,17,1.4,2.2)]),11:((20,20),(8,6),(25,20),(36,7),[(19,29,1.4,2.2)])}
SPOT={0:[(15,24,4,5)],2:[(17,31,3.6,4.6)],4:[],6:[(15,24,4.4,5)],8:[(16,28,4.2,4.6)],10:[(13,30,4.4,2.6)],1:[(50,24,4.6,5),(17,17,3.6,2.8)],3:[(47,31,2.6,3.6)],5:[(46,25,3.6,4.8)],7:[(49,24,4.6,6)],9:[(50,28,3.6,4)],11:[(40,34,4.6,2.8)]}
def ramp(r,l): return r[max(0,min(len(r)-1,int(l*len(r)/256)))]
def feeler(w,p,q,side):
    """a comb: a bowed stem two dots thick at the root, teeth on both sides that shorten to the tip"""
    p,q=np.array(p,float),np.array(q,float); L=np.hypot(*(q-p)); u=(q-p)/L; n=np.array((-u[1],u[0]))*side; N=int(L*2)
    at=lambda t: p+u*L*t+n*L*.22*np.sin(np.pi*t)
    for i in range(N+1):
        t=i/N; c=at(t)
        if t>.2 and i%4<2:
            for s in np.arange(1,3.4*(1.15-t)+.6,.5):
                for g in (1,-1):
                    x,y=np.round(c+n*g*s+u*s*.5).astype(int)
                    if 0<=x<64 and 0<=y<64: w[y,x]=COMB[1] if g*side<0 else COMB[0]
    for i in range(N+1):
        t=i/N; c=at(t)
        for d in ((0,0),(1,0)) if t<.5 else ((0,0),):
            x,y=np.round(c).astype(int)+d
            if 0<=x<64 and 0<=y<64: w[y,x]=COMB[2] if d==(0,0) else COMB[1]
def lampmoth(k):
    a=sp('harpy',k); back=k%2; P=np.array([VV.PH[i] if i<224 else (0,0,0) for i in range(256)])[a].astype(float); on=a>0; mx,mn=P.max(2),P.min(2); lum=P@(.3,.59,.11); sat=(mx-mn)/np.maximum(mx,1)
    r,g,b=P[...,0],P[...,1],P[...,2]; r1,t1,r2,t2,eyes=HEAD[k]; hx,hy=(r1[0]+r2[0])/2,(r1[1]+r2[1])/2; yy,xx=np.mgrid[:64,:64]
    leg=on&(r>b*1.12)&(g>b*1.02)&(yy>hy+14); arm=on&(r>b*1.12)&~leg&(np.hypot(xx-hx,yy-hy-6)>12)
    pink=on&(r>g*1.08)&(b>r*.95); blue=on&(b>r*1.18)&(b>g*1.02)&~pink; head=on&(np.hypot(xx-hx,(yy-hy-5)*.95)<10.5)
    core=on&~blue&~leg&~arm&~pink&(lum>110); lab,n=ND.label(ND.binary_opening(core|(pink&~head),np.ones((2,2)))); body=np.zeros_like(on)
    lo=(hx-13,hx+13)
    if n: 
        for j in range(1,n+1):
            m=lab==j
            if m.sum()>12 and lo[0]<xx[m].mean()<lo[1]+3: body|=m
    body&=np.abs(xx-TORSO[k])<(8.5 if k!=11 else 10); body=ND.binary_opening(body,np.ones((2,2)))
    wing=on&~leg&~arm&~head&~body
    # shades are taken over a small neighbourhood, so the cloth of the wing stays whole
    s=np.where(on,lum,0); w=ND.uniform_filter(on.astype(float),3); soft=ND.uniform_filter(s,3)/np.maximum(w,1e-6); mix=.55*lum+.45*soft; o=np.zeros((64,64),'uint8'); edge=on&~ND.binary_erosion(on,np.ones((3,3)))
    for y,x in zip(*np.nonzero(on)):
        l=mix[y,x]
        if leg[y,x] or arm[y,x]: o[y,x]=ramp(LEG,l*1.15)
        elif head[y,x]: o[y,x]=ramp(FUR,l*1.05+10)
        elif body[y,x]:
            low=y-hy-12; o[y,x]=ramp(BAND,l*.8) if low>0 and int(low)%5 in(0,1) else ramp(FUR,l*.98)
        else: o[y,x]=ramp(WING,min(255,l*.95+18)) if not (blue[y,x] and sat[y,x]>.62) else ramp(EDGE,l*1.6)
        if edge[y,x] and l<120: o[y,x]=217
    for X,Y,rx,ry in SPOT[k]:
        d=np.hypot((xx-X)/rx,(yy-Y)/ry); m=wing&(d<1); o[m]=217; o[m&(d<.8)]=138; o[m&(d<.56)]=37; o[m&(d<.34)]=213
    for X,Y,rx,ry in eyes:
        d=np.hypot((xx-X)/(rx+.9),(yy-Y)/(ry+.9)); m=(d<1)&ND.binary_dilation(on); o[m]=37; d=np.hypot((xx-X)/rx,(yy-Y)/ry); o[m&(d<.95)]=169; o[m&(d<.72)]=212; o[int(Y-ry*.4),int(X-rx*.2)]=15
    # the second pair: the open wing again, lower and nearer the body, in its own shadow
    hind=np.zeros_like(o); big=wing&ND.binary_opening(wing,np.ones((3,3)))
    for y,x in zip(*np.nonzero(big)):
        c=hx-(2 if not back else -2); X=int(round(c+(x-c)*.80)); Y=y+11
        if 0<=X<64 and Y<58: hind[Y,X]=ramp(BACK,mix[y,x]*.95)
    hind=np.where((hind==0)&(ND.binary_closing(hind>0,np.ones((3,3)))),211,hind).astype('uint8')
    hind[(hind>0)&~ND.binary_erosion(hind>0,np.ones((3,3)))]=217
    L,n=ND.label(hind>0,np.ones((3,3)))                                                        # nothing hangs loose in the air
    for j in range(1,n+1):
        if not (ND.binary_dilation(L==j,iterations=1)&(o>0)&~edge).any(): hind[L==j]=0
    f=np.zeros((64,64),'uint8'); feeler(f,r1,t1,1); feeler(f,r2,t2,-1)
    return stack(stack(hind,o),f)
if __name__=='__main__':
    F=[lampmoth(k) for k in range(12)]; o=Image.new('RGB',(6*262,2*262),(70,100,120))
    for k in range(12): show(o,F[k],(k//2)*262,(k%2)*262,4)
    if ARGS==['write']: im=Image.fromarray(np.vstack(F),'P'); im.putpalette(Image.open(M+'harpy.png').getpalette()); im.save('games/tbs/src/graphics/monster/lampmoth.png')
    o.save('/tmp/play/z.png')
