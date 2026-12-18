"""R654 map-local collision and native-art scope; preserve every bridge state."""
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/ashfall_devkit/map_factory'))
import mapfab as m
import statepack as sp
import assetforge as af

BASE = 'd403a38b10f47af62b0bbe77bc2d21a3a0568fe3'
MAP = 'games/tbs/src/map/fab_rift_fractured/'
STRIPS = 'games/tbs/src/scene/rift_fractured_strips.inc'
VOID = {(37, y) for y in range(7, 18)} | {(36, y) for y in (16, 17)} | {(25, 16), (25, 17), (4, 17), (5, 17)}
WALL = {(36, y) for y in range(7, 16)}
BASES = {(x, 34) for x in range(13, 16)}
ART = {(x + 44, y) for x in range(13, 16) for y in (33, 34)}


def old(path):
    return subprocess.check_output(['git', 'show', BASE + ':' + path], cwd=ROOT)


def test_exact_packed_delta_and_native_art():
    source = m.Source.get('fab_rift_fractured')
    before = m.viewer.grid(old(MAP + 'map.txt').decode())[1]
    after = source.d['cells']
    changes = {(i % 128, i // 128) for i, (a, b) in enumerate(zip(before, after)) if a != b}
    assert len(before) == len(after) == 16384
    assert changes == VOID | WALL | BASES | ART
    for x, y in VOID | WALL | BASES:
        a, b = before[y * 128 + x], after[y * 128 + x]
        assert a[1:] == (0, 0) and b == (a[0], 255, 0)
        if (x, y) in VOID:
            assert a == (0, 0, 0)
    for dx in range(3):
        for dy in range(2):
            assert source.cell(1, 13 + dx, 33 + dy) == source.cell(1, 11 + dx, 13 + dy)
    for name in ('map.s', 'shapes.tsv', 'metatiles.tsv', 'palette.png', 'tiles_a.png', 'tiles_b.png', 'tiles_c.png', 'tiles_d.png'):
        assert (ROOT / (MAP + name)).read_bytes() == old(MAP + name)
    assert (ROOT / STRIPS).read_bytes() == old(STRIPS)


def test_bridge_orders_and_safe_floor_preserved():
    s = m.Source.get('fab_rift_fractured')
    before = m.viewer.grid(old(MAP + 'map.txt').decode())[1]
    a = [[before[(oy + y) * 128 + ox + x] for y in range(s.H) for x in range(s.W)] for ox, oy in s.offs]
    b = [[s.cell(l, x, y) for y in range(s.H) for x in range(s.W)] for l in range(3)]
    body = (ROOT / STRIPS).read_text()
    groups = {}
    for name in ('WestBridge', 'EastBridge', 'AncientJoin', 'WestReturn'):
        block = body.split('sFractured' + name + '[] = {', 1)[1].split('};', 1)[0]
        groups[name] = [tuple(map(int, row)) for row in re.findall(r'\{(\d+), (\d+), (\d+), (\d+), (\d+)\}', block)]
    spare = {(sx + i, sy): s.d['cells'][sy * 128 + sx + i] for group in groups.values() for sx, sy, width, dx, dy in group for i in range(width)}
    assert all(value == before[y * 128 + x] for (x, y), value in spare.items())
    baseline = sp.grid_of(a, s.W, s.H)
    delta = {key: value for key, value in sp.grid_of(b, s.W, s.H).items() if baseline[key] != value}
    for order in (['WestBridge', 'WestReturn', 'EastBridge', 'AncientJoin'], ['EastBridge', 'WestBridge', 'WestReturn', 'AncientJoin']):
        strips = [groups[name] for name in order]
        for first, second in zip(sp.replay(a, spare, strips, s.W, s.H), sp.replay(b, spare, strips, s.W, s.H)):
            assert all(second[key] == delta.get(key, value) for key, value in first.items())
    for x, y in [(32, 17), (24, 16), (7, 17), (12, 35)]:
        assert s.cell(0, x, y)[1:] == (0, 0)
    gallery = {(x, y) for y in range(32, 39) for x in range(8, 20) if s.cell(0, x, y)[1] == 0}
    assert af._connected(gallery)
