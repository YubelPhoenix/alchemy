#!/usr/bin/env python3
"""Pinned native controller and optional-scene diagnostics; never natural acceptance.
Title mode uses no cartridge and cannot confirm the name screen. Existing-save
mode uses an unmodified trusted slot-0 fixture, twice, with Campaignforge. Raw
cartridges, ROM copies and native saves stay in temporary private directories.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import native_boot as boot
import native_build_receipt as receipt
import saveforge
from runner.ashfall_runner import Run, Fail, validate_replay_route, nm
from runner.headless.headless_driver import HeadlessSession, HeadlessError, KEYMASK
from runner.visual_pixels import decode_png, pixel_hash

# Limit current integrated fixture coverage to author-approved optional areas.
OPTIONAL = re.compile(r'SceneId_(?:Alderwatch\w*|Blackmere\w*|Gaol\w*|ForgottenGaol\w*|KalaySurveyCavern|SurveyCavern\w*|Observatory\w*|ForbiddenSanctum\w*|UmbralRift\w*|NorthroadHollowCrown\w*|NorthroadSepulcher\w*)\Z')
TITLE_KEYS = {'START', 'B', 'UP', 'DOWN', 'LEFT', 'RIGHT'}
STEP_FIELDS = {
    'expect': {'label'}, 'press': {'hold','wait','times'}, 'wait': set(), 'shot': set(),
    'walk_to': {'map','avoid','avoid_behaviors','tol','budget','expect_scene','diagonal','layer'},
    'until': {'press','max','wait','hold','shots'}, 'free': {'max','wait','hold','shots','pre','pre_at','reject_menu'},
    'native_save': set(), 'reload': set(), 'remember_items': set(), 'remember_coins': set(), 'note': set(),
}



def require(ok, message):
    if not ok: raise ValueError(message)


def validate(plan):
    require(isinstance(plan, dict) and type(plan.get('schema')) is int and plan['schema']==1, 'expected schema-1 native scenario')
    mode=plan.get('mode'); common={'schema','mode','games_tree','files'}
    require(mode in ('title','existing-save'), 'unsupported native scenario mode')
    required=common|({'steps'} if mode=='title' else {'scenario','save'})
    require(required<=set(plan) and set(plan)<=required|({'save_contracts'} if mode=='existing-save' else set()), 'incorrect native scenario fields')
    if 'save_contracts' in plan:
        contracts=plan['save_contracts']
        require(isinstance(contracts,dict) and contracts and all(re.fullmatch(r'0|[1-9][0-9]*',k) and isinstance(v,dict) and v for k,v in contracts.items()), 'invalid save contracts')
    # Reuse the exact native build contract checks, without a second file format.
    boot.validate(dict(schema=1,games_tree=plan['games_tree'],files=plan['files'],frames=[{'frame':1,'sha256':'0'*64}]))
    if mode=='title':
        steps=plan['steps']; require(isinstance(steps,list) and 2<=len(steps)<=16, 'expected bounded title steps')
        total=0; pressed=False
        for step in steps:
            require(isinstance(step,dict) and set(step) in ({'wait','sha256'},{'key','hold','wait','sha256'}), 'invalid title step')
            require(type(step['wait']) is int and 1<=step['wait']<=2400 and boot.valid_hash(step['sha256']), 'invalid title checkpoint')
            total+=step['wait']
            if 'key' in step:
                require(step['key'] in TITLE_KEYS and type(step['hold']) is int and 1<=step['hold']<=60, 'unsafe title input')
                pressed=True; total+=step['hold']
        require(pressed and total<=3600, 'title diagnostic requires input and bounded duration')
        require([s['key'] for s in steps if 'key' in s].count('START')==1 and next(s['key'] for s in steps if 'key' in s)=='START', 'title diagnostic permits only one initial START')
    else:
        for k in ('scenario','save'):
            v=plan[k]; require(isinstance(v,dict) and set(v)=={'path','sha256'} and isinstance(v['path'],str) and v['path'] and boot.valid_hash(v['sha256']), 'invalid pinned '+k)


def validate_scenario(sc):
    require(isinstance(sc,dict) and isinstance(sc.get('name'),str) and isinstance(sc.get('start'),dict), 'invalid Campaignforge scenario')
    start=sc['start']; scene=start.get('scene'); require(start.get('mode')=='existing-save' and isinstance(scene,str) and OPTIONAL.fullmatch(scene), 'only scoped optional existing-save starts supported')
    require(set(start)<={'mode','scene','boot_inputs','boot_wait','boot_hold'}, 'save patch directives forbidden')
    keys=start.get('boot_inputs'); require(isinstance(keys,list) and 1<=len(keys)<=120 and all(isinstance(k,str) and k in KEYMASK for k in keys), 'explicit bounded boot inputs required')
    steps=sc.get('steps'); require(isinstance(steps,list) and 2<=len(steps)<=150, 'bounded scenario steps required')
    scenes={scene}; pending=False; shots=set(); assertions=0
    for step in steps:
        require(isinstance(step,dict), 'invalid step')
        matches=[k for k,fields in STEP_FIELDS.items() if k in step and set(step)<={k}|fields]
        require(len(matches)==1, 'unsupported or ambiguous step')
        for k in ('press','pre'):
            if k in step: require(isinstance(step[k],str) and step[k] in KEYMASK, 'unknown controller input')
        for k in ('hold','wait','budget'):
            if k in step: require(type(step[k]) in (int,float) and 0<step[k]<=120, 'invalid step time bound')
        for k in ('times','max'):
            if k in step: require(type(step[k]) is int and 1<=step[k]<=120, 'invalid iteration bound')
        for field in ('expect','until','reload'):
            if field in step:
                c=step[field]; require(isinstance(c,dict) and c, 'explicit conditions required for '+field)
                assertions+=1
                if 'scene' in c:
                    require(isinstance(c['scene'],str) and OPTIONAL.fullmatch(c['scene']), 'nonoptional scene assertion'); scenes.add(c['scene'])
        if 'expect_scene' in step:
            v=step['expect_scene']; require(isinstance(v,str) and OPTIONAL.fullmatch(v), 'nonoptional walk destination'); scenes.add(v)
        if 'shot' in step:
            require(isinstance(step['shot'],str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}',step['shot']), 'unsafe screenshot name'); require(step['shot'] not in shots and step['shot'] not in {'start','boot-title','unexpected-continue-location'}, 'duplicate or reserved screenshot name'); shots.add(step['shot'])
        if 'native_save' in step:
            require(not pending and isinstance(step['native_save'],dict), 'save must have paired reload'); pending=True
        if 'reload' in step:
            require(pending and 'scene' in step['reload'], 'reload requires native save and explicit scene'); pending=False
        require(not step.get('max_random_battles'), 'automatic random battle handling not supported in this scope')
    require(not pending and shots and assertions and 'expect' in steps[-1] and 'scene' in steps[-1]['expect'], 'need paired saves, a screenshot and final scene assertion')
    return scenes


def title_run(plan, paths, out, tmp, factory):
    rows=[]; expected_timeline=[]; frame=0
    for i,step in enumerate(plan['steps']):
        if 'key' in step:
            expected_timeline.extend([[frame,KEYMASK[step['key']]],[frame+step['hold'],0]]); frame+=step['hold']
        frame+=step['wait']
    for i in range(2):
        with factory(paths['rom'],tmp/f'title-{i}',host=str(paths['host'])) as s:
            frame=0
            for j,step in enumerate(plan['steps']):
                if 'key' in step: s.hold([step['key']],step['hold']); frame+=step['hold']
                frame+=step['wait']; require(s.run(step['wait'])==frame,'unexpected frame count')
                p=out/f'Title-{i}-{j}.png'; s.frame(p); actual=pixel_hash(decode_png(p.read_bytes(),'native_frame'))
                rows.append(dict(session=i,index=j,frame=frame,expected=step['sha256'],actual=actual,match=actual==step['sha256'],image=p.name,png_sha256=receipt.digest(p)))
            require(s.timeline==expected_timeline,'controller timeline mismatch')
    return dict(status='static_pass' if all(r['match'] for r in rows) else 'failed', scope='title/controller only',frames=rows,timeline=expected_timeline,scenario_status='not_evaluated',save_status='not_evaluated')


def scenario_receipt(sc, report, route, work, paths, allowed_ids, contracts=None, root=receipt.ROOT):
    require(report.get('ok') is True and report.get('status')=='passed', 'Campaignforge did not pass')
    expected=hashlib.sha256(json.dumps(sc,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    require(report.get('scenario_sha256')==expected and report.get('start')==sc['start'], 'scenario identity mismatch')
    for k in ('rom','elf'):
        require(report.get(k+'_sha256')==receipt.digest(paths[k]) and route.get(k+'_sha256')==report[k+'_sha256'], 'scenario build identity mismatch')
    require(report.get('source_save_sha256')==receipt.digest(paths['save']) and route['sessions'][0]['save_sha256']==report['source_save_sha256'], 'scenario save identity mismatch')
    validate_replay_route(route,sc,report)
    require([r.get('i') for r in report['steps']]==list(range(len(sc['steps']))) and [r.get('step') for r in report['steps']]==sc['steps'], 'missing or substituted live step receipts')
    require(all(b['state']['scene'] in allowed_ids for b in route['boundaries']), 'diagnostic left scoped optional scenes at a step boundary')
    require(any(sess['timeline'] for sess in route['sessions']), 'missing controller inputs')
    visual=[]; saves=[]; pending=None
    prior_save=paths['save']
    if contracts is not None:
        require(set(contracts)=={str(i) for i,s in enumerate(sc['steps']) if 'native_save' in s}, 'save contracts must cover every native save step')
    for step,row,boundary in zip(sc['steps'],report['steps'],route['boundaries']):
        if 'shot' in step:
            p=work/(step['shot']+'.png'); h=pixel_hash(decode_png(p.read_bytes(),'native_frame'))
            require(h==boundary.get('visual_sha256'), 'screenshot receipt mismatch'); visual.append((p,h))
        if 'native_save' in step:
            pending=row.get('native_write'); require(isinstance(pending,dict) and len(pending.get('records',[]))==2, 'missing native flash write receipt')
            path=work/f'native-save-{row["i"]}.sav'
            require(pending.get('file')==path.name and receipt.digest(path)==pending.get('after_sha256'),'native save fingerprint mismatch')
            audit=saveforge.inspect(path.read_bytes()); require(not audit['errors'] and 0 in audit['files'],'native save integrity failed')
            require(pending.get('slot')==0 and boot.valid_hash(pending.get('before_sha256')) and pending['before_sha256']!=pending['after_sha256'], 'invalid flash write identity')
            for k,rec in enumerate(pending['records']):
                require(isinstance(rec,dict) and rec.get('record')==3*k, 'wrong flash record')
                old,new=rec.get('before'),rec.get('after')
                require(isinstance(new,list) and len(new)==2 and type(new[1]) is int and 1<=new[1]<=65000, 'invalid written record')
                require(old is None or (isinstance(old,list) and len(old)==2 and type(old[1]) is int and 1<=old[1]<=65000), 'invalid prior record')
                require(new[1]==(1 if old is None or old[1]==65000 else old[1]+1), 'record did not advance')
                require([audit['files'][0]['sectors'][k],audit['files'][0]['counters'][k]]==new, 'written record differs from selected native flash record')
            if contracts is not None:
                require(pending['before_sha256']==receipt.digest(prior_save), 'flash predecessor fingerprint mismatch')
                prior_audit=saveforge.inspect(prior_save.read_bytes())
                require(not prior_audit['errors'] and 0 in prior_audit['files'], 'prior native save integrity failed')
                previous=prior_audit['files'][0]
                require([rec['before'] for rec in pending['records']]==[list(pair) for pair in zip(previous['sectors'],previous['counters'])], 'prior flash record differs from actual predecessor')
                verified=saveforge.review(dict(schema=1,name=f'native-save-{row["i"]}',before=str(prior_save),after=str(path),slot=0,contract=contracts[str(row['i'])]),root=root)
                require(verified['status']=='static_pass', 'save persistence contract failed: '+ '; '.join(verified['errors']))
                # Do not publish private filesystem paths or flash data.
                pending=dict(pending,persistence=dict(status=verified['status'],contract=verified['contract'], observations=verified.get('reward_observations')))
                prior_save=path
        if 'reload' in step:
            require(pending and row.get('input_save_sha256')==pending['after_sha256']==route['sessions'][boundary['session']]['save_sha256'],'reload does not use native save receipt')
            saves.append(pending); pending=None
    return visual,saves


def existing_run(plan, paths, out, tmp, runner_factory, root=receipt.ROOT):
    sc=json.loads(paths['scenario'].read_text()); scenes=validate_scenario(sc)
    contracts=plan.get('save_contracts')
    if contracts is not None: require(set(contracts)=={str(i) for i,s in enumerate(sc['steps']) if 'native_save' in s}, 'save contracts must cover every native save step')
    symbols=nm(paths['elf'],paths['nm']); ids={symbols[s] for s in scenes}
    audit=saveforge.inspect(paths['save'].read_bytes()); require(not audit['errors'] and 0 in audit['files'],'trusted slot-0 save failed integrity audit')
    require(audit['files'][0]['scene']==symbols[sc['start']['scene']], 'save not at scoped starting scene')
    runs=[]; prior=None
    for i in range(2):
        work=tmp/f'run-{i}'; runner=runner_factory(sc,paths['rom'],paths['elf'],tmp,work,paths['save'],'headless',nm_tool=paths['nm'],host=str(paths['host']))
        if not runner.go():
            images=[]
            for j,p in enumerate(sorted(work.glob('FAIL-*.png'))):
                dest=out/f'Failure-{i}-{j}.png'; shutil.copyfile(p,dest); images.append(dict(image=dest.name,sha256=receipt.digest(dest)))
            runs.append(dict(session=i,steps=len(runner.rep.get('steps',[])),images=images,error=runner.rep.get('error'),last_completed=runner.rep.get('last_completed')))
            return dict(status='failed',scope='optional existing-save diagnostic',scenario_status='failed',save_status='unverified',runs=runs,reason=runner.rep.get('error'))
        report=json.loads((work/'report.json').read_text()); route=json.loads((work/'route.json').read_text())
        visual,saves=scenario_receipt(sc,report,route,work,paths,ids,contracts,root)
        images=[]
        for j,(p,h) in enumerate(visual):
            dest=out/f'Scenario-{i}-{j}.png'; shutil.copyfile(p,dest); images.append(dict(image=dest.name,sha256=receipt.digest(dest),pixel_sha256=h))
        current=dict(sessions=route['sessions'],boundaries=route['boundaries'],saves=saves)
        runs.append(dict(session=i,steps=len(report['steps']),images=images,route_sha256=receipt.digest(work/'route.json'),evidence=current))
        if prior is not None and current!=prior:
            return dict(status='failed',scope='optional existing-save diagnostic',scenario_status='failed',save_status='unverified',runs=runs,reason='independent live routes differ')
        prior=current
    return dict(status='static_pass',scope='optional existing-save diagnostic',scenario_status='passed',save_status='passed' if saves else 'not_evaluated', persistence_status='passed' if contracts is not None else 'not_evaluated',runs=runs)


def run(plan_path,out,root=receipt.ROOT,session_factory=HeadlessSession,runner_factory=Run):
    plan_path=Path(plan_path).resolve(strict=True); out=Path(out).resolve(); require(not out.exists() and not out.is_relative_to(Path(root).resolve()),'new external output required')
    raw=plan_path.read_bytes(); plan=json.loads(raw); validate(plan); before=receipt.identity(root)
    require(before['games_tree']==plan['games_tree'],'game tree differs from pinned scenario')
    refs=dict(plan['files']); refs.update({k:plan[k] for k in ('scenario','save') if k in plan})
    paths={k:(plan_path.parent/v['path']).resolve(strict=True) for k,v in refs.items()}; inputs={str(plan_path):hashlib.sha256(raw).hexdigest()}
    require(len(set(paths.values())|{plan_path})==len(refs)+1,'inputs must be distinct')
    for k,p in paths.items():
        h=receipt.digest(p); require(h==refs[k]['sha256'],'native input fingerprint mismatch: '+k); inputs[str(p)]=h
    paired=receipt.verify(**{k:paths[k] for k in boot.KEYS-{'host'}},root=root)
    require(paired['source']==before and all(paired['sha256'][k]==inputs[str(paths[k])] for k in boot.KEYS-{'host'}),'paired build identity mismatch')
    out.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory(prefix='ashfall-native-scenario-') as tmp:
        result=title_run(plan,paths,out,Path(tmp),session_factory) if plan['mode']=='title' else existing_run(plan,paths,out,Path(tmp),runner_factory,root)
    require(receipt.identity(root)==before and all(receipt.digest(p)==h for p,h in inputs.items()),'source or native inputs changed during scenario')
    for row in result.get('frames',[]): require(receipt.digest(out/row['image'])==row['png_sha256'],'native screenshot changed')
    for row in result.get('runs',[]):
        for image in row.get('images',[]): require(receipt.digest(out/image['image'])==image['sha256'],'native screenshot changed')
    return dict(schema=1,mode=plan['mode'],source=before,inputs=inputs,pairing=paired,native_status='unverified',gameplay_acceptance='not_evaluated',migration_acceptance='not_evaluated',**result)


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('plan'); p.add_argument('--out',required=True); p.add_argument('--report',required=True,type=Path); a=p.parse_args()
    if a.report.exists(): p.error('report must be new')
    try: result=run(a.plan,a.out)
    except (ValueError,OSError,KeyError,TypeError,Fail,HeadlessError,subprocess.SubprocessError) as e: result=dict(schema=1,status='unverified',native_status='unverified',reason=str(e))
    with a.report.open('x') as f: json.dump(result,f,indent=2); f.write('\n')
    return {'static_pass':0,'failed':1,'unverified':2}[result['status']]

if __name__=='__main__': raise SystemExit(main())
