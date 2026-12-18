import json,os,subprocess,sys,concurrent.futures,copy
from pathlib import Path
R=Path.cwd();O=R.parent/'round489';K=R.parent/'build-kit';rom=R/'out/tbs-en/tbs-en.gba';elf=R/'out/tbs-en/tbs-en.elf';save=K/'qa/pass247/original.sav';env=dict(os.environ,ASHFALL_MGBA_HOST=str(K/'mgba-headless/mgba_host'));sys.path.insert(0,str(R/'tools/qa/collision'));import core,sim
m=core.Map(R,'Field_EditorMournhollow');scene='SceneId_Mournhollow';d=json.load(open(R/'tools/ashfall_devkit/runner/scenarios/pass457/mournhollow-full-investigation-path-retry.json'));old=d['steps'];e={i['id']:i for i in json.load(open(O/'candidate/report.json'))['entries']};blocked=[(x,y) for y in range(m.gz0,m.gz1) for x in range(m.gx0,m.gx1) if 1<=m.cell(x,y)['behavior']<=239]
def path(a,b):
 a=m.actor_cell(*a);b=m.actor_cell(*b);seen={a};par={a:None};q=[a]
 while q:
  x,y=q.pop(0)
  for direction,(_,dx,dy) in sim.CARD.items():
   v=(x+dx,y+dy)
   if v in seen or v in blocked or not m.in_bounds(*v):continue
   cs=[m.cell(x,y)['shape_def'],m.cell(*v)['shape_def']]
   if dx and any((c[0]&15)!=0 for c in cs):continue
   if sim.edge(m,x,y,direction,strict=True):seen.add(v);par[v]=(x,y);q.append(v)
 assert b in seen,(a,b);p=[b]
 while p[-1]!=a:p.append(par[p[-1]])
 p.reverse();v=[];heading=None
 for i in range(1,len(p)):
  h=(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1])
  if heading is not None and h!=heading:v.append(p[i-1])
  heading=h
 if len(p)>1:v.append(p[-1])
 # keep axis-specific paths and small final tolerance to avoid tight collision slides
 return [dict(walk_to=[x*16+8,y*16+8],tol=3,budget=100,expect_scene=scene) for x,y in v]
steps=[old[0]];a=e[1]['pixel']
for i,j,k in [(2,5,21),(3,27,43),(4,49,65),(5,74,92)]:
 b=e[i]['pixel'];steps+=path(a,b);steps.append({'expect':{'height':[e[i]['height']-2,e[i]['height']+2]}});ss=copy.deepcopy(old[j:k+1]);
 for index,st in enumerate(ss):
  if 'until' in st and st['until'].get('scene')==scene:ss[index]=dict(st,wait=1.5)
  if st.get('expect',{}).get('scene')==scene:st['expect']['near']=[*b,16];st['expect']['height']=[e[i]['height']-2,e[i]['height']+2]
 steps+=ss;a=b
steps+=path(a,[200,232]);steps+=old[97:];d['name']='R489 connected four clue investigation';d['steps']=steps
jobs=[('connected-v2',d)]
for n in ('loading-hint','loading-read'):
 d=json.load(open(O/'native'/n/'scenario.json'));d['name']+=' south approach';d['start']['xz']=[328,344];d['steps'][1]['expect']['facing']=49152;d['steps'][1]['expect']['near']=[328,344,3];d['steps'][7]['press']='UP';d['steps'][8]['expect']['near']=[328,340,5];d['steps'][10]['walk_to']=[328,360];d['steps'].insert(11,dict(walk_to=[280,360],tol=4,budget=50,expect_scene=scene));jobs.append((n+'-v4',d))
def run(j):
 n,d=j;out=O/'native'/n;out.mkdir(exist_ok=True);p=out/'scenario.json';p.write_text(json.dumps(d,indent=2));cmd=['python','tools/ashfall_devkit/runner/ashfall_runner.py',str(p),'--rom',str(rom),'--elf',str(elf),'--backend','headless','--out',str(out),'--base-save',str(save)]
 with (out/'run.log').open('w') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=env)
 return n,r.returncode
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:rs=list(pool.map(run,jobs))
print(rs);(O/'connected-v2-results.json').write_text(json.dumps(rs,indent=2))
