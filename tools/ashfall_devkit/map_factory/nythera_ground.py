#!/usr/bin/env python3
"""Nythera outside, its ground drawn again (25 December 2026): paths that bend from door to door, a square with a trodden edge, banks that wander, woods where the
hollow's side walls ran like rulers. It works on the map as it stands, not from nythera_blockout.py, whose map the author's playtests have since mended by hand: houses,
stairs, falls, bridges, the Moon Pool, every height and every square's walking stay as they are.

    nythera_ground.py --png OUT.png [--write]        always starts from the map as it was before (frozen/nythera_before/)"""
import argparse, collections, shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path[:0] = [str(HERE), str(ROOT/'tools/qa/map_graphics'), str(ROOT/'tools/qa/collision')]
F = ROOT/'games/tbs/src/map/fab_moonlightvillage'; BEFORE = HERE/'frozen/nythera_before'; W, H = 42, 54; AT = ((0, 0), (42, 0), (0, 54)); ROW = 6
GRASS = ((64, 88, 112), (72, 96, 128)); EARTHY = {(88, 88, 128), (96, 96, 144), (72, 72, 112), (64, 96, 120)}
EDGES = {(64, 80, 160), (48, 64, 128), (40, 48, 104), (32, 40, 80), (24, 24, 56), (8, 16, 32), (56, 64, 136), (48, 56, 120)}      # the old paths' own rims
SHADE, DRY, PALE = (56, 80, 104), ((72, 88, 120), (80, 96, 128)), (80, 104, 136)
EARTH = ((80, 80, 120), (88, 88, 128), (96, 96, 144), (112, 112, 160)); RIM = (56, 64, 96); BANK = ((40, 64, 88), (24, 48, 72))
COLOURS = [(0, 0, 0), *GRASS, SHADE, *DRY, PALE, *EARTH, RIM, *BANK]
# As people walk them, in squares of the picture: (x, y, half width). Each leads from a door, a stair or a bridge to another.
WAYS = (((11, 55, 1.0), (10.7, 50.5, .9), (11.3, 47.5, 1.2), (11, 45, 1.7)), ((11, 41.8, 1.7), (11.4, 39.6, 1.6), (12.8, 37.2, 2.3)), ((13, 36.8, 2.6), (13.7, 33.4, 2.7), (14.3, 31.0, 2.0)), ((12, 38, 1.8), (9.4, 38.3, 1.4), (7.4, 37.4, .9)),
        ((15, 32.6, 1.4), (17.2, 33, 1.), (19.2, 32.8, .9)), ((13.4, 31, 1.5), (12, 29.2, 1.0), (11, 26.8, 1.0)), ((11, 23, 1.0), (10.4, 21.8, .9), (8.6, 22.4, .8), (6.5, 22.3, .8)), ((10.3, 22, .8), (10, 19, .8), (10.8, 15, .9)),
        ((11, 12, 1.0), (10.6, 10.6, .9), (8.8, 10.6, .8), (7.3, 9.7, 1.0)), ((11, 11, .8), (12.6, 8.8, .8), (15.4, 7.9, .7), (18.8, 7.9, .8)), ((26.4, 7.9, .8), (28.6, 8.2, .8), (29, 10.4, .9)), ((29, 9.8, .8), (31, 10.6, .7), (32.6, 10.2, .7)),
        ((26.5, 15, .9), (27.2, 17.6, 1.0), (28, 20.2, 1.0), (27.4, 23.5, .9), (26.8, 28, .8), (27.2, 32.6, .9), (26, 32.8, .9)), ((29, 13.8, .9), (28.4, 16, .9)), ((27, 32.9, .9), (29, 33.6, .8), (31, 32.6, .8)), ((31, 32.7, .8), (33.6, 32.8, .8), (34.8, 30.4, .8), (35, 27, .9)),
        ((30.6, 21.4, .8), (33, 21.9, .8), (35, 22.6, .9)), ((35, 22, .8), (37, 20.7, .7), (38, 21, .8)), ((29, 47.4, .9), (28.6, 49, .8), (26.6, 50.6, .7), (25.4, 52.6, .5)))


def load():
    import viewer
    if not BEFORE.exists(): shutil.copytree(F, BEFORE)
    P = viewer.Project(str(ROOT)); d = P.load(next(k for k, r in enumerate(P.rows) if r[0] == 'Field_FabMoonlightVillage'))
    d['cells'] = viewer.grid((BEFORE/'map.txt').read_text()); d['cells'] = d['cells'][0] if isinstance(d['cells'], tuple) else d['cells']
    mt = [tuple(int(v, 0) for v in l.split('\t')) for l in (BEFORE/'metatiles.tsv').read_text().split('\n')[1:] if l.strip()]
    sheets = [np.array(Image.open(BEFORE/f'tiles_{c}.png')) for c in 'ab']; p = Image.open(BEFORE/'palette.png'); rgb = np.array(p.getpalette(), np.uint8).reshape(-1, 3) if p.mode == 'P' else None
    return d, mt, sheets, p


def compose():
    from town_forge import Town, near
    d, mt, sheets, p = load(); pal = [tuple(c) for c in d['palette']]; cells = d['cells']
    word = lambda l, x, z: mt[cells[(z + AT[l][1]) * 128 + x + AT[l][0]][0] & 4095]
    def pixels(e): q = sheets[(e & 1023) // 512]; t = (e & 1023) % 512; q = q[t // 32 * 8:t // 32 * 8 + 8, t % 32 * 8:t % 32 * 8 + 8]; return q[::-1 if e & 2048 else 1, ::-1 if e & 1024 else 1]
    lay = np.zeros((3, H * 2, W * 2), int)
    for l in range(3):
        for z in range(H):
            for x in range(W): lay[l, z * 2:z * 2 + 2, x * 2:x * 2 + 2] = np.array(word(l, x, z)).reshape(2, 2)
    colours = lambda e: {pal[(e >> 12) * 16 + i] for i in np.unique(pixels(e))}
    plain = np.zeros((H * 2, W * 2), bool); wet = np.zeros((H * 16, W * 16), bool); soil = set(GRASS) | EARTHY
    for (j, i), e in np.ndenumerate(lay[0]):
        c = colours(e) if e else set(); plain[j, i] = bool(c) and (c <= soil or (bool(c & EARTHY) and c <= soil | EDGES))
        if e >> 12 == 3: wet[j * 8:j * 8 + 8, i * 8:i * 8 + 8] = [[pal[48 + v] in ((16, 72, 104), (24, 88, 120), (40, 104, 136)) for v in line] for line in pixels(e)]
    grass = next(m for m, _ in collections.Counter(tuple(word(0, x, z)) for z in range(H) for x in range(W)).most_common() if all(e and colours(e) <= set(GRASS) for e in m))
    base = np.zeros((16, 16, 3), np.uint8)
    for k, e in enumerate(grass): base[k // 2 * 8:k // 2 * 8 + 8, k % 2 * 8:k % 2 * 8 + 8] = np.array(pal)[(e >> 12) * 16 + pixels(e)]
    t = Town(W, H, 54); light = base[..., 0] == GRASS[1][0]; tile = lambda a, b: np.where(light[..., None], np.array(b, np.uint8), np.array(a, np.uint8)).astype(np.uint8)
    t.base = base; t.fill(np.ones(t.X.shape, bool), base); far = near(t.X, t.Z, WAYS); t.fill(t.soften((t.slow * .8 + t.quick * .7 > 1.0) & (far > .8)), tile(*DRY))
    n = np.random.default_rng(21).random((16, 16)); n = gaussian_filter(n, .8, mode='wrap'); k = np.digitize(n, np.quantile(n, (.14, .5, .93))); earth = np.array(EARTH, np.uint8)[k]
    way = t.soften(far + t.slow * .18 + t.quick * .16 < 0); t.fill(way, earth); t.edge(way, (*RIM, 255), 1.5)
    # the banks: where the water's edge runs in squares, grass comes out over it and drops to it with a dark lip
    want = gaussian_filter(np.pad(wet, 24, mode='edge').astype(float), 9)[24:-24, 24:-24] - .20 * np.sin(t.Z * 1.05 + .6) * np.where(t.X < 22.5, 1, -1) - .09 * t.quick
    calm = ((t.Z > 18) & (t.Z < 42.5)) | (t.Z > 48.5); land = wet & calm & ~t.soften(want > .5, 1); bank = np.zeros((H * 16, W * 16, 4), np.uint8); bank[land] = np.dstack([np.tile(base, (H, W, 1)), np.full((H * 16, W * 16), 255, np.uint8)])[land]
    lip = distance_transform_edt(land) ; edge = land & (binary_dilation(wet & ~land, iterations=2)); bank[edge] = (*BANK[0], 255); edge = land & binary_dilation(wet & ~land, iterations=1); bank[edge] = (*BANK[1], 255)
    return d, mt, lay, plain, t, bank, wet, pal, sheets, pixels, colours, p


TREES = {'broad': (15, 16, 4, 5), 'pine': (36, 25, 3, 4), 'pine_b': (36, 30, 3, 4), 'pine_c': (32, 46, 3, 4)}      # whole ones that stand on the map already: x, y, columns, rows
WOOD = tuple((k, x, y) for k, x, y in (('pine_c', 1, 3), ('pine_b', 1, 18), ('pine', 1, 30), ('pine', 38, 21), ('pine_c', 38, 11), ('pine_b', 38, 40), ('pine', 1, 7), ('broad', 0, 9), ('pine_c', 1, 14), ('pine_b', 0, 16), ('broad', 0, 20), ('pine', 1, 23), ('pine_c', 0, 27), ('pine_b', 1, 33), ('broad', 0, 34), ('pine', 1, 38), ('pine_c', 0, 41), ('pine_b', 1, 44), ('broad', 0, 46), ('pine', 1, 49),
         ('pine_b', 38, 5), ('broad', 38, 8), ('pine', 38, 13), ('pine_c', 39, 16), ('pine_b', 38, 24), ('broad', 38, 27), ('pine', 38, 32), ('pine_c', 39, 34), ('broad', 38, 36), ('pine_b', 39, 41), ('pine', 38, 44), ('broad', 38, 47)))


def detached_tree_edge_pixels(rows):
    """Return clipped, disconnected neighbouring art within a single-tree crop.

    Preserve the main tree (even when its crown reaches the crop boundary)
    and any detached interior detail. Reject ambiguous substantial fragments
    rather than guessing which tree the author intended.
    """
    h, w = len(rows), len(rows[0])
    live = {(x, y) for y, row in enumerate(rows) for x, value in enumerate(row) if value}
    components = []
    while live:
        start = live.pop()
        points = {start}
        pending = [start]
        while pending:
            x, y = pending.pop()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    neighbour = (x + dx, y + dy)
                    if neighbour in live:
                        live.remove(neighbour)
                        points.add(neighbour)
                        pending.append(neighbour)
        components.append(points)
    if not components:
        raise ValueError("empty tree crop")
    main = max(components, key=len)
    clipped = set()
    for part in components:
        if part is main or not any(x in (0, w-1) or y in (0, h-1) for x, y in part):
            continue
        if 3 * len(part) >= len(main):
            raise ValueError("ambiguous tree crop: another substantial component touches its border")
        clipped.update(part)
    return clipped


def main():
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); a = ap.parse_args()
    d, mt, lay, plain, t, bank, wet, pal, sheets, pixels, colours, p = compose()
    index = {c: i for i, c in reversed(list(enumerate(COLOURS)))}; held = {}; anim = {int(q[3], 0) for q in (l.split('\t') for l in (BEFORE/'tileset_anims.tsv').read_text().split('\n')) if q[0] == 'frame'}
    new = lay.copy(); fresh = {}
    def put(q):
        for f in range(4):
            r = q[::-1 if f & 2 else 1, ::-1 if f & 1 else 1].tobytes()
            if r in fresh: return fresh[r], f
        fresh[q.tobytes()] = len(fresh); return len(fresh) - 1, 0
    todo = []; flat = np.zeros((16, 16), bool)
    # the Moon Pool's shore was one slab of bright blue: the grass comes up to the stones
    from scipy.ndimage import label
    x0, y0, x1, y1 = 4, 28, 11, 34; top = np.full(((y1 - y0) * 16, (x1 - x0) * 16), 0, int); zz = {}
    for l in (0, 1):
        for j in range(y0 * 2, y1 * 2):
            for i in range(x0 * 2, x1 * 2):
                e = int(lay[l, j, i]); q = pixels(e) if e and e >> 12 == 0 else np.zeros((8, 8), np.uint8); zz[l, j, i] = q
        im1 = np.block([[zz[l, j, i] for i in range(x0 * 2, x1 * 2)] for j in range(y0 * 2, y1 * 2)]); ids, n = label(np.isin(im1, (8, 12, 6)) if l < 0 else np.isin(im1, (8, 12))); size = np.bincount(ids.ravel()); big = np.isin(ids, [k for k in range(1, n + 1) if size[k] > 70])
        if not big.any(): continue
        g = np.tile(np.where(t.base[..., 0] == GRASS[1][0], 9, 7), (y1 - y0, x1 - x0)); im2 = np.where(big, g, im1).astype(np.uint8)
        for j in range(y0 * 2, y1 * 2):
            for i in range(x0 * 2, x1 * 2):
                v, u = (j - y0 * 2) * 8, (i - x0 * 2) * 8
                if big[v:v + 8, u:u + 8].any(): todo.append((l, j, i, put(im2[v:v + 8, u:u + 8].copy()), 0))
    # the woods over the side walls
    over = {}
    # Source rectangles previously included pieces of neighbouring crowns.
    # Make the mask from the composited mid/front tree, not from separate
    # layers (the trunk and crown can occupy different layers).
    clipped = {}
    for k, (sx, sy, w, h) in TREES.items():
        crop = np.zeros((h*16, w*16), dtype=np.uint8)
        for l in (1, 2):
            for v in range(h*2):
                for u in range(w*2):
                    e = int(lay[l, sy*2+v, sx*2+u])
                    if e and e >> 12 == 0:
                        q = pixels(e)
                        region = crop[v*8:v*8+8, u*8:u*8+8]
                        region[:] = np.where(q > 0, q, region)
        clipped[k] = detached_tree_edge_pixels(crop)
    for k, x, y in sorted(WOOD, key=lambda q: q[2] + TREES[q[0]][3]):
        sx, sy, w, h = TREES[k]
        for v in range(h * 2):
            for u in range(w * 2):
                for l in (1, 2):
                    e = int(lay[l, sy * 2 + v, sx * 2 + u]); j, i = y * 2 + v, x * 2 + u
                    if not e or e >> 12 or not (0 <= j < H * 2 and 0 <= i < W * 2): continue
                    q = pixels(e).copy()
                    for py in range(8):
                        for px in range(8):
                            if (u*8+px, v*8+py) in clipped[k]:
                                q[py, px] = 0
                    if not q.any(): continue
                    o = over.get((j, i))
                    if o is None: b = int(lay[2, j, i]); o = pixels(b).copy() if b and b >> 12 == 0 else np.zeros((8, 8), np.uint8) if not b else None
                    if o is None: continue
                    over[j, i] = np.where(q > 0, q, o).astype(np.uint8)
    todo += [(2, j, i, put(q.copy()), 0) for (j, i), q in over.items()]
    for j, i in np.argwhere(plain):
        q = t.low[j * 8:j * 8 + 8, i * 8:i * 8 + 8, :3]; todo.append((0, j, i, put(np.array([[index[tuple(int(v) for v in c)] for c in line] for line in q], np.uint8)), ROW))
    for j in range(H * 2):
        for i in range(W * 2):
            q = bank[j * 8:j * 8 + 8, i * 8:i * 8 + 8]
            if (q[..., 3] > 0).sum() < 4 or lay[1, j, i]: continue
            todo.append((1, j, i, put(np.array([[index[tuple(int(v) for v in c[:3])] if c[3] else 0 for c in line] for line in q], np.uint8)), ROW))
    for l, j, i, *_ in todo: new[l, j, i] = 0
    used = {int(e) & 1023 for e in new.ravel()} | {e & 1023 for m in mt[:0] for e in m}
    for dest in anim: used |= {dest + k for k in range(4)}
    free = [k for k in range(1, 1023) if k not in used]; have = {}                      # a drawn tile the map has already is not kept twice
    for k in sorted(used - {q for d0 in anim for q in range(d0, d0 + 4)} - {0}):
        for f in range(4): have.setdefault(pixels(k | f << 10).tobytes(), (k, f))
    same = {n: have[raw] for raw, n in fresh.items() if raw in have}; fresh = {raw: n for raw, n in fresh.items() if n not in same}
    print('drawn tiles', len(fresh), 'free', len(free), 'spots', len(todo)); assert len(fresh) <= len(free)
    slot = dict(zip(fresh.values(), free))
    for raw, n in fresh.items(): k = slot[n]; sheets[k // 512][k % 512 // 32 * 8:k % 512 // 32 * 8 + 8, k % 32 * 8:k % 32 * 8 + 8] = np.frombuffer(raw, np.uint8).reshape(8, 8)
    for l, j, i, (n, f), row in todo: k, g = same.get(n) or (slot[n], 0); new[l, j, i] = k | (f ^ g) << 10 | row << 12
    pal[ROW * 16:ROW * 16 + 16] = (COLOURS + [(0, 0, 0)] * 16)[:16]
    im = np.zeros((H * 16, W * 16, 3), np.uint8)
    for l in (0, 1, 2):
        for (j, i), e in np.ndenumerate(new[l]):
            if e: q = pixels(int(e)); on = q > 0; im[j * 8:j * 8 + 8, i * 8:i * 8 + 8][on] = np.array(pal)[(int(e) >> 12) * 16 + q][on]
    if a.write:
        table = [(0, 0, 0, 0)]; at = {table[0]: 0}; cells = [list(c) for c in d['cells']]
        for l in range(3):
            for z in range(H):
                for x in range(W):
                    m = tuple(int(e) for e in new[l, z * 2:z * 2 + 2, x * 2:x * 2 + 2].ravel())
                    if m not in at: at[m] = len(table); table.append(m)
                    k = (z + AT[l][1]) * 128 + x + AT[l][0]; cells[k][0] = cells[k][0] & ~4095 | at[m]
        assert len(table) < 1536, len(table); rows = (BEFORE/'map.txt').read_text().split('\n'); wide = max(len(q.split()) for q in rows[1:]); out = [rows[0]]
        for z, q in enumerate(rows[1:]):
            out.append(' '.join(':'.join([f'{cells[z * 128 + x][0]:04x}', *c.split(':')[1:]]) for x, c in enumerate(q.split())))
        (F/'map.txt').write_text('\n'.join(out)); head = (BEFORE/'metatiles.tsv').read_text().split('\n')[0]; (F/'metatiles.tsv').write_text(head + '\n' + ''.join('\t'.join(f'0x{e:x}' for e in m) + '\n' for m in table))
        for c, q in zip('ab', sheets): i = Image.fromarray(q, 'P'); i.putpalette(Image.open(BEFORE/f'tiles_{c}.png').getpalette()); i.save(F/f'tiles_{c}.png')
        q = p.copy(); flat_ = q.getpalette(); print('palette file', q.size, q.mode, len(flat_)); flat_[ROW * 48:ROW * 48 + 48] = [v for c in pal[ROW * 16:ROW * 16 + 16] for v in c]; q.putpalette(flat_); q.save(F/'palette.png'); print('squares', len(table))
    if a.png: Image.fromarray(im).resize((W * 32, H * 32), 0).save(a.png)


if __name__ == '__main__': main()
