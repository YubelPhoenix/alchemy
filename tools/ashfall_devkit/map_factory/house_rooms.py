#!/usr/bin/env python3
"""Our own houses from the wooden rooms of the original game (map row 0x22, CottageRoomsC): a shell of walls, cut, joined or
turned, bare floorboards, and furniture set down piece by piece with the ground each piece blocks. No room stays as it was.

Squares are the source map's for pieces and the new room's for places. `python3 house_rooms.py [--write] [--png DIR] [NAME ...]`"""
import argparse, re, sys
from collections import Counter
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT/'tools/qa/map_graphics'), str(ROOT/'tools/qa/collision')]
import viewer
DONOR, ROW, WALL, READ = 'Field_Map032', 0x22, 255, 50
EVEN, ODD = (0x4c, 0x4d, 0xa9), (0x2e, 0x2f, 0xcd)                 # the two rows of boards, each drawn three ways
FLOOR = {t | f for t in EVEN+ODD for f in (0, 0x8000, 0x4000, 0xc000)} | set(EVEN+ODD)

class Donor:
    def __init__(s, row=ROW, things=1, tiles=None):
        """`things`: the layer the furniture is on (the glow has the other); `tiles`: a floor that repeats, by source square"""
        s.row, s.things, s.shine, s.tiles = row, things, 3-things, tiles; s.P = viewer.Project(str(ROOT)); d = s.d = s.P.load(row); s.mt = [tuple(m) for m in d['mt']]; s.shapes = [tuple(v) for v in d['shapes']]
        g = np.array([[c[0] & 4095, c[1], c[2]] for c in d['cells']]).reshape(128, 128, 3); a = [(l[0]//2, l[1]//2) for l in d['layers']]
        s.lay = [g[z:z+60, x:x+60] for x, z in a]; s.blank = [int(Counter(l[:, :, 0].ravel().tolist()).most_common(1)[0][0]) for l in s.lay]

class House:
    """art[layer][z, x] holds donor metatiles; bit 12 means mirrored. ground[z, x] = (behaviour, shape)."""
    def __init__(s, D, x, z, w, h):
        s.D, s.w, s.h, s.x0, s.z0 = D, w, h, x, z; s.art = [np.full((h, w), D.blank[l]) for l in range(3)]; s.art[0] = D.lay[0][z:z+h, x:x+w, 0].copy()
        s.ground = D.lay[0][z:z+h, x:x+w, 1:].copy(); b = s.ground[:, :, 0]; b[(b >= 1) & (b <= 9)] = 1; b[b >= 10] = WALL
        s.ground[s.ground[:, :, 0] != 0, 1] = 0; s.turn = False
        s.even = Counter()
        for (j, i), m in np.ndenumerate(s.art[0]):
            if m & 4095 in EVEN: s.even[j % 2] += 1
            if m & 4095 in ODD: s.even[1-j % 2] += 1
        s.even = s.even.most_common(1)[0][0] if s.even else 0
    def boards(s, *rects):
        """bare floor, open to walk on"""
        for x, z, w, h in rects:
            for j in range(z, z+h):
                for i in range(x, x+w):
                    s.art[0][j, i] = s.D.tiles[(j+s.z0) % 2][(i+s.x0) % 4] if s.D.tiles else (EVEN if j % 2 == s.even else ODD)[(i*5+j*3) % 3]; s.ground[j, i] = (0, 0)
    def without(s, cols=(), rows=()):
        s.art = [np.delete(np.delete(a, list(rows), 0), list(cols), 1) for a in s.art]; s.ground = np.delete(np.delete(s.ground, list(rows), 0), list(cols), 1); s.h, s.w = s.art[0].shape; return s
    def wider(s, col, n):
        rep = [i for i in range(s.w) for _ in range(1+n if i == col else 1)]; s.art = [a[:, rep] for a in s.art]; s.ground = s.ground[:, rep]; s.w = len(rep); return s
    def deeper(s, row, n):
        rep = list(range(row+2))+[row, row+1]*(n//2)+list(range(row+2, s.h)); s.art = [a[rep] for a in s.art]; s.ground = s.ground[rep]; s.h = len(rep); return s
    def join(s, o, drop=0):
        """another shell on the right of this one, `drop` rows lower"""
        h = max(s.h, o.h+drop); f = lambda a, k, z: np.pad(a, ((z, h-a.shape[0]-z), (0, 0))+((0, 0),)*(a.ndim-2), constant_values=k)
        s.art = [np.concatenate([f(a, s.D.blank[l], 0), f(b, s.D.blank[l], drop)], 1) for l, (a, b) in enumerate(zip(s.art, o.art))]
        g = [f(v, 0, z) for v, z in ((s.ground, 0), (o.ground, drop))]
        for v, z, n in ((g[0], 0, s.h), (g[1], drop, o.h)): v[:z, :, 0] = WALL; v[z+n:, :, 0] = WALL
        s.ground = np.concatenate(g, 1); s.w += o.w; s.h = h; return s
    def put(s, piece, x, z, block=True, trim=''):
        """a piece at (x, z), with its own edges; `trim` drops the outer half of its left (L) or right (R) column"""
        px, pz, w, h = piece
        for l in (s.D.things,):
            for j in range(h):
                for i in range(w):
                    m = int(s.D.lay[l][pz+j, px+i, 0])
                    if m == s.D.blank[l] or not any(e & 1023 for e in s.D.mt[m]) : continue
                    if trim and i == (0 if trim == 'L' else w-1): t, o = s.D.mt[m], s.D.mt[s.D.blank[l]][0]; m = s.made((o, t[1], o, t[3]) if trim == 'L' else (t[0], o, t[2], o))
                    if 0 <= z+j < s.h and 0 <= x+i < s.w: s.art[l][z+j, x+i] = m
                    if block and s.ground[z+j, x+i, 0] == 0:
                        b, sh = (int(v) for v in s.D.lay[0][pz+j, px+i, 1:]); s.ground[z+j, x+i] = (b, sh) if b == 0 or b > 241 else (WALL, 0)
    def made(s, t):
        if t not in s.D.mt: s.D.mt.append(t)
        return s.D.mt.index(t)
    def close(s, *rects):
        """only these are ground; everything else is wall, but for the way out"""
        for (j, i), _ in np.ndenumerate(s.ground[:, :, 0]):
            if s.ground[j, i, 0] != 1 and not any(x <= i < x+w and z <= j < z+k for x, z, w, k in rects): s.ground[j, i] = (WALL, 0)
    def glow(s, piece, x, z):
        px, pz, w, h = piece
        for j in range(h):
            for i in range(w):
                m = int(s.D.lay[s.D.shine][pz+j, px+i, 0])
                if m != s.D.blank[s.D.shine]: s.art[s.D.shine][z+j, x+i] = m
    def colours(s, l):
        hd = s.D.d['header']; return {(e >> 12)*16+v for m in np.unique(s.art[l] & 4095) for e in s.D.mt[int(m)] if e & 1023 for v in set(viewer.tile_pixels(s.D.d['art'], hd[7+l]*512+(e & 1023), e)) if v}
    def free(s, *cells):
        for x, z in cells: s.ground[z, x] = (0, 0)
    def solid(s, *cells):
        for x, z in cells: s.ground[z, x] = (WALL, 0)
    def read(s, *cells, k=READ):
        for x, z in cells: s.ground[z, x] = (k, s.D.shapes.index((0, 2, 0, 0)))
    def flip(s): s.turn = True; s.art = [a[:, ::-1] ^ 4096 for a in s.art]; s.ground = s.ground[:, ::-1].copy(); return s
    def spot(s, px, pz): return (s.w*16-px if s.turn else px)+s.off[0]*16, pz+s.off[1]*16

def finish(s, size=(20, 16)):
    """metatiles, shapes and the 128-square grid of the finished room, centred, never smaller than the screen"""
    from tla_rooms import turned
    W, H = max(size[0], s.w+2), max(size[1], s.h+1); s.off = ox, oz = (W-s.w)//2, (H-s.h)//2; mt, shapes, grid = [(0, 0, 0, 0)], [(0, 0, 0, 0), (0, 2, 0, 0)], {}
    def tile(m):
        t = s.D.mt[m & 4095]
        if m & 4096: t = tuple(e ^ 1024 if e & 1023 or e >> 12 else e for e in (t[1], t[0], t[3], t[2]))
        if t not in mt: mt.append(t)
        return mt.index(t)
    def shape(k):
        t = s.D.shapes[k]; t = tuple(turned(t)) if s.turn else t
        if t not in shapes: shapes.append(t)
        return shapes.index(t)
    for l, (a, b) in enumerate(((0, 0),)+(((0, H), (W, 0)) if s.D.things == 1 else ((W, 0), (0, H)))):
        for j in range(H):
            for i in range(W):
                inside = 0 <= j-oz < s.h and 0 <= i-ox < s.w; m = tile(int(s.art[l][j-oz, i-ox]) if inside else s.D.blank[l]); g = (WALL, 0)
                if l == 0 and inside: g = (int(s.ground[j-oz, i-ox, 0]), shape(int(s.ground[j-oz, i-ox, 1])))
                elif l: g = (WALL, 0)
                grid[a+i, b+j] = (m, *g)
    start = [(i, j) for (i, j), g in grid.items() if g[1] == 1 and i < W and j < H]; seen, q = set(start), list(start)
    while q:
        x, z = q.pop()
        for c in ((x+1, z), (x-1, z), (x, z+1), (x, z-1)):
            if c not in seen and c[0] < W and c[1] < H and grid.get(c, (0, WALL))[1] == 0: seen.add(c); q.append(c)
    for c, g in list(grid.items()):
        if c[0] < W and c[1] < H and g[1] == 0 and c not in seen: grid[c] = (g[0], WALL, 0)
    s.W, s.H, s.mt, s.shapes, s.grid, s.seen = W, H, mt, shapes, grid, seen; return s

def write(s, folder, colour):
    from PIL import Image
    base = ROOT/'games/tbs/src/map'/(folder if '/' in folder else 'map_editor_'+folder); m = (base/'map.s').read_text(); W, H = s.W, s.H
    m = re.sub(r'map_header [^\n]+', f'map_header 0, 0, {W*2}, {H*2}, 3, {"2, 1" if s.D.things == 1 else "1, 2"}, 0, 2, 2, 0, 0', m)
    m = re.sub(r'(\tmap_layer [^\n]+\n)+', ''.join(f'\tmap_layer {a}, {b}, 16, 16, 0, 0, 255, 255\n' for a, b in ((0, 0),)+(((0, H*2), (W*2, 0)) if s.D.things == 1 else ((W*2, 0), (0, H*2)))), m); (base/'map.s').write_text(m)
    (base/'metatiles.tsv').write_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16\n'+''.join('\t'.join('0x%x' % v for v in q)+'\n' for q in s.mt))
    head = (base/'shapes.tsv').read_text().splitlines()[0]; (base/'shapes.tsv').write_text(head+'\n'+''.join('\t'.join(map(str, q))+'\n' for q in s.shapes))
    (base/'map.txt').write_text('grid:128x128\tat:0,0\tfill:0:ff:0\n'+''.join(' '.join('%x:%x:%x' % s.grid[x, z] if (x, z) in s.grid else '0:ff:0' for x in range(W*2))+'\n' for z in range(H*2)))
    for k, n in (('ANIMATION', 'tileset_anims.tsv'), ('BLEND', 'blend.tsv')):
        from native_room import source
        (base/n).write_text(source(s.D.P, DONOR, k).read_text())
    if colour:
        from port_veylan import tint
        im = Image.open(s.D.P.path(s.D.P.source(s.D.P.labels['Tileset_Set24Palette'], 'PALETTE'))); light, solid = s.colours(s.D.shine), s.colours(0) | s.colours(s.D.things)      # the glow keeps its own colours, frame by frame
        p = im.getpalette(); q = list(p)
        for i in range(len(p)//3):
            if i in solid-light or getattr(colour, 'all', False): q[i*3:i*3+3] = colour(p[i*3:i*3+3]) if callable(colour) else tint(p[i*3:i*3+3], *colour)
        im.putpalette(q); im.save(base/'palette.png')

def picture(s, palette=None):
    d = dict(s.D.d); k = s.D.things == 1; d['header'] = [0, 0, s.W*2, s.H*2, 3, 2 if k else 1, 1 if k else 2, 0, 2, 2, 0, 0]
    d['layers'] = [[a, b, 16, 16, 0, 0, 255, 255] for a, b in ((0, 0),)+(((0, s.H*2), (s.W*2, 0)) if k else ((s.W*2, 0), (0, s.H*2)))]
    d['mt'] = s.mt; d['shapes'] = s.shapes; d['cells'] = [s.grid.get((i % 128, i//128), (0, 255, 0)) for i in range(16384)]
    if palette is not None: d['palette'] = palette
    return s.D.P.render_detailed(s.D.row, scene_data=d)[0].convert('RGB')

# Pieces: x, z, width, height on the source map.
HEARTH, HEARTH_B, KITCHEN = (9, 3, 3, 5), (22, 1, 3, 5), (1, 43, 6, 5)
BED, BED_WIDE, BED_LEFT = (34, 22, 3, 3), (27, 31, 4, 3), (23, 6, 5, 3)
ROUND, TABLE, TABLE_STOOLS, STOOL = (7, 10, 4, 2), (3, 51, 2, 2), (20, 12, 4, 2), (8, 52, 1, 1)
CRATES, CRATES_B, BUNDLE, BASKET, SACKS, JAR, HERBS = (31, 28, 2, 2), (29, 24, 2, 2), (4, 12, 1, 1), (5, 13, 1, 1), (31, 32, 1, 1), (4, 13, 1, 1), (12, 23, 1, 2)
POTS, POTS_R, POTS_L, BENCH = (13, 23, 3, 2), (13, 7, 2, 3), (19, 6, 2, 3), (11, 51, 3, 2)
COUNTER, COUNTER_L, BOOKS, PLANT = (8, 27, 8, 2), (33, 28, 5, 2), (26, 23, 3, 4), (45, 49, 2, 2)
RUG, NOTES = (48, 51, 3, 2), (35, 20, 2, 2)
GLOWS = dict(fire=(8, 4, 5, 4), door=(10, 13, 2, 2))

def shell(D, k):
    """the walls of one room, emptied; the door's glow goes in with it"""
    if k == 'A': s = House(D, 2, 3, 14, 12); s.boards((2, 5, 10, 5), (3, 10, 8, 1), (8, 2, 2, 3)); door = (8, 11)
    if k == 'B': s = House(D, 18, 1, 11, 17); s.boards((2, 6, 7, 8), (2, 14, 6, 2), (4, 3, 3, 3)); door = (6, 16)
    if k == 'D': s = House(D, 5, 21, 15, 13); s.boards((4, 3, 1, 1), (2, 4, 11, 6), (6, 10, 5, 1)); s.art[0][3, 3] = D.lay[0][24, 16, 0] | 4096; door = (9, 11)
    if k == 'E': s = House(D, 25, 19, 16, 17); s.boards((2, 6, 4, 8), (6, 9, 3, 4), (9, 5, 4, 8), (10, 13, 3, 1), (13, 10, 1, 1)); door = (10, 15)
    if k == 'F': s = House(D, 0, 41, 7, 13).without(rows=(8,)); s.even = shell(D, 'A').even; s.boards((2, 5, 5, 6)); return s   # the kitchen end of the big inn
    s.glow(GLOWS['door'], door[0], door[1]-1); return s

def fire(s, x, z, b=False):
    """the hearth, its shelf and its glow, in an alcove whose first square is x"""
    s.put(HEARTH_B if b else HEARTH, x, z); s.glow(GLOWS['fire'], x-1, z+1)

DIM, WARM, COLD = (None, .80, .55), (None, 1., .86), (.10, .92, .42)

def blackmere_home(D):
    """An old woman mending her son's coat: one room, one bed, and the table with the jar."""
    s = shell(D, 'A').without(cols=(3, 4)); fire(s, 5, 0); s.put(ROUND, 2, 6); s.put(STOOL, 4, 8); s.put(BED, 7, 5); s.put(BASKET, 2, 5); s.put(BUNDLE, 9, 8)
    s.read((2, 7), (3, 7), (4, 7), (5, 7)); return s.flip(), dict(door=(6, 10), who=[(6, 8)]), DIM

def blackmere_family(D):
    """Her sister and the children came last night: three beds pushed in wherever they fit."""
    s = shell(D, 'E'); s.put(BED, 2, 6); s.put(BED, 2, 10); s.put(BED, 10, 5); s.put(TABLE, 7, 10); s.put(STOOL, 6, 11); s.put(SACKS, 5, 13); s.put(BASKET, 12, 9); s.put(NOTES, 10, 1)
    s.read((7, 11), (8, 11)); return s.flip(), dict(door=(10, 14), who=[(9, 9), (10, 11), (6, 9), (5, 8)]), DIM

def blackmere_workshop(D):
    """Carts and barrels: a long bench, what wood they left him, and the barrels nobody has paid for."""
    s = shell(D, 'D').without(cols=(8,)); s.put(TABLE, 4, 6); s.put(TABLE, 6, 6); s.put(STOOL, 5, 8); s.put(CRATES, 2, 4); s.put(CRATES_B, 9, 3)
    for x, z in ((11, 5), (11, 6), (11, 8), (10, 9)): s.put(BASKET, x, z)
    for x, z in ((2, 7), (2, 8), (3, 8), (3, 9)): s.put(BUNDLE, x, z)
    return s.flip(), dict(door=(8, 10), who=[(6, 8)]), DIM

def blackmere_depot(D):
    """The stock they count and do not give out: crates to the walls, and the desk where the list lies."""
    s = shell(D, 'D').wider(8, 2); s.art[0][11, 8:10] = D.blank[0]; s.put(COUNTER_L, 9, 5)
    for x, z in ((2, 4), (4, 3), (6, 3), (2, 6), (4, 5)): s.put(CRATES, x, z)
    for x, z in ((2, 8), (3, 8), (2, 9)): s.put(SACKS, x, z)
    for x, z in ((14, 4), (14, 5), (13, 4)): s.put(BASKET, x, z)
    s.put(CRATES_B, 12, 8); s.read((10, 6), (11, 6), (12, 6), (13, 6)); return s, dict(door=(11, 10), out=(8, 9), who=[(8, 6)]), DIM

def veilrest_lodging(D):
    """Four beds for whoever comes in off the road."""
    s = shell(D, 'B'); fire(s, 4, 0, True)
    for x, z in ((2, 6), (6, 6), (2, 10), (6, 10)): s.put(BED, x, z)
    s.put(SACKS, 2, 13); return s.flip(), dict(door=(6, 15), who=[(8, 13), (3, 14)], friends=[(4, 14), (5, 13), (3, 15)]), WARM

def veilrest_kitchen(D):
    """Two stoves, a long table and the water jars: supper for everyone who came in today."""
    s = shell(D, 'F').join(shell(D, 'A').without(cols=(0, 1, 2, 3, 4)))
    s.put(KITCHEN, 1, 2); fire(s, 9, 0) ; s.put(ROUND, 5, 7); s.put(BENCH, 2, 9); s.put(JAR, 12, 5); s.put(JAR, 13, 5); s.put(JAR, 13, 6); s.put(POTS, 11, 7)
    return s, dict(door=(10, 10), who=[(8, 9)]), WARM

def veilrest_family(D):
    """Hers, the girl's with the clean blanket, and room at the table for the boy."""
    s = shell(D, 'B').without(rows=(9, 10)); fire(s, 4, 0, True); s.put(BED, 2, 7); s.put(BED, 6, 6); s.put(TABLE, 2, 11); s.put(STOOL, 4, 11); s.put(RUG, 4, 9, block=False); s.put(PLANT, 7, 9); s.put(BASKET, 2, 6)
    return s, dict(door=(6, 13), who=[(4, 10), (5, 8), (4, 13)], after=[(6, 11)]), WARM

def veilrest_provisioner(D):
    """Little left: a counter, one row of jars and the last of the herbs."""
    s = shell(D, 'D'); s.put(COUNTER, 2, 6); s.put(POTS, 4, 2); s.put(HERBS, 8, 2); s.put(BASKET, 10, 4); s.put(BASKET, 2, 9); s.put(SACKS, 11, 8); s.put(RUG, 7, 8); s.put(PANS, 3, 1)
    return s.flip(), dict(door=(9, 10), who=[(10, 7)]), WARM

def parish_mender(D):
    """Coats for the people turned away at the hall, in piles by a small table."""
    s = shell(D, 'D').without(cols=(6, 7, 8)); s.put(TABLE_STOOLS, 3, 5); s.put(BED, 7, 5)
    for x, z in ((2, 4), (3, 4), (2, 7), (2, 8), (3, 8)): s.put(SACKS, x, z)
    s.put(BASKET, 3, 9); return s, dict(door=(6, 10), who=[(5, 7)]), COLD

def parish_pantry(D):
    """What she set aside, behind the crates."""
    s = shell(D, 'B').without(rows=(8, 9, 10, 11)); s.put(CRATES, 4, 3)
    for x, z in ((6, 3), (6, 4), (2, 6), (3, 6), (2, 7)): s.put(SACKS, x, z)
    for x, z in ((8, 6), (8, 7), (7, 6), (2, 10)): s.put(BASKET, x, z)
    s.put(JAR, 8, 9); s.put(TABLE, 2, 8); return s.flip(), dict(door=(6, 11), who=[(5, 8)]), COLD
PANS = (16, 22, 2, 2)

# Mournhollow, where nobody has lived for years: no fire, no light at the windows, the colours gone out of everything.
def faded(c): g = .3*c[0]+.59*c[1]+.11*c[2]; return [int(max(0, min(248, (g+(v-g)*.42)*k)))//8*8 for v, k in zip(c, (.80, .80, .86))]
faded.all = True      # two of the houses share one palette
def dark(s): s.art[s.D.shine][:] = s.D.blank[s.D.shine]; return s

def mournhollow_home(D):
    """The large home: two rooms with a wall between, beds made, and two cups still on the table."""
    s = shell(D, 'E'); s.put(BED, 9, 4); s.put(BED_WIDE, 2, 12); s.put(BOOKS, 2, 4); s.put(TABLE_STOOLS, 10, 9); s.put(JAR, 13, 5); s.put(BASKET, 2, 9); s.put(CRATES, 4, 6); s.put(RUG, 3, 9, block=False)
    s.free((12, 4), (13, 6), (13, 7), (6, 13), (7, 13)); s.solid((10, 9), (10, 10), (5, 12)); s.read((11, 9), (12, 9), (11, 10), (12, 10)); return dark(s), dict(door=(10, 15), who=[(11, 12), (4, 10)]), faded

def mournhollow_east(D):
    """The people who ate here: one room, the stove, a bare table and the flour sack that was never filled again."""
    s = shell(D, 'A'); s.put(HEARTH, 7, 0); s.put(TABLE, 4, 7); s.put(STOOL, 3, 8); s.put(STOOL, 6, 7); s.put(BED, 10, 5); s.put(POTS_L, 1, 4); s.put(BASKET, 6, 8); s.put(BUNDLE, 10, 8); s.put(RUG, 7, 9, block=False)
    s.free((2, 10)); s.read((4, 7), (5, 7), (4, 8), (5, 8), (6, 8)); return dark(s.flip()), dict(door=(8, 11), who=[(5, 9)]), faded

def mournhollow_provisioner(D):
    """A long shop: the counter with the last delivery's paper on it, and hardly anything behind it."""
    s = shell(D, 'B'); s.put(COUNTER_L, 2, 8); s.put(PANS, 4, 1); s.put(CRATES, 7, 6); s.put(BASKET, 8, 8); s.put(CRATES_B, 2, 12); s.put(BUNDLE, 8, 12); s.put(BASKET, 2, 6)
    s.solid((2, 8), (3, 8)); s.read((3, 9), (4, 9), (5, 9)); s.read((7, 7), (8, 7), (8, 8), k=51); return dark(s), dict(door=(6, 16), who=[(5, 11), (6, 7)]), faded

HOUSES = {'MournhollowHome': (mournhollow_home, 'mournhollowhome'), 'MournhollowEastHome': (mournhollow_east, 'mournholloweasthome'), 'MournhollowProvisioner': (mournhollow_provisioner, 'mournhollowprovisioner'),
          'BlackmereHome': (blackmere_home, 'blackmerehome'), 'BlackmereFamilyHome': (blackmere_family, 'blackmere_familyhome'), 'BlackmereWorkshop': (blackmere_workshop, 'blackmere_workshop'),
          'BlackmereDepot': (blackmere_depot, 'blackmeredepot'), 'VeilrestLodging': (veilrest_lodging, 'veilrestlodging'), 'VeilrestKitchen': (veilrest_kitchen, 'veilrestkitchen'),
          'VeilrestFamilyHome': (veilrest_family, 'veilrestfamilyhome'), 'VeilrestProvisioner': (veilrest_provisioner, 'veilrestprovisioner'),
          'ParishMenderHome': (parish_mender, 'parishmenderhome'), 'ParishPantry': (parish_pantry, 'parishpantry')}

if __name__ == '__main__':
    from PIL import Image, ImageDraw
    ap = argparse.ArgumentParser(); ap.add_argument('names', nargs='*'); ap.add_argument('--write', action='store_true'); ap.add_argument('--sheet'); a = ap.parse_args(); D = Donor(); ims = []
    for n in a.names or HOUSES:
        make, folder = HOUSES[n]; s, at, colour = make(D); finish(s); at = {k: [s.spot(x*16+8, z*16+8) for x, z in v] if isinstance(v, list) else s.spot(v[0]*16+(16 if k == 'door' else 8), v[1]*16+8) for k, v in at.items()}
        shut = [k for k, v in at.items() for p in (v if isinstance(v, list) else [v]) if (p[0]//16, p[1]//16) not in s.seen]
        print(n, (s.W, s.H), at, 'metatiles', len(s.mt), 'BLOCKED: '+','.join(shut) if shut else '')
        if a.write: write(s, folder, colour)
        if a.sheet:
            im = picture(s); d = ImageDraw.Draw(im); d.text((2, 0), n, fill='white')
            for x, z in s.seen: d.point((x*16+8, z*16+8), fill=(0, 255, 0))
            for v in at.values():
                for p in v if isinstance(v, list) else [v]: d.ellipse((p[0]-3, p[1]-3, p[0]+3, p[1]+3), outline=(255, 0, 255))
            ims.append(im)
    if ims:
        o = Image.new('RGB', (5*330, 2*290)); [o.paste(im, (k % 5*330, k//5*290)) for k, im in enumerate(ims)]; o.save(a.sheet)
