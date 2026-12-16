from native_obj_pixels import opaque_pixels,summarize_masks,review_masks


def test_padding_flips_and_transparency():
    raw=bytes([0x21])+bytes(31)
    rd=lambda n,d:raw
    assert opaque_pixels((0,0,0),[0,0,8,8],0x1040,rd)=={(0,0),(1,0)}
    assert opaque_pixels((0,0x3000,0),[0,0,8,8],0x1040,rd)=={(7,7),(6,7)}


def test_tile_mapping_and_depth():
    seen=[]
    def rd(n,d):seen.append((n,d));return bytes(32*d)
    opaque_pixels((0x2000,0x4000,5),[0,0,16,16],0x1000,rd)
    assert seen==[(4,2),(6,2),(36,2),(38,2)]
    seen.clear();opaque_pixels((0x2000,0x4000,5),[0,0,16,16],0x1040,rd)
    assert seen==[(4,2),(6,2),(8,2),(10,2)]


def test_unsupported_modes_fail_closed():
    for attrs,dc in [((0x100,0,0),0x1040),((0x400,0,0),0x1040),((0x1000,0,0),0x1040),((0,0,0),0x1043),((0,0,0),0x40)]:
        assert opaque_pixels(attrs,[0,0,8,8],dc,lambda *_:bytes(32)) is None


def test_distinguish_opaque_overlap_from_padding_and_missing():
    beats=[dict(beat=1,speaker='a',first_sample=1,last_sample=1)]
    for masks,want in [({'a':{(1,1)},'b':{(2,2)}},'disjoint_obj_masks'),({'a':{(1,1)},'b':{(1,1)}},'review'),({'a':{(1,1)}},'unresolved'),({'a':{(-1,1)},'b':{(2,2)}},'review')]:
        r=review_masks([dict(frame=1,obj_pixels=summarize_masks(masks))],beats,['a','b'])
        assert r[0]['status']==want


def test_affine_identity_flip_and_double_size():
    rd=lambda *_:bytes([1])+bytes(31)
    assert opaque_pixels((0x100,0,0),[0,0,8,8],0x1040,rd,(256,0,0,256))=={(0,0)}
    assert opaque_pixels((0x300,0,0),[0,0,16,16],0x1040,rd,(256,0,0,256))=={(4,4)}
    # Affine axes are centered; x=0 on the texture maps to x=8, outside a non-double 8x8 sprite.
    assert opaque_pixels((0x100,0,0),[0,0,8,8],0x1040,rd,(-256,0,0,256))==set()
    assert opaque_pixels((0x300,0,0),[0,0,16,16],0x1040,rd,(-256,0,0,256))=={(12,4)}


def test_padding_refinement_keeps_other_failures():
    from native_obj_pixels import refine_rectangles
    b=dict(beat=1,status='review',unknown=['principal sprite rectangles intersect; inspect opaque pixels','identity uncertain'],problems=['window overlap'])
    refine_rectangles([b],[dict(beat=1,status='disjoint_obj_masks')])
    assert b['status']=='review' and b['unknown']==['identity uncertain'] and b['problems']==['window overlap']
    b=dict(beat=1,status='review',unknown=['principal sprite rectangles intersect; inspect opaque pixels'],problems=[])
    refine_rectangles([b],[dict(beat=1,status='disjoint_obj_masks')])
    assert b['status']=='candidate' and not b['unknown']


def test_stage_intervals_detect_predialogue_overlap_and_missing_third_actor():
    from native_obj_pixels import review_stage_intervals
    c=dict(id='approach',first=10,last=14,max_gap=4,actors=['a','b','c'])
    rows=[dict(frame=10,obj_pixels=summarize_masks({'a':{(1,1)},'b':{(1,1)}})),
          dict(frame=14,obj_pixels=summarize_masks({'a':{(1,1)},'b':{(2,2)},'c':{(3,3)}}))]
    r=review_stage_intervals(rows,[c])[0]
    assert r['status']=='review' and r['overlaps']==[dict(frame=10,actors=['a','b'],pixels=1)]
    assert r['unknown'][0]['actors']==['c']


def test_stage_interval_boundaries_sampling_and_clipping():
    from native_obj_pixels import review_stage_intervals
    c=dict(id='entrance',first=10,last=18,max_gap=4,actors=['a','b'])
    rows=[dict(frame=f,obj_pixels=summarize_masks({'a':{(1,1)},'b':{(2,2)}})) for f in (10,14,18)]
    assert review_stage_intervals(rows,[c])[0]['status']=='disjoint_obj_masks'
    for subset in (rows[1:],rows[::2],rows[:-1],[],rows+[rows[-1]]):
        assert review_stage_intervals(subset,[c])[0]['status']=='unresolved'
    rows[1]['obj_pixels']=summarize_masks({'a':{(-1,1)},'b':{(2,2)}})
    assert review_stage_intervals(rows,[c])[0]['status']=='review'


def test_stage_contract_validation():
    from native_obj_pixels import stage_contract_problems
    c=dict(id='approach',first=10,last=14,max_gap=4,actors=['a','b'])
    assert not stage_contract_problems([c],{'a','b'})
    for malformed in ([],[c,c],[dict(c,max_gap=5)],[dict(c,actors=['a','a'])],[dict(c,actors=['a','other'])],[dict(c,first=True)]):
        assert stage_contract_problems(malformed,{'a','b'})


def test_stage_pair_summary_does_not_hide_third_actor_or_missing_evidence():
    from native_obj_pixels import review_stage_intervals
    c=dict(id='approach',first=10,last=18,max_gap=4,actors=['c','a','b'])
    rows=[dict(frame=10,obj_pixels=summarize_masks({'a':{(1,1),(2,2)},'b':{(1,1),(2,2)}})),
          dict(frame=14,obj_pixels=summarize_masks({'a':{(1,1)},'b':{(1,1)},'c':{(4,4)}})),
          dict(frame=18,obj_pixels=summarize_masks({'a':{(1,1),(2,2)},'b':{(1,1),(2,2)},'c':{(4,4)}}))]
    result=review_stage_intervals(rows,[c])[0]
    pairs={tuple(p['actors']):p for p in result['pair_summary']}
    assert pairs['a','b']==dict(actors=['a','b'],known_samples=3,unknown_samples=0,overlap_samples=3,max_overlap_pixels=2,peak_frames=[10,18],status='review')
    assert pairs['a','c']['status']=='unresolved' and pairs['a','c']['unknown_samples']==1
    assert pairs['b','c']['max_overlap_pixels']==0 and pairs['b','c']['status']=='unresolved'
    assert result['status']=='review'
    rows[2]['obj_pixels']['pairs']=[]
    result=review_stage_intervals(rows,[c])[0]
    assert all(p['unknown_samples']>=1 for p in result['pair_summary'])
    assert result['status']=='review'
    result=review_stage_intervals([], [c])[0]
    assert all(p['status']=='unresolved' for p in result['pair_summary'])


def test_stage_missing_mask_identity_reasons_remain_fail_closed():
    from native_obj_pixels import review_stage_intervals
    c=dict(id='approach',first=10,last=14,max_gap=4,actors=['a','b','c','d','e'])
    actors={'a':None,'b':{'oam_matches':0},'c':{'oam_matches':2},'d':{'oam_matches':1},'e':{'kind':2}}
    rows=[dict(frame=f,actors=actors,obj_pixels=summarize_masks({})) for f in (10,14)]
    r=review_stage_intervals(rows,[c])[0]
    assert r['status']=='unresolved'
    assert r['unknown'][0]['actor_reasons']=={'a':'actor_absent','b':'no_exact_oam_match','c':'ambiguous_oam_match','d':'mask_empty_or_unsupported','e':'sprite_identity_unavailable'}
    assert all(p['status']=='unresolved' for p in r['pair_summary'])


def test_queued_only_and_shared_identity_remain_unknown():
    from native_obj_pixels import review_stage_intervals
    c=dict(id='approach',first=10,last=14,max_gap=4,actors=['a','b'])
    actors={'a':dict(oam_matches=0,queued_oam_slots=[8]),'b':dict(oam_matches=1,oam_identity_conflict=['c'])}
    rows=[dict(frame=f,actors=actors,obj_pixels=summarize_masks({})) for f in (10,14)]
    r=review_stage_intervals(rows,[c])[0]
    assert r['status']=='unresolved' and r['unknown'][0]['actor_reasons']=={'a':'queued_only_exact_oam_match','b':'shared_hardware_oam_identity'}
