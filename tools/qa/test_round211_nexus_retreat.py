"""Round211: a refusal moves off the repeatable trigger; the rest of the map and game are unchanged."""
from pathlib import Path
import subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab as m
BASE='f86e7503a4'
SCENE='games/tbs/src/scene/umbral_rift.c'
RETREAT='''    // Step off the repeatable seal before returning field control. The
    // reciprocal Beacon entrance is on the same flat, unobstructed aisle.
    Actor_SetSpeed(ACTOR_PARTY_LEADER, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 328, 136);
'''
def test_exact_runtime_scope():
    changed=subprocess.check_output(['git','diff','--name-only',BASE,'--','games/tbs'],cwd=ROOT,text=True).splitlines()
    assert changed==[SCENE]
    before=subprocess.check_output(['git','show',BASE+':'+SCENE],cwd=ROOT,text=True)
    assert (ROOT/SCENE).read_text()==before.replace('    FieldMessage_Show(MsgRiftNexusGate, 1);\n','    FieldMessage_Show(MsgRiftNexusGate, 1);\n'+RETREAT)
def test_retreat_uses_reciprocal_entrance_and_clear_aisle():
    s=m.Source.get('fab_rift_nexus')
    assert s.cell(0,20,5)[1:]==(37,0)
    for y in range(6,10):assert s.cell(0,20,y)[1:]==(0,0)
    assert 'UMBRAL_NEXUS_FROM_BEACON, CONDITION_ALWAYS, 328, 0, 136' in (ROOT/SCENE).read_text()
