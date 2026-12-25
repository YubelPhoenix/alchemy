"""Veilrest drawn again (map_factory/veilrest.py, 25 December 2026). It takes the place of the checks that named the squares of the first map."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/qa/map_graphics'))
import viewer
MAP = ROOT / 'games/tbs/src/map/map_editor_veilrestexterior/map.txt'
G = [[tuple(int(v, 16) for v in c.split(':')) for c in r.split()] for r in MAP.read_text().split('\n')[1:] if r]
W, H = 42, 40
C = (ROOT / 'games/tbs/src/scene/gaol.c').read_text()


def table(name):
    i = C.index(name + '[]'); return C[i:C.index('{SCENE_TABLE_END}}', i)]


ENTER = {int(n): (int(x) // 16, int(z) // 16) for n, x, z in re.findall(r'\{(\d),CONDITION_ALWAYS,(\d+),0,(\d+)', table('veilrestEntrances'))}
PEOPLE = [(int(x) // 16, int(z) // 16) for x, z in re.findall(r'PIXELS\((\d+)\),0,PIXELS\((\d+)\)', table('veilrestActors'))]


def solid(x, z): return G[z][x][1] == 255 or G[z][x][2] != 0                  # a wall, or a thing to look at


def reach(shut=()):
    seen, todo = {ENTER[1]}, [ENTER[1]]
    while todo:
        x, z = todo.pop()
        for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if q not in seen and q not in shut and 0 <= q[0] < W and 0 <= q[1] < H and not solid(*q):
                seen.add(q)
                if G[q[1]][q[0]][1] == 0: todo.append(q)
    return seen


def test_every_door_leads_in_and_out():
    r = reach(PEOPLE)
    for n in range(2, 7):
        x, z = ENTER[n]; assert G[z][x][1] == 0 and G[z - 1][x][1] == n and {(x, z), (x, z - 1)} <= r, n
    assert {x for x in range(W) if G[H - 1][x][1] == 1} == set(range(18, 24)) and any((x, H - 1) in r for x in range(18, 24))


def test_well_beds_and_basket_can_be_looked_at():
    r = reach(PEOPLE)
    for v in (50, 51, 52, 53):
        s = [(x, z) for z in range(H) for x in range(W) if G[z][x][1] == v]
        assert s and all(solid(*c) for c in s) and any((x + a, z + b) in r for x, z in s for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0))), v


def test_people_stand_on_open_ground_and_can_be_spoken_to():
    assert len(PEOPLE) == 4
    r = reach(PEOPLE)
    for x, z in PEOPLE: assert G[z][x][1] == 0 and any((x + a, z + b) in r for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)))


def test_the_cliff_is_climbed_by_its_steps_alone():
    """the first one could be walked on from end to end"""
    assert (13, 12) in reach() and (13, 12) not in reach({(x, z) for x in (21, 22) for z in range(12, 18)})


def test_nothing_open_is_out_of_reach():
    r = reach(); assert not [(x, z) for z in range(H) for x in range(W) if not solid(x, z) and (x, z) not in r]


def test_its_picture_is_its_own():
    rows = [r for r in viewer.Project(str(ROOT)).rows if 'Field_EditorVeilrestExterior' in r]
    assert rows == [['Field_EditorVeilrestExterior'] + ['Tileset_EditorVeilrestExterior' + n for n in ('Palette', 'TilesA', 'TilesB', 'TilesC', 'TilesD')]]
