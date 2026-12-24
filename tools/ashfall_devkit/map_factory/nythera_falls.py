#!/usr/bin/env python3
"""Nythera's spillway: falls one can see fall (the author, 24 December 2026: "no water fall in facility in nytheria"). Mercury Lighthouse's own falls, in
Nythera's colours, came out almost all white. The water is now the Lost Age's (map 202, as in flowing.py) in the palette's own blues, four pixels at a time. The room has its
own copy of Mercury Lighthouse's sheets (set_43) for this, taken afresh each time; Mercury Lighthouse keeps its falls. Run after nythera_lighthouse.py."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
import deepberth as D
ROOT = Path(__file__).resolve().parents[3]; F = ROOT / 'games/tbs/src/map/fab_nythera_spillway'
SHADES = np.array((14, 12, 9, 8), np.uint8)                          # row 2: blue, cyan, pale, white
CREST, BODY = 0x9e, ((0xbe, 0), (0xde, 8), (0xfe, 0), (0x11e, 8))


def water():
    a = D.art(202, (2, 20, 5, 22))[..., :3].astype(float) @ (.3, .59, .11); best = None
    for z in range(17):                                              # the piece that meets itself best from top to bottom
        for x in range(33):
            q = a[z:z + 16, x:x + 16]; seam = np.abs(q[0] - q[-1]).mean() + abs(q.mean() - a.mean())
            if best is None or seam < best[0]: best = (seam, q)
    q = best[1]; return SHADES[np.digitize(q, np.percentile(q, (34, 66, 88)))]


def sheets():
    f = [F / f'tiles_{c}.png' for c in 'abcd']; im = [Image.open(ROOT / f'games/tbs/src/graphics/tileset/set_43/tiles_{c}.png') for c in 'abcd']; return f, im, [np.array(i) for i in im]


def main():
    f, im, a = sheets(); w = water()
    def put(tile, q, moving=True): s, k = (3, tile - 0x600) if moving else divmod(tile, 512); a[s][k // 32 * 8:k // 32 * 8 + 8, k % 32 * 8:k % 32 * 8 + 8] = q
    frames = {}
    for r in (F / 'tileset_anims.tsv').read_text().split('\n'):
        q = r.split('\t')
        if q[0] == 'frame': frames.setdefault(int(q[3], 0), []).append(int(q[1], 0))
    for k in range(4):
        p = np.roll(w, 4 * k, 0)
        for to, z in BODY:
            for i in (0, 1):
                t = p[z:z + 8, i * 8:i * 8 + 8]; put(frames[to][k] + i, t)
                if k == 0: put(to + i, t, False)
        for i in (0, 1):
            t = p[8:16, i * 8:i * 8 + 8].copy(); t[0] = 15; t[1:3] = 14; t[3] = np.where(t[3] == 14, 14, 12); put(frames[CREST][k] + i, t)
            if k == 0: put(CREST + i, t, False)
    for p, i, q in zip(f, im, a):
        o = Image.fromarray(q, 'P'); o.putpalette(i.getpalette()); o.save(p)


if __name__ == '__main__': main()
