"""Local civic arcade: collision, reciprocal paths, and kept-position repair."""
from pathlib import Path
import sys
from round_source_scope import ROOT, at, function
sys.path[:0] = [str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/qa/collision')]
import mapfab as mf
import core
import sim

BASE='1cb116ce5e4a1d123e3862d854abfc31038a3f9a'
MAP='games/tbs/src/map/fab_caer_vareth/'


def test_collision_and_geometry_scope():
    s=mf.Source.get('fab_caer_vareth')
    prior=mf.parse_grid(at(BASE,MAP+'map.txt'),s.W,s.H)
    altered=[]
    for y in range(s.H):
        for x in range(s.W):
            c=s.cell(0,x,y)
            old=prior[0][y*s.W+x]
            if c[1:]!=old[1:]:
                altered.append((x,y))
                assert old[1:]==(0,0) and c[1:]==(255,0)
    assert altered==[(23,29),(26,29)]
    assert (ROOT/MAP/'shapes.tsv').read_text()==at(BASE,MAP+'shapes.tsv')
    assert (ROOT/MAP/'metatiles.tsv').read_text().startswith(at(BASE,MAP+'metatiles.tsv'))
    for x in (23,26):
        assert not s.transparent(1,s.cell(1,x,29)[0]&4095)
    for x in (24,25):
        assert s.cell(0,x,29)[1:]==(0,0)


def test_reciprocal_path_and_columns():
    m=core.Map(str(ROOT),'Field_FabCaerVareth')
    for x in (24,25):
        for y in (28,29,30):
            assert sim.edge(m,x,y,'N') and sim.edge(m,x,y,'S')
    for x in (23,26):
        assert not sim.edge(m,x,30,'N')
        assert not sim.edge(m,x,28,'S')
    seen,_=sim.reach(m,[(5,36)])
    assert {(x//16,z//16) for x,z in [(88,584),(104,360),(248,360),(472,360),(584,360),(744,328),(104,552),(248,536),(472,552),(744,520)]}<=seen
    assert {(20,30),(21,28),(24,29),(25,29)}<=seen


def test_kept_position_repair_is_local():
    path='games/tbs/src/scene/northroad.c'
    current=(ROOT/path).read_text()
    body=function(current,'Northroad_CaerSettleArcadePosition')
    assert 'FLAG_KEEP_PARTY_POSITION' in body
    assert '!= 29' in body and 'column != 23 && column != 26' in body
    assert 'PIXELS(column == 23 ? 392 : 408), PIXELS(472)' in body
    assert 'MapGrid_CenterOnFollowedPoint();' in body
    assert current.count('Northroad_CaerSettleArcadePosition();')==1
    assert 'if (NORTHROAD_SCENE_IS(NorthroadCaerVareth)) {\n        Northroad_CaerSettleArcadePosition();' in current
