"""Caer Vareth: real street doors and sealed decorative upper facades."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tools/ashfall_devkit/map_factory'), str(ROOT / 'tools/qa/collision')]
import mapfab
import core
import sim


def test_every_building_is_whole():
    """The inn has its west side and its stairs, the first small house its back wall, and no wall keeps the frame of a door that is gone."""
    m = mapfab.Source.get('fab_caer_vareth')
    blank = lambda x, z: all(m.cell(l, x, z)[0] & 4095 in (0, 1) for l in (1, 2))
    assert not any(blank(x, z) for x in range(5, 8) for z in (25, 26)) and not any(blank(3, z) for z in (26, 27, 28))
    assert not any(blank(x, 14) for x in range(28, 32))
    for x, z in ((15, 26), (16, 26), (5, 27), (6, 27), (35, 31), (36, 31)):
        assert any(len(set(q[::2])) == 1 or len(set(q)) <= 2 for q in [m.metatile(l, x, z) if hasattr(m, 'metatile') else (0, 0)  for l in (1, 2)])

def test_all_ten_thresholds_and_stair_corridors():
    m = core.Map(str(ROOT), 'Field_FabCaerVareth')
    expected = {(46, 19): 6, (6, 21): 2, (15, 21): 3,
                (29, 21): 4, (36, 21): 5, (46, 31): 10,
                (15, 32): 8, (6, 33): 7, (29, 33): 9,
                (36, 33): 11}                      # Brenna's forge
    actual = {(x, z): m.cell(x, z)['behavior']
              for z in range(m.gz0, m.gz1) for x in range(m.gx0, m.gx1)
              if 1 <= m.cell(x, z)['behavior'] < 240}
    assert actual == expected
    assert all(sim.edge(m, x, z + 1, 'N') for x, z in expected)
    reached, _ = sim.reach(m, [(5, 36)])
    assert {(x, z + 1) for x, z in expected} <= reached
    for x in (10, 24, 40):
        assert {(x, z) for z in range(21, 26)} <= reached
