import copy
import json
from pathlib import Path
import pytest
from PIL import Image
import director_native as dn
import forge_director as director
import forge_review as review


@pytest.fixture
def joined(tmp_path):
    source = {'head':'a'*40, 'games_tree':'b'*40}
    native_source = {'commit':source['head'],'games_tree':source['games_tree'],'tree':'c'*40}
    files = {}
    for key in dn.native_boot.KEYS:
        p = tmp_path / key; p.write_text(key)
        files[key] = {'path':str(p),'sha256':review.digest(p)}
    hashes = {k:v['sha256'] for k,v in files.items()}
    rows = {}; works = {}
    for kind in sorted(dn.KINDS):
        work = tmp_path/kind; work.mkdir(); (work/'frames').mkdir(); works[kind] = work
        p = work/'plan.json'
        plan = dict(schema=1,games_tree=source['games_tree'],files=copy.deepcopy(files))
        if kind == 'native_boot':
            plan['frames'] = [{'frame':1,'sha256':'f'*64}]
        else:
            for k in ('scenario','save'):
                f=tmp_path/k; f.write_text(k); plan[k] = {'path':str(f),'sha256':review.digest(f)}
            plan['mode'] = 'existing-save'
        p.write_text(json.dumps(plan))
        inputs = {str(p):review.digest(p), **{v['path']:v['sha256'] for v in files.values()}}
        r = dict(status='static_pass',source=copy.deepcopy(native_source),inputs=inputs,pairing=dict(status='paired',source=copy.deepcopy(native_source),sha256={k:v for k,v in hashes.items() if k!='host'}),native_status='unverified',gameplay_acceptance='not_evaluated',scope='diagnostic')
        frames=[]; runs=[]
        for i in range(2):
            shot=work/'frames'/f'frame-{i}.png'; Image.new('RGB',(240,160),'red').save(shot)
            if kind=='native_boot':
                frames.append(dict(session=i,frame=1,expected='f'*64,actual='f'*64,match=True,image=shot.name,png_sha256=review.digest(shot)))
            else:
                runs.append(dict(session=i,steps=1,images=[dict(image=shot.name,sha256=review.digest(shot))],evidence={'route':True}))
        if kind=='native_boot': r.update(boot_status='passed',save_acceptance='not_evaluated',frames=frames)
        else: r.update(mode='existing-save',scenario_status='passed',save_status='not_evaluated',migration_acceptance='not_evaluated',runs=runs)
        (work/('boot.json' if kind=='native_boot' else 'scenario.json')).write_text(json.dumps(r))
        rows[kind]=dict(kind=kind,status='static_pass',evidence=dict(results=[dict(command=['python','script',str(p)],exit_code=0,report=r)]))
    return list(rows),rows,works,source


def test_shared_live_evidence(joined):
    r=dn.verify(*joined)
    assert r['status']=='passed' and r['boot_stages']==r['optional_scenario_stages']==1
    assert r['gameplay_acceptance']=='not_evaluated' and r['author_acceptance']=='not_evaluated'


@pytest.mark.parametrize('bad',['changed-image','changed-report','different-source','missing-boot','missing-run','different-host','title-only','changed-plan'])
def test_refuses_incomplete_or_mixed_evidence(joined,bad):
    deps,rows,works,source=joined
    row=rows['native_scenario']; r=row['evidence']['results'][0]['report']; work=works['native_scenario']; plan=work/'plan.json'
    if bad=='changed-image': (work/'frames/frame-0.png').write_text('tampered')
    elif bad=='changed-report': (work/'scenario.json').write_text('{}')
    elif bad=='different-source': r['source']['commit']='d'*40
    elif bad=='missing-boot': deps.remove('native_boot')
    elif bad=='missing-run': r['runs'].pop()
    elif bad=='different-host':
        p=work/'other-host';p.write_text('other');d=json.loads(plan.read_text());d['files']['host']={'path':str(p),'sha256':review.digest(p)};plan.write_text(json.dumps(d));r['inputs'][str(plan)]=review.digest(plan);r['inputs'][str(p)]=review.digest(p);(work/'scenario.json').write_text(json.dumps(r))
    elif bad=='title-only':
        d=json.loads(plan.read_text());d.pop('scenario');d.pop('save');d['mode']='title';d['steps']=[dict(wait=1200,sha256='f'*64),dict(key='START',hold=8,wait=90,sha256='f'*64)];plan.write_text(json.dumps(d));r['inputs'][str(plan)]=review.digest(plan);r.pop('runs');r.update(mode='title',scenario_status='not_evaluated',save_status='not_evaluated',timeline=[[1200,8]],frames=[dict(session=i,match=True,image=f'frame-{i}.png',png_sha256=review.digest(work/f'frames/frame-{i}.png')) for i in range(2) for j in range(2)]);(work/'scenario.json').write_text(json.dumps(r))
    elif bad=='changed-plan': plan.write_text('{}')
    with pytest.raises((ValueError,KeyError)): dn.verify(*joined)


def manifest():
    return dict(schema=1,name='scoped',stages=[dict(id=k,depends_on=[],check=dict(kind=k,plan='placeholder')) for k in sorted(dn.KINDS)]+[dict(id='diag',depends_on=sorted(dn.KINDS),gate='native_diagnostic')])


def test_requires_direct_typed_dependencies_and_persistent_evidence():
    m=manifest();assert director.validate(m)[-1]['id']=='diag'
    with pytest.raises(ValueError,match='external artifact'):director.execute(m)
    m['stages'][-1]['depends_on']=['native_boot']
    with pytest.raises(ValueError,match='direct boot and scenario'):director.validate(m)


@pytest.mark.parametrize('tamper',[False,True])
def test_scoped_gate_does_not_promote_general_acceptance(tmp_path,monkeypatch,tamper):
    source=dict(head='fixture',games_tree='game',frozen_games_tree='game',dirty_paths=[])
    monkeypatch.setattr(director,'source_identity',lambda:dict(source))
    def run(c,timeout,work):
        (work/'report.json').write_text('{}')
        if tamper and c['kind']=='native_scenario':(work.parent/'native_boot/report.json').write_text('bad')
        return dict(status='static_pass',inputs={})
    monkeypatch.setattr(director.review,'check_one',run)
    monkeypatch.setattr(dn,'verify',lambda *args:{'status':'passed'})
    r=director.execute(manifest(),artifact_dir=tmp_path/'artifacts')
    assert r['native_diagnostic_status']==('unverified' if tamper else 'passed')
    assert r['native_status']=='unverified' and r['author_acceptance']=='not_evaluated' and r['pipeline_status']=='unverified'
