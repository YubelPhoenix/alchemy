"""False-green regressions in the shared static review pipeline."""
import sys
from pathlib import Path
import pytest
import forge_qa
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import forge_review as review


def test_missing_disk_build(tmp_path):
    r=forge_qa.disk_review({'id':'missing'},tmp_path)
    assert r['status']=='unverified' and len(r['missing'])==3


@pytest.mark.parametrize('bad',[{'prefab_damage':[{'cell':[1,1]}]}, {'reachability':{'status':'failed'}}])
def test_disk_failure_propagates(tmp_path,monkeypatch,bad):
    for n in ('map.txt','metatiles.tsv','shapes.tsv'): (tmp_path/n).touch()
    monkeypatch.setattr(forge_qa.mapfab,'check',lambda *a: (dict(status='failed',structural=[],**bad),None))
    assert forge_qa.disk_review({},tmp_path)['status']=='failed'


def test_composition_or_puzzle_not_complete():
    assert forge_qa.review_status({'puzzle':{'status':'unverified'}})=='unverified'
    assert forge_qa.review_status({'composition':{'status':'review-required'}})=='unverified'
    assert forge_qa.review_status({'x':{'status':'failed'},'y':{'status':'unverified'}})=='failed'


@pytest.mark.parametrize('checks',[[],[{'id':'x','kind':'battle'},{'id':'x','kind':'battle'}], [{'id':'x','kind':'battle','command':'anything'}], [{'id':'x','kind':'map','spec':'s'}]])
def test_reject_invalid_inventories(checks):
    with pytest.raises(ValueError): review.validate(dict(schema=1,name='x',checks=checks))


def test_battle_exit_zero_is_not_enough():
    assert review.state({'exit_code':0,'report':{'problems':['bad']}},'battle')=='failed'
    assert review.state({'exit_code':0,'report':{'problems':[]}},'battle')=='unverified'
    assert review.state({'exit_code':0,'report':{'problems':[],'enemy_rows':1,'formations':1}},'battle')=='static_pass'


def test_timeout_and_incomplete_artifact_never_pass():
    assert review.state({'status':'unverified','report':{'status':'passed'}},'map')=='unverified'
    assert review.state({'exit_code':0,'report':None},'quest')=='unverified'
    assert review.state({'exit_code':0,'report':{'status':'passed','manual_edits':[1]}},'map')=='unverified'
    assert review.state({'exit_code':0,'report':{'status':'passed','settlement_composition':{'status':'review-required'}}},'map')=='unverified'


def test_collision_findings_not_automatic_defects():
    assert review.state({'exit_code':0,'report':{'findings':[{'cls':'probable'}],'missed_known':[]}},'collision')=='unverified'
    assert review.state({'exit_code':0,'report':{'findings':[{'cls':'confirmed'}],'missed_known':[]}},'collision')=='failed'
    assert review.state({'exit_code':0,'report':{'findings':[],'missed_known':[]}},'collision')=='static_pass'


def test_incomplete_suite_never_accepted(monkeypatch):
    monkeypatch.setattr(review,'git_identity',lambda:{'head':'fixture'})
    monkeypatch.setattr(review,'check_one',lambda c,*a:dict(id=c['id'],status='static_pass',inputs={}))
    r=review.review(dict(schema=1,name='x',checks=[{'id':'battle','kind':'battle'}]),1)
    assert r['static_status']=='unverified' and r['native_status']=='unverified' and r['author_acceptance']=='not_evaluated'


def test_source_changes_invalidate_result(monkeypatch):
    states=iter([{'head':'old'},{'head':'new'}]); monkeypatch.setattr(review,'git_identity',lambda:next(states))
    monkeypatch.setattr(review,'check_one',lambda c,*a:dict(id=c['id'],status='static_pass',inputs={}))
    checks=[dict(id=k,kind=k,**{f:'placeholder' for f in review.FIELDS[k]}) for k in sorted(review.KINDS)]
    r=review.review(dict(schema=1,name='x',checks=checks),1)
    assert r['static_status']=='unverified' and not r['missing_check_kinds']


def test_world_regional_review_never_promoted_to_static_pass():
    report={'status':'review_required','regional_review':{'blockers':['actor budget']}}
    assert review.state({'exit_code':0,'report':report},'world')=='unverified'
    assert review.state({'exit_code':2,'report':report},'world')=='unverified'
