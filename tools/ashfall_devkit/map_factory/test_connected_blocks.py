"""Conservative neighborhood graph, explicit seed retries and donor provenance."""
import copy,json
from pathlib import Path
import pytest
import mapfab as mf
import townforge as tf
import forge_qa as qa
ROOT=Path(mf.__file__).resolve().parents[3]


def town():
    t=json.loads((ROOT/'docs/round293-evidence/Town-Input.json').read_text())
    t['connected_blocks']=True
    t['districts'][0]['min_distinct_buildings']=4
    t['districts'][1]['min_distinct_buildings']=2
    return t


def test_conservative_ground_rejects_split_even_with_multiple_network_seeds():
    area={(x,y) for x in range(5) for y in range(5)}
    network={(0,2),(4,2)}
    assert tf.connected_public_ground(area,{(2,0),(2,1)},network)
    assert not tf.connected_public_ground(area,{(2,y) for y in range(5)},network)
    assert not tf.connected_public_ground(area,network,network)


def test_diversity_and_bounded_retry_actual_native_donors():
    p,attempts=tf.plan_candidates(town(),[292,300])
    assert p.seed==300 and [a['status'] for a in attempts]==['rejected','planned']
    s=p.exterior_spec(); b=mf.Builder(s); b.build()
    assert len(p.doors)==7 and len(p.npcs)==4 and len(b.outdoor_furnishing)==3
    assert s['settlement_review']['connected_blocks'] is True
    assert len(s['generator']['district_building_diversity']['homes']['donors'])==4
    review=qa.qa_spec(s)['checks']['building_diversity']; assert review['status']=='passed'
    s['generator']['district_building_diversity']['homes']['donors'].pop()
    assert qa.qa_spec(s)['checks']['building_diversity']['status']=='failed'
    s['generator']['district_building_diversity']['homes']['door_ids']=['invalid']
    assert qa.qa_spec(s)['checks']['building_diversity']['status']=='failed'


def test_seed_candidates_refuse_invalid_requests_not_retry_contract_errors():
    with pytest.raises(mf.FabError,match='distinct integers'):tf.plan_candidates(town(),[1,1])
    t=town();t['districts'][0]['min_distinct_buildings']=5
    with pytest.raises(mf.FabError,match='impossible min_distinct_buildings'):tf.plan_candidates(t,[292,300])
    with pytest.raises(mf.FabError,match='no seed fits.*292'):tf.plan_candidates(town(),[292])


def test_strict_provenance_preserves_all_prefab_pockets_and_rejects_public_isolation():
    s=json.loads((ROOT/'docs/round293-evidence/Benchmark-Spec.json').read_text())
    s['settlement_review']['connected_blocks']=True
    r=qa.qa_spec(s)['checks']; assert r['islands']['isolated_cells']==51
    assert r['islands']['prefab_owned_cells']==51 and r['islands']['non_prefab_cells']==0
    assert r['block_topology']['status']=='review-required'
    assert len(r['island_provenance']['prefab_cells'])==51
    # Deliberately enclose a formerly public grass cell. Do not waive it as a roof.
    s['sections'].insert(-1,dict(name='broken_public_ground',ops=[dict(op='stash',at=[x,y],cells=[['wall']]) for x,y in [(19,27),(19,29),(18,28),(20,28)]]))
    r=qa.qa_spec(s)['checks']
    assert any(p['cell']==[19,28] for p in r['island_provenance']['non_prefab_cells'])
    assert r['block_topology']['status']=='failed'


def test_connected_blocks_contract_rejects_nonboolean():
    s=json.loads((ROOT/'docs/round293-evidence/Benchmark-Spec.json').read_text());s['settlement_review']['connected_blocks']='true'
    with pytest.raises(mf.FabError,match='connected_blocks must be boolean'):mf.Builder(s)
