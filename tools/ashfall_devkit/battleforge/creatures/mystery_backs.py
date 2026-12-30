"""The three backs "???" never had (the author's sheet of 30 December 2026: "i also updated ???. I gave her the sprites she was missing"): standing, casting and hurt, put after the 18 pictures of
mystery.png as they were drawn. Which goes with which front: AshfallMysteryBack in field/field/ashfall_rear_facing.h. Run after tools/dark_story/build_mystery_art.py.   mystery_backs.py write"""
import sys; from pathlib import Path
import numpy as np; from PIL import Image
R=Path(__file__).resolve().parents[4]; SHEET=R/'games/tbs/src/graphics/monster/mystery.png'; NEW=R/'tools/ashfall_devkit/battleforge/art/mystery_caster.png'
def hair_left(c,lum):
    """Her hair hung to the right, toward the party, as if she looked away from them. The author, the same day: "make sure they are facing the right direction"; and of the scythe changing hands when the picture was
    turned over instead: "we can fix it". So nothing is turned over: only the hair itself hangs the other way, and the coat goes on under it."""
    o=c.copy(); Y,X=np.mgrid[0:64,0:64]; zone=(Y>=23)&(Y<=40)&(X>=24)&(X<=40); hair=zone&(c>0)&(lum[c]>88); hair[34:37,:25]=False
    line=zone&(c>0)&~hair&(sum(np.roll(hair,q,(0,1)) for q in ((1,0),(-1,0),(0,1),(0,-1)))>1); lock=hair|line
    coat=c[44,30]; dark=c[31,24]; o[lock]=np.where((X[lock]<27)|(X[lock]>37),dark,coat)
    ys,xs=np.nonzero(lock); m=2*31-xs+1; ok=(m>=0)&(m<64); o[ys[ok],m[ok]]=c[ys[ok],xs[ok]]; return o
def backs(n,lum):
    s=np.asarray(n); cast=s[11*64:12*64]; hurt=s[12*64:13*64]; cast=hair_left(cast,lum)
    stand=cast.copy(); stand[27:38,41:]=0; line,sleeve=cast[63,26],cast[33,43]                              # the same picture with her arm down: the sleeve lies along the coat
    stand[28:39,38:40]=sleeve; stand[29:39,40]=line; stand[28,38:40]=line; stand[39,38:41]=line
    return stand,cast,hurt
def write():
    a,n=Image.open(SHEET),Image.open(NEW); assert a.getpalette()[:672]==n.getpalette()[:672]
    lum=np.array(n.getpalette()[:768]+[0]*768)[:768].reshape(-1,3)@(.3,.59,.11); o=Image.fromarray(np.vstack([np.asarray(a)[:18*64],*backs(n,lum)]),'P'); o.putpalette(a.getpalette()); o.save(SHEET)
if __name__=='__main__' and sys.argv[1:]==['write']: write()
