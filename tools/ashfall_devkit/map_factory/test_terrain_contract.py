"""Native donor terrain contracts, detached fixtures only."""
import json
from pathlib import Path
import pytest
import mapfab as mf
import forge_qa


def test_legacy_thatch_path_donor_flags():
    lib=mf.Library('thatch',mixed=True)
    r=lib.terrain_review('cobble')
    assert r['status']=='review-required'
    assert any(f['kind']=='strong-repeat-seam' for f in r['flags'])
    assert len(r['seams'])==32
    assert lib.terrain_review('ground')['status']=='no-threshold-flags'
    assert r['sha256']==lib.terrain_review('cobble')['sha256']


def test_stucco_donor_special_collision():
    r=mf.Library('stucco').terrain_review('cobble')
    assert any(f['kind']=='nonflat-or-special-source' for f in r['flags'])


def boundary_spec():
    lib=mf.Library('veylan',mixed=True)
    return dict(id='boundary_fixture',label='BoundaryFixture',library='veylan',composite=True,size=[12,10],
                sections=[dict(name='base',rect=[0,0,12,10],ops=[dict(op='fill',terrain='grass'),
                    dict(op='path',terrain='path',points=[[0,5],[8,5]],width=1),
                    dict(op='boundary',terrain='water',reviewed_sha256=lib.terrain_review('water')['sha256']),
                    dict(op='exit',id=1,rect=[0,5,1,1])])],
                entrances=[dict(id=1,x=1,y=5)],settlement_review=dict(entry_id=1,edge_exits=[dict(cell=[0,5],id=1)]))


def test_boundary_preserves_only_declared_opening():
    s=boundary_spec(); b=mf.Builder(s); b.build(); r=mf.reachability(b)
    assert r['status']=='passed' and not r['settlement']['undeclared_open_edges']
    assert sum(c[1]==255 for c in b.m.layers[0])==39
    assert b.m.layers[0][5*12][1]==1


def test_boundary_rejects_reserved_edge_and_stale_review():
    s=boundary_spec(); s['sections'][0]['ops'][1]['points'][-1]=[11,5]
    with pytest.raises(mf.FabError,match='occupied or reserved'): mf.Builder(s).build()
    s=boundary_spec();s['sections'][0]['ops'][2]['reviewed_sha256']='stale'
    with pytest.raises(mf.FabError,match='stale'): mf.Builder(s).build()


def test_strict_ground_review_rejects_unreviewed():
    s=boundary_spec();s['terrain_review']={'strict':True,'reviewed':{}}
    with pytest.raises(mf.FabError,match='missing or stale'): mf.Builder(s).build()
    lib=mf.Library('veylan',mixed=True)
    s['terrain_review']['reviewed']={n:lib.terrain_review(n)['sha256'] for n in ('grass','path','water')}
    b=mf.Builder(s);b.build();assert mf.terrain_review_summary(b)['status']=='no-threshold-flags'


def test_pending_texture_review_is_not_green():
    s=dict(id='terrain_fixture',label='TerrainFixture',library='thatch',composite=True,size=[8,8],
           sections=[dict(name='base',ops=[dict(op='fill',terrain='cobble')])],
           entrances=[dict(id=1,x=1,y=1)],terrain_review={})
    r=forge_qa.qa_spec(s)
    assert r['status']=='unverified' and r['checks']['terrain_review']['pending']==['cobble']
