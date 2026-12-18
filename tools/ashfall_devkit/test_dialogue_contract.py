import copy
from pathlib import Path
import pytest
from literary import dialogue_contract as d, review as r
import forge_review


def fixture():
    def path(seq, returned=False):
        return {'steps':[dict(kind='dialogue',context=x,actor=y) for x,y in seq], 'gaps':[], 'returned':returned}
    a=[('first','A'),('second','B')]; b=[('first','A'),('other','B')]
    source=dict(status='ordered_candidates',gaps=[],paths=[path([],True),path(a),path(b)])
    def variant(seq):return dict(branch=[],dialogue=[dict(context=x,speaker=y) for x,y in seq])
    receipts=[dict(plan='first',status='static_pass',paths=[variant(a)]),dict(plan='second',status='static_pass',paths=[variant(b)])]
    return source,receipts


def test_exact_full_dialogue_inventory():
    s,e=fixture(); result=d.compare(s,e,1)
    assert result['status']=='static_pass' and result['silent_paths']==[0] and result['uncovered_paths']==[]
    assert [v['matching_source_paths'] for v in result['variants']]==[[1],[2]]


@pytest.mark.parametrize('mutation',['prefix','suffix','actor','reorder','missing_variant','extra_variant','partial','gap','silent','silent_count','failed_event','empty_event','unknown_message','menu_only'])
def test_reject_incomplete_or_wrong_dialogue(mutation):
    s,e=fixture(); a=e[0]['paths'][0]['dialogue']; count=1
    if mutation=='prefix':a.pop()
    elif mutation=='suffix':a.pop(0)
    elif mutation=='actor':a[0]['speaker']='B'
    elif mutation=='reorder':a.reverse()
    elif mutation=='missing_variant':e.pop()
    elif mutation=='extra_variant':e[0]['paths'].append(dict(branch=['extra'],dialogue=[]))
    elif mutation=='partial':s['status']='partial'
    elif mutation=='gap':s['paths'][1]['gaps']=['unknown call']
    elif mutation=='silent':s['paths'][0]['returned']=False
    elif mutation=='silent_count':count=0
    elif mutation=='failed_event':e[0]['status']='failed'
    elif mutation=='empty_event':e[0]['paths']=[]
    elif mutation=='unknown_message':s['paths'][1]['steps'][0]['context']=None;a[0]['context']=None
    elif mutation=='menu_only':s['paths'][0]['steps']=[dict(kind='menu_response')]
    assert d.compare(s,e,count)['status']=='failed'


def test_identical_source_dialogue_explicitly_reports_multiple_paths():
    s,e=fixture();s['paths'].append(copy.deepcopy(s['paths'][1]))
    result=d.compare(s,e,1)
    assert result['status']=='static_pass' and result['variants'][0]['matching_source_paths']==[1,3]


@pytest.mark.parametrize('scene,speaking,variants',[('xian',2,2),('tolbi',4,4),('kalay',2,2)])
def test_real_contracts(scene,speaking,variants):
    p=r.ROOT/f'docs/round419-evidence/{scene}-dialogue-contract.json'
    result=d.evaluate(p)
    assert result['status']=='static_pass',result['errors']
    assert len(result['speaking_paths'])==speaking and len(result['variants'])==variants
    assert result['native_status']=='unverified' and result['literary_acceptance']=='not_evaluated'
    assert forge_review.state(dict(exit_code=0,report=result),'dialogue_contract')=='static_pass'
    assert forge_review.state(dict(exit_code=0,report=dict(result,native_status='passed')),'dialogue_contract')=='unverified'


def test_swapped_menu_answers_rejected_even_with_matching_text():
    s,e=fixture()
    for i,answer in enumerate(('yes','no')):
        s['paths'][i+1]['steps'].insert(1,dict(kind='menu_response',answer=answer))
        e[i]['paths'][0]['branch']=[(0,answer)]
    assert d.compare(s,e,1)['status']=='static_pass'
    e[0]['paths'][0]['branch']=[(0,'no')]
    assert d.compare(s,e,1)['status']=='failed'


def test_bound_tolbi_contract_uses_correct_native_map(tmp_path):
    import json
    p=r.ROOT/'docs/round427-evidence/tolbi-bound-contract.json'
    result=d.evaluate(p)
    assert result['status']=='static_pass' and result['scene_binding_status']=='static_pass'
    assert all(x['map']=='Field_Map119' and x['required'] for x in result['scene_bindings'])
    old=json.loads((r.ROOT/'docs/round419-evidence/tolbi-dialogue-contract.json').read_text())
    old['native_scene']='SceneId_Tolbi';bad=tmp_path/'wrong-map.json';bad.write_text(json.dumps(old))
    result=d.evaluate(bad)
    assert result['status']=='failed' and result['scene_binding_status']=='failed'
    assert all(x['map']=='Field_Map122' for x in result['scene_bindings'])
