#!/usr/bin/env python3
"""Something grows in Eldermere's fields: the low plants of the Lost Age's map 160, in rows on the furrows, in the town's own greens. Walkable, as the furrows are.
Adds its tiles after the last one in use and its squares on the second layer; run once on eldermere_land.py's output.     eldermere_crops.py [--write] [--png OUT.png]"""
import argparse
import numpy as np
from pathlib import Path
from PIL import Image
from cinderpost import art

P = Path(__file__).resolve().parents[3] / 'games/tbs/src/map/fab_eldermere'
FIELDS = ((2, 8, 4, 6, 0), (30, 7, 5, 7, 1), (36, 6, 4, 6, 0), (48, 23, 5, 5, 1)); BARE = {(3, 11), (32, 9), (33, 12), (38, 9), (50, 25), (4, 9), (31, 11), (51, 27), (37, 7)}      # what grows, and where it hasn't come up


def main():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--write', action='store_true'); p.add_argument('--png'); a = p.parse_args()
    text = (P / 'map.txt').read_text().split('\n'); rows = [r.split() for r in text[1:]]; mt = (P / 'metatiles.tsv').read_text().split('\n'); table = [tuple(int(v, 16) for v in l.split('\t')) for l in mt[1:] if l.strip()]
    pal = np.array(Image.open(P / 'palette.png').convert('RGB')).reshape(-1, 3)[:224].reshape(14, 16, 3); used = max(v & 1023 for m in table for v in m) + 1; print('first free tile', used)
    q = art(160, (28, 34, 29, 35)); c = q[..., :3].astype(int); plant = (c[..., 1] < 176) & (c[..., 2] > 60); lum = c.sum(-1) / 3
    from scipy.ndimage import label
    n, k = label(plant, np.ones((3, 3))); keep = np.isin(n, [i for i in range(1, k + 1) if (n == i).sum() > 12]); print('dots', keep.sum())
    def best(target): return min(range(1, 14), key=lambda r: sum(min(((pal[r, 1:] - t) ** 2).sum(1)) for t in target))
    kinds = [((24, 96, 40), (56, 152, 48), (136, 208, 72)), ((120, 88, 24), (200, 152, 40), (240, 216, 96))]; tiles = []; squares = []
    for shades in kinds:
        r = best(shades); ix = [int(((pal[r, 1:] - np.array(t)) ** 2).sum(1).argmin()) + 1 for t in shades]; print('row', r, [tuple(pal[r, i]) for i in ix]); lo, hi = np.percentile(lum[keep], (30, 72)); im = np.zeros((16, 16), np.uint8); im[keep] = np.where(lum[keep] < lo, ix[0], np.where(lum[keep] < hi, ix[1], ix[2]))
        ids = []
        for y in (0, 8):
            for x in (0, 8): ids.append(used + len(tiles) | r << 12); tiles.append(im[y:y + 8, x:x + 8])
        squares.append(tuple(ids))
    assert used + len(tiles) <= 1024; W, H = 55, 37; first = len(table); L1 = lambda x, y: (y, x + W); print('grid', len(rows), len(rows[0]))
    count = 0
    for x0, z0, w, h, kind in FIELDS:
        for z in range(z0, z0 + h):
            for x in range(x0, x0 + w):
                corner = x in (x0, x0 + w - 1) and z in (z0, z0 + h - 1); y_, x_ = L1(x, z); v = rows[y_][x_].split(':')
                if corner or (x, z) in BARE or int(v[0], 16) & 4095: continue
                v[0] = f'{first + kind:x}'; rows[y_][x_] = ':'.join(v); count += 1
    print('plants', count)
    if a.write:
        (P / 'map.txt').write_text('\n'.join([text[0]] + [' '.join(r) for r in rows])); body = [l for l in mt if l.strip()] + ['\t'.join(f'{v:#x}' for v in s) for s in squares]; (P / 'metatiles.tsv').write_text('\n'.join(body) + '\n')
        for k, t in enumerate(tiles):
            i = used + k; f = P / f'tiles_{"abcd"[i // 512]}.png'; im = Image.open(f); a_ = np.array(im); j = i % 512; w = a_.shape[1] // 8; a_[j // w * 8:j // w * 8 + 8, j % w * 8:j % w * 8 + 8] = t; o = Image.fromarray(a_, im.mode)
            if im.mode == 'P': o.putpalette(im.getpalette())
            o.save(f)


if __name__ == '__main__': main()
