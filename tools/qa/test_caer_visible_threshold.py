"""Caer Vareth: real street doors and sealed decorative upper facades."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tools/ashfall_devkit/map_factory'), str(ROOT / 'tools/qa/collision')]
import mapfab
import core
import sim


def test_upper_facades_are_native_masonry_not_door_art():
    m = mapfab.Source.get('fab_caer_vareth')
    for dy in (0, 1):
        for layer in range(3):
            assert m.cell(layer, 15, 26 + dy)[0] == m.cell(layer, 16, 26 + dy)[0]
        assert m.cell(1, 6, 27 + dy)[0] == m.cell(2, 16, 26 + dy)[0]
    # Inn foreground trim must not obscure the actor's head/body.
    assert m.cell(2, 6, 27)[0] == 111
    assert m.cell(2, 6, 28)[0] == 1
    # The actual inn and shop doors remain the native door metatile.
    assert m.cell(1, 6, 32)[0] & 4095 == 121
    assert m.cell(1, 15, 31)[0] & 4095 == 121


def test_all_nine_thresholds_and_stair_corridors():
    m = core.Map(str(ROOT), 'Field_FabCaerVareth')
    expected = {(46, 19): 6, (6, 21): 2, (15, 21): 3,
                (29, 21): 4, (36, 21): 5, (46, 31): 10,
                (15, 32): 8, (6, 33): 7, (29, 33): 9}
    actual = {(x, z): m.cell(x, z)['behavior']
              for z in range(m.gz0, m.gz1) for x in range(m.gx0, m.gx1)
              if 1 <= m.cell(x, z)['behavior'] < 240}
    assert actual == expected
    assert all(sim.edge(m, x, z + 1, 'N') for x, z in expected)
    reached, _ = sim.reach(m, [(5, 36)])
    assert {(x, z + 1) for x, z in expected} <= reached
    for x in (10, 24, 40):
        assert {(x, z) for z in range(21, 26)} <= reached
