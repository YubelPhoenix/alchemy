"""Nereth's six women at the height the original gives Saturos and Menardi (the author, 25 December 2026: "vaelen looks very tall", and of the first way, the engine's own 0.9: "their faces are dropped in quality").
The engine shrinks by leaving out every tenth row and column wherever it falls: an eye, a ray of the crown. Here the rows that go are chosen: never one of the head, and of the rest those that are most like the row
below them, the same ones for every breath. The head stays dot for dot. Full-size pictures: art/full_size (Vaelen, Maelis, Veyra) and the guard's own files.       nereth_size.py [SHEET.png]"""
import sys,os; sys.path.insert(0,os.path.dirname(__file__)); from palettes import *; import guard_sheets as GS
ART=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../art/full_size/'); OUT='games/tbs/src/graphics/monster/'
def strip(n): a=np.array(Image.open(ART+n+'.png')); return [a[y:y+64] for y in range(0,a.shape[0],64)]
SETS=dict(vaelen=lambda:strip('vaelen'),maelis=lambda:strip('maelis'),swordswoman=lambda:strip('swordswoman'),**GS.ALL)
HEAD={('achlys',6):10,('achlys',7):10}                                    # where a raised sword lies over the head: the row the hair begins
def run(r):
    """the longest unbroken stretch of a row: start, length"""
    best=(0,0); x=0
    while x<64:
        if r[x]:
            e=x
            while e<64 and r[e]: e+=1
            if e-x>best[1]: best=(x,e-x)
            x=e
        else: x+=1
    return best
def head_top(a,key):
    return HEAD[key] if key in HEAD else next(y for y in range(60) if run(a[y]>0)[1]>=7)
def rows(a,key,ratio=.1,head=18):
    """which rows go"""
    top=head_top(a,key); feet=np.nonzero(a.any(1))[0][-1]; n=round((feet-top+1)*ratio); L=VV.pal[a].astype(float); lo,hi=top+head,feet-3
    cost={y:np.abs(L[y]-L[y+1]).sum()+400*(np.count_nonzero(a[y]>0)-np.count_nonzero((a[y]>0)&(a[y+1]>0)))+400*np.count_nonzero((a[y+1]>0)&(a[y]==0)) for y in range(lo,hi)}
    for gap in (5,4,3,2,1):
        out=[]
        for y in sorted(cost,key=cost.get):
            if all(abs(y-q)>=gap for q in out): out.append(y)
            if len(out)==n: return out
    return out
def take(a,out):
    keep=[y for y in range(64) if y not in out]; o=np.zeros_like(a); o[len(out):]=a[keep]; return o
def small(n):
    f=SETS[n](); f=[np.asarray(a) for a in f]; same={2:0,4:0,3:1,5:1,12:10,14:10,13:11,15:11}; pick={}
    for k,a in enumerate(f): pick[k]=pick[same[k]] if k in same else rows(a,(n,k))
    return [take(a,pick[k]) for k,a in enumerate(f)]
def write():
    for n in SETS: im=Image.fromarray(np.vstack(small(n)).astype('uint8'),'P'); im.putpalette(P); im.save(OUT+n+'.png')
def picture(name):
    z=4; ks=(0,1,6,7,8,9,12,16); o=Image.new('RGB',(len(ks)*260,len(SETS)*262),(70,62,96)); d=ImageDraw.Draw(o)
    for r,n in enumerate(SETS):
        q=small(n)
        for i,k in enumerate(ks): show(o,q[k],i*260,r*262+6,z)
        d.text((4,r*262),n,fill='yellow')
    o.save(name)
if __name__=='__main__': picture(sys.argv[1]) if len(sys.argv)>1 else write()
