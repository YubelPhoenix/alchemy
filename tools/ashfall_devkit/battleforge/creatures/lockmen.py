"""Dresk, overseer of the Sunken Lockworks, and his drill-keepers: the Lost Age's brawler and its axe warrior, repainted. Every pose is theirs, so both breathe with the whole
body and strike as they always did. Dresk: an oxblood coat for the white vest, slate breeches, a grey beard. The keepers: an iron shield with one bronze band, no green in the hair, no gay skirt."""
import sys; sys.path.insert(0,__import__('os').path.dirname(__file__)); from palettes import *
from scipy.ndimage import label,distance_transform_edt
VV.R.update(oxblood=[(28,8,16),(84,20,32),(148,44,48),(212,100,84)],slate=[(16,20,36),(44,54,76),(84,98,122),(150,164,184)],grizzle=[(24,24,32),(72,72,84),(128,128,140),(196,196,204)],
 iron=[(16,16,28),(52,52,68),(104,104,124),(176,176,192)],bronze=[(40,24,16),(104,64,24),(176,120,56),(240,200,120)],hide=[(24,16,20),(60,40,40),(104,72,60),(160,120,92)])
BLADE={0:(18,35,33,44),6:(20,8,28,24)}
def dresk(k):
    a=sp('brawler',k); H=np.array([VV.PH[i] if i<224 else (0,0,0) for i in range(256)])[a]; pale=(a>0)&(H[...,1]<70)&(H[...,2]>95); n,c=label(pale,np.ones((3,3))); size=np.bincount(n.ravel()); size[0]=0; vest=n==size.argmax(); Y,X=np.mgrid[:64,:64]
    if k in BLADE: x0,y0,x1,y1=BLADE[k]; vest&=~((X>=x0)&(X<=x1)&(Y>=y0)&(Y<=y1))      # where his own steel touches the white vest
    deep=distance_transform_edt(np.pad(vest,1))[1:-1,1:-1]; vy,vx=np.nonzero(vest); mid=vx.mean() if len(vx) else 32; low=vy.min() if len(vy) else 0
    ys,xs=np.nonzero(a); top,foot=ys.min(),ys.max()
    def f(x,y,h,s,v,l):
        if vest[y,x]: return 'oxblood',(74 if deep[y,x]<1.5 else 118 if deep[y,x]<2.6 else 160)-1.9*(y-low)+(-16 if (x-mid)*(1 if k%2 else -1)<-3 else 10)+(l-215)*.5     # lit from above, folds where the white had grey
        if 135<h<=205 and s>45 and y>top+22: return 'slate',l*1.15          # breeches
        if y<top+16 and s<110 and v<120 and l>18: return 'grizzle',l*1.5+22    # hair and beard
    return recol(a,f)
def keeper(k):
    a=sp('axe_warrior',k)
    def f(x,y,h,s,v,l):
        if 148<h<185 and s>120: return 'iron',l*1.3+40                       # the blue bands of the shield
        if 75<h<=148 and s>60: return ('hide',l*.7) if y<24 else ('bronze',l)      # the green in the hair, the buckle
        if 30<h<=75 and s>120 and v>150: return ('iron',l*.72) if y<46 else ('slate',l*.8)       # the yellow of the shield; of the skirt
        if (h>235 or h<14) and s>150 and v>95: return ('bronze',l*1.5+30) if y<38 else ('slate',l*1.1+20)
    return recol(a,f)
S='games/tbs/src/graphics/sprite/'
def walker(base,out,f):
    """The same man on the map: one of the game's own walkers, in the colours he fights in. f(x,y,top,h,s,v,l) -> (ramp, light) or None."""
    im=Image.open(f'{S}spr_{base}.png'); a=np.asarray(im).copy(); pal=np.array(im.getpalette()[:768]).reshape(-1,3); assert (pal[1:224]==VV.pal[1:224]).all()
    for n in range(a.shape[0]//32):
        g=a[n*32:n*32+32]; ys=np.nonzero(g)[0]
        if not len(ys): continue
        t=ys.min(); g[:]=recol(g,lambda x,y,h,s_,v,l:f(x,y-t,h,s_,v,l,n))
    o=Image.fromarray(a,'P'); o.putpalette(im.getpalette()); o.save(f'{S}spr_{out}.png',transparency=0); open(f'{S}spr_{out}.tsv','w').write(open(f'{S}spr_{base}.tsv').read())
def walk_dresk(x,y,h,s,v,l,n):
    if y<13 and v<110: return 'grizzle',l*1.3+60                               # what hair he has
    if y in(11,12) and 10<=x<=21 and s>40 and v>110: return 'grizzle',l*.62+26   # and his beard
    if y>=13 and s<70: return ('oxblood',l*1.15+14) if y<22 else ('slate',l*1.2)
    if 120<h<200 and y>=13: return 'slate',l*1.2+20
def walk_keeper(x,y,h,s,v,l,n):
    if y>=12 and 120<h<205: return ('hide',l*1.1+34) if y<21 else ('iron',l+20)
    if y>=12 and 205<=h<245 and s>60: return ('bronze',l+10) if y<21 else ('iron',l+10)
    if y>=12 and s<60 and v>120: return 'hide',l*.8
LOCKMEN=(('brawler',dresk,'dresk'),('axe_warrior',keeper,'drill_keeper'))
if __name__=='__main__':
    for n,f,out in LOCKMEN:
        src=Image.open(M+n+'.png'); w=src.width; F=[f(k) for k in range(src.height//w)]; im=Image.fromarray(np.vstack(F),'P'); im.putpalette(src.getpalette()); im.save(f'games/tbs/src/graphics/monster/{out}.png')
    walker(567,626,walk_dresk); walker(533,638,walk_keeper)
