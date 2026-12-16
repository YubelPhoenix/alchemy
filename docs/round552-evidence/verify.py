import json,os,subprocess,concurrent.futures
from pathlib import Path
R=Path.cwd();O=R.parent/'r552';K=R.parent/'recovery/build-kit';rom=R/'out/tbs-en/tbs-en.gba';elf=R/'out/tbs-en/tbs-en.elf';save=K/'qa/pass247/original.sav';env=dict(os.environ,ASHFALL_MGBA_HOST=str(K/'mgba-headless/mgba_host')); jobs=[]
scene='SceneId_NorthroadEldermere';base=dict(mode='diagnostic',scene=scene,entrance=1,flags=['0x96f','0x89f'])
def add(n,scenario,base_save=save):
 out=O/'native'/n;out.mkdir(parents=True,exist_ok=True);p=out/'scenario.json';p.write_text(json.dumps(scenario,indent=2));jobs.append((n,['python','tools/ashfall_devkit/runner/ashfall_runner.py',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out),'--base-save',str(base_save)],out))
for label,x,z,x2 in [('west',184,280,184),('east',472,280,472)]:
 add('legacy-'+label+'-candidate',dict(name='R552 byte-exact old save '+label,start=dict(mode='existing-save',scene=scene,boot_inputs=['START','START']+['A']*24),steps=[{'expect':{'scene':scene,'height':[30,34],'near':[x,z,4]}},{'shot':'recovered'},{'walk_to':[x2,296],'tol':4,'budget':80,'expect_scene':scene},{'shot':'safe'},{'native_save':{'flags':['0x96f','0x89f']}},{'reload':True},{'expect':{'scene':scene,'height':[30,34],'near':[x2,296,4]}},{'shot':'persisted'}]),O/'native'/('legacy-'+label+'-old')/'native-save-2.sav')
for n,x,y,d in [('north',25,3,'N'),('south',25,31,'S'),('west',1,17,'W'),('east',40,17,'E'),('northwest',1,3,'NW'),('northeast',40,3,'NE'),('southwest',1,31,'SW'),('southeast',40,31,'SE'),('ledge',16,20,'N'),('new-west-wall',11,13,'W'),('new-east-wall',27,12,'W')]:
 out=O/'native'/n;out.mkdir(parents=True,exist_ok=True);p=out/'plan.json';p.write_text(json.dumps(dict(name='R552 Eldermere '+n,map='Field_FabEldermere',start=dict(base,xz=[x*16+8,y*16+8]),probes=[{'name':n,'from':[x,y],'dir':d,'expect':'blocked'}],base_save=str(save),limits=dict(total_s=30,probe_s=20)),indent=2));jobs.append((n,['python','tools/qa/collision/ashcol.py','traverse','--plan',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out)],out))
# Fixed camera coverage; use reachable positions close to target viewport centres.
import sys;sys.path.insert(0,str(R/'tools/qa/collision'));import core,sim
m=core.Map(str(R),'Field_FabEldermere');seen,_=sim.reach(m,[(1,30)],strict=True)
for i,y in enumerate([5,12,19,26,30]):
 for j,x in enumerate([5,15,25,36]):
  p,q=min((a for a in seen if m.cell(*a)['behavior']==0 and m.cell(*a)['shape_def'][0]==0),key=lambda a:(a[0]-x)**2+(a[1]-y)**2)
  add(f'sweep-{i}-{j}',dict(name=f'R552 fixed viewport {i}-{j}',start=dict(base,xz=[p*16+8,q*16+8]),steps=[{'shot':'viewport'}]))
def run(j):
 n,cmd,out=j
 with (out/'run.log').open('w') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=env)
 print(n,r.returncode,flush=True);return (n,r.returncode)
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as e: results=list(e.map(run,jobs))
(O/'verify-results.json').write_text(json.dumps(dict(results=results),indent=2))
