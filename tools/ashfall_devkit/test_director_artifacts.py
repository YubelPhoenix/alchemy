"""Artifact lineage, live composition binding and failed generation regressions."""
import json
from pathlib import Path
from PIL import Image
import pytest
import forge_director as director
import director_artifacts as a
from test_forge_director import clean, plan, check, gate


def gen(key, kind, deps=(), **kw):
    return dict(id=key,depends_on=list(deps),generate=dict(kind=kind,**kw))


def land(key='land'):
    return gen(key,'landscape',plan='source.json')


def build(key='build',producer='land'):
    return gen(key,'map_build',[producer],recipe=f'@{producer}:recipe',image=f'@{producer}:image')


def visual():
    return gen('composition','composition_plan',['build'],template='reference.json',image='@build:image')


def review_map():
    return check('review',['build'],kind='map',spec='@build:recipe',built='@build:built')


@pytest.mark.parametrize('bad',[plan(gen('a','shell',command='anything')),
    plan(land(),gen('build','map_build',recipe='@land:recipe',image='@land:image')),
    plan(land(),land('other'),gen('build','map_build',['land','other'],recipe='@land:recipe',image='@other:image')),
    plan(land(),build(),check('x',['build'],kind='map',spec='old.json',built='@build:built')),
    plan(land(),build(),check('x',['build'],kind='event',plan='@build:recipe')),
    plan(land(),build(),gen('x','composition_plan',['build'],template='ref.json',image='@build:recipe')),
    plan(land(),build(),check('x',['build'],kind='visual_pixels',plan='@build:image'))])
def test_invalid_artifact_links(bad):
    with pytest.raises(ValueError): director.validate(bad)


def mock_generator(g,timeout,work):
    paths={}
    for key in a.OUTPUTS[g['kind']]:
        p=work/key
        if key=='built': p.mkdir(); (p/'map.txt').write_text('grid')
        else: p.write_text(key)
        paths[key]=str(p)
    inputs={k:v for p in paths.values() for k,v in a.inventory(p).items()}
    return dict(status='static_pass',inputs=inputs,artifacts=paths)


def test_live_dependency_resolution(clean,tmp_path,monkeypatch):
    calls=[]
    def run(g,timeout,work):
        calls.append(g)
        if g['kind']=='map_build': assert Path(g['recipe']).read_text()=='recipe'
        if g['kind']=='composition_plan': assert Path(g['image']).read_text()=='image'
        return mock_generator(g,timeout,work)
    def review(c,*args):
        calls.append(c); assert not any(v.startswith('@') for v in c.values()); return dict(status='static_pass',inputs={})
    monkeypatch.setattr(a,'run',run); monkeypatch.setattr(director.review,'check_one',review)
    p=plan(land(),build(),visual(),review_map(),check('pixels',['composition'],kind='visual_pixels',plan='@composition:plan'))
    out=tmp_path/'artifacts'; r=director.execute(p,artifact_dir=out)
    assert all(s['status']=='static_pass' for s in r['stages']) and len(calls)==5
    assert (out/'build/built/map.txt').is_file() and r['pipeline_status']=='unverified'


def test_rejected_producer_blocks_consumers(clean,tmp_path,monkeypatch):
    monkeypatch.setattr(a,'run',lambda *args:dict(status='failed',inputs={},artifacts={}))
    monkeypatch.setattr(director.review,'check_one',lambda *args:pytest.fail('must not run'))
    r=director.execute(plan(land(),build(),review_map()),artifact_dir=tmp_path/'out')
    assert [s['status'] for s in r['stages']]==['failed','blocked','blocked']


@pytest.mark.parametrize('mutation',['change','extra'])
def test_artifact_mutation_invalidates_transitive_consumers(clean,tmp_path,monkeypatch,mutation):
    monkeypatch.setattr(a,'run',mock_generator)
    out=tmp_path/'out'
    def review(c,*args):
        if c['id']=='late':
            target=out/'build/built'/('map.txt' if mutation=='change' else 'extra.txt'); target.write_text('mutated')
        return dict(status='static_pass',inputs={})
    monkeypatch.setattr(director.review,'check_one',review)
    r=director.execute(plan(land(),build(),review_map(),check('late',['review'])),artifact_dir=out)
    assert r['changed_inputs'] and all(s['status']=='unverified' for s in r['stages'][1:])


def test_output_must_be_new_and_external(clean,tmp_path):
    with pytest.raises(ValueError): director.execute(plan(land()))
    with pytest.raises(ValueError): director.execute(plan(land()),artifact_dir=tmp_path)
    with pytest.raises(ValueError): director.execute(plan(land()),artifact_dir=director.review.ROOT/'unused')


def test_generated_composition_pins_current_preview(tmp_path):
    image=tmp_path/'candidate.png'; ref=tmp_path/'ref.png'
    for p in (image,ref): Image.new('RGB',(16,16)).save(p)
    template=tmp_path/'template.json'; template.write_text(json.dumps(dict(id='current',context='diagnostic',reference=dict(image=dict(path='ref.png',sha256=a.review.digest(ref)),rect=[0,0,16,16]),candidate=dict(rect=[0,0,16,16]),tile_size=16,window_size=1,max_window_unique=1,limits=dict(dominant_share=0,low_variety_window_share=0))))
    work=tmp_path/'work'; work.mkdir(); g=dict(kind='composition_plan',image=str(image),template=str(template))
    r=a.run(g,30,work); assert r['status']=='static_pass'
    c=json.loads(Path(r['artifacts']['plan']).read_text())['composition_reviews'][0]
    assert c['candidate']['image']==dict(path=str(image),sha256=a.review.digest(image))
    ref.write_text('bad'); assert a.run(g,30,work)['status']=='failed'


def test_resource_receipt_must_match_declared_limits():
    limits={'max_palette_rows':13,'max_channel_error':0}
    good=dict(status='passed',limits=limits,actual={'max_palette_rows':12,'max_channel_error':0},violations=[])
    assert a.valid_resource_receipt(good,limits)
    assert not a.valid_resource_receipt(None,limits)
    assert not a.valid_resource_receipt(dict(good,actual={'max_palette_rows':14,'max_channel_error':0}),limits)
    assert not a.valid_resource_receipt(dict(good,limits={'max_palette_rows':14}),limits)
    assert not a.valid_resource_receipt(dict(good,violations=['bad']),limits)
    assert not a.valid_resource_receipt(dict(good,actual={'max_palette_rows':True,'max_channel_error':0}),limits)
    assert a.valid_resource_receipt(None,{})
