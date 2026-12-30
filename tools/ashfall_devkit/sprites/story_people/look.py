"""People stand as the original's do (the author, 29 December 2026: "they arent breathing up and down. overworld sprites dotn do that"): the feet, the body and the
height of the head never move. They blink, and now and then look aside for a while. The look is one more pose after the last, made from the standing one: the face
and hair turn a pixel, inside an outline that stays where it is. Running it again changes nothing. look.py [sprite ...]"""
import re, sys
from pathlib import Path
import numpy as np
from PIL import Image
D = Path(__file__).resolve().parents[4]/'games/tbs/src/graphics/sprite'
STEPS = {72: 7, 95: 77/5, 558: 44/3}  # poses each sheet had; the rest have eleven
CAST = [72, 95, 558, 560, 562, 590, 591, 596, 666, 667, 668, 673, 674, 675, 676, 690]
HEAD = 14                                # rows from the top of the hair to the chin
def aside(f):
    o = f.copy(); top = np.nonzero(f.any(1))[0][0]
    for y in range(top+1, top+HEAD):
        xs = np.nonzero(f[y])[0]
        if len(xs) < 6: continue
        a, b = xs[0]+1, xs[-1]-1                                  # the rim stays
        o[y, a+1:b+1] = np.where(f[y, a:b] > 0, f[y, a:b], f[y, a+1:b+1])
    return o
def look(n):
    p, t = D/f'spr_{n:03d}.png', D/f'spr_{n:03d}.tsv'; im = Image.open(p); a = np.array(im).reshape(-1, 32, 32); script = t.read_text()
    wide = 'list\t' in script; k = 4 if wide else 5 if n == 95 else 3; had = round(STEPS.get(n, 11)*k); a = a[:had]
    o = np.concatenate([a, [aside(f) for f in a[:k]] + ([aside(a[33])] if n == 558 else [])])
    out = Image.fromarray(o.reshape(-1, 32), 'P'); out.putpalette(im.getpalette()); out.save(p)
    new = had//4*8 if wide else had; blink = 8 if wide else k; lines = script.rstrip('\n').split('\n')
    seen = (np.array(a[k]) != a[0]).any() and n != 72
    lines[1] = 'anim\t'+', '.join(['frame 0 120'] + ([f'frame {blink} 5, frame 0 6, frame {blink} 5, frame 0 80'] if seen else []) + [f'frame {new} 120', 'frame 0 80'] + ([f'frame {blink} 5'] if seen else []) + ['loop'])
    if wide:
        facing = lines[-1].split('\t')[1].split()[:had//4*8]; lines[-1] = 'list\t'+' '.join(facing + [str(had+d) for d in (0, 1, 1, 1, 2, 3, 3, 3)])
    t.write_text('\n'.join(lines)+'\n')
if __name__ == '__main__':
    for n in map(int, sys.argv[1:] or CAST): look(n)
