#!/usr/bin/env python3
"""What grows, for our towns made of Lost Age pieces: reeds, ferns, shrubs, flowers, mossy stones, water weeds, bushes and whole forest edges, each a
whole plant lifted from the Lost Age's own maps, cleaned of the ground it stood on and put in a land's own light.

    kit(land) -> {name: RGBA picture}        LANDS holds one recolouring per land
    dress(...)                               sets plants out in clumps where they would grow, never on a way, a door or a lamp
    flora.py --png SHEET.png [--land reach]  the whole kit on one sheet"""
import argparse
import colorsys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter, label
import deepberth as D

# name: (map, box in half squares (x0, z0, x1, z1), where it grows, how to know its ground)
PLANTS = {
    'reeds': (134, (52, 3, 55, 5), 'shore'), 'reeds_low': (134, (31, 9, 34, 11), 'shore'), 'grass': (133, (9, 26, 12, 28), 'open'), 'grass_b': (133, (7, 32, 9, 34), 'open'),
    'shrub': (134, (85, 40, 89, 43), 'open'), 'shrub_b': (134, (87, 43, 91, 45), 'open'),
    'flowers': (160, (8, 13, 12, 16), 'open'), 'round_tree': (133, (2, 26, 8, 32), 'wood'), 'round_tree_b': (133, (8, 28, 14, 34), 'wood'),
    'weed': (134, (37, 27, 41, 30), 'water'), 'stone': (133, (20, 26, 22, 28), 'open'), 'stones': (133, (22, 30, 25, 32), 'open'),
    'rock': (134, (50, 31, 53, 34), 'water'), 'rock_b': (134, (60, 27, 63, 30), 'water')}


def reach(h, l, s):
    """the Drowned Reach: damp, blue green, stone the colour of its cliff"""
    if .145 < h < .175 and s > .9 and l > .45:
        return (.80, l * .78, .30)                                   # yellow flowers grow violet down here
    if h < .19 or h > .9:
        return (.10, l * .55, .14)
    return (.40 if h < .33 else .45, .06 + l * .68, .30)


def zealandia(h, l, s):
    """Zealandia: drier, greener, its stone the brown of the flats"""
    if .145 < h < .175 and s > .9 and l > .45:
        return (.76, l * .74, .26)
    if h < .19 or h > .9:
        return (.095, l * .56, .16)
    return (.37 if h < .33 else .42, .05 + l * .62, .24)


LANDS = {'reach': reach, 'zealandia': zealandia}


def grab(name):
    """The plant without its ground: the commonest colours round the picture's rim are the ground, and go wherever they reach the rim."""
    n, (x0, z0, x1, z1), _ = PLANTS[name]; big = D.art(n, (x0 // 2, z0 // 2, (x1 + 1) // 2 + 1, (z1 + 1) // 2 + 1)); a = big[(z0 % 2) * 8:(z0 % 2) * 8 + (z1 - z0) * 8, (x0 % 2) * 8:(x0 % 2) * 8 + (x1 - x0) * 8].copy()
    c = a[..., :3].astype(int); u, back = np.unique(c.reshape(-1, 3), axis=0, return_inverse=True); hls = np.array([colorsys.rgb_to_hls(*(q / 255.)) for q in u]); back = back.reshape(a.shape[:2])
    h, l, s = (hls[:, i][back] for i in range(3)); kind = PLANTS[name][2]
    if kind == 'water': ground = (h > .40) & (h < .47) & (s > .3) & (l > .2) & (l < .47) if name.startswith('rock') else (np.abs(c - np.array(np.median(c.reshape(-1, 3), axis=0))).sum(-1) < 40) | (l < .34) & (h > .43)
    elif n == 160: ground = ~((h > .12) & (h < .175) & (s > .7)) | (l > .97)
    elif 'stone' in name: ground = (h > .2) | (l > .72)
    elif n == 144: ground = ~((h > .28) & (h < .45) & (s > .45) | (l < .3))
    elif 'shrub' in name: ground = l > .43
    else: ground = (l > .5) & (s < .62) | (h < .19) & ((l > .4) | (np.mgrid[:h.shape[0], :h.shape[1]][0] < h.shape[0] * .6) | ('tree' not in name))
    out = a.copy(); out[ground] = 0; ids, k = label(out[..., 3] > 0, np.ones((3, 3)))
    if k:
        size = np.bincount(ids.ravel()); size[0] = 0
        if 'tree' in name: out[ids != size.argmax()] = 0
        near = binary_dilation(ids == size.argmax(), np.ones((3, 3)), iterations=2); keep = {int(i) for i in np.unique(ids[near]) if i and size[i] > 2}; out[~np.isin(ids, list(keep))] = 0
        z, x = np.nonzero(out[..., 3]); out = out[z.min():z.max() + 1, x.min():x.max() + 1]
    return out


def kit(land='reach'):
    return {name: D.recolour(grab(name), LANDS[land]) for name in PLANTS}


def dress(where, taken, seed, counts, land='reach'):
    """Plants in clumps where they would grow. `where` gives, for a kind of ground ('open', 'wood', 'shore', 'water'), the squares of it (rows by columns);
    `taken` are squares to leave alone. Trees take three squares by three and stand clear of one another. Returns [(name, picture, column, row)]."""
    rng = np.random.default_rng(seed); k = kit(land); h, w = taken.shape; full = taken.copy(); out = []; drift = {g: gaussian_filter(rng.standard_normal((h, w)), 2.2) for g in where}
    for name, n in counts:
        g = PLANTS[name][2]; big = 'tree' in name; need = (3, 3) if big else (1, -(-k[name].shape[1] // 16)); score = drift[g]/drift[g].std() + rng.random((h, w)) * (1.1 if big else 1.6); ok = where[g] & ~full
        for z, x in sorted(np.argwhere(ok).tolist(), key=lambda q: -score[q[0], q[1]]):
            if n <= 0: break
            if z + need[0] > h or x + need[1] > w: continue
            q = np.s_[z:z + need[0], x:x + need[1]]
            if full[q].any() or not where[g][q].all(): continue
            full[q] = True; n -= 1; out.append((name, k[name], x, z))
    return out


def sheet(path, land):
    k = kit(land); im = Image.new('RGB', (1000, 520), (48, 74, 60)); d = ImageDraw.Draw(im); x = y = 8
    for n, a in k.items():
        for q in (grab(n), a):
            p = Image.fromarray(q).resize((q.shape[1] * 3, q.shape[0] * 3), 0)
            if x + p.width > 980: x, y = 8, y + 165
            im.paste(p, (x, y + 14), p); x += p.width + 6
        d.text((x - 60, y), n, fill='white'); x += 14
    im.save(path)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png', required=True); ap.add_argument('--land', default='reach'); a = ap.parse_args(); sheet(a.png, a.land)
