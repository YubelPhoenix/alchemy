import copy
import pytest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import battleforge as bf
import reward_feedback as rf
import progressionforge as pf

@pytest.fixture(scope='module')
def source(): return bf.load(),pf.load()

@pytest.fixture
def contract():
    return dict(schema=1,formation=195,enemy_ids=[23],party=[dict(unit=0,xp=0,level=1),dict(unit=1,xp=0,level=1),dict(unit=2,xp=194,level=4),dict(unit=3,xp=3226,level=10)],survivors=[0,1,2,3],coins=120,outcome='victory',reward_policy='ordinary_no_djinn_bonus')

def test_ordinary_reward(source,contract):
    r=rf.review(contract,*source)
    assert r['coins']==230 and r['defeated']==1 and r['enemy_rows']=={15:1}
    assert r['party']==[dict(unit=0,xp=240,level=4),dict(unit=1,xp=240,level=4),dict(unit=2,xp=434,level=5),dict(unit=3,xp=3466,level=10)]

def test_survivor_only_and_coin_cap(source,contract):
    contract.update(survivors=[0,2],coins=999950)
    r=rf.review(contract,*source)
    assert r['coins']==999999 and r['party'][1]==contract['party'][1] and r['party'][3]==contract['party'][3]
    assert r['party'][0]['xp']==240 and r['party'][2]['xp']==434

@pytest.mark.parametrize('bad',[dict(formation=0),dict(enemy_ids=[23,23]),dict(enemy_ids=[22]),dict(survivors=[]),dict(survivors=[1,1]),dict(survivors=[4]),dict(outcome='defeat'),dict(reward_policy='djinn_bonus'),dict(coins=1000000)])
def test_invalid_contract(source,contract,bad):
    contract.update(bad)
    with pytest.raises(ValueError):rf.review(contract,*source)

def test_stale_level(source,contract):
    contract['party'][0]['level']=2
    with pytest.raises(ValueError,match='XP/level'):rf.review(contract,*source)

def test_source_mismatch(source,contract):
    data=copy.deepcopy(source[0]);data['enemies'][15]['fields']['coins']+=1
    with pytest.raises(ValueError,match='source mismatch'):rf.review(contract,data,source[1])

def test_multiple_foes_and_duplicate_member_counts(source,contract):
    contract.update(formation=7,enemy_ids=[9,9,12])
    r=rf.review(contract,*source)
    assert r['defeated']==3 and r['enemy_rows']=={1:2,4:1}
    enemies=source[1]['enemies']; assert r['coins']==120+2*enemies[1]['coins']+enemies[4]['coins']
    assert r['party'][0]['xp']==3*(2*enemies[1]['xp']+enemies[4]['xp'])
    contract['enemy_ids']=[9,9,9,12]
    with pytest.raises(ValueError,match='formation source'):rf.review(contract,*source)
