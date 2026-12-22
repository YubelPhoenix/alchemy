"""Static source and native five-probe model, not emulator acceptance."""
import pytest
from pathlib import Path
import sys, subprocess
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/qa/collision'),str(ROOT/'tools/qa/map_graphics')]
import core,sim

@pytest.mark.skip(reason='R664: the Gaol is rebuilt; see test_gaol_rebuild.py')
def test_wings_and_reward_chamber():
    m=core.Map(ROOT,'Field_EditorGaolArchive')
    assert m.actor_cell(200,328)==(12,20)
    def adjacent(p,seen):
        return any((p[0]+dx,p[1]+dy) in seen for _,dx,dy in sim.CARD.values())
    closed,_=sim.reach(m,[(12,20)])
    assert all(adjacent(p,closed) for p in ((6,5),(19,11),(14,12)))
    assert not adjacent((12,1),closed)
    assert all((x,y) in closed for y in range(4,21) for x in range(2,24) if m.cell(x,y)['behavior']==0)
    for src_y,dst_x,dst_y in [(32,10,3),(33,36,3),(34,10,25)]:
        for i in range(6):m.cells[dst_y*128+dst_x+i]=m.cells[src_y*128+90+i]
    opened,_=sim.reach(m,[(12,20)])
    assert closed <= opened and adjacent((12,1),opened) and (14,1) in opened
    assert all((x,y) in opened for y in range(1,21) for x in range(2,24) if m.cell(x,y)['behavior']==0)
    assert all((x,21) in opened or adjacent((x,21),opened) for x in range(11,15))

def test_map_trigger_and_strip_invariance():
    p='games/tbs/src/map/map_editor_gaolarchive/map.txt'
    old=subprocess.check_output(['git','show','0402c100d2:'+p],cwd=ROOT,text=True).splitlines(); new=(ROOT/p).read_text().splitlines()
    assert old[0]==new[0] and len(old)==len(new)
    changes=[]
    for y,(a,b) in enumerate(zip(old[1:],new[1:])):
        for x,(v,w) in enumerate(zip(a.split(),b.split())):
            if v!=w:
                changes.append((x,y)); assert int(v.split(':')[1],16) in (0,255) and int(w.split(':')[1],16) in (0,255)
    assert changes and all(x<52 and y<44 for x,y in changes)
    assert all(not(10<=x<16 and y in (3,25)) and not(36<=x<42 and y==3) for x,y in changes)
    for p in ('games/tbs/src/scene/gaol.c','games/tbs/src/scene/gaol_strips.inc'):
        assert (ROOT/p).read_bytes()==subprocess.check_output(['git','show','0402c100d2:'+p],cwd=ROOT)
