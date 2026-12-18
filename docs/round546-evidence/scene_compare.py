import concurrent.futures as cf, json, os, re, sys, shutil, traceback
from pathlib import Path
R=Path('/mnt/data/forge-review'); repo=Path('/mnt/data/alchemy'); sys.path.insert(0,str(repo/'tools/ashfall_devkit/runner'))
from ashfall_runner import Run
import subprocess, struct
base=Path('/mnt/data/build-kit/qa/pass247/original.sav'); os.environ['ASHFALL_MGBA_HOST']='/mnt/data/build-kit/mgba-headless/mgba_host'
source=(repo/'games/tbs/src/scene/northroad_dispatch.inc').read_text(); old=subprocess.check_output(['git','-C',str(repo),'show','HEAD:games/tbs/src/scene/northroad_dispatch.inc'],text=True)
scenes=re.findall(r'^    NORTHROAD_SCENE\((\w+)\),',source,re.M); assert len(scenes)==len(set(scenes))==44
for suf in ['Entrances','Exits','Actors','Triggers']:
 pairs=re.findall(r'if \(NORTHROAD_SCENE_IS\((\w+)\)\) return s(\w+)'+suf+r';',old)
 assert len(pairs)==44 and all(a==b for a,b in pairs) and set(a for a,b in pairs)==set(scenes),(suf,pairs)
assert not subprocess.check_output(['git','-C',str(repo),'diff','--','games/tbs/src/scene/northroad_scene_tables.inc'])
(R/'dispatch-static.json').write_text(json.dumps({'scenes':scenes,'lookup_pairs':176,'tables_unchanged':True},indent=2))
tables=(repo/'games/tbs/src/scene/northroad_scene_tables.inc').read_text()
roms={'baseline':(R/'r545-baseline.gba',R/'r545-baseline.elf'),'patch':(repo/'out/tbs-en/tbs-en.gba',repo/'out/tbs-en/tbs-en.elf')}
def run(name,version):
 out=R/'scene-boots'/name/version;out.mkdir(parents=True,exist_ok=True); r=None
 try:
  m=re.search(r's'+name+r'Entrances\[\] = \{\s*\{\s*(\d+),\s*\w+,\s*(-?\d+),\s*(-?\d+),\s*(-?\d+)',tables)
  if not m: raise ValueError('entrance parse')
  e,x,y,z=map(int,m.groups()); sc={'name':name+'-'+version,'start':{'mode':'diagnostic','scene':'SceneId_'+name,'entrance':e,'xz':[x,z],'flags':['0x96f','0x89f'],'clear':['0x161']},'steps':[]}
  r=Run(sc,*roms[version],'.',out,base,'headless');r.s=None;r.make_save();r.start_session(r.save);r.boot();r.s.run(60)
  st=r.snap([0x161]); assert st['scene']==r.scene_id('SceneId_'+name) and st['flags']['0x161']==1,st
  # Actor slots are read from live field work, not from authored templates.
  fw=int.from_bytes(r.g.read(r.sym['gFieldWork'],4),'little'); pointers=struct.unpack('<66I',r.g.read(fw+20,264)); actors={}
  for i,p in enumerate(pointers[8:],8):
   if 0x02000000<=p<=0x02040000-20:
    ax,ay,az=struct.unpack('<iii',r.g.read(p+8,12));actors[i]=[ax/65536,ay/65536,az/65536]
  r.shot('arrival');return {'ok':True,'scene':st['scene'],'entrance':st['entrance'],'position':[st[k] for k in ('x','y','z')],'no_encounters':st['flags']['0x161'],'actors':actors,'frames':r.s.frames}
 except Exception as e: return {'ok':False,'error':str(e)}
 finally:
  if r and r.s:r.s.stop()
  shutil.rmtree(out/'session0',ignore_errors=True)
def pair(n):
 a=run(n,'baseline');b=run(n,'patch'); result={'name':n,'baseline':a,'patch':b,'equal':a==b}; print(n,a.get('ok'),b.get('ok'),a==b,flush=True);return result
with cf.ThreadPoolExecutor(max_workers=8) as ex: results=list(ex.map(pair,scenes))
(R/'scene-boots.json').write_text(json.dumps(results,indent=2)); print('complete',sum(x['baseline']['ok'] and x['patch']['ok'] for x in results),sum(x['equal'] for x in results),flush=True)
