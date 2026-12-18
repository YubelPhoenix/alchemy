import json,os,subprocess,concurrent.futures,copy,sys
from pathlib import Path
R=Path.cwd();O=R.parent/'round491';K=Path('/mnt/data/ashfall-recovery/build-kit');rom=R/'out/tbs-en/tbs-en.gba';elf=R/'out/tbs-en/tbs-en.elf';save=K/'qa/pass247/original.sav';env=dict(os.environ,ASHFALL_MGBA_HOST=str(K/'mgba-headless/mgba_host')); jobs=[]
scene='SceneId_ForsakenParish';base=dict(mode='diagnostic',scene=scene,entrance=1,flags=['0x96f','0x89f','0x8e2','0x845']);S=R/'tools/ashfall_devkit/runner/scenarios'
def add(n,start,steps,req=None):
 out=O/'native'/n;out.mkdir(parents=True,exist_ok=True);p=out/'scenario.json';d=dict(name='R491 '+n,start=start,steps=steps)
 if req:d['requires_symbols']=req
 p.write_text(json.dumps(d,indent=2));jobs.append((n,['python','tools/ashfall_devkit/runner/ashfall_runner.py',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out),'--base-save',str(save)],out))
def original(n,path):
 d=json.load(open(S/path));add(n,d['start'],d['steps'],d.get('requires_symbols'))
for n,path in [('hearing','pass459/parish-connected-hearing.json'),('full-bag','pass459/parish-full-bag-freed-slot-retry.json'),('world-return','pass457/parish-world-roundtrip.json'),('before-kolima','pass457/parish-before-kolima-control.json'),('reader','pass459/round90/parish-reader-roundtrip.json'),('shelter','pass459/round90/parish-shelter-roundtrip.json'),('mender','parish-mender-roundtrip.json'),('pantry','parish-pantry-roundtrip.json'),('hall','pass459/round88/parish-hall-circulation.json'),('south-grove','pass459/parish-tla-south-grove.json')]:original(n,path)
def walk(x,z,b=50):return {'walk_to':[x,z],'tol':3,'budget':b,'expect_scene':scene}
def height(lo,hi):return {'expect':{'height':[lo,hi],'scene':scene}}
add('west-terrace',dict(base,xz=[152,264]),[height(0,2),{'shot':'lower-memorial'},walk(152,184),height(30,34),walk(104,184),walk(104,232),height(30,34),{'shot':'new-west-overlook'},walk(104,184),walk(152,184),walk(152,264),height(0,2),{'shot':'west-return'}])
add('central-terrace',dict(base,xz=[280,264]),[height(0,2),{'shot':'lower-plaza'},walk(280,184),height(30,34),walk(216,184),walk(216,216),height(30,34),{'shot':'central-belvedere'},walk(216,184),walk(280,184),walk(280,264),height(0,2),{'shot':'central-return'}])
add('entrance-view',dict(base,xz=[280,472]),[{'wait':2},height(0,2),{'shot':'new-gate'},walk(280,424),{'shot':'gate-from-north'},walk(232,424),{'shot':'west-grove'},walk(344,424),{'shot':'east-grove'},walk(280,424),walk(280,472),{'press':'DOWN','hold':0.8,'wait':2},{'expect':{'scene':'SceneId_WorldMap','near':[7530,1146,12]}},{'shot':'world-return'}])
sys.path[:0]=[str(R/'tools/ashfall_devkit/map_factory'),str(R/'tools/qa/collision')];import core,sim
m=core.Map(R,'Field_EditorParishExterior');seen,_=sim.reach(m,[(17,29)],strict=True,dynamic_blocked=[(12,16),(21,17),(8,16),(11,23)])
for n,x,y,d in [('west-gate',17,29,'W'),('east-gate',18,29,'E'),('west-gate-diagonal',15,28,'SE'),('east-gate-diagonal',20,28,'SW'),('west-ledge',6,14,'S'),('central-ledge',13,13,'S'),('central-ledge-diagonal',13,13,'SW'),('upper-lamp',5,14,'W')]:
 if (x,y) not in seen: print('skip unreachable probe',n,x,y,flush=True);continue
 out=O/'native'/n;out.mkdir(parents=True,exist_ok=True);p=out/'plan.json';p.write_text(json.dumps(dict(name='R491 Parish '+n,map='Field_EditorParishExterior',start=dict(base,xz=[x*16+8,y*16+8]),probes=[{'name':n,'from':[x,y],'dir':d,'expect':'blocked'}],base_save=str(save),limits=dict(total_s=30,probe_s=20)),indent=2));jobs.append((n,['python','tools/qa/collision/ashcol.py','traverse','--plan',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out)],out))
def run(j):
 n,cmd,out=j
 with (out/'run.log').open('w') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=env)
 print(n,r.returncode,flush=True);return (n,r.returncode)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=5) as e: results=list(e.map(run,jobs))
 (O/'native-results.json').write_text(json.dumps(dict(results=results),indent=2))
