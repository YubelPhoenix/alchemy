import copy
import hashlib
import json
from pathlib import Path
import sys
import pytest
from PIL import Image, PngImagePlugin
sys.path.insert(0,str(Path(__file__).resolve().parent))
import visualforge as v
import forge_review as fr
from runner.visual_pixels import decode_png, pixel_hash


def ref(p):
    return {'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}


def fixture(tmp):
    a=tmp/'a.png'; b=tmp/'b.png'; im=Image.new('RGB',(240,160),'green'); im.save(a)
    meta=PngImagePlugin.PngInfo(); meta.add_text('test','different'); im.save(b,pnginfo=meta)
    return dict(schema=1,name='test',comparisons=[dict(id='scene',kind='synthetic_frame',baseline=ref(a),candidate=ref(b),context='same synthetic camera',limits=dict(max_changed_pixels=0,max_channel_delta=0))])


def change(plan,tmp,xy=(2,3)):
    p=tmp/'b.png'; im=Image.open(p).convert('RGB'); im.putpixel(xy,(255,0,0)); im.save(p); plan['comparisons'][0]['candidate']=ref(p)


def test_metadata_not_pixels(tmp_path):
    r=v.execute(fixture(tmp_path),tmp_path); assert r['status']=='static_pass'; assert r['checks'][0]['comparison']['changed_pixels']==0; assert r['native_status']=='unverified'


def test_exact_change(tmp_path):
    p=fixture(tmp_path); change(p,tmp_path); r=v.execute(p,tmp_path); c=r['checks'][0]['comparison']; assert r['status']=='failed' and c['changed_pixels']==1 and c['changed_bbox']==[2,3,3,4]


def test_protected_region_overrides_global_tolerance(tmp_path):
    p=fixture(tmp_path); change(p,tmp_path); p['comparisons'][0].update(limits=dict(max_changed_pixels=1,max_channel_delta=255),regions=[dict(id='speaker',rect=[0,0,4,4],limits=dict(max_changed_pixels=0,max_channel_delta=0))]); r=v.execute(p,tmp_path); assert r['checks'][0]['comparison']['status']=='static_pass' and r['status']=='failed'


def test_rgba_alpha_is_not_ignored(tmp_path):
    a=Image.new('RGBA',(4,4),(1,2,3,0)); b=a.copy(); b.putpixel((1,1),(1,2,3,255)); stats,_=v.measure(a,b); assert stats['changed_pixels']==1 and stats['max_channel_delta']==255


@pytest.mark.parametrize('defect',['hash','wrong_size','wrong_format','transparent','bad_region','bad_limits','duplicate','empty','missing_context','unknown_field'])
def test_reject_bad_evidence(tmp_path,defect):
    p=fixture(tmp_path); c=p['comparisons'][0]
    if defect=='hash': c['candidate']['sha256']='0'*64
    elif defect=='wrong_size': Image.new('RGB',(480,320)).save(tmp_path/'b.png'); c['candidate']=ref(tmp_path/'b.png')
    elif defect=='wrong_format': Image.new('RGB',(240,160)).save(tmp_path/'b.png',format='BMP'); c['candidate']=ref(tmp_path/'b.png')
    elif defect=='transparent': Image.new('RGBA',(240,160)).save(tmp_path/'b.png'); c['candidate']=ref(tmp_path/'b.png')
    elif defect=='bad_region': c['regions']=[dict(id='x',rect=[239,0,2,2],limits=c['limits'])]
    elif defect=='bad_limits': c['limits']['max_changed_pixels']=True
    elif defect=='duplicate': p['comparisons'].append(copy.deepcopy(c))
    elif defect=='empty': p['comparisons']=[]
    elif defect=='missing_context': c['context']=' '
    elif defect=='unknown_field': c['ignore_everything']=True
    with pytest.raises(ValueError): v.execute(p,tmp_path)


def test_repeated_edge_stripes_flagged():
    im=Image.new('RGB',(32,32),'black')
    for x in (15,31):
        for y in range(32): im.putpixel((x,y),(255,255,255))
    r=v.repeat(im,dict(id='tiles',rect=[0,0,32,32],tile_size=16,max_seam_share=0)); assert r['status']=='unverified' and len(r['strong_seams'])==2 and r['unique_tiles']==1


def test_uniform_terrain_not_seam_failure():
    im=Image.new('RGB',(32,32),'green'); r=v.repeat(im,dict(id='tiles',rect=[0,0,32,32],tile_size=16,max_seam_share=0)); assert r['status']=='static_pass' and r['seam_share']==0 and r['dominant_share']==1


def test_repetition_without_limits_not_approved():
    assert v.repeat(Image.new('RGB',(32,32)),dict(id='tiles',rect=[0,0,32,32],tile_size=16))['status']=='unverified'


def test_adapter_real_subprocess(tmp_path):
    p=fixture(tmp_path); m=tmp_path/'manifest.json'; m.write_text(json.dumps(p)); c=dict(id='visual',kind='visual_pixels',plan=str(m)); fr.validate(dict(schema=1,name='visual',checks=[c])); work=tmp_path/'work'; work.mkdir(); r=fr.check_one(c,10,work); assert r['status']=='static_pass' and len(r['inputs'])==3


def test_adapter_never_promotes_visual_acceptance():
    assert fr.state({'exit_code':0,'report':{'status':'static_pass','checks':[1],'inputs':{'x':'y'},'native_status':'unverified','visual_acceptance':'accepted'}},'visual_pixels')=='unverified'


def composition_fixture(tmp):
    a=Image.new('RGB',(16,16)); b=Image.new('RGB',(24,16),'green')
    for y in range(16):
        for x in range(16): a.putpixel((x,y),(x//4*50,y//4*50,0))
    a.save(tmp/'reference.png'); b.save(tmp/'candidate.png')
    return dict(schema=1,name='composition',comparisons=[],composition_reviews=[dict(
        id='district',context='explicit equal-scale interior crops',tile_size=4,window_size=2,
        max_window_unique=1,limits=dict(dominant_share=.1,low_variety_window_share=.1),
        reference=dict(image=ref(tmp/'reference.png'),rect=[0,0,16,16]),
        candidate=dict(image=ref(tmp/'candidate.png'),rect=[0,0,24,16]))])


def test_composition_reports_barren_windows_across_sizes(tmp_path):
    p=composition_fixture(tmp_path); r=v.execute(p,tmp_path); c=r['checks'][0]
    assert r['status']=='unverified' and c['reference']['dominant_share']==1/16
    assert c['candidate']['dominant_share']==1 and c['candidate']['low_variety_windows']==15
    assert c['reference']['low_variety_windows']==0 and len(c['review_reasons'])==2
    assert r['visual_acceptance']=='not_evaluated'


def test_composition_identical_not_art_approval(tmp_path):
    p=composition_fixture(tmp_path); c=p['composition_reviews'][0]; c['candidate']=copy.deepcopy(c['reference'])
    r=v.execute(p,tmp_path); assert r['status']=='static_pass' and r['visual_acceptance']=='not_evaluated'


@pytest.mark.parametrize('defect',['hash','unaligned','window','unique','threshold','alpha','missing_context','duplicate'])
def test_composition_rejects_bad_contract(tmp_path,defect):
    p=composition_fixture(tmp_path); c=p['composition_reviews'][0]
    if defect=='hash': c['reference']['image']['sha256']='0'*64
    elif defect=='unaligned': c['candidate']['rect']=[1,0,20,16]
    elif defect=='window': c['window_size']=5
    elif defect=='unique': c['max_window_unique']=4
    elif defect=='threshold': c['limits']['dominant_share']=True
    elif defect=='alpha':
        Image.new('RGBA',(24,16)).save(tmp_path/'candidate.png'); c['candidate']['image']=ref(tmp_path/'candidate.png')
    elif defect=='missing_context': c['context']=' '
    elif defect=='duplicate': p['composition_reviews'].append(copy.deepcopy(c))
    with pytest.raises(ValueError): v.execute(p,tmp_path)


def test_composition_adapter_keeps_review_gate_open(tmp_path):
    p=composition_fixture(tmp_path); m=tmp_path/'manifest.json'; m.write_text(json.dumps(p)); work=tmp_path/'work'; work.mkdir()
    r=fr.check_one(dict(id='composition',kind='visual_pixels',plan=str(m)),10,work)
    assert r['status']=='unverified' and len(r['inputs'])==3


def test_composition_heatmap(tmp_path):
    p=composition_fixture(tmp_path); v.execute(p,tmp_path,tmp_path)
    im=Image.open(tmp_path/'district-composition.png'); assert im.size==(24,16)
    assert im.getpixel((0,0))!=Image.open(tmp_path/'candidate.png').convert('RGBA').getpixel((0,0))


def spatial_fixture(tmp):
    p=composition_fixture(tmp); item=p.pop('composition_reviews')[0]
    item['limits']={m:.1 for m in v.SPATIAL_METRICS}; p['spatial_reviews']=[item]
    return p


def test_spatial_flat_patch_and_no_flat_reflections(tmp_path):
    r=v.execute(spatial_fixture(tmp_path),tmp_path);c=r['checks'][0]
    assert r['status']=='unverified' and c['candidate']['largest_low_variety_patch_share']==1
    assert c['candidate']['low_variety_patches'][0]['windows']==15
    assert c['candidate']['reflected_pair_share']==c['candidate']['repeated_motif_share']==0
    assert r['visual_acceptance']=='not_evaluated'


def tile_pattern(seq):
    im=Image.new('RGB',(len(seq[0])*4,len(seq)*4))
    for y,row in enumerate(seq):
        for x,k in enumerate(row): im.paste((k*30,0,0),(x*4,y*4,(x+1)*4,(y+1)*4))
    return im


def test_spatial_disjoint_motif_not_sliding_overlap():
    im=tile_pattern([[1,2,1,2],[3,4,3,4]])
    r=v.spatial_metrics(im,[0,0,16,8],4,2,1)
    assert r['repeated_motif_origins']==[(0,0),(2,0)]
    im=tile_pattern([[1,1,1],[2,2,2]])
    r=v.spatial_metrics(im,[0,0,12,8],4,2,1)
    assert r['repeated_motif_origins']==[]


def test_spatial_exact_reflection_nonflat():
    im=Image.new('RGB',(8,8),'black'); t=Image.new('RGB',(4,4),'black'); t.putpixel((0,1),(255,0,0))
    im.paste(t,(0,0));im.paste(t.transpose(Image.Transpose.FLIP_LEFT_RIGHT),(4,0))
    r=v.spatial_metrics(im,[0,0,8,8],4,2,1)
    assert r['reflected_pairs']==[dict(from_cell=[0,0],to_cell=[1,0],axis='horizontal')]


def test_spatial_separate_components():
    im=tile_pattern([[1,1,2,3,4,4],[1,1,5,6,4,4]])
    r=v.spatial_metrics(im,[0,0,24,8],4,2,1)
    assert [p['tiles'] for p in r['low_variety_patches']]==[4,4]
    assert r['largest_low_variety_patch_share']==4/12


@pytest.mark.parametrize('bad',['hash','limit','duplicate','unaligned','transparent'])
def test_spatial_rejects_bad_evidence(tmp_path,bad):
    p=spatial_fixture(tmp_path); c=p['spatial_reviews'][0]
    if bad=='hash':c['candidate']['image']['sha256']='0'*64
    elif bad=='limit':c['limits']['reflected_pair_share']=True
    elif bad=='duplicate':p['spatial_reviews'].append(copy.deepcopy(c))
    elif bad=='unaligned':c['candidate']['rect']=[1,0,20,16]
    else:
        Image.new('RGBA',(24,16)).save(tmp_path/'candidate.png'); c['candidate']['image']=ref(tmp_path/'candidate.png')
    with pytest.raises(ValueError):v.execute(p,tmp_path)


def test_spatial_visual_adapter_and_annotation(tmp_path):
    p=spatial_fixture(tmp_path);v.execute(p,tmp_path,tmp_path)
    assert (tmp_path/'district-spatial.png').is_file()
    m=tmp_path/'manifest.json';m.write_text(json.dumps(p));work=tmp_path/'work';work.mkdir()
    r=fr.check_one(dict(id='spatial',kind='visual_pixels',plan=str(m)),10,work)
    assert r['status']=='unverified' and len(r['inputs'])==3
