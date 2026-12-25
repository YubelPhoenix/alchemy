"""Mira, of Vaelen's guard: the author's own sprites (battleforge/art/mira, 25 December 2026) on the battle palette. He has no picture of her from behind, so each pose is turned round and her own
long hair falls where her face and front were, in his tones; hands, boots, ribbon and sword are his. Her upright wind-up is her casting pose (his word).      mira.py SHEET.png [idle]"""
import sys,os; sys.path.insert(0,os.path.dirname(__file__)); from palettes import *; import leda as L, heads as HD, colorsys
from scipy.ndimage import label
ART=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../art/mira/')
def raw(n): a=np.array(Image.open(ART+n+'.png').convert('RGBA')); a[a[...,3]<=40]=0; return L.box(a)
def kind(c):
    r,g,b=(int(v) for v in c); h,l,q=colorsys.rgb_to_hls(r/255,g/255,b/255)
    if r-g>60 and r-b<150 and (h>.84 or h<.02) and l<.5 and q>.55 and r-b<=.62*r+20 and b>g+12: return 'boot'
    if r>205 and g>150 and (l>.86 and r-b<60 or h<.062) and r-b>12: return 'skin'
    if .02<h<.19 and r>150 and g>112 and r-b>34 or (h<.05 or h>.94) and 80<=r<=160 and .12<q<.5 and g>40: return 'hair'
    return ''
# Her colours, matched by eye (the author: "her colors got messed"): each of his main colours has its own place on the battle palette; any other goes where the nearest of these goes.
TABLE={(96,47,56):45,(145,81,88):52,(180,135,113):95,(219,177,128):95,(227,208,137):102,(235,240,148):144,(118,76,63):45,(132,45,64):45,(144,70,71):45,(198,138,107):52,(222,181,140):95,      # hair
 (254,250,225):180,(255,231,205):138,(239,203,173):138,(232,176,160):131,(192,129,120):88,(162,75,88):45,(173,57,83):46,(252,176,204):132,                                                    # skin, eyes
 (74,0,39):39,(94,0,51):39,(115,0,73):39,(150,0,79):40,(172,0,112):40,(200,0,105):82,(210,0,109):82,(58,0,22):18,(44,0,12):18,(38,0,15):18,(14,0,6):1,(53,0,36):18,                          # boots, sleeves
 (108,19,32):12,(83,12,29):18,(70,21,30):18,(92,35,48):45,
 (250,248,250):15,(242,234,241):173,(220,198,216):223,(193,152,186):166,(144,87,134):124,(82,50,76):81,(84,64,89):81,(48,39,60):37,(28,19,40):217,(12,3,24):1,                                 # her top
 (69,46,124):80,(101,78,156):123,(165,165,181):130,(130,130,152):14,(97,97,119):220,(65,65,87):13,(200,200,211):223,(226,232,111):102,                                                         # belt
 (1,1,1):1,(27,38,30):218,(53,53,53):13,(57,56,49):13,(73,70,71):219,(85,85,85):219,(96,91,93):220,(116,110,112):87,(140,138,140):14,                                                          # gloves
 (70,47,42):218,(68,38,42):218,(93,70,65):219,(120,96,86):220,(146,121,106):222,(174,164,142):130,(207,201,180):173,                                                                          # the sword
 (43,106,79):6,(79,152,116):92,(108,191,147):92,(136,206,170):135}                                                                                                                            # the green in her hair
_KEYS=np.array(list(TABLE),float); _PLACE=list(TABLE.values()); _met={}
def place(c):
    if c not in _met: d=_KEYS-np.array(c,float); _met[c]=_PLACE[int(np.argmin((d*d*(.35,.5,.25)).sum(1)))]
    return _met[c]
def battle(a):
    o=np.zeros(a.shape[:2],'uint8')
    for y,x in zip(*np.nonzero(a[...,3])): o[y,x]=place(tuple(int(v) for v in a[y,x,:3]))
    return o
TONE=[(96,47,56),(145,81,88),(219,177,128),(227,208,137),(235,240,148)]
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
def breath(a,n,back):
    """in whole pieces, never row by row (the author: "the wavy idle is bad"); the sword and the hand that holds it are one piece"""
    hold=np.zeros((64,64),bool); Y,X=np.mgrid[:64,:64]; X=66-X if back else X; hold=(X<=25)|(X<=30)&(Y>=40); return L.rise(a,n,(41,50,57),hold)
if __name__=='__main__': (idles if len(sys.argv)>2 else sheet)(sys.argv[1])
