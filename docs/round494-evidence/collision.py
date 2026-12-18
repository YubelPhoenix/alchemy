import json, os, subprocess, concurrent.futures
from pathlib import Path
R=Path.cwd(); O=R.parent/'round494'; K=Path('/mnt/data/ashfall-recovery/build-kit'); env=dict(os.environ,ASHFALL_MGBA_HOST=str(K/'mgba-headless/mgba_host')); base=json.load(open(O/'probable-plan.json')); jobs=[]
# First cardinal approach per candidate, independent boot so route failures do not contaminate the next observation.
for cell in dict.fromkeys(tuple(p['target']) for p in base['probes']):
 p=next(p for p in base['probes'] if tuple(p['target'])==cell); out=O/'collision'/p['name'];out.mkdir(parents=True,exist_ok=True); pp=out/'plan.json';plan=dict(base, name='R494 '+p['name'],start=dict(mode='diagnostic',scene='SceneId_Blackmere',entrance=1,flags=['0x96f','0x89f','0x8e2','0xb68'],xz=[v*16+8 for v in p['from']]),probes=[p],base_save=str(K/'qa/pass247/original.sav'),limits=dict(total_s=25,probe_s=15,presses=8));pp.write_text(json.dumps(plan,indent=2));jobs.append((p['name'],out,pp))
def run(job):
 n,out,p=job
 with (out/'run.log').open('w') as f: r=subprocess.run(['python','tools/qa/collision/ashcol.py','traverse','--plan',str(p),'--rom','out/tbs-en/tbs-en.gba','--elf','out/tbs-en/tbs-en.elf','--backend','headless','--out',str(out)],env=env,stdout=f,stderr=subprocess.STDOUT)
 report=json.load(open(out/'traverse_report.json'));row=report['probes'][n];return dict(name=n,returncode=r.returncode,status=row['status'],enters=row.get('enters'),model_agrees=row.get('model_agrees'),note=row.get('note'))
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool: result=list(pool.map(run,jobs))
(O/'collision-results.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
