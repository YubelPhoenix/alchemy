import json,os,subprocess,concurrent.futures,copy
from pathlib import Path
R=Path.cwd();O=R.parent/'round490';K=R.parent/'build-kit';rom=R/'out/tbs-en/tbs-en.gba';elf=R/'out/tbs-en/tbs-en.elf';save=K/'qa/pass247/original.sav';env=dict(os.environ,ASHFALL_MGBA_HOST=str(K/'mgba-headless/mgba_host')); jobs=[]
scene='SceneId_Veilrest';base=dict(mode='diagnostic',scene=scene,entrance=1,flags=['0x96f','0x89f','0x8e2']);S=R/'tools/ashfall_devkit/runner/scenarios';entries={e['id']:e for e in json.load(open(O/'candidate/report.json'))['entries']}
def add(n,start,steps,req=None):
 out=O/'native'/n;out.mkdir(parents=True,exist_ok=True);p=out/'scenario.json';d=dict(name='R490 '+n,start=start,steps=steps)
 if req:d['requires_symbols']=req
 p.write_text(json.dumps(d,indent=2));jobs.append((n,['python','tools/ashfall_devkit/runner/ashfall_runner.py',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out),'--base-save',str(save)],out))
for i,(x,ey) in enumerate(((168,16),(312,14))):
 low=ey*16+24; high=ey*16-24
 add(f'stair-{i+1}',dict(base,xz=[x,low]),[{'expect':{'height':[0,2]}},{'shot':'below'},{'walk_to':[x,high],'tol':3,'budget':80,'expect_scene':scene},{'expect':{'height':[30,34]}},{'shot':'above'},{'walk_to':[x,low],'tol':3,'budget':80,'expect_scene':scene},{'expect':{'height':[0,2]}},{'shot':'returned'}])
for i,n in [(3,'family'),(4,'provision'),(5,'kitchen'),(6,'lodging')]:
 d=json.load(open(S/f'veilrest-{n}-roundtrip.json'));x,z=entries[i]['pixel'];h=entries[i]['height'];d['start']['xz']=[x,z]
 for st in d['steps']:
  if st.get('expect',{}).get('scene')==scene:st['expect']['near']=[x,z,12];st['expect']['height']=[h-2,h+2]
 add(n,d['start'],d['steps'])
i=2;n='infirmary';x,z=entries[i]['pixel'];h=entries[i]['height'];add(n,dict(base,entrance=i,xz=[x,z]),[{'expect':{'height':[30,34]}},{'shot':'exterior'},{'press':'UP','hold':0.65,'wait':2},{'expect':{'scene':'SceneId_VeilrestInfirmary'}},{'shot':'interior'},{'until':{'scene':scene},'press':'DOWN','hold':0.15,'wait':0.6,'max':14},{'expect':{'scene':scene,'near':[x,z,16],'height':[30,34]}},{'shot':'return'}])
# Preserve original garden and exact item/flag checks; replace only waypoints that now cross a retaining wall.
d=json.load(open(S/'pass457/veilrest-garden.json'));d['start']['entrance']=1;steps=d['steps'];new=[];walks=0
for st in steps:
 if 'walk_to' not in st:
  if st.get('press') in ('DOWN','RIGHT') and st.get('hold')==0.05:
   st['hold']=0.16;st['wait']=0.5
   new.append(st);new.append({'expect':{'facing':16384 if st['press']=='DOWN' else 0}});continue
  if st.get('free'):st['reject_menu']=True
  new.append(st);continue
 walks+=1
 if walks==1:new.append({'walk_to':[296,232],'tol':3,'budget':35})
 elif walks==2:new.extend([{'walk_to':[296,264],'tol':3,'budget':35},{'walk_to':[312,264],'tol':3,'budget':35}])
 elif walks==3:new.extend([{'walk_to':[312,296],'tol':3,'budget':35},{'walk_to':[200,296],'tol':3,'budget':65}])
 elif walks==4:continue
 elif walks==5:new.append({'walk_to':[200,280],'tol':3,'budget':35})
 elif walks==6:continue
 else:raise ValueError(walks)
add('garden',d['start'],new)
for n in ('accept','decline'):
 d=json.load(open(S/f'pass458-veilrest-water-{n}.json'));d['start']['xz']=[376,216];d['start']['entrance']=5;d['steps'].insert(0,{'expect':{'actor_xz':{'9':[376,200]},'actor_y':{'9':32},'height':[30,34]}})
 for st in d['steps']:
  if st.get('press')=='UP':st['hold']=0.16;break
 for st in d['steps']:
  if st.get('expect',{}).get('facing')==49152:break
 add('water-'+n,d['start'],d['steps'],d.get('requires_symbols'))
add('refugee',dict(base,xz=[168,216],entrance=3),[{'expect':{'height':[30,34],'actor_xz':{'8':[200,216]},'actor_y':{'8':32}}},{'press':'RIGHT','hold':0.28,'wait':0.5},{'press':'A','hold':0.18,'wait':1.2},{'expect':{'dialogue':'open','talk_actor':8}},{'shot':'refugee-dialogue'},{'free':True,'max':8,'wait':0.5}])
# Actual edge-contact probes use reachable positions adjacent to the repaired perimeter.
import sys;sys.path[:0]=[str(R/'tools/ashfall_devkit/map_factory'),str(R/'tools/qa/collision')];import core,sim
m=core.Map(R,'Field_EditorVeilrestExterior');seen,_=sim.reach(m,[(16,28)],strict=True,dynamic_blocked=[(12,13),(23,12),(22,18),(13,24)])
for n,x,y,d in [('west',1,21,'W'),('east',32,9,'E'),('south-forest-west',14,26,'S'),('south-forest-east',21,26,'S'),('north-forest',20,5,'N'),('ledge',14,14,'N')]:
 if (x,y) not in seen: print('skip unreachable probe',n,x,y,flush=True);continue
 out=O/'native'/n;out.mkdir(parents=True,exist_ok=True);p=out/'plan.json';p.write_text(json.dumps(dict(name='R490 Veilrest '+n,map='Field_EditorVeilrestExterior',start=dict(base,xz=[x*16+8,y*16+8]),probes=[{'name':n,'from':[x,y],'dir':d,'expect':'blocked'}],base_save=str(save),limits=dict(total_s=30,probe_s=20)),indent=2));jobs.append((n,['python','tools/qa/collision/ashcol.py','traverse','--plan',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out)],out))
def run(j):
 n,cmd,out=j
 with (out/'run.log').open('w') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=env)
 print(n,r.returncode,flush=True);return (n,r.returncode)
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as e: results=list(e.map(run,jobs))
(O/'native-results.json').write_text(json.dumps(dict(results=results),indent=2))
