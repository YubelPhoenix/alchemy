#!/usr/bin/env python3
"""Townforge's land-first villages: ledges bend through the settlement, and everything else answers to them.

    settlement.py SPEC.json --out DIR [--seed N]     preview.png, people.png, plan.json, ambient.json (STATIC; games/ is never written)

Order of work, as the original's villages read: 1 the land (levels with bending edges, offset stairs); 2 a green with a
well and one great tree; 3 houses in clusters, tucked under a ledge or round the green, never in a row; 4 doors in the
hillside; 5 worn earth where feet go, door to green to stair to gate; 6 a yard for every house; 7 groves and rocks on the
edges; 8 people, each placed by what they do. `profile` sets how much of each a farming, mountain, port, capital, refuge
or abandoned place has.

"stream": true runs water through it, from under the trees at the top, down every ledge as a fall, and out by the lowest edge.
A bridge stands by the green, and another wherever somebody would be cut off; beyond each there is a door, a stair or a field.

Screen cells are what the render shows. Ground at height h (8-pixel units) is drawn h/2 rows up: ground row = y + h/2.
Kit "vault" is Vault's own art (map_017), cut from its object layers only, so no piece brings a neighbour's scraps.
"""
import argparse, heapq, json, math, random, sys
from collections import Counter, deque
from pathlib import Path
from types import SimpleNamespace
from PIL import Image, ImageDraw
import mapfab, viewer, terrain
sys.path.insert(0, str(mapfab.ROOT / 'tools/qa/collision'))
from composite import PLACEHOLDER, LimitError
from tla_moonlight import Composite

PROFILES = {        # houses per 1000 cells, share with a full yard, grove and rock density, worn earth, people per house
    'farming':   dict(plots=3, houses=5.5, yard=.95, grove=1.0, rock=.6, worn=.75, people=1.3, levels=3, hill_doors=1),
    'mountain':  dict(houses=5.0, yard=.7, grove=.6, rock=1.6, worn=.5, people=1.0, levels=4, hill_doors=3),
    'port':      dict(plots=0, wood=.7, houses=6.5, yard=1.0, grove=.5, rock=.6, worn=1.0, people=1.5, levels=2, hill_doors=1),
    'capital':   dict(plots=0, wood=.4, houses=8.0, yard=.8, grove=.6, rock=.3, worn=1.3, people=1.8, levels=3, hill_doors=2),
    'refuge':    dict(houses=4.0, yard=.5, grove=.8, rock=1.4, worn=.6, people=1.6, levels=3, hill_doors=3),
    'abandoned': dict(plots=1, wood=1.35, houses=4.0, yard=.45, grove=1.5, rock=1.5, worn=.3, people=0, levels=3, hill_doors=2)}
STEP = 4                                  # one ledge: 4 height units, 32 pixels, two rows of face

# Vault, map_017. objects: name -> (x, y, w, h, rows from the bottom that block). Only layers 1 and 2 are read.
VAULT = dict(
    source='map_017',
    buildings={'great_house': (5, 1, 7, 7, 2, 'house'), 'inn': (7, 12, 8, 7, 1, 'inn'), 'tall_house': (17, 13, 4, 7, 2, 'house'), 'cottage': (22, 15, 6, 6, 3, 'house')},
    step={'great_house': (7, 8), 'inn': (13, 19), 'tall_house': (19, 20), 'cottage': (25, 21)},     # (door column is x of the stone)
    small_trees=[(0, 3, 3, 4), (3, 12, 3, 4), (7, 19, 3, 4), (2, 20, 3, 4), (22, 9, 3, 4), (28, 21, 3, 4)],
    great_trees=[(11, 0, 5, 5), (19, 2, 5, 5), (15, 27, 5, 5)],
    beside=[(4, 5, 1, 1), (4, 6, 1, 1), (4, 7, 1, 1), (10, 18, 1, 1), (21, 16, 1, 2), (19, 7, 1, 1)],
    bushes=[(12, 10, 1, 1), (15, 10, 1, 1), (18, 26, 1, 1)],
    rocks=[(8, 0, 2, 2), (22, 7, 2, 2)],              # ground layer, drawn whole
    flowers=[(5, 25), (6, 26), (3, 2), (2, 1), (3, 5)],
    well=(7, 24, 2, 2), stones=(11, 22, 5, 3), tower=(16, 1, 3, 8),
    skip={(11, 0), (11, 1), (11, 2), (11, 3), (22, 15), (23, 15), (24, 15)},          # cells of a neighbour inside a piece's rectangle
    flat=[6, 7, 8, 9, 10], flat_rows=(30, 31), down_right=(19, 10), down_left=(15, 26),
    hill_doors=[((17, 10, 2, 2), 'shop'), ((22, 13, 2, 2), 'herbalist'), ((4, 9, 1, 2), 'cellar')],
    stairs=('map_031', 13, 2, 2, 3), side=(23, 24))


# Bilibin, map_031: golden thatch on blue-green turf. Its objects already sit on the right layers.
BILIBIN = dict(
    source='map_031',
    buildings={'tall_house': (8, 6, 4, 7, 2, 'house'), 'gable_house': (4, 14, 4, 7, 2, 'house'), 'shop': (15, 5, 6, 6, 3, 'shop'), 'cottage': (9, 14, 6, 6, 3, 'house'), 'inn': (17, 15, 8, 7, 6, 'inn')},
    step={}, once={'shop', 'inn'},
    small_trees=[(2, 7, 3, 4), (4, 7, 3, 4), (3, 23, 3, 4)], wood=[(2, 7, 3, 4), (2, 7, 3, 4), (2, 7, 3, 4), (4, 7, 3, 4), (4, 7, 3, 4), (3, 23, 3, 4)],
    great_trees=[(23, 1, 5, 5)],
    beside=[(7, 12, 1, 1), (12, 11, 1, 1), (26, 9, 1, 1), (26, 10, 1, 1), (21, 8, 1, 1), (22, 8, 1, 1), (2, 16, 1, 1)],
    bushes=[(0, 17, 1, 1), (12, 10, 1, 1), (4, 30, 1, 1)],
    rocks=[(21, 29, 2, 2), (26, 27, 2, 2)], flowers=[(5, 1), (12, 2), (0, 30), (5, 30)], well=(20, 13, 2, 2), skip={(9, 19), (14, 19), (9, 18), (3, 26), (5, 26), (2, 11)},
    flat=[9, 10, 11, 12, 15, 16, 17, 18, 19, 20], flat_rows=(3, 4), down_right=(21, 3), down_left=(8, 3),
    hill_doors=[((4, 11, 2, 2), 'herbalist'), ((24, 6, 2, 2), 'cellar')], stairs=('map_031', 13, 2, 2, 3), side=(23, 24))


# Kalay, map_093: pink stone, flat roofs, one dome; blue-shadowed ledges.
KALAY = dict(
    source='map_093', flat_roofs=True,
    buildings={'small_house': (2, 7, 4, 5, 2, 'house'), 'low_house': (24, 20, 5, 5, 1, 'house'), 'dome': (6, 21, 6, 6, 3, 'house'), 'inn': (15, 10, 6, 6, 4, 'inn'), 'market': (6, 10, 6, 6, 1, 'shop'), 'armoury': (16, 21, 6, 6, 4, 'shop')},
    step={}, once={'dome', 'inn', 'market', 'armoury'},
    small_trees=[(8, 17, 3, 4)], great_trees=[(7, 16, 5, 5)],
    beside=[(6, 7, 1, 1), (6, 8, 1, 1), (12, 13, 1, 1), (21, 13, 1, 1), (21, 14, 1, 1), (5, 12, 1, 1), (29, 21, 1, 1), (29, 22, 1, 1)],
    bushes=[(1, 8, 1, 1), (21, 20, 1, 1), (21, 31, 1, 1)], rocks=[], boulders=[(4, 23, 1, 1), (2, 25, 1, 1), (4, 25, 1, 1)],
    flowers=[(9, 6), (22, 3)], well=(28, 16, 2, 2), skip={(6, 26), (11, 26), (15, 10), (16, 10), (15, 15), (16, 15), (17, 15)},
    flat=[9, 10, 11, 16, 18], flat_rows=(7, 8), down_right=(8, 6), down_left=(25, 1),
    hill_doors=[((26, 1, 2, 2), 'cellar')], stairs=('map_093', 13, 5, 2, 3), side=(23, 24))
KITS = dict(vault=VAULT, bilibin=BILIBIN, kalay=KALAY)
# Rail fences: Kolima's, on object layers only, so they stand on any turf.
FENCE = dict(source='map_037', top=(20, 19, 2), bottom=(21, 23, 2), left=(23, 20, 3), right=(23, 20, 3), corner=(23, 19))


# Running water is Vale's, map_002: three cells wide, with its falls, foam and rope bridge. The banks are redrawn on the kit's grass.
STREAM = dict(source='map_002', water=(9, 34), lip=(9, 18), foot=(8, 25), foam=(8, 26), shore=(80, 160), bridge=(5, 46, 9, 5), deck=2)


class Village:
    def __init__(self, spec, seed=None):
        self.spec = spec; self.seed = spec.get('seed', 0) if seed is None else seed; self.p = dict(PROFILES[spec['profile']], **spec.get('tune', {}))
        self.W, self.H = spec['size']; self.rng = random.Random(f'settlement:{spec["id"]}:{self.seed}'); self.kit = KITS[spec.get('kit', 'vault')]
        s = mapfab.Source.get(self.kit['source']); self.src = SimpleNamespace(ref='kit', dir='tbs/' + self.kit['source'], d=s.d, cell=s.cell)
        t = mapfab.Source.get(self.kit['stairs'][0]); self.alt = SimpleNamespace(ref='kit_stairs', dir='tbs/' + self.kit['stairs'][0], d=t.d, cell=t.cell)
        self.sw, self.sh = s.W, s.H; f = mapfab.Source.get(FENCE['source']); self.rail = SimpleNamespace(ref='kit_fence', dir='tbs/' + FENCE['source'], d=f.d, cell=f.cell)
        q = mapfab.Source.get(STREAM['source']); self.vale = SimpleNamespace(ref='kit_stream', dir='tbs/' + STREAM['source'], d=q.d, cell=q.cell)
        self.comp = Composite(); z = (0, 0, 0, 0); self.turf()
        self.cells = [[[z] * self.W for _ in range(self.H)] for _ in range(3)]
        self.taken = {}; self.blocked = set(); self.paths = set(); self.people = []; self.doors = []; self.notes = []; self.yards = []; self.keep = set(); self.water = set(); self.bridges = []; self.far = []
        self.land(); self.wild(); self.green(); self.houses(); self.hillside(); self.gate(); self.cross(); self.worn(); self.plots(); self.ground(); self.draw_land(); self.draw_stream()
        self.draw_plots(); self.woods(); self.draw_objects(); self.yard_work(); self.groves(); self.populate(); self.check(); self.comp.finalize()

    def check(self):
        """Every door and every person can be walked to from the gate, after the last tree is planted."""
        q = deque([self.entry]); seen = {self.entry}
        while q:
            for n in self.step_cells(q.popleft()):
                if n not in seen: seen.add(n); q.append(n)
        lost = [tuple(o['at']) for o in self.doors + self.people if tuple(o['at']) not in seen]
        if lost: raise ValueError(f'cut off from the gate: {lost}')

    # ---- 1 land
    def land(self):
        while not self.site(): pass

    def site(self):
        W, H, r = self.W, self.H, self.rng; n = self.p['levels']; self.n = n
        gaps = [r.uniform(.85, 1.2) for _ in range(n)]; gaps[0] *= 1.05; tot = sum(gaps); y = 0; base = []
        for g in gaps[:-1]:
            y += g / tot * (H - 1); base.append(y)
        self.edge = []                                                # per boundary: column -> (top row of face, kind)
        for k, b in enumerate(base):
            x = 0; top = round(b + r.choice((-2, -1, 1, 2))); col = {}; drift = r.choice((-1, 1))
            while x < W:
                for _ in range(r.randint(3, 7)):
                    col[x] = (top, ''); x += 1
                want = b + 4.2 * math.sin(x / r.uniform(5, 7) + k * 2.1); d = 1 if want > top else -1
                for _ in range(r.randint(1, 4)):
                    if d > 0: col[x] = (top, 'r'); top += 1
                    else: top -= 1; col[x] = (top, 'l')
                    x += 1
            self.edge.append({c: v for c, v in col.items() if c < W})
        for k in range(1, len(self.edge)):                            # never less than a house and a lane between two ledges
            for x in range(W):
                need_ = self.edge[k - 1][x][0] + 10
                if self.edge[k][x][0] < need_: return self._retry('ledges too close')
        if self.spec.get('stream') and not self.stream(): return self._retry('no bed for the stream')
        self.stairs = []
        for k, e in enumerate(self.edge):
            runs = [x for x in range(4, W - 5) if all(e[x + i][1] == '' and e[x + i][0] == e[x][0] for i in range(-1, 3)) and not any((x + i, e[x][0] + j) in self.water for i in range(-2, 4) for j in range(-3, 5))]
            r.shuffle(runs); picked = []
            for x in runs:
                if all(abs(x - q) > W // 3 for q in picked) and all(abs(x - q) > 5 for q, j, _ in self.stairs if j == k - 1): picked.append(x)
                if len(picked) == 2: break
            if not picked: return self._retry('no room for a stair')
            self.stairs += [(x, k, e[x][0]) for x in picked]
        for x, k, t in self.stairs:
            self.keep |= {(x + i, t + j) for i in (-1, 0, 1, 2) for j in range(-3, 6)}; self.paths |= {(x + i, t + j) for i in (0, 1) for j in (-1, 2)}
        return True

    # ---- water: it enters under the trees at the top, falls over every ledge and leaves by the lowest edge, always downhill
    def stream(self):
        W, H, r = self.W, self.H, self.rng; side = r.choice((-1, 1)); home = W * (.5 + side * r.uniform(.12, .22)); at = []
        for k, e in enumerate(self.edge):
            runs = [x for x in range(5, W - 8) if all(e[x + i][1] == '' and e[x + i][0] == e[x][0] for i in range(-2, 5)) and abs(x + 1 - home) < W * .2 and (not at or abs(x - at[-1][0]) <= 5)]
            if not runs: return False
            x = r.choice(runs); at.append((x, e[x][0]))
        left = {}; top = -1; x = at[0][0] + r.randint(-3, 3)                                   # left bank, in cells, at every half row
        for n, (nx, t) in enumerate(at + [(at[-1][0] + r.randint(-4, 4), H + 3)]):
            hold = top + (10 if n else 2); free = max(1, t - 2 - hold); nx = max(4, min(W - 7, nx))      # straight under a fall, where a bridge can stand; then it bends
            if abs(nx - x) > free: return False
            for j in range(2 * max(top, -1), 2 * t + 5):
                s = min(1, max(0, (j / 2 - hold) / free)); left[j] = x + (nx - x) * s * s * (3 - 2 * s)
            x, top = nx, t
        self.falls = at; pools = {j for _, t in at for j in range(2 * t + 4, 2 * t + 9)}
        self.bed = lambda u, v: left[int(round(2 * v))] - (round(2 * v) in pools) <= u <= left[int(round(2 * v))] + 3 + (round(2 * v) in pools)
        self.water = {(a, b) for a in range(W) for b in range(H) if sum(self.bed(a + i / 4, b + j / 2) for i in (1, 2, 3) for j in (0, 1, 2)) > 2}
        self.spans = {}
        for y in range(1, H - 6):
            x = left[2 * y]
            if x != int(x) or any(left[j] != x or j in pools for j in range(2 * y, 2 * y + 11)): continue
            x = int(x) - 3
            if self.flat(x, y, 9, 5) is not None and self.flat(x - 1, y + 2, 11, 1) is not None: self.spans.setdefault(self.flat(x, y, 9, 5), []).append((x, y))
        if len(self.spans) < 2: return False
        self.spans = {h: r.choice(v) for h, v in self.spans.items()}; self.claim(self.water, 'water'); self.bridges = []
        self.keep |= {(a + i, b) for a, b in self.water for i in (-1, 1)} | {(x + a, y + b) for x, y in self.spans.values() for a in range(-2, 11) for b in range(5)}; return True

    def cross(self):
        """A bridge by the green, then one wherever a door, a stair or the gate would otherwise be cut off."""
        if not self.water: return
        def reach():
            q = deque([(self.centre[0], self.centre[1] + 1)]); seen = set(q)
            while q:
                for n in self.step_cells(q.popleft()):
                    if n not in seen: seen.add(n); q.append(n)
            return seen
        ends = [self.entry] + [tuple(d['at']) for d in self.doors] + [(x, t + 2) for x, k, t in self.stairs]
        for h in sorted(self.spans, key=lambda h: abs(h - self.level(*self.centre)[0])):
            if self.bridges and all(e in reach() for e in ends): break
            x, y = self.spans[h]; self.bridges.append((x, y)); self.claim({(x + a, y + b) for a in range(9) for b in (1, 3)} | {(x + a, y) for a in (0, 8)}, 'prop')
            for a in range(1, 8): self.taken[(x + a, y + 2)] = 'deck'
            side = 1 if self.centre[0] > x + 4 else -1; self.far.append((x + 4 - 6 * side, y + 2)); self.paths.add(self.far[-1])      # the bank the green is not on
            self._solid_n = None; self.keep |= {(x + a, y + 2) for a in range(-1, 10)}; self.paths |= {(x + a, y + 2) for a in range(9)}

    def draw_stream(self):
        if not self.water: return
        S, N = STREAM, self.vale; d = N.d; W, H = self.W, self.H; m = lambda l, x, y: tuple(self.comp.translate(N, l, tuple(d['mt'][N.cell(l, x, y)[0] & 4095])))
        def px(l, x, y): return [c for e in d['mt'][N.cell(l, x, y)[0] & 4095] for c in (tuple(d['palette'][(e >> 12) * 16 + i]) if i else None for i in viewer.tile_pixels(d['art'], d['header'][7 + l] * 512 + (e & 1023), e))]
        flat = lambda c: [c[(v // 8 * 2 + u // 8) * 64 + v % 8 * 8 + u % 8] for v in range(16) for u in range(16)]
        field = self.lattice(lambda u, v: self.bed(u, v)); wet = [[False] * (16 * W) for _ in range(16 * H)]
        for j in range(2 * H):
            for i in range(2 * W):
                c = [field[(i + a, j + b)] for b in (0, 1) for a in (0, 1)]
                if not any(c): continue
                for v in range(8):
                    for u in range(8):
                        a, b = (u + .5) / 8, (v + .5) / 8; f = sum((1 if k else -1) * w for k, w in zip(c, ((1 - a) * (1 - b), a * (1 - b), (1 - a) * b, a * b)))
                        wet[8 * j + v][8 * i + u] = all(c) or f + .3 * (self._grain[(u + 8 * (i % 2), v)] - .5) > 0
        sx, sy = S['shore']; cellpx = {}; tex = lambda l, u, v: cellpx.setdefault((l, u // 16, v // 16), None) or cellpx.__setitem__((l, u // 16, v // 16), flat(px(l, u // 16, v // 16))) or cellpx[(l, u // 16, v // 16)]
        green = lambda c: c[1] > c[0] and c[1] > c[2] + 24; dark = tuple(int(v * .62) // 8 * 8 for v in (sum(c[k] for c in self.grass_px) // 256 for k in range(3)))
        shore = [[tex(0, sx + u, sy + v)[v % 16 * 16 + u % 16] for u in range(32)] for v in range(34)]; first = next(v for v in range(34) if sum(green(c) for c in shore[v]) < 4); shore = shore[first:]
        depth = [0 if w else 99 for w in wet[0]]; wx, wy = S['water']; tiles = {}
        for v in range(16 * H):
            row = []
            for u in range(16 * W):
                if not wet[v][u]: depth[u] = 0; row.append(None); continue
                if v == 0: depth[u] = 99
                n = depth[u]; depth[u] += 1; side = 0 < u < 16 * W - 1 and not (wet[v][u - 1] and wet[v][u + 1])
                row.append(shore[n][u % 32] if n < len(shore) and not green(shore[n][u % 32]) else dark if side else 0)
            tiles[v] = row
        water = flat(px(0, wx, wy))
        for y in range(H):
            for x in range(W):
                if self.level(x, y)[1] == 'face' or not any(wet[16 * y + v][16 * x + u] for v in range(16) for u in range(16)): continue
                out = []; still = m(0, wx + x % 3, wy + y % 2); flatw = flat(px(0, wx + x % 3, wy + y % 2))
                for q in range(4):
                    cs = [(tiles[16 * y + q // 2 * 8 + v][16 * x + q % 2 * 8 + u], (q // 2 * 8 + v) * 16 + q % 2 * 8 + u) for v in range(8) for u in range(8)]
                    if all(c == 0 for c, _ in cs): out.append(still[q]); continue
                    if all(c is None for c, _ in cs): out.append(self.cells[0][y][x][q]); continue
                    out.append(self.paint(self.few([flatw[n] if c == 0 else self.grass_px[n] if c is None else c for c, n in cs])))
                self.cells[0][y][x] = tuple(out)
        for x, t in self.falls:
            for a in range(3): self.cells[0][t][x + a] = m(0, S['lip'][0] + a, S['lip'][1]); self.cells[0][t + 1][x + a] = m(0, S['foot'][0] + 1 + a, S['foot'][1])
            for a in range(5):
                if 0 < a < 4: self.cells[0][t + 2][x - 1 + a] = m(0, S['foam'][0] + a, S['foam'][1])
                for l in (1, 2):
                    for b, (fx, fy) in enumerate((S['foot'], S['foam'])): self.cells[l][t + 1 + b][x - 1 + a] = m(l, fx + a, fy)
        bx, by, bw, bh = S['bridge']
        for x, y in self.bridges:
            for b in range(bh):
                for a in range(bw):
                    if b in (0, 4) and 0 < a < bw - 1: continue                                  # ripples and reeds that belong to Vale
                    for l in (1, 2): self.over(x + a, y + b, m(l, bx + a, by + b), l)

    def few(self, rgb):
        """At most 15 colours: the rarest take their nearest neighbour's."""
        n = Counter(rgb)
        while len(n) > 15:
            c = min(n, key=lambda k: (n[k], k)); del n[c]; near = min(n, key=lambda k: sum((a - b) ** 2 for a, b in zip(k, c))); rgb = [near if q == c else q for q in rgb]; n = Counter(rgb)
        return rgb

    def _retry(self, why):
        self._n = getattr(self, '_n', 0) + 1
        if self._n > (2500 if self.spec.get('stream') else 400): raise ValueError(f'the land does not fit {self.W}x{self.H} with {self.n} levels: {why}')
        self.keep = set(); self.paths = set(); self.taken = {}; return False

    def level(self, x, y):
        """(height units, 'ground' or 'face') of what is drawn at a screen cell."""
        for k, e in enumerate(self.edge):
            t, kind = e[x]; h = (self.n - 1 - k) * STEP
            if y < t: return h, 'ground'
            if y < t + (3 if kind else 2): return h, 'face'
        return 0, 'ground'

    def row(self, x, y): return y + self.level(x, y)[0] // 2

    def flat(self, x, y, w, h, margin=0):
        if not (0 <= x - margin and x + w + margin <= self.W and 0 <= y and y + h <= self.H): return None
        s = {self.level(a, b) for a in range(x - margin, x + w + margin) for b in range(y, y + h)}
        return next(iter(s))[0] if len(s) == 1 and next(iter(s))[1] == 'ground' else None

    def claim(self, cells, what):
        for c in cells: self.taken[c] = what

    def clear(self, cells): return not any(c in self.taken or c in self.keep for c in cells)

    # ---- 2 green
    def green(self):
        W, H, r = self.W, self.H, self.rng; best = None
        for y in range(6, H - 6):
            for x in range(W // 5, W - W // 5 - 8):
                if self.flat(x, y, 9, 5) is None or not self.clear({(a, b) for a in range(x, x + 9) for b in range(y, y + 5)}): continue
                v = abs(x + 4 - W * r.uniform(.4, .6)) + 1.2 * abs(y + 2 - H * .6) + r.random() * 6
                if best is None or v < best[0]: best = (v, x, y)
        if not best: raise ValueError('no room for a green')
        _, x, y = best; self.centre = (x + 4, y + 3); self.well_at = (x + 5, y + 2); self.great_at = (x - 1, y - 2) if r.random() < .5 else (x - 2, y - 3)
        self.claim({(self.well_at[0] + a, self.well_at[1] + b) for a in (0, 1) for b in (0, 1)}, 'well')
        gx, gy = self.great_at
        if self.flat(gx, gy + 2, 5, 3) is None or not self.clear({(gx + a, gy + b) for a in range(5) for b in range(5)}): self.great_at = None
        else: self.claim({(gx + a, gy + b) for a in range(5) for b in range(5)}, 'great tree')
        self.keep |= {(x + a, y + b) for a in range(2, 9) for b in range(1, 6)}

    # ---- 3 houses
    def houses(self):
        W, H, r = self.W, self.H, self.rng; B = self.kit['buildings']; want = max(3, round(self.p['houses'] * W * H / 1000)); self.built = []; use = {n: 0 for n in B}; self.fronts = []
        clusters = [self.centre]
        for i in range(want):
            best = None
            if i in (3, 6, 9):                                        # a new neighbourhood, on another level if there is one
                for _ in range(80):
                    c = (r.randrange(5, W - 5), r.randrange(7, H - 3))
                    if self.level(*c)[1] == 'ground' and all(abs(c[0] - a) + abs(c[1] - b) > 13 for a, b in clusters): clusters.append(c); break
            home = clusters[-1] if i >= 3 else clusters[0]
            for name, (_, _, w, h, door, kind) in B.items():
                if (kind == 'inn' or name in self.kit.get('once', ())) and use[name]: continue
                for y in range(1, H - h - 2):
                    for x in range(1, W - w - 1):
                        body = {(a, b) for a in range(x, x + w) for b in range(y, y + h)}; wall = {(a, b) for a, b in body if b >= y + h - 3}
                        if self.flat(x, y + h - 3, w, 4) is None or not self.clear(body | {(a, y + h) for a in range(x, x + w)}): continue
                        if any(self.level(a, b)[1] == 'face' for a, b in body if b >= y + 1): continue       # a roof may stand before a ledge's top row, not across it
                        if any((a + dx, b + dy) in self.taken and self.taken[(a + dx, b + dy)] == 'house' for a, b in wall for dx, dy in ((1, 0), (-1, 0))): continue
                        dx_, dy_ = x + door, y + h; tuck = next((k for k in range(1, 5) if y - k >= 0 and self.level(x + w // 2, y - k)[1] == 'face'), 5)
                        near = min((abs(x + w / 2 - a) + 1.3 * abs(dy_ - b) for a, b in self.fronts), default=9)
                        v = (.8 * (abs(dx_ - home[0]) + 1.3 * abs(dy_ - home[1])) + 5 * use[name] + 1.6 * tuck + (3 if near > 12 else 0)
                             + sum(9 - 3 * abs(dy_ - b) for a, b in self.fronts if abs(dy_ - b) < 3 and abs(dx_ - a) < 18) + 4 * sum(abs(dx_ - a) < 2 for a, _ in self.fronts) + r.random() * 5)
                        if kind == 'inn': v += .7 * abs(dy_ - H * .75) - 6
                        if best is None or v < best[0]: best = (v, name, x, y, w, h, dx_, dy_, kind)
            if not best: self.notes.append(f'{i} of {want} houses fit'); break   # the search below keeps the fullest land
            _, name, x, y, w, h, dx_, dy_, kind = best; use[name] += 1
            self.claim({(a, b) for a in range(x, x + w) for b in range(y, y + h)}, 'house'); self.keep |= {(dx_ + a, dy_ + b) for a in (-1, 0, 1) for b in (0, 1, 2)}
            self.built.append((name, x, y, w, h)); self.fronts.append((dx_, dy_)); self.doors.append(dict(kind=kind, building=name, at=[dx_, dy_]))

    # ---- 4 hillside doors
    def hillside(self):
        self.hill = []; spots = []
        for k, e in enumerate(self.edge):
            for x in range(3, self.W - 4):
                if all(e[x + i][1] == '' and e[x + i][0] == e[x][0] for i in range(-1, 3)):
                    t = e[x][0]
                    if t + 4 < self.H and self.clear({(x + i, t + j) for i in (-1, 0, 1, 2) for j in (0, 1, 2, 3)}): spots.append((x, t))
        self.rng.shuffle(spots)
        for (src, kind) in self.kit['hill_doors'][:self.p['hill_doors']]:
            for x, t in spots:
                if all(abs(x - a) > 6 or abs(t - b) > 3 for a, b, *_ in self.hill):
                    d = x + src[2] - 1; self.hill.append((x, t, src, kind)); self.claim({(x + i, t + j) for i in range(src[2]) for j in (0, 1)}, 'door')
                    self.keep |= {(d + a, t + 2 + b) for a in (-1, 0, 1) for b in (0, 1)}; self.doors.append(dict(kind=kind, building='hillside', at=[d, t + 2])); break

    def gate(self):
        xs = [x for x in range(4, self.W - 5) if abs(x - self.gate_x) <= 2 and self.clear({(x + a, self.H - 1 - b) for a in (0, 1) for b in range(4)}) and self.level(x, self.H - 1) == (0, 'ground')]
        if not xs: raise ValueError('no way in')
        x = min(xs, key=lambda v: abs(v - self.gate_x)); self.entry = (x, self.H - 1); self.keep |= {(x + a, self.H - 1 - b) for a in (-1, 0, 1, 2) for b in range(4)}

    # ---- 5 worn earth: the ways people actually walk
    def step_cells(self, c):
        x, y = c
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if not (0 <= n[0] < self.W and 0 <= n[1] < self.H): continue
            a, b = self.walk(x, y), self.walk(*n)
            if b is None or a is None: continue
            if a == b or (dx == 0 and 'stair' in (a, b)) or (a == b == 'stair'): yield n

    def walk(self, x, y):
        for sx, k, t in self.stairs:
            if x in (sx, sx + 1) and t <= y <= t + 1: return 'stair'
        h, kind = self.level(x, y)
        return None if kind == 'face' or (x, y) in self.solid() else h

    def solid(self):
        if getattr(self, '_solid_n', None) != len(self.taken):
            out = set()
            for name, x, y, w, h in getattr(self, 'built', []): out |= {(a, b) for a in range(x, x + w) for b in range(y + h - 4, y + h)}
            out |= {c for c, v in self.taken.items() if v in ('well', 'prop', 'trunk', 'door', 'wood', 'water')}
            if self.great_at: gx, gy = self.great_at; out |= {(gx + a, gy + 4) for a in (1, 2, 3)} | {(gx + a, gy + 3) for a in (1, 2, 3)}
            self._solid = out; self._solid_n = len(self.taken)
        return self._solid

    def route(self, a, goals):
        r = self.rng; noise = self._noise; q = [(0, a)]; cost = {a: 0}; prev = {a: None}
        while q:
            v, c = heapq.heappop(q)
            if c in goals: break
            if v > cost[c]: continue
            for n in self.step_cells(c):
                w = v + (.35 if n in self.paths else 1 + noise[n] + (1.4 if any((n[0] + i, n[1] + j) in self.solid() for i in (-1, 0, 1) for j in (-1, 0)) else 0))
                if w < cost.get(n, 1e9): cost[n] = w; prev[n] = c; heapq.heappush(q, (w, n))
        else: return None
        out = []
        while c is not None: out.append(c); c = prev[c]
        return out

    def worn(self):
        r = self.rng; W, H = self.W, self.H; lump = {(x, y): r.random() for x in range(0, W + 6, 3) for y in range(0, H + 6, 3)}
        self._noise = {(x, y): 2.6 * lump[(x // 3 * 3, y // 3 * 3)] + r.random() * .5 for x in range(W) for y in range(H)}
        hub = {(self.centre[0], self.centre[1] + 1)}; self.paths |= hub; lost = []
        ends = [self.entry] + [tuple(d['at']) for d in self.doors] + self.far + [(x, t + 2) for x, k, t in self.stairs] + [(x, t - 1) for x, k, t in self.stairs]
        goals = set(hub); self.lines = []; self.trails = set()
        for e in sorted(ends, key=lambda c: abs(c[0] - self.centre[0]) + abs(c[1] - self.centre[1])):
            p = self.route(e, goals)
            if p is None: lost.append(e); continue
            self.lines.append(p); goals |= set(p); self.paths |= set(p)
        for e in lost:
            p = self.route(e, goals)
            if p is None: raise ValueError(f'{e} cannot be reached')
            self.lines.append(p); goals |= set(p); self.paths |= set(p)
        self.ways = set(self.paths)
        # Feet widen a busy way and leave a quiet one broken: broad near the green and the gate, a trail elsewhere.
        self.girth = {}
        for x, y in self.ways:
            d = min(abs(x - a) + abs(y - b) for a, b in (self.centre, self.entry)); busy = math.exp(-d / 8); g = (.72 + .55 * busy + .22 * (self._noise[(x, y)] / 3.1)) * (.75 + .3 * self.p['worn'])
            if self._noise[(x // 2 * 2, y // 2 * 2)] / 3.1 > .35 + .5 * self.p['worn'] + busy: continue                # grass has closed over it here
            self.girth[(x, y)] = g
        self.wear = set(self.girth) | {(x, y) for x in range(W) for y in range(H) if ((x - self.centre[0] - .5) / 4.1) ** 2 + ((y - self.centre[1] - 1) / 2.4) ** 2 < 1}

    # ---- the wood round the village: thick, ragged, never the same depth twice, open only where the road leaves
    def wild(self):
        W, H, r = self.W, self.H, self.rng; ph = [r.uniform(0, 6.3) for _ in range(8)]; d = self.p.get('wood', 1.0)
        wave = lambda t, k: 1.6 * d + 1.1 * d * math.sin(t / 3.1 + ph[k]) + .9 * d * math.sin(t / 1.7 + ph[k + 4])
        self.gate_x = round(W * r.choice((r.uniform(.28, .4), r.uniform(.6, .72)))); self.wood = set()
        for y in range(H):
            for x in range(W):
                if x < 1.2 + wave(y, 0) or x > W - 2.2 - wave(y, 1) or y < 1.6 + wave(x, 2) or (y > H - 2.4 - wave(x, 3) and abs(x + .5 - self.gate_x) > 2.6): self.wood.add((x, y))
        self.wood -= self.keep | self.water; self.claim(self.wood, 'wood')

    def woods(self):
        """Small trees on a tight staggered lattice, back to front, crowns over trunks; one kind to a stand, a few strangers."""
        r = self.rng; kinds = self.kit.get('wood', self.kit['small_trees']); stand = {(a, b): r.choice(kinds) for a in range(-1, self.W // 6 + 2) for b in range(-1, self.H // 6 + 2)}; self.planted = 0
        stop = {c for c, v in self.taken.items() if v in ('house', 'well', 'door', 'great tree', 'plot', 'prop', 'water', 'deck')} | self.ways | {tuple(d['at']) for d in self.doors}
        big = []
        for x, y in sorted(self.wood, key=lambda c: (c[1], c[0])):
            if r.random() < .06 and all(abs(x - a) > 6 or abs(y - b) > 4 for a, b in big) and self.level(x, y)[1] == 'ground' and not any((x + a, y + b) in stop for a in range(-2, 3) for b in range(-4, 1)) and any((x + a, y + b) not in self.wood for a in (-3, 3) for b in (0, 2)): big.append((x, y))
        for row in range(-1, self.H // 2 + 3):
            for gx, gy in [g for g in big if g[1] // 2 == row]:
                g = r.choice(self.kit['great_trees']); self.shade(g, gx - 2, gy - 4); self.stamp(g, gx - 2, gy - 4); self.claim({c for c in ((gx + a, gy + b) for a in range(-2, 3) for b in range(-4, 1)) if c not in self.taken}, 'crown')
            for col in range(-1, self.W // 2 + 2):
                fx, fy = 2 * col + row % 2, 2 * row; cell = (min(max(fx, 0), self.W - 1), min(max(fy, 0), self.H - 1))
                if cell not in self.wood or (fy < self.H and self.level(*cell)[1] == 'face'): continue
                tr = stand[(fx // 6, fy // 6)]; w, h = tr[2], tr[3]; x, y = fx - w // 2, fy - h + 1
                if any((x + a, y + b) in stop for a in range(w) for b in range(h)) or any(abs(fx - a) < 3 and 0 <= b - fy < 3 or (fx, fy) == (a, b) for a, b in big): continue
                self.shade(tr, x, y); self.stamp(tr, x, y); self.planted += 1; self.claim({c for c in ((x + a, y + b) for a in range(w) for b in range(h)) if c not in self.taken}, 'crown')
        for x, y in [(x, y) for y in (0, self.H - 1) for x in range(self.W)] if self.water else ():        # reeds where the bank meets the map's edge: nobody walks off it
            if self.walk(x, y) is not None and not (y and abs(x - self.entry[0]) <= 4): self.claim({(x, y)}, 'prop'); self.stamp(r.choice(self.kit['bushes']), x, y)
        for x, y in sorted(self.wood):
            if r.random() < .5 and any((x + a, y + b) not in self.wood for a, b in ((1, 0), (-1, 0), (0, 1))) and self.level(x, y)[1] == 'ground' and not any(any(self.cells[l][y][x]) for l in (1, 2)): self.stamp(r.choice(self.kit['bushes']), x, y)

    # ---- crops and orchards, railed, beside somebody's house
    def plots(self):
        r = self.rng; self.fields = []; want = self.p.get('plots', 1); beyond = []
        for fx, fy in self.far:                                       # a bridge goes somewhere: to a door or a stair over there, or to a field
            a = 1 if fx > self.centre[0] else -1; ends = [tuple(d['at']) for d in self.doors] + [(x, t) for x, k, t in self.stairs]
            if not any((c[0] - fx) * a >= 0 and abs(c[1] - fy) < 12 for c in ends): beyond.append((fx, fy, a))
        want = max(want, len(beyond))
        for k in range(want):
            kind = 'crops' if k % 2 == 0 or k < len(beyond) else 'orchard'; best = None; over = beyond[k] if k < len(beyond) else None
            for w, h in ((8, 5), (7, 5), (6, 5), (6, 4)) + (((5, 5), (5, 4)) if over else ()) if kind == 'crops' else ((11, 6), (8, 6)):
                for y in range(1, self.H - h - 1):
                    for x in range(1, self.W - w - 1):
                        c = {(a, b) for a in range(x, x + w) for b in range(y, y + h)}
                        if self.flat(x, y, w, h) is None or not self.clear(c) or (c | {(a, y + h) for a in range(x, x + w)}) & self.wear: continue
                        v = min(abs(x + w / 2 - a) + abs(y + h / 2 - b) for a, b in self.fronts) + r.random() * 4 - .45 * w * h + .12 * abs(x + w / 2 - self.centre[0])
                        if over:
                            if (x + w / 2 - over[0]) * over[2] < 0 or abs(y + h / 2 - over[1]) > 12: continue
                            v = abs(x + w / 2 - over[0]) + abs(y + h / 2 - over[1]) - .2 * w * h
                        if best is None or v < best[0]: best = (v, x, y, w, h)
            if over and not best: raise ValueError('a bridge to nowhere')
            if not best: self.notes.append(f'no room for {kind}'); continue
            _, x, y, w, h = best; gap = x + r.randint(2, w - 3); ring = {(a, b) for a in range(x, x + w) for b in range(y, y + h) if a in (x, x + w - 1) or b in (y, y + h - 1)} - {(gap, y + h - 1), (gap + 1, y + h - 1)}
            self.claim({(a, b) for a in range(x, x + w) for b in range(y, y + h)}, 'plot'); self.claim(ring, 'prop'); self.keep |= {(gap + i, y + h + j) for i in (0, 1) for j in (0, 1)}
            way = self.route((gap, y + h), self.ways)
            if way: self.lines.append(way); self.ways |= set(way); self.paths |= set(way); self.trails |= set(way)
            self.fields.append(dict(kind=kind, at=[x, y, w, h], gap=gap))

    def draw_plots(self):
        r = self.rng; soil = [tuple(int(v * (.52 if n // 16 % 4 == 3 else .74)) // 8 * 8 for v in c) for n, c in enumerate(self.earth_px)]; F = self.rail
        for f in self.fields:
            x, y, w, h = f['at']
            if f['kind'] == 'crops':
                field = self.lattice(lambda u, v: x + .9 < u < x + w - .9 and y + .9 < v < y + h - .9)
                for b in range(y, y + h):
                    for a in range(x, x + w):
                        q = self.blend(field, soil, (96, 72, 32), a, b)
                        if q: self.cells[0][b][a] = q
                green = r.choice(self.kit['bushes'])
                for b in range(y + 1, y + h - 1):
                    for a in range(x + 1, x + w - 1):
                        if r.random() < (.95 if (b - y) % 2 or h == 4 else .1): self.stamp(green, a, b)
            else:
                tr = self.kit['small_trees'][0]
                for a in range(x + 1, x + w - 3, 3): self.shade(tr, a, y); self.stamp(tr, a, y); self.claim({(a + 1, y + 3)}, 'trunk')
            for a in range(x, x + w):
                piece = (19, 19) if a == x else (23, 19) if a == x + w - 1 else (20 + a % 3, 19); self.rails(piece, a, y)
                if a in (f['gap'], f['gap'] + 1): continue
                self.rails((23, 23) if a in (x, x + w - 1) else (21 + a % 2, 23), a, y + h - 1)
            for b in range(y + 1, y + h - 1): self.rails((23, 20 + b % 3), x, b); self.rails((23, 20 + b % 3), x + w - 1, b)

    def rails(self, piece, x, y):
        for l in (1, 2): self.over(x, y, self.words(l, *piece, self.rail), l)

    # ---- drawing
    def words(self, li, sx, sy, s=None):
        s = s or self.src; return tuple(self.comp.translate(s, li, tuple(s.d['mt'][s.cell(li, sx, sy)[0] & 4095])))

    def over(self, x, y, words, li=2):
        if 0 <= x < self.W and 0 <= y < self.H and any(words): self.cells[li][y][x] = tuple(self.mix(f, b) for f, b in zip(words, self.cells[li][y][x]))

    def mix(self, f, b):
        try: return self.comp.merge_words(f, b)
        except LimitError: return f

    def turf(self):
        """The kit's own grass and earth: its commonest ground cell, and every cell made of the same colours."""
        n = Counter(self.src.cell(0, x, y)[0] & 4095 for y in range(self.sh) for x in range(self.sw)); seen = {}
        for y in range(self.sh):
            for x in range(self.sw): seen.setdefault(self.src.cell(0, x, y)[0] & 4095, (x, y))
        green = lambda c: c[1] > c[0] and c[1] >= c[2]
        base = next(seen[k] for k, _ in n.most_common() if all(green(c) for c in self.colours(*seen[k]))); self.grass_at = base; self.grass = set(self.colours(*base))
        self.grasses = [seen[k] for k in seen if set(self.colours(*seen[k])) <= self.grass]
        tan = lambda c: c[0] >= c[1] > c[2] and c[0] > 150; self.tan = tan
        bare = [seen[k] for k in seen if not any(any(self.src.d['mt'][self.src.cell(l, *seen[k])[0] & 4095][q] & 1023 and l == 2 for q in range(4)) for l in (1, 2))] or list(seen.values())                  # (Kalay's blank upper cells have a tile number)
        self.earth_at = max(bare,
                            key=lambda c: (sum(tan(q) or q in self.grass for q in self.colours(*c)) == 256, sum(map(tan, self.colours(*c)))))

    def paint(self, rgb):
        """A new 8 x 8 tile from 64 colours (None is clear), as a composite word."""
        c = self.comp; colours = sorted({q for q in rgb if q}); key = ('merged', tuple(colours))
        if len(colours) > 15: raise LimitError(f'{len(colours)} colours in one tile')
        if key not in c.vrows: c.vrows[key] = len(c.vrow_rgb); c.vrow_rgb.append([(0, 0, 0)] + colours + [(0, 0, 0)] * (15 - len(colours))); c.vrow_used.append(set(range(1, len(colours) + 1)))
        tile = (c.vrows[key], tuple(colours.index(q) + 1 if q else 0 for q in rgb))
        if tile not in c.vtile_index: c.vtile_index[tile] = len(c.vtiles); c.vtiles.append(tile)
        return PLACEHOLDER | c.vtile_index[tile] << 2

    def stamp(self, rect, x, y, li=2, s=None):
        sx, sy, w, h = rect[:4]; own = self.own(rect) if not s else None
        for b in range(h):
            for a in range(w):
                if 0 <= x + a < self.W and 0 <= y + b < self.H and (s or (a, b) in own) and (s or (sx + a, sy + b) not in self.kit['skip'] or rect[2] == 5):
                    for l in (1, 2): self.over(x + a, y + b, self.words(l, sx + a, sy + b, s) if s else self.pure(rect, a, b, l), l)

    def pure(self, rect, a, b, l):
        """One cell of a piece on one layer, without any pixel that belongs to something beside it."""
        key = (tuple(rect[:4]), a, b, l); memo = self.__dict__.setdefault('_pure', {})
        if key not in memo:
            self.own(rect); main = self._px[(tuple(rect[:4]), False)]; d = self.src.d; native = self.words(l, rect[0] + a, rect[1] + b); out = []
            for k, e in enumerate(d['mt'][self.src.cell(l, rect[0] + a, rect[1] + b)[0] & 4095]):
                px = list(viewer.tile_pixels(d['art'], d['header'][7 + l] * 512 + (e & 1023), e)); at = [(a * 16 + k % 2 * 8 + i % 8, b * 16 + k // 2 * 8 + i // 8) for i in range(64)]
                mine = [v if v and q in main else 0 for v, q in zip(px, at)]
                out.append(0 if not any(mine) else native[k] if mine == px else self.paint([tuple(d['palette'][(e >> 12) * 16 + v]) if v else None for v in mine]))
            memo[key] = tuple(out)
        return memo[key]

    def shade(self, rect, x, y):
        """The soft shadow (and its flowers) the original paints in the grass under a crown."""
        sx, sy, w, h = rect[:4]; own = self.own(rect, True)
        for b in range(h):
            for a in range(w):
                if (a, b) not in own: continue
                c = (x + a, y + b)
                if 0 <= c[0] < self.W and 0 <= c[1] < self.H and self.level(*c)[1] == 'ground' and c not in self.wear and self.plain(sx + a, sy + b):
                    self.cells[0][c[1]][c[0]] = tuple(e if k else f for e, f, k in zip(self.words(0, sx + a, sy + b), self.cells[0][c[1]][c[0]], own[(a, b)]))

    def own(self, rect, ground=False):
        """Cells of a piece that hold part of its main body. A cell with only a neighbour's sliver is dropped."""
        key = (tuple(rect[:4]), ground); memo = self.__dict__.setdefault('_own', {})
        if key in memo: return memo[key]
        sx, sy, w, h = rect[:4]; d = self.src.d; px = set(); low = set()
        for b in range(h):
            for a in range(w):
                for l in (1, 2):
                    for k, e in enumerate(d['mt'][self.src.cell(l, sx + a, sy + b)[0] & 4095]):
                        for i, v in enumerate(viewer.tile_pixels(d['art'], d['header'][7 + l] * 512 + (e & 1023), e)):
                            if v and tuple(d['palette'][(e >> 12) * 16 + v]) not in self.grass: px.add((a * 16 + k % 2 * 8 + i % 8, b * 16 + k // 2 * 8 + i // 8))
                if ground:
                    for k in range(4):
                        for i, (r, g, bl) in enumerate(self.colours(sx + a, sy + b)[k * 64:k * 64 + 64]):
                            if (r, g, bl) not in self.grass and g > r and g >= bl: low.add((a * 16 + k % 2 * 8 + i % 8, b * 16 + k // 2 * 8 + i // 8))
        def bodies(s):
            s = set(s); out = []
            while s:
                q = deque([s.pop()]); c = set(q)
                while q:
                    x, y = q.popleft()
                    for n in [(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]:
                        if n in s: s.discard(n); c.add(n); q.append(n)
                out.append(c)
            return out
        main = max(bodies(px), key=len)
        if ground: main = max(bodies(main | low), key=len) & low
        cells = {}
        for x, y in main: k = (x // 16, y // 16); q = cells.setdefault(k, [0] * 4); q[y // 8 % 2 * 2 + x // 8 % 2] += 1
        memo[key] = {c: [n > (0 if not ground else 14) for n in q] for c, q in cells.items()}; self.__dict__.setdefault('_px', {})[key] = main; return memo[key]

    def colours(self, sx, sy):
        d = self.src.d; w = d['mt'][self.src.cell(0, sx, sy)[0] & 4095]
        return [tuple(d['palette'][(e >> 12) * 16 + i]) for e in w for i in viewer.tile_pixels(d['art'], d['header'][7] * 512 + (e & 1023), e)]

    def plain(self, sx, sy):
        return all((g >= r + 12 and g > b) or min(r, g, b) > 200 or (r > 200 and b > 120 and g < 160) for r, g, b in self.colours(sx, sy))      # turf, its shadow, or a petal

    # Worn earth and tilled soil are drawn on an 8-pixel lattice with rounded, slightly ragged edges (marching squares), in the
    # kit's own grass and earth colours: the original's paths have no straight sides and no scallops.
    def lattice(self, inside):
        return {(i, j): bool(inside(i / 2, j / 2)) for i in range(2 * self.W + 1) for j in range(2 * self.H + 1)}

    def blend(self, field, texture, edge, x, y):
        """Four words for a ground cell, or None where the field never reaches it."""
        out = []; hit = False
        for q in range(4):
            i, j = 2 * x + q % 2, 2 * y + q // 2; c = tuple(field[(i + a, j + b)] for b in (0, 1) for a in (0, 1)); hit |= any(c); key = (edge, c, q)
            if key not in self._blend:
                px = []
                for v in range(8):
                    for u in range(8):
                        a, b = (u + .5) / 8, (v + .5) / 8; f = sum((1 if k else -1) * wx * wy for k, (wx, wy) in zip(c, ((1 - a, 1 - b), (a, 1 - b), (1 - a, b), (a, b))))
                        f += .26 * (self._grain[(u + 3 * q, v)] - .5) if 0 < sum(c) < 4 else 0; n = (v + q // 2 * 8) * 16 + u + q % 2 * 8
                        px.append(texture[n] if f > .14 else edge if f > -.1 and 0 < sum(c) < 4 else self.grass_px[n])
                self._blend[key] = self.paint(px) if any(c) else self.words(0, *self.grass_at)[q]
            out.append(self._blend[key])
        return tuple(out) if hit else None

    def flatpx(self, sx, sy):
        c = self.colours(sx, sy); return [c[(v // 8 * 2 + u // 8) * 64 + v % 8 * 8 + u % 8] for v in range(16) for u in range(16)]

    def ground(self):
        r = self.rng; self._blend = {}; g = random.Random(7); self._grain = {(u, v): g.random() for u in range(20) for v in range(8)}; self.grass_px = self.flatpx(*self.grass_at)
        for y in range(self.H):
            for x in range(self.W): self.cells[0][y][x] = self.words(0, *(self.grass_at if r.random() < .9 else r.choice(self.grasses)))
        earth = self.flatpx(*self.earth_at); bare = [c for c in earth if self.tan(c)]; g = random.Random(3)
        earth = [c if self.tan(c) else next((earth[k] for k in (n ^ 15, 255 - n, n ^ 240) if self.tan(earth[k])), g.choice(bare)) for n, c in enumerate(earth)]; mean = tuple(sum(c[k] for c in earth) // 256 for k in range(3)); gm = tuple(sum(c[k] for c in self.grass_px) // 256 for k in range(3))
        q8 = lambda c: tuple(max(0, min(248, int(v) // 8 * 8)) for v in c); rim = q8([(a * .55 + b * .35) for a, b in zip(mean, gm)]); self.earth_px, self.rim = earth, rim
        cx, cy = self.centre; discs = {}; ph = [r.uniform(0, 6.3) for _ in range(3)]
        slow = lambda u, v, k: .5 + .28 * math.sin(u / 2.9 + ph[k]) + .22 * math.sin(v / 2.3 + u / 5 + ph[(k + 1) % 3])           # changes over several cells, never from one to the next
        for line in self.lines:
            if len(line) < 12 and max(c[0] for c in line) - min(c[0] for c in line) < 3 and max(c[1] for c in line) - min(c[1] for c in line) < 5 and abs(line[0][1] - line[-1][1]) < 2: continue     # a step round a corner, not a way
            pts = [(a + .5, b + .5) for a, b in line]
            for _ in range(5): pts = pts[:1] + [((a[0] + 2 * b[0] + c[0]) / 4, (a[1] + 2 * b[1] + c[1]) / 4) for a, b, c in zip(pts, pts[1:], pts[2:])] + pts[-1:]
            fine = [((p[0] * (3 - k) + q[0] * k) / 3, (p[1] * (3 - k) + q[1] * k) / 3, c) for p, q, c in zip(pts, pts[1:] + pts[-1:], line) for k in range(3)]      # a band, not a string of beads
            for u, v, (a, b) in fine:
                d = min(abs(u - q) + abs(v - s) for q, s in (self.centre, self.entry)); busy = math.exp(-d / 8); g = (.62 + .55 * busy + .4 * slow(u, v, 0)) * (.78 + .28 * self.p['worn']) * (.72 if (a, b) in self.trails else 1)
                if slow(u, v, 1) > .5 + .42 * self.p['worn'] + busy: continue                                                  # grass has closed over it here
                discs.setdefault((int(u), int(v)), []).append((u, v, g))
        fr = [(a + .5, b + .45, .95) for a, b in self.fronts]
        def inside(u, v):
            for a in range(int(u) - 2, int(u) + 3):
                for b in range(int(v) - 2, int(v) + 3):
                    if any(math.hypot(x - u, y - v) < g for x, y, g in discs.get((a, b), ())): return True
            return any(math.hypot((x - u) / 1.25, y - v) < g for x, y, g in fr) or math.hypot((u - cx - 1) / 4.3, (v - cy - 1.4) / 2.5) < .86 + .22 * slow(u * 2, v * 2, 2)
        field = self.lattice(inside)
        for (x, y) in [(x, y) for y in range(self.H) for x in range(self.W)]:
            if self.level(x, y)[1] != 'ground': continue
            w = self.blend(field, earth, rim, x, y)
            if w: self.cells[0][y][x] = w

    def draw_land(self):
        K = self.kit; r = self.rng
        for e in self.edge:
            last = None
            for x in range(self.W):
                t, kind = e[x]
                if kind: sx, sy = K['down_right' if kind == 'r' else 'down_left']; src = [(sx, sy + i) for i in range(3)]
                else:
                    c = r.choice([v for v in K['flat'] if v != last]); last = c; src = [(c, K['flat_rows'][0]), (c, K['flat_rows'][1])]
                for i, (a, b) in enumerate(src):
                    if t + i < self.H: self.cells[0][t + i][x] = self.words(0, a, b)
        ref, sx, sy, w, h = K['stairs']
        green = lambda c: c[1] > c[0] + 20 and c[2] > 60 and c[1] > c[2]           # the turf the stair was cut from stays behind
        for x, k, t in self.stairs:
            for i in range(w):
                for j in range(h):
                    if t + j >= self.H: continue
                    for l in (0, 1, 2):
                        d = self.alt.d; out = []
                        for q, e in enumerate(d['mt'][self.alt.cell(l, sx + i, sy + j)[0] & 4095]):
                            px = [tuple(d['palette'][(e >> 12) * 16 + c]) if c else None for c in viewer.tile_pixels(d['art'], d['header'][7 + l] * 512 + (e & 1023), e)]
                            px = [None if c and green(c) else c for c in px]; out.append(self.paint(px) if any(px) else 0)
                        if any(out): self.cells[0][t + j][x + i] = tuple(self.mix(f, g) for f, g in zip(out, self.cells[0][t + j][x + i]))
        for x, t, (a, b, w, h), kind in self.hill:
            for i in range(w):
                for j in range(h): self.cells[0][t + j][x + i] = self.words(0, a + i, b + j)

    def draw_objects(self):
        K = self.kit
        for x, t, (a, b, w, h), kind in self.hill: self.stamp((a, b, w, h + 1), x, t)
        for name, x, y, w, h in self.built:
            sx, sy, *_ = K['buildings'][name]; self.stamp((sx, sy, w, h), x, y)
            if name in K['step']: a, b = K['step'][name]; door = K['buildings'][name][4]; self.stamp((a, b, 1, 1), x + door, y + h)
        wx, wy = self.well_at; self.stamp(K['well'], wx, wy)
        if self.great_at: g = self.rng.choice(K['great_trees']); self.shade(g, *self.great_at); self.stamp(g, *self.great_at)

    # ---- 6 yards
    def put(self, rect, x, y, what='prop', solid=1):
        _, _, w, h = rect[:4]; c = {(x + a, y + b) for a in range(w) for b in range(h)}
        if any(not (0 <= a < self.W and 0 <= b < self.H) or self.level(a, b)[1] != 'ground' for a, b in c) or len({self.level(*q)[0] for q in c}) > 1 or not self.clear(c) or c & self.ways: return False
        self.claim(c, what); self.stamp(rect, x, y); return True

    def patch(self, x, y, n):
        """A few flowers in a drift, not a sprinkle."""
        for _ in range(n):
            if 0 <= x < self.W and 0 <= y < self.H and self.level(x, y)[1] == 'ground' and (x, y) not in self.wear and (x, y) not in self.taken:
                f = self.rng.choice(self.kit['flowers']); 
                if self.plain(*f): self.cells[0][y][x] = self.words(0, *f)
            x += self.rng.choice((-1, 0, 1)); y += self.rng.choice((0, 1, -1))

    def yard_work(self):
        K, r = self.kit, self.rng
        for name, x, y, w, h in self.built:
            full = r.random() < self.p['yard']; side = r.choice((-1, w)); got = 0; base = y + h - 1
            for k in range(3 if full else 1):                          # stores stand in one corner, against the wall
                p = r.choice(K['beside']); got += self.put(p, x + side, base - k * p[3] - (p[3] - 1) if k else base - p[3] + 1)
            other = w if side == -1 else -1
            if full:
                self.patch(x + other, base + 1, 4); t = r.choice(K['small_trees']); tx = x + (w if other == w else -3)
                if not self.tree(t, tx, base - 3 - r.randint(0, 2)): self.put(r.choice(K['bushes']), x + other, base)
                self.put(r.choice(K['bushes']), x + r.choice((0, w - 1)), y + h)
            self.yards.append(dict(house=name, stores=got, full=full))
        for x, t, src, kind in self.hill:
            self.put(r.choice(K['beside']), x + src[2], t + 2); self.put(r.choice(K['bushes']), x - 1, t + 2)

    def tree(self, t, x, y):
        _, _, w, h = t[:4]; crown = {(x + a, y + b) for a in range(w) for b in range(h)}; foot = {(x + a, y + h - 1) for a in range(1 if w > 2 else 0, w - 1 if w > 2 else w)}
        inside = {c for c in crown if 0 <= c[0] < self.W and 0 <= c[1] < self.H}
        if len(inside) < len(crown) * .5 or any(c not in inside for c in foot): return False
        if any(c in self.taken or c in self.ways for c in inside) or foot & (self.keep | self.wear): return False
        if any(self.level(*c)[1] == 'face' for c in inside) or len({self.level(*c)[0] for c in inside}) > 1: return False
        self.claim(foot, 'trunk'); self.claim(inside - foot, 'crown'); self.shade(t, x, y); self.stamp(t, x, y); return True

    # ---- 7 groves and rocks: on the rims, on ledge tops, behind houses; thick in places, bare in none
    def groves(self):
        K, r, W, H = self.kit, self.rng, self.W, self.H; sites = []
        for y in range(-1, H - 3):
            for x in range(-1, W - 1):
                rim = min(x + 1, W - 2 - x, y + 2, H - 4 - y); c = (min(max(x + 1, 0), W - 1), min(max(y + 3, 0), H - 1)); lip = any(self.level(c[0], min(H - 1, c[1] + k))[1] == 'face' for k in (1, 2))
                sites.append((rim * .8 - 2.2 * lip + r.random() * 7, x, y))
        n = round(self.p['grove'] * W * H / 34); seeds = []
        for _, x, y in sorted(sites):
            if len(seeds) >= n // 3: break
            if all(abs(x - a) + abs(y - b) > 7 for a, b in seeds): seeds.append((x, y))
        self.shelter()
        for gx, gy in seeds:
            order = K['small_trees'][:]; r.shuffle(order); big = r.random() < .22
            if big: self.tree(r.choice(K['great_trees']), gx - 1, gy - 1)
            for k in range(r.randint(3, 5)):
                for _ in range(5):
                    if self.tree(order[k % len(order)], gx + r.randint(-4, 4), gy + r.randint(-2, 2)): break
            for _ in range(2): self.put(r.choice(K['bushes']), gx + r.randint(-3, 4), gy + r.randint(1, 4))
            self.patch(gx + r.randint(-2, 3), gy + r.randint(2, 4), 5)
        feet = [(x, e[x][0] + (3 if e[x][1] else 2)) for e in self.edge for x in range(1, W - 2)]; r.shuffle(feet); k = 0
        for x, y in feet:
            if k >= self.p['rock'] * W / 9: break
            k += self.rock(x, y)
        # What is still empty after all that: the widest bare square on each screen gets a reason to exist.
        for _ in range(90):
            s, x, y = self.emptiest()
            if s < 4: break
            cx, cy = x - s // 2, y - s // 2
            if not (self.tree(r.choice(K['small_trees']), cx - 1, cy - 2) or self.rock(cx, cy) or self.put(r.choice(K['bushes']), cx, cy)): self.keep.add((cx, cy)); self.patch(cx, cy, 6); self._skip = getattr(self, '_skip', set()) | {(cx, cy)}
            else: self.patch(cx + 2, cy + 1, 4); self.put(r.choice(K['bushes']), cx + r.choice((-2, 2)), cy + 1)

    def shelter(self):
        """Trees behind and between the houses of a cluster, so a roofline is broken by leaves."""
        K, r = self.kit, self.rng
        for name, x, y, w, h in self.built:
            for _ in range(8):
                if self.tree(r.choice(K['small_trees']), x + r.choice((-4, -3, w, w + 1)), y + r.randint(-1, h - 4)): break
            for dx in r.sample((-2, -1, w, w + 1), 2): self.put(r.choice(K['bushes']), x + dx, y + h - r.randint(0, 1))

    def rock(self, x, y):
        if not self.kit['rocks']: return self.put(self.rng.choice(self.kit['boulders']), x, y)
        q = self.rng.choice(self.kit['rocks']); c = {(x + a, y + b) for a in (0, 1) for b in (0, 1)}
        if any(not (0 <= a < self.W and 0 <= b < self.H) or self.level(a, b)[1] != 'ground' for a, b in c) or len({self.level(*v)[0] for v in c}) > 1 or not self.clear(c) or c & (self.ways | self.wear): return False
        self.claim(c, 'prop')
        for a in (0, 1):
            for b in (0, 1): self.cells[0][y + b][x + a] = self.words(0, q[0] + a, q[1] + b)
        return True

    def emptiest(self):
        size = {}; best = (0, 0, 0); busy = set(self.taken) | self.wear | getattr(self, '_skip', set())
        for y in range(self.H):
            for x in range(self.W):
                if (x, y) in busy or self.level(x, y)[1] == 'face': continue
                size[(x, y)] = 1 + min(size.get((x - 1, y), 0), size.get((x, y - 1), 0), size.get((x - 1, y - 1), 0))
                if size[(x, y)] > best[0]: best = (size[(x, y)], x, y)
        return best

    # ---- 8 people
    def populate(self):
        r = self.rng; want = round(self.p['people'] * len(self.built))
        def stand(x, y, role, face, why, gap=2):
            for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (1, 1), (-1, 1), (2, 0), (-2, 0)):
                c = (x + dx, y + dy)
                if not (1 <= c[0] < self.W - 1 and 1 <= c[1] < self.H) or self.walk(*c) in (None, 'stair') or any(abs(c[0] - d['at'][0]) < 2 and 0 <= c[1] - d['at'][1] < 2 for d in self.doors): continue
                if any(abs(c[0] - p['at'][0]) + abs(c[1] - p['at'][1]) < gap for p in self.people) or (self.taken.get(c) == 'crown'): continue
                if c in self.ways and not self.room(c): continue
                self.people.append(dict(role=role, at=list(c), face=face, why=why)); return c
        jobs = []; wx, wy = self.well_at; ex, ey = self.entry
        jobs.append(lambda: stand(wx - 1, wy + 1, 'elder', 'EAST', 'resting by the well'))
        jobs.append(lambda: stand(ex + 2, ey - 3, 'guard', 'SOUTH', 'watching the way in'))
        def talk():
            d = r.choice([d for d in self.doors if d['kind'] == 'house']); c = stand(d['at'][0] + 2, d['at'][1], 'neighbour', 'EAST', 'talking beside a house')
            if c: stand(c[0] + 1, c[1], 'neighbour', 'WEST', 'talking beside a house', 1)
        jobs.append(talk)
        for d in self.doors:
            if d['kind'] == 'inn': jobs.append(lambda d=d: stand(d['at'][0] - 3, d['at'][1] + 1, 'traveller', 'NORTH', 'arriving at the inn'))
            if d['kind'] in ('shop', 'herbalist'): jobs.append(lambda d=d: stand(d['at'][0] + 2, d['at'][1], 'merchant', 'WEST', f'minding the {d["kind"]}'))
        jobs.append(lambda: stand(self.centre[0] + 1, self.centre[1] + 2, 'child', 'WEST', 'playing on the green'))
        jobs.append(lambda: stand(self.centre[0] + 4, self.centre[1] + 1, 'child', 'WEST', 'playing on the green'))
        for d in [d for d in self.doors if d['kind'] == 'house'][1:]: jobs.append(lambda d=d: stand(d['at'][0] - 2, d['at'][1], 'resident', 'NORTH', 'at work in the yard'))
        for j in jobs:
            if len(self.people) >= want: break
            j()

    def room(self, c): return sum(self.walk(c[0] + a, c[1]) not in (None,) and 0 <= c[0] + a < self.W for a in (-2, -1, 1, 2)) >= 3


def render(v):
    comp = v.comp; pal = [c for row in comp._filled() for c in row]; im = Image.new('RGBA', (v.W * 16, v.H * 16), (0, 0, 0, 255)); tiles = {}
    def tile(e):
        if e not in tiles:
            t = comp.tiles[e & 1023]; o = Image.new('RGBA', (8, 8)); o.putdata([(*pal[(e >> 12) * 16 + c], 255) if c else (0, 0, 0, 0) for j in range(8) for i in range(8) for c in (t[(7 - j if e & 2048 else j) * 8 + (7 - i if e & 1024 else i)],)]); tiles[e] = o
        return tiles[e]
    for li in range(3):
        o = Image.new('RGBA', im.size)
        for y in range(v.H):
            for x in range(v.W):
                for k, e in enumerate(v.cells[li][y][x]):
                    if e: o.paste(tile(comp.final_word(e)), (x * 16 + k % 2 * 8, y * 16 + k // 2 * 8))
        im.alpha_composite(o)
    return im.convert('RGB')


def with_people(v, im):
    """The same picture with a figure at every placed person (stand-in native field sprites, for judging positions)."""
    figures = {}
    d = ImageDraw.Draw(im)
    for p in v.people:
        x, y = p['at']; X, Y = x * 16 + 8, y * 16 + 12; child = p['role'] == 'child'; h = 15 if child else 22
        c = dict(elder=(120, 120, 220), guard=(200, 60, 60), merchant=(230, 170, 40), traveller=(90, 190, 190), child=(240, 120, 190)).get(p['role'], (90, 140, 70))
        d.ellipse((X - 7, Y - 2, X + 7, Y + 3), fill=(90, 130, 20)); d.rectangle((X - 5, Y - h + 8, X + 5, Y), fill=c, outline=(20, 20, 30)); d.ellipse((X - 5, Y - h - 2, X + 5, Y - h + 8), fill=(250, 210, 170), outline=(20, 20, 30))
        e = dict(EAST=3, WEST=-3).get(p['face'], 0)
        if p['face'] != 'NORTH': d.point([(X + e - 1, Y - h + 3), (X + e + 1, Y - h + 3)], fill=(20, 20, 30))
        else: d.pieslice((X - 5, Y - h - 2, X + 5, Y - h + 8), 160, 380, fill=(110, 70, 40))
    return im


# ---- the game's own files
def native(v):
    """(map object for the movement model, {(x, ground row): shape}, blocked ground cells). Ground at height h is drawn h/2 rows up."""
    import core
    shape, blocked = {}, set(); solid = v.solid()
    for y in range(v.H):
        for x in range(v.W):
            h, kind = v.level(x, y)
            if kind != 'ground': continue
            c = (x, y + h // 2); shape[c] = (0, h, 0, 0)
            if (x, y) in solid: blocked.add(c)
    for x, k, t in v.stairs:
        hi = (v.n - 1 - k) * STEP; lo = hi - STEP
        for i in (0, 1):
            for j, (a, b) in enumerate(((4, 3), (3, 1), (1, 0))): c = (x + i, t - 1 + hi // 2 - 1 + j); shape[c] = (2, lo + a, lo + b, 0); blocked.discard(c)
    rows = v.H + (v.n - 1) * STEP // 2
    event = {(d['at'][0], d['at'][1] - 1 + v.level(*d['at'])[0] // 2): 2 + n for n, d in enumerate(v.doors)}; event.update({(v.entry[0] + i, v.entry[1]): 1 for i in (0, 1) if (v.entry[0] + i, v.entry[1]) not in blocked})
    for c, e in event.items(): shape.setdefault(c, (0, v.level(c[0], min(v.H - 1, c[1]))[0], 0, 0)); blocked.discard(c)
    for d in v.doors:                                                  # the sill stands at the height of the ground before it
        h = v.level(*d['at'])[0]; shape[(d['at'][0], d['at'][1] - 1 + h // 2)] = (0, h, 0, 0)
    shapes = [(0, 0, 0, 0)]; cells = [(0, 255, 0)] * (128 * 128)
    for (x, g), s in shape.items():
        if s not in shapes: shapes.append(s)
        if 0 <= g < 128: cells[g * 128 + x] = (0, 255 if (x, g) in blocked else event.get((x, g), 0), shapes.index(s))
    m = core.Map.__new__(core.Map); m.cells = cells; m.label = v.spec['id']; m.terrain = terrain; m.viewer = viewer; m.lookup = mapfab.project().terrain_tables()
    m.d = dict(cells=cells, shapes=[list(s) for s in shapes], header=[0, 0, 2 * v.W, 2 * v.H, 3, 2, 1, 0, 2, 2, 0, 0], layers=[[0, 0, 16, 16, 0, 0, 255, 255]] * 3); m.gx0 = m.gz0 = 0; m.gx1, m.gz1 = v.W, v.H; m._art = None
    return m, shape, blocked, event


def write(v, out):
    """The map folder as the game builds it: art, grid, shapes. Registration, doors' far sides and scripts stay with integrate.py."""
    out.mkdir(parents=True, exist_ok=True); v.comp.write(out); m, *_ = native(v); table = [(0, 0, 0, 0)]; index = {table[0]: 0}; layers = []; H = m.gz1
    for li in range(3):
        layer = []
        for y in range(H):
            for x in range(v.W):
                w = tuple(v.comp.final_word(e) for e in v.cells[li][y][x]) if y < v.H else (0, 0, 0, 0)
                if w not in index: index[w] = len(table); table.append(w)
                _, b, s = m.cells[y * 128 + x] if li == 0 else (0, 0, 0); layer.append((index[w] | (0x8000 if li == 0 else 0), b, s))
        layers.append(layer)
    if len(table) > 1024: raise LimitError(f'{len(table)} metatiles')
    (out / 'map.txt').write_text(mapfab.grid_text(SimpleNamespace(W=v.W, H=H, layers=layers), (0, 255, 0)))
    (out / 'metatiles.tsv').write_text(mapfab.table_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16', table, True))
    (out / 'shapes.tsv').write_text(mapfab.table_text('shape:u8\theight0:u8\theight1:u8\theight2:u8', [tuple(s) for s in m.d['shapes']], False))
    return dict(metatiles=len(table), shapes=len(m.d['shapes']), rows=H)


def ambient(v, name, prefix):
    """A spec for atmosphere/ambient.py: smoke from lived-in chimneys, fireflies by the great tree and the fields, ripples below the falls."""
    em = []; im = render(v); foot = lambda x, y: y * 16 + 8 + v.level(min(v.W - 1, x), min(v.H - 1, y))[0] * 8; used = Counter()
    def add(kind, X, Y, gx, gy, **more):
        z = min(foot(gx, gy), Y + 160); used[kind] += 1; em.append(dict(id=f'{kind}-{used[kind]}', kind=kind, at=[X, z], lift=z - Y, **more))
    if v.p['people'] and not v.kit.get('flat_roofs'):
        for n, x, y, w, h in sorted(v.built, key=lambda b: abs(b[1] - v.centre[0]) + abs(b[2] - v.centre[1])):
            white = [(a, b) for b in range(y * 16, y * 16 + 32) for a in range(x * 16, (x + w) * 16) if min(im.getpixel((a, b))) >= 176]
            if white and used['smoke'] < 4: top = min(b for _, b in white); row = [a for a, b in white if b < top + 6]; add('smoke', sum(row) // len(row), max(8, top), x + w // 2, y + h)
    if v.great_at: gx, gy = v.great_at; add('firefly', gx * 16 + 40, gy * 16 + 66, gx + 2, gy + 4, spread=[-28, 0, 30])
    for f in v.fields[:1]: x, y, w, h = f['at']; add('firefly', x * 16 + w * 8, y * 16 + h * 8, x, y + h - 1, spread=[-20, 0, 24])
    for x, t in v.falls[:8 - len(em)] if v.water else (): add('ripple', x * 16 + 24, t * 16 + 64, x, t + 4, spread=[-10, 0, 10])
    return dict(map=name, prefix=prefix, policy='outdoor', note='Placed by settlement.py; needs the author\'s eye, and a native run for load.', emitters=em[:8])


def versus_originals(v):
    """composition_bench's numbers for this village, and those that fall outside every original town. Advisory, like the bench."""
    import composition_bench as bench
    m, *_ = native(v); im = render(v)
    if m.gz1 > v.H: c = Image.new('RGB', (im.width, m.gz1 * 16)); c.paste(im, (0, 0)); im = c
    m._art = im; m.x0 = m.z0 = 0; m.x1, m.z1 = m.gx1 * 16, m.gz1 * 16
    return bench.analyse(m, [(v.entry[0], v.entry[1])])[0]


def walked(v):
    """What the game's own movement rules reach from the gate: (cells, doors and people nobody can get to)."""
    import sim
    m, *_ = native(v); foot = lambda c: (c[0], c[1] + v.level(*c)[0] // 2); seen, _ = sim.reach(m, [foot(v.entry)])
    return seen, [d for d in v.doors if foot(d['at']) not in seen] + [p for p in v.people if not any((foot(p['at'])[0] + a, foot(p['at'])[1] + b) in seen for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1)))]


def covered(v):
    """Walkable cells whose own picture is on the front layer: a person standing there would vanish (Nythera's stairs, December 15)."""
    return sorted((x, y) for y in range(v.H) for x in range(v.W) if v.walk(x, y) is not None and v.taken.get((x, y)) not in ('crown', 'wood', 'great tree', 'house', 'plot') and any(v.cells[2][y][x]))


def measure(v):
    """What the brief asks a reviewer to look for, as numbers. Lower is better for all but houses and looks."""
    W, H = v.W, v.H; busy = set(v.taken) | v.wear | {(x, y) for x in range(W) for y in range(H) if v.level(x, y)[1] == 'face'}
    f = sorted(v.fronts); gaps = [b[0] - a[0] for a, b in zip(f, f[1:])]; cams = [(x, y) for x in range(0, W - 14, 3) for y in range(0, H - 9, 2)]
    bare = [1 - sum((a, b) in busy for a in range(x, x + 15) for b in range(y, y + 10)) / 150 for x, y in cams]
    runs = 0
    for line in v.lines:
        k = 1
        for a, b, c in zip(line, line[1:], line[2:]): k = k + 1 if (b[0] - a[0], b[1] - a[1]) == (c[0] - b[0], c[1] - b[1]) else 1; runs = max(runs, k)
    row = lambda i: sum(abs(a[i] - b[i]) < 1 for n, a in enumerate(v.fronts) for b in v.fronts[n + 1:])
    return dict(houses=len(v.built), plots=len(getattr(v, 'fields', [])), same_row=row(1), same_column=row(0), even_gaps=sum(abs(a - b) < 1 for a, b in zip(gaps, gaps[1:])),
                bare_screen=round(max(bare), 2), bare_mean=round(sum(bare) / len(bare), 2), longest_straight=runs, kinds=len({b[0] for b in v.built}), behind=sum((a, b) in v.ways for _, x, y, w, h in v.built for a in range(x, x + w) for b in range(y - 2, y + 2)), merged=v.comp.report()['colour_merge_steps'], people=len(v.people))


def score(m, want): return 9 * min(m['houses'], want) + 4 * m['plots'] + 3 * m['kinds'] - 5 * m['same_row'] - 3 * m['same_column'] - 2 * m['even_gaps'] - 2 * m['behind'] - 12 * max(0, m['merged'] - 2) - 2 * m['merged'] - 60 * max(0, m['bare_screen'] - .55) - 30 * m['bare_mean'] - .8 * max(0, m['longest_straight'] - 8) + m['people']


def best(spec, tries=60, first=0, keep=1):
    """Try many pieces of land and keep the villages that answer the brief best; a bad site is refused, never patched."""
    out = []; lost = Counter(); want = max(3, round(dict(PROFILES[spec['profile']], **spec.get('tune', {}))['houses'] * spec['size'][0] * spec['size'][1] / 1000))
    for s in range(first, first + tries):
        try: v = Village(spec, s)
        except (ValueError, LimitError) as e: lost[str(e).split(':')[0][:40]] += 1; continue
        if walked(v)[1] or covered(v): lost['fails the walking rules'] += 1; continue
        m = measure(v); out.append((score(m, want), -s, v, m))
    out.sort(key=lambda q: q[:2], reverse=True); return out[:keep], lost


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--best', type=int, default=0, metavar='N', help='try N sites from the seed on and keep the best'); ap.add_argument('--map', action='store_true', help='also write the map folder (in --out, never in games/)')
    ap.add_argument('spec', type=Path); ap.add_argument('--out', type=Path, required=True); ap.add_argument('--seed', type=int); a = ap.parse_args(argv)
    spec = json.loads(a.spec.read_text())
    games = (mapfab.ROOT / 'games').resolve()
    output = a.out.resolve()
    if output == games or games in output.parents:
        raise SystemExit('--out is for candidates; a village enters the game through integrate.py')
    if a.best < 0:
        raise SystemExit('--best must be nonnegative')
    if a.best:
        got, lost = best(spec, a.best, a.seed or 0)
        if not got: raise SystemExit(f'no site worked: {dict(lost)}')
        v = got[0][2]
    else:
        try:
            v = Village(spec, a.seed)
        except (ValueError, LimitError) as exc:
            raise SystemExit(f'candidate refused: {exc}') from exc
        if walked(v)[1] or covered(v):
            raise SystemExit('candidate refused: fails the walking or layer rules')
    a.out.mkdir(parents=True, exist_ok=True); im = render(v); im.save(a.out / 'preview.png'); with_people(v, im.copy()).save(a.out / 'people.png')
    if a.map: print(json.dumps(write(v, a.out / 'map')))
    pre = ''.join(q.capitalize() for q in v.spec['id'].split('_')); (a.out / 'ambient.json').write_text(json.dumps(ambient(v, v.spec['id'], pre), indent=1) + '\n')
    rep = v.comp.report(); print(json.dumps(dict(seed=v.seed, unreached=len(walked(v)[1]), **measure(v), doors=len(v.doors), tiles=rep['tiles'], rows=rep['palette_rows'], notes=v.notes)))
    (a.out / 'plan.json').write_text(json.dumps(dict(spec=spec, seed=v.seed, doors=v.doors, people=v.people, yards=v.yards, stairs=v.stairs, entry=v.entry, notes=v.notes, evidence='STATIC'), indent=1) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
