"""Native donor transition and cross-forge reservation regressions; no playable source."""
import copy,json
from pathlib import Path
import pytest
import mapfab as mf
import townforge as tf
import forge_qa as qa
ROOT=Path(mf.__file__).resolve().parents[3]
LIB=str(ROOT/'docs/round293-evidence/benchmark.tsv')

def spec():
    lib=mf.Library(LIB,mixed=True)
    rev={n:lib.terrain_review(n)['sha256'] for n in ('grass','water','shore_w')}
    return dict(id='shore_fixture',label='ShoreFixture',library=LIB,composite=True,size=[12,10],
                sections=[dict(name='base',ops=[dict(op='fill',terrain='grass'),
                  dict(op='boundary',terrain='water',reviewed_sha256=rev['water']),
                  dict(op='exit',id=1,rect=[0,5,1,1]),
                  dict(op='shoreline',water='water',rect=[11,1,1,8],variants={'W':dict(terrain='shore_w',sha256=rev['shore_w'])})])],
                entrances=[dict(id=1,x=1,y=5)],settlement_review=dict(entry_id=1,edge_exits=[dict(cell=[0,5],id=1)]))

def test_shoreline_preserves_collision_and_flags_other_directions():
    s=spec(); b=mf.Builder(s); b.build(); control=copy.deepcopy(s);control['sections'][0]['ops'].pop()
    before=mf.Builder(control);before.build()
    assert len(b.shoreline_cells)==8
    assert [c[1] for c in b.m.layers[0]]==[c[1] for c in before.m.layers[0]]
    assert [b.tables.shapes[c[2]] for c in b.m.layers[0]]==[before.tables.shapes[c[2]] for c in before.m.layers[0]]
    assert mf.reachability(b)==mf.reachability(before)
    assert qa.qa_spec(s)['checks']['water_edges']['count']==qa.qa_spec(control)['checks']['water_edges']['count']-8
    assert qa.qa_spec(s)['checks']['shoreline']['status']=='review-required'

def test_shoreline_refuses_missing_masks_and_stale_donor():
    s=spec();s['sections'][0]['ops'][-1]['rect']=[0,0,12,10]
    with pytest.raises(mf.FabError,match='missing directional donor'):mf.Builder(s).build()
    s=spec();s['sections'][0]['ops'][-1]['variants']['W']['sha256']='stale'
    with pytest.raises(mf.FabError,match='stale donor'):mf.Builder(s).build()

def test_shoreline_refuses_noncanonical_mask_and_raised_target():
    s=spec();op=s['sections'][0]['ops'][-1];op['variants']['WN']=op['variants'].pop('W')
    with pytest.raises(mf.FabError,match='canonical'):mf.Builder(s).build()
    s=spec();s['sections'].append(dict(name='raise',elevation=4,ops=[s['sections'][0]['ops'].pop()]))
    with pytest.raises(mf.FabError,match='raised projection'):mf.Builder(s).build()

def test_shoreline_does_not_hide_overwritten_cells():
    s=spec();s['sections'][0]['ops'].append(dict(op='fill',terrain='grass',rect=[11,4,1,1]))
    r=qa.qa_spec(s);assert r['checks']['shoreline']['status']=='failed';assert [11,4] in r['checks']['shoreline']['overwritten']

def test_strict_isolated_single_cell_is_retained():
    s=spec();s['sections'][0]['ops'].extend(dict(op='stash',at=[x,y],cells=[['wall']]) for x,y in [(4,3),(4,5),(3,4),(5,4)])
    r=qa.qa_spec(s)['checks']['islands']
    assert r['status']=='review-required' and any(v['cells']==1 and [4,4]==v['at'] for v in r['found'])

def test_clustered_lots_share_assetforge_anchor_clearance():
    t=json.loads((ROOT/'docs/round293-evidence/Town-Input.json').read_text());t['library']=LIB
    p=tf.Plan(t).build();s=p.exterior_spec();b=mf.Builder(s);b.build()
    assert len(p.doors)==7 and len(p.npcs)==4 and len(b.outdoor_furnishing)==3
    halo={(n['x']+dx,n['y']+dy) for n in s['entrances']+s['npcs']+s['targets'] for dx in (-1,0,1) for dy in (-1,0,1)}
    for lot in p.landscape_lots:
        x,y,w,h=lot['rect'];assert not halo&{(a,c) for a in range(x,x+w) for c in range(y,y+h)}


def test_shoreline_surviving_art_with_changed_adjacency_fails():
    s=spec();s['sections'][0]['ops'].append(dict(op='fill',terrain='water',rect=[10,4,1,1]))
    r=qa.qa_spec(s)['checks']['shoreline']
    assert r['status']=='failed' and not r['overwritten']
    assert dict(cell=[11,4],expected='W',actual='') in r['changed_masks']


def layered_spec():
    s=spec();s['library']=str(ROOT/'docs/round306-evidence/benchmark.tsv')
    lib=mf.Library(s['library'],mixed=True); r=lib.shoreline_art_review('shore_n')
    s['sections'][0]['ops'][-1]=dict(op='shoreline',water='water',rect=[1,9,10,1],
        variants={'N':dict(terrain='shore_n',sha256=r['ground_sha256'],upper_sha256=r['sha256'])})
    return s


def test_layered_shoreline_preserves_behavior_and_shape():
    s=layered_spec();b=mf.Builder(s);b.build();control=copy.deepcopy(s);control['sections'][0]['ops'].pop()
    a=mf.Builder(control);a.build()
    assert len(b.shoreline_cells)==10
    for li in range(3):
        assert [c[1] for c in b.m.layers[li]]==[c[1] for c in a.m.layers[li]]
        assert [b.tables.shapes[c[2]] for c in b.m.layers[li]]==[a.tables.shapes[c[2]] for c in a.m.layers[li]]
    assert mf.reachability(b)==mf.reachability(a)
    assert qa.qa_spec(s)['checks']['shoreline']['status']=='review-required'
    assert all(2 in r['upper'] for r in b.shoreline_cells.values())


def test_layered_shoreline_refuses_unreviewed_overhead():
    s=layered_spec(); d=s['sections'][0]['ops'][-1]['variants']['N'];d.pop('upper_sha256')
    with pytest.raises(mf.FabError,match='overhead context'):mf.Builder(s).build()
    d['upper_sha256']='stale'
    with pytest.raises(mf.FabError,match='stale layered donor'):mf.Builder(s).build()
