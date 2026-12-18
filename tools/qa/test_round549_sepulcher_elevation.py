"""Current installed map: genuine 32 px elevation and reciprocal ramps."""
import json
from pathlib import Path
from round_source_scope import ROOT, at
import sys
sys.path[:0] = [str(ROOT/'tools/ashfall_devkit/map_factory'), str(ROOT/'tools/qa/collision')]
import mapfab as m
import core
import sim

BASE='1b4addc3cc74bb432ffd126a8b5c7bb28548a45b'
MAP='games/tbs/src/map/fab_sepulcher_f2/'


def test_exact_locked_geometry_and_height_shapes():
    s=m.Source.get('fab_sepulcher_f2'); W,H=s.W,s.H
    prior=m.parse_grid(at(BASE, MAP+'map.txt'), W,H)
    spec=json.loads((ROOT/'docs/round549-evidence/sepulcher-f2.json').read_text())
    locked={(x,y) for a,b,w,h in spec['locked'] for x in range(a,a+w) for y in range(b,b+h)}
    before={(x,y) for y in range(H) for x in range(W) if prior[0][y*W+x][1]!=255}
    after={(x,y) for y in range(H) for x in range(W) if s.cell(0,x,y)[1]!=255}
    assert before<=after and len(after-before)==32
    assert before<=locked
    for x,y in locked:
        for l in range(3):
            assert s.cell(l,x,y)==prior[l][y*W+x]
    def shape(x,y):
        c=s.cell(0,x,y)
        return tuple(s.d['shapes'][c[2]])
    assert shape(5,21)==(0,4,0,0)
    assert [shape(5,y) for y in (24,25,26)]==[(2,4,2,0),(2,2,0,0),(0,0,0,0)]
    assert [shape(x,21) for x in (7,8,9)]==[(1,4,2,0),(1,2,0,0),(0,0,0,0)]


def test_reciprocal_ramps_and_retaining_walls():
    cm=core.Map(str(ROOT),'Field_FabSepulcherF2')
    routes=[([(5,26),(5,25),(5,24)],'N'), ([(5,23),(5,24),(5,25)],'S'), ([(6,21),(7,21),(8,21)],'E'), ([(9,21),(8,21),(7,21)],'W')]
    for cells,d in routes:
        assert all(sim.edge(cm,*c,d) for c in cells)
    for c,d in [((4,21),'W'),((6,19),'N'),((6,23),'E'),((4,24),'S')]:
        assert not sim.edge(cm,*c,d)
    seen,_=sim.reach(cm,[(20,37)])
    assert {(5,21),(5,29),(10,21)}<=seen
    assert (13,10) not in seen  # original sealed memorial route remains closed
