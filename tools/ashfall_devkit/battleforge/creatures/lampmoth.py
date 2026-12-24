"""The moth of the Rift-Scar Trench: the Lost Age's harpy made over. Dust-brown wings with an eye on each, soot at their hems, a pale furred body, the crest drawn out into
feathered horns, no beak, and eyes that keep the light. Run with `write` to save the sheet."""
import sys; sys.path.insert(0,__import__('os').path.dirname(__file__)); from five import *
VV.R.update(dust=[(32,16,40),(88,56,80),(160,120,128),(232,208,192)],fur=[(48,40,72),(120,108,136),(196,188,204),(255,252,248)],soot=[(8,8,24),(24,20,48),(56,48,88),(104,96,144)],horn2=[(56,40,48),(136,104,88),(216,184,144),(255,240,208)],glow=[(16,72,104),(48,160,192),(144,232,240),(248,255,255)],claw=[(24,16,32),(64,48,72),(120,104,128),(192,176,192)])
# the eye on each wing that is spread toward us: (x, y, rx, ry)
SPOT={0:[(14,22,4.2,4.8)],1:[(13,20,4,3.4),(50,24,4.4,5)],2:[(18,33,4,5)],3:[(20,38,3,4)],4:[(11,24,4,3.4)],5:[(48,29,4.2,4.8)],6:[(13,24,4.4,4.8)],7:[(48,24,4.4,5.2)],8:[(12,27,4.4,5)],9:[(51,33,4,4.6)],10:[(17,29,4.4,2.6)],11:[(26,31,4.4,2.8)]}
# the crest's root, which way it leans, and how far the head is turned from us
HORN={0:(37,20,0),1:(26,20,1),2:(41,16,0),3:(28,16,1),4:(42,15,0),5:(24,16,1),6:(29,3,0),7:(35,5,1),8:(34,10,0),9:(31,11,1),10:(50,15,0),11:(14,16,1)}
def horn(w,p,q,bow,back):
    """one feathered horn: a bowed stem with short barbs on both sides"""
    p=np.array(p,float); q=np.array(q,float); L=np.hypot(*(q-p)); u=(q-p)/L; n=np.array((-u[1],u[0]))
    for i in range(int(L*2)+1):
        t=i/(L*2); c=p+u*L*t+n*bow*np.sin(np.pi*t); b=2.6*np.sin(np.pi*min(1,.18+t*.86))
        for s in np.arange(-b,b+.1,.5):
            x,y=int(round(c[0]+n[0]*s)),int(round(c[1]+n[1]*s+abs(s)*.5))
            if 0<=x<64 and 0<=y<64 and (abs(s)<.6 or i%4<2): w[y,x]=rc('horn2',(235 if abs(s)<.6 else 170-20*abs(s))-(18 if back else 0))
def lampmoth(k):
    a=sp('harpy',k); back=k%2
    H=np.array([VV.PH[i] if i<224 else (0,0,0) for i in range(256)])[a]; crest=(a>0)&(H[...,0]>185)&(H[...,0]<235)&(H[...,1]>20)
    hx,hy,_=HORN[k]; eyes=[]; zz,xx=np.mgrid[:64,:64]; crest&=(np.hypot(xx-hx,zz-hy)<17)&(zz<hy+9); spots=SPOT[k]
    def f(x,y,h,s,v,l):
        r=min((np.hypot((x-X)/rx,(y-Y)/ry) for X,Y,rx,ry in spots),default=9)
        if 20<h<80 and s>95 and v>110 and np.hypot(x-hx-(4 if not back else -4),y-hy-10)<11 and y<hy+17: return eyes.append((x,y)) or ('glow',215)      # the eyes
        if (h>240 or h<18) and s>120: return 'soot',l*.6                                    # no red mouth, no painted claws
        if 14<=h<110: return 'claw',l*.62
        if crest[y,x]: return 'fur',l*.9
        if 120<h<200 and s>58 or h>=200:
            if r<.42: return 'glow',150+60*(.42-r)/.42
            if r<.74: return 'soot',40
            if r<1.0: return 'horn2',l*1.05
            return ('soot',l*.95) if v<120 or s>170 else ('dust',l*.62)
        if h>110 and r<3.7 and s>12: return 'dust',l*.66                                    # the pale of the wing
        return 'fur',l*.84
    b=recol(a,f)
    for x,y in eyes:                                                                        # lit from inside: a rim of the same light, and the dark round it
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            if (x+dx,y+dy) not in eyes and b[y+dy,x+dx]: b[y+dy,x+dx]=rc('glow',95)
        for dx,dy in ((2,0),(-2,0),(1,1),(-1,1),(1,-1),(-1,-1)):
            if b[y+dy,x+dx] and min(abs(x+dx-X)+abs(y+dy-Y) for X,Y in eyes)>1: b[y+dy,x+dx]=rc('soot',30)
    w=np.zeros((64,64),'uint8'); d=-1 if back else 1
    if hy>8: horn(w,(hx-2*d,hy-1),(hx-9*d,max(1,hy-13)),3*d,back); horn(w,(hx+3*d,hy-1),(hx+11*d,max(1,hy-11)),-3*d,back)
    else: horn(w,(hx-3*d,hy+3),(hx-17*d,hy+1),-2*d,back); horn(w,(hx+6*d,hy+2),(hx+17*d,hy-1),2*d,back)                  # head thrown up: they lie back
    return stack(w,b) if back else stack(b,w)
if __name__=='__main__':
    F=[lampmoth(k) for k in range(12)]; o=Image.new('RGB',(6*262,2*262),(52,48,76))
    for k in range(12): show(o,F[k],(k//2)*262,(k%2)*262,4)
    if sys.argv[1:]==['write']: im=Image.fromarray(np.vstack(F),'P'); im.putpalette(Image.open(M+'harpy.png').getpalette()); im.save('games/tbs/src/graphics/monster/lampmoth.png')
    o.save('/tmp/play/z.png')
