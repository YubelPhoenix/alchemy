import copy
import pytest
from native_cinematic import sprite_rect, review, ptr_ok, actor, window

A='ACTOR_A'; B='ACTOR_B'
PLAN={'actors':[A,B],'beats':[{'say':A,'msg':'one'},{'say':B,'msg':'two'}],
      'shots':{'beats':{'0':{'visible':[A,B]},'1':{'visible':[A,B]}}}}
ENTRIES={'one':(100,'one'),'two':(101,'two')}; IDS={A:8,B:9}

def sample(f,mid,who):
    win=dict(rect=[0,104,240,160],frame=0,state=0)
    return dict(frame=f,next_message=mid,speaker=who,typing_window=win,message_window=None,
                live_windows=[win],actors={A:dict(sprite_rect=[10,20,42,52],oam_matches=1),
                                          B:dict(sprite_rect=[50,20,82,52],oam_matches=1)})


def test_hardware_shape_size_affine_and_wrap():
    assert sprite_rect(20,30|2<<14)==[30,20,62,52]
    assert sprite_rect(250|3<<8,508|2<<14)==[-4,-6,60,58]
    assert sprite_rect(2<<8,0) is None
    assert sprite_rect(3<<14,0) is None
    assert sprite_rect(1<<14,1<<14)==[0,0,32,8]


def test_order_and_full_sample_review():
    s=[sample(1,100,8),sample(5,100,8),sample(9,101,9)]
    r=review(PLAN,ENTRIES,s,IDS)
    assert [b['status'] for b in r]==['candidate','candidate']
    assert r[0]['sample_count']==2
    s[0]['actors'][A]['sprite_rect']=[10,100,42,132]
    r=review(PLAN,ENTRIES,s,IDS)
    assert r[0]['status']=='review' and 'rectangle overlaps live window' in r[0]['problems'][0]


def test_ambiguity_and_missing_actor_never_pass():
    s=[sample(1,100,8),sample(5,101,9)]
    s[0]['actors'][A]['oam_matches']=2
    s[1]['actors'][B]=None
    assert all(b['status']=='review' and b['unknown'] for b in review(PLAN,ENTRIES,s,IDS))


def test_stale_completed_handle_does_not_override_active_printer():
    s=sample(1,101,8);s['message_window']=dict(rect=[0,104,240,160],frame=0,state=1)
    assert review(PLAN,ENTRIES,[s],IDS)[0]['status']=='unobserved'


def test_branch_and_missing_order_fail_closed():
    p=copy.deepcopy(PLAN);p['beats'][0]={'ask':A,'msg':'one'}
    with pytest.raises(ValueError): review(p,ENTRIES,[],IDS)
    assert review(PLAN,ENTRIES,[sample(1,101,9),sample(5,100,8)],IDS)[1]['status']=='unobserved'


def test_pointer_validation():
    assert ptr_ok(0x0203fff0,16) and not ptr_ok(0x0203fff0,17)
    with pytest.raises(ValueError): actor(None,0x08000000,b'')
    assert window(None,0x02000501,0x02000000) is None


def gait_samples(poses, stride=4, resource=490, animation=2):
    return [dict(frame=i*stride,actors={A:dict(xyz=[i*4,0,0],animation=dict(number=animation,resource=resource,base=pose))}) for i,pose in enumerate(poses)]


def test_gait_rejects_sliding_and_wrong_resource():
    from native_cinematic import gait_review
    contract={A:dict(resource=490,walk_animations=[2],min_distinct_poses=4,min_cycle_frames=60)}
    poses=[15,18,21,24,27,30]*4
    assert gait_review(gait_samples(poses),contract)[A]['status']=='candidate'
    assert gait_review(gait_samples([15]*24),contract)[A]['status']=='rejected'
    assert gait_review(gait_samples(poses,resource=491),contract)[A]['status']=='rejected'
    assert gait_review(gait_samples(poses,animation=1),contract)[A]['status']=='rejected'
    assert gait_review(gait_samples(poses,stride=8),contract)[A]['status']=='unresolved'
    assert gait_review(gait_samples(poses[:9]),contract)[A]['status']=='unresolved'


def test_background_proximity_is_review_not_pixel_proof():
    from native_cinematic import background_review
    s=[dict(frame=1,actors={A:dict(xyz=[0,0,0]),B:dict(xyz=[12,0,0])})]
    beats=[dict(first_sample=1,last_sample=1)]
    r=background_review(s,beats,[A],{B:9},18)
    assert r['status']=='review' and len(r['proximity'])==1
    s[0]['actors'][B]['xyz']=[20,0,0]
    assert background_review(s,beats,[A],{B:9},18)['status']=='candidate'
    del s[0]['actors'][B]
    assert background_review(s,beats,[A],{B:9},18)['status']=='unresolved'


def test_all_principal_actors_and_intersection_require_review():
    p=copy.deepcopy(PLAN);p['native_visible']=[A,B];p.pop('shots')
    s=sample(1,100,8);s['actors'][B]['sprite_rect']=[30,20,62,52]
    r=review(p,ENTRIES,[s],IDS)[0]
    assert r['status']=='review' and r['actor_rectangle_overlap_frames']==[1]


def test_shared_hardware_slot_cannot_certify_two_actors():
    from native_cinematic import mark_shared_oam,matching_oam_slots
    import struct
    oam=bytearray(1024);struct.pack_into('<3H',oam,24,1,2,3)
    assert matching_oam_slots((1,2,3),oam)==[3]
    actors={A:dict(oam_matches=1,oam_slots=[3]),B:dict(oam_matches=1,oam_slots=[3]),'other':dict(oam_matches=1,oam_slots=[4])}
    mark_shared_oam(actors)
    assert actors[A]['oam_identity_conflict']==[B] and actors[B]['oam_identity_conflict']==[A]
    assert 'oam_identity_conflict' not in actors['other']
    s=sample(1,100,8);s['actors'][A]['oam_identity_conflict']=[B]
    assert review(PLAN,ENTRIES,[s],IDS)[0]['status']=='review'


def test_render_context_reads_only_owned_pending_scratch():
    from native_cinematic import render_context
    class Bus:
        def __init__(self):self.reads=[];self.pending=1;self.ptr=0x02001000
        def read(self,addr,n):
            self.reads.append((addr,n))
            if addr==1:return bytes([self.pending])
            if addr==2:return bytes([0])
            if addr==3:return bytes([1])
            if addr==4+52*4:return self.ptr.to_bytes(4,'little')
            if addr==0x04000006:return bytes([160,0])
            if addr==self.ptr:return bytes(n)
            raise AssertionError(addr)
    syms=dict(gFrameRenderPending=1,gTasksRunning=2,gOamCopyEnabled=3,gHeapSlots=4)
    bus=Bus();ctx,queued=render_context(bus,syms)
    assert ctx['queued_status']=='observed' and len(queued)==1024
    bus.pending=0;bus.reads=[];ctx,queued=render_context(bus,syms)
    assert queued is None and (bus.ptr,1024) not in bus.reads
    bus.pending=1;bus.ptr=0x0203fff0;ctx,queued=render_context(bus,syms)
    assert queued is None and ctx['queued_status']=='invalid_scratch'
    assert render_context(bus,{})==({'status':'unavailable'},None)


def test_queued_transfer_proof_requires_adjacent_frames_and_vblanks():
    from native_cinematic import queued_transfer_summary
    s=[dict(frame=i,render_context=dict(vblank=v,queued_sha256=q,hardware_sha256=h))
       for i,v,q,h in [(10,100,'a','z'),(11,101,'b','a'),(12,102,'c','wrong'),(14,104,'d','c'),(15,106,'e','d')]]
    r=queued_transfer_summary(s)
    assert r['eligible']==2 and r['exact_matches']==1 and r['mismatches']==[[11,12]] and r['skipped']==2


def test_frame_aligned_identity_uses_transferred_attributes_not_current_coordinates():
    from native_cinematic import align_hardware_actors
    old=dict(frame=10,scene=1,render_context=dict(vblank=99,queued_sha256='abc'),actors={
        A:dict(queued_oam_slots=[5],oam_attrs=[20,30|2<<14,0]),
        B:dict(queued_oam_slots=[6],oam_attrs=[40,50|2<<14,0])})
    now=dict(frame=11,scene=1,render_context=dict(vblank=100,hardware_sha256='abc'),actors={
        A:dict(xyz=[50,60,0],oam_matches=0,oam_attrs=[21,31|2<<14,0]),
        B:dict(oam_matches=1,oam_slots=[9])})
    result=align_hardware_actors(old,now)
    assert result=={'status':'exact_transfer','resolved':2}
    assert now['actors'][A]['sprite_rect']==[30,20,62,52]
    assert now['actors'][A]['xyz']==[50,60,0]
    assert now['actors'][A]['software_oam']['oam_matches']==0
    assert now['actors'][B]['oam_slots']==[6]


def test_frame_aligned_identity_rejects_conflict_and_nonadjacent_transfer():
    from native_cinematic import align_hardware_actors
    old=dict(frame=10,scene=1,render_context=dict(vblank=99,queued_sha256='abc'),actors={
        A:dict(queued_oam_slots=[5],oam_attrs=[20,30,0]),
        B:dict(queued_oam_slots=[5,6],oam_attrs=[20,30,0])})
    now=dict(frame=11,scene=1,render_context=dict(vblank=100,hardware_sha256='abc'),actors={
        A:dict(oam_matches=1,oam_slots=[5]),B:dict(oam_matches=1,oam_slots=[6])})
    stale=copy.deepcopy(now);stale['frame']=12
    assert align_hardware_actors(old,stale)['status']=='unproven_transfer'
    assert stale['actors'][A]['oam_matches']==1
    assert align_hardware_actors(old,now)['resolved']==0
    assert all(a['oam_matches']==0 and 'sprite_rect' not in a for a in now['actors'].values())
