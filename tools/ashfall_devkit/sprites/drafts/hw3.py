import sys; sys.path.insert(0,__file__.rsplit('/',1)[0]); from hw import *
from hw2 import HORN,HC,CAP,C,stamp,body_girl
W156=frames(a(156))
PK=[near(c) for c in ((112,56,112),(184,112,112),(224,112,176),(248,112,176),(248,176,224))]
SV=[near(c) for c in ((72,72,88),(112,112,128),(152,152,168),(200,200,212),(240,240,248))]
SKIN=[near((184,120,104)),near((224,168,120)),near((248,216,176)),near((248,240,216))]
RD=near((176,24,32)); DR=near((112,16,28)); BK=near((12,12,18)); FD=[near(c) for c in ((22,22,30),(40,40,52),(60,60,74))]
def tone(v,s_): return min(4,max(0,int((v-.62)/.38*3.2*(1-.45*s_)+ (1.6 if s_<.3 else .9)*(v>.8))))
def headmask(f):
    n=top(ALEX[f]); w=(ALEX[f]>0).sum(1); k=next(y for y in range(n,n+9) if w[y]>=9); return k,k+13
def hairpix(f,R):
    """the long straight hair with its own strands, in another colour; the part left dark is its shadow"""
    o=np.zeros((32,32),'uint8'); k,nk=headmask(f)
    for y,x in np.argwhere(ALEX[f]>0):
        if y<k: continue
        h,s_,v=hsv(ALEX[f][y,x])
        if 165<=h<=219 and s_>.05 and v>.5: o[y,x]=R[tone(v,s_)]
        elif y<nk and s_<.1 and v>.85 and f%3: o[y,x]=R[4]
        elif y<k+5 and v<.55: o[y,x]=R[0]
    return o,k,nk
def face(o,f,nb,eye,covered,R):
    """an open face, shaded like the game's own: brow in shadow, cheeks light, one side darker"""
    rows={-7:"11111111",-6:"12222221",-5:"22222221",-4:"22222221",-3:"22222221",-2:".222221.",-1:"..1111.."}
    for y,r in rows.items():
        for q,ch in enumerate(r):
            if ch!='.': o[nb+y,12+q]=SKIN[int(ch)]
    if f not in (3,6):
        for x,w in ((14,13),(17,18)): o[nb-5,x]=o[nb-4,x]=eye; o[nb-5,w]=o[nb-4,w]=SKIN[3]
        for x in (13,14,17,18): o[nb-6,x]=SKIN[0]
    else:
        for x in (13,14,17,18): o[nb-4,x]=SKIN[0]
def head(o,f,nb,R,eye,covered):
    d=f%3; hr,k,nk=hairpix(f,R); dy=nb-nk
    # hair stays on the head: no loose ends
    if d==0:
        hr=hr[:,::-1]; xs=np.nonzero(hr[k:nk].any(0))[0]; dx=int(round(15.5-(xs[0]+xs[-1])/2)); hr=np.roll(hr,dx,1)
        # solid head of hair first, then strands
        for y in range(k,nk):
            r=np.nonzero(hr[y])[0]
            if len(r):
                for x in range(max(10,r[0]),min(21,r[-1])+1): o[y+dy,x]=hr[y,x] or R[2-(x%2)]
                if r[-1]>20: o[y+dy,21]=R[1]
        face(o,f,nb,eye,covered,R)
        if covered:   # one lock over the left of her face, tapering to a point
            for y in range(-9,3):
                for x in range(16 if y<-4 else 17 if y<-1 else 18,20 if y<0 else 21): o[nb+y,x]=R[(1,3,4,3,2)[(x-16)%5]]
            for y in range(-3,3): o[nb+y,11]=R[3]; o[nb+y,10]=R[1]
        else:
            for y in range(-3,3):
                o[nb+y,11]=R[3]; o[nb+y,20]=R[3]; o[nb+y,10]=o[nb+y,21]=R[1]
    else:
        for y in range(k,min(32,nk+8)):
            r=np.nonzero(hr[y])[0]
            if len(r) and 0<=y+dy<32:
                for x in range(r[0],r[-1]+1):
                    if hr[y,x] or y<nk+5: 
                        c=hr[y,x] or R[1+(x%2)]
                        if d==1 and x>=20 and nk-9<=y<nk: continue
                        o[y+dy,x]=c
        # straight down her back
        src=[x for x in range(32) if o[nb-3,x]] ; hi=17 if d==1 else 22
        long_=(9 if d==1 else 9) if covered else 4
        for y in range(-1,long_):
            for x in range(9+(y>long_-3),hi-(y>1 if d==1 else 0)-(y>long_-3)):
                if nb+y<32: o[nb+y,x]=R[1] if x in(9,hi-1) or y==long_-1 and x%3==0 else (o[nb-4,x] if o[nb-4,x] in R else R[3])
        if d==1:
            for y in range(-8,0):
                for x in range(19,22): o[nb+y,x]=SKIN[2] if x<21 else SKIN[1]
                if y>-2: o[nb+y,21]=0
            if f not in(4,7): o[nb-5,20]=o[nb-4,20]=eye
            else: o[nb-4,20]=SKIN[0]
            for y in range(-8,-5): o[nb+y,21]=R[2]
            for y in range(-8,-6): o[nb+y,19]=o[nb+y,20]=R[3]
BT=[near((14,14,20)),near((44,40,52)),near((120,120,136))]
def boots(o,f,nb):
    """the hem comes up two rows and her boots step under it: one down, one lifted, and a stride from the side"""
    lo=min(31,np.nonzero(o.any(1))[0][-1]); d=f%3; keep=o[lo-1:lo+1].copy(); w=[x for x in range(32) if o[lo-1,x]]
    mid=slice(10,22); o[lo-1:lo+1,mid]=0
    p=((f//3)-9)%6 if 15<=f<=32 else None        # frames 30,15,18,21,24,27 are one round of the walk
    p={10:0,5:1,6:2,7:3,8:4,9:5}.get(f//3) if p is not None else None
    def boot(x,y,n=3,toe=0):
        for r in range(2):
            for q in range(n+(r and toe)):
                if 0<=y+r<32: o[y+r,x+q]=BT[0] if r else BT[1]
        if y-1>=0 and not o[y-1,x]: o[y-1,x:x+n]=BT[0]
    if d in(0,2):
        up=[0,0] if p is None else [0,1] if p<3 else [1,0]
        for x,u in ((12,up[0]),(17,up[1])):
            if u:
                o[lo-1,x:x+3]=BT[0]
            else: boot(x,lo-1)
    else:
        a_,b_=(15,14) if p is None else ((18,11),(17,13),(15,15),(18,11),(17,13),(15,15))[p]
        boot(b_-1,lo-1,3,0)
        boot(a_-1,lo-1,3,1)
        if p in(2,5): o[lo,a_-1:a_+3]=0; o[lo-1,a_-1:a_+2]=BT[0]; o[lo,13:15]=BT[0]
def turn(o,f,nb,x0,x1):
    """shaking the head: frames 9 and 12 turn it one step each way; 6 bows it"""
    g=f//3
    if g in (3,4):
        h=o[:nb].copy(); o[nb-7:nb-1,x0:x1]=0; k=-1 if g==3 else 1
        o[nb-7:nb-1,x0:x1]=np.where(np.roll(h[nb-7:nb-1],k,1)[:,x0:x1]>0,np.roll(h[nb-7:nb-1],k,1)[:,x0:x1],h[nb-7:nb-1,x0:x1])
def whole_head(o,f,nb):
    """frames 9 and 12: hair, horn and cap turn with the face"""
    if f//3 in (3,4) and f%3==0: o[:nb]=np.roll(o[:nb],-1 if f//3==3 else 1,1)
def heart():
    out=np.zeros_like(GIRL)
    for f in range(FRAMES):
        o,nb=body_girl(f); d=f%3; head(o,f,nb,PK,EY,True)
        if d==0: turn(o,f,nb,12,16)
        stamp(o,HORN[d],HC,{0:5,1:11,2:19}[d],nb-12+{0:1,1:3,2:1}[d]); whole_head(o,f,nb); boots(o,f,nb)
        if f//3==2: o[1:nb+1]=o[:nb].copy(); o[0]=0
        out[f]=o
    return out
def who():
    out=np.zeros_like(GIRL)
    for f in range(FRAMES):
        d=f%3; o=GIRL[f].copy(); nb=neck_of(GIRL,f,17); o[:nb]=0; lo=np.nonzero(o.any(1))[0][-1]
        for y,x in np.argwhere(o>0):
            h,s_,v=hsv(o[y,x]); skin=5<=h<=40 and v>.62 and .12<s_<.62
            o[y,x]=near((236,236,240)) if skin else FD[min(2,int(v*3.4))]
        sway=0 if f<15 or f>32 else (0,1,0,-1,0,1)[(f-15)//3]
        if d==0:      # the cape hangs open behind her: black outside, red inside
            for y in range(nb,lo+1):
                t=(y-nb)/(lo-nb); wd=6+int(round(4.5*t))+(sway if t>.6 else 0); xs=np.nonzero(o[y])[0]
                for sgn in (-1,1):
                    for q in range(3,wd+1):
                        x=15-q if sgn<0 else 16+q
                        if 0<=x<32 and not o[y,x]: o[y,x]=BK if q>=wd else FD[1] if q==wd-1 and t<.45 else (DR if q==3 or (q==wd-1 and t<.8) else RD)
            o[nb,13:19]=BK; o[nb,15:17]=RD; o[nb+1,15:17]=RD
        elif d==1:    # it streams out behind her
            for y in range(nb,lo+1):
                t=(y-nb)/(lo-nb); x0=11-int(round(4*t))-(abs(sway)+1 if t>.5 and f>=15 else 0)
                for x in range(x0,16):
                    e=x-x0
                    if e==0: o[y,x]=BK
                    elif x<14 or not o[y,x]: o[y,x]=FD[(x+int(t*2))%3] if x<13 else (RD if t>.35 else FD[0])
            for x in range(7,15):
                if o[lo,x]: o[lo,x]=DR
        else:         # it covers her back
            for y in range(nb,lo+1):
                t=(y-nb)/(lo-nb); wd=6+int(round(3*t))+(sway if t>.6 else 0)
                for x in range(16-wd,16+wd): o[y,x]=BK if x in(16-wd,15+wd) else FD[(0,1,2,1,0,1)[(x+wd)%6]] if y<lo else (RD if x%3 else DR)
        head(o,f,nb,SV,RED,False)
        if d==0: turn(o,f,nb,12,20)
        t=nb-13
        for y,row in enumerate(CAP[d]):
            for x,ch in enumerate(row):
                Y=t-1+y; X=10+x
                if ch!='.' and 0<=Y<32: o[Y,X]=C[ch]
        for y in range(0,max(0,t-1)): o[y]=0
        whole_head(o,f,nb); boots(o,f,nb)
        if f//3==2: o[1:nb+1]=o[:nb].copy(); o[0]=0
        out[f]=o
    return out
if __name__=='__main__':
    h,w=heart(),who(); np.save('/tmp/play/heart.npy',h); np.save('/tmp/play/who.npy',w)
    fs=(0,1,2,15,16,17,6,9)
    o=Image.new('RGB',(8*196,2*196),(80,80,110))
    for j,q in enumerate((h,w)):
        for k,f in enumerate(fs):
            im=pal[q[f]%224].astype('uint8'); im[q[f]==0]=(80,80,110); o.paste(Image.fromarray(im).resize((192,192),0),(k*196,j*196))
    o.save('/tmp/play/z.png')
