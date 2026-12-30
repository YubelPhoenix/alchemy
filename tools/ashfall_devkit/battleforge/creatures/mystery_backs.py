"""The three backs "???" never had (the author's sheet of 30 December 2026: "i also updated ???. I gave her the sprites she was missing"): standing, casting and hurt, put after the 18 pictures of
mystery.png as they were drawn. Which goes with which front: AshfallMysteryBack in field/field/ashfall_rear_facing.h. Run after tools/dark_story/build_mystery_art.py.   mystery_backs.py write"""
import sys; from pathlib import Path
import numpy as np; from PIL import Image
R=Path(__file__).resolve().parents[4]; SHEET=R/'games/tbs/src/graphics/monster/mystery.png'; NEW=R/'tools/ashfall_devkit/battleforge/art/mystery_caster.png'
def backs(n,lum):
    s=np.asarray(n); cast=s[11*64:12*64]; hurt=s[12*64:13*64]
    stand=cast.copy(); stand[27:38,41:]=0; line,sleeve=cast[63,26],cast[33,43]                              # the same picture with her arm down: the sleeve lies along the coat
    stand[28:39,38:40]=sleeve; stand[29:39,40]=line; stand[28,38:40]=line; stand[39,38:41]=line
    return stand[:,::-1],reaching(cast,stand)[:,::-1],hurt[:,::-1]                 # she looks to the right, at the party, the scythe before her as it is from the front and as everybody else holds theirs
def reaching(cast,stand):
    """Her free arm was stretched out behind her, away from the party ("??? back cast looks weird. its like its facing the wrong way", the author, 30 December 2026, 16:00). It goes across in front of her now, toward them:
    from behind one sees the sleeve and the glove come out past her side, beyond the scythe."""
    o=stand.copy(); arm=np.zeros_like(o,bool); arm[28:40,38:41]=True; o[arm&np.isin(o,(cast[63,26],cast[33,43]))]=0; o[28:40,38]=np.where(o[28:40,38]==0,217,o[28:40,38])      # that side of the coat, with no arm on it
    e=lambda x:33-round((24-x)*.2)                                                          # the middle of the arm, rising a little toward the hand
    for x in range(4,25):
        y=e(x); glove=x<=9; w=2 if not glove else (1 if x in (4,) else 2)
        col=[217]+([218,219,219,13] if not glove else [173,223,173,222])[:2*w]+[217]
        for i,c in enumerate(col):
            yy=y-w+i-0
            if o[yy,x]==0: o[yy,x]=c
    for yy in (e(3)-1,e(3),e(3)+1): o[yy,3]=217 if o[yy,3]==0 else o[yy,3]
    if o[e(8)-3,8]==0 or True: o[e(8)-3,7:9]=173; o[e(8)-4,7:9]=217; o[e(8)-3,9]=217; o[e(8)-3,6]=217                                         # the thumb
    for y in range(e(10)-2,e(10)+3):                                                        # the cuff
        if stand[y,10]==0: o[y,10]=219
    return o
def write():
    a,n=Image.open(SHEET),Image.open(NEW); assert a.getpalette()[:672]==n.getpalette()[:672]
    lum=np.array(n.getpalette()[:768]+[0]*768)[:768].reshape(-1,3)@(.3,.59,.11); o=Image.fromarray(np.vstack([np.asarray(a)[:18*64],*backs(n,lum)]),'P'); o.putpalette(a.getpalette()); o.save(SHEET)
if __name__=='__main__' and sys.argv[1:]==['write']: write()
