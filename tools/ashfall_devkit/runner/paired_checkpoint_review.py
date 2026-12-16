"""Read-only comparison of archived Campaignforge checkpoint sessions.

This validates evidence consistency, not live emulator provenance, save migration,
or author acceptance. Expectations must come from an independently pinned plan.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

from visual_pixels import decode_png, pixel_hash


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def valid_hash(h):
    return isinstance(h, str) and re.fullmatch(r'[0-9a-f]{64}', h) is not None


def battle_specs(plan):
    fields = ('formation', 'ending', 'sequence_result', 'return_scene')
    if plan.get('schema') == 1:
        return [{k:plan[k] for k in fields}]
    require(plan.get('schema') == 2 and not any(k in plan for k in fields), 'invalid ordered battle plan')
    specs = plan.get('battles')
    require(isinstance(specs,list) and 1 <= len(specs) <= 64, 'invalid ordered battle list')
    for spec in specs:
        require(isinstance(spec,dict) and set(spec)==set(fields)|{'checkpoint'}, 'invalid ordered battle spec')
        require(isinstance(spec['checkpoint'],str) and re.fullmatch(r'[a-zA-Z0-9_-]+',spec['checkpoint']) and
                type(spec['formation']) is int and spec['formation']>=0 and type(spec['return_scene']) is int and 0<=spec['return_scene']<510 and
                type(spec['sequence_result']) is int, 'invalid ordered battle identity')
        ending,result = spec['ending'],spec['sequence_result']
        require((ending=='defeat' and result==-1) or (ending=='fled' and result==999) or
                (ending=='victory' and 1<=result<=6), 'inconsistent ordered battle outcome')
    require(len({x['checkpoint'] for x in specs})==len(specs), 'duplicate ordered battle checkpoint')
    return specs


def read_session(folder, expected, report_hash):
    folder = Path(folder).resolve(strict=True)
    def read(name):
        p = folder / name
        require(p.is_file() and p.resolve().parent == folder and not p.is_symlink(), 'unsafe or missing evidence: '+name)
        return p.read_bytes()
    raw = read('review.json')
    require(valid_hash(report_hash) and digest(raw) == report_hash, 'report fingerprint mismatch')
    report = json.loads(raw)
    require(report.get('ok') is True, 'session did not pass')
    for key in ('rom_sha256', 'elf_sha256'):
        require(valid_hash(expected[key]) and report.get(key) == expected[key], 'build identity mismatch: '+key)
    require(report.get('scope') == expected['scope'], 'scope mismatch')
    steps = report['steps']
    names = expected['checkpoints']
    require(isinstance(names, list) and names and len(names) == len(set(names)) and all(isinstance(n,str) and re.fullmatch(r'[a-zA-Z0-9_-]+',n) for n in names), 'invalid checkpoint names')
    require([s['name'] for s in steps] == names, 'missing, reordered or substituted checkpoints')
    frames=[]; previous=-1
    for s in steps:
        require(s.get('ok') is True and type(s['frame']) is int and s['frame'] > previous and isinstance(s['state'],dict), 'invalid checkpoint')
        previous=s['frame']; name=s['name']; data=read(name+'.png')
        require(digest(data)==s['frame_sha256'], 'screenshot fingerprint mismatch: '+name)
        frames.append(dict(name=name, frame=previous, state=s['state'], png_sha256=digest(data), pixel_sha256=pixel_hash(decode_png(data,'native_frame'))))
    timeline=report['timeline']; require(isinstance(timeline,list) and timeline,'missing controller timeline')
    last=-1; mask=0
    for event in timeline:
        require(isinstance(event,list) and len(event)==2 and all(type(v) is int for v in event),'invalid controller event')
        frame,value=event
        require(last<=frame<=previous and 0<=value<=1023 and value!=mask,'invalid controller timeline')
        last,mask=frame,value
    require(mask==0,'controller did not release')
    receipts=report['receipts']; require([r.get('i') for r in receipts]==list(range(expected['receipt_count'])),'missing or reordered step receipts')
    battle=[]; active=False; specs=battle_specs(expected)
    for r in receipts:
        require(isinstance(r.get('step'),dict) and r['step'] and r.get('ok',True) is True,'failed or malformed receipt')
        require(not ('battle_checkpoint' in r['step'] and 'fight' in r['step']), 'combined battle entry and outcome receipt')
        if 'battle_checkpoint' in r['step']:
            require(not active and len(battle)<len(specs), 'unexpected or nested battle entry')
            spec=specs[len(battle)]; b=r['battle']
            require(b.get('active') is True and b['formation']==spec['formation'],'wrong battle entry')
            if 'checkpoint' in spec:
                require(r['step']['battle_checkpoint']==spec['checkpoint'], 'wrong ordered battle checkpoint')
            active=True
        if 'fight' in r['step']:
            require(active and len(battle)<len(specs), 'battle outcome without matching entry')
            spec=specs[len(battle)]; b=r['battle']
            require(all(b[k]==spec[k] for k in ('formation','ending','sequence_result','return_scene')), 'battle outcome mismatch')
            # Host elapsed time differs even for identical emulated execution.
            b=dict(b); seconds=b.pop('seconds',None); require(type(seconds) in (float,int) and seconds>=0,'invalid host duration'); r['battle']=b; battle.append(b); active=False
    require(not active and len(battle)==len(specs), 'missing battle entry or outcome receipt')
    require(frames[-1]['state']['scene']==specs[-1]['return_scene'],'final scene mismatch')
    for name, state in expected['state_checks'].items():
        require(name in names and isinstance(state,dict) and state,'invalid state expectation')
        actual=frames[names.index(name)]['state']
        require(all(k in actual and actual[k]==v for k,v in state.items()),'pinned state mismatch: '+name)
    return dict(frames=frames,timeline=timeline,receipts=receipts,battle=battle)


def review(plan, first, second):
    require(plan.get('schema') in (1,2) and len(plan['report_sha256'])==2 and isinstance(plan['state_checks'],dict) and plan['state_checks'],'invalid review plan')
    require(Path(first).resolve()!=Path(second).resolve(),'distinct session directories required')
    a,b=[read_session(p,plan,h) for p,h in zip((first,second),plan['report_sha256'])]
    require(a==b,'paired checkpoint, controller or receipt evidence differs')
    return dict(status='static_pass', evidence_status='archived_consistency_only', native_status='unverified', save_status='not_evaluated', author_acceptance='not_evaluated', checkpoints=len(a['frames']), controller_events=len(a['timeline']), receipts=len(a['receipts']), battle=a['battle'], frames=a['frames'])


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('plan',type=Path); p.add_argument('first'); p.add_argument('second'); p.add_argument('--out',required=True,type=Path); a=p.parse_args()
    try:
        raw=a.plan.read_bytes(); result=review(json.loads(raw),a.first,a.second); result['plan_sha256']=digest(raw)
    except (ValueError,TypeError,KeyError,OSError) as exc:
        result=dict(status='failed',native_status='unverified',reason=str(exc))
    with a.out.open('x') as f: json.dump(result,f,indent=2); f.write('\n')
    return int(result['status']!='static_pass')

if __name__=='__main__': raise SystemExit(main())
