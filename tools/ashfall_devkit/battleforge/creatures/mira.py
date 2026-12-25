"""Mira, of Vaelen's guard: the author's own sprites (battleforge/art/mira, 25 December 2026) on the battle palette. He has no picture of her from behind, so each pose is turned round and her own
long hair falls where her face and front were, in his tones; hands, boots, ribbon and sword are his. Her upright wind-up is her casting pose (his word).      mira.py SHEET.png [idle]"""
import sys,os; sys.path.insert(0,os.path.dirname(__file__)); from palettes import *; import leda as L, heads as HD, colorsys
from scipy.ndimage import label
ART=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../art/mira/')
def raw(n): a=np.array(Image.open(ART+n+'.png').convert('RGBA')); a[a[...,3]<=40]=0; return L.box(a)
HAIR=(45,52,95,102); BOOT=(38,81,82,9); SKIN=(88,10,138,180)
def kind(c):
    r,g,b=(int(v) for v in c); h,l,q=colorsys.rgb_to_hls(r/255,g/255,b/255)
    if r-g>60 and r-b<150 and (h>.84 or h<.02) and l<.5 and q>.55 and r-b<=.62*r+20 and b>g+12: return 'boot'
    if r>205 and g>150 and (l>.86 and r-b<60 or h<.062) and r-b>12: return 'skin'
    if .02<h<.19 and r>150 and g>112 and r-b>34 or (h<.05 or h>.94) and 80<=r<=160 and .12<q<.5 and g>40: return 'hair'
    return ''
def battle(a):
    """on the shared battle palette: hair on one ramp and boots on one, all else to the nearest colour"""
    o=np.zeros(a.shape[:2],'uint8')
    for y,x in zip(*np.nonzero(a[...,3])):
        c=tuple(int(v) for v in a[y,x,:3]); k=kind(c); l=.3*c[0]+.59*c[1]+.11*c[2]
        o[y,x]=HAIR[int(np.digitize(l,(82,130,190)))] if k=='hair' else BOOT[int(np.digitize(l,(24,42,58)))] if k=='boot' else SKIN[int(np.digitize(l,(150,196,228)))] if k=='skin' else near(c)
    return o
TONE=[(96,48,56),(144,80,88),(184,136,112),(224,176,128),(232,232,144)]
# where her head's left edge is in each picture (the head is the same drawing in all of them), and how far down her hair falls behind
HEAD=dict(idle=(24,33),jump_windup=(6,31),vertical_end=(28,30),hurt=(32,31),vertical_windup=(5,32))
def turned(n):
    """the same pose from behind"""
    a=raw(n)[:,::-1].copy(); h_,w_=a.shape[:2]; hx,low=HEAD[n]; c=w_-1-hx-11.5; face=a.copy()            # c: the middle of her head, turned round
    hands=np.zeros((h_,w_),bool); ribbon=hands.copy()
    for y,x in zip(*np.nonzero(a[...,3])):
        r,g,b=(int(v) for v in a[y,x,:3]); ribbon[y,x]=g>r+18 and y<=10; hands[y,x]=(kind((r,g,b))=='boot' or abs(r-g)<18 and abs(g-b)<22 and r<170) and y>=17 and abs(x-c)>9.5 or abs(x-c)>13.5 and kind((r,g,b))!='hair'
    out=a.copy()
    # her hair from behind: round over the crown, in at the neck, full again below it, then to a point, and drawn over toward the tail she wears at her side
    ys=[0,4,9,13,17,22,27,low-1,low+3]; wide=[6,11,12,11.4,8.6,9.4,8.2,4.6,.6]; lean=[0,0,0,0,-.4,-1.4,-2.8,-4.6,-6]
    for y in range(0,low+4):
        half=float(np.interp(y,ys,wide)); mid=c+float(np.interp(y,ys,lean)); t=y/low
        for x in range(w_):
            u=(x-mid)/half
            if abs(u)>1: continue
            if y<9 and not a[y,x,3]: continue
            fan=np.arctan2(x-mid,(y+5)*.75) if y<13 else u*1.02; s_=fan*6.4+.7*np.sin(y*.21+u*1.3); v=.60+.38*np.sin(s_*2.15+.9)-.24*max(0,u)-.10*abs(u)-.10*t+.26*np.exp(-((y-6.5)/2.2)**2)*(abs(u)<.75)
            if 13<=y<=18: v-=.14*(1-abs(y-15.5)/3)
            tone=TONE[int(np.clip(np.digitize(v,(.12,.32,.54,.76)),0,4))] if abs(u)*half<half-.9 else TONE[0 if y>9 else 1]; out[y,x]=(*tone,255)
    for m in (hands,ribbon): out[m]=face[m]
    return out
def frame(a,left,foot=62,shift=0):
    o=np.zeros((64,64),'uint8'); q=battle(a); h_,w_=q.shape; y0=foot-h_+1
    for y,x in zip(*np.nonzero(q)):
        if 0<=y0+y<64 and 0<=left+x<64: o[y0+y,left+x]=q[y,x]
    return o
def fit(a,blade_right=False):
    """no wider than a frame: what is over goes from the middle of the blade"""
    over=a.shape[1]-64
    if over<=0: return a
    k=a.shape[1]-13 if blade_right else 8; return np.concatenate([a[:,:k],a[:,k+over:]],1)
def pose(n,back=False):
    a=turned(n) if back else raw(n); a=fit(a,(n not in('jump_windup','vertical_windup'))==back); left=(64-a.shape[1])//2; return frame(a,left,58 if n=='jump_windup' else 62)
POSES=[(t+s,lambda n=n,b=b:pose(n,b)) for t,n in (('stand','idle'),('cast','vertical_windup'),('wind-up','jump_windup'),('attack','vertical_end'),('hurt','hurt')) for s,b in ((', front',False),(', back',True))]
def sheet(name):
    z=5; f_=ImageFont.load_default(22); o=Image.new('RGB',(5*326,2*360),(70,62,96)); d=ImageDraw.Draw(o)
    for k,(n,a) in enumerate(POSES): i,j=k//2,k%2; show(o,a(),i*326+3,j*360+32,z); d.text((i*326+90,j*360+4),n,fill='white',font=f_)
    o.save(name)
def idles(name):
    z=5; f_=ImageFont.load_default(22); o=Image.new('RGB',(3*326,2*360),(70,62,96)); d=ImageDraw.Draw(o)
    for j,b in enumerate((False,True)):
        a=pose('idle',b)
        for n,t in enumerate(('breath out','halfway','breath in')): show(o,breath(a,n,b),n*326+3,j*360+32,z); d.text((n*326+60,j*360+4),('back, ' if b else 'front, ')+t,fill='white',font=f_)
    o.save(name)
def breath(a,n,back): return L.breath(a,n,-1 if back else 1,set(HAIR),1)      # the tail at her side swings as Leda's cape does
if __name__=='__main__': (idles if len(sys.argv)>2 else sheet)(sys.argv[1])
