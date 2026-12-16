"""R349 local optional court connection, exact stored donors and both memory orders."""
from pathlib import Path
import subprocess, sys, re
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/ashfall_devkit/quest')]
import mapfab as m, statepack as sp
import solve
BASE='064405006b3c3ac5b18ab8b2bce6dd42383a1de6'
MAP='games/tbs/src/map/fab_rift_fractured/map.txt'
SCENE='games/tbs/src/scene/umbral_rift.c'
STRIPS='games/tbs/src/scene/rift_fractured_strips.inc'
def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
def state():
 s=m.Source.get('fab_rift_fractured'); b=[[s.cell(l,x,y) for y in range(s.H) for x in range(s.W)] for l in range(3)]
 txt=(ROOT/STRIPS).read_text()
 groups=[]
 for name in ('sFracturedWestBridge','sFracturedEastBridge','sFracturedAncientJoin'):
  groups.append([v for a in re.findall(r'\{(-?\d+), (\d+), (\d+), (\d+), (\d+)\}',txt.split(name+'[] = {')[1].split('};')[0]) if (v:=tuple(map(int,a)))[0]>=0])
 spare={(sx+i,sy):s.d['cells'][sy*128+sx+i] for g in groups for sx,sy,w,dx,dy in g for i in range(w)}
 return s,b,groups,spare

def test_exact_old_grid_and_packed_donors():
 s,b,g,p=state();_,prior,_=m.viewer.grid(old(MAP))
 expected={(x,8) for x in range(88,100)}
 assert {(i%128,i//128) for i,(a,v) in enumerate(zip(prior,s.d['cells'])) if a!=v}==expected-{(92,8),(93,8)}
 assert all(prior[y*128+x]==(0,0,0) for x,y in expected)
 assert (ROOT/STRIPS).read_text().startswith(old(STRIPS))
 for l in range(3):
  for y in range(s.H):
   for x in range(s.W):
    ox,oy=s.offs[l];assert s.cell(l,x,y)==prior[(oy+y)*128+ox+x]

def test_both_orders_and_no_early_crossing():
 s,b,g,p=state(); a=sp.replay(b,p,g,s.W,s.H);z=sp.replay(b,p,[g[1],g[0],g[2]],s.W,s.H)
 assert a[-1]==z[-1]
 new={(x,y) for x in (35,36) for y in range(27,32)}
 for r in (a[0],a[1],z[0],z[1]):assert all(r[c][1]==255 for c in new)
 assert {k for k in a[1] if k[0]<s.W and k[1]<s.H and a[1][k][1]==255 and a[2][k][1]==0}==new
 assert all(a[2][(x,y)][1:]==(0,0) for x,y in new)
 assert all(a[2][(x+s.W,y)]==(0,0,0) and a[2][(x,y+s.H)]==(0,0,0) for x,y in new)

def test_optional_join_quest_model():
 s,b,g,p=state(); walk={(x,y) for y in range(s.H) for x in range(s.W) if b[0][y*s.W+x][1]!=255}
 plan={'start':['hall',23,39],'goal':['hall',35,29],'goal_requires':['vale','kalay','join'],'links':[], 'puzzles':[
  {'key':'vale','floor':'hall','at':[7,15],'opens':{'hall':[[9,18,13,2]]}},
  {'key':'kalay','floor':'hall','at':[32,15],'opens':{'hall':[[24,18,8,2]]}},
  {'key':'join','floor':'hall','at':None,'requires':['vale','kalay'],'opens':{'hall':[[35,27,2,5]]}}]}
 # Lights stand at (7,14) and (32,14), approached from the south.
 assert solve.solve(plan,{'hall':walk})['solvable']
 import copy
 for key in ('vale','kalay'):
  q=copy.deepcopy(plan);next(x for x in q['puzzles'] if x['key']==key)['cast_from']=[[0,0]]
  assert not solve.solve(q,{'hall':walk})['solvable']

def test_runtime_scope_and_append_only_text():
 cur=(ROOT/SCENE).read_text();prev=old(SCENE)
 a='static void UmbralRift_FracturedGate(void)';b='static void UmbralRift_FracturedAncientMemory(void)'
 assert cur[cur.index(a):cur.index(b)]==prev[prev.index(a):prev.index(b)]
 assert cur.count('GameFlag_Get(FLAG_RIFT_FRACTURED_VALE) && GameFlag_Get(FLAG_RIFT_FRACTURED_KALAY)')==prev.count('GameFlag_Get(FLAG_RIFT_FRACTURED_VALE) && GameFlag_Get(FLAG_RIFT_FRACTURED_KALAY)')+3
 assert 'for (row = 31; row >= 27; --row)' in cur
 assert (ROOT/'games/tbs/text/en.po').read_text().startswith(old('games/tbs/text/en.po'))
 assert (ROOT/'games/tbs/include/flags.h').read_text()==old('games/tbs/include/flags.h')
