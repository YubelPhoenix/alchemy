"""Round 308: actual reviewed furnishing contracts and read-only exact snapshots."""
import copy
import json
from pathlib import Path
import pytest
import mapfab as mf
import dunforge
import forge_qa
import assetforge as af

E=mf.ROOT/'docs/round308-evidence'


def load(p):
    return json.loads(p.read_text())


def test_furnished_two_floor_contract(tmp_path):
    d=load(E/'Dungeon-Input.json')
    _,specs,plan,r=dunforge.generate(d,tmp_path)
    assert plan['architecture_review_only'] and r['status']=='passed'
    for spec,report in zip(specs,r['architecture']):
        assert report['furnished_objects']==4 and len(report['furnished_cells'])==4
        assert not report['missing_cells'] and not report['unexpected_cells']
        assert report['shortcuts'][0]['cells_saved']==42
        a=mf.Builder(spec);a.build()
        base=copy.deepcopy(spec)
        base['sections'][0]['ops']=[o for o in base['sections'][0]['ops'] if o['op']!='furnish_outdoor']
        b=mf.Builder(base);b.build()
        assert mf.layer_pixels(a)[0].tobytes()==mf.layer_pixels(b)[0].tobytes()
        solid=set(map(tuple,report['furnished_cells']))
        for k,(old,new) in enumerate(zip(b.m.layers[0],a.m.layers[0])):
            assert b.tables.shapes[old[2]]==a.tables.shapes[new[2]]
            assert new[1]==(255 if (k%a.m.W,k//a.m.W) in solid else old[1])


def test_furnishing_contract_cannot_be_substituted():
    d=load(E/'Dungeon-Input.json');g=dunforge.Dungeon(d);s,_=g.floor_spec(0)
    # The placement still fits, but it is no longer the declared recipe.
    s['sections'][0]['ops'][-1]['reserved'].append([0,0])
    r=forge_qa.qa_spec(s)['checks']['dungeon_architecture']
    assert r['status']=='failed'
    assert any('differ from declared' in p for p in r['problems'])


def test_chamber_rejects_unreviewed_donor():
    d=load(E/'Dungeon-Input.json');d['architecture'][0]['furnishing'][0]['props'][0].pop('reviewed_outdoor')
    with pytest.raises(mf.FabError,match='matching reviewed donor'):
        dunforge.Dungeon(d).floor_spec(0)


def snapshot_fixture():
    s=load(mf.ROOT/'docs/round273-evidence/Boundary-Fixture.json')
    donor_spec=load(mf.ROOT/'docs/round305-evidence/Landscape-Spec.json')
    p=next(p for sec in donor_spec['sections'] for op in sec['ops'] if op['op']=='furnish_outdoor' for p in op['props'] if p['w']==p['h']==1)
    s['resource_budget']=dict(max_palette_rows=14,max_channel_error=0)
    s['sections'].append(dict(name='snapshot_props',ops=[dict(op='furnish_outdoor',rect=[2,1,9,8],props=[p],count=1,exact_palette=True)]))
    return s


def test_snapshot_replay_and_resource_tampering(tmp_path):
    s=snapshot_fixture();out=tmp_path/'map'; b=mf.Builder(s);b.build();mf.write_output(s,b,out,prov_root=tmp_path/'p')
    before={p.name:p.read_bytes() for p in out.iterdir()}
    r,_=mf.check(s,out)
    assert r['status'] in ('passed','unverified') and not r['snapshot_replay']['differences']
    assert {p.name:p.read_bytes() for p in out.iterdir()}==before
    # A missing sheet and a modified palette must both be caught without writes.
    (out/'tiles_b.png').unlink();(out/'palette.png').write_bytes(before['palette.png']+b'altered')
    r,_=mf.check(s,out)
    assert r['status']=='failed'
    assert {p['file'] for p in r['snapshot_replay']['differences']}=={'tiles_b.png','palette.png'}
    assert not (out/'tiles_b.png').exists() and (out/'palette.png').read_bytes().endswith(b'altered')
    with pytest.raises(mf.FabError,match='repair is not supported'): mf.repair(s,out,True)
    s['locked']=[[1,1,1,1]]
    with pytest.raises(mf.FabError,match='locked regions'): mf.check(s,out)
