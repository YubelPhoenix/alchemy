import json, os, subprocess, concurrent.futures
from pathlib import Path
R=Path.cwd(); O=Path('/mnt/data/r563-native'); O.mkdir(exist_ok=True)
K=Path('/mnt/data/ashfall-recovery/build-kit'); env=dict(os.environ,ASHFALL_MGBA_HOST=str(K/'mgba-headless/mgba_host'))
scene='SceneId_NorthroadEldermere'; jobs=[]
base=dict(mode='diagnostic',scene=scene,entrance=1,flags=['0x96f','0x89f'])
def add(n, sc):
    p=O/n; p.mkdir(exist_ok=True); sc['name']='R563 '+n; (p/'scenario.json').write_text(json.dumps(sc,indent=2));jobs.append((n,p))
for n in [f'door-{i}' for i in range(1,7)]+['Named-framed','Sealed-framed']:
    sc=json.loads((R/'docs/round552-evidence/native'/n/'scenario.json').read_text()); add(n,sc)
for n,x,z,tx,tz,h in [('legacy-new-upper',408,328,328,488,0),('legacy-new-lower',40,296,184,280,32),('legacy-r552-west',136,200,184,280,32),('legacy-r552-east',392,200,472,280,32)]:
    conditions={'scene':scene,'near':[tx,tz,4],'height':[h,h+2],'flags':{'0xbe9':1}}
    add(n,dict(start=dict(base,xz=[x,z],clear=['0xbe9']),steps=[{'expect':conditions},{'shot':'recovered'},{'native_save':{'flags':['0xbe9']}},{'reload':conditions},{'shot':'persisted'}]))
for n,x,z,h in [('new-upper-save',408,328,32),('new-lower-save',40,296,0)]:
    conditions={'scene':scene,'near':[x,z,4],'height':[h,h+2],'flags':{'0xbe9':1}}
    add(n,dict(start=dict(base,xz=[x,z],flags=base['flags']+['0xbe9']),steps=[{'expect':conditions},{'shot':'before-save'},{'native_save':{'flags':['0xbe9']}},{'reload':conditions},{'shot':'persisted'}]))
add('bridge',dict(start=dict(base,xz=[648,488],flags=base['flags']+['0xbe9']),steps=[{'shot':'west-bank'},{'walk_to':[712,488],'tol':4,'budget':140,'expect_scene':scene},{'shot':'bridge-centre'},{'wait':1.2},{'shot':'water-animation'},{'walk_to':[792,488],'tol':4,'budget':140,'expect_scene':scene},{'shot':'east-bank'}]))
def run(j):
    n,p=j
    cmd=['python','tools/ashfall_devkit/runner/ashfall_runner.py',str(p/'scenario.json'),'--rom',str(R/'out/tbs-en/tbs-en.gba'),'--elf',str(R/'out/tbs-en/tbs-en.elf'),'--backend','headless','--out',str(p),'--base-save',str(K/'qa/pass247/original.sav')]
    with (p/'run.log').open('w') as f:
        c=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=env,timeout=140).returncode
    print(n,c,flush=True);return (n,c)
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool: results=list(pool.map(run,jobs))
(O/'results.json').write_text(json.dumps(dict(results=results),indent=2))
