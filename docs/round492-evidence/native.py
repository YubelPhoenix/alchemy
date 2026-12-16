import json,os,subprocess,concurrent.futures,sys
from pathlib import Path
R=Path.cwd();O=R.parent/'round492';K=Path('/mnt/data/ashfall-recovery/build-kit');rom=R/'out/tbs-en/tbs-en.gba';elf=R/'out/tbs-en/tbs-en.elf';save=K/'qa/pass247/original.sav';env=dict(os.environ,ASHFALL_MGBA_HOST=str(K/'mgba-headless/mgba_host'));jobs=[];S=R/'tools/ashfall_devkit/runner/scenarios';scene='SceneId_Alderwatch';base=dict(mode='diagnostic',scene=scene,entrance=1,flags=['0x96f','0x89f','0x8e2','0xa11'])
def add(n,start,steps,req=None):
 out=O/'native'/n;out.mkdir(parents=True,exist_ok=True);p=out/'scenario.json';d=dict(name='R492 '+n,start=start,steps=steps)
 if req:d['requires_symbols']=req
 p.write_text(json.dumps(d,indent=2));jobs.append((n,['python','tools/ashfall_devkit/runner/ashfall_runner.py',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out),'--base-save',str(save)],out))
def original(n):
 d=json.load(open(S/(n+'.json')));add(n,d['start'],d['steps'],d.get('requires_symbols'))
for n in ['alderwatch-doors-roundtrip','alderwatch-road-reward','alderwatch-road-save-reload','alderwatch-blanket-reward','alderwatch-blanket-repeat','alderwatch-gate-guard-posts','alderwatch-gate-after-report-facing','alderwatch-gate-scout-access','alderwatch-garden-cliff','alderwatch-garden-tree','alderwatch-garden-boulder','alderwatch-well-keeper','alderwatch_established_shop']:original(n)
def walk(x,z,b=60):return {'walk_to':[x,z],'tol':3,'budget':b,'expect_scene':scene}
add('woodland-stairs',dict(base,xz=[88,600]),[{'expect':{'height':[0,2]}},{'shot':'lower-landing'},walk(88,520),{'expect':{'height':[30,34]}},{'shot':'upper-grove'},walk(104,520),{'expect':{'height':[30,34]}},walk(88,520),walk(88,600),{'expect':{'height':[0,2]}},{'shot':'returned'}])
add('woodland-from-gate',dict(base,xz=[312,632]),[walk(312,600),walk(88,600,120),walk(88,520),{'expect':{'height':[30,34]}},{'shot':'woodland-from-road'},walk(88,600),walk(312,600,120),{'shot':'gate-return'}])
for n,x,y,d in [('west-perimeter',1,37,'W'),('south-perimeter',5,37,'S'),('upper-south-ledge',4,34,'S'),('upper-east-ledge',8,33,'E'),('upper-east-corner',8,34,'SE')]:
 out=O/'native'/n;out.mkdir(parents=True,exist_ok=True);p=out/'plan.json';p.write_text(json.dumps(dict(name='R492 Alderwatch '+n,map='Field_Alderwatch_Exterior',start=dict(base,xz=[x*16+8,y*16+8]),probes=[{'name':n,'from':[x,y],'dir':d,'expect':'blocked'}],base_save=str(save),limits=dict(total_s=30,probe_s=20)),indent=2));jobs.append((n,['python','tools/qa/collision/ashcol.py','traverse','--plan',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out)],out))
def run(j):
 n,cmd,out=j
 with (out/'run.log').open('w') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=env)
 print(n,r.returncode,flush=True);return (n,r.returncode)
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as e: results=list(e.map(run,jobs))
(O/'native-results.json').write_text(json.dumps(dict(results=results),indent=2))
