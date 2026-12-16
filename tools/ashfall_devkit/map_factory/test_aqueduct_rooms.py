"""The Sunken Aqueduct's three rooms, walked in every state of its mechanism from the files the game is built from.

Entrances, exits and their flags are read from gaol.c, the state strips from aqueduct_strips.inc. The party goes wherever the
native movement probe lets it, in 4 px steps and eight directions; ladders join their two climb cells. STATIC evidence."""
import re
import sys
from collections import deque
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
for p in ('tools/qa/map_graphics', 'tools/qa/collision', 'tools/ashfall_devkit/map_factory/specs/aqueduct'):
    sys.path.insert(0, str(ROOT / p))
import core, sim, terrain, viewer  # noqa: E402
import three_rooms  # noqa: E402

GAOL = (ROOT / 'games/tbs/src/scene/gaol.c').read_text(); INC = (ROOT / 'games/tbs/src/scene/aqueduct_strips.inc').read_text()
PROJECT = viewer.Project(str(ROOT)); STEPS = ('sAqueductWest', 'sAqueductOutlet', 'sAqueductEast'); CLIMB = 253


def strips(name): return [tuple(map(int, v)) for v in re.findall(r'\{(\d+), (\d+), (\d+), (\d+), (\d+)\}', re.search(name + r'\[\] = \{(.*?)\n\};', INC, re.S)[1])]


def room(scene, applied):
    row = next(r for r, names in PROJECT.scenes.items() if scene in names); m = core.Map.__new__(core.Map)
    m.viewer, m.terrain, m.P, m.row = viewer, terrain, PROJECT, row; m.label = PROJECT.rows[row][0]; m.d = dict(PROJECT.load(row))
    m.cells = m.d['cells'] = list(m.d['cells']); m.lookup = PROJECT.terrain_tables(); m._art = None
    m.x0, m.z0, m.x1, m.z1 = terrain.bounds(m.d); m.gx0 = m.gz0 = 0; m.gx1, m.gz1 = m.x1 // 16, m.z1 // 16
    for name in applied:
        for sx, sy, w, dx, dy in strips(name):
            for i in range(w): m.cells[dy * 128 + dx + i] = m.cells[sy * 128 + sx + i]
    return m


def entrances(scene):
    body = re.search(scene[0].lower() + scene[1:] + r'Entrances\[\] = \{(.*?)\n\};', GAOL, re.S)[1]
    return {int(n): (int(x), int(y), int(z)) for n, x, y, z in re.findall(r'\{(\d+),CONDITION_ALWAYS,(\d+),(-?\d+),(\d+),', body)}


def walk(m, starts, grid=4):
    q = deque(); seen = set(); cells = set()
    for x, _, z in starts: s = (x // grid * grid, z // grid * grid); seen.add(s); q.append(s)
    while q:
        x, z = q.popleft(); c = m.actor_cell(x, z, 0); b = m.cell(*c)['behavior']; cells.add(c)
        if 1 <= b <= 19: continue                                   # a door takes the party away
        near = []
        if b == CLIMB: near += [(c[0] * 16 + 8, (c[1] + d) * 16 + 8) for d in (-1, 1) if m.cell(c[0], c[1] + d)['behavior'] == CLIMB]
        for heading in range(0, 16, 2):
            w = sim.walk(m, x, z, heading, grid)
            if w['moved'] >= grid: near.append(tuple(round(v / grid) * grid for v in w['final']))
        for n in near:
            if n not in seen: seen.add(n); q.append(n)
    return cells


def found(m, cells, event):
    """The party can stand beside, or on, a cell with this behaviour."""
    at = [(x, z) for z in range(m.gz1) for x in range(m.gx1) if m.cell(x, z)['behavior'] == event]
    return bool(at) and any((x + i, z + j) in cells for x, z in at for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))


def journey(state):
    """Every cell the party can reach from the way in, taking the doors its flags have opened."""
    m = room('AqueductGallery', STEPS[:state]); ent = entrances('AqueductGallery'); cells = set(); todo = [1]; done = set()
    while todo:
        e = todo.pop(); done.add(e); got = walk(m, [ent[e]]); cells |= got
        for d in {m.cell(*c)['behavior'] for c in got} & {3, 4, 5, 6}:
            if state >= (1 if d in (3, 4) else 3) and d not in done: todo.append(d)
    return m, cells, done


# state: which of the hall's examine targets, and the control room's door (2), can be reached
REACH = {0: {50, 52, 54, 2}, 1: {50, 52, 54, 2}, 2: {50, 52, 54, 2}, 3: {50, 52, 53, 54, 2}}


@pytest.mark.parametrize('state', range(4))
def test_each_state_opens_the_next_step_and_no_more(state):
    m, cells, done = journey(state)
    assert {e for e in (2, 50, 52, 53, 54) if found(m, cells, e)} == REACH[state]
    assert done == ({1} if state == 0 else {1, 3, 4} if state < 3 else {1, 3, 4, 5, 6})


@pytest.mark.parametrize('state', range(4))
def test_nobody_is_ever_shut_in(state):
    """From every place that can be reached, the way out to the world can be reached."""
    m, cells, done = journey(state); ent = entrances('AqueductGallery')
    for e in done - {1}:
        got = walk(m, [ent[e]]); doors = {m.cell(*c)['behavior'] for c in got}
        assert doors & {1, 3, 4, 5, 6}, e


def overhead(m, x, z): b = m.cells[(m.gz1 + z) * 128 + x]; return m.d['shapes'][b[2]], b[1]


def test_the_stone_moves_only_into_its_socket():
    """Move reads its target's ground from the overhead layer: 8 px higher, or behaviour 255, stops the push."""
    x, z = three_rooms.STONE; sx, sz = (int(v) for v in re.search(r'AQUEDUCT_SOCKET_X=(\d+), AQUEDUCT_SOCKET_Z=(\d+)', GAOL).groups()); assert (sx, sz) == (x, z + 1)
    at = re.findall(r'SPRITE_STONE_STATUE,(?:IF_FLAG_SET\()?FLAG_AQUEDUCT_OUTLET\)?,MOVEMENT_TYPE_STAND,PIXELS\((\d+)\),0,PIXELS\((\d+)\)', GAOL)
    assert [(int(a) // 16, int(b) // 16) for a, b in at] == [(x, z), (sx, sz)]
    m = room('AqueductGallery', STEPS[:1])

    def free(a, b, i, j):
        here, there = overhead(m, a, b), overhead(m, a + i, b + j); return there[1] != 255 and (there[0][1] - here[0][1]) * 8 <= 8
    ways = ((0, 1), (0, -1), (1, 0), (-1, 0))
    assert [w for w in ways if free(x, z, *w)] == [(0, 1)]
    assert [w for w in ways if free(sx, sz, *w)] == [(0, -1)]           # drawn back, it can be pushed again


def test_the_stone_can_be_faced_and_never_strands_the_party():
    x, z = three_rooms.STONE
    _, cells, _ = journey(1); assert (x, z - 1) in cells and (x, z) not in cells and (x, z + 1) not in cells
    _, after, _ = journey(2); assert (x, z - 1) in after and (x, z) not in after and (x, z + 1) not in after
    for c in ((x, z - 1), (x, z + 2)): assert 4 in {room('AqueductGallery', STEPS[:2]).cell(*q)['behavior'] for q in walk(room('AqueductGallery', STEPS[:2]), [(c[0] * 16 + 8, 0, c[1] * 16 + 8)])}


def test_the_party_stays_on_what_is_drawn_as_floor():
    b = three_rooms.build()
    for state in range(4):
        _, cells, _ = journey(state); m = b['gallery']['rooms'][state]; g = m.ground()
        assert not [c for c in cells if g[c][0] == 255]
        assert not [c for c in cells if g[c][1] == three_rooms.FLAT and m.g[c[1]][c[0]] in ' PVW' and not 1 <= g[c][0] <= 19]


@pytest.mark.parametrize('dry', [False, True])
def test_the_reward_lies_under_water_until_the_pressure_is_let_go(dry):
    m = room('AqueductRegulator', ['sAqueductRegulator'] if dry else []); cells = walk(m, [entrances('AqueductRegulator')[1]])
    assert found(m, cells, 50) and found(m, cells, 51) and found(m, cells, 52) == dry
    assert 1 in {m.cell(*c)['behavior'] for c in cells}


def test_entrances_stand_at_their_floor():
    # Regulator entrance 2 is the way back from the Cistern Beast: it is only used once the bed is drained.
    for scene, states, used in (('AqueductGallery', STEPS, None), ('AqueductRegulator', (), {1}), ('AqueductRegulator', ['sAqueductRegulator'], None)):
        m = room(scene, states)
        for n, (x, y, z) in entrances(scene).items():
            if used and n not in used: continue
            assert sim.ground_at(m, x, z) / 65536 == y, (scene, n)


def test_files_are_what_the_builder_makes():
    import statepack
    b = three_rooms.build()
    for name, r in b.items():
        d = ROOT / 'games/tbs/src/map' / three_rooms.FOLDER[name]; fill = (r['tables'].word(three_rooms.A, 0, 41, 20), 255, 0)
        assert (d / 'map.txt').read_text() == statepack.grid_text(r['states'][0], r['spare'], r['W'], r['H'], fill)
