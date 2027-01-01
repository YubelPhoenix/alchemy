#!/usr/bin/env python3
"""Nythera's pool and river, their square corners rounded (1 January 2027): grass comes out over the corners with a dark lip. Only pictures on the middle layer change, except two newly visible flat shore cells must also be walkable. Heights stay.
    nythera_shore.py [--write]      works on the map as it stands"""
import sys; from pathlib import Path
import numpy as np; from PIL import Image; from scipy.ndimage import binary_dilation, gaussian_filter
import nythera_ground as N
N.BEFORE = N.F; F = N.F; W, H = N.W, N.H
d, mt, lay, plain, t, bank, wet, pal, sheets, pixels, colours, p = N.compose()
X, Z = np.meshgrid(np.arange(W*16), np.arange(H*16)); wave = 2.2*np.sin(Z/7.3)+1.6*np.sin(X/6.1+Z/17)
cut = (Z > 380) & (Z < 470) & (X < 322+wave*.8) & (((322-X)/66)**2+((Z-380)/50)**2 > 1+wave*.03)            # the pool's south-west corner, one long curve
cut |= (Z >= 440) & (Z < 480) & (X < 322+wave) & (X > 300) & (Z > 466)
cut |= (Z > 425) & (Z < 484) & (X > 383-wave*.9+np.clip(448-Z, 0, None)*.8) & (X < 402)
cut |= (Z > 348) & (Z < 380) & (X < 262) & (((262-X)/8)**2+((380-Z)/32)**2 > 1)
land = binary_dilation(wet, iterations=4) & cut; water = wet & ~cut; rim1 = land & binary_dilation(water, iterations=1); rim2 = land & binary_dilation(water, iterations=2) & ~rim1
index = {c: i for i, c in reversed(list(enumerate(N.COLOURS)))}; grass = np.tile(np.where(t.base[..., 0] == N.GRASS[1][0], index[N.GRASS[1]], index[N.GRASS[0]]), (H, W))
im = np.where(land, grass, 0); im[rim2] = index[N.BANK[0]]; im[rim1] = index[N.BANK[1]]; im = im.astype(np.uint8)
used = {int(e) & 1023 for e in lay.ravel()} | {e & 1023 for m in mt for e in m}
for q in (l.split('\t') for l in (F/'tileset_anims.tsv').read_text().split('\n')):
    if q[0] == 'frame': used |= {int(q[3], 0)+k for k in range(4)}
free = [k for k in range(1, 1023) if k not in used]; have = {}; new = lay.copy(); skipped = 0
for j in range(H*2):
    for i in range(W*2):
        q = im[j*8:j*8+8, i*8:i*8+8]
        if (q > 0).sum() < 3: continue
        if lay[1, j, i]:
            if lay[1, j, i] >> 12 != N.ROW: skipped += 1; continue
            q = np.where(q > 0, q, pixels(int(lay[1, j, i]))).astype(np.uint8)          # a bank drawn earlier keeps what the curve does not cover
        for f in range(4):
            r = q[::-1 if f & 2 else 1, ::-1 if f & 1 else 1].tobytes()
            if r in have: new[1, j, i] = have[r] | f << 10 | N.ROW << 12; break
        else:
            k = free.pop(0); have[q.tobytes()] = k; sheets[k//512][k % 512//32*8:k % 512//32*8+8, k % 32*8:k % 32*8+8] = q; new[1, j, i] = k | N.ROW << 12
print('new tiles', len(have), 'left', len(free), 'already taken spots', skipped)
if '--write' in sys.argv:
    table = [tuple(m) for m in mt]; at = {m: k for k, m in reversed(list(enumerate(table)))}; rows = (F/'map.txt').read_text().split('\n'); grid = [r.split() for r in rows[1:]]
    for z in range(H):
        for x in range(W):
            m = new[1, z*2:z*2+2, x*2:x*2+2]
            if (m == lay[1, z*2:z*2+2, x*2:x*2+2]).all(): continue
            m = tuple(int(v) for v in m.ravel())
            if m not in at: at[m] = len(table); table.append(m)
            zz, xx = z+N.AT[1][1], x+N.AT[1][0]; c = grid[zz][xx].split(':'); v = int(c[0], 16); grid[zz][xx] = ':'.join([f'{v & ~4095 | at[m]:04x}', *c[1:]])
    # These two former water cells are now visibly dry, flat shore. Keep
    # the other collision and the author's 27 reviewed tree/rail cells intact.
    for x, z in ((16, 28), (18, 29)):
        c = grid[z][x].split(':')
        if int(c[1], 16) not in (0, 255) or int(c[2], 16) != 3:
            raise ValueError(f'Unexpected shoreline behavior/height at {(x,z)}')
        c[1] = '0'
        grid[z][x] = ':'.join(c)
    (F/'map.txt').write_text('\n'.join([rows[0], *(' '.join(r) for r in grid)])); head = (F/'metatiles.tsv').read_text().split('\n')[0]; (F/'metatiles.tsv').write_text(head+'\n'+''.join('\t'.join(f'0x{e:x}' for e in m)+'\n' for m in table))
    for c, q in zip('ab', sheets): o = Image.open(F/f'tiles_{c}.png').getpalette(); i = Image.fromarray(q, 'P'); i.putpalette(o); i.save(F/f'tiles_{c}.png')
