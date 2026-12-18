"""Caer Vareth as a capital: white ramparts, the dragon court at the head of the
avenue, a domed royal court, worn ground and planted lots.

Only pictures from the matching Tolbi map (map_119) and new ground tiles mixed
from the capital's own colours. Every door, entrance, person and stair keeps its
place: rewrites map.txt, metatiles.tsv and tiles_a.png from the R655 capital.
"""
import argparse, json, math, random
from pathlib import Path
from PIL import Image
import mapfab as mf

P = Path('games/tbs/src/map/fab_caer_vareth')
GRASS, ROAD, WALL = 79, 44, 0xff
GRASSES, ROADS = (79, 141), (44, 39)                         # each ground alternates two pictures
PEOPLE = [(12, 21), (45, 21), (26, 21), (18, 21), (35, 35), (28, 35), (13, 35), (22, 35), (8, 7), (10, 9), (34, 9), (42, 7)]


class Capital:
    def __init__(self):
        self.s = mf.Source.get('fab_caer_vareth'); self.d = mf.Source.get('map_119')
        self.W, self.H = self.s.W, self.s.H
        self.g = [[[list(self.s.cell(li, x, y)) for x in range(self.W)] for y in range(self.H)] for li in range(3)]
        self.t = mf.Tables(self.s, existing=(self.s.d['mt'], self.s.d['shapes']))
        self.clear = self.s.cell(1, 12, 14)[0]
        self.sheet = Image.open(P / 'tiles_a.png'); self.px = self.sheet.load()
        used = {w & 1023 for y in range(self.H) for x in range(self.W) for w in self.s.d['mt'][self.s.cell(0, x, y)[0] & 4095]}
        used |= {w & 1023 for r in self.s.d['mt'] for w in r}
        self.free = [a for a in range(512, 1024) if a not in used]; self.made = {}

    # -- pictures ------------------------------------------------------------
    def word(self, src, li, x, y, flip=False):
        p = src.cell(li, x, y)[0]
        row = src.d['mt'][p & 4095]
        for w in row:                                        # same pixels and colours in the capital, or refuse
            a = src.d['header'][7 + li] * 512 + (w & 1023); v = mf.viewer.tile_pixels(src.d['art'], a, w)
            assert v == mf.viewer.tile_pixels(self.s.d['art'], a, w), (x, y)
            assert all(src.d['palette'][(w >> 12) * 16 + i] == self.s.d['palette'][(w >> 12) * 16 + i] for i in v if i), ('colour', li, x, y)
        if flip: row = tuple(row[k] ^ 0x400 for k in (1, 0, 3, 2))
        return (p & 0xf000) | self.meta(row)

    def meta(self, row):
        row = tuple(row); i = self.t.mt_index.get(row)
        if i is None: i = len(self.t.mt); self.t.mt.append(row); self.t.mt_index[row] = i
        return i

    def pic(self, src, sx, sy, x, y, flip=False, layers=(0, 1, 2)):
        for li in layers: self.g[li][y][x][0] = self.word(src, li, sx, sy, flip)

    def plant(self, src, rect, x0, y0, keep_ground=True):
        """An object drawn over the ground that is already there."""
        sx, sy, w, h = rect
        for j in range(h):
            for i in range(w):
                for li in (1, 2):
                    if not src.transparent(li, src.cell(li, sx + i, sy + j)[0] & 4095) and self.empty(li, x0 + i, y0 + j):
                        self.g[li][y0 + j][x0 + i][0] = self.word(src, li, sx + i, sy + j)

    def empty(self, li, x, y):
        return self.s.transparent(li, self.g[li][y][x][0] & 4095) if (self.g[li][y][x][0] & 4095) < len(self.s.d['mt']) else False

    def bare(self, x, y, ground=GRASS):
        self.g[0][y][x][0] = (self.g[0][y][x][0] & 0xf000) | ground
        for li in (1, 2): self.g[li][y][x][0] = self.clear

    def block(self, x, y, on=True):
        """The ground cell under a picture cell: the upper town is drawn two rows up."""
        z = y + 2 if y < 20 else y
        assert not (on and (x, z) in PEOPLE), (x, z)
        c = self.g[0][z][x]
        assert c[1] in (0, WALL), (x, z, c)
        c[1] = WALL if on else 0

    # -- new ground tiles -----------------------------------------------------
    def tile(self, pixels, row):
        k = (tuple(pixels), row)
        if k not in self.made:
            a = self.free.pop(0); self.made[k] = a; n = a - 512
            for i, v in enumerate(pixels): self.px[n % 32 * 8 + i % 8, n // 32 * 8 + i // 8] = v
        return self.made[k] | row << 12

    def colours(self, meta):
        im = [[None] * 16 for _ in range(16)]; row = self.t.mt[meta]
        for q, w in enumerate(row):
            for i, v in enumerate(mf.viewer.tile_pixels(self.s.d['art'], w & 1023, w)):
                im[q // 2 * 8 + i // 8][q % 2 * 8 + i % 8] = self.s.d['palette'][(w >> 12) * 16 + v]
        return im

    def near(self, rgb, row):
        pal = self.s.d['palette'][row * 16:row * 16 + 16]
        return min(range(1, 16), key=lambda i: sum((a - b) ** 2 for a, b in zip(pal[i], rgb)))

    def blend(self, w, h, a, b, row, mask):
        """A w x h block of cells: picture b shows through picture a where mask(x, y) > 0, softly at the rim."""
        A, B = self.colours(a), self.colours(b); out = []
        for cy in range(h):
            for cx in range(w):
                words = []
                for q in range(4):
                    px = []
                    for i in range(64):
                        x = cx * 16 + q % 2 * 8 + i % 8; y = cy * 16 + q // 2 * 8 + i // 8
                        m = mask(x, y); p, r = A[y % 16][x % 16], B[y % 16][x % 16]
                        c = r if m > 1 else tuple((u + v) // 2 for u, v in zip(p, r)) if m > 0 else p
                        px.append(self.near(c, row))
                    words.append(self.tile(px, row))
                out.append(self.meta(words))
        return out


def island(seed, w, h):
    """An uneven patch that never reaches the edge of its block."""
    r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(3)]
    cx, cy, rx, ry = w * 8, h * 8, w * 8 - 3.5, h * 8 - 3.5
    def mask(x, y):
        dx, dy = (x + .5 - cx) / rx, (y + .5 - cy) / ry; t = math.atan2(dy, dx)
        edge = .80 + .10 * math.sin(2 * t + ph[0]) + .08 * math.sin(3 * t + ph[1]) + .05 * math.sin(5 * t + ph[2])
        return (edge - math.hypot(dx, dy)) * min(rx, ry)
    return mask


def author(out):
    c = Capital(); s, d = c.s, c.d; rnd = random.Random(655)
    on = {s.cell(0, x, y)[0] & 4095 for x in range(c.W) for y in range(c.H)}
    def off_sand(m):
        return sum(abs(a - b) for r in c.colours(m) for q in r for a, b in zip(q, (240, 232, 192)))
    plain_sand = min((m for m in on if all(512 <= (w & 1023) < 1024 for w in s.d['mt'][m])), key=off_sand)

    # 1. White ramparts on every side: the roofline blocks of the town's own houses.
    for x in range(1, 51):
        c.pic(d, 10 + x % 2, 2, x, 0); c.pic(d, 10 + x % 2, 2, x, 37)
    for y in range(1, 37):
        c.pic(d, 9, 3 + y % 2, 0, y); c.pic(d, 9, 3 + y % 2, 51, y)
    for x, y in ((0, 0), (51, 0), (0, 37), (51, 37)): c.pic(d, 10, 2, x, y)

    # 2. The north: a long terrace wall with the dragon fountain in the middle.
    for x, y in ((14, 1), (15, 1), (16, 1), (20, 1), (21, 1), (22, 1)):
        for j in range(4): c.bare(x, y + j)
    for y, x in ((6, 15), (6, 21)): c.g[0][y][x][1] = 0
    for x in range(1, 51):
        if 22 <= x <= 29 or x >= 38: continue
        for j in (0, 1): c.pic(d, 15 if x < 22 else 22, 14 + j, x, 2 + j)
        c.block(x, 2); c.block(x, 3)
    for x in (6, 12, 18, 33, 37):
        for j in (0, 1): c.pic(d, 16, 14 + j, x, 2 + j)
    for sy in range(13, 16):
        for sx in range(15, 23):
            if sy == 13 and sx in (15, 22): continue
            c.pic(d, sx, sy, sx + 7, sy - 12); c.block(sx + 7, sy - 12)

    for x, y in ((9, 18), (39, 18), (42, 17)): c.pic(s, 32, 17, x, y); c.block(x, y)
    # The cliff between the two towns becomes the same dressed terrace.
    for x in range(1, 51):
        if x in (10, 11, 24, 25, 40, 41): continue
        post = x in (9, 12, 23, 26, 39, 42) or (x % 6 == 0 and x not in (24,))
        for j in (0, 1): c.pic(d, 16 if post else 15, 14 + j, x, 22 + j)
    for x, y in ((37, 13), (38, 13), (18, 32)): c.bare(x, y)                  # scraps of masonry and rock

    # The south gate: the avenue leaves town under an arch like the one above it.
    for y in (36, 37):
        for x in (24, 25):
            c.bare(x, y, ROADS[(x + y) % 2]); c.g[0][y][x][1] = 0; c.g[0][y][x][2] = c.g[0][35][x][2]
    for j in range(3):
        for x in range(23, 27):
            for li in (1, 2): c.g[li][35 + j][x][0] = s.cell(li, x, 27 + j)[0]
            if x in (23, 26):
                if j: c.pic(s, x, 27 + j, x, 35 + j); c.block(x, 35 + j)

    # 3. The royal court: the old L-shaped hall gains a golden dome beside it.
    for y in range(24, 33):
        for x in range(33, 39): c.bare(x, y); c.g[0][y][x][1] = 0
    for sy in range(16, 22):
        for sx in range(2, 8):
            if sy == 16 and sx in (2, 7): continue
            x, y = sx + 31, sy + 11
            if sx == 5 and sy >= 20: c.pic(d, 4, sy, x, y)    # no second door
            else: c.pic(d, sx, sy, x, y)
            c.block(x, y)

    # 4. Trees, where nobody has to walk.
    palm = (3, 3, 3, 4)                                       # the capital's own
    spots = [(palm, p) for p in ((1, 11), (10, 13), (20, 12), (21, 15), (29, 10), (33, 12), (39, 14), (48, 8), (1, 25), (20, 24), (48, 25),
                                 (1, 6), (11, 3), (14, 3), (17, 3), (20, 3), (32, 3), (35, 3), (44, 4), (48, 4), (29, 23), (33, 23), (36, 23))]
    for r, (x, y) in spots:
        cells = [(x + i, y + j) for j in range(r[3]) for i in range(r[2])]
        assert all(0 < a < 51 and 0 < b < 37 for a, b in cells)
        c.plant(s, r, x, y); c.block(x + 1, y + r[3] - 1)
    # A second stall on the west square, clear of the swaying tree (it redraws its own cells), and barrels beside the houses.
    for (sx, sy, w, h), (x, y) in (((15, 9, 2, 3), (5, 7)),):
        for j in range(h):
            for i in range(w):
                c.pic(d, sx + i, sy + j, x + i, y + j); c.block(x + i, y + j)

    # 5. Worn ground: sand showing through the lawns, earth showing through the paving.
    designs = [(w, h, c.blend(w, h, GRASS, plain_sand, 1, island(n, w, h))) for n, (w, h) in enumerate([(2, 2), (3, 2), (2, 1), (2, 2), (3, 2), (1, 1)])]
    worn = [c.blend(1, 1, ROAD, plain_sand, 3, island(40 + n, 1, 1)) for n in range(2)]
    def lawn(x, y): return 0 < x < 51 and 0 < y < 37 and c.g[0][y][x][0] & 4095 in GRASSES and all(c.empty(li, x, y) for li in (1, 2))
    taken = set(); order = [(x, y) for y in range(1, 37) for x in range(1, 51)]; rnd.shuffle(order); patches = 0
    for x, y in order:
        w, h, m = designs[rnd.randrange(len(designs))]
        cells = [(x + i, y + j) for j in range(h) for i in range(w)]
        ring = {(a + i, b + j) for a, b in cells for i in (-1, 0, 1) for j in (-1, 0, 1)}
        if not all(lawn(*q) for q in cells) or ring & taken or rnd.random() < .35: continue
        for q, k in zip(cells, m): c.g[0][q[1]][q[0]][0] = (c.g[0][q[1]][q[0]][0] & 0xf000) | k
        taken |= set(cells); patches += 1
    roads = 0
    for x, y in order:
        if c.g[0][y][x][0] & 4095 in ROADS and all(c.empty(li, x, y) for li in (1, 2)) and not any((x + i, y + j) in taken for i in (-1, 0, 1) for j in (-1, 0, 1)) and rnd.random() < .10:
            c.g[0][y][x][0] = (c.g[0][y][x][0] & 0xf000) | worn[rnd.randrange(2)][0]; taken.add((x, y)); roads += 1

    out.mkdir(parents=True, exist_ok=True)
    raw = (P / 'map.txt').read_text().splitlines(); rows = [r.split() for r in raw[1:]]
    for li in range(3):
        ox, oy = s.offs[li]
        for y in range(c.H):
            for x in range(c.W): rows[oy + y][ox + x] = mf.hexcell(tuple(c.g[li][y][x]))
    (out / 'map.txt').write_text(raw[0] + '\n' + '\n'.join(' '.join(r) for r in rows) + '\n')
    (out / 'metatiles.tsv').write_text(mf.table_text((P / 'metatiles.tsv').read_text().splitlines()[0], c.t.mt, True))
    c.sheet.save(out / 'tiles_a.png', bits=4)
    print(json.dumps(dict(new_tiles=len(c.made), free_tiles=len(c.free), metatiles=len(c.t.mt), lawn_patches=patches, worn_stones=roads, shapes_added=len(c.t.shapes) - len(s.d['shapes']))))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--out', type=Path, required=True); author(p.parse_args().out)
