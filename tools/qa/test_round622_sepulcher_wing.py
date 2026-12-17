"""Preserve all old routes and lock everything except the east seam; add a sealed wing."""
import json,sys
from round_source_scope import ROOT,at
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/qa/collision')]
import mapfab as m
import core,sim
BASE='49b4ae91ef'
P='games/tbs/src/map/fab_sepulcher_f2/'

def test_scope_and_existing_walkable_cells():
    s=m.Source.get('fab_sepulcher_f2'); assert (s.W,s.H)==(64,40)
    before=m.parse_grid(at(BASE,P+'map.txt'),48,40)
    spec=json.loads((ROOT/'docs/round622-evidence/sepulcher-f2.json').read_text())
    locked={(x,y) for a,b,w,h in spec['locked'] for x in range(a,a+w) for y in range(b,b+h)}
    assert len(locked)==1888
    for x,y in locked:
        for l in range(3):assert s.cell(l,x,y)==before[l][y*48+x]
    mt=m.viewer.table(at(BASE,P+'metatiles.tsv'),['u16']*4)
    assert [tuple(x) for x in s.d['mt'][:len(mt)]]==[tuple(x) for x in mt]
    assert (ROOT/(P+'shapes.tsv')).read_text()==at(BASE,P+'shapes.tsv')
    old={(x,y) for y in range(40) for x in range(48) if before[0][y*48+x][1]!=255}
    new={(x,y) for y in range(s.H) for x in range(s.W) if s.cell(0,x,y)[1]!=255}
    assert old<=new and len(new-old)==169
    assert all(x>=44 for x,y in new-old)
    assert all(s.cell(0,x,y)[1]==255 for x in (13,14) for y in (15,16))
    assert all(s.cell(0,x,y)[1]==255 for x in (22,23) for y in (9,10))

def test_engine_collision_and_sealed_perimeter():
    cm=core.Map(str(ROOT),'Field_FabSepulcherF2')
    seen,_=sim.reach(cm,[(20,37)])
    assert (13,10) not in seen and {(44,9),(45,9),(55,4),(55,11),(55,19),(61,12)}<=seen
    for x in range(44,49):
        assert sim.edge(cm,x,9,'E') and sim.edge(cm,x+1,9,'W')
    for c,d in [((55,4),'N'),((55,20),'S'),((61,12),'E'),((48,13),'W')]:
        assert not sim.edge(cm,*c,d)
