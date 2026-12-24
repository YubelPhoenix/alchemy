import pytest
from djinn_state import catalogue,review

def contract(active=1,entry=None,target=True):
    return dict(schema=1,unit=0,element=0,index=0,held=1,set=active,recovery=[] if entry is None else [dict(element=0,index=0,unit=0,turns=entry)],target_ok=target)

def test_catalogue():
    rows=catalogue();assert len(rows)==36                                      # seven each as it was, and the author's eight
    assert rows[0]['name']=='Mire' and rows[0]['ability']==300 and rows[0]['bonuses']['hp']==12
    assert rows[1]['name']=='Blight' and rows[1]['ability']==301

def test_unleash_set_roundtrip():
    a=review(contract());assert a['result']=='unleash' and a['set_after']==0 and a['recovery_after'][0]['turns']==-1
    b=review(contract(0,-1));assert b['result']=='set' and b['set_after']==1 and b['recovery_after']==[]

@pytest.mark.parametrize('turns',[-2,1,2,62])
def test_recovering(turns):
    a=review(contract(0,turns));assert a['result']=='reported' and a['set_after']==0 and a['recovery_after'][0]['turns']==turns

def test_target_refused():
    assert review(contract(target=False))['set_after']==1

def test_invalid():
    with pytest.raises(ValueError):review(contract(1,-1))
    with pytest.raises(ValueError):review(dict(contract(),index=7))

def test_ability_identity():
    a,b=catalogue()[:2]
    assert a['ability_fields']['effect']=='ABILITY_EFFECT_GROUND'
    assert b['ability_fields']['effect']=='ABILITY_EFFECT_VENOM'

def test_class_threshold():
    from djinn_state import class_for
    assert class_for(0,[0,0,0,0])['class_id']==1
    assert class_for(0,[1,0,0,0])['class_id']==1
    assert class_for(0,[2,0,0,0])['class_id']==2
    assert class_for(0,[4,0,0,0])['class_id']==3
    assert class_for(0,[2,0,0,0],True)['class_id']==200
    assert class_for(5,[2,0,0,0])['class_id']==202

def test_mixed_class():
    from djinn_state import class_for
    assert class_for(0,[0,1,0,0])['series']==3
    assert class_for(0,[0,1,1,0])['series']==3
    assert class_for(0,[0,1,1,0])['levels']==[54,13,11,2]
    with pytest.raises(ValueError):class_for(0,[11,0,0,0])
