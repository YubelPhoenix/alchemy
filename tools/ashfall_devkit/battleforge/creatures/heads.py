"""Whole heads for the women made from the Siren (steward.py, vaelen.py), and their breathing (the author, 23 December: dots for eyes, pixels missing from the head, no breath).
Taking the horns and ears off left the Siren's skull chipped and flat, so the head is drawn whole here and laid over hers; the body stays the Siren's.
o1234 hair from its outline to its shine, abc skin, L lash, W the white and E the colour of the eye."""
import sys; sys.path.insert(0,__import__('os').path.dirname(__file__)); from palettes import *
TOP='''....o1221o....
..o12333221o..
.o1233433221o.
.o2343343322o.
o123433433221o
o233433243321o
'''
PART=TOP+'''o232332243232o
o23233b323321o
o2323cbcb2321o
'''
SWEPT='''....11.2o1....
..o1233221.1..
..123432321o..
.o2343243221o.
.12432343232o.
o2343234243211
o234234324321o
o2342342b2432o
1232b23bc3431o
'''
# The eye is Mia's, pixel for pixel in its tones (the author, 24 December: ours lacked what hers have): the dark half is a deep shade of the eye's own
# colour, never black; the light half goes from middling to bright to pale to white; a glint over it, a third line of soft grey beside the dark one, and the far eye fades downward.
EYES='''o232bbWhcbb21o
o232cbEDhcD21o
o232cbBDhcx21o
o232ccPDicy21o
'''                                      # as the originals draw them (sword_girl, Menardi, Jenna): one upright line, its colour and white beside it, the far eye a line at the edge; three tall, with no lid over it (the author, 24 December: a lid made them look too long); no mouth
# never shut: in Golden Sun nobody closes their eyes when they are struck (the author, 24 December)
JAW='''o232ccWPccb21o
.o232cccb.21o.
.o22..bb...2o.
..o2..bb..2o..
'''
JAWS='''1232ccWPccb241
12322cccb.2231
.232..bb...31.
.13...bb...21.
'''
BACK='''....o1221o....
..o12233221o..
.o1223443221..
.o1234344321o.
.123343433221.
.123343423321.
.123243423221.
.123242323221.
'''
FALL='''....11.21o....
...12332221...
..1234323321..
.123433423321.
.123423433231.
12343243243221
12342343243231
12342342342321
12324342342321
13234323432321
12324323423231
12323423423221
1231432342321.
.231342324231.
.132341324221.
..12.4132.31..
..1..31.2..1..
.....2........
'''
RAMP={'o':('silver',45),'1':('silver',88),'2':('silver',135),'3':('silver',190),'4':('silver',250),'a':('skin',95),'b':('skin',165),'c':('skin',225),'L':('lash',30),'W':('lash',255),'l':('lid',90),'E':('iris',95),'B':('iris',175),'P':('iris',225),'D':('iris',22),'h':('third',112),'i':('third',150),'x':('iris',60),'y':('skin',110),'e':('iris',190)}
VV.R.update(third=[(24,24,24),(96,96,96),(144,136,136),(208,200,192)]); VV.R.update(lid=[(56,32,24),(112,72,56),(152,104,80),(200,152,120)]); VV.R.update(lash=[(8,8,8),(56,40,48),(160,152,168),(255,255,255)],iris=[(56,0,88),(112,48,176),(176,88,248),(232,208,255)])
GOLDEN={'o':52,'1':52,'2':59,'3':102,'4':144}                                          # the Archon's hair, in the colours of its own long strands
def draw(t,x0,y0,gold=False):
    a=np.zeros((64,64),'uint8')
    for y,r in enumerate(t.split()):
        for x,c in enumerate(r):
            if c!='.' and 0<=y0+y<64 and 0<=x0+x<64: a[y0+y,x0+x]=GOLDEN[c] if gold and c in GOLDEN else rc(*RAMP[c])
    return a
# where the head sits in each of the Siren's frames: left edge and top
AT={0:(25,8),10:(29,10),12:(30,9),14:(30,9),16:(31,11),1:(28,9),11:(23,11),13:(24,10),15:(23,10),17:(23,10)}
def alive(a,n,cloth=(),legs=(),whole=False):
    """n 0 out, 1 half, 2 in. The whole of her breathes, as the originals do: chest, shoulders and head rise, the hips follow, the knees give, the skirt or cape swings, and only the feet stay.
    Without the sword, which the caller moves with her hand."""
    if not n: return a
    o=np.zeros_like(a); lift=lambda y:(n if y<37 else n-1 if y<49 else 0)
    for y in range(64): o[y]=a[min(63,y+lift(y))]
    out=o.copy()
    if whole:                                                                # a gown or a cape from behind: everything below the hips swings as one
        for y in range(46,61):
            dx=(1 if y>=52 else 0) if n==1 else (1 if y<56 else 2)
            if dx: out[y,:64-dx]=o[y,dx:]; out[y,64-dx:]=0
        return out
    for y in range(40,63):                                                   # cloth swings away from the way she faces, more toward the hem
        dx=(1 if y>=50 else 0) if n==1 else (1 if y<54 else 2)
        if not dx or not len(cloth): continue
        m=np.isin(o[y],list(cloth)); xs=np.nonzero(m)[0]
        if not len(xs): continue
        runs=np.split(xs,np.nonzero(np.diff(xs)>1)[0]+1)
        for r in runs:                                                       # each fold slides whole, and its near edge stretches after it
            a_,b_=int(r[0]),int(r[-1])
            if b_-a_<2: continue
            for x in range(a_-dx,b_+1):
                if x<0: continue
                if x<a_ and o[y,x] and x!=a_-dx: continue
                if x<a_ and o[y,x]: continue
                out[y,x]=o[y,min(b_,x+dx)]
    if len(legs):
        for y in range(43,56):                                               # the knees give a little
            dx=1 if n==2 or 47<=y<53 else 0
            if not dx: continue
            m=np.isin(out[y],list(legs)); r=out[y].copy(); r[m]=0
            for x in np.nonzero(m)[0]:
                if x+dx<64: r[x+dx]=out[y,x]
            back=(out[y]>0)&(r==0); xs=np.nonzero(out[y])[0]; r[back&(np.arange(64)>xs[0])]=out[y][back&(np.arange(64)>xs[0])]; out[y]=r
    return out
def chin(a,k):
    """under her jaw there was a black corner of the Siren's mouth"""
    if k not in AT or k%2: return a
    x0,y0=AT[k]; a=a.copy(); SKIN_={rc('skin',l) for l in range(256)}
    for y in range(y0+13,y0+18):
        for x in range(x0+3,x0+13):
            p_=VV.PH[a[y,x]]
            if a[y,x] and (p_[2]<96 or 45<p_[0]<130) and any(int(a[y,x+d]) in SKIN_ for d in (-2,-1,1,2) if 0<=x+d<64): a[y,x]=rc('skin',175)     # the soft shade of her own neck: darker, it looked like a mouth
    return a
def head(a,k,style):
    """a with a whole head; style 'swept' (the steward: short behind) or 'part' (the Archon: her long hair goes on down)"""
    x0,y0=AT[k]; f=k%2==0; hair={rc('silver',l) for l in range(256)}|{rc('robe',l) for l in range(256)}; a=a.copy()
    t=((PART if style=='part' else SWEPT)+EYES+(JAW if style=='part' else JAWS)) if f else FALL if style=='swept' else BACK
    n=len(t.split()); low=y0+(9 if f else n-1 if style=='part' else n-3)
    for y in range(0,min(64,low+1)):                                         # the old skull, its corners and what the horns left
        for x in range(max(0,x0-5),min(64,x0+19)):
            if a[y,x] and (f or int(a[y,x]) in hair or y<y0+4 or VV.PH[a[y,x]][2]<70) and not (y>y0+8 and (x<x0-1 or x>x0+14) and int(a[y,x]) not in hair): a[y,x]=0
    if not f:                                                                # her ear stuck out past the hair
        for y in range(y0+9):
            for x in range(max(0,x0-4),min(64,x0+18)):
                if a[y,x] and int(a[y,x]) not in hair: a[y,x]=0
    return stack(a,draw(t,x0,y0,style=='part'))
def cloth(a,where):
    """the robe as cloth: broad soft folds instead of the strands of the hair it was made from; where: the pixels that are robe"""
    o=a.copy(); R={rc('robe',l) for l in range(256)}
    for y in range(64):
        xs=[x for x in range(64) if (x,y) in where and int(a[y,x]) in R]
        if not xs: continue
        run=[[xs[0]]]
        for x in xs[1:]:
            if x-run[-1][-1]<=3: run[-1].append(x)
            else: run.append([x])
        for r in run:
            for x in r:
                l=112+42*np.sin((x-(y-20)*.22)*.62)-(y-20)*.7
                o[y,x]=rc('robe',l*.4 if x in(r[0],r[-1]) and len(r)>4 else l)
    return o
def tidy(a,small=4):
    """no loose specks: anything of fewer than `small` pixels that touches nothing goes"""
    o=a.copy(); seen=set()
    for p in zip(*np.nonzero(a)):
        if p in seen: continue
        seen.add(p); lot=[p]
        for y,x in lot:
            for q in ((y+i,x+j) for i in(-1,0,1) for j in(-1,0,1)):
                if q not in seen and 0<=q[0]<64 and 0<=q[1]<64 and a[q]: seen.add(q); lot.append(q)
        if len(lot)<small:
            for q in lot: o[q]=0
    return o
def clean(a,k):
    """the Archon's long hair without the black dots the horns and tail left in it"""
    x0,y0=AT.get(k,(99,99)); face=k%2==0; o=a.copy(); gold={52,59,95,102,138,144,180}
    for y,x in zip(*np.nonzero(a)):
        if face and y0<=y<y0+15 and x0<=x<x0+14: continue
        if VV.PH[a[y,x]][2]<70 and sum(int(v) in gold for v in a[max(0,y-1):y+2,max(0,x-1):x+2].ravel())>=3: o[y,x]=52
    if face and k in AT:                                                     # and none of its brown across her throat, where it looked like a mouth
        flesh={rc('skin',l) for l in range(256)}; p_=o.copy()
        for y in range(y0+14,y0+18):
            for x in range(x0+4,x0+12):
                if int(p_[y,x])==52 and any(int(p_[y,x-d]) in flesh for d in(1,2)) and any(int(p_[y,x+d]) in flesh for d in(1,2)): o[y,x]=138
    return o
def breathe(a,n,waist=37):
    """n 0 out, 1 half, 2 in: the chest rises and carries the shoulders and head with it; the hands, the sword and the feet stay"""
    if not n: return a
    o=a.copy(); rows=list(range(waist))
    src=lambda y:min(63,y+n if y<waist-9 else y+1 if y<waist-1 and n>1 else y+(n==1 and y<waist-1))
    for y in range(waist): o[y]=a[src(y)]
    return o
