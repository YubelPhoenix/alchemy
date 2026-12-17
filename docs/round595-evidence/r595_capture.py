import json,sys,os,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ROOT=Path('/mnt/data/ashfall-r563');OUT=Path('/mnt/data/r595-native');HOST='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host';BASE='/mnt/data/ashfall-recovery/build-kit/qa/pass247/original.sav';ROM=ROOT/'out/tbs-en/tbs-en.gba';ELF=ROOT/'out/tbs-en/tbs-en.elf';runner=ROOT/'tools/ashfall_devkit/runner/ashfall_runner.py'
ids={'ACTOR_ELDERMERE_MILLER':10,'ACTOR_ELDERMERE_PETITIONER':11,'ACTOR_ELDERMERE_APPRENTICE':13}
def run(n):
 p=OUT/n;p.mkdir(exist_ok=True);sc=json.load(open(ROOT/f'docs/round341-evidence/{n}-framed.json'));sc['start']['flags']+=['0xea0','0xea1','0xea4','0xbe9'];sc['name']=f'R595 {n} Eldermere routed choice and persistence';(p/'full.json').write_text(json.dumps(sc,indent=2));
 def invoke(scen,out):
  args=[sys.executable,str(runner),str(scen),'--rom',str(ROM),'--elf',str(ELF),'--base-save',BASE,'--backend','headless','--out',str(out)]
  with open(p/(out.name+'.log'),'w') as f: r=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT)
  return r.returncode
 full=invoke(p/'full.json',p/'full');print(n,'full',full,flush=True)
 sc['steps']=sc['steps'][:12];sc['name']+= ' complete event capture';(p/'scenario.json').write_text(json.dumps(sc,indent=2));code=invoke(p/'scenario.json',p/'trace');print(n,'trace',code,flush=True)
 if code: return
 route=json.load(open(p/'trace/route.json'));first=route['boundaries'][0]['frame'];last=route['boundaries'][-1]['frame'];(p/'actors.json').write_text(json.dumps(ids));
 args=[sys.executable,'tools/ashfall_devkit/scene/eventforge.py','native','--plan',f'tools/ashfall_devkit/scene/plans/round595-eldermere-{n.lower()}.json','--route',str(p/'trace/route.json'),'--scenario',str(p/'scenario.json'),'--rom',str(ROM),'--elf',str(ELF),'--save',str(p/'trace/diagnostic.sav'),'--actors',str(p/'actors.json'),'--out',str(p/'cinematic'),'--first',str(first),'--last',str(last),'--stride','1'];
 with open(p/'review.log','w') as f:r=subprocess.run(args,env={**os.environ,'ASHFALL_MGBA_HOST':HOST},stdout=f,stderr=subprocess.STDOUT)
 (p/'review.exit').write_text(str(r.returncode));print(n,'review',r.returncode,first,last,flush=True)
with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(run,('Named','Sealed')))
