#!/usr/bin/env python3
"""Sprites 780 to 791: the monsters that Brenna's weapons call (src/battle_anim/parts/forged_beasts.inc), seen from behind as they turn on the enemy. A battle's own
sheets need a place in memory for each kind of enemy, so these carry only the pictures they use, cut from the same sheets (graphics/monster/rare_*.png)."""
from pathlib import Path
import numpy as np
from PIL import Image
G = Path(__file__).resolve().parents[4]/'games/tbs/src/graphics'
WHO = {'longlegs': (1, 3, 11, 9), 'old_briar': (0, 2, 8, 10), 'grumm': (1, 3, 7, 11), 'linen_jack': (1, 3, 7, 11), 'marrow': (1, 3, 9, 11), 'brand': (1, 3, 9, 11), 'verdigris': (1, 3, 7, 9),
       'kingsmane': (1, 3, 13, 11), 'hobnail': (1, 3, 9, 7), 'deepwing': (1, 3, 9, 13), 'burrtail': (1, 3, 9, 13, 0), 'old_gold': (1, 3, 15, 13)}
def write():
    for k, (n, fs) in enumerate(WHO.items()):
        im = Image.open(G/f'monster/rare_{n}.png'); a = np.array(im).reshape(-1, 64, 64); spin = len(fs) > 4
        o = Image.fromarray(a[list(fs)].reshape(-1, 64), 'P'); o.putpalette(im.getpalette()); o.save(G/f'sprite/spr_{780+k}.png', transparency=0)
        (G/f'sprite/spr_{780+k}.tsv').write_text(('anim\tframe 0 6, hold\nanim\tframe 0 14, frame 1 14, loop\nanim\tframe 2 7, frame 3 16, frame 2 7, frame 0 6, hold\nanim\tframe 0 3, frame 4 3, loop\nanim\tframe 2 6, frame 3 9, loop\n').replace('frame 4 3', 'frame 4 3' if spin else 'frame 0 3'))
if __name__ == '__main__': write()
