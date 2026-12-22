"""Round192 Gaol lower floor, native gate donors and protected legacy scope."""
import pytest
from pathlib import Path
import subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/ashfall_devkit/quest'),str(ROOT/'tools/qa/collision')]
import mapfab,core,sim,solve
BASE='6dc6809b77bb9b72d777fcbf44248a0aa4be87c5'
def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
def test_ward_only_new_door():
    p='games/tbs/src/map/map_editor_gaolward/map.txt'; s=mapfab.Source.get('map_editor_gaolward'); before=mapfab.viewer.grid(old(p))[1]
    for layer,(ox,oy) in enumerate(s.offs):
        expected={(x,y) for x in (35,36) for y in ((21,22,23) if layer<2 else (21,22))}
        assert {(x,y) for y in range(24) for x in range(44) if s.cell(layer,x,y)!=before[(oy+y)*128+ox+x]}==expected
    for p in ['games/tbs/src/scene/gaol_strips.inc','games/tbs/src/map/map_editor_gaolintake/map.txt','games/tbs/src/map/map_editor_gaolarchive/map.txt']:
        assert (ROOT/p).read_text()==old(p)
    p='games/tbs/src/scene/gaol.c'; a=(ROOT/p).read_text(); b=old(p)
    assert a.split('/* Blackmere: civic space')[1].split('const struct SceneEntrance *Scene_GetEntrances')[0]==b.split('/* Blackmere: civic space')[1].split('const struct SceneEntrance *Scene_GetEntrances')[0]
@pytest.mark.skip(reason='R664: the Gaol is rebuilt; see test_gaol_rebuild.py')
def test_new_floor_puzzle_connectivity():
    s=mapfab.Source.get('fab_gaol_service_lower');assert (s.W,s.H)==(36,32)
    m=core.Map(ROOT,'Field_FabGaolServiceLower')
    closed,_=sim.reach(m,[(18,30)],dynamic_blocked=[(19,24),(24,7),(8,15),(16,25)])
    assert (8,16) in closed and (24,8) not in closed
    m.cells[14*128+22:14*128+24]=m.cells[13*128+22:13*128+24]
    opened,_=sim.reach(m,[(18,30)],dynamic_blocked=[(21,24),(24,7),(8,15),(16,25)])
    assert (24,8) in opened and (8,16) in opened
    plan={'start':['lower',18,30],'goal':['lower',24,8],'puzzles':[{'key':'counterweight','floor':'lower','at':[20,24],'opens':{'lower':[[x,y,1,1] for x,y in sorted(opened-closed)]}}]}
    assert solve.solve(plan,{'lower':set(closed)})['solvable']
def test_flags_gate_and_reward():
    s=(ROOT/'games/tbs/src/scene/gaol_service_lower.inc').read_text(); g=(ROOT/'games/tbs/src/scene/gaol.c').read_text()
    assert 'TRIGGER_EXIT,3,IF_FLAG_SET(FLAG_GAOL_WARD_RELEASED),3' in g
    assert 'PartyInventory_Add(ITEM_ELIXIR)==-1' in s and 'else { GameFlag_Set(FLAG_GAOL_SERVICE_CLAIMED)' in s
    assert 'GAOL_IS(GaolServiceLower)&&GameFlag_Get(FLAG_GAOL_SERVICE_WEIGHT)' in g
