import sys,json,re,collections,traceback
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
ROOT=Path('/mnt/data/ashfall-recovery/ashfall'); OUT=ROOT.parent/'round484/town-audit';sys.path.insert(0,str(ROOT/'tools/qa/collision'))
import core,sim
SOURCE='games/tbs/src/scene/'
ENT={196:('alderwatch_scene_tables.inc','sAlderwatchEntrances'),210:('northroad_scene_tables.inc','sNorthroadWaystationEntrances'),216:('gaol.c','blackmereEntrances'),225:('gaol.c','MournhollowEntrances'),230:('gaol.c','parishEntrances'),232:('gaol.c','veilrestEntrances'),244:('northroad_scene_tables.inc','sNorthroadPortVeylanEntrances'),265:('northroad_scene_tables.inc','sNorthroadMoonlightVillageEntrances'),273:('northroad_scene_tables.inc','sNorthroadEldermereEntrances'),280:('northroad_scene_tables.inc','sNorthroadCaerVarethEntrances')}
def scan(r):
 try:
  path,arr=ENT[r['row']];t=(ROOT/(SOURCE+path)).read_text();body=re.search(r'\b'+re.escape(arr)+r'\[\]\s*=\s*\{(.*?)\};',t,re.S)[1]
  entries=[dict(name=a,pixel=[int(x),int(z)],height=int(y)) for a,x,y,z in re.findall(r'\{\s*(\w+)\s*,\s*\w+\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,',body)]
  assert entries,arr
  m=core.Map(ROOT,r['label']);start=entries[0];c=m.actor_cell(*start['pixel']);assert m.in_bounds(*c) and m.kind(m.cell(*c))!='blocked',(start,c)
  seen,_=sim.reach(m,[c],strict=True)
  edge=json.loads((OUT/f"{r['row']}.json").read_text())['edge_nonblocked'];edge=[dict(e,reached_from_primary=tuple(e['cell']) in seen) for e in edge]
  event={}
  for z in range(m.gz0,m.gz1):
   for x in range(m.gx0,m.gx1):
    if m.kind(m.cell(x,z))=='event':event.setdefault(m.cell(x,z)['behavior'],[]).append((x,z))
  events=[dict(id=k,count=len(v),reachable=any(p in seen for p in v),touchable=any((p[0]+dx,p[1]+dz) in seen for p in v for dx,dz in core.NB4)) for k,v in sorted(event.items())]
  for e in entries:e.update(cell=m.actor_cell(*e['pixel']),reachable=m.actor_cell(*e['pixel']) in seen)
  result=dict(town=r['town'],row=r['row'],source=SOURCE+path,array=arr,start=start,entries=entries,reachable_cells=len(seen),edge=edge,events=events,evidence='STATIC strict terrain-only reachability; no actors, gate conditions, dynamic state, native confirmation, or proof of exits.')
  return result
 except BaseException as e:return dict(town=r['town'],row=r['row'],error=str(e),traceback=traceback.format_exc())
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as p:
  rows=[]
  for x in p.map(scan,json.loads((OUT/'exteriors.json').read_text())):
   rows.append(x);print(x['town'],x.get('error'),x.get('reachable_cells'),sum(e['kind']=='walkable' and e['reached_from_primary'] for e in x.get('edge',[])),flush=True)
 (OUT/'exterior-reach.json').write_text(json.dumps(rows,indent=2)+'\n')
