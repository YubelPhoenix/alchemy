import sys
from pathlib import Path
from types import SimpleNamespace
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import traverse


def sample(x=24,z=24,**kw):
    return dict(dict(x=x,z=z,y=8,scene=1,dialogue=False,facing=0),**kw)


def test_guarded_motion_and_actor_interference():
    m=SimpleNamespace(actor_cell=lambda x,z:(x//16,z//16))
    s=[sample()]*4
    assert traverse.guarded_outcome(m,(1,1),(2,1),s,True)[0] is False
    assert traverse.guarded_outcome(m,(1,1),(2,1),s,True,[dict(actor=8,position=[29,24])])[0] is None
    assert traverse.guarded_outcome(m,(1,1),(2,1),s,True,[dict(actor=8,position=[100,100])])[0] is False
    assert traverse.guarded_outcome(m,(1,1),(2,1),[sample(),sample(x=40,y=16)],False)[0] is True


@pytest.mark.parametrize('bad',[dict(dialogue=True),dict(scene=2),dict(facing=None)])
def test_interruption_never_decisive(bad):
    m=SimpleNamespace(actor_cell=lambda x,z:(x//16,z//16))
    assert traverse.guarded_outcome(m,(1,1),(2,1),[sample(),sample(x=40,**bad)],True)[0] is None


@pytest.mark.parametrize('defect',[{'layer':1},{'mode':'natural'}])
def test_reject_unsupported_start(defect):
    with pytest.raises(ValueError): traverse.validate_plan(dict(start=defect,probes=[dict(name='p',dir='E')]))


def test_actor_contract_validation():
    plan=dict(start={},probes=[dict(name='p',dir='E',monitor_actors=[8,65],actor_clearance_px=12)])
    traverse.validate_plan(plan)
    plan['probes'][0]['monitor_actors']=[66]
    with pytest.raises(ValueError): traverse.validate_plan(plan)


def test_vertical_motion_is_not_a_stable_collision():
    m=SimpleNamespace(actor_cell=lambda x,z:(x//16,z//16))
    assert traverse.guarded_outcome(m,(1,1),(2,1),[sample(y=y) for y in (0,1,2,3)],True)[0] is None


def test_reject_inverted_target_height():
    with pytest.raises(ValueError): traverse.validate_plan(dict(start={},probes=[dict(name='p',dir='E',target_y_range=[8,0])]))
