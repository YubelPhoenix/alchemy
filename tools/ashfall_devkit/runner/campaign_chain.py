#!/usr/bin/env python3
"""Chain genuine native cartridge saves from an unpatched New Game.

Campaignforge checkpoints: with --library DIR every native-save handoff is also kept as a checkpoint (the
64 KiB cartridge save plus a manifest: ROM/ELF, plan, segment, scenario hashes, input and output save hashes,
the scene and flags the game read back, the chain report that earned it). --resume takes the newest checkpoint
in the library for this plan, ROM and ELF whose earlier segments are this plan's own, and starts at the segment
after it. The resumed report says so: its earlier segments are cited, not re-run. Checkpoints are natural only
because the chain that earned them was; nothing is patched, restamped or loaded from a savestate.

This orchestrates ashfall_runner; it never patches, restamps, or restores a
savestate. A successful chain is limited to the specified segment boundaries,
not automatic whole-campaign acceptance. An interrupted or failed run is kept.
"""
from __future__ import annotations
import argparse, hashlib, json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNNER = HERE / 'ashfall_runner.py'

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def scenario_hash(sc):
    return hashlib.sha256(json.dumps(sc,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def read_json(path):
    return json.loads(Path(path).read_text())

def write_json(path, data):
    path = Path(path); tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,indent=2)+'\n'); tmp.replace(path)

class ChainError(ValueError): pass

def load_plan(path):
    path=Path(path).resolve(); plan=read_json(path)
    if set(plan)-{'name','segments'} or not isinstance(plan.get('segments'),list) or not plan['segments']:
        raise ChainError('plan requires a nonempty segments list')
    out=[]
    for i, item in enumerate(plan['segments']):
        if set(item)-{'scenario','handoff_flags'} or 'scenario' not in item:
            raise ChainError(f'segment {i}: only scenario and optional handoff_flags are permitted')
        p=(path.parent/item['scenario']).resolve(); sc=read_json(p)
        start=sc.get('start',{}); required='natural' if i==0 else 'existing-save'
        if start.get('mode')!=required or set(start)-{'mode','scene','boot_inputs','boot_wait','boot_hold'}:
            raise ChainError(f'segment {i}: expected unpatched {required} start')
        steps=sc.get('steps',[])
        if not steps or any('checkpoint' in x for x in steps):
            raise ChainError(f'segment {i}: nonempty steps; emulator savestate handoff forbidden')
        if i<len(plan['segments'])-1:
            if not isinstance(steps[-1].get('native_save'),dict):
                raise ChainError(f'segment {i}: final step must be native_save for next segment')
            flags=item.get('handoff_flags',{})
            if not set(flags)<=set(steps[-1]['native_save'].get('flags',[])):
                raise ChainError(f'segment {i}: handoff flags must be read back by native_save')
        out.append((p,sc,item.get('handoff_flags',{})))
    return plan,out

def validate_report(rep,sc,rom,elf,source_save=None,prior_saved_scene=None):
    if rep.get('status')!='passed' or rep.get('ok') is not True:
        raise ChainError('runner did not pass: '+str(rep.get('error')))
    if (rep.get('rom_sha256'),rep.get('elf_sha256'),rep.get('runner_sha256'),rep.get('scenario_sha256'))!=(rom,elf,sha(RUNNER),scenario_hash(sc)):
        raise ChainError('runner, scenario or ROM/ELF identity mismatch')
    if rep.get('start')!=sc['start'] or 'diagnostic_build_stamp' in rep or 'checkpoint_parent' in rep:
        raise ChainError('unpatched start provenance mismatch')
    if source_save is None:
        if rep.get('source_save_sha256') is not None or sc['start']['mode']!='natural':
            raise ChainError('initial segment must be blank New Game')
    else:
        if rep.get('source_save_sha256')!=source_save or rep.get('boot_state',{}).get('scene')!=prior_saved_scene:
            raise ChainError('continued save hash or saved scene mismatch')
    steps=rep.get('steps',[])
    if len(steps)!=len(sc['steps']) or any(r.get('i')!=i or r.get('step')!=s or r.get('ok') is False for i,(r,s) in enumerate(zip(steps,sc['steps']))):
        raise ChainError('incomplete or divergent executed steps')

def handoff(rep,sc,folder,expected_flags):
    i=len(sc['steps'])-1; step=rep['steps'][i]; saved=step.get('saved_file'); path=Path(folder)/f'native-save-{i}.sav'
    if not isinstance(saved,dict) or not isinstance(saved.get('scene'),int) or not path.is_file() or path.stat().st_size!=65536:
        raise ChainError('missing native 64 KiB cartridge save and readback')
    if any(saved.get('flags',{}).get(k)!=v for k,v in expected_flags.items()):
        raise ChainError('native save flag readback does not meet handoff')
    if 'NATIVE save through the game' not in rep.get('evidence',{}).get('save',''):
        raise ChainError('missing native menu-save evidence')
    return path,sha(path),saved

def keep_checkpoint(library,report,i,sc,rec,save):
    """Store a native-save handoff as a library checkpoint (never overwritten)."""
    dest=Path(library)/report['plan_sha256'][:16]/report['rom_sha256'][:16]/f'{i:03d}'
    if dest.exists():return dest/'manifest.json'
    dest.mkdir(parents=True);(dest/'cartridge.sav').write_bytes(Path(save).read_bytes())
    m={'version':1,'kind':'natural-chain-checkpoint','chain':report['name'],'plan_sha256':report['plan_sha256'],
       'rom_sha256':report['rom_sha256'],'elf_sha256':report['elf_sha256'],'segment':i,'scenario':sc.get('name'),
       'scenario_sha256':rec['scenario_sha256'],'prior_segments':[x['scenario_sha256'] for x in report['segments'][:i+1]],
       'input_save_sha256':rec['input_save_sha256'],'save_sha256':sha(dest/'cartridge.sav'),'saved':rec['native_saved_file'],
       'earned_by':report.get('out'),'resumed_from':report.get('resumed_from')}
    if m['save_sha256']!=rec['output_save_sha256']:raise ChainError('library copy differs from the handoff save')
    write_json(dest/'manifest.json',m);return dest/'manifest.json'

def latest_checkpoint(library,plan_sha,rhash,ehash,segments):
    """The furthest valid checkpoint for this plan, ROM and ELF, or None."""
    base=Path(library)/plan_sha[:16]/rhash[:16]
    if not base.is_dir():return None
    for d in sorted(base.iterdir(),reverse=True):
        try:
            m=read_json(d/'manifest.json')
            if (m.get('version'),m.get('plan_sha256'),m.get('rom_sha256'),m.get('elf_sha256'))!=(1,plan_sha,rhash,ehash):continue
            i=m['segment']
            if i>=len(segments)-1 or m['prior_segments']!=[scenario_hash(sc) for _,sc,_ in segments[:i+1]]:continue
            if sha(d/'cartridge.sav')!=m['save_sha256']:continue
            return d,m
        except (OSError,ValueError,KeyError):continue
    return None

def run(plan_path,rom,elf,out,library=None,resume=False):
    plan,segments=load_plan(plan_path);rom=Path(rom).resolve();elf=Path(elf).resolve();out=Path(out).resolve()
    if out.exists():raise ChainError('chain output must be new (retain earlier failures)')
    out.mkdir(parents=True);rhash,ehash=sha(rom),sha(elf)
    report={'name':plan.get('name','campaign-chain'),'status':'running','scope':'specified segments only; no full campaign claim','rom_sha256':rhash,'elf_sha256':ehash,'plan_sha256':sha(plan_path),'chain_runner_sha256':sha(__file__),'segments':[]}
    report['out']=str(out)
    dest=out/'chain-report.json';write_json(dest,report);previous=None;prev_hash=None;prev_saved=None;first=0
    if resume:
        hit=latest_checkpoint(library,report['plan_sha256'],rhash,ehash,segments) if library else None
        if hit:
            d,m=hit;first=m['segment']+1
            previous=out/'resume-input.sav';previous.write_bytes((d/'cartridge.sav').read_bytes());prev_hash=m['save_sha256'];prev_saved=m['saved']
            report['resumed_from']={'checkpoint':str(d),'manifest_sha256':sha(d/'manifest.json'),'segment':m['segment'],'earned_by':m.get('earned_by')}
            report['segments']=[{'index':j,'scenario':sc.get('name'),'scenario_sha256':scenario_hash(sc),'status':'from checkpoint'} for j,(_,sc,_) in enumerate(segments[:first])]
            write_json(dest,report)
    try:
        for i,(p,sc,flags) in enumerate(segments):
            if i<first:continue
            if sha(rom)!=rhash or sha(elf)!=ehash:raise ChainError('ROM/ELF changed mid-chain')
            folder=out/f'{i:03d}';rec={'index':i,'scenario':sc.get('name'), 'scenario_sha256':scenario_hash(sc),'input_save_sha256':prev_hash,'status':'running'};report['segments'].append(rec);write_json(dest,report)
            if previous is not None and sha(previous)!=prev_hash:raise ChainError('prior save changed before Continue')
            args=[sys.executable,str(RUNNER),str(p),'--backend','headless','--rom',str(rom),'--elf',str(elf),'--out',str(folder)]
            if previous is not None:args+=['--base-save',str(previous)]
            proc=subprocess.run(args,cwd=HERE.parents[2],capture_output=True,text=True)
            rec['returncode']=proc.returncode;rec['stdout']=proc.stdout;rec['stderr']=proc.stderr
            raw=folder/'report.json';rec['report']=str(raw.relative_to(out))
            if not raw.is_file():raise ChainError('runner produced no report')
            rec['report_sha256']=sha(raw);rep=read_json(raw)
            if proc.returncode!=0:raise ChainError(str(rep.get('error') or 'runner failed'))
            validate_report(rep,sc,rhash,ehash,prev_hash,prev_saved['scene'] if prev_saved else None)
            if previous is not None and (sha(previous)!=prev_hash or sha(folder/'unmodified-copy.sav')!=prev_hash):
                raise ChainError('prior cartridge save or exact input copy changed')
            if i<len(segments)-1:
                previous,prev_hash,prev_saved=handoff(rep,sc,folder,flags)
                rec['output_save_sha256']=prev_hash;rec['native_saved_file']=prev_saved;rec['native_save']=str(previous.relative_to(out))
                if library:rec['checkpoint']=str(keep_checkpoint(library,report,i,sc,rec,previous))
            rec['status']='passed';write_json(dest,report)
        report['status']='passed';report['completed_segments']=len(segments)-first;report['native_save_handoffs']=len(segments)-1-first
    except (ChainError, OSError, ValueError, KeyError) as exc:
        report['status']='failed';report['error']=str(exc)
        if report['segments'] and report['segments'][-1]['status']=='running':report['segments'][-1]['status']='failed'
    finally:write_json(dest,report)
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('plan');p.add_argument('--rom',required=True);p.add_argument('--elf',required=True);p.add_argument('--out',required=True)
    p.add_argument('--library',help='keep every native-save handoff as a checkpoint here');p.add_argument('--resume',action='store_true',help='start after the furthest matching checkpoint in --library');a=p.parse_args()
    try:r=run(a.plan,a.rom,a.elf,a.out,a.library,a.resume)
    except (ChainError,OSError) as exc:sys.exit(str(exc))
    print(json.dumps({k:r.get(k) for k in ('name','status','completed_segments','native_save_handoffs','error')}));sys.exit(0 if r['status']=='passed' else 1)
if __name__=='__main__':main()
