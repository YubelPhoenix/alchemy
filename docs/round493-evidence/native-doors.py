import json,os,subprocess,concurrent.futures
from pathlib import Path
R=Path.cwd();O=R.parent/'round493';K=Path('/mnt/data/ashfall-recovery/build-kit');rom=R/'out/tbs-en/tbs-en.gba';elf=R/'out/tbs-en/tbs-en.elf';save=K/'qa/pass247/original.sav';env=dict(os.environ,ASHFALL_MGBA_HOST=str(K/'mgba-headless/mgba_host'));jobs=[];S=R/'tools/ashfall_devkit/runner/scenarios';scene='SceneId_Blackmere';base=dict(mode='diagnostic',scene=scene,entrance=1,flags=['0x96f','0x89f','0x8e2','0xb68'])
def add(n,start,steps,req=None):
 out=O/'native'/n;out.mkdir(parents=True,exist_ok=True);p=out/'scenario.json';d=dict(name='R493 '+n,start=start,steps=steps)
 if req:d['requires_symbols']=req
 p.write_text(json.dumps(d,indent=2));jobs.append((n,['python','tools/ashfall_devkit/runner/ashfall_runner.py',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out),'--base-save',str(save)],out))
def original(n):
 d=json.load(open(S/(n+'.json')));add(n.split('/')[-1],d['start'],d['steps'],d.get('requires_symbols'))
for n,x,z,ix,iz in [('Depot',184,344,152,248),('Home',88,152,184,216),('ClerkHome',392,120,104,200),('FamilyHome',88,344,152,216),('Workshop',392,344,152,248)]:
 add('door-'+n.lower(),dict(base,xz=[x,z]),[{'press':'UP','hold':0.48,'wait':2.5},{'expect':{'scene':'SceneId_Blackmere'+n,'near':[ix,iz,10]}},{'shot':'inside'},{'press':'DOWN','hold':0.9,'wait':2.5},{'expect':{'scene':scene,'near':[x,z,12]}},{'shot':'back'}])
for n,x,y,d in [('court-west-diagonal',3,12,'SW'),('court-east-diagonal',9,12,'SE')]:
 out=O/'native'/n;out.mkdir(parents=True,exist_ok=True);p=out/'plan.json';p.write_text(json.dumps(dict(name='R493 Blackmere '+n,map='Field_EditorBlackmere',start=dict(base,xz=[x*16+8,y*16+8]),probes=[{'name':n,'from':[x,y],'dir':d,'expect':'blocked'}],base_save=str(save),limits=dict(total_s=30,probe_s=20)),indent=2));jobs.append((n,['python','tools/qa/collision/ashcol.py','traverse','--plan',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out)],out))
def run(j):
 n,cmd,out=j
 with (out/'run.log').open('w') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=env)
 print(n,r.returncode,flush=True);return (n,r.returncode)
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as e: results=list(e.map(run,jobs))
(O/'native-doors-results.json').write_text(json.dumps(dict(results=results),indent=2))
