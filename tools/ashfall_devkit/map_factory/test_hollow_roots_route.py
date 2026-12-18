"""Hollow Roots can be walked from its entrance to its reward, in order, and never out of its walls.

Every native scenario for these floors starts beside the thing it tests, so none of them walked the whole way: floor 2's
Frost crossing met a bank 32 pixels too high, and a gap beside the pool let the party out into the black. Here the leader
goes everywhere the native movement probe allows, in 4 px steps and eight directions. STATIC evidence."""
import re
import sys
from collections import deque
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
for p in ('tools/qa/map_graphics', 'tools/qa/collision'):
    sys.path.insert(0, str(ROOT / p))
import core, sim, terrain, viewer  # noqa: E402

SCENE = (ROOT / 'games/tbs/src/scene/hollow_roots.inc').read_text()
PROJECT = viewer.Project(str(ROOT))
DOORS = range(1, 20)


def floor(name):
    row = next(r for r, names in PROJECT.scenes.items() if f'HollowRoots{name}' in names)
    m = core.Map.__new__(core.Map)
    m.viewer, m.terrain, m.P, m.row = viewer, terrain, PROJECT, row
    m.label = PROJECT.rows[row][0]; m.d = dict(PROJECT.load(row)); m.cells = m.d['cells'] = list(m.d['cells']); m.lookup = PROJECT.terrain_tables(); m._art = None
    m.x0, m.z0, m.x1, m.z1 = terrain.bounds(m.d)
    m.gx0, m.gz0, m.gx1, m.gz1 = m.x0 // 16, m.z0 // 16, (m.x1 + 15) // 16, (m.z1 + 15) // 16
    return m


def entrance(name, number):
    table = re.search(r'sHollowRoots%sEntrances\[\]=\{(.*?)\n\};' % name, SCENE, re.S)[1]
    x, z = re.search(r'\{%d,\w+,(\d+),0,(\d+),' % number, table).groups()
    return int(x), int(z)


def opened(m, function):
    """The cell copies a scene function makes, read from its own source."""
    body = re.search(r'static void %s\(void\) \{(.*?)\n\}' % function, SCENE, re.S)[1]
    for sx, sy, w, h, dx, dy in (map(int, c) for c in re.findall(r'CopyMetatileCellsRect\((\d+),(\d+),(\d+),(\d+),(\d+),(\d+)\)', body)):
        for y in range(h):
            for x in range(w):
                m.cells[(dy + y) * 128 + dx + x] = m.cells[(sy + y) * 128 + sx + x]


def everywhere(m, start, grid=4):
    first = tuple(v // grid * grid for v in start); seen = {first}; q = deque(seen); cells = set()
    while q:
        x, z = q.popleft(); c = m.actor_cell(x, z, 0); cells.add(c)
        if m.cell(*c)['behavior'] in DOORS:
            continue                                                # a door takes the party away
        for heading in range(0, 16, 2):
            w = sim.walk(m, x, z, heading, grid)
            n = tuple(round(v / grid) * grid for v in w['final'])
            if w['moved'] >= grid and n not in seen:
                seen.add(n); q.append(n)
    return cells


def black(m, cells):
    art = m.artwork().convert('RGB'); out = []
    for x, z in cells:
        px = art.crop(((x - m.gx0) * 16, (z - m.gz0) * 16, (x - m.gx0) * 16 + 16, (z - m.gz0) * 16 + 16)).tobytes()
        if sum(sum(px[i:i + 3]) < 24 for i in range(0, 768, 3)) > 243:
            out.append((x, z))
    return out


def doors(m, cells):
    return {m.cell(*c)['behavior'] for c in cells} & set(DOORS)


def beside(cells, px):
    x, z = px[0] // 16, px[1] // 16
    return any((x + i, z + j) in cells for i, j in ((0, 1), (0, -1), (1, 0), (-1, 0)))


def test_floor_one_joins_its_doors():
    m = floor('F1'); assert doors(m, everywhere(m, entrance('F1', 1))) == {1, 2}


@pytest.mark.parametrize('crossed, reach', [(False, {1}), (True, {1, 2})])
def test_floor_two_opens_only_by_frost(crossed, reach):
    m = floor('F2')
    if crossed:
        opened(m, 'HollowRoots_ApplyCrossing')
    cells = everywhere(m, entrance('F2', 1))
    assert black(m, cells) == []
    assert doors(m, cells) == reach
    assert all(beside(cells, p) for p in ((200, 312), (408, 344), (488, 280), (152, 136)))      # both weights, the puddle, the sign


@pytest.mark.parametrize('won', [False, True])
def test_floor_three_keeps_its_reward_behind_the_warden(won):
    m = floor('F3')
    if won:
        opened(m, 'HollowRoots_ApplyGuardianGate')
    cells = everywhere(m, entrance('F3', 1))
    assert black(m, cells) == []
    assert beside(cells, (408, 328))                                                            # the warden
    assert beside(cells, (392, 504)) == won                                                     # the stump with the reward
