"""Townforge tier/communal lot contracts: detached fixtures, never installed maps."""
import copy
import json
from pathlib import Path
import pytest
import mapfab as mf
import townforge as tf
import forge_qa
import sim

ROOT=Path(tf.__file__).resolve().parents[3]

@pytest.fixture(scope='module')
def town():
    return json.loads((ROOT/'docs/round274-evidence/Terrace-Input.json').read_text())

@pytest.fixture(scope='module')
def generated(town):
    p=tf.Plan(town).build();s=p.exterior_spec();b=mf.Builder(s);b.build()
    return p,s,b


def test_tiered_routes_and_independent_stairs(generated):
    p,s,b=generated; fm=mf.FabMap(b)
    start=(s['entrances'][0]['x'],s['entrances'][0]['y'])
    seen,_=sim.reach(fm,[start]); ey=p.edge_y; W=b.m.W
    assert len(p.doors)==6 and len({d['y'] for d in p.doors})==6
    assert all((e['x'],e['y']) in seen for e in s['entrances']+s['npcs'])
    for e in s['entrances']+s['npcs']:
        assert b.tables.shapes[b.m.layers[0][e['y']*W+e['x']][2]][1]==(4 if e['y']<=ey else 0)
    stairs=[{(sx+k,ey-r) for k in p.terrace_op['treads'] for r in (0,1)} for sx in p.terrace_op['stairs']]
    for closed in stairs:
        open_route,_=sim.reach(fm,[start],dynamic_blocked=closed)
        assert all((e['x'],e['y']) in open_route for e in s['entrances'])
    closed,_=sim.reach(fm,[start],dynamic_blocked=set.union(*stairs))
    assert all((e['x'],e['y']) not in closed for e in s['entrances'] if e['y']<ey)


def test_public_space_rings_and_authored_well(generated):
    p,s,b=generated; review=mf.reachability(b)['settlement']
    assert not review['unreachable_required_walk_cells']
    assert len(s['settlement_review']['required_walk_cells'])==52
    assert len(p.public_spaces)==2
    for space in p.public_spaces:
        for x,y in space['walking_ring']:
            assert b.m.reserved[y*b.m.W+x]
        fx,fy=space['feature_at']
        for dx,dy in space['solid_cells']:
            assert b.m.layers[0][(fy+dy)*b.m.W+fx+dx][1]==255
    # Non-entrance walk cells may not pass merely because a neighbor is accessible.
    x,y=p.public_spaces[0]['walking_ring'][0]
    layers=[list(c) for c in b.m.layers]; k=y*b.m.W+x; a,_,z=layers[0][k]
    layers[0][k]=(a,255,z)
    assert (x,y) in mf.reachability(b,layers)['settlement']['unreachable_required_walk_cells']


def test_unfinished_perimeter_is_not_a_pass(generated):
    _,s,_=generated;qa=forge_qa.qa_spec(s)
    assert qa['checks']['entrances']['status']=='passed'
    assert qa['checks']['incomplete_buildings']['status']=='passed'
    assert qa['checks']['reachability']['status']=='failed'
    assert qa['checks']['reachability']['settlement']['undeclared_open_edges']
    assert qa['checks']['settlement_composition']['status']=='review-required'


def test_bad_stairs_and_space_requests(town):
    for key,value,match in [('columns',[9,10],'overlapping'),('treads',[0,2],'contiguous'),('height',3,'height')]:
        t=copy.deepcopy(town);t['terrace'][key]=value
        with pytest.raises(mf.FabError,match=match): tf.Plan(t).build()
    t=copy.deepcopy(town);t['spaces'][1].pop('solid_cells')
    with pytest.raises(mf.FabError,match='authored solid replacement'): tf.Plan(t).build()
    t=copy.deepcopy(town);t['spaces'][0]['size']=[7,7]
    with pytest.raises(mf.FabError,match='full walking ring'): tf.Plan(t).build()
    t=copy.deepcopy(town);t['spaces'][0]['size']=[64,64]
    with pytest.raises(mf.FabError,match='cannot fit garden'): tf.Plan(t).build()


def test_invalid_required_cell_contract(generated):
    _,s,_=generated;t=copy.deepcopy(s);t['settlement_review']['required_walk_cells'].append([-1,0])
    with pytest.raises(mf.FabError,match='invalid required walk cells'): mf.validate(t)
