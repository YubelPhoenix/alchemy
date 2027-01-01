#!/usr/bin/env python3
"""Northern Waystation exterior: the refuge on a snowy shelf above the yard (layout approved by the author, December 15).

    waystation_shelf.py --out DIR     preview.png, ground.png and plan.json (STATIC)
    waystation_shelf.py --install     also writes the map folder and the scene's entrance and actor rows
    waystation_shelf.py --finish-current     polish the installed emergency-repair map (do not regenerate its terrain)

The land is Imil's (map_051): its mountains, the two cliff runs with their steps, the lodge, the hillside door and the cabin keep their
own cells, and the cliff keeps Imil's own collision. Imil's river is left out: the two runs meet at the same height, and a straight
face from Imil's mound joins them. The great pine comes from the earlier Waystation. Trodden snow is laid with Imil's path cells,
picked by how much of each quarter is trodden.

Drawn rows are what the screen shows. The shelf stands at height 4 (32 px), so its ground lies two rows below its picture.
"""
import argparse, json, re, sys
from collections import Counter, deque
from pathlib import Path
from types import SimpleNamespace
import random
import mapfab, viewer
from composite import Composite
from PIL import Image, ImageDraw

ROOT = mapfab.ROOT
W, H = 31, 30
IMIL = 'map_051'
FLAT, SHELF, WALL = (0, 0, 0, 0), (0, 4, 0, 0), 255
FOLDER = ROOT / 'games/tbs/src/map/map_editor_northroadwaystation'
TABLES = ROOT / 'games/tbs/src/scene/northroad_scene_tables.inc'
N = 8                                                   # straight cliff columns where Imil has its river
R = 12 + N - 16                                         # Imil's right half moves by this
TROD = {(232, 240, 248), (224, 232, 248)}; FRESH = {(216, 224, 240)}


class Source:
    def __init__(s, ref): q = mapfab.Source.get(ref); s.ref = ref; s.dir = 'tbs/' + ref; s.d = q.d; s.cell = q.cell

    def row(s, li, x, y): return tuple(s.d['mt'][s.cell(li, x, y)[0] & 4095])

    def pixels(s, li, x, y):
        """16 x 16 colours, None where the layer shows nothing."""
        d = s.d; out = [[None] * 16 for _ in range(16)]
        for k, e in enumerate(s.row(li, x, y)):
            px = viewer.tile_pixels(d['art'], d['header'][7 + li] * 512 + (e & 1023), e)
            for i, v in enumerate(px):
                if v: out[k // 2 * 8 + i // 8][k % 2 * 8 + i % 8] = tuple(d['palette'][(e >> 12) * 16 + v])
        return out


class Yard:
    def __init__(self):
        self.im = Source(IMIL)
        self.comp = Composite(); z = (0, 0, 0, 0); self.cells = [[[z] * W for _ in range(H)] for _ in range(3)]
        self.g = {(x, y): (0, FLAT) for x in range(W) for y in range(H)}; self.rng = random.Random(12); self.cliff = set(); self.people = []
        self.snow(); self.mountains(); self.ledge(); self.paths(); self.things(); self.woods(); self.rim(); self.exits(); self.comp.finalize()

    # --- laying
    def put(self, src, li, sx, sy, x, y, to=None):
        if 0 <= x < W and 0 <= y < H:
            w = tuple(self.comp.translate(src, li, src.row(li, sx, sy)))
            if li == 0: self.cells[0][y][x] = w
            else:
                at = self.cells[to or li][y][x]; self.cells[to or li][y][x] = tuple(a or b for a, b in zip(w, at))

    def lay(self, rect, X, Y, keep=None, src=None, layers=(1, 2)):
        x0, y0, w, h = rect; src = src or self.im
        for j in range(h):
            for i in range(w):
                for li in layers:
                    if keep is None or keep(x0 + i, y0 + j, li): self.put(src, li, x0 + i, y0 + j, X + i, Y + j)

    def floor(self, rect, X, Y, src=None): self.lay(rect, X, Y, src=src, layers=(0,))

    def block(self, cells, shape=None):
        for c in cells:
            if c in self.g: self.g[c] = (WALL, shape or self.g[c][1])

    def imil(self, x, y): c = self.im.cell(0, x, y); return c[1], tuple(self.im.d['shapes'][c[2]])

    # --- the land
    def snow(self):
        for y in range(H):
            for x in range(W): self.put(self.im, 0, 18 + x % 2, 22 + y % 2, x, y)

    def mountains(self):
        warm = lambda p: p[0] > p[2] + 12 or p[1] > p[0] + 24
        clean = lambda x, y, li: not any(p and warm(p) for r in self.im.pixels(li, x, y) for p in r)      # slopes only: no chest, door, house or fence
        self.lay((17, 0, 15 - R, 13), 17 + R, 0, clean); self.lay((0, 0, 4, 27), 0, 0, lambda x, y, li: clean(x, y, li) and (x < 2 or y < 8)); self.lay((4, 0, 5, 4), 4, 0, clean)
        rock = lambda x, y: sum(bool(v) for li in (1, 2) for v in self.cells[li][y][x]) > 2
        self.rock = {(x, y) for x in range(W) for y in range(H) if rock(x, y)}

    def ledge(self):
        brown = lambda x, y: any(p and p[0] > p[2] + 30 for r in self.im.pixels(0, x, y) for p in r)
        near = lambda x, y: any(brown(x + i, y + j) for i in (0,) for j in (-1, 0, 1))
        def run(x0, x1, y0, y1, dx, dy):
            for x in range(x0, x1):
                for y in range(y0, y1):
                    if brown(x, y) and not (x == 16 and y > 12) and not (x == 11 and y > 13): 
                        if x == 16 and y < 11: continue                          # the river's bank
                        self.put(self.im, 0, x, y, x + dx, y + dy); self.cliff.add((x + dx, y + dy))
                        if x == 11 and y == 13:
                            a = self.comp.translate(self.im, 0, self.im.row(0, 18, 22)); c = self.cells[0][y + dy][x + dx]; self.cells[0][y + dy][x + dx] = (c[0], a[1], c[2], a[3])
        run(8, 12, 10, 16, 0, 0); run(7, 8, 14, 16, 0, 0); run(16, 32 - R, 8, 17, R, 0)
        for x in range(12, 12 + N):
            s = 17 + (x - 12) % 4
            for j in range(3): self.put(self.im, 0, s, 19 + j, x, 10 + j); self.cliff.add((x, 10 + j))
        # Collision. The shelf: every drawn row above the lip, two rows further down on the ground.
        for x in range(W):
            lip = 11 if 12 <= x < 12 + N + 1 else next((y for y in range(8, 17) if (x, y) in self.cliff), 8)
            for y in range(0, lip + 2): self.g[(x, y)] = (0, SHELF)
            for y in range(lip + 2, lip + 3): self.g[(x, y)] = (WALL, SHELF)
        for dx, xs, ys in ((0, range(8, 12), range(11, 17)), (R, range(16, 32 - R), range(10, 17))):
            for x in xs:
                for y in ys: self.g[(x + dx, y)] = self.imil(x, y)
        for x in range(12, 12 + N): self.g[(x, 11)] = self.g[(x, 12)] = (0, SHELF); self.g[(x, 13)] = (0, FLAT)
        for x in range(8, 24):                                  # Imil's river and mound are not here: open yard below the face
            for y in range(13 if x > 11 else 14 if x == 11 else 17, H):
                if not (x >= 20 and y < 13): self.g[(x, y)] = (0, FLAT)
        for x in range(W):
            for y in range(H):
                if 24 <= x <= 26 and y >= 14: self.g[(x, y)] = (0, FLAT)
                if 20 <= self.g[(x, y)][0] < WALL: self.g[(x, y)] = (0, self.g[(x, y)][1])      # Imil's own doors and chests
        for x in range(0, 8):
            for y in range(H): self.g[(x, y)] = (0, SHELF) if y < 15 else (WALL, FLAT) if y < 18 else (0, FLAT)
        # Beyond the eastern steps the shelf is closed by the slope.
        for x in range(21 + R, W):
            for y in range(H):
                if self.g[(x, y)][1] != FLAT and y < 17: self.g[(x, y)] = (WALL, self.g[(x, y)][1])

    # --- trodden snow
    def paths(self):
        trod = set()
        def way(pts, r):
            for (a, b), (c, d) in zip(pts, pts[1:]):
                n = int(max(abs(c - a), abs(d - b)) * 8) + 1
                for k in range(n + 1):
                    u, v = a + (c - a) * k / n, b + (d - b) * k / n
                    for y in range(H * 2):
                        for x in range(W * 2):
                            if ((x + .5) / 2 - u) ** 2 + ((y + .5) / 2 - v) ** 2 <= r * r: trod.add((x, y))
        way([(17, 30), (16.8, 26), (16, 22), (15, 19)], 1.35); way([(15, 19), (12.6, 18.3), (10.7, 17)], 1.05); way([(15, 19), (18.5, 17.4), (21.5, 15.6), (24.2, 12.8)], 1.05)
        way([(24.2, 12.8), (27.4, 12.8)], .95); way([(16.4, 23), (21, 25.6), (25, 25.6)], 1.0); way([(8.7, 13), (9.2, 11), (12.6, 10.2), (16.2, 10.2)], .95); way([(16.2, 10.2), (19.6, 9.6), (21.6, 9.6)], .95); way([(14.2, 18.6), (17.2, 18.8)], 1.6)
        # By example, 8 px at a time: each tile takes the Imil tile whose surroundings are trodden the same way.
        n = 32; bit = {}; word = {}; bad = set()
        for sy in range(n):
            for sx in range(n):
                px = self.im.pixels(0, sx, sy); row = self.comp.translate(self.im, 0, self.im.row(0, sx, sy))
                for k in range(4):
                    c = Counter(px[k // 2 * 8 + b][k % 2 * 8 + a] for b in range(8) for a in range(8)); q = (2 * sx + k % 2, 2 * sy + k // 2)
                    if any(p is None or p[0] < 130 or p[0] > p[2] + 4 or p[2] - p[0] > 40 for p in c): bad.add(q)
                    bit[q] = sum(c[p] for p in TROD) > sum(c[p] for p in FRESH); word[q] = row[k]
        ring = [(a, b) for b in (-2, -1, 0, 1, 2) for a in (-2, -1, 0, 1, 2)]; cost = {(a, b): 9 if (a, b) == (0, 0) else 3 if abs(a) + abs(b) == 1 else 1.6 if max(abs(a), abs(b)) == 1 else .35 for a, b in ring}
        donors = {}
        for q in word:
            if q in bad: continue
            key = tuple(bit.get((q[0] + a, q[1] + b), False) for a, b in ring); donors.setdefault(key, []).append(q)
        # Fill pinholes and shave spurs, so edges are runs and not teeth.
        for _ in range(2):
            near = lambda q: sum((q[0] + a, q[1] + b) in trod for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            trod = {q for q in trod if near(q) > 1} | {(x, y) for x in range(2 * W) for y in range(2 * H) if (x, y) not in trod and near((x, y)) > 2}
        self.trod = {(x // 2, y // 2) for x, y in trod}; keys = list(donors); memo = {}
        for x, y in {(x + a, y + b) for x, y in trod for a, b in ring if max(abs(a), abs(b)) < 2}:
            if not (0 <= x < 2 * W and 0 <= y < 2 * H) or (x // 2, y // 2) in self.cliff: continue
            want = tuple((x + a, y + b) in trod or (y + b >= 2 * H and (x + a, y) in trod) for a, b in ring)
            if want not in memo:
                sc = [sum(cost[r] for r, p, q in zip(ring, want, k) if p != q) for k in keys]; m = min(sc); memo[want] = [q for k, v in zip(keys, sc) if v <= m + .01 for q in donors[k]]
            c = memo[want]; q = c[self.rng.randrange(len(c))]; row = list(self.cells[0][y // 2][x // 2]); row[y % 2 * 2 + x % 2] = word[q]; self.cells[0][y // 2][x // 2] = tuple(row)

    # --- buildings and stores
    def things(self):
        L = 9; self.floor((6, 8, 2, 2), 6 + L, 7); self.lay((4, 4, 6, 6), 4 + L, 3, lambda x, y, li: x < 9 or y >= 8)
        for y in range(3, 9):                                   # and the sliver of mountain west of it
            for li in (1, 2):
                a = self.cells[li][y][4 + L]; self.cells[li][y][4 + L] = (0, a[1], 0, a[3])
        for y in range(5, 11):
            for x in range(5 + L, 9 + L): self.g[(x, y)] = (WALL, SHELF)
        self.g[(9 + L, 9)] = self.g[(9 + L, 10)] = (WALL, SHELF)
        self.door = {2: (7 + L, 11, SHELF)}
        # the storehouse, in the hillside
        self.floor((23, 10, 1, 2), 23 + R, 10); self.floor((22, 11, 1, 1), 22 + R, 11) if False else None
        self.lay((23, 10, 1, 2), 23 + R, 10); self.door[3] = (23 + R, 12, FLAT)
        # the family's home
        dx, dy = 5, -1; self.floor((18, 24, 2, 2), 18 + dx, 24 + dy); self.lay((17, 19, 4, 7), 17 + dx, 19 + dy, lambda x, y, li: not (x == 20 and y < 20) or True)
        for y in range(21 + dy, 26 + dy):
            for x in range(17 + dx, 21 + dx): self.g[(x, y)] = (WALL, FLAT)
        self.door[4] = (19 + dx, 26 + dy, FLAT)
        for rect, X, Y, sh in (((10, 5, 2, 1), 19, 7, SHELF), ((10, 5, 2, 1), 19, 6, SHELF), ((10, 5, 2, 1), 19, 21, FLAT), ((31, 19, 1, 3), 28, 13, FLAT), ((21, 23, 1, 3), 26, 22, FLAT), ((16, 4, 1, 1), 25, 12, FLAT), ((16, 6, 4, 1), 20, 28, FLAT),
                                  ((16, 6, 4, 1), 9, 28, FLAT)):
            self.lay(rect, X, Y); up = 2 if sh == SHELF else 0
            self.block([(X + i, Y + j + up) for i in range(rect[2]) for j in range(rect[3])], sh)
        self.pine(8, 18)

    def pine(self, X, Y):
        """The earlier Waystation's great pine with its shadow (6 x 6), kept beside this file because the map it came from is replaced."""
        d = json.loads(PINE.read_text()); tiles = [[0] * 64] + [[int(c, 16) for c in t] for t in d['tiles']]; sheet = [0] * 32768
        for n, t in enumerate(tiles):
            for i, v in enumerate(t): sheet[(n // 32 * 8 + i // 8) * 256 + n % 32 * 8 + i % 8] = v
        pal = [(0, 0, 0)] * 256
        for p, row in d['palette'].items(): pal[int(p) * 16:int(p) * 16 + 16] = [tuple(c) for c in row]
        src = SimpleNamespace(ref='pine', dir='waystation/pine', d=dict(header=[0] * 7 + [1, 1, 1], art=[(256, sheet)], palette=pal))
        for li, x, y, row in d['cells']:
            w = tuple(self.comp.translate(src, li, tuple(row)))
            if li == 0:
                if y > 1 and (x, y) not in ((0, 4), (0, 3), (0, 5), (5, 5)): self.cells[0][Y + y][X + x] = w        # its shadow only, not the ground it stood on
            else: self.cells[li][Y + y][X + x] = tuple(a or b for a, b in zip(w, self.cells[li][Y + y][X + x]))
        self.block([(X + 2, Y + 4), (X + 1, Y + 4)]); self.block([(X + 1, Y + 3), (X + 2, Y + 3)])

    def woods(self):
        leaf = lambda x, y, li: sum(bool(p) and p[2] > p[0] + 40 and p[0] < 70 for r in self.im.pixels(li, x, y) for p in r) > 10
        green = lambda x, y, li: leaf(x, y, li) or (y > now[0] and leaf(x, y - 1, li) and any(p and p[0] > p[2] + 20 for r in self.im.pixels(li, x, y)[:8] for p in r))
        now = [0]
        def grove(k, X, Y, shelf=False):
            x0, y0, w, h = ((1, 27, 4, 5), (1, 22, 5, 6), (20, 26, 9, 6), (5, 27, 6, 5))[k]; X -= (0, 1, 0, 1)[k]; Y -= (0, 0, 2, 1)[k]
            now[0] = y0; self.lay((x0, y0, w, h), X, Y, green); up = 2 if shelf else 0
            for j in range(1, h):
                for i in range(w):
                    if any(green(x0 + i, y0 + j, li) for li in (1, 2)): self.block([(X + i, Y + j + up)], SHELF if shelf else FLAT)
        grove(1, 4, 3, True); grove(0, 9, 2, True); grove(1, 3, 7, True); grove(2, 19, 0, True); grove(1, 21, 3, True)
        grove(1, 3, 15); grove(0, 1, 20); grove(1, 4, 21); grove(3, 3, 26); grove(2, 23, 26); grove(0, 27, 18)

    def rim(self):
        for x, y in self.rock:
            up = 2 if y < 12 else 0
            if (x, y + up) in self.g and self.g[(x, y + up)][0] == 0: self.g[(x, y + up)] = (WALL, self.g[(x, y + up)][1])
        for y in range(H):
            for x in range(W):
                if x < 3 or x > W - 2 or y < 4 or (y > H - 2 and not 15 <= x <= 18): self.g[(x, y)] = (WALL, self.g[(x, y)][1])

    def exits(self):
        for x in range(15, 19): self.g[(x, H - 1)] = (1, FLAT)
        for n, (x, y, sh) in self.door.items(): self.g[(x, y)] = (n, sh)


PINE = Path(__file__).resolve().parent / 'specs/waystation_pine.json'


def render(v):
    comp = v.comp; pal = [c for row in comp._filled() for c in row]; im = Image.new('RGBA', (W * 16, H * 16), (0, 0, 0, 255)); memo = {}
    def tile(e):
        if e not in memo:
            t = comp.tiles[e & 1023]; o = Image.new('RGBA', (8, 8)); memo[e] = o
            o.putdata([(*pal[(e >> 12) * 16 + c], 255) if c else (0, 0, 0, 0) for j in range(8) for i in range(8) for c in (t[(7 - j if e & 2048 else j) * 8 + (7 - i if e & 1024 else i)],)])
        return memo[e]
    for li in range(3):
        o = Image.new('RGBA', im.size)
        for y in range(H):
            for x in range(W):
                for k, e in enumerate(v.cells[li][y][x]):
                    if e: o.paste(tile(comp.final_word(e)), (x * 16 + k % 2 * 8, y * 16 + k // 2 * 8))
        im.alpha_composite(o)
    return im.convert('RGB')


# id -> (cell, facing); people and lights, each where they would be
ENTER = {1: ((17, 28), 'NORTH'), 2: ((16, 12), 'SOUTH'), 3: ((27, 13), 'SOUTH'), 4: ((24, 26), 'SOUTH')}
ACTORS = [('OLD_WOMAN', (18, 12), 'SOUTH', 'Caretaker'), ('STOUT_MAN', (25, 14), 'EAST', 'SupplyKeeper'), ('YOUNG_MAN_IN_BLUE_JACKET', (21, 19), 'WEST', 'Traveler'),
          ('OLD_MAN_IN_BLUE_CAP', (13, 27), 'EAST', 'Watcher'), ('WOMAN_IN_GREEN_APRON', (21, 25), 'EAST', 'Resident'),
          ('FIRE', (19, 19), 'SOUTH', 'HearthFire'), ('TORCH', (14, 12), 'SOUTH', 'RefugeTorch'), ('TORCH', (26, 13), 'SOUTH', 'StorehouseTorch'), ('TORCH', (22, 25), 'SOUTH', 'HomeTorch')]


def scene_rows(v):
    at = lambda c: (c[0] * 16 + 8, v.g[c][1][1] * 8, c[1] * 16 + 8)
    ent = ['{ %d, CONDITION_ALWAYS, %d, %d, %d, FACING_%s, 0, -1, -1, -1, -1, 0 },' % (n, *at(c), f) for n, (c, f) in ENTER.items()]
    act = ['    { SPRITE_%s, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(%d), PIXELS(0), PIXELS(%d), FACING_%s, TALK_FACING_%s, 0 }, /* %s */' %
           (s, at(c)[0], at(c)[2], f, 'KEEP' if s in ('FIRE', 'TORCH') else 'PARTY', name) for s, c, f, name in ACTORS]
    return ent, act


def grid(v):
    table = [(0, 0, 0, 0)]; ix = {table[0]: 0}; shapes = [FLAT, SHELF]; layers = []
    for li in range(3):
        out = []
        for y in range(H):
            for x in range(W):
                w = tuple(v.comp.final_word(e) if e else 0 for e in v.cells[li][y][x])
                if w not in ix: ix[w] = len(table); table.append(w)
                b, s = v.g[(x, y)] if li == 0 else (0, FLAT)
                if s not in shapes: shapes.append(s)
                out.append((ix[w] | (0x8000 if li == 0 else 0), b, shapes.index(s) if li == 0 else 0))
        layers.append(out)
    return layers, table, shapes


def install(v, folder=FOLDER, tables=TABLES):
    folder.mkdir(parents=True, exist_ok=True); v.comp.write(folder); layers, table, shapes = grid(v)
    (folder / 'map.txt').write_text(mapfab.grid_text(SimpleNamespace(W=W, H=H, layers=layers), (0, 255, 0)))
    (folder / 'metatiles.tsv').write_text(mapfab.table_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16', table, True))
    (folder / 'shapes.tsv').write_text(mapfab.table_text('shape:u8\theight0:u8\theight1:u8\theight2:u8', shapes, False))
    s = (folder / 'map.s').read_text(); w, h = 2 * W, 2 * H
    s = re.sub(r'map_header .*', f'map_header 0, 0, {w}, {h}, 3, 2, 1, 1, 1, 1, 0, 0', s, count=1); n = iter([(0, 0), (w, 0), (0, h)])
    (folder / 'map.s').write_text(re.sub(r'map_layer \d+, \d+,', lambda _: 'map_layer %d, %d,' % next(n), s))
    ent, act = scene_rows(v); t = tables.read_text()
    t = re.sub(r'(sNorthroadWaystationEntrances\[\] = \{\n).*?(\{ SCENE_TABLE_END)', lambda m: m[1] + '\n'.join(ent) + '\n' + m[2], t, count=1, flags=re.S)
    t = re.sub(r'(sNorthroadWaystationActors\[\] = \{\n).*?(    \{ SCENE_TABLE_END)', lambda m: m[1] + '\n'.join(act) + '\n' + m[2], t, count=1, flags=re.S); tables.write_text(t)


def finish_current(folder=FOLDER):
    """Polish the installed December 31 map, not the old shelf generator.

    The latest collision repair has altered this map since Yard.install().
    This pass is pinned to that exact source so it cannot undo the new
    terrain boundaries or silently write across a future manual map edit.
    """
    import hashlib
    import io

    p, t, pal_path = (folder / f for f in ('map.txt', 'metatiles.tsv', 'palette.png'))
    sha = lambda b: hashlib.sha256(b).hexdigest()
    incoming = (
        '391211ba3506d2e1dda2a9420e6ad200c2baa5f6e4f74f509964d2058084a26c',
        'be51b17723df071b4c21725f5aa1bfae879ff4df36a0c9e6cd1372d0de268633',
        '8a84c33f31f477691f483ac0c57281744e083956bcf95b23c3e9c9ef047ff563',
    )
    finished = (
        'c8f496395bfc8b0e1ef5e5f6b652ca58558f64eeeb37d9856ce768cf3d7f67d8',
        '0130b7496587bbe89dfbb2f6c8a4a9563a6d45e8fdaa47b33ef4ae4886336668',
        'd5e6e53390e13174029263ba13b794ac570d4a008e0d9cf88dc56244b6b0aaaf',
    )
    source = tuple(q.read_bytes() for q in (p, t, pal_path))
    digest = tuple(sha(q) for q in source)
    if digest == finished:
        print('Waystation visual finish already installed.')
        return
    if digest != incoming:
        raise ValueError('Waystation source changed; review the footprint and re-pin before finishing.')

    lines = source[0].decode().splitlines()
    cells = [r.split() for r in lines[1:]]
    head, *raw = source[1].decode().splitlines()
    mt = [tuple(int(v, 0) for v in l.split()) for l in raw if l.strip()]
    ix = {v: i for i, v in enumerate(mt)}

    def index(q):
        if q not in ix:
            ix[q] = len(mt)
            mt.append(q)
        return ix[q]

    def mirror(m):
        q = mt[m]
        return index(tuple(q[i] ^ 0x400 if q[i] else 0 for i in (1, 0, 3, 2)))

    def get(x, z):
        return [int(v, 16) for v in cells[z][x].split(':')]

    def put(x, z, a):
        cells[z][x] = ':'.join(f'{n:x}' for n in a)

    def mirror_picture(x, z, dx=0, dz=0):
        p0, _, _ = get(32 - x + dx, z + dz)
        p1, b, h = get(x + dx, z + dz)
        put(x + dx, z + dz, [p1 & 0xf000 | mirror(p0 & 4095), b, h])

    # Reflect the left wing around the unchanged doorway at x=16.
    # This adds two columns, a second roof dormer and two lit windows.
    for z in range(4, 9):
        for x in range(17, 21):
            mirror_picture(x, z, W, 0)
            mirror_picture(x, z, 0, H)
    for z in (7, 8):
        for x in range(17, 21):
            mirror_picture(x, z)

    # Give the new right wall its actual solid footprint. Keep the
    # neighbouring tree boundary and the existing slope at (20,10).
    for z in range(6, 11):
        for x in range(17, 21):
            a, b = get(x, z), get(32 - x, z)
            if a[2] != 1 or b[2] != 1 or (x, z) == (20, 7):
                continue
            assert a[1] in (0, 255) and b[1] in (0, 255)
            a[1] = b[1]
            put(x, z, a)

    def paint_base(x, z, m):
        old, b, h = get(x, z)
        put(x, z, [old & 0xf000 | m, b, h])

    def clear_fence(x, z):
        old, b, h = get(x + W, z)
        put(x + W, z, [old & 0xf000, b, h])

    # Replace the two floating fence fragments with stepped snowy ledges
    # made from the existing cliff lip/face. No west-side behavior changes.
    top = mt[get(13, 11)[0] & 4095]
    bottom = mt[get(13, 12)[0] & 4095]
    low = index(top[:2] + bottom[2:])
    lip = get(13, 10)[0] & 4095
    for x in (2, 3):
        clear_fence(x, 12)
        paint_base(x, 12, low)
        paint_base(x, 11, lip)
    paint_base(4, 11, lip)
    paint_base(4, 12, get(10, 13)[0] & 4095)
    for x in (5, 6, 7):
        clear_fence(x, 13)
        paint_base(x, 12, lip)
        paint_base(x, 13, low if x < 7 else get(13, 11)[0] & 4095)
    q = mt[get(8, 13)[0] & 4095]
    paint_base(8, 13, index((top[0], q[1], top[2], q[3])))

    # Local warm timber/chimney palette. The hillside storehouse also
    # uses bank 7, so leave it unchanged and reserve unused bank 10.
    palette = Image.open(io.BytesIO(source[2]))
    pal = palette.getpalette()
    assert not any(pal[10 * 48:11 * 48])
    assert not any(v >> 12 == 10 for m in mt for v in m)
    warm = pal[7 * 48:8 * 48]
    for i, rgb in {2: (56, 24, 16), 3: (88, 40, 24), 4: (136, 72, 40),
                   5: (32, 16, 8), 6: (176, 104, 56), 7: (216, 160, 96)}.items():
        warm[i * 3:i * 3 + 3] = rgb
    pal[10 * 48:11 * 48] = warm
    palette.putpalette(pal)
    for z in range(3, 9):
        for x in range(12, 21):
            for dx, dz in ((W, 0), (0, H)):
                m, b, h = get(x + dx, z + dz)
                q = tuple(v & 0xfff | 0xa000 if v >> 12 == 7 else v for v in mt[m & 4095])
                put(x + dx, z + dz, [m & 0xf000 | index(q), b, h])

    png = io.BytesIO()
    palette.save(png, format='PNG')
    data = (
        ('\n'.join([lines[0], *(' '.join(r) for r in cells)]) + '\n').encode(),
        (head + '\n' + ''.join('\t'.join(f'0x{e:x}' for e in m) + '\n' for m in mt)).encode(),
        png.getvalue(),
    )
    if tuple(sha(v) for v in data) != finished:
        raise ValueError('Waystation visual finish differs from the reviewed source output.')
    for path, contents in zip((p, t, pal_path), data):
        path.write_bytes(contents)
    print('Waystation visual finish installed.')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', type=Path); ap.add_argument('--install', action='store_true')
    ap.add_argument('--finish-current', action='store_true')
    a = ap.parse_args(argv)
    if a.finish_current:
        if a.install or a.out:
            ap.error('--finish-current cannot be combined with --install or --out')
        finish_current()
        return
    v = Yard(); print(v.comp.report())
    if a.install: install(v)
    if a.out:
        a.out.mkdir(parents=True, exist_ok=True); im = render(v); im.save(a.out / 'preview.png'); d = ImageDraw.Draw(im, 'RGBA')
        for (x, y), (b, s) in v.g.items():
            up = s[1] // 2 if s[0] == 0 else 0; c = (255, 0, 0, 70) if b == WALL else (255, 230, 0, 150) if b else (0, 160, 255, 70) if s == SHELF else (0, 255, 0, 60) if s == FLAT else (255, 0, 255, 120)
            d.rectangle((x * 16, (y - up) * 16, x * 16 + 15, (y - up) * 16 + 15), fill=c)
        im.save(a.out / 'ground.png')


if __name__ == '__main__':
    main()
