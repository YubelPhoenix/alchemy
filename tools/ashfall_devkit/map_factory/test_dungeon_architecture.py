"""Round 276: explicit chamber topology, gate-cut diagnostics and integration safety."""
import json
from pathlib import Path
import random
import pytest
import dunforge
import mapfab
import integrate
from dungeon_architecture import distances

FIXTURE=Path(__file__).resolve().parents[3]/'docs/round276-evidence/Architecture-Fixture.json'


def fixture():
    return json.loads(FIXTURE.read_text())


def floor(d):
    return dunforge.ArchitecturalFloor(d,0,random.Random(1),*d['size'])


def test_irregular_rooms_and_explicit_corridors():
    f=floor(fixture())
    assert len(f.rooms)==4 and len(f.edges)==4
    assert all(len(mask)<box[2]*box[3] for mask,box in zip(f.room_masks,f.rooms))
    assert len(f.approaches(*fixture()['size']))==2
    assert len(f.shortcuts)==1 and len(f.points)==3


def test_corridor_cannot_overlap_unrelated_chamber():
    d=fixture();d['architecture'][0]['links'][0]['rects'].append([9,14,2,4])
    with pytest.raises(mapfab.FabError,match='overlaps a chamber'):
        floor(d)


def test_corridor_cannot_touch_third_chamber():
    d=fixture();d['architecture'][0]['links'][1]['rects'] += [[18,10,2,13],[18,21,13,1]]
    with pytest.raises(mapfab.FabError,match='wrong chambers'):
        floor(d)


def test_partial_cut_rejected():
    d=fixture();d['architecture'][0]['links'][-1]['closed']=[[20,29,1,1]]
    with pytest.raises(mapfab.FabError,match='direct corridor bypass'):
        floor(d)


def test_unconnected_chamber_rejected():
    d=fixture();d['architecture'][0]['chambers'][0]['rects'].append([17,35,2,2])
    with pytest.raises(mapfab.FabError,match='disconnected'):
        floor(d)


def test_approach_cannot_bypass_another_room():
    # Exercise a shifted approach that would meet the wrong chamber.
    f=floor(fixture());f.anchors[0]=(31,29)
    with pytest.raises(mapfab.FabError,match='approach'):
        f.approaches(*fixture()['size'])


def test_graph_blocking_respects_direction_and_origin():
    g={(0,0):[(1,0)],(1,0):[(2,0)],(2,0):[]}
    assert distances(g,(0,0))[(2,0)]==2
    assert (2,0) not in distances(g,(0,0),{(1,0)})
    assert distances(g,(0,0),{(0,0)})=={}
    assert (0,0) not in distances(g,(2,0))


def test_detached_plan_cannot_be_integrated(tmp_path):
    p=tmp_path/'plan.json';p.write_text(json.dumps({'architecture_review_only':True}))
    with pytest.raises(mapfab.FabError,match='cannot be integrated'):
        integrate.build_stage(p)


def test_architecture_fixture_through_real_builder(tmp_path):
    g,specs,plan,r=dunforge.generate(fixture(),tmp_path)
    assert r['status']=='passed',r['problems']
    assert plan['architecture_review_only']
    assert len(r['architecture'])==2
    assert all(not x['missing_cells'] and not x['unexpected_cells'] for x in r['architecture'])
    assert all(x['shortcuts'][0]['cells_saved']==42 for x in r['architecture'])
    a,b=plan['scenes']['scenes'];assert a['exits'][1]['to']==b['name'] and a['exits'][1]['entrance']==1
    assert b['exits'][0]['to']==a['name'] and b['exits'][0]['entrance']==2


def test_forge_qa_does_not_promote_diagnostic_architecture():
    import forge_qa
    g=dunforge.Dungeon(fixture());s,_=g.floor_spec(0)
    r=forge_qa.qa_spec(s)
    assert r['checks']['dungeon_architecture']['status']=='review-required'
    assert r['status']!='passed'
    # Add an unplanned spur to the carved floor, retaining the original contract.
    s['sections'][0]['ops'][1]['rects'].append([15,27,5,2])
    r=forge_qa.qa_spec(s)
    assert r['checks']['dungeon_architecture']['status']=='failed'
    assert r['checks']['dungeon_architecture']['unexpected_cells']
