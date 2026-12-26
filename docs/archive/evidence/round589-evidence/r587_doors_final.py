import sys,re,json,os,traceback
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
sys.path[:0]=['tools/ashfall_devkit/runner','tools/qa/collision']
import core,sim,pathing
from ashfall_runner import Run
ROOT=Path.cwd(); TABLE='games/tbs/src/scene/northroad_scene_tables.inc'; TEXT=Path(TABLE).read_text()
BASE=Path('/mnt/data/Ashfall-Lower-World-Demo/Ashfall-Lower-World.sav');HOST='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host'
ROM=Path(os.environ.get('DOOR_ROM','/tmp/r586-door-baseline.gba'));ELF=Path(os.environ.get('DOOR_ELF','/tmp/r586-door-baseline.elf'));OUT=Path(os.environ.get('DOOR_OUT','/mnt/data/r587-door-baseline'))
def entr(sc):return {int(r['name']):r['pixel'] for r in sim.parse_entrances(ROOT,TABLE,'sNorthroad'+sc+'Entrances')}
def actors(sc):return [a['pixel'] for a in sim.parse_actors(ROOT,TABLE,'sNorthroad'+sc+'Actors')]
def events(mp,val):return [(x*16+8,z*16+8) for z in range(mp.gz0,mp.gz1) for x in range(mp.gx0,mp.gx1) if mp.cell(x,z)['behavior']==val]
def mk():
 plans=[]
 for sc in ('PortVeylan','Eldermere','CaerVareth'):
  m=pathing.load('Field_Fab'+sc); a=entr(sc); exits=re.search(r'sNorthroad'+sc+r'Exits\[\] = \{(.*?)\n\};',TEXT,re.S)[1]
  for ev,sub,eid in re.findall(r'SCENE_EXIT\((\d+), Northroad(\w+), (\d+)\)',exits):
   ev=int(ev); subentr=entr(sub)[1]; ret=next(int(r) for r in re.findall(r'SCENE_EXIT\(1, Northroad'+sc+r', (\d+)\)',re.search(r'sNorthroad'+sub+r'Exits\[\] = \{(.*?)\n\};',TEXT,re.S)[1])); door=a[ret]; cell=(door[0],door[1]-16)
   assert cell in events(m,ev),(sc,sub,door,events(m,ev)); i=pathing.load('Field_Fab'+sub); outcell=min(events(i,1),key=lambda p:abs(p[0]-subentr[0])+abs(p[1]-subentr[1]));
   # Route from actual gate; at the final door use direct controller input.
   scid='SceneId_Northroad'+sc; iid='SceneId_Northroad'+sub
   steps=[{'expect':{'scene':scid,'near':a[1]+[8]}}, {'walk_to':door,'map':'Field_Fab'+sc,'avoid':actors(sc),'avoid_behaviors':list(range(1,240)),'tol':3,'budget':35,'expect_scene':scid},{'shot':'approach'}, {'press':'UP','hold':0.55,'wait':1.4},{'expect':{'scene':iid,'near':subentr+[10]}},{'shot':'inside'}]
   if sub in ('CaerVarethIn01','CaerVarethIn02'):
    # Native slope extends into z=360. Climb fully onto the flat 32px terrace
    # before turning; the host cell route previously turned on the slope.
    route=[(176,584),(176,336),(door[0],336+(-16 if sub=='CaerVarethIn02' else -16))]
    # Do not cross the entrance event while aligning from above: use row 344
    # to the side of it, then z=360 on the flat terrace.
    route=[(176,584),(176,336),(door[0]+(16 if sub=='CaerVarethIn01' else -16),336),(door[0]+(16 if sub=='CaerVarethIn01' else -16),360),tuple(door)]
    steps=steps[:1]+[{'walk_to':list(w),'tol':3,'budget':35,'expect_scene':scid} for w in route]+steps[2:]
   if outcell[0]==subentr[0] and outcell[1]-subentr[1]==16:
    steps += [{'press':'DOWN','hold':0.55,'wait':1.4}]
   else:
    p=[outcell[0],outcell[1]-16];steps +=[{'walk_to':p,'map':'Field_Fab'+sub,'avoid':actors(sub),'avoid_behaviors':list(range(1,240)),'tol':3,'budget':35,'expect_scene':iid},{'press':'DOWN','hold':0.55,'wait':1.4}]
   steps += [{'expect':{'scene':scid,'near':door+[12]}},{'shot':'returned'}]
   plans.append(dict(name=sub,start=dict(mode='diagnostic',scene=scid,entrance=1,xz=a[1],flags=['0xea0','0xea1','0xea4','0xb13']),steps=steps))
 return plans
def run(plan):
 name=plan['name'];out=OUT/name;r=Run(plan,ROM,ELF,Path('/tmp'),out,BASE,'headless',host=HOST);ok=r.go();return name,ok,r.rep.get('error'),r.rep.get('last_completed'),r.rep.get('current_step')
if __name__=='__main__':
 OUT.mkdir(exist_ok=True);p=mk();(OUT/'plans.json').write_text(json.dumps(p,indent=2));print('PLANS',len(p),flush=True)
 with ProcessPoolExecutor(max_workers=6) as pool:
  fs=[pool.submit(run,x) for x in p]
  for f in as_completed(fs):
   try:print(json.dumps(f.result(),default=str),flush=True)
   except Exception as e:print('EXCEPTION',repr(e),flush=True)
