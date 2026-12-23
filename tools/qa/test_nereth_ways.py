"""Nereth's drawn roads and rivers, on the finished map: a road can be walked from end to end, a river cannot be crossed except at its
bridges, and no bridge stands where there is no river (that is how the Hollow Lands used to look)."""
import json, sys
from pathlib import Path
import numpy as np, pytest
from scipy.ndimage import binary_erosion, label
ROOT = Path(__file__).resolve().parents[2]; WF = ROOT/'tools/ashfall_devkit/worldforge'; sys.path[:0] = [str(WF), str(ROOT/'tools/ashfall_devkit/runner')]
import beaches as B
from native import cell_collision
WAYS = json.loads((WF/'nereth_ways.json').read_text())['drawn']

@pytest.fixture(scope='module')
def ground():
    w = B.load(); t = B.ExtendedTerrain(B.ROOT, block_rows=656); c = cell_collision(t, w[0], w[1]).transpose(0, 2, 1, 3).reshape(224*8, 288*8); return w, c
near = lambda a, x, z, r: a[z//4-r:z//4+r+1, (x-5120)//4-r:(x-5120)//4+r+1]

@pytest.mark.parametrize('land', WAYS)
def test_roads_join_up(ground, land):
    foot = binary_erosion((ground[1] >= 5) & (ground[1] <= 12), np.ones((3, 3))); ids, _ = label(foot); one = set()
    for road in WAYS[land]['roads']:
        for i, (x, z) in enumerate(road):
            here = set(np.unique(near(ids, x, z, 2 if i < len(road)-1 else 6)))-{0}                 # a road may end on a beach
            assert here, (land, 'road blocked at', x, z); one |= {max(here, key=lambda i: (ids == i).sum())}
    assert len(one) == 1, (land, 'the roads do not reach one another')

@pytest.mark.parametrize('land', WAYS)
def test_water_stops_you_and_bridges_do_not(ground, land):
    c = ground[1]; br = WAYS[land]['bridges']
    for river in WAYS[land]['rivers']:
        for x, z in river:
            if all(abs(x-a)+abs(z-b) > 34 for a, b in br): assert not ((near(c, x, z, 0) >= 5) & (near(c, x, z, 0) <= 12)).all(), (land, 'dry river at', x, z)
    for x, z in br: assert ((near(c, x, z, 1) >= 5) & (near(c, x, z, 1) <= 12)).any(), (land, 'bridge blocked', x, z)

@pytest.mark.parametrize('land', WAYS)
def test_every_bridge_crosses_a_river(ground, land):
    import nereth_lands as N
    x0, z0, x1, z1 = {**N.BOX, 'Varethia': (79, 103, 143, 166)}[land]; w = ground[0]; found = {(int(x)*32+x0*32+5136, int(z)*32+z0*32+16) for lo, up in ((0x23d, 0x491), (0x497, 0xeca), (0x1f8, 0xeca), (0x8a2, 0x491)) for z, x in np.argwhere((w[0, z0:z1, x0:x1] == lo) & (w[1, z0:z1, x0:x1] == up))}
    assert found == {tuple(b) for b in WAYS[land]['bridges']}
