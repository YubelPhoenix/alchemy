"""Heart, ???, the Vengeful Wraith and Menardi Atropos on the map (the author, 23 December): writes their sprites.

SPR_558 Heart: one horn on her right side, hair over the damaged left of her face. Her two sides differ, so frames
        33-43 are her left side, which Sprite_ComposeFrame (field/sprite_draw.c) picks instead of mirroring the right.
SPR_559 the Wraith: Karis in a black cloak, white dress and boots, purple eyes in an empty hood.
SPR_560 ???, seen. SPR_490 is the same figure as a black shape, for every scene before the crack to Nereth.
SPR_561 Menardi Atropos: Menardi's own sprite in the colours of her battle art, nothing redrawn.
SPR_562 Veyra: Karst's sprite from The Lost Age in the colours of Veyra's battle art.
SPR_563 The flour sacks on the load she makes the guard give back."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from hm import picture, a, frames, near, ROOT, FRAMES, top
import hw3, wr, at, veyra, sacks, rich, empyror
OUT = ROOT/'games/tbs/src/graphics/sprite'
MOVES = ['frame 0 6, hold', 'frame 0 110, frame 3 6, frame 0 60, frame 3 5, frame 0 6, frame 3 5, frame 0 90, loop',
         'frame 30 8, frame 15 8, frame 18 8, frame 21 8, frame 24 8, frame 27 8, loop', 'frame 6 16, play 1',
         'frame 9 7, frame 0 6, frame 12 7, frame 0 6, frame 9 7, frame 0 6, frame 12 7, frame 0 10, play 1']

def eyes_in(w):
    """???'s eyes one dot nearer each other, open and shut (the author, 26 December 2026: "eyes are too far apart in her overworld sprite")"""
    w = np.array(w); SKIN, EYE, LASH, LID = 174, 41, 217, 1
    for f in range(0, len(w), 3):
        for y in range(8, 18):
            r = w[f, y]; face = r[12:20].copy()
            if (face == EYE).sum() == 2 and (face == SKIN).sum() >= 4: marks, up = EYE, w[f, y-1]
            elif (face == LID).sum() == 4 and (face == SKIN).sum() == 4: marks, up = LID, None
            else: continue
            for row, c in ((r, marks), (up, LASH)):
                if row is None: continue
                x = np.nonzero(row[12:20] == c)[0]+12; l, q = x[:len(x)//2], x[len(x)//2:]; row[l] = SKIN; row[q] = SKIN; row[l+1] = c; row[q-1] = c
    return w
def left_sides(h):
    """Her left side: no horn, and the lock of hair falling over her face. Drawn facing right; the game mirrors it."""
    out = []
    for f in range(1, FRAMES, 3):
        horn = hw3.HORN[1]; hw3.HORN[1] = ['.'*8]; o = hw3.heart_frame(f); hw3.HORN[1] = horn
        nb = hw3.neck_of(hw3.GIRL, f, 17)+(1 if f//3 == 2 else 0)
        for y in range(-9, 3):
            for x in range(17 if y < -5 else 18, 22):
                if 0 <= nb+y < 32 and (y < 0 or x < 21) and (y > -7 or o[nb+y, x]): o[nb+y, x] = hw3.PK[(2, 3, 4, 3, 1)[(x-17) % 5]]
        out.append(o)
    return np.stack(out)

def tucked(h, brim):
    """From the side her front was one straight wall from hair to foot (the author, 24 December). As the originals are drawn, the eye is the very
    front of the face, and what is over it, fringe or hat, comes out one further."""
    h = h.copy(); SHADE, FACE = near((224, 176, 112)), (near((248, 224, 176)), near((56, 56, 224)), near((224, 0, 56)))
    for f in range(len(h)):
        if f < FRAMES and f % 3 != 1: continue
        o = h[f]; rows = []
        for y in range(6, 20):
            xs = np.nonzero(o[y])[0]
            if len(xs) and o[y, xs[-1]] == SHADE and o[y, xs[-1]-1] in FACE: rows.append((y, xs[-1]))
        if len(rows) < 2: continue
        for y, x in rows: o[y, x] = 0
        y0, x0 = rows[0]; over = [y for y in range(y0-6, y0) if y >= 0 and o[y, x0]]
        over = [y for y in over if o[y, x0] == near((24, 24, 24))][-2:] if brim else over[-4:-1]
        for y in over:
            if not o[y, x0+1]: o[y, x0+1] = o[y, x0]
    return h

# ???'s sixth animation: a second walk her scenes may ask for.
HER_WALK = 'frame 30 6, frame 15 6, frame 18 6, frame 21 6, frame 24 6, frame 27 6, loop'

def save(n, px, moves=None):
    from PIL import Image
    im = Image.fromarray(px.reshape(-1, 32).astype('uint8'), 'P'); im.putpalette(picture(a(120)).getpalette()); im.save(OUT/f'spr_{n}.png')
    (OUT/f'spr_{n}.tsv').write_text(''.join(f'anim\t{m}\n' for m in moves) if moves else ''.join(f'anim\t{m}\n' for m in MOVES+[HER_WALK if n in (490, 560) else MOVES[0]]+[MOVES[0]]*5))

if __name__ == '__main__':
    h, w = rich.heart_(), empyror.empyror()                                       # from the originals' own shading (the author, 24 December: the drawn ones looked flat)
    save(558, np.concatenate([h, rich.left_sides()])); save(559, rich.cloaked(wr.wraith())); save(560, eyes_in(w)); save(561, at.atropos()); save(562, veyra.veyra()); save(563, sacks.sacks(), ['frame 0 6, hold']+['frame 0 90, loop']*10); save(490, (w > 0).astype('uint8'))
