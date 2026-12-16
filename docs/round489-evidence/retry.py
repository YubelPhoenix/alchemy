import json,os,subprocess,concurrent.futures
from pathlib import Path
R=Path.cwd();O=R.parent/'round489';K=R.parent/'build-kit';rom=R/'out/tbs-en/tbs-en.gba';elf=R/'out/tbs-en/tbs-en.elf';save=K/'qa/pass247/original.sav';env=dict(os.environ,ASHFALL_MGBA_HOST=str(K/'mgba-headless/mgba_host'))
def run(n):
 d=json.load(open(O/'native'/n/'scenario.json'));d['name']+=' retry';steps=d['steps']
 if n in ('home','records'):steps.insert(16,{'wait':1.2})
 else:steps.insert(1,{'press':'DOWN','hold':0.05,'wait':0.3});steps[2]['expect']['near']=[328,312,6]
 out=O/'native'/f'{n}-v2';out.mkdir(exist_ok=True);p=out/'scenario.json';p.write_text(json.dumps(d,indent=2));cmd=['python','tools/ashfall_devkit/runner/ashfall_runner.py',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out),'--base-save',str(save)]
 with (out/'run.log').open('w') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=env)
 return n,r.returncode
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:results=list(e.map(run,['home','records','loading-hint','loading-read']))
print(results);(O/'retry-results.json').write_text(json.dumps(results,indent=2))
