"""The Northern Waystation's yard and shelf, walked from the files and tables the game is built from. STATIC evidence."""
import re
import sys
from collections import deque
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
for p in ('tools/qa/map_graphics', 'tools/qa/collision'):
    sys.path.insert(0, str(ROOT / p))
import core, sim, terrain, viewer  # noqa: E402
import waystation_shelf as shelf  # noqa: E402

TEXT = (ROOT / 'games/tbs/src/scene/northroad_scene_tables.inc').read_text(); PROJECT = viewer.Project(str(ROOT))
STEPS = {'west': [(8, 15), (9, 15)], 'east': [(22, 11), (23, 11)]}


def yard(shut=()):
    row = next(r for r, names in PROJECT.scenes.items() if 'NorthroadWaystation' in names); m = core.Map.__new__(core.Map)
    m.viewer, m.terrain, m.P, m.row = viewer, terrain, PROJECT, row; m.label = PROJECT.rows[row][0]; m.d = dict(PROJECT.load(row))
    m.cells = m.d['cells'] = list(m.d['cells']); m.lookup = PROJECT.terrain_tables(); m._art = None
    m.x0, m.z0, m.x1, m.z1 = terrain.bounds(m.d); m.gx0 = m.gz0 = 0; m.gx1, m.gz1 = m.x1 // 16, m.z1 // 16
    for x, z in shut: p, _, s = m.cells[z * 128 + x]; m.cells[z * 128 + x] = (p, 255, s)
    return m


def table(kind): return re.search(r'sNorthroadWaystation%s\[\] = \{\n(.*?)\n\s*\{ SCENE_TABLE_END' % kind, TEXT, re.S)[1]


def entrances(): return {int(n): (int(x), int(y), int(z)) for n, x, y, z in re.findall(r'\{ (\d+), CONDITION_ALWAYS, (\d+), (-?\d+), (\d+),', table('Entrances'))}


def actors(): return {n: (int(x) // 16, int(z) // 16) for x, z, n in re.findall(r'PIXELS\((\d+)\), PIXELS\(0\), PIXELS\((\d+)\).*?/\* (\w+) \*/', table('Actors'))}


def walk(m, start, grid=4):
    s = tuple(v // grid * grid for v in start); q = deque([s]); seen = {s}; cells = set()
    while q:
        x, z = q.popleft(); c = m.actor_cell(x, z, 0); cells.add(c)
        if 1 <= m.cell(*c)['behavior'] <= 19: continue
        for heading in range(0, 16, 2):
            w = sim.walk(m, x, z, heading, grid); n = tuple(round(v / grid) * grid for v in w['final'])
            if w['moved'] >= grid and n not in seen: seen.add(n); q.append(n)
    return cells


def doors(m, cells): return {m.cell(*c)['behavior'] for c in cells} & set(range(1, 20))


@pytest.mark.parametrize('shut', [(), ('west',), ('east',)])
def test_every_door_is_reached_past_the_people_and_by_either_steps(shut):
    m = yard(list(actors().values()) + [c for s in shut for c in STEPS[s]]); x, _, z = entrances()[1]
    assert doors(m, walk(m, (x, z))) == {1, 2, 3, 4}


def test_the_shelf_is_only_reached_by_steps():
    m = yard(STEPS['west'] + STEPS['east']); x, _, z = entrances()[1]
    assert doors(m, walk(m, (x, z))) == {1, 3, 4}


def test_entrances_stand_on_their_ground_and_lead_out():
    m = yard(actors().values())
    for n, (x, y, z) in entrances().items():
        assert sim.ground_at(m, x, z) / 65536 == y, n
        assert 1 in doors(m, walk(m, (x, z))), n


def test_everyone_can_be_spoken_to():
    people = actors(); m = yard(people.values()); x, _, z = entrances()[1]; cells = walk(m, (x, z)); open_ = yard()
    for name, (a, b) in people.items():
        assert open_.cell(a, b)['behavior'] == 0, name
        assert any((a + i, b + j) in cells for i, j in ((0, 1), (0, -1), (1, 0), (-1, 0))), name


def test_the_party_stays_off_cliffs_trees_and_the_edge():
    m = yard(); x, _, z = entrances()[1]; cells = walk(m, (x, z)); v = shelf.Yard()
    assert not [c for c in cells if v.g[c][0] == 255] and all(2 < c[0] < shelf.W - 1 and c[1] > 3 for c in cells)


def test_files_are_what_the_builder_makes(tmp_path):
    v = shelf.Yard(); layers, words, shapes = shelf.grid(v)
    from types import SimpleNamespace
    import mapfab
    # bits 14-15 are the priority a person is drawn at; hidden.py --fix-cells raises it afterwards where a wall covered a head
    plain = lambda t: [':'.join([format(int(c.split(':')[0], 16) & 0x3fff, 'x'), *c.split(':')[1:]]) for r in t.split('\n')[1:] for c in r.split()]
    assert plain((shelf.FOLDER / 'map.txt').read_text()) == plain(mapfab.grid_text(SimpleNamespace(W=shelf.W, H=shelf.H, layers=layers), (0, 255, 0)))
    ent, act = shelf.scene_rows(v); assert table('Entrances').split('\n') == ent and table('Actors').split('\n') == act
