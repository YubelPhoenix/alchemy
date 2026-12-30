"""The three backs "???" never had (the author's sheet of 30 December 2026: "i also updated ???. I gave her the sprites she was missing"): standing, casting and hurt, put after the 18 pictures of
mystery.png as they were drawn. Which goes with which front: AshfallMysteryBack in field/field/ashfall_rear_facing.h. Run after tools/dark_story/build_mystery_art.py.   mystery_backs.py write"""
import sys; from pathlib import Path
import numpy as np; from PIL import Image
R=Path(__file__).resolve().parents[4]; SHEET=R/'games/tbs/src/graphics/monster/mystery.png'; NEW=R/'tools/ashfall_devkit/battleforge/art/mystery_caster.png'
def write():
    a,n=Image.open(SHEET),Image.open(NEW); assert a.getpalette()[:672]==n.getpalette()[:672]
    o=Image.fromarray(np.vstack([np.asarray(a)[:18*64],np.asarray(n)[10*64:13*64]]),'P'); o.putpalette(a.getpalette()); o.save(SHEET)
if __name__=='__main__' and sys.argv[1:]==['write']: write()
