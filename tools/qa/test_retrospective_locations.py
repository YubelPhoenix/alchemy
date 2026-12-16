import copy
import json
from retrospective_locations import ROOT, REVIEW, check, current_maps


def data():
    return json.loads(REVIEW.read_text()), current_maps(), {r['id'] for r in json.loads((ROOT/'docs/ashfall-master-tracker.json').read_text())['entries']}


def test_exact_scope():
    d,m,t=data(); assert set(range(186,254)) <= set(m)
    assert not check(d,m,t)
    assert {r['row'] for r in d['registered_maps'] if r['owner']=='maritime-e3'}=={244,245,246,248,249,250}
    assert {r['row'] for r in d['registered_maps'] if r['owner']=='rift'} >= {194,195,251,252,253}
    assert next(r for r in d['registered_maps'] if r['row']==247)['owner']=='mournhollow'


def test_fails_closed():
    d,m,t=data()
    next_row=max(m)+1;m[next_row]=['NewDungeon'];assert check(d,m,t)
    del m[next_row];m[194]=['ChangedScene'];assert check(d,m,t)
    d,m,t=data();d['registered_maps'].append(copy.deepcopy(d['registered_maps'][0]));assert check(d,m,t)
    d,m,t=data();d['registered_maps'][0]['owner']='missing';assert check(d,m,t)
