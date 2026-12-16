import copy,json
import pytest
import mapfab as mf
import assetforge as af
import dunforge
import forge_qa

E=mf.ROOT/'docs/round309-evidence'

def fixture(): return json.loads((E/'Dungeon-Input.json').read_text())

def test_chamber_diversity_and_focus(tmp_path):
    d=fixture(); d['architecture'][0]['furnishing'][2].update(focus=[31,10],radius=10)
    _,specs,plan,r=dunforge.generate(d,tmp_path)
    assert plan['architecture_review_only'] and r['status']=='passed'
    for a in r['architecture']:
        assert a['furnished_objects']==6 and len(a['furnished_cells'])==8
        assert a['chamber_furnishing'][2]['distinct_artwork']==2
        assert a['shortcuts'][0]['cells_saved']==42
        assert not a['missing_cells'] and not a['unexpected_cells']

def test_duplicate_art_cannot_meet_diversity():
    d=fixture(); group=d['architecture'][0]['furnishing'][2]; group['props']=[group['props'][0]]*2
    with pytest.raises(mf.FabError,match='artwork diversity'): dunforge.Dungeon(d).floor_spec(0)

def test_coordinate_duplicates_same_art():
    d=fixture(); p=d['architecture'][0]['furnishing'][0]['props'][0]; src=mf.Source.get(p['source'])
    for y in range(1,src.H-1):
        for x in range(1,src.W-1):
            if [x,y]==p['origin'] or src.cell(2,x,y)[0]!=src.cell(2,*p['origin'])[0]: continue
            q=copy.deepcopy(p);q['origin']=[x,y]
            try:r=af.outdoor_review(q)
            except mf.FabError: continue
            if r['edge_contacts'] or r['native_collision_differs']:continue
            q['reviewed_outdoor']={k:r[k] for k in ('sha256','edge_contacts')}
            assert q['reviewed_outdoor']['sha256']!=p['reviewed_outdoor']['sha256']
            assert af.upper_art_identity(q)==af.upper_art_identity(p)
            return
    pytest.fail('no duplicate native crate found')

def test_focus_must_belong_to_chamber():
    d=fixture(); d['architecture'][0]['furnishing'][0].update(focus=[0,0],radius=10)
    with pytest.raises(mf.FabError,match='focus'):dunforge.Dungeon(d).floor_spec(0)

def test_timed_preview_uses_supplied_scene(monkeypatch):
    d=fixture(); spec,_=dunforge.Dungeon(d).floor_spec(0); b=mf.Builder(spec);b.build();scene=mf.scene_data(b)
    scene.update(blendExpected=False,blendText=None,blendInventory=None,animText=None,animationInventory=dict(destinationTiles=[]))
    proj=mf.project(); monkeypatch.setattr(proj,'load',lambda *a: pytest.fail('donor reloaded'))
    br={};ar={};im,missing,_=proj.render_detailed(b.primary.row,scene_data=scene,animation_ticks=4,animation_report=ar,blend_report=br,dynamic_blend=True)
    assert br['state']['effect']=='none' and ar['channels']==0
    assert im.size==(b.m.W*16,b.m.H*16)

def test_furnishing_visibility_samples_actual_generated_records():
    import environmentforge as ef
    spec,_=dunforge.Dungeon(fixture()).floor_spec(0)
    a=mf.Builder(spec);a.build()
    base=copy.deepcopy(spec);base['sections'][0]['ops']=[o for o in base['sections'][0]['ops'] if o['op']!='furnish_outdoor']
    b=mf.Builder(base);b.build()
    r,frames=ef.furnishing_visibility(b,a,[0,1])
    assert r['status']==r['native_status']=='unverified' and len(frames)==2
    assert r['samples'][0]['contrast_ratio']==1.0
    assert 0<r['samples'][1]['contrast_ratio']<1
    assert r['samples'][0]['raw_changed_pixels']==r['samples'][1]['raw_changed_pixels']>0
    assert not any(m for s in r['samples'] for m in s['missing_resources'])
    with pytest.raises(ValueError,match='sample ticks'):ef.furnishing_visibility(b,a,[1,0])
