#!/usr/bin/env python3
"""The moth of the Rift-Scar Trench on the map (sprite 644): the one they fight at the bottom (battleforge/creatures/lampmoth.py), wings up, level and down."""
import colorsys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]; S = ROOT / 'games/tbs/src/graphics/sprite'
if __name__ == '__main__':
    pal = Image.open(S / 'spr_293.png').getpalette(); C = np.array(pal[:672]).reshape(-1, 3)[1:224].astype(float)
    a = np.asarray(Image.open(ROOT / 'games/tbs/src/graphics/monster/lampmoth.png')); im = Image.fromarray(np.vstack([a[64 * k:64 * k + 64] for k in (0, 4, 2)]), 'P'); im.putpalette(pal); im.save(S / 'spr_644.png')
    (S / 'spr_644.tsv').write_text('anim\tframe 0 6, frame 1 5, frame 2 6, frame 1 5, loop\n' * 4)
    # and the ladder that hangs into the hole from Deep Berth: the one of the Trench itself (map 251's)
    import sys; sys.path.insert(0, str(Path(__file__).parent)); import trench
    a = np.zeros((64, 32, 4), np.uint8); trench.ladder(a, 0, 0, 3); a = np.roll(a, (12, 8), (0, 1)); q = np.zeros((64, 32), 'uint8')
    for y, x in np.argwhere(a[..., :3].any(-1)): q[y, x] = ((C - a[y, x, :3] * .85) ** 2).sum(-1).argmin() + 1
    im = Image.fromarray(q, 'P'); im.putpalette(pal); im.save(S / 'spr_645.png'); (S / 'spr_645.tsv').write_text('anim\tframe 0 6, hold\n' * 4)
