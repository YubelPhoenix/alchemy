#!/usr/bin/env python3
"""The moth of the Rift-Scar Trench on the map (sprite 644): the Lost Age's own moth, wings up, level and down, in the dark's colours."""
import colorsys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]; S = ROOT / 'games/tbs/src/graphics/sprite'
def night(h, l, s, head):
    if head and (h > .85 or h < .03) and s > .3: return (.55, min(.9, l * 1.25 + .12), .6)      # what was red in it glows like cold lamplight
    return (.70, l * .62 + .04, .22) if l < .3 else (.68, l * .80, .20)
if __name__ == '__main__':
    src = Image.open(ROOT / 'games/tla/src/graphics/monster/moth.png'); rgb = np.asarray(src.convert('RGB')).astype(float) / 255; on = np.asarray(src) > 0
    pal = Image.open(S / 'spr_293.png').getpalette(); C = np.array(pal[:672]).reshape(-1, 3)[1:224].astype(float); out = np.zeros((96, 32), 'uint8')
    for k, frame in enumerate((0, 2, 4)):
        for y, x in np.argwhere(on[frame * 32:frame * 32 + 32]):
            c = np.array(colorsys.hls_to_rgb(*night(*colorsys.rgb_to_hls(*rgb[frame * 32 + y, x]), 11 < x < 23 and y < 19))) * 255; out[k * 32 + y, x] = ((C - c) ** 2).sum(-1).argmin() + 1
    im = Image.fromarray(out, 'P'); im.putpalette(pal); im.save(S / 'spr_644.png')
    (S / 'spr_644.tsv').write_text('anim\tframe 0 6, frame 1 5, frame 2 6, frame 1 5, loop\n' * 3 + 'anim\tframe 0 3, frame 1 2, frame 2 3, frame 1 2, loop\n')
    # and the ladder that hangs into the hole from Deep Berth: the one of the Trench itself (map 251's)
    import sys; sys.path.insert(0, str(Path(__file__).parent)); import trench
    a = np.zeros((64, 32, 4), np.uint8); trench.ladder(a, 0, 0, 3); a = np.roll(a, (12, 8), (0, 1)); q = np.zeros((64, 32), 'uint8')
    for y, x in np.argwhere(a[..., :3].any(-1)): q[y, x] = ((C - a[y, x, :3] * .85) ** 2).sum(-1).argmin() + 1
    im = Image.fromarray(q, 'P'); im.putpalette(pal); im.save(S / 'spr_645.png'); (S / 'spr_645.tsv').write_text('anim\tframe 0 6, hold\n' * 4)
