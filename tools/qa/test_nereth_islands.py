"""Harbour Mercy, Keel's End and Cinder Shoal (R664): a ship lands on each, most of its open ground is walkable from the beach, and each has one light."""
import re, sys
from pathlib import Path
import numpy as np
import pytest
ROOT = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT/'tools/ashfall_devkit/worldforge'), str(ROOT/'tools/ashfall_devkit/runner')]
ISLES = {'Harbour Mercy': (84, 101, 15, 9), "Keel's End": (50, 170, 15, 13), 'Cinder Shoal': (79, 184, 15, 9)}
@pytest.fixture(scope='module')
def world():
    import nereth_landings as L; return L.run()
@pytest.mark.parametrize('name', ISLES)
def test_landing_and_walk(world, name):
    import nereth_landings as L
    _, g, pads = world; x, z, w, h = ISLES[name]; box = (x*8, z*8, (x+w)*8, (z+h)*8); mine = {p: q for p, q in pads.items() if box[0] <= p[0] < box[2] and box[1] <= p[1] < box[3]}
    assert len(mine) >= 10 and all(L.codec(*q) for r in mine.values() for q in r)
    lab = g['wl'][box[1]:box[3], box[0]:box[2]]; ids = {int(g['wl'][p[1], p[0]]) for p in mine}; best = max(int((lab == i).sum()) for i in ids); assert best > .75*int((lab > 0).sum())
def test_one_light_each():
    t = (ROOT/'games/tbs/src/scene/lower_world_light.inc').read_text().split('sLightAt[LIGHT_ROWS][LIGHT_COLUMNS] = {', 1)[1].split('};', 1)[0]; R = np.array([[int(v) for v in r.split(',')] for r in re.findall(r'\{([\d,]+)\}', t)])
    for n, (x, z, w, h) in ISLES.items(): assert len(np.unique(R[z//8:(z+h-1)//8+1, x//8:(x+w-1)//8+1])) == 1, n
