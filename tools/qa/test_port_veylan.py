"""Port Veylan is our own town: every door, the road and the wharf can be reached on foot, and the rooms have no daylight in them."""
import re
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAPS = ROOT / 'games/tbs/src/map'
TABLES = (ROOT / 'games/tbs/src/scene/northroad_scene_tables.inc').read_text()


def cells(name):
    rows = (MAPS / name / 'map.txt').read_text().split('\n')[1:]
    return [[tuple(int(v, 16) for v in c.split(':')) for c in r.split()] for r in rows if r]


def entrances(scene):
    body = TABLES.split(f's{scene}Entrances[] = {{')[1].split('};')[0]
    return {int(a): (int(x), int(z)) for a, x, z in re.findall(r'\{ (\d+), CONDITION_ALWAYS, (\d+), \d+, (\d+),', body)}


def reach(g, start, w, h):
    seen, todo = {start}, deque([start])
    while todo:
        x, z = todo.popleft()
        for X, Z in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if 0 <= X < w and 0 <= Z < h and (X, Z) not in seen and g[Z][X][1] != 255:
                seen.add((X, Z))
                if g[Z][X][1] == 0:
                    todo.append((X, Z))
    return seen


def test_every_door_the_road_and_the_wharf_are_reached_from_the_south_road():
    g, at = cells('fab_port_veylan'), entrances('NorthroadPortVeylan')
    x, z = at[1]
    seen = reach(g, (x // 16, z // 16), 46, 42)
    found = {g[Z][X][1] for X, Z in seen}
    assert {1, 2, 3, 4, 5, 6} <= found, 'five houses and the wharf'
    assert {20, 21} <= found, 'the memorial and the smithy'
    for n in range(2, 7):
        assert (at[n][0] // 16, at[n][1] // 16) in seen, n


def test_everyone_stands_on_open_ground():
    g = cells('fab_port_veylan')
    body = TABLES.split('sNorthroadPortVeylanActors[] = {')[1].split('SCENE_TABLE_END')[0]
    people = re.findall(r'PIXELS\((\d+)\), PIXELS\(0\), PIXELS\((\d+)\)', body)
    assert len(people) == 7
    for x, z in people:
        assert g[int(z) // 16][int(x) // 16][1] == 0, (x, z)


def test_no_sunbeams_below():
    """Palette row 12 of these rooms holds only the light that came in at the windows."""
    for room in ('storehouse', 'lodging', 'netmaker', 'quay_home', 'pilot_home'):
        rows = (MAPS / f'fab_veylan_{room}/metatiles.tsv').read_text().split('\n')[1:]
        assert not [r for r in rows for v in r.split() if int(v, 16) >> 12 == 12], room


def test_the_tower_can_be_climbed():
    assert all(f'SCENE_EXIT({n}, NorthroadVeylanPilotHome, {n})' in TABLES for n in range(2, 8))
    assert set(entrances('NorthroadVeylanPilotHome')) == set(range(1, 8))


def test_eldermere_has_six_different_homes():
    shapes = []
    for n in range(1, 7):
        room, g = f'NorthroadEldermereIn{n:02d}', cells(f'fab_eldermere_in{n:02d}')
        s = (MAPS / f'fab_eldermere_in{n:02d}/map.s').read_text()
        w, h = (int(v) // 2 for v in re.search(r'map_header 0, 0, (\d+), (\d+)', s).groups())
        x, z = entrances(room)[1]
        seen = reach(g, (x // 16, z // 16), w, h)
        assert 1 in {g[Z][X][1] for X, Z in seen}, room
        body = TABLES.split(f's{room}Actors[] = {{')[1].split('};')[0]
        a, b = map(int, re.search(r'PIXELS\((\d+)\), PIXELS\(0\), PIXELS\((\d+)\)', body).groups())
        assert any((a // 16 + i, b // 16 + j) in seen for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, 2))), room
        shapes.append(tuple(tuple(c[0] for c in r[:w]) for r in g[:h]))
        rows = (MAPS / f'fab_eldermere_in{n:02d}/metatiles.tsv').read_text().split('\n')[1:]
        assert not [r for r in rows for v in r.split() if int(v, 16) >> 12 == 12], room
    assert len(set(shapes)) == 6
