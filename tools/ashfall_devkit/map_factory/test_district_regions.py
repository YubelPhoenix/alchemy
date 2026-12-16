"""Authored districts constrain real native-donor lots, not shared paths."""
import copy,json
from pathlib import Path
import pytest
import townforge as tf
import mapfab as mf
import forge_qa as qa
ROOT=Path(tf.__file__).resolve().parents[3]

def town():
    return json.loads((ROOT/'docs/round319-evidence/Town-Input.json').read_text())

def test_legacy_recipe_unchanged():
    t=json.loads((ROOT/'docs/round318-evidence/Town-Input.json').read_text())
    assert tf.Plan(t,300).build().exterior_spec()==json.loads((ROOT/'docs/round307-evidence/Benchmark-Spec.json').read_text())

def test_actual_native_donor_regions_and_independent_audit():
    t=town(); p,attempts=tf.plan_candidates(t,[319,320]); assert p.seed==320
    assert [a['status'] for a in attempts]==['rejected','planned']
    s=p.exterior_spec(); b=mf.Builder(s); b.build()
    buildings=[p for p in b.m.placements if 'building' in b.lib.prefabs[p['prefab']]['tags']]
    assert len(buildings)==7 and len(p.npcs)==4 and len(b.outdoor_furnishing)==3
    assert qa.review_district_regions(s,buildings,36,36)['status']=='passed'
    reach=mf.reachability(b)['settlement']
    assert not reach['unreachable_entrances'] and not reach['invalid_actor_anchors']
    assert not reach['unreachable_required_walk_cells']
    for mutation in ('door','actor','region','lot','missing'):
        bad=copy.deepcopy(s); g=bad['generator']
        if mutation=='door':
            g['district_assignments']['homes']['doors'][0],g['district_assignments']['market']['doors'][0]=g['district_assignments']['market']['doors'][0],g['district_assignments']['homes']['doors'][0]
        elif mutation=='actor': bad['npcs'][0].update(x=2,y=30)
        elif mutation=='region': g['district_regions']['market']=[1,3,34,14]
        elif mutation=='lot': g['public_spaces'][0]['rect']=[1,20,9,9]
        else: g['district_assignments']['homes']['actors'].pop()
        assert qa.review_district_regions(bad,buildings,36,36)['status']=='failed'

@pytest.mark.parametrize('bad,reason',[(None,'all districts'),([1,1,34,14],'outside usable'),([1,15,34,14],'overlapping'),([True,3,34,14],'all districts')])
def test_invalid_regions(bad,reason):
    t=town();t['districts'][1]['region']=bad
    with pytest.raises(mf.FabError,match=reason): tf.Plan(t).build()

def test_bands_refuse_regions():
    t=town(); t['layout']='bands';t.pop('quality_limits')
    with pytest.raises(mf.FabError,match='regions require organic'): tf.Plan(t).build()


def branched():
    return json.loads((ROOT/'docs/round319-evidence/Branched-Input.json').read_text())


def test_native_donor_branched_streets_preserve_declared_routes():
    p,attempts=tf.plan_candidates(branched(),[321,322]); assert p.seed==322
    s=p.exterior_spec(); b=mf.Builder(s); b.build()
    assert len(p.doors)==7 and len(p.npcs)==4 and p.arrival==(1,19)
    assert s['settlement_review']['edge_exits']==[dict(cell=[0,19],id=1)]
    required=set(map(tuple,s['settlement_review']['required_walk_cells']))
    for route in branched()['street_network']['paths']:
        for (x,y),(a,c) in zip(route,route[1:]):
            assert {(i,j) for i in range(min(x,a),max(x,a)+1) for j in range(min(y,c),max(y,c)+1)}<=required
    r=mf.reachability(b); assert r['status']=='passed' and not r['settlement']['unreachable_required_walk_cells']
    assert len(b.outdoor_furnishing)==3

@pytest.mark.parametrize('bad,reason',[
    ([[[0,19],[15,18]]],'cardinal segments'),
    ([[[0,19],[15,19]],[[14,20],[14,25]]],'existing street'),
    ([[[0,19],[15,19],[15,2]]],'outside usable'),
    ([[[0,19],[15,19]],[[15,19],[14,19]]],'redundant branch'),
    ([[[0,19],[35,19]]],'outside usable'),
])
def test_street_network_refuses_bad_paths(bad,reason):
    t=branched(); t['street_network']['paths']=bad
    with pytest.raises(mf.FabError,match=reason): tf.Plan(t).build()
