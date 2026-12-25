"""The torn floors of the Rift's Crossbone room and Hall of Fractured Worlds (map_factory/rift_tear.py)."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'games/tbs/src'
ROOMS = {'map_191': (38, 34), 'fab_rift_fractured': (44, 42)}


def grid(name): return [[tuple(int(v, 16) for v in c.split(':')) for c in r.split()] for r in (SRC / 'map' / name / 'map.txt').read_text().split('\n')[1:]]


def test_every_square_has_a_picture_and_every_picture_its_tiles():
    for name, (w, h) in ROOMS.items():
        meta = [[int(v, 16) for v in l.split('\t')] for l in (SRC / 'map' / name / 'metatiles.tsv').read_text().splitlines()[1:]]
        assert all(c[0] & 4095 < len(meta) for r in grid(name) for c in r) and max(v & 1023 for m in meta for v in m) < 1024


def test_the_trails_of_memory_lie_on_floor_and_copy_pieces_that_are_there():
    """The trails copy torn pieces that wait beside the map; a list that is out of step with the map would lay black holes, or walls, across the court."""
    g = grid('fab_rift_fractured'); w, h = ROOMS['fab_rift_fractured']; c = (SRC / 'scene/umbral_rift.c').read_text(); laid = {}
    for name in ('sValeCourtFloor', 'sKalayCourtFloor'):
        strips = [tuple(map(int, q)) for q in re.findall(r'\{(\d+), (\d+), (\d+), (\d+), (\d+)\}', re.search(name + r'\[\] = \{(.*?)\n\};', c, re.S)[1])]; laid[name] = set()
        for x, z, n, dx, dz in strips:
            for i in range(n):
                piece, floor = g[z][x + i], g[dz][dx + i]; laid[name].add((dx + i, dz))
                assert x + i >= 2 * w and piece[0] & 4095, (name, x + i, z); assert piece[1:] == floor[1:], (name, dx + i, dz)
    assert (33, 35) not in laid['sKalayCourtFloor'] and not laid['sValeCourtFloor'] & laid['sKalayCourtFloor']
