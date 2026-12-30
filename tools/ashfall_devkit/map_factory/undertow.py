#!/usr/bin/env python3
"""The Undertow Cisterns (Drowned Reach): the drains under the hill, which somebody has locked. The plan and its puzzles are ours (undertow_plan.py); the pieces
are the Lost Age's: brick, flagstone and stone blocks (map 196), the falls' streaks for a current (202), the sea for still water (144), the disc for a wheel (270)."""
import argparse
import numpy as np
from PIL import Image, ImageDraw
import deepberth as D
import undertow_plan as P
from undertow_plan import N, E, S, West, FLOOR, DEEP, POST
from deepberth import art, recolour, lone
from tla_pieces import Canvas, pack

W, H = 64, 64
D.W, D.H = W, H; D.GLOW = np.zeros((H * 16, W * 16), bool)
SHADES = np.array([(56, 40, 104), (72, 48, 128), (88, 72, 152), (112, 88, 176)], np.uint8)     # a current
STILL = np.array([(24, 16, 56), (32, 24, 72), (48, 32, 88), (64, 48, 112)], np.uint8)            # deep and still
DARK, LIP = (24, 16, 40, 255), (176, 176, 184, 255)
STEPS = 8
SPARE = (50, 0)


def brick(h, l, s):
    if l < .02: return None
    if h < .12 and l < .3: return (.70, l * .5, .3)                    # the dark over the walls
    if .45 < h < .75: return (.56, l * .80, min(.30, s * .7))
    return (.42, l * .80, s * .5) if s > .04 else (.55, l * .80, .06)


ALL = (0, 1, 2)
def cell(x, z, w=1, h=1): return recolour(art(196, (x, z, x + w, z + h), ALL), brick)
def over(im, a, x, z, m=None):
    h, w = a.shape[:2]; m = a[..., 3] > 0 if m is None else m; im[z:z + h, x:x + w][m] = a[m]


def shaded(a, q, colours):
    a = a[..., :3].astype(float) @ (.3, .59, .11); return colours[np.digitize(a, np.percentile(a, q))]


# Two squares by two of the river above the great falls (202): water as the Lost Age draws it from above, never the falls' own streaks (the author, 29 December
# 2026: "the water isnt looking like water. It looks like lines"). Two moving tiles may not be alike.
RIVER = {S: (0, 0), E: (3, 5), None: (13, 10)}                      # one drawing, begun elsewhere each time


def river(way, colours, cut):
    return np.roll(shaded(art(202, (26, 22, 28, 24)), cut, colours), RIVER[way], (0, 1))


def current(way, step=0):
    """Two squares by two of moving water. The ripples lie flat whichever way it runs; the whole of it slides four pixels a picture."""
    a = river(S if way in (N, S) else E, SHADES, (28, 74, 95)); a = np.roll(a, step * 4, 0 if way in (N, S) else 1)
    a = a[::-1] if way == N else a[:, ::-1] if way == West else a
    return np.dstack([a, np.full((32, 32), 255, np.uint8)])


def still(step=0):
    a = np.roll(river(None, STILL, (30, 74, 95)), ((step + 1) // 2 % 4 if step < 5 else (8 - step + 1) // 2), 1)
    return np.dstack([a, np.full((32, 32), 255, np.uint8)])


def square(a, x, z): return a[z % 2 * 16:z % 2 * 16 + 16, x % 2 * 16:x % 2 * 16 + 16]


def block():
    """a stone block, cut out of the water it stands in"""
    a = art(196, (9, 30, 10, 31), ALL).copy(); z, x = np.mgrid[:16, :16]; a[(x < 1) | (x > 14) | (z < 1) | (z > 14)] = 0; return recolour(a, brick)


def drain():
    """the inner ring of the great disc: a wheel for one hand"""
    from lockworks import disc
    a = disc()[10:37, 15:46].copy(); z, x = np.mgrid[:27, :31]; a[((x - 15) / 15.5) ** 2 + ((z - 13) / 13.5) ** 2 > 1] = 0; return a


def wet(x, z):
    a = cell(4 + x % 4, 30 + z % 2).copy(); a[..., :3] = a[..., :3] * .55 + np.array((40, 32, 80)) * .3; return a


def compose(turned=(0, 0)):
    from lockworks import disc, cell as works
    g, way = P.grid(); g = np.pad(g, ((0, 0), (0, W - P.W))); im = np.zeros((H * 16, W * 16, 4), np.uint8); im[..., 3] = 255
    put = lambda a, x, z: over(im, a, x * 16, z * 16); solid = g > 0; s = lambda x, z: 0 <= x < W and 0 <= z < H and solid[z, x]
    for z, x in np.argwhere(solid):
        if g[z, x] == FLOOR and (x, z) not in P.STONES: put(cell(4 + x % 4, 30 + z % 2), x, z)
        elif (x, z) in way: d, k = way[x, z]; put(square(current((-d[0], -d[1]) if k is not None and turned[k] else d), x, z), x, z)
        else: put(square(still(), x, z), x, z)
        if g[z, x] == POST: put(block(), x, z)
    for x, z in P.STONES: put(cell(4 + x % 4, 30), x, z)
    for z, x in np.argwhere(g == FLOOR):                               # the stone's edge over the water: a pale lip, and its shadow
        for dx, dz in (N, E, S, West):
            if s(x + dx, z + dz) and g[z + dz, x + dx] != FLOOR:
                X, Z = x * 16, z * 16; r = {N: (slice(Z, Z + 2), slice(X, X + 16)), S: (slice(Z + 14, Z + 16), slice(X, X + 16)), West: (slice(Z, Z + 16), slice(X, X + 2)), E: (slice(Z, Z + 16), slice(X + 14, X + 16))}[dx, dz]
                im[r] = LIP; q = {N: (slice(Z, Z + 1), r[1]), S: (slice(Z + 15, Z + 16), r[1]), West: (r[0], slice(X, X + 1)), E: (r[0], slice(X + 15, X + 16))}[dx, dz]; im[q] = DARK
    wall = {}
    for z, x in np.argwhere(~solid):
        for d in (1, 2, 3):
            if s(x, z + d) and not any(s(x, z + e) for e in range(1, d)): wall[x, z] = 3 - d
    left, right = cell(2, 30), cell(2, 30)[:, ::-1]; tl = cell(2, 26); foot = cell(4, 32)
    for (x, z), r in wall.items(): put(cell(12 + x % 2, 26 + r), x, z)
    full = lambda x, z: s(x, z) or (x, z) in wall
    for z, x in np.argwhere(~solid):
        x, z = int(x), int(z)
        if (x, z) in wall and wall[x, z] > 0: continue
        top = wall.get((x, z)) == 0
        if s(x, z - 1): put(foot, x, z)
        if top: continue
        for dx, a in ((1, left), (-1, right)):
            if full(x + dx, z): put(a if s(x + dx, z) or wall.get((x + dx, z), 0) > 0 else (tl if dx > 0 else tl[:, ::-1]), x, z)
    door = cell(3, 26, 3, 3); hole = np.zeros((48, 48), bool); hole[18:, 17:32] = True; door[hole & (door[..., 3] == 0)] = (8, 8, 16, 255)
    put(door, P.START[0] - 1, P.START[1] - 3); put(door, 42, 48)
    for x in (11, 15, 19):                                              # the three mouths of the great drain, shut
        put(door, x, 48); [put(works(261, 11, 17), x + 1, z) for z in (49, 50)]
    for _, (x, z) in P.WHEELS: a = drain(); over(im, a, x * 16 + 8 - 15, z * 16 + 8 - 13); put(works(261, 11, 17), x, z)
    put(disc(), 25, 54); put(works(261, 11, 17), 26, 55)
    a = drain(); over(im, a, 43 * 16 + 8 - 15, 53 * 16 + 8 - 13); put(works(261, 11, 17), 43, 53)
    from weighhouse import Room, alone, piece as bit
    lamp = alone(bit(Room(252, 0, 0, 60, 60, None), 26, 21, 1, 1)); crate = D.thing(D.CRATE)
    for x, z in P.CRATES: over(im, crate, x * 16, z * 16 + 16 - crate.shape[0])
    dry = im.copy(); [D.lit(im, x * 16 + 8, z * 16 + 8) for x, z in P.LAMPS]
    for z, x in np.argwhere((g == DEEP) | (g == POST)): r = (slice(z * 16, z * 16 + 16), slice(x * 16, x * 16 + 16)); im[r] = dry[r]        # water takes no light: it moves
    for x, z in P.LAMPS: over(im, lamp, x * 16 + 8 - lamp.shape[1] // 2, z * 16 + 14 - lamp.shape[0])
    return im, g, way


MAIN, LEDGE = (26, 55), (43, 53)
def layers(g, way):
    ev = np.where(g == FLOOR, 0, 255); ev[g == POST] = 255
    for x, z in way: ev[z, x] = 0
    for x, z in P.LAMPS + P.CRATES: ev[z, x] = 255
    for n, (_, (x, z)) in enumerate(P.WHEELS): ev[z, x] = 40 + n
    ev[MAIN[1], MAIN[0]] = 43; ev[LEDGE[1], LEDGE[0]] = 255
    for n, (x, z) in enumerate(P.CHESTS): ev[z, x] = 100 + n
    return ev


class Flow:
    n = 'flow'; colours = [[[0, 0, 0]] + [[int(v) for v in c] for c in q] + [[0, 0, 0]] * 11 for q in (SHADES, STILL)]


def coded(a, row):
    """water as tiles in its own four colours"""
    q = np.zeros(a.shape[:2], np.uint8)
    for i, c in enumerate((SHADES, STILL)[row]): q[(a[..., :3] == c).all(-1)] = i + 1
    return [(np.ascontiguousarray(q[z:z + 8, x:x + 8]).tobytes(), ('flow', row)) for z in range(0, len(q), 8) for x in range(0, len(q), 8)]


def moving(step): return coded(current(S, step), 0) + coded(current(E, step), 0) + coded(still(step), 1)


def animate(folder, count):
    """The water's eight pictures in tiles_d, forty-eight tiles each, and the script that shows them. The other ways are the same tiles turned over."""
    a = np.zeros((128, 256), np.uint8); rows = ['channel\t0x0']
    for k in range(STEPS):
        at = k * count
        for i, (t, _) in enumerate(moving(k)): j = at + i; a[j // 32 * 8:j // 32 * 8 + 8, j % 32 * 8:j % 32 * 8 + 8] = np.frombuffer(t, np.uint8).reshape(8, 8)
        rows.append(f'frame\t0x{0x600 + at:x}\t{count}\t0x1\t6')
    im = Image.open(folder / 'tiles_d.png'); assert im.size == (256, 128); out = Image.fromarray(a, 'P'); out.putpalette(im.getpalette()); out.save(folder / 'tiles_d.png')
    old = (folder.parent / 'fab_last_quays/tileset_anims.tsv').read_text().split('\n'); head = old[:old.index(next(r for r in old if r.startswith('channel')))]
    (folder / 'tileset_anims.tsv').write_text('\n'.join(head + rows + ['jump\t0', 'end']) + '\n')


WAYS = (West, E, N, S)
def write():
    from tla_import import ROOT, MAPS
    im, g, way = compose(); ev = layers(g, way); X, Z = SPARE
    ev[P.START[1] - 1, P.START[0]] = 1
    for i in range(8): im[(Z + 2 + i // 4) * 16:(Z + 3 + i // 4) * 16, (X + i % 4) * 16:(X + i % 4 + 1) * 16] = wet(i % 4, i // 4)
    ev[:, P.W:] = 255; ev[Z + 2:Z + 4, X:X + 4] = 0; ev[Z:Z + 2, X:X + 8] = 0                 # the four ways, two squares by two; then still water, which nobody stands on
    im[(im[..., :3] == 0).all(-1)] = 0; water = {(int(x), int(z)): (square(current(way[x, z][0]), x, z), 0) if (x, z) in way else (square(still(), x, z), 1) for z, x in np.argwhere(g == DEEP)}
    for j in (0, 1):
        for i in range(10): water[X + i, Z + j] = (square(current(WAYS[i // 2]), i, j), 0) if i < 8 else (square(still(), i, j), 1)
    for x, z in water: im[z * 16:z * 16 + 16, x * 16:x * 16 + 16] = 0
    c = Canvas(W, H); c.event = ev; c.tiles = D.tiles(im, np.zeros_like(im), rows=11)
    for (x, z), (a, row) in water.items():
        for i, t in enumerate(coded(a, row)): c.tiles[0][z * 2 + i // 2, x * 2 + i % 2] = t
    for z, x in np.argwhere((ev >= 40) & (ev < 100)): c.shape[z][x] = (0, 16, 0, 0)
    first = moving(0); assert len({min(np.frombuffer(t, np.uint8).reshape(8, 8)[::a, ::b].tobytes() for a in (1, -1) for b in (1, -1)) for t, _ in first}) == 48, 'two moving tiles alike'
    print(pack(c, 'fab_undertow', 'Field_FabUndertow', 'Our own drains, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/undertow.py', (D.Mixed, Flow, D.source(91)), anims='games/tbs/src/map/fab_undertow/tileset_anims.script.lz', split=True, first=first))
    f = MAPS / 'fab_undertow'; animate(f, 48); m = f / 'map.s'
    m.write_text(m.read_text().replace('\ttreasure_spots_end', ''.join(f'\ttreasure_spot {x}, {z}, {100 + n}\n' for n, (x, z) in enumerate(P.CHESTS)) + '\ttreasure_spots_end', 1))
    d = {West: 'FACING_WEST', E: 'FACING_EAST', N: 'FACING_NORTH', S: 'FACING_SOUTH'}; t = '/* Written by tools/ashfall_devkit/map_factory/undertow.py from undertow_plan.py. */\n'
    t += 'static const struct UnderStream sUnderStreams[] = {' + ', '.join('{%d, %d, %d, %d, %d, %d}' % (*r[:4], WAYS.index(r[4]), -1 if r[5] is None else r[5]) for r in P.STREAMS) + '};\n'
    t += 'static const struct UnderSquare sUnderSpots[] = {' + ', '.join('{%d, %d}' % q for q in P.SPOTS) + '};\n#define UNDER_SPOTS %d\n' % len(P.SPOTS)
    t += '#define UNDER_SPOT_ACTORS ' + ', '.join('SPOT(%d, %d)' % q for q in P.SPOTS) + '\n'
    t += '#define UNDER_SPARE_X %d\n#define UNDER_MAP_WIDTH %d\n#define UNDER_MAP_HEIGHT %d\n' % (X, P.W, P.H)
    (ROOT / 'games/tbs/src/scene/undertow_plan.inc').write_text(t)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); args = ap.parse_args()
    if args.png: im, g, way = compose(); Image.fromarray(im[:, :P.W * 16, :3]).resize((P.W * 32, H * 32), 0).save(args.png)
    if args.write: write()
