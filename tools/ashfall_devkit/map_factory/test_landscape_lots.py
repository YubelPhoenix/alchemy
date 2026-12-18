"""Townforge -> Assetforge reservation contract, using native donors."""
import copy,json
from pathlib import Path
import pytest
import mapfab as mf
import townforge as tf

ROOT=Path(tf.__file__).resolve().parents[3]
@pytest.fixture(scope='module')
def town():
    return json.loads((ROOT/'docs/round292-evidence/Town-Input.json').read_text())

def test_reserved_lots_and_actual_furnishing(town):
    p=tf.Plan(town).build();s=p.exterior_spec();b=mf.Builder(s);b.build()
    lots=p.landscape_lots
    assert len(lots)==len(b.outdoor_furnishing)==3
    assert len(p.doors)==5 and len(p.npcs)==4
    for lot,placement in zip(lots,b.outdoor_furnishing):
        x,y,w,h=lot['rect']; px,py=placement['at'];prop=lot['props'][0]
        assert x+1<=px and y+1<=py and px+prop['w']<x+w and py+prop['h']<y+h
        assert placement['elevation']==lot['elevation']
    review=mf.reachability(b)['settlement']
    assert not review['unreachable_entrances'] and not review['invalid_actor_anchors']
    assert not review['unreachable_required_walk_cells']
    assert s['generator']['landscape_lots']==lots

def test_reject_stale_donor_and_undersized_lot(town):
    t=copy.deepcopy(town);t['landscaping'][0]['props'][0]['reviewed_outdoor']['sha256']='stale'
    with pytest.raises(mf.FabError,match='matching reviewed donor'):tf.Plan(t).build()
    t=copy.deepcopy(town);t['landscaping'][0]['size']=[4,5]
    with pytest.raises(mf.FabError,match='complete approach ring'):tf.Plan(t).build()

def test_reject_unknown_district_or_legacy_mode(town):
    t=copy.deepcopy(town);t['landscaping'][0]['district']='missing'
    with pytest.raises(mf.FabError,match='unknown district'):tf.Plan(t).build()
    t=copy.deepcopy(town);t['layout']='bands'
    with pytest.raises(mf.FabError,match='require organic'):tf.Plan(t).build()

def test_reject_impossible_lot(town):
    t=copy.deepcopy(town);t['landscaping'][0]['size']=[40,40]
    with pytest.raises(mf.FabError,match='cannot fit lot'):tf.Plan(t).build()

def test_tagged_terrain_boundary_does_not_hide_shore_defect():
    import forge_qa
    s=json.loads((ROOT/'docs/round292-evidence/Benchmark-Spec.json').read_text())
    r=forge_qa.qa_spec(s)
    assert r['checks']['reachability']['status']=='passed'
    assert r['checks']['water_edges']['status']=='failed' and r['checks']['water_edges']['count']>0
    assert r['checks']['islands']['status']=='review-required'
    assert r['status']=='failed'
