"""Native source-context refusals and lossless terrain patch integration."""
import copy
import hashlib
import json
from pathlib import Path
import pytest
import assetforge as af
import mapfab as mf
import environment_landscape as el

ROOT=Path(af.__file__).resolve().parents[3]
BASE=ROOT/'docs/round318-evidence/Landscape-Spec.json'


def prop(rect,solid):
    x,y,w,h=rect
    p=dict(source='map_119',origin=[x,y],w=w,h=h,cells=solid,overhead=[])
    art=af.donor_review(p)['art']; visible={(a,b) for _,a,b in art}
    p['overhead']=sorted(visible-set(map(tuple,solid)))
    r=af.outdoor_review(p);p['reviewed_outdoor']={'sha256':r['sha256'],'edge_contacts':r['edge_contacts']}
    return p


def test_grove_projected_collision_refusal():
    p=prop([32,20,5,4],[[2,3]])
    assert af.verify_outdoor(p)['native_collision_differs']
    r=af.source_context_review(p,[33,21],-4)
    assert r['status']=='refused' and 'projected solid collision extends beyond crop' in r['reasons']
    assert 'declared solid footprint differs from projected source' in r['reasons']
    p['source_context']={'seed':[33,21],'elevation':-4,'sha256':r['sha256']}
    with pytest.raises(mf.FabError,match='source-context refusal'):af.verify_outdoor(p)


def test_source_context_exact_fingerprint():
    # Tolbi produce stall: collision/component control only, not a standalone
    # approved donor. Its ground-layer awning must be visually reviewed too.
    p=prop([21,9,3,3],[[0,1],[2,1],[0,2],[1,2],[2,2]])
    r=af.source_context_review(p,[22,10],4)
    assert r['status']=='static_pass'
    p['source_context']={'seed':[22,10],'elevation':4,'sha256':r['sha256']}
    assert af.verify_outdoor(p)['sha256']==p['reviewed_outdoor']['sha256']
    p['source_context']['sha256']='bad'
    with pytest.raises(mf.FabError,match='stale source-context'):af.verify_outdoor(p)


def test_source_context_rejects_clipped_crop():
    p=prop([21,10,3,2],[[0,0],[2,0],[0,1],[1,1],[2,1]])
    r=af.source_context_review(p,[22,10],4)
    assert 'crop is not one complete connected upper-art component' in r['reasons']


def test_ground_patch_source_rejects_opaque_upper_and_collision():
    with pytest.raises(mf.FabError,match='upper artwork'):af.ground_patch_review('alderwatch/exterior',[13,14,4,3])
    with pytest.raises(mf.FabError,match='flat walkable'):af.ground_patch_review('alderwatch/exterior',[7,15,4,2])
    with pytest.raises(mf.FabError,match='bounds'):af.ground_patch_review('alderwatch/exterior',[-1,15,4,2])


@pytest.fixture(scope='module')
def benchmark():
    s=json.loads(BASE.read_text());r=af.ground_patch_review('alderwatch/exterior',[14,15,4,2])
    p=dict(schema=1,name='patch fixture',base=dict(path=str(BASE),sha256=hashlib.sha256(BASE.read_bytes()).hexdigest()),seeds=[320],section_id='native_path_verge',clusters=[],ground_patches=[dict(source=r['source'],source_rect=r['rect'],at=[29,18],surfaces=['grass'],reviewed_sha256=r['sha256'],max_edge_increase=4)])
    el.contract(p,s); c=el.recipe(s,p,320); a=mf.Builder(s);a.build();b=mf.Builder(c);b.build()
    return s,p,c,a,b


def test_ground_patch_real_benchmark(benchmark):
    _,p,_,a,b=benchmark
    r=el.verify(a,b,p,el.reachable(a),el.ground_pixels(a)); assert r['reachable_before']==r['reachable_after']==811
    assert r['ground_shapes_preserved']==1296 and r['ground_patch_review']['changed_pixels']==1055
    assert r['ground_patch_review']['unplanned_ground_pixel_changes']==0 and r['unplanned_upper_pixel_changes']==0
    assert r['upper_pixel_changes']=={'1':0,'2':0}


def test_ground_patch_seam_negative(benchmark):
    _,p,_,a,b=benchmark;bad=copy.deepcopy(p);bad['ground_patches'][0]['max_edge_increase']=1
    with pytest.raises(ValueError,match='seam increase'):el.ground_patch_preservation(a,b,bad)


def test_ground_patch_refuses_overlap_lock_and_stale_review(benchmark):
    s,p,c,a,b=benchmark;op=copy.deepcopy(c['sections'][-1]['ops'][0]);before=copy.deepcopy(b.m.layers)
    with pytest.raises(mf.FabError,match='occupied, protected'):b.op_ground_patch({},(0,0,36,36),0,op,None)
    op['at']=[1,1]
    with pytest.raises(mf.FabError,match='occupied, protected'):a.op_ground_patch({},(0,0,36,36),0,op,None)
    op['reviewed_sha256']='bad'
    with pytest.raises(mf.FabError,match='stale native'):b.op_ground_patch({},(0,0,36,36),0,op,None)
    assert b.m.layers==before
    bad=copy.deepcopy(p);bad['ground_patches'].append(bad['ground_patches'][0])
    with pytest.raises(ValueError,match='overlapping'):el.contract(bad,s)
    bad=copy.deepcopy(c);bad['sections'][-1]['ops'].append(dict(op='fill',terrain='grass'))
    with pytest.raises(mf.FabError,match='must follow all geometry'):mf.validate(bad)
