#!/usr/bin/env python3
"""Charon for the Ferryman's Mace (sprite 639): the Lost Age's own figure at its own size (graphics/summon/crimson_beast.png, the hooded one with the long hands of bone; the winged
one in chains is Catastrophe), in the actors' colours, without the magenta its edge is keyed with. It prints the corner of each piece for battle_anim/called_spirits.c."""
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[4]; S = ROOT/'games/tbs/src/graphics/sprite'
if __name__ == '__main__':
    a = np.asarray(Image.open(ROOT/'games/tla/src/graphics/summon/crimson_beast.png').convert('RGB')).astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    empty = np.abs(a-a[0, 0]).sum(-1) < 8; out = empty.copy(); pink = (r > 130) & (b > 130) & (g < .55*np.minimum(r, b))
    for _ in range(3):                                                 # peeled off from the outside only: his cloak has violet of its own
        e = np.pad(out, 1, constant_values=True); out |= pink & (e[:-2, 1:-1] | e[2:, 1:-1] | e[1:-1, :-2] | e[1:-1, 2:])
    out |= (r > 175) & (b > 175) & (g < .5*np.minimum(r, b))              # and wherever it shows between his fingers
    pal = Image.open(S/'spr_597.png').getpalette(); P = np.array(pal[:672]).reshape(-1, 3); C = P[1:224]; loud = (C[:, 0] > 110) & (C[:, 2] > 110) & (C[:, 1] < .6*np.minimum(C[:, 0], C[:, 2])); q = np.zeros(out.shape, 'uint8'); w = a.copy()     # the palette's own pinks are far louder than his cloak
    for y, x in np.argwhere(~out):                                     # a little of each miss goes to its neighbours, or his cloak falls into flat patches
        v = np.clip(w[y, x], 0, 255); k = ((((v-C)**2)*[.9, 1., .7]).sum(-1)+loud*1e6).argmin(); q[y, x] = k+1; e = (v-C[k])*.38
        for dy, dx, n in ((0, 1, 7), (1, -1, 3), (1, 0, 5), (1, 1, 1)):
            if y+dy < 96 and 0 <= x+dx < 128: w[y+dy, x+dx] += e*n/16
    cells = [(x, y) for y in range(0, 96, 32) for x in range(0, 128, 32) if (q[y:y+32, x:x+32] > 0).any()]
    im = Image.fromarray(np.concatenate([q[y:y+32, x:x+32] for x, y in cells]), 'P'); im.putpalette(pal); im.save(S/'spr_639.png'); (S/'spr_639.tsv').write_text(''.join(f'anim\tframe {i} 9, hold\n' for i in range(len(cells))))
    print(len(cells), ', '.join('{%d, %d}' % p for p in cells))
