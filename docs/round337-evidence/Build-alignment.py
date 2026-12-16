from pathlib import Path
import json,sys
import mapfab as m, statepack as sp
import solve
s=m.Source.get('fab_rift_nexus'); W,H=s.W,s.H
assert (W,H)==(40,42)
base=[[s.cell(li,x,y) for y in range(H) for x in range(W)] for li in range(3)]
# Native socket material, on clear floor adjacent to each lateral opening.
for x in [15,24]:
 assert base[0][22*W+x]==(9,0,0)
 base[0][22*W+x]=(33,0,0)
west=[l[:] for l in base]; east=[l[:] for l in base]
for state,xs,ds,socket in [(west,(16,17),(10,11),15),(east,(22,23),(28,29),24)]:
 state[0][22*W+socket]=(34,0,0)
 for y in (20,21):
  for x,d in zip(xs,ds):
   assert base[0][y*W+x][1]==255
   for li in range(3): state[li][y*W+x]=s.cell(li,d,y)
   assert state[0][y*W+x][1:]==(0,0) and state[1][y*W+x]==state[2][y*W+x]==(0,0,0)
both=[l[:] for l in west]
for li in range(3):
 for i,v in enumerate(east[li]):
  if v!=base[li][i]: both[li][i]=v
spare,strips=sp.pack([base,west,both],W,H)
assert not sp.verify([base,west,both],spare,strips,W,H)
assert not sp.verify([base,east,both],spare,strips[::-1],W,H)
# Existing packed strips occupy rows 0 and 1; retain byte-identical old donor cells.
spare2={(x,y+4):v for (x,y),v in spare.items()}; strips2=[[(x,y+4,w,dx,dy) for x,y,w,dx,dy in group] for group in strips]
assert not sp.verify([base,west,both],spare2,strips2,W,H)
p=Path('games/tbs/src/map/fab_rift_nexus/map.txt'); lines=p.read_text().splitlines(); rows=[r.split() for r in lines[1:]]
for (x,y),v in spare2.items():
 assert s.d['cells'][y*128+x]==(0,0,0)
 while len(rows[y])<=x: rows[y].append('0:0:0')
 rows[y][x]=m.hexcell(v)
for x in [15,24]: rows[22][x]=m.hexcell(base[0][22*W+x])
p.write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
p=Path('games/tbs/src/scene/rift_nexus_strips.inc'); p.write_text(p.read_text()+'\n'+sp.strips_c(['sNexusLateralWest','sNexusLateralEast'],strips2,'R337 independent lateral support alignment.').replace('struct GaolStrip','struct RiftStrip'))
# Model actual base collision, with pillar occupancy and directional cast positions.
walk={(x,y) for y in range(H) for x in range(W) if base[0][y*W+x][1]==0}
plan={'start':['nexus',20,39],'goal':['nexus',20,7],'goal_requires':['west','east','move','force'],'links':[], 'blocked':{'nexus':[[14,22,1,1],[25,22,1,1]]},'puzzles':[
{'key':'west','floor':'nexus','cast_from':[[9,24]],'opens':{}}, {'key':'east','floor':'nexus','cast_from':[[30,24]],'opens':{}},
{'key':'join','floor':'nexus','at':None,'requires':['west','east'],'opens':{'nexus':[[18,11,4,13]]}},
{'key':'move','floor':'nexus','cast_from':[[13,22]],'requires':['join'],'opens':{'nexus':[[14,22,1,1],[16,20,2,2]]},'closes':{'nexus':[[15,22,1,1]]}},
{'key':'force','floor':'nexus','cast_from':[[26,22]],'requires':['join'],'opens':{'nexus':[[25,22,1,1],[22,20,2,2]]},'closes':{'nexus':[[24,22,1,1]]}}]}
result=solve.solve(plan,{'nexus':walk}); assert result['solvable'],result
controls={}
for key in ['west','east','move','force']:
 # Disable via an unreachable standing position, preserving dependency graph.
 from copy import deepcopy
 q=deepcopy(plan); next(p for p in q['puzzles'] if p['key']==key)['cast_from']=[[0,0]]
 controls[key]=solve.solve(q,{'nexus':walk}); assert not controls[key]['solvable']
print(json.dumps({'strips':strips2,'spare_cells':len(spare2),'plan':plan,'solver':result,'negative_controls':controls},indent=2))
