"""Verify native maintenance wing output and quest/height contracts."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
import observatory_maintenance as o

def test_maintenance_export(tmp_path):
    report=o.build(tmp_path)
    root=o.legacy.t.ROOT
    installed=root/'games/tbs/src/map/fab_observatory_ascent'
    for name in ('map.txt','map.s','metatiles.tsv','shapes.tsv','palette.png','tiles_a.png','tiles_b.png','tiles_c.png','tiles_d.png'):
        assert (installed/name).read_bytes()==(tmp_path/name).read_bytes(),name
    assert (root/'games/tbs/src/scene/observatory_maintenance.inc').read_bytes()==(tmp_path/'observatory_maintenance.inc').read_bytes()
    layers=o.m.parse_grid((tmp_path/'map.txt').read_text(),o.W,o.H)
    def attr(x,y):return layers[0][y*o.W+x][1:]
    assert tuple(attr(*o.LADDER_TOP))==(253,1)
    assert tuple(attr(*o.LADDER_BOTTOM))==(253,0)
    assert tuple(attr(*o.CHEST))==(102,1)
    assert all(attr(*p)[0]==255 for p in o.GATE)
    assert report['solver']['solvable'] and report['solver']['order'][-1]=='relay'
    assert report['additional_floor']>=100
    assert report['furnishings']['palette_rows_added']==0
    assert len(report['furnishings']['solid_footprint'])==8
    assert attr(*o.furnishings.INSPECT)==(55,1)
    assert len(report['statepack'][0])>2
    for x,y in o.furnishings.BENCH-{o.furnishings.INSPECT}:assert attr(x,y)==(255,0)
    assert 'treasure_spot 26, 8, 102' in (tmp_path/'map.s').read_text()
