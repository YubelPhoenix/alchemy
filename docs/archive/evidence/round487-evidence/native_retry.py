import json,os,subprocess,concurrent.futures,sys
from pathlib import Path
R=Path.cwd();O=R.parent/'round487';K=R.parent/'build-kit';rom=R/'out/tbs-en/tbs-en.gba';elf=R/'out/tbs-en/tbs-en.elf';save=K/'qa/pass247/original.sav';env=dict(os.environ,ASHFALL_MGBA_HOST=str(K/'mgba-headless/mgba_host')); jobs=[]
scene='SceneId_NorthroadCaerVareth';base=dict(mode='diagnostic',scene=scene,entrance=1)
def add(n,scenario):
 out=O/'native'/n;out.mkdir(parents=True,exist_ok=True);p=out/'scenario.json';p.write_text(json.dumps(scenario,indent=2));jobs.append((n,['python','tools/ashfall_devkit/runner/ashfall_runner.py',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out),'--base-save',str(save)],out))
r=json.load(open(O/'native/court-to-family/scenario.json'));r['name']='R487 connected court-to-family retry'
for j,s in enumerate(r['steps']):
 if s.get('walk_to')==[392,360]:r['steps'][j]['walk_to']=[392,344];r['steps'][j+2:j+3]=[{'walk_to':[456,344],'tol':3,'budget':80,'expect_scene':scene},{'walk_to':[456,360],'tol':3,'budget':80,'expect_scene':scene},{'walk_to':[472,360],'tol':3,'budget':80,'expect_scene':scene}];break
add('court-to-family-v2',r)
add('square',dict(name='R487 elevated square exchange',start=dict(base,xz=[136,140],flags=['0x96f','0x89f']),steps=[{'press':'UP','hold':0.08,'wait':0.4},{'expect':{'height':[30,34]}},{'press':'A','hold':0.12,'wait':1.5},{'expect':{'scene':scene,'dialogue':'open','talk_actor':16}},{'shot':'first'},{'press':'A','hold':0.12,'wait':1.5},{'shot':'second'},{'free':True,'max':40,'reject_menu':True,'shots':True},{'expect':{'scene':scene,'dialogue':'closed','height':[30,34]}},{'shot':'released'}]))
# Verify ascent away from stairs is prevented; north upper boundary probes from correctly reachable cells.
for n,x,y,d in [('north',25,3,'N'),('south',25,36,'S'),('west',1,21,'W'),('east',50,21,'E'),('northwest',1,3,'NW'),('northeast',50,3,'NE'),('southwest',1,36,'SW'),('southeast',50,36,'SE'),('ledge',20,24,'N')]:
 out=O/'native'/n;out.mkdir(parents=True,exist_ok=True);p=out/'plan.json';p.write_text(json.dumps(dict(name='R487 Caer Vareth '+n,map='Field_FabCaerVareth',start=dict(base,xz=[x*16+8,y*16+8]),probes=[{'name':n,'from':[x,y],'dir':d,'expect':'blocked'}],base_save=str(save),limits=dict(total_s=30,probe_s=20)),indent=2));jobs.append((n,['python','tools/qa/collision/ashcol.py','traverse','--plan',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out)],out))
def run(j):
 n,cmd,out=j
 with (out/'run.log').open('w') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=env)
 print(n,r.returncode,flush=True);return (n,r.returncode)
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as e: results=list(e.map(run,jobs))
(O/'native-retry-results.json').write_text(json.dumps(dict(results=results),indent=2))
