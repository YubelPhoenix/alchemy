import json,os,subprocess,concurrent.futures,sys
from pathlib import Path
R=Path.cwd();O=R.parent/'r552';K=R.parent/'recovery/build-kit';rom=R/'out/tbs-en/tbs-en.gba';elf=R/'out/tbs-en/tbs-en.elf';save=K/'qa/pass247/original.sav';env=dict(os.environ,ASHFALL_MGBA_HOST=str(K/'mgba-headless/mgba_host')); jobs=[]
scene='SceneId_NorthroadEldermere'
def add(n,scenario,base=save,rom=rom,elf=elf):
 out=O/'native'/n;out.mkdir(parents=True,exist_ok=True);p=out/'scenario.json';p.write_text(json.dumps(scenario,indent=2));jobs.append((n,['python','tools/ashfall_devkit/runner/ashfall_runner.py',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out),'--base-save',str(base)],out))
def prev(n):
 d=json.loads(subprocess.check_output(['git','show',f'HEAD:docs/round488-evidence/native/{n}/scenario.json']));d['name']='R552 '+n;return d
for n in [f'door-{i}' for i in range(1,7)]+[f'stair-{i}' for i in range(1,4)]+['Named-framed','Sealed-framed','farmer','farm-walk','field-cross']:
 add(n,prev(n))
base=dict(mode='diagnostic',scene=scene,entrance=1,flags=['0x96f','0x89f'])
def walk(x,z):return {'walk_to':[x,z],'tol':4,'budget':140,'expect_scene':scene}
add('connected-west-farm',dict(name='R552 connected west farm',start=dict(base,xz=[24,488]),steps=[{'shot':'arrival'},walk(136,488),walk(136,328),walk(136,280),{'expect':{'height':[30,34]}},{'shot':'upper-stair'},walk(104,280),walk(56,280),walk(56,200),{'shot':'west-field'},walk(56,168),{'shot':'field-north'},walk(56,280),walk(136,280),walk(136,328),{'expect':{'height':[0,2]}},{'shot':'returned'}]))
for label,x,z in [('west',136,200),('east',392,200)]:
 add('legacy-'+label+'-old',dict(name='R551 legacy source '+label,start=dict(base,xz=[x,z]),steps=[{'expect':{'height':[30,34],'near':[x,z,4]}},{'shot':'old-position'},{'native_save':{'flags':['0x96f','0x89f']}}]),rom=O/'baseline.gba',elf=O/'baseline.elf')
def run(j):
 n,cmd,out=j
 with (out/'run.log').open('w') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=env)
 print(n,r.returncode,flush=True);return (n,r.returncode)
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as e: results=list(e.map(run,jobs))
(O/'native-results.json').write_text(json.dumps(dict(results=results),indent=2))
