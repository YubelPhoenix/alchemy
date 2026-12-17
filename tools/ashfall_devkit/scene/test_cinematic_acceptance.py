import json
import pytest
from cinematic_acceptance import gate,sha,CRITERIA

# One whole event, sampled every frame; its first frame carries the RGB evidence.
SAMPLES=[dict(frame=f,pixel_sha256='test' if f==10 else str(f),event_running=f==11,camera_xyz=[0,0,0],camera_limit=4,actors={}) for f in (10,11,12)]

@pytest.fixture
def evidence(tmp_path):
    r=tmp_path/'receipt.json';d=tmp_path/'review.json'
    r.write_text(json.dumps({'samples':SAMPLES, 'checkpoints_verified':[10], 'beats':[{'status':'candidate'}]}))
    review={'receipt_sha256':sha(r),'criteria':{k:{'status':'pass','reason':'reviewed','frames':[{'frame':10,'pixel_sha256':'test'}]} for k in CRITERIA}}
    d.write_text(json.dumps(review));return r,d,review

def test_geometry_is_not_acceptance(evidence):
    r,d,review=evidence;review['criteria']['appearance']['status']='fail';d.write_text(json.dumps(review))
    assert gate(r,d)['status']=='rejected'

def test_unknown_blocks_acceptance(evidence):
    r,d,review=evidence;review['criteria']['shadow_integrity']['status']='unknown';d.write_text(json.dumps(review))
    assert gate(r,d)['status']=='unresolved'

def test_exact_receipt_and_frame_binding(evidence):
    r,d,review=evidence;assert gate(r,d)['status']=='reviewed_candidate'
    review['criteria']['appearance']['frames'][0]['pixel_sha256']='stale';d.write_text(json.dumps(review))
    with pytest.raises(ValueError):gate(r,d)
    r.write_text('{}')
    with pytest.raises(ValueError):gate(r,d)

def test_missing_criterion_rejected(evidence):
    r,d,review=evidence;del review['criteria']['composition'];d.write_text(json.dumps(review))
    with pytest.raises(ValueError):gate(r,d)


def test_native_motion_rejection_cannot_be_overridden_by_manual_pass(evidence):
    r,d,review=evidence;receipt=json.loads(r.read_text());receipt['motion_review']={'ACTOR_A':{'status':'rejected'}};r.write_text(json.dumps(receipt));review['receipt_sha256']=sha(r);d.write_text(json.dumps(review));assert gate(r,d)['status']=='rejected'


def test_native_background_uncertainty_blocks_acceptance(evidence):
    r,d,review=evidence;receipt=json.loads(r.read_text());receipt['background_review']={'status':'review'};r.write_text(json.dumps(receipt));review['receipt_sha256']=sha(r);d.write_text(json.dumps(review));assert gate(r,d)['status']=='unresolved'


def test_obj_mask_unknown_blocks_acceptance(evidence):
    r,d,review=evidence;receipt=json.loads(r.read_text());receipt['beats'][0]['beat']=1
    receipt['obj_pixel_review']=[{'beat':1,'status':'unresolved'}]
    r.write_text(json.dumps(receipt));review['receipt_sha256']=sha(r);d.write_text(json.dumps(review));assert gate(r,d)['status']=='unresolved'


def test_stage_overlap_cannot_be_waived_by_manual_disposition(evidence):
    from native_obj_pixels import summarize_masks,review_stage_intervals
    r,d,review=evidence;receipt=json.loads(r.read_text())
    receipt['actors']={'a':0,'b':8}
    receipt['native_stage_intervals']=[dict(id='approach',first=10,last=14,max_gap=4,actors=['a','b'])]
    receipt['samples']=[dict(frame=f,pixel_sha256='test',obj_pixels=summarize_masks({'a':{(1,1)},'b':{(1,1)}})) for f in (10,14)]
    receipt['native_stage_review']=review_stage_intervals(receipt['samples'],receipt['native_stage_intervals'])
    r.write_text(json.dumps(receipt));review['receipt_sha256']=sha(r);d.write_text(json.dumps(review))
    assert gate(r,d)['status']=='unresolved'
    # Fabricating a passing aggregate while raw evidence still overlaps is refused.
    receipt['native_stage_review'][0]['status']='disjoint_obj_masks'
    r.write_text(json.dumps(receipt));review['receipt_sha256']=sha(r);d.write_text(json.dumps(review))
    assert gate(r,d)['status']=='unresolved'

def test_teleport_in_the_samples_rejects_an_otherwise_reviewed_receipt(evidence):
    r,d,review=evidence;receipt=json.loads(r.read_text());receipt['actors']={'A':10}
    for s,x in zip(receipt['samples'],(0,189,189)):
        s['actors']={'A':dict(xyz=[x-90,0,0],kind=1,velocity=[0,0,0],speed_limit=2,target=None,paused=0)}
    r.write_text(json.dumps(receipt));review['receipt_sha256']=sha(r);d.write_text(json.dumps(review))
    g=gate(r,d);assert g['status']=='rejected' and 'teleport at frame 11' in g['failures'][0]
