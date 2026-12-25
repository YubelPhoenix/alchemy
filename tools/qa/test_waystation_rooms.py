"""The Northern Waystation's rooms (map_factory/northroad_rooms.py): everyone stands on floor that the door reaches, and the light is on its own layer."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'games/tbs/src'
T, W, S = (SRC / 'scene' / f for f in ('northroad_scene_tables.inc', 'northroad_winter.inc', 'northroad_services.inc'))
PEOPLE = {'Refuge': (S, 'sNorthroadRefugeServiceActors'), 'Storehouse': (W, 'sNorthroadWinterActors'), 'Home': (T, 'sNorthroadHomeActors')}


def reached(room, start):
    g = [[tuple(int(v, 16) for v in c.split(':')) for c in r.split()] for r in (SRC / f'map/map_editor_northroad{room.lower()}/map.txt').read_text().split('\n')[1:]]
    seen, q = {start}, [start]
    while q:
        x, z = q.pop()
        for c in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if c not in seen and g[c[1]][c[0]][1] == 0: seen.add(c); q.append(c)
    assert any(g[z + 1][x][1] == 1 for x, z in seen), room + ' has no way out'
    return seen


def test_everyone_can_be_reached_from_the_door():
    for room, (file, table) in PEOPLE.items():
        x, z = map(int, re.search(rf'sNorthroad{room}Entrances\[\] = \{{\s*\{{ 1, CONDITION_ALWAYS, (\d+), 0, (\d+)', T.read_text()).groups()); seen = reached(room, (x // 16, z // 16))
        spots = re.findall(r'PIXELS\((\d+)\),\s*(?:0|PIXELS\(0\)),\s*PIXELS\((\d+)\)', re.search(table + r'\[\] = \{(.*?)\n\};', file.read_text(), re.S)[1]); assert spots
        for a, b in spots: assert (int(a) // 16, int(b) // 16) in seen, (room, a, b)


def test_light_and_furniture_are_on_the_layers_the_colours_expect():
    for room in PEOPLE: assert re.search(r'map_header 0, 0, \d+, \d+, 3, 1, 2, 0, 2, 2, 0, 0', (SRC / f'map/map_editor_northroad{room.lower()}/map.s').read_text())
