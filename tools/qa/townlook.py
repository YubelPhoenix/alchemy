#!/usr/bin/env python3
"""Does a town look finished? The walk tests ask whether one can walk; this asks what there is to see (the author, 24 December 2026, of the Last Quays:
"the houses arent completed", "the water flow looks bad", "lack of vegation. there is only trees"). It holds a map against our own better towns.
  bare     share of the ground one can walk on that lies more than two squares from anything drawn on it or beside it
  widest   the side of the largest square of ground with nothing on it
  kinds    different pictures for every hundred squares of ground
  still    share of the water on the map that never moves (water is known by its colours)
Usage: townlook.py NAME [NAME ...]        exit 1 when the first is barer, plainer or stiller than the worst of the others"""
import collections, re, sys
import numpy as np
from eyecheck import ROOT, viewer, size, maps
from seamcheck import Pictures, ground
from scipy.ndimage import distance_transform_edt


def look(P, d, row):
    W, H = size(d); W, H = min(W, 128), min(H, 128); im, _ = ground(P, d); im = im[:H * 16, :W * 16]; g = d['cells']; walk = np.zeros((H, W), bool)
    for z in range(H):
        for x in range(W): walk[z, x] = g[z * 128 + x][1] != 255
    if not walk.any(): return None
    cells = im.reshape(H, 16, W, 16, 3).swapaxes(1, 2); lum = cells.astype(float) @ (.3, .59, .11); names = [[cells[z, x].tobytes() for x in range(W)] for z in range(H)]; many = collections.Counter(names[z][x] for z in range(H) for x in range(W) if walk[z, x]); total = walk.sum()
    calm = lum.std((2, 3)); usual = np.median(calm[walk]); plain = np.array([[calm[z, x] < max(9., usual * 1.35) for x in range(W)] for z in range(H)]) & walk
    # a thing is a square whose picture is lively, or that cannot be walked on
    far = distance_transform_edt(np.pad(plain, 1))[1:-1, 1:-1]; side = np.zeros((H, W), int)
    for z in range(H):
        for x in range(W):
            if plain[z, x]: side[z, x] = 1 + (min(side[z - 1, x], side[z, x - 1], side[z - 1, x - 1]) if z and x else 0)
    c = cells.astype(int); wet = ((c[..., 2] > c[..., 1] + 45) & (c[..., 2] > c[..., 0] + 25)).mean((2, 3)) > .6; moves = moving(d); stir = np.zeros((H, W), bool)
    for l in range(3):
        lx, lz = d['layers'][l][:2]
        for z in range(H):
            for x in range(W):
                u = g[((z + lz // 2) & 127) * 128 + ((x + lx // 2) & 127)][0] & 4095
                if any(d['header'][7 + l] * 512 + (e & 1023) in moves for e in d['mt'][u]): stir[z, x] = True
    return dict(bare=round(float((far > 2.3).sum() / total), 3), widest=int(side.max()), kinds=round(100 * len(many) / total, 1), still=round(float((wet & ~stir).sum() / max(1, wet.sum())), 2) if wet.sum() > 20 else 0.)


def moving(d):
    """the tiles the map's own script swaps"""
    out = set(); f = d.get('anims')
    if not f or not f.exists(): return out
    for r in f.read_text().split('\n'):
        if r.startswith('frame'): _, _, n, to, _ = r.split('\t'); out |= set(range(512 + int(to, 0), 512 + int(to, 0) + int(n, 0)))
    return out


def main(names):
    P = viewer.Project(str(ROOT)); res = {}
    have = dict(maps(P))
    for n in names:
        d = have['Field_Fab' + n]; src = (ROOT / 'games/tbs/src/map' / folder(n) / 'map.s').read_text(); m = re.search(r'incbin "([^"]*tileset_anims)\.script', src); d['anims'] = ROOT / (m[1] + '.tsv') if m else None; res[n] = look(P, d, n); print(f'{n:12}', res[n], flush=True)
    if len(res) > 1:
        me, others = res[names[0]], [res[n] for n in names[1:] if n in res]; bad = [k for k, worse in (('bare', max), ('widest', max), ('still', max)) if me[k] > worse(o[k] for o in others)] + (['kinds'] if me['kinds'] < min(o['kinds'] for o in others) else [])
        print('not up to the others in:' if bad else 'as finished as the others', ', '.join(bad)); return bool(bad)


def folder(n):
    return 'fab_' + re.sub(r'(?<!^)([A-Z])', r'_\1', n).lower()


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
