import json,os,subprocess,concurrent.futures
from pathlib import Path
R=Path.cwd();O=R.parent/'round493';K=Path('/mnt/data/ashfall-recovery/build-kit');rom=R/'out/tbs-en/tbs-en.gba';elf=R/'out/tbs-en/tbs-en.elf';save=K/'qa/pass247/original.sav';env=dict(os.environ,ASHFALL_MGBA_HOST=str(K/'mgba-headless/mgba_host'));jobs=[];S=R/'tools/ashfall_devkit/runner/scenarios';scene='SceneId_Blackmere';base=dict(mode='diagnostic',scene=scene,entrance=1,flags=['0x96f','0x89f','0x8e2','0xb68'])
def add(n,start,steps,req=None):
 out=O/'native'/n;out.mkdir(parents=True,exist_ok=True);p=out/'scenario.json';d=dict(name='R493 '+n,start=start,steps=steps)
 if req:d['requires_symbols']=req
 p.write_text(json.dumps(d,indent=2));jobs.append((n,['python','tools/ashfall_devkit/runner/ashfall_runner.py',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out),'--base-save',str(save)],out))
def original(n):
 d=json.load(open(S/(n+'.json')));add(n.split('/')[-1],d['start'],d['steps'],d.get('requires_symbols'))
for n in ['pass457/blackmere-clear-courtyard','pass457/blackmere-ration-approach','pass457/blackmere-first-visit-theft','pass457/blackmere-rations-completion','pass457/blackmere-child-reclaim','pass457/blackmere-child-mercy-save','pass457/blackmere-clerkhome-mind-earned','pass457/blackmere-workshop-mind-earned','pass459/round64-blackmere-stock-held','pass459/round64-blackmere-stock-released']:original(n)
def walk(x,z,b=60):return {'walk_to':[x,z],'tol':3,'budget':b,'expect_scene':scene}
add('civic-stairs',dict(base,xz=[120,232]),[{'expect':{'height':[0,2]}},{'shot':'lower-landing'},walk(120,184),{'expect':{'height':[14,18]}},{'shot':'upper-court'},walk(88,184),{'expect':{'height':[14,18]}},{'shot':'upper-west'},walk(120,184),walk(120,232),{'expect':{'height':[0,2]}},{'shot':'returned'}])
add('court-from-street',dict(base,xz=[232,232]),[walk(184,232),walk(120,232),walk(120,184),{'expect':{'height':[14,18]}},{'shot':'court-arrival'},walk(120,232),walk(184,232),walk(232,232),{'shot':'street-return'}])
add('gate',dict(base,xz=[232,360]),[{'shot':'south-gateway'},walk(232,344),{'shot':'gate-from-north'}])
for n,x,y,d in [('southwest-gate',13,22,'S'),('southeast-gate',16,22,'S'),('court-west-ledge',3,12,'W'),('court-east-ledge',9,12,'E'),('court-north-ledge',6,10,'N')]:
 out=O/'native'/n;out.mkdir(parents=True,exist_ok=True);p=out/'plan.json';p.write_text(json.dumps(dict(name='R493 Blackmere '+n,map='Field_EditorBlackmere',start=dict(base,xz=[x*16+8,y*16+8]),probes=[{'name':n,'from':[x,y],'dir':d,'expect':'blocked'}],base_save=str(save),limits=dict(total_s=30,probe_s=20)),indent=2));jobs.append((n,['python','tools/qa/collision/ashcol.py','traverse','--plan',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out)],out))
def run(j):
 n,cmd,out=j
 with (out/'run.log').open('w') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=env)
 print(n,r.returncode,flush=True);return (n,r.returncode)
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as e: results=list(e.map(run,jobs))
(O/'native-results.json').write_text(json.dumps(dict(results=results),indent=2))
