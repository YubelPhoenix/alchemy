#!/usr/bin/env python3
"""Eldermere, December 2026: new land round the existing town, approved by the author as a picture on December 16.

Buildings, stairs, doors, fields, well and yard keep their cells; the map only grows, east and south, so no coordinate changes.
It reads the town's buildings and collision from the R562 map folder: to run it again, check that version of
games/tbs/src/map/fab_eldermere out first.

    eldermere_land.py --out DIR     preview.png, map/ (the game's files), settle.inc (old saves), report.json
"""
import argparse, math, random, sys
from pathlib import Path
from types import SimpleNamespace
import mapfab, settlement as st
sys.path.insert(0, str(mapfab.ROOT / 'tools/qa/collision'))

W, H = 55, 37
NOW = 'fab_eldermere'
LEDGE = '....rr.....l..r........rr......ll.....ll.........l.....'        # one letter per column: flat, down-right, up-right
TOP = 16                                      # the ledge's top row at the west edge
KEEP = dict(                                  # name: (rectangle of the present map, door column offset)
    farm_west=((7, 7, 4, 7), 2), farm_middle=((14, 8, 4, 7), 2), farm_east=((22, 7, 6, 6), 3), inn=((11, 20, 7, 7), 5), shop=((23, 22, 5, 7), 2), house=((35, 21, 5, 6), 2))
EXTRA = [(13, 14, 1, 1), (30, 14, 2, 1), (20, 21, 2, 2), (16, 27, 1, 1), (37, 27, 1, 1)]           # barrel, grain yard, well, two door stones
DOORS = [(9, 15), (16, 16), (25, 14), (16, 28), (24, 29), (37, 28)]                                # the cell in front of each door, as drawn
FIELDS = [(2, 8, 4, 6), (30, 7, 5, 7), (36, 6, 4, 6)]; MILL = (48, 23, 5, 5)
STAIRS = (8, 20, 35); STREAM = 43; DECK = 30
PEOPLE = [(33, 14, 'elder'), (12, 14, 'neighbour'), (18, 31, 'neighbour'), (3, 31, 'neighbour'), (29, 30, 'neighbour'), (33, 30, 'neighbour')]


class Land(st.Village):
    def __init__(self, seed=0):
        self.spec = dict(id='eldermere_land', profile='farming', stream=True); self.seed = seed; self.p = dict(st.PROFILES['farming'], worn=.9, wood=1.0); self.W, self.H = W, H; self.rng = random.Random(f'land:{seed}'); self.kit = st.BILIBIN
        g = lambda m, ref: SimpleNamespace(ref=ref, dir='tbs/' + m, d=mapfab.Source.get(m).d, cell=mapfab.Source.get(m).cell)
        self.src = g('map_031', 'kit'); self.alt = g('map_031', 'kit_stairs'); self.rail = g('map_037', 'kit_fence'); self.vale = g('map_002', 'kit_stream'); self.now = g(NOW, 'now'); s = mapfab.Source.get('map_031'); self.sw, self.sh = s.W, s.H
        self.comp = st.Composite(); self.turf(); z = (0, 0, 0, 0); self.cells = [[[z] * W for _ in range(H)] for _ in range(3)]
        self.taken = {}; self.paths = set(); self.people = []; self.doors = []; self.notes = []; self.keep = set(); self.water = set(); self.bridges = []; self.far = []; self.fields = []; self.hill = []; self.great_at = None; self.n = 2
        self.centre = (20, 28); self.entry = (1, 30); self.well_at = (20, 21); self.built = [(k, *r) for k, (r, _) in KEEP.items()]; self.fronts = [(x, y - 1) for x, y in DOORS]
        e = {}; top = TOP
        for x, c in enumerate(LEDGE[:W].ljust(W, '.')):
            if c == 'l': top -= 1
            e[x] = (top, '' if c == '.' else c)
            if c == 'r': top += 1
        self.edge = [e]; self.stairs = [(x, 0, e[x][0]) for x in STAIRS]; assert all(e[x + i] == (18, '') for x in STAIRS for i in (-1, 0, 1, 2)), [e[x] for x in STAIRS]
        for x, y, w, h in [r for r, _ in KEEP.values()]: self.claim({(a, b) for a in range(x, x + w) for b in range(y, y + h)}, 'house')
        for x, y, w, h in EXTRA[:3]: self.claim({(a, b) for a in range(x, x + w) for b in range(y, y + h)}, 'prop')
        for x, y in DOORS:
            self.keep |= {(x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)}
            for b in (-1, 0): self.taken.pop((x, y + b), None)
        self.doors = [dict(kind='house', building=k, at=list(d)) for k, d in zip(KEEP, DOORS)]
        self.river(); self.forest(); self.worn(); self.ground(); self.tilled(); keep, self.stairs = self.stairs, []; self.draw_land(); self.stairs = keep; self.draw_stream(); self.woods(); self.town(); self.dress(); self.comp.finalize()

    def worn(self):
        super().worn()
        def way(*pts):
            out = [pts[0]]
            for (a, b), (c, d) in zip(pts, pts[1:]):
                n = max(abs(c - a), abs(d - b)); out += [(round(a + (c - a) * k / n), round(b + (d - b) * k / n)) for k in range(1, n + 1)]
            self.lines.append(out); self.ways |= set(out); self.paths |= set(out)
        way((0, 30), (5, 31), (10, 30), (16, 31), (22, 30)); way((30, 30), (36, 30), (41, 30)); way((47, 30), (49, 29), (50, 28)); way((35, 17), (35, 15), (33, 15))      # south lane, east road, mill field, field path

    def river(self):
        t = self.edge[0][STREAM][0]; pool = set(range(2 * t + 4, 2 * t + 9))
        def left(v):
            if v < t - 3: return STREAM + 1.6 * math.sin((t - 3 - v) / 4.2)
            if v < t + 5: return STREAM
            if v < 27: return STREAM + .9 * math.sin((v - t - 5) / (27 - t - 5) * math.pi)
            return STREAM if v < 33 else STREAM - .5 * (v - 33)
        self.bed = lambda u, v: left(v) - (round(2 * v) in pool) <= u <= left(v) + 3 + (round(2 * v) in pool); self.falls = [(STREAM, t)]
        self.water = {(a, b) for a in range(W) for b in range(H) if sum(self.bed(a + i / 4, b + j / 2) for i in (1, 2, 3) for j in (0, 1, 2)) > 2}; self.claim(self.water, 'water')
        x, y = STREAM - 3, DECK - 2; self.bridges = [(x, y)]; self.claim({(x + a, y + b) for a in range(9) for b in (1, 3)} | {(x, y), (x + 8, y)}, 'prop')
        for a in range(1, 8): self.taken[(x + a, y + 2)] = 'deck'
        self.keep |= {(x + a, y + b) for a in range(-1, 10) for b in range(1, 4)} | {(a + i, b) for a, b in self.water for i in (-1, 1)}; self.far = [(x + 9, y + 2)]

    def forest(self):
        ph = [self.rng.uniform(0, 6.3) for _ in range(6)]; wave = lambda t, k: .9 * math.sin(t / 2.9 + ph[k]) + .7 * math.sin(t / 1.7 + ph[k + 1]); self.wood = set()
        for y in range(H):
            for x in range(W):
                up = self.level(x, y) == (4, 'ground')
                if y < 3 + wave(x, 0) or y > 33.4 + .6 * wave(x, 2) or (x < .6 + .6 * wave(y, 1) and not 27 < y < 33) or x > W - 2.2 - wave(y, 3) or (up and x > STREAM + 5 + wave(y, 4)): self.wood.add((x, y))
        for x, y, w, h in FIELDS + [MILL]: self.wood -= {(a, b) for a in range(x - 1, x + w + 1) for b in range(y - 1, y + h + 1)}
        self.wood -= self.keep | self.water; self.wood -= {c for c in self.wood if c in self.taken}; self.claim(self.wood, 'wood')
        for f in FIELDS + [MILL]: self.claim({(a, b) for a in range(f[0], f[0] + f[2]) for b in range(f[1], f[1] + f[3])}, 'field')

    def tilled(self):
        """The town's own furrows, with a worn, rounded edge instead of a ruled one."""
        s = self.src; self.src = self.now; soil = self.flatpx(32, 9); self.src = s
        f = self.lattice(lambda u, v: any(x <= u <= x + w and y <= v <= y + h and not (u in (x, x + w) and v in (y, y + h)) for x, y, w, h in FIELDS + [MILL]))
        for b in range(H):
            for a in range(W):
                q = self.blend(f, soil, (96, 72, 32), a, b)
                if q: self.cells[0][b][a] = q
        self._blend = {}

    def town(self):
        for x in STAIRS:
            for a in (0, 1):
                for b in range(16, 20): self.cells[0][b][x + a] = self.words(0, x + a, b, self.now)
        for x, y, w, h in [r for r, _ in KEEP.values()] + EXTRA:
            for b in range(h):
                for a in range(w):
                    if (x + a) == 27 and 22 <= y + b < 27: continue                      # slivers beside the shop
                    for l in (1, 2): self.over(x + a, y + b, self.words(l, x + a, y + b, self.now), l)

    def dress(self):
        K, r = self.kit, self.rng
        for t, x, y in [(1, 28, 22), (0, 32, 24), (0, 2, 21), (1, 4, 22), (0, 12, 3), (1, 19, 5), (0, 28, 4), (1, 40, 20), (0, 47, 17), (1, 30, 33), (1, 5, 3), (0, 8, 2), (1, 15, 3), (0, 24, 2), (0, 34, 2), (1, 37, 1), (1, 40, 6), (0, 29, 17)]: self.tree(K['small_trees'][t], x, y)
        for x, y in [(6, 24), (30, 21), (27, 5), (12, 10), (20, 11), (34, 27), (41, 25), (47, 30), (52, 29)]: self.put(r.choice(K['bushes']), x, y)
        for x, y in [(19, 8), (12, 12), (6, 25), (30, 27), (28, 10), (40, 13), (40, 24), (49, 20), (21, 33), (9, 33)]: self.patch(x, y, 6)
        for x, y in [(39, 18), (22, 20), (10, 20)]: self.rock(x, y)


# ---- the game's own files
OLD_REACH = [(1, 30)]
EVENTS = {(9, 16): 2, (16, 17): 3, (25, 15): 4, (16, 27): 5, (23, 28): 6, (24, 28): 6, (37, 27): 7}         # ground cells, as before
ANCHORS = [(1, 30), (9, 17), (16, 18), (25, 16), (16, 28), (24, 29), (37, 28)]


def ground(v):
    """(shapes, {(x, ground row): (behaviour, shape)}): collision from the picture's own layout; stairs and door cells as they were."""
    old = mapfab.Source.get(NOW); out = {}; solid = v.solid()
    for y in range(H):
        for x in range(W):
            h, kind = v.level(x, y)
            if kind != 'ground': continue
            edge = h and v.level(x, min(H - 1, y + 1))[1] == 'face'                                    # nobody stands on the lip
            out[(x, y + h // 2)] = (255 if edge or (x, y) in solid or x in (0, W - 1) and (x, y) != (0, 30) or y in (0, H - 1) else 0, (0, h, 0, 0))
    out[(0, 30)] = (255, (0, 0, 0, 0))                                                                 # the west road is still closed: no public entrance yet
    for (x0, y0, w, h) in [r for r, _ in KEEP.values()]:                                                 # a building is as solid as it was, roof and all
        up = v.level(x0, min(y0 + h - 1, H - 1))[0] // 2
        for x in range(x0 - 1, x0 + w + 1):
            for g in range(y0 + up, y0 + h + up):
                if (x, g) in out and old.cell(0, x, g)[1] in (255, 253): out[(x, g)] = (255, out[(x, g)][1])
    for sx in STAIRS:
        for g in range(17, 21):
            for x in (sx, sx + 1): b, s = old.cell(0, x, g)[1:]; out[(x, g)] = (b, tuple(old.d['shapes'][s]))
    for c, i in EVENTS.items(): out[c] = (i, (0, 4 if c[1] < 19 else 0, 0, 0))
    return out


def as_map(cells, w, h, label):
    """The same cells as the movement model wants them."""
    import core
    shapes = [(0, 0, 0, 0)]; grid = [(0, 255, 0)] * (128 * 128)
    for (x, y), (b, s) in cells.items():
        if s not in shapes: shapes.append(s)
        grid[y * 128 + x] = (0, b, shapes.index(s))
    m = core.Map.__new__(core.Map); m.cells = grid; m.label = label; m.terrain = st.terrain; m.viewer = st.viewer; m.lookup = mapfab.project().terrain_tables()
    m.d = dict(cells=grid, shapes=[list(s) for s in shapes], header=[0, 0, 2 * w, 2 * h, 3, 2, 1, 1, 1, 1, 0, 0], layers=[[0, 0, 16, 16, 0, 0, 255, 255]] * 3); m.gx0 = m.gz0 = 0; m.gx1, m.gz1 = w, h; m._art = None
    return m


def before():
    s = mapfab.Source.get(NOW); return as_map({(x, y): (s.cell(0, x, y)[1], tuple(s.d['shapes'][s.cell(0, x, y)[2]])) for x in range(s.W) for y in range(s.H)}, s.W, s.H, 'before')


def settled(v):
    """Cells a save made in the old town may hold that are now solid, shut off, or at another height."""
    import sim
    a, b = before(), as_map(ground(v), W, H, 'after'); was, _ = sim.reach(a, OLD_REACH); now, _ = sim.reach(b, OLD_REACH); moved = set()
    for c in was:
        x, z = c[0] * 16 + 8, c[1] * 16 + 8
        if c not in now or sim.ground_at(a, x, z) != sim.ground_at(b, x, z): moved.add(c)
    return was, now, moved


def settle_inc(moved):
    rows = sorted({y for _, y in moved}); first, last = rows[0], rows[-1]; w = 2
    body = ''.join('        { ' + ', '.join(f'0x{sum(1 << (x - 32 * k) for x, g in moved if g == y and x // 32 == k):08x}' for k in range(w)) + f' }}, /* row {y} */\n' for y in range(first, last + 1))
    return f"""/* Generated by tools/ashfall_devkit/map_factory/eldermere_land.py; do not edit.
 * The December 2026 land: a save made in the older town may stand where there is now a tree, the bent ledge or other ground.
 * Upper rows go to the farm road, lower rows to the square. R552's own repair runs first and is unchanged. */
static void Northroad_EldermereSettleLandPosition(void) {{
    static const u32 movedCells[][{w}] = {{
{body}    }};
    struct Actor *leader;
    s32 column, row;
    if (!GameFlag_Get(FLAG_KEEP_PARTY_POSITION))
        return;
    leader = Actor_Get(ACTOR_PARTY_LEADER);
    if (leader == NULL)
        return;
    column = leader->x.part.pixel >> 4;
    row = leader->z.part.pixel >> 4;
    if (column < 0 || column >= 42 || row < {first} || row > {last})
        return;
    if (!(movedCells[row - {first}][column >> 5] & (1u << (column & 31))))
        return;
    if (row < 19)
        Actor_SetPosition(ACTOR_PARTY_LEADER, PIXELS(column < 20 ? 184 : 472), PIXELS(280));
    else
        Actor_SetPosition(ACTOR_PARTY_LEADER, PIXELS(328), PIXELS(488));
    MapGrid_CenterOnFollowedPoint();
}}
"""


def write_native(v, out):
    out.mkdir(parents=True, exist_ok=True); v.comp.write(out); g = ground(v); shapes = [(0, 0, 0, 0)]; table = [(0, 0, 0, 0)]; index = {table[0]: 0}; layers = []
    for li in range(3):
        layer = []
        for y in range(H):
            for x in range(W):
                w = tuple(v.comp.final_word(e) for e in v.cells[li][y][x])
                if w not in index: index[w] = len(table); table.append(w)
                b, s = g.get((x, y), (255, (0, 0, 0, 0))) if li == 0 else (0, (0, 0, 0, 0))
                if s not in shapes: shapes.append(s)
                layer.append((index[w] | (0x8000 if li == 0 else 0), b, shapes.index(s)))
        layers.append(layer)
    assert len(table) <= 1024, len(table)
    (out / 'map.txt').write_text(mapfab.grid_text(SimpleNamespace(W=W, H=H, layers=layers), (0, 255, 0)))
    (out / 'metatiles.tsv').write_text(mapfab.table_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16', table, True))
    (out / 'shapes.tsv').write_text(mapfab.table_text('shape:u8\theight0:u8\theight1:u8\theight2:u8', shapes, False))
    primary = SimpleNamespace(dir='Eldermere art composite', d={'header': [0, 0, 2 * W, 2 * H, 3, 2, 1, 1, 1, 1, 0, 0], 'layers': [[0, 0, 16, 16, 0, 0, 255, 255]] * 3})
    (out / 'map.s').write_text(mapfab.map_asm(dict(id='eldermere', label='Eldermere', size=[W, H], composite=True), primary, {'ANIMATION': 'tileset_anims.tsv'}).replace('eldermere.json', 'eldermere_land.py'))
    return dict(metatiles=len(table), shapes=len(shapes))


def main():
    import json, sim
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('--out', type=Path, required=True); a = ap.parse_args(); v = Land(); a.out.mkdir(parents=True, exist_ok=True)
    st.render(v).save(a.out / 'preview.png'); r = write_native(v, a.out / 'map'); was, now, moved = settled(v); (a.out / 'settle.inc').write_text(settle_inc(moved)); c = v.comp.report()
    rep = dict(evidence='STATIC', **r, tiles=c['tiles'], palette_rows=c['palette_rows'], walkable_before=len(was), walkable_now=len(now), old_cells_repaired=len(moved), lost_anchors=[x for x in ANCHORS if x not in now])
    (a.out / 'report.json').write_text(json.dumps(rep, indent=1) + '\n'); print(json.dumps(rep))


if __name__ == '__main__': main()
