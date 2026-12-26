import json,os,subprocess,concurrent.futures,sys,re
from pathlib import Path
R=Path.cwd();O=R.parent/'round488';K=R.parent/'build-kit';rom=R/'out/tbs-en/tbs-en.gba';elf=R/'out/tbs-en/tbs-en.elf';save=K/'qa/pass247/original.sav';env=dict(os.environ,ASHFALL_MGBA_HOST=str(K/'mgba-headless/mgba_host')); jobs=[]
scene='SceneId_NorthroadEldermere';base=dict(mode='diagnostic',scene=scene,entrance=1)
def add(n,start,steps):
 out=O/'native'/n;out.mkdir(parents=True,exist_ok=True);p=out/'scenario.json';p.write_text(json.dumps(dict(name='R488 '+n,start=start,steps=steps),indent=2));jobs.append((n,['python','tools/ashfall_devkit/runner/ashfall_runner.py',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out),'--base-save',str(save)],out))
for i,x in enumerate((136,328,568)):
 add(f'stair-{i+1}',dict(base,xz=[x,328]),[{'expect':{'height':[0,2]}},{'shot':'below'},{'walk_to':[x,280],'tol':3,'budget':80,'expect_scene':scene},{'expect':{'height':[30,34]}},{'shot':'above'},{'walk_to':[x,328],'tol':3,'budget':80,'expect_scene':scene},{'expect':{'height':[0,2]}},{'shot':'returned'}])
for i,(x,z) in enumerate([(88,216),(88,264),(200,200),(72,216),(136,216),(88,216)],1):
 sc=f'{scene}In{i:02d}';h=32 if i<=3 else 0
 add(f'door-{i}',dict(mode='diagnostic',scene=sc,entrance=1,xz=[x,z]),[{'press':'DOWN','hold':0.55,'wait':1.5},{'expect':{'scene':scene,'entrance':i+1,'height':[h-2,h+2]}},{'shot':'outside'},{'press':'UP','hold':0.45,'wait':1.5},{'expect':{'scene':sc}},{'shot':'interior'},{'press':'DOWN','hold':0.55,'wait':1.5},{'expect':{'scene':scene,'entrance':i+1,'height':[h-2,h+2]}},{'shot':'returned'}])
for n in ('Named-framed','Sealed-framed','farmer','farm-walk','field-cross'):
 r=json.load(open(R.parent/'perimeter-tests/regression'/n/'report.json'));start=r['start'];steps=[s['step'] for s in r['steps']]
 if n=='farmer':start['xz']=[536,285];steps.insert(0,{'expect':{'height':[30,34]}})
 if n=='farm-walk':start['xz'][1]+=32;steps.insert(0,{'expect':{'height':[30,34]}})
 if n=='field-cross':start['xz'][1]+=32;steps.insert(0,{'expect':{'height':[30,34]}})
 add(n,start,steps)
for n,x,y,d in [('north',25,3,'N'),('south',25,31,'S'),('west',1,17,'W'),('east',40,17,'E'),('northwest',1,3,'NW'),('northeast',40,3,'NE'),('southwest',1,31,'SW'),('southeast',40,31,'SE'),('ledge',16,20,'N')]:
 out=O/'native'/n;out.mkdir(parents=True,exist_ok=True);p=out/'plan.json';p.write_text(json.dumps(dict(name='R488 Eldermere '+n,map='Field_FabEldermere',start=dict(base,xz=[x*16+8,y*16+8]),probes=[{'name':n,'from':[x,y],'dir':d,'expect':'blocked'}],base_save=str(save),limits=dict(total_s=30,probe_s=20)),indent=2));jobs.append((n,['python','tools/qa/collision/ashcol.py','traverse','--plan',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out)],out))
def run(j):
 n,cmd,out=j
 with (out/'run.log').open('w') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=env)
 print(n,r.returncode,flush=True);return (n,r.returncode)
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as e: results=list(e.map(run,jobs))
(O/'native-results.json').write_text(json.dumps(dict(results=results),indent=2))
