"""Fail-closed review of actual native evidence, separate from shot geometry.
A disposition is an explicit human/editorial assessment, not pixel-occlusion proof.
"""
import argparse
import hashlib
import json
from pathlib import Path

CRITERIA = ('appearance','composition','environment_occlusion','background_activity',
            'entrance_departure','shadow_integrity','dialogue_delivery','camera_return')

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def gate(receipt_path, disposition_path):
    receipt=json.loads(Path(receipt_path).read_text())
    d=json.loads(Path(disposition_path).read_text())
    failures=[]; unresolved=[]
    if d.get('receipt_sha256') != sha(receipt_path):
        raise ValueError('review is not bound to this exact native receipt')
    samples={s['frame']:s['pixel_sha256'] for s in receipt['samples']}
    if not samples or not receipt.get('checkpoints_verified'):
        unresolved.append('missing native samples or RGB checkpoints')
    checks=d.get('criteria',{})
    if set(checks)!=set(CRITERIA):
        raise ValueError('all cinematic criteria must be explicitly reviewed')
    for key in CRITERIA:
        item=checks[key]
        if item.get('status') not in ('pass','fail','unknown') or not str(item.get('reason','')).strip():
            raise ValueError('invalid disposition for '+key)
        frames=item.get('frames',[])
        if not frames or any(samples.get(f.get('frame'))!=f.get('pixel_sha256') or f.get('frame') not in samples for f in frames):
            raise ValueError('missing or stale frame evidence for '+key)
        if item['status']=='fail': failures.append(key+': '+item['reason'])
        if item['status']=='unknown': unresolved.append(key+': '+item['reason'])
    if any(b.get('status')!='candidate' for b in receipt.get('beats',[])) or not receipt.get('beats'):
        unresolved.append('native dialogue geometry or identity unresolved')
    pixels=receipt.get('obj_pixel_review')
    if pixels is not None:
        expected=[b.get('beat') for b in receipt.get('beats',[])]
        if [p.get('beat') for p in pixels]!=expected or any(p.get('status')!='disjoint_obj_masks' for p in pixels):
            unresolved.append('opaque OBJ mask overlap, clipping or incomplete evidence')
    intervals=receipt.get('native_stage_intervals')
    if intervals is None and receipt.get('native_stage_review') is not None:
        unresolved.append('native stage review missing interval contract')
    if intervals is not None:
        from native_obj_pixels import stage_contract_problems, review_stage_intervals
        if stage_contract_problems(intervals,set(receipt.get('actors',{}))):
            unresolved.append('invalid native stage interval contract')
        else:
            actual=review_stage_intervals(receipt['samples'],intervals)
            if actual!=receipt.get('native_stage_review') or any(r['status']!='disjoint_obj_masks' for r in actual):
                unresolved.append('native stage overlap, clipping or incomplete sample evidence')
    # Judged again from the samples: a receipt made before this check, or edited, has nothing to show for it.
    from native_continuity import review as continuity_review
    continuity=continuity_review(receipt['samples'],list(receipt.get('actors',{})),receipt.get('native_cuts',[]))
    for name,row in continuity['actors'].items():
        for p in row['problems']:failures.append(f"{name}: {p['kind']} at frame {p['frame']}, {p['detail']}")
    unresolved+=['continuity: '+x for x in continuity['unresolved']]
    for name,result in receipt.get('motion_review',{}).items():
        if result['status']=='rejected':failures.append(name+': native motion contract rejected')
        elif result['status']!='candidate':unresolved.append(name+': native motion contract unresolved')
    background=receipt.get('background_review')
    if background is not None and background['status']!='candidate':
        unresolved.append('background proximity or identity requires review')
    return dict(status='rejected' if failures else 'unresolved' if unresolved else 'reviewed_candidate',
                failures=failures,unresolved=unresolved,
                scope='exact sampled route only; author acceptance and other routes separate')

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('receipt');p.add_argument('disposition')
    a=p.parse_args(argv);r=gate(a.receipt,a.disposition);print(json.dumps(r,indent=2))
    return int(r['status']!='reviewed_candidate')
