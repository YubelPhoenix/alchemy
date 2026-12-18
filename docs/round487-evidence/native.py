import json,os,subprocess,concurrent.futures,sys,re
from pathlib import Path
R=Path.cwd();O=R.parent/'round487';K=R.parent/'build-kit';rom=R/'out/tbs-en/tbs-en.gba';elf=R/'out/tbs-en/tbs-en.elf';save=K/'qa/pass247/original.sav';env=dict(os.environ,ASHFALL_MGBA_HOST=str(K/'mgba-headless/mgba_host')); jobs=[]
scene='SceneId_NorthroadCaerVareth';base=dict(mode='diagnostic',scene=scene,entrance=1)
def add(n,start,steps):
 out=O/'native'/n;out.mkdir(parents=True,exist_ok=True);p=out/'scenario.json';p.write_text(json.dumps(dict(name='R487 '+n,start=start,steps=steps),indent=2));jobs.append((n,['python','tools/ashfall_devkit/runner/ashfall_runner.py',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out),'--base-save',str(save)],out))
for i,x in enumerate((168,392,648)):
 add(f'stair-{i+1}',dict(base,xz=[x,392]),[{'expect':{'height':[0,2]}},{'shot':'below'},{'walk_to':[x,344],'tol':3,'budget':80,'expect_scene':scene},{'expect':{'height':[30,34]}},{'shot':'above'},{'walk_to':[x,392],'tol':3,'budget':80,'expect_scene':scene},{'expect':{'height':[0,2]}},{'shot':'returned'}])
for i,(x,z) in enumerate([(136,168),(152,168),(136,216),(136,152),(136,168),(120,168),(152,216),(152,168),(136,216)],1):
 sc=f'{scene}In{i:02d}';h=32 if i<=5 else 0
 add(f'door-{i}',dict(mode='diagnostic',scene=sc,entrance=1,xz=[x,z]),[{'press':'DOWN','hold':0.55,'wait':1.5},{'expect':{'scene':scene,'entrance':i+1,'height':[h-2,h+2]}},{'shot':'outside'},{'press':'UP','hold':0.45,'wait':1.5},{'expect':{'scene':sc}},{'shot':'interior'},{'press':'DOWN','hold':0.55,'wait':1.5},{'expect':{'scene':scene,'entrance':i+1,'height':[h-2,h+2]}},{'shot':'returned'}])
# R485 actual route re-authored at same quest flags, with stair connection and elevated return.
r=json.load(open('docs/round263-evidence/native-reports.json'))['court-to-family'];steps=[s['step'] for s in r['steps']];
# route before stairs: from x408,y368 on the original lower street, shift to x392 below new stairs.
for j,s in enumerate(steps):
 if s.get('walk_to')==[408,368]: steps[j:j+4]=[{'walk_to':[408,392],'tol':5,'budget':90,'expect_scene':scene},{'walk_to':[392,392],'tol':5,'budget':90,'expect_scene':scene},{'walk_to':[392,360],'tol':3,'budget':90,'expect_scene':scene},{'expect':{'height':[30,34]}},{'walk_to':[472,360],'tol':5,'budget':90,'expect_scene':scene}];break
add('court-to-family',r['start'],steps)
def run(j):
 n,cmd,out=j
 with (out/'run.log').open('w') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=env)
 print(n,r.returncode,flush=True);return (n,r.returncode)
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as e: results=list(e.map(run,jobs))
(O/'native-results.json').write_text(json.dumps(dict(results=results),indent=2))
