"""Achlys, of Vaelen's guard: the author's own sprites (battleforge/art/achlys, 25 December 2026), put on the battle palette and into 64 by 64 frames. Nothing of hers is redrawn.
Her standing pose from behind is made of his own pieces: the back of the wind-up, with the sword of the standing pose on the side it is held on.      achlys.py SHEET.png"""
import sys,os; sys.path.insert(0,os.path.dirname(__file__)); from palettes import *
ART=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../art/achlys/')
def raw(n): a=np.array(Image.open(ART+n+'.png').convert('RGBA')); a[a[...,3]<=40]=0; return a
def box(a): y,x=np.nonzero(a[...,3]); return a[y.min():y.max()+1,x.min():x.max()+1]
def wipe(a,*polys):
    m=Image.new('L',(a.shape[1],a.shape[0])); d=ImageDraw.Draw(m)
    for p in polys: d.polygon(p,fill=1)
    a=a.copy(); a[np.asarray(m)>0]=0; return a
def only(a,*polys): b=wipe(a,*polys); o=a.copy(); o[b[...,3]>0]=0; return o
P=lambda *v:list(zip(v[::2],v[1::2]))
def battle(a):
    """On the shared battle palette, cloth by cloth: her cape stays white and her hair pale, instead of each dot going to whichever pink or green lies nearest. The light and shade are his."""
    import colorsys; from scipy.ndimage import gaussian_filter
    H,W=a.shape[:2]; o=np.zeros((H,W),'uint8'); K={}; on=a[...,3]>0; L=(a[...,:3].astype(float)@(.3,.59,.11))*on
    for y,x in zip(*np.nonzero(on)):
        r,g,b=(int(v) for v in a[y,x,:3]); h,l,q=colorsys.rgb_to_hls(r/255,g/255,b/255); d=max(r,g,b)-min(r,g,b)
        K[y,x]='hair' if l>.62 and r-b>=16 and d<70 else 'cape' if l>.80 and d<16 else 'lining' if .5<l<=.80 and 6<=d<26 and r>=g else 'leather' if .04<h<.12 and d>30 and l<.66 else 'as it is'
    TONES=dict(hair=(95,138,138,180),cape=(223,173,15,15),lining=(222,14,130,130),leather=(211,45,52,95)); CUT=dict(hair=(176,208,226),cape=(224,230,232),lining=(140,160,178),leather=(52,88,132))
    for n,t in TONES.items():
        m=np.zeros((H,W),bool)
        for p,c in K.items(): m[p]=c==n
        w=gaussian_filter(m.astype(float),.6); l=gaussian_filter(np.where(m,L,0.),.6)/np.maximum(w,1e-6)
        for y,x in zip(*np.nonzero(m)): o[y,x]=t[int(np.digitize(l[y,x],CUT[n]))]
    # folds in the cape and strands in the hair, as Vaelen has them, inside his own shapes: the flat cloth of a large sprite reads as paper at this size
    from scipy.ndimage import label
    for n,(tones,cut,waves,slant,least) in dict(cape=((14,223,173,15),(.16,.40,.62),2.6,.10,60),hair=((52,95,138,180),(.10,.34,.72),3.3,.05,40)).items():
        m=np.zeros((H,W),bool)
        for p,c in K.items(): m[p]=c==n
        ids,k=label(m); size=np.bincount(ids.ravel()); lots=[i for i in range(1,k+1) if size[i]>=least]
        if n=='hair' and lots: lots=[min(lots,key=lambda i:np.nonzero(ids==i)[0].min())]
        for i in lots:
            ys=np.nonzero(ids==i)[0]; y0,y1=ys.min(),ys.max()
            for y in range(y0,y1+1):
                xs=np.nonzero(ids[y]==i)[0]
                if not len(xs): continue
                l_,r_=xs.min(),xs.max(); t=(y-y0)/max(1,y1-y0)
                for x in xs:
                    u=(x-l_+.5)/(r_-l_+1); deep=min(1,.35+t*1.1) if n=='cape' else 1
                    v=.66+.40*np.sin(2*np.pi*(waves*u+slant*(y-y0)*.35)+.6)*deep-.16*abs(u-.4)*2-(.16*t if n=='cape' else .06*t)
                    if n=='hair' and t<.22 and .30<u<.72: v+=.28
                    edge=x in(l_,r_) or y==y1 or not m[min(H-1,y+1),x] and n=='cape'
                    o[y,x]=tones[max(0,int(np.digitize(v,cut))-(1 if edge else 0))]
    for (y,x),c in K.items():
        if c=='as it is': o[y,x]=near(tuple(int(v) for v in a[y,x,:3]))
    return o
def frame(a,left,foot=62):
    """in a 64 by 64 frame, her feet on the line the others stand on"""
    o=np.zeros((64,64),'uint8'); h,w=a.shape[:2]; y0=foot-h+1; q=battle(a)
    for y,x in zip(*np.nonzero(a[...,3])):
        if 0<=y0+y<64 and 0<=left+x<64: o[y0+y,left+x]=q[y,x]
    return o
def grid(a,name,k=12):
    im=Image.fromarray(a).resize((a.shape[1]*k,a.shape[0]*k),0); w=Image.new('RGB',(im.width+30,im.height+20),(70,62,96)); w.paste(im,(30,20),im); d=ImageDraw.Draw(w)
    for t in range(0,a.shape[1],5): d.text((30+t*k,4),str(t),fill='yellow')
    for t in range(0,a.shape[0],5): d.text((2,20+t*k),str(t),fill='yellow')
    w.save(name)
def idle(): return box(raw('idle'))
def back(cast=False):
    """from behind, the sword held up as in the standing pose. She holds it in her left hand, which is on our right from the front and on our left from behind."""
    w,i=box(raw('windup')),idle(); C=np.zeros((72,96,4),'uint8')
    b=wipe(w,P(0,0,48,0,48,14,0,14),P(40,0,48,0,48,33,40,33)); b=b[:,::-1]                         # her cape, hair and legs, without the raised arm and sword; the head's middle is at column 15
    crown=only(i,P(8,1,21,1,21,7,8,7))                                                            # the top of her head was hidden by the sword: the standing pose has it
    crown[:,:]=np.where((np.mgrid[:crown.shape[0],:crown.shape[1]][0]<=7)[...,None],crown,0)
    sword=only(i,P(23,16,30,8,40,0,43,0,43,6,28,23,24,25,19,30,19,20))[:,::-1]                     # blade, hilt, hand and forearm of the standing pose, turned round; the head's middle is at column 28
    if cast: sword=only(box(raw('block')),P(25,16,43,12,43,21,34,27,25,27),P(0,31,5,30,8,32,8,35,0,37),P(8,30,25,23,25,28,8,34))[:,::-1]      # the author: "block can be used for cast"; the blade lies across her, before her, so her cape hides its middle
    def lay(q,x,y):
        h_,w_=q.shape[:2]; r=C[y:y+h_,x:x+w_]; m=q[...,3]>0; r[m]=q[m]
    lay(sword,*((45-25,8+3) if cast else (45-28,7+4))); lay(b,45-15,4); lay(crown,45-15,7+4)
    return box(C)
def rise(a,n,cuts,hold=None):
    """The breathing, in whole pieces: upper (head, chest), middle (waist), lower (thighs, hem) and the feet, which stay. n 0 out, 1 half, 2 in. Nothing bends: `hold` marks the hand and its sword, one piece
    that goes with the middle. (The first try slid the cape and hair row by row, "the wavy idle is bad", the author, 25 December 2026.)   frame 0 26, 2 12, 4 26, 2 12."""
    if not n: return a
    up=((1,1,0),(2,1,1))[n-1]; o=np.zeros_like(a); body=a.copy()
    if hold is not None: body[hold]=0
    for y in range(64): z=0 if y<cuts[0] else 1 if y<cuts[1] else 2 if y<cuts[2] else 3; o[y]=body[min(63,y+(up[z] if z<3 else 0))]
    if hold is not None:
        h=np.where(hold,a,0); m=np.zeros_like(a); m[:64-up[1]]=h[up[1]:]; o=np.where(m>0,m,o)
    return o
def breath(a,n,side=0): return rise(a,n,(37,47,56))
def attack_end():
    """His picture is 82 dots wide and a frame is 64. Her sword arm comes in twelve dots, behind her cape, and seven go from the middle of the blade; its hilt and point are whole."""
    a=box(raw('attack_end')); h_,w_=a.shape[:2]; arm=P(33,21,38,14,42,18,82,30,82,43,46,43,30,29); s_=only(a,arm); b=wipe(a,arm); s_=np.concatenate([s_[:,:62],s_[:,69:],np.zeros((h_,7,4),'uint8')],1)
    o=np.zeros_like(a); o[:,:w_-12]=s_[:,12:]; m=b[...,3]>0; o[m]=b[m]; return box(o)
def windup_front():
    """his standing pose with the arm and sword of his wind-up over her head"""
    w,i=box(raw('windup')),idle(); C=np.zeros((80,96,4),'uint8'); body=wipe(i,P(23,16,30,8,40,0,43,0,43,6,28,23,24,25,21,24,21,20))
    arm=only(w,P(0,0,48,0,48,14,40,14,40,10,36,9,35,14,24,14,0,8),P(39,12,48,12,48,33,40,33,40,14))
    def lay(q,x,y):
        h_,w_=q.shape[:2]; r_=C[y:y+h_,x:x+w_]; m=q[...,3]>0; r_[m]=q[m]
    lay(body,24,10); lay(arm,24+15-34,0+1); return box(C)
def hurt_back():
    """his hurt pose from behind: her back as he drew it, thrown over in whole pieces, and the sword of the hurt pose fallen to her side"""
    b=back(); h_,w_=b.shape[:2]; x=np.nonzero(b[-1,:,3])[0]; b=wipe(b,P(0,0,17,0,24,17,24,30,0,30)); C=np.zeros((h_+4,w_+40,4),'uint8')
    for y in range(h_): d=6 if y<17 else 4 if y<26 else 2 if y<37 else 0; C[y+4 if y<0 else y,14+d:14+d+w_]=b[y]
    sw=only(box(raw('hurt')),P(19,36,28,36,42,48,42,52,34,51,21,41))[:,::-1]; q=np.nonzero(sw[...,3]); y0,x0=q[0].min(),q[1].min(); sw=sw[y0:q[0].max()+1,x0:q[1].max()+1]
    H,W=sw.shape[:2]; r_=C[24:24+H,18:18+W]; m=(sw[...,3]>0)&(r_[...,3]==0); r_[m]=sw[m]; return box(C)
POSES=[('front',lambda:frame(idle(),10)),('back',lambda:frame(back(),8)),('cast, front',lambda:frame(box(raw('block')),10)),('cast, back',lambda:frame(back(True),11)),('wind-up, front',lambda:frame(windup_front(),0,63)),('wind-up, back',lambda:frame(box(raw('windup')),6,63)),('attack, front',lambda:frame(box(raw('dash')),1)),('attack, back',lambda:frame(attack_end(),0)),('hurt, front',lambda:frame(box(raw('hurt')),12)),('hurt, back',lambda:frame(hurt_back(),4))]
def sheet(name):
    z=5; f_=ImageFont.load_default(24); o=Image.new('RGB',(5*330,2*370),(70,62,96)); d=ImageDraw.Draw(o)
    for k,(n,a) in enumerate(POSES): show(o,a(),k//2*330+4,k%2*370+40,z); d.text((k//2*330+110,k%2*370+6),n,fill='white',font=f_)
    o.save(name)
def idles(name):
    z=6; f_=ImageFont.load_default(24); o=Image.new('RGB',(3*390,2*424),(70,62,96)); d=ImageDraw.Draw(o)
    for r,(w,side) in enumerate((('front',-1),('back',1))):
        a=dict(POSES)[w]()
        for n,t in enumerate(('breath out','halfway','breath in')): show(o,breath(a,n,side),n*390+4,r*424+34,z); d.text((n*390+100,r*424+4),f'{w}, {t}',fill='white',font=f_)
    o.save(name)
if __name__=='__main__': (idles if len(sys.argv)>2 else sheet)(sys.argv[1])
