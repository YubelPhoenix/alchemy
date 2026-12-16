"""Layered frame and native ground-height parity regressions."""
import copy,json
from pathlib import Path
import pytest
import mapfab as mf
import boundary_profile as bp
import forge_qa as qa
import townforge as tf
ROOT=Path(mf.__file__).resolve().parents[3]
PROFILE=dict(source='alderwatch/exterior',rect=[0,0,36,41],north=3,south=3,repeat=[10,10])
LIB=str(ROOT/'docs/round306-evidence/benchmark.tsv')

def fixture():
    p=copy.deepcopy(PROFILE)
    return dict(id='frame_test',label='FrameTest',size=[12,12],library=LIB,composite=True,
        sections=[dict(name='base',ops=[dict(op='fill',terrain='grass'),dict(op='exit',id=1,rect=[0,6,1,1]),
            dict(op='layered_boundary',profile=p,reviewed_sha256=bp.review(p)['sha256'])])],
        entrances=[dict(id=1,x=1,y=6)],settlement_review=dict(entry_id=1,edge_exits=[dict(cell=[0,6],id=1)],min_interior_occupied_share=0.1))

def test_complete_layered_frame_and_density():
    s=fixture(); b=mf.Builder(s); b.build(); r=qa.qa_spec(s)['checks']
    assert len(b.boundary_cells)==83 and r['layered_boundary']['damaged']==[]
    assert r['reachability']['status']=='passed' and r['water_edges']['count']==0
    assert mf.settlement_composition(b)['interior_occupied_share']==0
    assert all(b.m.layers[0][y*12+x][1]==255 for x,y in b.boundary_cells)
    assert r['layered_boundary']['status']=='review-required'

def test_layered_boundary_rejects_stale_profile_and_occupied_cells():
    s=fixture(); s['sections'][0]['ops'][-1]['reviewed_sha256']='bad'
    with pytest.raises(mf.FabError,match='stale native art'): mf.Builder(s).build()
    s=fixture(); s['sections'][0]['ops'].insert(1,dict(op='clear',rect=[4,2,1,1]))
    with pytest.raises(mf.FabError,match='occupied or reserved'): mf.Builder(s).build()

def test_overwritten_wall_is_detected_even_inside_perimeter():
    s=fixture(); s['sections'][0]['ops'].append(dict(op='fill',terrain='grass',rect=[4,2,1,1]))
    r=qa.qa_spec(s)['checks']; assert r['layered_boundary']['status']=='failed' and [4,2] in r['layered_boundary']['damaged']

def test_invalid_donor_and_missing_gate_rejected():
    p=copy.deepcopy(PROFILE); p['repeat']=[19,10]
    with pytest.raises(mf.FabError,match='not a flat solid wall'): bp.review(p)
    s=fixture(); s['sections'][0]['ops'].pop(1)
    with pytest.raises(mf.FabError,match='missing declared exit'): mf.Builder(s).build()

def test_planner_reserves_full_frame():
    t=json.loads((ROOT/'docs/round307-evidence/Town-Input.json').read_text()); p=tf.Plan(t,300).build();s=p.exterior_spec()
    assert len(p.doors)==7 and len(p.npcs)==4 and any(sec['name']=='perimeter' for sec in s['sections'])
    b=mf.Builder(s);b.build(); assert mf.reachability(b)['status']=='passed'
    assert all(not (x in (0,b.m.W-1) or y<3 or y>=b.m.H-3) for n in s['npcs'] for x,y in [(n['x'],n['y'])])

def test_ground_query_matches_full_point_native_maps(monkeypatch):
    import sim,core
    for label in ('alderwatch/exterior','map_119','map_106'):
        src=mf.Source.get(label); cm=core.Map(mf.ROOT,mf.project().rows[src.row][0]); t=cm.terrain
        probes=[(x*16+dx,y*16+dz,g) for x,y in ((1,1),(3,6),(10,10),(src.W-2,src.H-2)) for dx,dz in ((0,0),(8,8),(15,15)) for g in (0,65536*8,-65536*4)]
        for x,z,g in probes:
            for layer in (0,1,2):
                assert sim.ground_at(cm,x,z,layer,g)==t.point(cm.d,cm.lookup,layer,x,z,g).get('heightQ16',g)
        # Full directional walk results must match the old diagnostic path.
        points=[(5,5),(10,10),(15,15)]
        for x,y in points:
            for heading in (0,4,8,12):
                current=sim.walk(cm,x*16+8,y*16+8,heading,16)
                with monkeypatch.context() as patch:
                    patch.setattr(sim,'ground_at',lambda m,x,z,layer=0,ground=0:m.terrain.point(m.d,m.lookup,layer,x,z,ground).get('heightQ16',ground))
                    assert sim.walk(cm,x*16+8,y*16+8,heading,16)==current


def test_townforge_retains_explicit_quality_and_budget_contracts():
    t=json.loads((ROOT/'docs/round307-evidence/Town-Input.json').read_text())
    t.update(quality_limits={'min_interior_occupied_share':.2},resource_budget={'max_palette_rows':14,'max_tiles':1024,'max_channel_error':0})
    spec=tf.Plan(t,300).build().exterior_spec()
    assert spec==json.loads((ROOT/'docs/round307-evidence/Benchmark-Spec.json').read_text())
    mf.validate(spec)
    t['quality_limits']['max_open_square']=13
    with pytest.raises(mf.FabError,match='cannot relax'):tf.Plan(t,300).build()
    t['quality_limits']={'entry_id':2}
    with pytest.raises(mf.FabError,match='invalid settlement thresholds'):tf.Plan(t,300).build()
    t['quality_limits']={'min_interior_occupied_share':.2};t['resource_budget']['max_channel_error']=True
    with pytest.raises(mf.FabError,match='invalid max_channel_error'):tf.Plan(t,300).build().exterior_spec()
