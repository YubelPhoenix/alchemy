"""People who only blinked while they stood now breathe, as the party does (the author, 28 December 2026: "some of the characters like ash jenna and nemesis' overworld sprite arent animated").
One more pose is put after the last: the standing one with everything above the waist a pixel lower. Running it again changes nothing. breathe.py [sprite ...]"""
import re, sys
from pathlib import Path
import numpy as np
from PIL import Image
D = Path(__file__).resolve().parents[4]/'games/tbs/src/graphics/sprite'
STEPS = {72: 7, 95: 77/5, 94: 11, 558: 44/3}  # poses each sheet had; the rest have eleven
CAST = [72, 94, 95, 558, 560, 562, 590, 591, 596, 666, 667, 668]
WAIST = 22
def lower(f):
    o = f.copy(); o[1:WAIST+1] = f[:WAIST]; o[0] = 0; return o
def breathe(n):
    p, t = D/f'spr_{n:03d}.png', D/f'spr_{n:03d}.tsv'; im = Image.open(p); a = np.array(im).reshape(-1, 32, 32); script = t.read_text()
    wide = 'list\t' in script; k = 4 if wide else 5 if n == 95 else 3; had = round(STEPS.get(n, 11)*k); a = a[:had]
    o = np.concatenate([a, [lower(f) for f in a[:k]] + ([lower(a[33])] if n == 558 else [])])
    out = Image.fromarray(o.reshape(-1, 32), 'P'); out.putpalette(im.getpalette()); out.save(p)
    low = had//4*8 if wide else had; blink = 8 if wide else k; lines = script.rstrip('\n').split('\n')
    seen = (np.array(a[k]) != a[0]).any() and n != 72
    lines[1] = 'anim\t'+', '.join(['frame 0 46', f'frame {low} 40', 'frame 0 46', f'frame {low} 40'] + ([f'frame 0 20, frame {blink} 5, frame 0 6, frame {blink} 5, frame 0 20'] if seen else ['frame 0 46']) + [f'frame {low} 40', 'loop'])
    if wide:
        facing = lines[-1].split('\t')[1].split()[:had//4*8]; lines[-1] = 'list\t'+' '.join(facing + [str(had+d) for d in (0, 1, 1, 1, 2, 3, 3, 3)])
    t.write_text('\n'.join(lines)+'\n')
if __name__ == '__main__':
    for n in map(int, sys.argv[1:] or CAST): breathe(n)
