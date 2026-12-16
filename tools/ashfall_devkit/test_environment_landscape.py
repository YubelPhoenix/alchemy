"""Detached landscape generation; actual native-art fixture plus contract negatives."""
import copy
import hashlib
import json
from pathlib import Path
import pytest
from PIL import Image
import environment_landscape as el

ROOT=el.ROOT

@pytest.fixture(scope='module')
def inputs(tmp_path_factory):
    p=tmp_path_factory.mktemp('landscape')
    s=json.loads((ROOT/'docs/round273-evidence/Boundary-Fixture.json').read_text())
    palm_spec=json.loads((ROOT/'docs/round275-evidence/Fixture-Spec.json').read_text())
    prop=palm_spec['sections'][-1]['ops'][-1]['props'][0]
    path=p/'base.json'; path.write_text(json.dumps(s))
    plan=dict(schema=1,name='landscape test',base=dict(path=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest()),seeds=[10],clusters=[dict(id='verge',rect=[3,1,7,4],focus=[6,2],radius=1,elevation=0,count=1,min_distinct=1,surfaces=['grass'],props=[prop])])
    return p,s,plan


def test_landscape_real_generation_and_replay(inputs):
    p,s,plan=inputs
    r=el.generate(plan,p,p/'result')
    assert r['status']=='static_pass' and r['placements']==1
    assert r['ground_pixels_identical'] and r['ground_shapes_preserved']==120
    assert r['unplanned_upper_pixel_changes']==0
    assert r['reachable_after']==r['reachable_before']-r['new_solid_cells']
    assert r['native_status']=='unverified' and r['visual_acceptance']=='not_evaluated'
    rec=r['clusters'][0]['placements'][0]; x,y=rec['at']
    assert abs(x-6)+abs(y-2)<=1
    spec=json.loads((p/'result'/'Landscape-Spec.json').read_text())
    assert spec['sections'][:-1]==s['sections']
    b=el.mf.Builder(spec);b.build(); assert b.outdoor_furnishing==[rec] or json.loads(json.dumps(b.outdoor_furnishing))==[rec]
    assert el.mf.render(b).tobytes()==Image.open(p/'result'/'After.png').tobytes()


def test_invalid_contracts(inputs):
    _,s,plan=inputs
    for k,v,msg in [('focus',[0,0],'focus outside'),('radius',True,'invalid radius'),('rect',[0,1,5,4],'inside perimeter'),('min_distinct',2,'diversity'),('surfaces',[],'surfaces')]:
        bad=copy.deepcopy(plan);bad['clusters'][0][k]=v
        with pytest.raises(ValueError,match=msg):el.contract(bad,s)
    bad=copy.deepcopy(plan);bad['seeds']=[10,10]
    with pytest.raises(ValueError,match='seeds'):el.contract(bad,s)


def test_stale_base_refusal(inputs):
    p,_,plan=inputs;bad=copy.deepcopy(plan);bad['base']['sha256']='stale'
    with pytest.raises(ValueError,match='fingerprint mismatch'):el.generate(bad,p,p/'stale')
    assert not (p/'stale').exists()


def test_unfit_cluster_retains_failure_without_recipe(inputs):
    p,_,plan=inputs;bad=copy.deepcopy(plan);bad['clusters'][0]['count']=2;bad['clusters'][0]['radius']=0
    r=el.generate(bad,p,p/'unfit');assert r['status']=='failed' and len(r['attempts'])==1
    assert 'fits' in r['attempts'][0]['reason'] and not (p/'unfit'/'Landscape-Spec.json').exists()


def test_distinct_donor_constraint(inputs):
    p,_,plan=inputs; good=copy.deepcopy(plan); g=good['clusters'][0]
    other=json.loads((ROOT/'docs/round296-evidence/Landscape-Plan.json').read_text())['clusters'][0]['props'][0]
    g.update(count=2,min_distinct=2,focus=[4,2],radius=5,props=g['props']+[other])
    r=el.generate(good,p,p/'diverse'); assert r['status']=='static_pass' and r['clusters'][0]['distinct_donors']==2
    bad=copy.deepcopy(good);bad['clusters'][0]['props']=[g['props'][0],g['props'][0]]
    r=el.generate(bad,p,p/'duplicates'); assert r['status']=='failed' and 'diversity' in r['attempts'][0]['reason']
    assert not (p/'duplicates'/'Landscape-Spec.json').exists()


def test_excluded_surface_refusal(inputs):
    p,_,plan=inputs;bad=copy.deepcopy(plan);bad['clusters'][0]['surfaces']=['water']
    r=el.generate(bad,p,p/'surface');assert r['status']=='failed' and not (p/'surface'/'After.png').exists()


def test_outside_art_pixel_change_rejected(monkeypatch):
    a=Image.new('RGBA',(32,32),(0,0,0,0)); b=a.copy();b.putpixel((20,20),(255,0,0,255))
    monkeypatch.setattr(el,'layer_image',lambda obj,layer: a if obj=='base' else b)
    with pytest.raises(ValueError,match='unplanned upper'):el.upper_preservation('base','candidate',{(1,0,0),(2,0,0)})
    assert el.upper_preservation('base','candidate',{(1,1,1),(2,1,1)})=={'1':1,'2':1}


def test_resource_budget_propagates_and_refuses_overflow(inputs):
    p,s,plan=inputs
    good=copy.deepcopy(plan);good['resource_budget']={'max_palette_rows':14,'max_channel_error':0}
    r=el.generate(good,p,p/'budget-good')
    assert r['status']=='static_pass' and r['resource_budget']['status']=='passed'
    spec=json.loads((p/'budget-good'/'Landscape-Spec.json').read_text())
    assert spec['resource_budget']==good['resource_budget']
    bad=copy.deepcopy(good);bad['resource_budget']['max_tiles']=1
    r=el.generate(bad,p,p/'budget-bad')
    assert r['status']=='failed' and 'resource budget: max_tiles' in r['attempts'][0]['reason']
    assert not (p/'budget-bad'/'Landscape-Spec.json').exists()
    s=copy.deepcopy(s);s['resource_budget']={'max_palette_rows':12}
    with pytest.raises(ValueError,match='cannot relax'):el.contract(good,s)


def test_texture_surface_accepted(inputs):
    p,s,plan=inputs
    s=copy.deepcopy(s)
    # Use the same reviewed grass donor as the boundary fixture, but switch
    # its library kind to texture. The placed object's terrain owner is still grass.
    src=el.mf.library_path(s['library']); lines=src.read_text().splitlines()
    count=0
    for i,line in enumerate(lines):
        if line.startswith('terrain\tgrass\t'):
            lines[i]='texture'+line[len('terrain'):];count+=1
    assert count>0
    lib=p/'texture.tsv';lib.write_text('\n'.join(lines)+'\n');s['library']=str(lib)
    # Boundary fixture review may be strict: update only the changed donor.
    if s.get('terrain_review'):
        s['terrain_review']['reviewed']['grass']=el.mf.Library(str(lib),mixed=True).terrain_review('grass')['sha256']
    base=p/'texture-base.json';base.write_text(json.dumps(s));good=copy.deepcopy(plan)
    good['base']=dict(path=base.name,sha256=hashlib.sha256(base.read_bytes()).hexdigest())
    r=el.generate(good,p,p/'textured')
    assert r['status']=='static_pass' and r['placements']==1 and r['ground_pixels_identical']


def test_exact_palette_contract_and_incremental_section(inputs):
    p,s,plan=inputs
    good=copy.deepcopy(plan);good.update(exact_palette=True,resource_budget={'max_channel_error':0})
    r=el.generate(good,p,p/'exact-good')
    assert r['status']=='static_pass' and len(r['palette_reviews'])==1
    assert len(r['palette_reviews'][0]['accepted'])==1 and not r['palette_reviews'][0]['rejected']
    spec=json.loads((p/'exact-good'/'Landscape-Spec.json').read_text())
    with pytest.raises(ValueError,match='unique landscape section'):el.contract(good,spec)
    good['section_id']='second_pass';el.contract(good,spec)
    new=el.recipe(spec,good,10)
    assert new['sections'][:-1]==spec['sections'] and new['sections'][-1]['name']=='second_pass'
    assert new['sections'][-1]['ops'][0]['exact_palette'] is True
    bad=copy.deepcopy(plan);bad['exact_palette']=True
    with pytest.raises(ValueError,match='zero-error'):el.contract(bad,s)


def test_exact_palette_rejects_bad_donor_before_stamping(inputs,monkeypatch):
    import assetforge as af
    p,s,plan=inputs
    good=copy.deepcopy(plan);good.update(exact_palette=True,resource_budget={'max_channel_error':0})
    other=json.loads((ROOT/'docs/round296-evidence/Landscape-Plan.json').read_text())['clusters'][0]['props'][0]
    good['clusters'][0]['props'].append(other)
    # Model an exact-packer refusal for one otherwise reviewed donor; make it
    # first in the seed's order so fallback is exercised independent of layout.
    refused=good['clusters'][0]['props'][0]['reviewed_outdoor']['sha256']
    original=af.exact_palette_trial
    def trial(comp,prop,review,max_rows):
        if review['sha256']==refused:return None
        return original(comp,prop,review,max_rows)
    monkeypatch.setattr(af,'exact_palette_trial',trial)
    class OrderedRandom:
        def __init__(self,*args):pass
        def shuffle(self,items):pass
    # Patch only the placement-local random generator; keep Map Factory RNG.
    import types
    monkeypatch.setattr(af,'random',types.SimpleNamespace(Random=OrderedRandom))
    r=el.generate(good,p,p/'palette-fallback')
    assert r['status']=='static_pass'
    assert r['palette_reviews'][0]['rejected']==[refused]
    assert r['clusters'][0]['placements'][0]['review_sha256']==other['reviewed_outdoor']['sha256']
    assert r['unplanned_upper_pixel_changes']==0


def test_composition_selection_checks_reference_and_regressions(tmp_path):
    # Four-by-four 16px tiles; the reference has unique colors per tile.
    from PIL import ImageDraw
    ref=Image.new('RGB',(64,64)); d=ImageDraw.Draw(ref)
    for y in range(4):
        for x in range(4): d.rectangle((x*16,y*16,x*16+15,y*16+15),fill=(x*50,y*50,0))
    path=tmp_path/'reference.png';ref.save(path)
    sel=dict(reference=dict(image=dict(path=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest()),rect=[0,0,64,64]),candidate_rect=[0,0,64,64],window_size=2,max_window_unique=1,max_excess=dict(low_variety_window_share=0,dominant_share=0),min_low_variety_improvement=.1)
    before=Image.new('RGB',(64,64),'green')
    b,r,_=el.composition_setup(sel,tmp_path,before)
    assert el.composition_candidate(sel,ref,b,r)['status']=='static_pass'
    assert el.composition_candidate(sel,before,b,r)['status']=='unverified'
    assert any('regresses' in x for x in el.composition_candidate(sel,before,r,r)['reasons'])
    bad=copy.deepcopy(sel);bad['reference']['image']['sha256']='0'*64
    with pytest.raises(ValueError,match='hash mismatch'):el.composition_setup(bad,tmp_path,before)
    bad=copy.deepcopy(sel);bad['min_low_variety_improvement']=True
    with pytest.raises(ValueError,match='threshold'):el.composition_setup(bad,tmp_path,before)


def test_composition_search_retains_all_attempts_and_selects_best(inputs,monkeypatch):
    p,s,plan=inputs
    good=copy.deepcopy(plan);good['seeds']=[10,11,12]
    # Real Map Factory generation; substitute only composition scores to exercise
    # deterministic ranking and retention independently of fixture raster content.
    good['composition_selection']={}
    monkeypatch.setattr(el,'composition_setup',lambda *args: ({},{},{}))
    scores=iter([.2,.1,.1])
    monkeypatch.setattr(el,'composition_candidate',lambda *args: dict(status='static_pass',metrics=dict(low_variety_window_share=next(scores),dominant_share=.2)))
    r=el.generate(good,p,p/'ranked')
    assert r['seed']==11 and len(r['attempts'])==3
    assert (p/'ranked'/'After.png').read_bytes()==(p/'ranked'/'Candidate-11.png').read_bytes()
    assert r['visual_acceptance']=='not_evaluated'
    monkeypatch.setattr(el,'composition_candidate',lambda *args: dict(status='unverified',reasons=['reference limit']))
    r=el.generate(good,p,p/'rejected-all')
    assert r['status']=='failed' and len(r['attempts'])==3
    assert not (p/'rejected-all'/'Landscape-Spec.json').exists()
    assert not (p/'rejected-all'/'After.png').exists()
