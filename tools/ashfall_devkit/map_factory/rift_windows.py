#!/usr/bin/env python3
"""The pieces of other worlds that stand in the walls of the Rift's Crossbone room and Nexus: a tower, an arcade against the sky, a jetty. They were set in with straight edges and looked
pasted on (30 December 2026). Their edges are torn now like the floors' (rift_tear.py, nexus_tear.py): the dark eats into them, with its violet along the break.

Only pictures change; every square keeps its number, its walls and its height. Run it after those two: it starts from the map as they left it; run it once.
    rift_windows.py [--write]"""
import argparse, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
ROOT = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(ROOT / 'tools/qa/map_graphics')); import viewer
CRACK = [(24, 16, 24), (72, 32, 104), (144, 88, 176)]
# folder, name of the map; each piece: x0, z0, x1, z1 in squares, and the sides that are torn
ROOMS = {'crossbone': ('map_191', 'Field_Map191', [((6, 0, 10, 5), 'LRT'), ((17, 1, 23, 4), 'LRT'), ((30, 0, 32, 4), 'LRTB')]),
         'nexus': ('fab_rift_nexus', 'Field_FabRiftNexus', [((4, 12, 8, 17), 'LT'), ((33, 12, 35, 16), 'LRTB')])}


def tear(k, write):
    folder, name, pieces = ROOMS[k]; P = viewer.Project(str(ROOT)); d = P.load([i for i, r in enumerate(P.rows) if name in r][0]); base = ROOT / f'games/tbs/src/map/{folder}'
    pal = np.array(d['palette']).reshape(-1, 16, 3).astype(int); mt = [tuple(m) for m in d['mt']]; hd = d['header']; ix = {m: i for i, m in enumerate(mt)}; cells = d['cells']; new = []; seen = {}
    used = {e & 1023 for m in mt for e in m}; print(k, 'tiles', len(used), 'highest', max(used), 'metatiles', len(mt), 'bases', hd[7:10], [l[:2] for l in d['layers']])
    px = lambda e, l: np.array(viewer.tile_pixels(d['art'], hd[7 + l] * 512 + (e & 1023), e)).reshape(8, 8)
    rng = np.random.default_rng(9); changed = {}
    for (x0, z0, x1, z1), sides in pieces:
        w, h = (x1 - x0) * 16, (z1 - z0) * 16; n = gaussian_filter(rng.standard_normal((h, w)), 1.6); n /= n.std(); far = gaussian_filter(rng.standard_normal((h, w)), 5); far /= far.std(); Z, X = np.mgrid[:h, :w]; big = 99
        dist = np.min([X if 'L' in sides else X * 0 + big, w - 1 - X if 'R' in sides else X * 0 + big, Z if 'T' in sides else X * 0 + big, h - 1 - Z if 'B' in sides else X * 0 + big], 0).astype(float)
        depth = 3.2 + 1.3 * np.clip(n, -1.6, 2) + 1.4 * np.clip(far, -1.3, 1.6); hole = dist < depth; rim = ~hole & (dist < depth + 1.3)
        yield_ = {}
        for z in range(z0, z1):
            for x in range(x0, x1):
                for l in range(3):
                    a, b = d['layers'][l][0] // 2 + x, d['layers'][l][1] // 2 + z; v = cells[b * 128 + a]; m = list(mt[v[0] & 4095]); hit = False
                    for q in range(4):
                        e = m[q]; oy, ox = (z - z0) * 16 + q // 2 * 8, (x - x0) * 16 + q % 2 * 8; H, R = hole[oy:oy + 8, ox:ox + 8], rim[oy:oy + 8, ox:ox + 8]
                        t = px(e, l); on = t > 0 if l else np.ones((8, 8), bool)
                        if not ((H | R) & on).any() or (l and not on.any()): continue
                        row = e >> 12; c = pal[row]; t = t.copy(); far_ = lambda col: np.abs(c[1:] - np.array(col)).sum(1); edge = H & (dist[oy:oy + 8, ox:ox + 8] > depth[oy:oy + 8, ox:ox + 8] - 1.4)
                        t[H & on] = 0                                    # nothing: the dark behind the map
                        for area, col in ((edge, CRACK[1]), (R, CRACK[2])):
                            if far_(col).min() < 110: t[area & on] = 1 + int(far_(col).argmin())      # the violet, where the piece's own colours have one near it
                        key = t.tobytes()
                        if key not in seen:
                            like = [i for i, o in enumerate(new) if (o != t).sum() <= 5]; seen[key] = like[0] if like else len(new)
                            if not like: new.append(t.astype(np.uint8))
                        m[q] = ('new', seen[key], row); hit = True
                    if hit: changed[a, b] = (m, v)
    print(k, 'squares', len(changed), 'new tiles', len(new)); free = [e for e in range(1023, 0, -1) if e not in used]; assert len(new) <= len(free), (len(new), len(free))
    sheets = [Image.open(base / f'tiles_{c}.png') for c in 'ab']; art = [np.array(i) for i in sheets]
    for t, e in zip(new, free): a = art[e // 512]; i = e % 512; a[i // 32 * 8:i // 32 * 8 + 8, i % 32 * 8:i % 32 * 8 + 8] = t
    rows = (base / 'map.txt').read_text().split('\n')
    for (a, b), (m, v) in changed.items():
        m = tuple(free[q[1]] | q[2] << 12 if isinstance(q, tuple) else q for q in m)
        if m not in ix: ix[m] = len(mt); mt.append(m)
        r = rows[1 + b].split(' '); c = r[a].split(':'); assert int(c[0], 16) == v[0], (a, b, c, v); c[0] = '%x' % (v[0] & ~4095 | ix[m]); r[a] = ':'.join(c); rows[1 + b] = ' '.join(r)
    if write:
        (base / 'map.txt').write_text('\n'.join(rows)); (base / 'metatiles.tsv').write_text((base / 'metatiles.tsv').read_text().splitlines()[0] + '\n' + ''.join('\t'.join('0x%x' % v for v in m) + '\n' for m in mt))
        for c, i, a in zip('ab', sheets, art): o = Image.fromarray(a, i.mode); o.putpalette(i.getpalette()); o.save(base / f'tiles_{c}.png')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--write', action='store_true'); a = ap.parse_args()
    for k in ROOMS: tear(k, a.write)
