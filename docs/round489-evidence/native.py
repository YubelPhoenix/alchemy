import json,os,subprocess,concurrent.futures,sys,copy
from pathlib import Path
R=Path.cwd();O=R.parent/'round489';K=R.parent/'build-kit';rom=R/'out/tbs-en/tbs-en.gba';elf=R/'out/tbs-en/tbs-en.elf';save=K/'qa/pass247/original.sav';env=dict(os.environ,ASHFALL_MGBA_HOST=str(K/'mgba-headless/mgba_host')); jobs=[]
scene='SceneId_Mournhollow';base=dict(mode='diagnostic',scene=scene,entrance=1,flags=['0x96f','0x89f','0x8e2'],clear=['0xadd','0xade','0xadf','0xae0','0xae1','0xae2','0xae3'])
S=R/'tools/ashfall_devkit/runner/scenarios/pass442';entries={e['id']:e for e in json.load(open(O/'candidate/report.json'))['entries']}
def add(n,start,steps):
 out=O/'native'/n;out.mkdir(parents=True,exist_ok=True);p=out/'scenario.json';p.write_text(json.dumps(dict(name='R489 '+n,start=start,steps=steps),indent=2));jobs.append((n,['python','tools/ashfall_devkit/runner/ashfall_runner.py',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out),'--base-save',str(save)],out))
for i,(x,ey) in enumerate(((104,12),(264,11),(504,12))):
 low=ey*16+24; high=ey*16-24
 add(f'stair-{i+1}',dict(base,xz=[x,low]),[{'expect':{'height':[0,2]}},{'shot':'below'},{'walk_to':[x,high],'tol':3,'budget':80,'expect_scene':scene},{'expect':{'height':[30,34]}},{'shot':'above'},{'walk_to':[x,low],'tol':3,'budget':80,'expect_scene':scene},{'expect':{'height':[0,2]}},{'shot':'returned'}])
for i,n in [(2,'records'),(3,'cottage'),(4,'home'),(5,'provisioner')]:
 d=json.load(open(S/f'clue-{n}.json'));x,z=entries[i]['pixel'];h=entries[i]['height'];d['start']['xz']=[x,z];d['steps'].insert(0,{'expect':{'height':[h-2,h+2]}})
 for st in d['steps']:
  if st.get('expect',{}).get('scene')==scene:
   st['expect']['near']=[x,z,16];st['expect']['height']=[h-2,h+2]
 add(n,d['start'],d['steps'])
add('east-home',dict(base,entrance=6,xz=entries[6]['pixel']),[{'expect':{'height':[30,34]}},{'shot':'outside'},{'press':'UP','hold':0.5,'wait':2},{'expect':{'scene':'SceneId_MournhollowEastHome'}},{'shot':'inside'},{'until':{'scene':scene},'press':'DOWN','hold':0.15,'wait':0.6,'max':12},{'expect':{'scene':scene,'near':[*entries[6]['pixel'],16],'height':[30,34]}},{'shot':'returned'}])
for n in ('loading-read','loading-hint','reconstruction-retry'):
 d=json.load(open(S/f'{n}.json'));add(n,d['start'],d['steps'])
# Use reachable boundary/ledge approaches, not cells inside impassable decorations.
for n,x,y,d in [('southwest',1,22,'SW'),('southeast',28,22,'SE'),('west',1,18,'W'),('east',36,15,'E'),('northwest',1,4,'NW'),('northeast',36,8,'E'),('ledge',14,12,'N')]:
 out=O/'native'/n;out.mkdir(parents=True,exist_ok=True);p=out/'plan.json';p.write_text(json.dumps(dict(name='R489 Mournhollow '+n,map='Field_EditorMournhollow',start=dict(base,xz=[x*16+8,y*16+8]),probes=[{'name':n,'from':[x,y],'dir':d,'expect':'blocked'}],base_save=str(save),limits=dict(total_s=30,probe_s=20)),indent=2));jobs.append((n,['python','tools/qa/collision/ashcol.py','traverse','--plan',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out)],out))
def run(j):
 n,cmd,out=j
 with (out/'run.log').open('w') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=env)
 print(n,r.returncode,flush=True);return (n,r.returncode)
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as e: results=list(e.map(run,jobs))
(O/'native-results.json').write_text(json.dumps(dict(results=results),indent=2))
