#!/usr/bin/env python3
"""Sunken Aqueduct, three rooms on two maps (layout approved by the author, December 15).

    three_rooms.py --out DIR      previews and report only
    three_rooms.py --install      also writes the two maps and scene/aqueduct_strips.inc

Gallery map: the Waterfall Hall, and below it the Tunnel that runs under its basins (several rooms on one map, as the original
Mercury Lighthouse keeps them, so no new scene or map row). Regulator map: the control room. Every cell is a whole native cell
of map_054..map_057, which share one art set with both Aqueduct maps, so water keeps its animation and nothing is redrawn.

A room is a grid of what each DRAWN cell is: F floor, P water, D dry basin (its first two rows are the face of the drop), W or V
wall, blank outside. Dry basins lie 32 px below the floor (shape height -4), and ground that low is drawn two rows further down,
so the party's ground cell for a basin floor is two rows above the picture of it. The mechanism's states are packed as strips.
"""
import argparse, json, sys
from pathlib import Path
HERE = Path(__file__).resolve(); FACTORY = HERE.parents[2]; ROOT = HERE.parents[5]
sys.path[:0] = [str(FACTORY), str(ROOT / 'tools/qa/collision')]
import mapfab, statepack, viewer  # noqa: E402
import random  # noqa: E402
from PIL import Image  # noqa: E402

A, B, C, E = 'map_054', 'map_055', 'map_056', 'map_057'
FLAT, LOW, RAISED, LOW_RAISED, FENCE = (0, 0, 0, 0), (0, 252, 0, 0), (0, 2, 0, 0), (0, 254, 0, 0), (0, 4, 0, 0)
CLIMB, WALL = 253, 255
WEST, OUTLET, EAST, INSPECT, NOTICE = 50, 51, 52, 53, 54          # the hall's and tunnel's examine targets, as gaol.c knows them
GAUGE, DRAIN, REWARD = 50, 51, 52                                # the control room's


class Room:
    def __init__(s, w, h, seed):
        s.w, s.h = w, h; s.g = [[' '] * w for _ in range(h)]; s.r = random.Random(seed); s.pin = {}; s.mark = {}; s.shut = set(); s.climbs = []; s.rail = {}

    def box(s, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): s.g[y][x] = c

    def at(s, x, y): return s.g[y][x] if 0 <= x < s.w and 0 <= y < s.h else ' '

    def stamp(s, ref, x0, y0, w, h, X, Y, solid=True):
        for j in range(h):
            for i in range(w):
                s.pin[(X + i, Y + j)] = (ref, x0 + i, y0 + j)
                if solid: s.shut.add((X + i, Y + j))

    def cascade(s, X, Y):
        """13 wide, 7 tall: a statue, two sheets of water round a pillar, a statue; then the grate that takes the water down."""
        for i, c in enumerate((4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 30, 31, 32)):
            s.stamp(E, c if i > 2 else c + 26, 33, 1, 4, X + i, Y); s.stamp(E, c, 37, 1, 3, X + i, Y + 4, solid=False)

    def mouth(s, x, y, wet=True):
        s.stamp(A, 31, 17, 3, 2, x, y)
        if wet: s.stamp(A, 50, 18, 1, 1, x + 1, y + 1); s.stamp(A, 50, 19, 1, 1, x + 1, y + 2)

    def upper_door(s, x, y, event): s.stamp(A, 35, 17, 3, 2, x, y); s.mark[(x + 1, y + 1)] = (event, FLAT); s.shut.discard((x + 1, y + 1))

    def low_door(s, x, y, event=None, level=LOW):
        """A doorway in a two-row face; its threshold is the face's lower row."""
        s.stamp(C, 8, 17, 3, 2, x, y)
        if event is not None:
            g = y + 1 - (2 if level == LOW else 0); s.mark[(x + 1, g)] = (event, level); s.shut.discard((x + 1, y + 1))

    def ladder(s, x, y):
        """From the floor edge above the face (drawn row y-1) to the basin floor at its foot."""
        s.stamp(C, 30, 17, 1, 2, x, y); s.climbs.append((x, y - 1))

    def pedestal(s, x, y, event): s.stamp(C, 5, 11, 1, 1, x, y); s.mark[(x, y)] = (event, RAISED); s.shut.discard((x, y))

    def picture(s, x, y):
        if (x, y) in s.pin: return s.pin[(x, y)]
        c, n, e, b, w = s.g[y][x], s.at(x, y - 1), s.at(x + 1, y), s.at(x, y + 1), s.at(x - 1, y); P = lambda q: q in 'PD'; R = random.Random(f'{x},{y}')
        if c == 'F':
            if P(b) and P(e): return A, 27, 21
            if P(b) and P(w): return A, 55, 21
            if P(n) and P(e): return A, 47, 25
            if P(n) and P(w): return A, 35, 25
            if P(b): return A, R.choice((56, 57)), 21
            if P(n): return A, R.randint(50, 55), 25
            if P(e): return A, 47, 19 + y % 2
            if P(w): return A, 35, 19 + y % 2
            if P(s.at(x + 1, y - 1)): return A, 47, 25
            if P(s.at(x - 1, y - 1)): return A, 35, 25
            return A, 45 + x % 2, 19 + y % 2
        if c == 'P': return (A, 49, 19) if n == 'W' else (A, R.randint(55, 57), 22) if n == 'F' else (B, R.randint(6, 12), R.randint(17, 18))
        if c == 'D':
            up = 1
            while s.at(x, y - up) == 'D': up += 1
            return (A, R.randint(30, 34), 18 + up) if up <= 2 else (A, R.randint(30, 32), 22)
        if c == 'W': return A, (28, 29, 30, 29)[x % 4], 18 if n == 'W' else 17
        if c == 'V': return C, 25 + x % 3, 8 if n == 'V' else 7
        S = lambda q: q != ' '
        for ok, src in ((S(e) and not S(w), (44, 20)), (S(w) and not S(e), (38, 20)), (S(n), (49, 26)), (S(b), (46, 16)), (S(s.at(x + 1, y + 1)), (44, 16)),
                        (S(s.at(x - 1, y + 1)), (38, 16)), (S(s.at(x + 1, y - 1)), (44, 26)), (S(s.at(x - 1, y - 1)), (38, 26))):
            if ok: return (A, *src)
        return A, 41, 20

    def ground(s):
        """(behaviour, shape) of every ground cell."""
        out = {(x, y): (WALL, FLAT) for y in range(s.h) for x in range(s.w)}
        for y in range(s.h):
            for x in range(s.w):
                if s.g[y][x] == 'F' and (x, y) not in s.shut: out[(x, y)] = (0, FLAT)
        for y in range(s.h):
            for x in range(s.w):
                if s.g[y][x] == 'D' and s.at(x, y - 1) == 'D' and s.at(x, y - 2) == 'D' and (x, y) not in s.shut: out[(x, y - 2)] = (0, LOW)
        for x, y in s.climbs: out[(x, y)] = (CLIMB, FLAT); out[(x, y + 1)] = (CLIMB, LOW)
        out.update(s.mark); return out


HALL = (36, 32); TUNNEL_AT = (0, 36); W, H = 36, 55
STONE = (5, 11 + TUNNEL_AT[1])                                   # where the stone stands; its socket is the next cell south


def gallery(state):
    """state 0 as found, 1 west basin dry, 2 outlet clear, 3 east basin dry. One map: the hall above, the tunnel below."""
    m = Room(W, H, 4); west, east = ('D' if state >= k else 'P' for k in (1, 3))
    m.box(2, 2, 33, 5, 'W'); m.box(15, 1, 20, 3, ' '); m.box(2, 6, 33, 28, 'F')
    m.box(4, 11, 13, 17, west); m.box(4, 18, 10, 20, west); m.box(6, 21, 7, 22, west)
    m.box(22, 11, 31, 14, east); m.box(25, 15, 31, 20, east); m.box(28, 21, 29, 22, east)
    m.box(2, 23, 33, 25, 'P'); m.box(0, 23, 1, 25, 'P'); m.box(16, 23, 19, 25, 'F'); m.box(17, 29, 18, 30, 'F')
    m.cascade(2, 2); m.cascade(21, 2); m.upper_door(16, 4, 2)
    m.stamp(C, 29, 12, 1, 3, 32, 26); m.stamp(C, 35, 11, 1, 1, 33, 26); m.stamp(C, 35, 14, 1, 1, 3, 27)
    m.pedestal(14, 19, WEST); m.pedestal(21, 16, EAST); m.pedestal(15, 27, NOTICE)
    m.mark[(17, 30)] = m.mark[(18, 30)] = (1, FLAT)
    if state >= 1: m.ladder(12, 11); m.low_door(5, 11, 3)
    if state >= 3: m.ladder(23, 11); m.low_door(28, 11, 5); m.stamp(C, 5, 11, 1, 1, 30, 17); m.mark[(30, 15)] = (INSPECT, LOW_RAISED)
    # --- the tunnel
    oy = TUNNEL_AT[1]; box = lambda x0, y0, x1, y1, c: m.box(x0, y0 + oy, x1, y1 + oy, c)
    box(2, 2, 33, 3, 'V'); box(2, 4, 33, 16, 'F'); box(14, 1, 21, 5, ' '); box(13, 6, 22, 7, 'W')
    box(0, 10, 33, 12, 'P'); box(9, 10, 11, 12, 'F'); box(25, 10, 27, 12, 'F'); box(2, 14, 5, 16, ' '); box(30, 14, 33, 16, ' ')
    m.mouth(16, 6 + oy, False); m.low_door(5, 2 + oy, 4, FLAT); m.low_door(28, 2 + oy, 6 if state >= 3 else None, FLAT)
    # The outlet: a stone stands in the one gap of a dam, and the channel beyond it is dry. Move slides it one cell along its
    # groove into the round socket, and the water runs. The groove is fenced on the overhead layer, which is where Move reads
    # its target's ground (event_commands/move.c), exactly as the original Mercury Lighthouse fences its statues.
    x, y = STONE; m.box(0, y - 1, x - 1, y + 1, 'P' if state >= 2 else 'D')
    for j in (-1, 0, 1):
        if j or state < 2: m.g[y + j][x] = 'F'; m.stamp(B, 9, 19, 1, 1, x, y + j, solid=False)
    m.stamp(C, 5, 11, 1, 1, x, y + 1); m.shut.add((x, y)); m.shut.add((x, y + 1))
    m.rail = {(x + i, y + j): FENCE for i in (-1, 0, 1) for j in (-1, 0, 1, 2)}; m.rail.update({(x, y): FLAT, (x, y + 1): FLAT})
    return m


def control(state):
    """state 0 the sump is under water, 1 the pressure is let go and its floor can be walked."""
    m = Room(22, 24, 3); sump = 'D' if state else 'P'
    m.box(2, 2, 19, 3, 'W'); m.box(2, 4, 19, 20, 'F'); m.box(10, 21, 11, 22, 'F'); m.box(2, 4, 7, 8, 'P'); m.box(14, 4, 19, 8, 'P')
    m.box(5, 11, 16, 17, sump); m.box(9, 11, 12, 13, 'F')
    m.mouth(3, 2); m.mouth(16, 2); m.stamp(C, 8, 7, 3, 2, 9, 2)
    m.pedestal(9, 12, GAUGE); m.pedestal(12, 12, DRAIN); m.mark[(10, 22)] = m.mark[(11, 22)] = (1, FLAT)
    if state: m.ladder(6, 11); m.ladder(15, 11); m.stamp(C, 8, 17, 3, 2, 9, 14); m.mark[(10, 13)] = (REWARD, LOW)
    return m


ENTRANCES = {'gallery': {1: (17, 29, 'NORTH'), 2: (17, 6, 'SOUTH'), 3: (6, 4 + TUNNEL_AT[1], 'SOUTH'), 4: (6, 11, 'SOUTH'), 5: (29, 4 + TUNNEL_AT[1], 'SOUTH'), 6: (29, 11, 'SOUTH')},
             'control': {1: (10, 21, 'NORTH')}}


class Tables:
    def __init__(s): s.mt = []; s.ix = {}; s.shapes = [FLAT, LOW, RAISED, LOW_RAISED, FENCE]; s.src = {r: mapfab.Source.get(r) for r in (A, B, C, E)}

    def word(s, ref, li, x, y):
        src = s.src[ref]; row = tuple(src.d['mt'][src.cell(li, x, y)[0] & 4095])
        if row not in s.ix: s.ix[row] = len(s.mt); s.mt.append(row)
        return s.ix[row] | (src.cell(li, x, y)[0] & ~4095)

    def layers(s, m):
        g = m.ground(); out = [[], [], []]
        for y in range(m.h):
            for x in range(m.w):
                ref, sx, sy = m.picture(x, y); b, sh = g[(x, y)]
                for li in range(3): out[li].append((s.word(ref, li, sx, sy), *((b, s.shapes.index(sh)) if li == 0 else (0, s.shapes.index(m.rail.get((x, y), FLAT)) if li == 2 else 0))))
        return out


def render(m):
    im = Image.new('RGB', (m.w * 16, m.h * 16)); cache = {}
    for y in range(m.h):
        for x in range(m.w):
            ref, sx, sy = m.picture(x, y)
            if ref not in cache: cache[ref] = native(ref)
            im.paste(cache[ref].crop((sx * 16, sy * 16, sx * 16 + 16, sy * 16 + 16)), (x * 16, y * 16))
    return im


_ART = {}


def native(ref):
    if ref not in _ART:
        import core
        p = mapfab.project(); row = next(r for r, v in p.rows.items() if v[0].endswith(ref[-3:])) if isinstance(p.rows, dict) else next(i for i, v in enumerate(p.rows) if v[0] == 'Field_Map' + ref[-3:])
        m = core.Map.__new__(core.Map); import terrain
        m.viewer, m.terrain, m.P, m.row, m.label = viewer, terrain, p, row, p.rows[row][0]; m.d = p.load(row); m.cells = m.d['cells']; m._art = None
        m.x0, m.z0, m.x1, m.z1 = terrain.bounds(m.d); m.gx0 = m.gz0 = 0; m.gx1, m.gz1 = m.x1 // 16, m.z1 // 16; m.lookup = p.terrain_tables(); _ART[ref] = m.artwork().convert('RGB')
    return _ART[ref]


def build():
    out = {}
    for name, rooms in (('gallery', [gallery(k) for k in range(4)]), ('control', [control(k) for k in range(2)])):
        t = Tables(); states = [t.layers(m) for m in rooms]; w, h = rooms[0].w, rooms[0].h
        spare, strips = statepack.pack(states, w, h); bad = statepack.verify(states, spare, strips, w, h)
        if bad: raise ValueError(bad)
        out[name] = dict(rooms=rooms, states=states, tables=t, spare=spare, strips=strips, W=w, H=h)
    return out


FOLDER = {'gallery': 'map_editor_aqueductgallery', 'control': 'map_editor_aqueductregulator'}


def install(b):
    import re
    void = None
    for name, r in b.items():
        d = ROOT / 'games/tbs/src/map' / FOLDER[name]; t = r['tables']
        fill = (t.word(A, 0, 41, 20), WALL, 0)
        (d / 'map.txt').write_text(statepack.grid_text(r['states'][0], r['spare'], r['W'], r['H'], fill))
        (d / 'metatiles.tsv').write_text(mapfab.table_text((d / 'metatiles.tsv').read_text().splitlines()[0], t.mt, True))
        (d / 'shapes.tsv').write_text(mapfab.table_text((d / 'shapes.tsv').read_text().splitlines()[0], t.shapes, False))
        s = (d / 'map.s').read_text(); w, h = 2 * r['W'], 2 * r['H']
        s = re.sub(r'map_header 0, 0, \d+, \d+,', f'map_header 0, 0, {w}, {h},', s, count=1)
        n = iter([(0, 0), (w, 0), (0, h)]); s = re.sub(r'map_layer \d+, \d+,', lambda _: 'map_layer %d, %d,' % next(n), s)
        (d / 'map.s').write_text(s)
    tables = statepack.strips_c(['sAqueductWest', 'sAqueductOutlet', 'sAqueductEast'], b['gallery']['strips'], 'Sunken Aqueduct state strips, generated by tools/ashfall_devkit/map_factory/specs/aqueduct/three_rooms.py')
    tables += statepack.strips_c(['sAqueductRegulator'], b['control']['strips'], 'The control room: the sump let dry.')
    (ROOT / 'games/tbs/src/scene/aqueduct_strips.inc').write_text(tables)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', type=Path); ap.add_argument('--install', action='store_true'); a = ap.parse_args(argv); b = build()
    for name, r in b.items():
        print(name, r['W'], r['H'], 'metatiles', len(r['tables'].mt), 'strips', [len(s) for s in r['strips']], 'spare', len(r['spare']))
        if a.out:
            a.out.mkdir(parents=True, exist_ok=True)
            for k, m in enumerate(r['rooms']): render(m).save(a.out / f'{name}{k}.png')
    if a.install: install(b)


if __name__ == '__main__':
    main()
