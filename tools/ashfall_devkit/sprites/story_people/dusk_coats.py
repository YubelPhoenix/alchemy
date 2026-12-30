#!/usr/bin/env python3
"""Two coats over a warm grate, in Duskwatch: one dry, one still stiff with frost; then both dry; then only hers. `dusk_coats.py` writes sprite 731."""
from pathlib import Path
import numpy as np
from PIL import Image
S = Path(__file__).resolve().parents[4] / 'games/tbs/src/graphics/sprite'
ART = ("................................",
       ".oooooooooooooooooooooooooooooo.",
       ".owwwwwwwwwwwwwwwwwwwwwwwwwwwwo.",
       ".oooooooooooooooooooooooooooooo.",
       "..o.....bb............ii.....o..",
       "..o...obRRbo........oiIIio...o..",
       "..o.obRRrrRRbo....oiIIiiIIio.o..",
       "..oobRRRrrRRRbo..oiIIIiiIIIioo..",
       "..oobRbRRRRbRbo..oiIiIIIIiIioo..",
       "..oobRbRrrRbRbo..oiIiIiiIiIioo..",
       "..oobRbRrgRbRbo..oiIiIiiIiIioo..",
       "..oobRbRrrRbRbo..oiIiIiiIiIioo..",
       "..oobrbRrgRbrbo..oiiiIiiIiiioo..",
       "..o.oobRrrRboo....ooiIiiIioo.o..",
       "..o..obRrgRbo......oiIiiIio..o..",
       "..o..obRrrRbo......oiIiiIio..o..",
       "..o..obRrrRbo......oiIiiIio..o..",
       "..o.obRRrrRRbo....oiIIiiIIio.o..",
       "..o.obrrrrrrbo....oiIiiiiIio.o..",
       "..o.oooooooooo....oiooiooiio.o..",
       "..o................o..o..oo..o..",
       "..o..........................o..",
       "..o..........................o..",
       ".oo..........................oo.",
       "....oooooooooooooooooooooooo....",
       "...oyfoyfoyfoyfoyfoyfoyfoyfoo...",
       "...ofyofyofyofyofyofyofyofyoo...",
       "....oooooooooooooooooooooooo....") + ("................................",) * 4
C = dict(o=(32, 24, 32), w=(136, 96, 56), b=(88, 32, 40), R=(168, 64, 64), r=(120, 40, 48), g=(224, 184, 88), i=(136, 176, 224), I=(224, 240, 248), n=(40, 72, 72), N=(72, 120, 104), y=(248, 200, 80), f=(232, 112, 48))
if __name__ == '__main__':
    src = Image.open(S / 'spr_267.png'); pal = np.array(src.getpalette()[:672]).reshape(-1, 3).astype(int); a = np.zeros((96, 32), np.uint8)
    dry = [r[:16]+r[16:].replace('i', 'n').replace('I', 'N') if 3 < y < 22 else r for y, r in enumerate(ART)]; one = [r[:16]+'.'*12+r[28:] if 3 < y < 21 else r for y, r in enumerate(ART)]
    for y, r in enumerate([*ART, *dry, *one]):
        assert len(r) == 32, (y, len(r))
        for x, c in enumerate(r):
            if c != '.': a[y, x] = 1 + int((((pal[1:224] - np.array(C[c])) * (.55, .75, .45)) ** 2).sum(1).argmin())
    im = Image.fromarray(a, 'P'); im.putpalette(src.getpalette()); im.save(S / 'spr_731.png', transparency=0); (S / 'spr_731.tsv').write_text('anim\tframe 0 6, hold\nanim\tframe 0 6, hold\nanim\tframe 0 6, loop\nanim\tframe 1 6, hold\nanim\tframe 2 6, hold\n')
