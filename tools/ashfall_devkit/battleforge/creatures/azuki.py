"""Azuki, of Vaelen's guard: the author's own sprites (battleforge/art/azuki, 25 December 2026) on the battle palette. Four pictures: standing, cast, hurt, the end of the attack; "azuki doesnt have a back pose nor a leap",
so those are put together here from his pieces. She was 47 dots tall beside Achlys's 54: her legs are six rows longer, nothing else of her is changed, and her twin blade always moves as one piece.   azuki.py SHEET.png"""
import sys,os; sys.path.insert(0,os.path.dirname(__file__)); from palettes import *; import achlys as LE
ART=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../art/azuki/'); P=LE.P
# matched by hand where the nearest colour is of another family (her hair's shade would go pink, her skin's shade grey)
TABLE={(0xa0,0x80,0x60):52,(0x70,0x58,0x40):45,(0x3e,0x38,0x38):13,(0x78,0x28,0x28):39}
HAIR=(52,59,102,144,15)
def pose(n):
    a=np.array(Image.open(ART+n+'.png').convert('RGBA')); a[a[...,3]<128]=0; a=LE.box(a); o=np.zeros(a.shape[:2],'uint8')
    for y,x in zip(*np.nonzero(a[...,3])): c=tuple(int(v) for v in a[y,x,:3]); o[y,x]=TABLE.get(c) or near(c)
    return o
def inside(shape,*polys):
    m=Image.new('L',shape[::-1]); d=ImageDraw.Draw(m)
    for p in polys: d.polygon(p,fill=1)
    return np.asarray(m)>0
def longer(a,rows,own):
    """`rows` are doubled, so her legs grow; `own` (the blade, the hand on it) goes up whole with her upper body"""
    n=len(rows); body=np.where(own,0,a); w=np.where(own,a,0); idx=[y for y in range(a.shape[0]) for _ in range(1+rows.count(y))]; b=body[idx]
    o=np.zeros_like(b); o[:]=b; o[:a.shape[0]]=np.where(w>0,w,o[:a.shape[0]]); return o
def patch(a,hole):
    """what the blade hid of a leg: the nearest dot above or below it"""
    o=a.copy(); o[hole]=0
    for y,x in zip(*np.nonzero(hole)):
        up=next((k for k in range(1,7) if y-k>=0 and not hole[y-k,x]),9); dn=next((k for k in range(1,7) if y+k<a.shape[0] and not hole[y+k,x]),9)
        u=o[y-up,x] if up<9 else 0; v=o[y+dn,x] if dn<9 else 0
        if u and v: o[y,x]=u if up<=dn else v
    return o
def idle():
    a=pose('idle'); return longer(a,[29,31,33,40,41,41],inside(a.shape,P(0,27,27,27,27,60,0,60),P(20,24,31,24,30,31,20,31)))
def cast():
    a=pose('cast'); return longer(a,[28,30,32,38,39,40],inside(a.shape,P(0,26,24,26,24,60,0,60)))
BLADE=P(0,44,16,33,27,27,36,23,60,10,62,13,38,30,26,34,10,43,0,46)
def hurt():
    a=pose('hurt'); own=inside(a.shape,P(0,43,16,34,28,27,30,32,20,38,8,44,0,47)); body=patch(a,own); body[36:40,17:22]=body[40,17:22]; body[35:37,17:23]=[14,15,15,15,223,14]; n=[28,30,32,40,41,42]
    b=longer(body,n,np.zeros_like(own)); o=b.copy(); w=np.where(own,a,0); h=a.shape[0]; o[:h]=np.where(w>0,w,o[:h]); return o
ARM=P(0,24,33,24,39,18,40,12,46,12,46,17,42,19,41,25,38,33,0,42)
def attack():
    """67 dots wide and a frame is 64: three go from the middle of the near blade, its hilt and point are whole"""
    a=pose('attack_end'); a=longer(a,[25,27,29,36],inside(a.shape,P(0,24,39,24,39,33,0,45))); o=np.zeros_like(a); o[:,3:]=a[:,3:]; o[:,:17]=0; o[:-1,3:17]=a[1:,:14]; return o[:,3:]
def leap():
    """in the air: head, streaming hair and bent legs of his attack, with the arm and the twin blade of his standing pose across her"""
    a=pose('attack_end'); i=pose('idle'); H=60; o=np.zeros((H,72),'uint8')
    b=np.where(inside(a.shape,P(0,24,38,18,38,13,44,13,44,20,40,27,38,45,0,45),P(53,20,70,17,70,24,53,24)),0,a)
    b=np.concatenate([b[:26],b[26:27],b[26:29],b[28:]])
    w=np.where(inside(i.shape,P(29,13,37,13,37,20,31,24,31,31,24,31,0,48,0,46,24,27,30,20),P(0,48,0,45,24,27,34,20,48,11,57,4,57,7,50,13,37,24,30,28,24,33,3,48)),i,0)
    far=b.copy(); o[4:4+b.shape[0],:b.shape[1]]=far; r=o[3:3+w.shape[0],8:8+w.shape[1]]; r[w>0]=w[w>0]; return o
def strands(m,x_of,seed=0):
    """hair in his own five tones over the mask: locks run down it, lit at the crown and dark at the edges"""
    o=np.zeros(m.shape,'uint8'); ys=np.nonzero(m)[0]; y0,y1=ys.min(),ys.max()
    for y in range(y0,y1+1):
        xs=np.nonzero(m[y])[0]
        if not len(xs): continue
        l,r=xs.min(),xs.max()
        for x in xs:
            u=(x-l+.5)/(r-l+1); t=(y-y0)/max(1,y1-y0); v=.66+.27*np.sin(2*np.pi*(2.1*u+.3*t)+seed)-.75*abs(u-.45)**1.3-.14*t+(.3 if .06<t<.2 and .25<u<.65 else 0)
            k=int(np.digitize(v,(.18,.42,.66,.95))); o[y,x]=HAIR[0 if x in(l,r) or y in(y0,y1) else k]
    return o
def behind(a,face,mane,own):
    """from behind: turned round, hair over the face and down her back, the blade on the far side of her"""
    w=np.where(own,a,0); b=np.where(own,0,a); m=np.zeros(a.shape,bool)
    m|=inside(a.shape,mane); head=inside(a.shape,face)&(a>0); m|=head; h=strands(m,None); o=np.where(b>0,b,w); o=np.where(h>0,h,o); return o[:,::-1]
def idle_back():
    a=idle(); own=inside(a.shape,P(0,48,0,45,24,27,34,20,48,11,57,4,57,7,50,13,37,24,31,27,24,33,3,48))&~inside(a.shape,P(24,25,31,25,29,31,24,31))
    return behind(a,P(32,0,49,0,49,13,32,13),P(34,8,47,8,47,16,46,23,44,28,42,33,40,30,37,25,35,17),own)
def cast_back():
    a=cast(); own=inside(a.shape,P(0,47,0,45,22,28,34,17,46,10,57,4,57,7,42,18,30,26,24,32,3,47))
    return behind(a,P(22,0,42,0,42,14,22,14),P(25,8,38,8,39,16,38,23,35,29,33,34,31,31,27,25,25,17),own)
def turned(a,face):
    """side-on poses from behind: his own hair stays, and only her face goes under it, lock by lock from the hair above"""
    m=inside(a.shape,face)&(a>0)&~np.isin(a,HAIR); m|=inside(a.shape,face)&(a==15); o=a.copy(); ys=np.nonzero(m)[0]; y1=ys.max()
    for y,x in zip(*np.nonzero(m)): k=.55+.38*np.sin(x*1.25+y*.22)-.3*((y-ys.min())/max(1,y1-ys.min()))**2; o[y,x]=HAIR[int(np.digitize(k,(.12,.42,.72)))]
    return o[:,::-1]
def attack_back(): return turned(attack(),P(33,3,43,3,43,11,33,12))
def leap_back(): return turned(leap(),P(36,7,46,7,46,15,36,16))
def hurt_back():
    a=hurt(); m=inside(a.shape,P(12,13,24,13,24,27,12,27)); a[m&(a==180)]=219; a[m&(a==95)]=13; a[m&(a==52)]=218      # her back is armoured: no bare front from behind
    return turned(a,P(17,3,28,3,28,12,17,12))
def frame(a,left,foot=62):
    o=np.zeros((64,64),'uint8'); ys,xs=np.nonzero(a); a=a[:ys.max()+1]; y0=foot-a.shape[0]+1
    for y,x in zip(*np.nonzero(a)):
        if 0<=y0+y<64 and 0<=left+x<64: o[y0+y,left+x]=a[y,x]
    from scipy.ndimage import label; ids,k=label(o>0,np.ones((3,3))); size=np.bincount(ids.ravel()); o[(size[ids]<5)&(ids>0)]=0; return o
def blade(a):
    """the twin blade and the hand on it, in a standing frame: its own colours, and what touches them along its line"""
    red=np.isin(a,(88,131,40,46,82,39,89,9,90,124,51,94)); ys,xs=np.nonzero(red); k,c=np.polyfit(xs,ys,1); g=np.mgrid[:64,:64]; d=abs(g[0]-k*g[1]-c)/np.hypot(k,1); return (a>0)&(d<2.6)&~np.isin(a,HAIR)
def breath(a,n):
    """upper, middle, lower, as the others (frame 0 26, 2 12, 4 26, 2 12); the blade is one stiff piece and goes with the middle"""
    if not n: return a
    h=blade(a); o=LE.rise(patch(a,h),n,(33,40,50)); m=np.zeros_like(a); m[:63]=np.where(h,a,0)[1:]; o[m>0]=m[m>0]
    for y in range(1,63):                                            # no pinholes
        for x in range(1,63):
            if not o[y,x] and a[y,x] and o[y-1,x] and o[y+1,x] and (o[y,x-1] or o[y,x+1]): o[y,x]=o[y-1,x]
    return o
POSES=[('standing',lambda:frame(idle(),1)),('cast',lambda:frame(cast(),3)),('leap',lambda:frame(leap(),-5,57)),('attack',lambda:frame(attack(),0)),('hurt',lambda:frame(hurt(),1)),
 ('standing, back',lambda:frame(idle_back(),6)),('cast, back',lambda:frame(cast_back(),4)),('leap, back',lambda:frame(leap_back(),-2,57)),('attack, back',lambda:frame(attack_back(),0)),('hurt, back',lambda:frame(hurt_back(),1))]
def sheet(name):
    z=6; f_=ImageFont.load_default(26); o=Image.new('RGB',(6*390,2*430),(70,62,96)); d=ImageDraw.Draw(o)
    for k,(n,a) in enumerate(POSES+[('Achlys',lambda:LE.frame(LE.idle(),9))]):
        c,r=(5,0) if k==10 else (k%5,k//5); show(o,a(),c*390+4,r*430+40,z); d.text((c*390+110,r*430+4),n,fill='white',font=f_)
    o.save(name)
if __name__=='__main__': sheet(sys.argv[1])
