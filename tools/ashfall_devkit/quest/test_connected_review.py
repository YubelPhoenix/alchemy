import copy
import json
from pathlib import Path
import shutil
import sys
import pytest
from connected_review import connected

ROOT=Path(__file__).resolve().parents[3]
PLAN=ROOT/'docs/round418-evidence/connected-plan.json'

def plan(): return json.loads(PLAN.read_text())

def fixture(tmp_path):
    p=plan(); r=connected(p,ROOT)
    for path in r['inputs']:
        src=Path(path); dst=tmp_path/src.relative_to(ROOT); dst.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(src,dst)
    return tmp_path

def modify(root,q,fn):
    path=root/'docs/quests'/f'{q}.json'; cfg=json.loads(path.read_text()); fn(cfg); path.write_text(json.dumps(cfg))

def test_original_route_witnesses():
    r=connected(plan(),ROOT); assert r['status']=='static_pass',r
    assert len(r['inventory']['quests'])==11
    assert len(r['inventory']['dependencies'])==32
    assert sum(d['producer'] is not None for d in r['inventory']['dependencies'])==15
    case=r['review']['cases'][0]
    assert (case['states'],case['transitions'])==(21,170)
    assert {k:len(v) for k,v in case['goal_witnesses'].items()}=={'named':8,'sealed':10}
    assert r['native_status']=='unverified'

@pytest.mark.parametrize('mutation', ['seed','external_internal','missing_producer','physical','unknown_external'])
def test_reject_unsupported(mutation):
    p=plan()
    if mutation=='seed': p['progression_review']['cases'][0]['flags']=['eldermere_levy__resolved']
    if mutation=='external_internal': p['external_flags']=['FLAG_ELDERMERE_LEVY_RESOLVED']
    if mutation=='missing_producer': p['selected'].remove('eldermere_levy')
    if mutation=='physical': p['selected'].append('hollow_crown')
    if mutation=='unknown_external': p['progression_review']['cases'][0]['external_flags']=['FLAG_ELDERMERE_LEVY_RESOLVED']
    assert connected(p,ROOT)['status']=='failed'

@pytest.mark.parametrize('mutation',['alias','duplicate_dispatch','bypass','archive_removed','repeat_spent','source_unbound'])
def test_mutations(tmp_path,mutation):
    repo=fixture(tmp_path)
    if mutation=='alias':
        path=repo/'games/tbs/include/flags.h'; text=path.read_text().replace('0xb9a','0xb99');path.write_text(text)
    if mutation=='duplicate_dispatch': modify(repo,'eldermere_levy',lambda c:c['npcs'].append(copy.deepcopy(c['npcs'][0])))
    if mutation=='bypass': modify(repo,'varethia_hearing',lambda c:c['npcs'][0]['script'].append({'set':'admitted'}))
    if mutation=='archive_removed': modify(repo,'varethia_hearing',lambda c:c['npcs'][1]['when'][1]['script'].pop())
    if mutation=='repeat_spent': modify(repo,'dunrath_records',lambda c:c['npcs'][2]['when'][0]['script'].extend([{'give_coins':120},{'take_coins':120}]))
    if mutation=='source_unbound':
        path=repo/'games/tbs/src/scene/quest_varethia_hearing.inc';path.write_text(path.read_text().replace('FLAG_ELDERMERE_LEVY_RESOLVED','FLAG_TEST'))
    r=connected(plan(),repo);assert r['status']=='failed',r


def test_limit_is_not_pass():
    p=plan();p['progression_review']['max_states']=2
    r=connected(p,ROOT);assert r['status']=='unverified' and r['review']['limits']


def test_director_adapter(tmp_path):
    sys.path.insert(0,str(ROOT/'tools/ashfall_devkit'))
    import forge_review as fr
    result=fr.check_one(dict(id='linked',kind='quest_connected',plan=str(PLAN)),30,tmp_path)
    assert result['status']=='static_pass',result
    assert str(ROOT/'games/tbs/include/flags.h') in result['inputs']
    assert fr.state({'exit_code':0,'report':{'status':'static_pass','changed_inputs':['altered']}},'quest_connected')=='failed'


def test_undeclared_symbol_alias_cannot_seed_internal(tmp_path):
    repo=fixture(tmp_path)
    path=repo/'games/tbs/include/flags.h'
    path.write_text(path.read_text()+'\n#define FLAG_RECOVERY_TEST_ALIAS 0xb99\n')
    p=plan(); p['external_flags']=['FLAG_RECOVERY_TEST_ALIAS']; p['progression_review']['cases'][0]['external_flags']=p['external_flags']
    assert connected(p,repo)['status']=='failed'
