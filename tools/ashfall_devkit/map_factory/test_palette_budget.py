"""Resource headroom and exact-color generation contracts (detached only)."""
import copy
import json
from pathlib import Path
import pytest
import composite
import mapfab as mf


def test_capacity_counts_transparency_and_fixed_rows():
    c=composite.Composite()
    c.rows=[[(0,0,0),(8,16,24)]+[None]*14,[(0,0,0)]*16]
    c.fixed=1
    c.vrow_rgb=[[(0,0,0),(8,16,24)]+[(0,0,0)]*14]
    c.vrow_used=[{1}];c.vrow_home={0:0}
    r=c.palette_capacity()
    assert r['free_rows']==12 and r['writable_slots_in_allocated_rows']==0
    assert r['source_color_references']==1 and r['changed_color_references']==0
    assert r['rows'][0]['allocated_slots']==1 and r['rows'][0]['fixed']
    assert r['rows'][0]['source_referenced_slots']==1


def test_capacity_measures_actual_color_delta():
    c=composite.Composite();c.rows=[[(0,0,0),(8,16,24)]+[None]*14]
    c.vrow_rgb=[[(0,0,0),(16,16,24)]+[(0,0,0)]*14]
    c.vrow_used=[{1}];c.vrow_home={0:0};c.tolerance=16
    r=c.palette_capacity();assert r['max_channel_error']==8 and r['changed_color_references']==1
    assert r['writable_slots_in_allocated_rows']==14


def test_contract_validation_and_actual_limits():
    for c in ({},{'unknown':0},{'max_tiles':True},{'max_palette_rows':15},{'max_channel_error':-1},{'max_animation_frames':513}):
        with pytest.raises(mf.FabError):mf.validate_resource_budget(c)
    c=dict(palette_rows=14,tiles=358,animation_frames_in_sheet_d=5,palette_capacity={'max_channel_error':0},unresolved_tile_words=0,rows_beyond_map_palette=0)
    assert mf.review_resource_budget(c,{'max_palette_rows':14,'max_channel_error':0})['status']=='passed'
    r=mf.review_resource_budget(c,{'max_palette_rows':13,'max_animation_frames':4})
    assert r['status']=='failed' and len(r['violations'])==2
    c['unresolved_tile_words']=1
    assert mf.review_resource_budget(c,{'max_palette_rows':14})['status']=='failed'


def test_real_budget_refusal_and_render_parity():
    s=json.loads((mf.ROOT/'docs/round273-evidence/Boundary-Fixture.json').read_text())
    a=mf.Builder(s);a.build(); budget=a.comp.report()
    s['resource_budget']=dict(max_palette_rows=budget['palette_rows'],max_tiles=budget['tiles'],max_channel_error=0)
    b=mf.Builder(s);b.build()
    assert b.resource_budget['status']=='passed' and mf.render(a).tobytes()==mf.render(b).tobytes()
    assert a.m.layers==b.m.layers
    s['resource_budget']['max_tiles']=1
    with pytest.raises(mf.FabError,match='resource budget: max_tiles'):mf.Builder(s).build()


def test_capacity_retains_encoded_color_error_after_new_slot():
    c=composite.Composite();c.rows=[[(0,0,0),(8,16,24),(16,16,24)]+[None]*13]
    c.vrow_rgb=[[(0,0,0),(16,16,24)]+[(0,0,0)]*14]
    c.vrow_used=[{1}];c.vrow_home={0:0};c.tolerance=8
    c.vtiles=[(0,(1,)*64)];c.tiles.append((1,)*64);c.vtile_final={0:(0,1)}
    assert c.palette_capacity()['max_channel_error']==8


def test_exact_donor_trial_is_private_and_respects_row_limit():
    import assetforge as af
    spec=json.loads((mf.ROOT/'docs/round275-evidence/Fixture-Spec.json').read_text())
    p=spec['sections'][-1]['ops'][0]['props'][0]; r=af.verify_outdoor(p)
    c=composite.Composite(); before=copy.deepcopy(c.__dict__)
    trial=af.exact_palette_trial(c,p,r,14)
    assert trial is not None and c.__dict__==before
    assert af.exact_palette_trial(c,p,r,0) is None and c.__dict__==before
    trial.finalize()
    assert trial.palette_capacity()['max_channel_error']==0
    with pytest.raises(mf.FabError,match='fresh composite'):
        af.exact_palette_trial(trial,p,r,14)
