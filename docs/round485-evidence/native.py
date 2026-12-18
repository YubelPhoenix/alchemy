import json,os,subprocess,concurrent.futures
from pathlib import Path
R=Path.cwd();O=R.parent/'round485';K=R.parent/'build-kit';rom=R/'out/tbs-en/tbs-en.gba';elf=R/'out/tbs-en/tbs-en.elf';save=K/'qa/pass247/original.sav';env=dict(os.environ,ASHFALL_MGBA_HOST=str(K/'mgba-headless/mgba_host')); jobs=[]
for n,x,y,d in [('north',25,1,'N'),('south',25,36,'S'),('west',1,21,'W'),('east',50,21,'E'),('northwest',1,1,'NW'),('northeast',50,1,'NE'),('southwest',1,36,'SW'),('southeast',50,36,'SE')]:
 out=O/'native'/n;out.mkdir(parents=True,exist_ok=True);p=out/'plan.json';p.write_text(json.dumps(dict(name='R485 Caer Vareth '+n,map='Field_FabCaerVareth',start=dict(mode='diagnostic',scene='SceneId_NorthroadCaerVareth',entrance=1,xz=[x*16+8,y*16+8]),probes=[{'name':n,'from':[x,y],'dir':d,'expect':'blocked'}],base_save=str(save),limits=dict(total_s=30,probe_s=20)),indent=2));jobs.append((n,['python','tools/qa/collision/ashcol.py','traverse','--plan',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out)],out))
reports=json.load(open('docs/round263-evidence/native-reports.json'))
for n in [f'door-{i}' for i in range(1,10)]+['court-to-family']:
 r=reports[n];out=O/'native'/n;out.mkdir(parents=True,exist_ok=True);p=out/'scenario.json';p.write_text(json.dumps(dict(name='R485 '+r['scenario'],start=r['start'],steps=[s['step'] for s in r['steps']]),indent=2));jobs.append((n,['python','tools/ashfall_devkit/runner/ashfall_runner.py',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out),'--base-save',str(save)],out))
def run(j):
 n,cmd,out=j
 with (out/'run.log').open('w') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=env)
 print(n,r.returncode,flush=True);return (n,r.returncode)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e: results=list(e.map(run,jobs))
(O/'native-results.json').write_text(json.dumps(dict(results),indent=2));
