"""R471: verify local western gallery, statepack and preserved Rift progression."""
from pathlib import Path
import subprocess,sys,re,json,copy
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/ashfall_devkit/quest')]
import mapfab as m,statepack as sp,solve
BASE='f760d892314b1aa964d872f0687a6a4570ba9fd8'
MAP='games/tbs/src/map/fab_rift_fractured/map.txt'
SCENE='games/tbs/src/scene/umbral_rift.c';STRIPS='games/tbs/src/scene/rift_fractured_strips.inc'
def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
def state():
 s=m.Source.get('fab_rift_fractured');b=[[s.cell(l,x,y) for y in range(s.H) for x in range(s.W)] for l in range(3)]
 groups={}
 for name in ('sFracturedWestBridge','sFracturedEastBridge','sFracturedAncientJoin','sFracturedWestReturn'):
  groups[name]=[t for a in re.findall(r'\{(-?\d+), (\d+), (\d+), (\d+), (\d+)\}',(ROOT/STRIPS).read_text().split(name+'[] = {')[1].split('};')[0]) if (t:=tuple(map(int,a)))[0]>=0]
 spare={(sx+i,sy):s.d['cells'][sy*128+sx+i] for g in groups.values() for sx,sy,w,dx,dy in g for i in range(w)}
 return s,b,groups,spare

def test_old_walkable_and_donors_preserved():
 s,b,g,p=state();_,prior,_=m.viewer.grid(old(MAP));W,H=s.W,s.H
 new={(x,y) for y in range(H) for x in range(W) if prior[y*128+x][1]==255 and b[0][y*W+x][1]==0};assert len(new)==52
 assert all(prior[y*128+x]==b[0][y*W+x] for y in range(H) for x in range(W) if prior[y*128+x][1]!=255)
 assert all(v==prior[y*128+x] for (x,y),v in p.items() if y!=12)
 assert (ROOT/STRIPS).read_text().startswith(old(STRIPS))
 assert (ROOT/'games/tbs/src/map/fab_rift_fractured/metatiles.tsv').read_text()==old('games/tbs/src/map/fab_rift_fractured/metatiles.tsv')

def test_independent_states_and_restore():
 s,b,g,p=state();W,H=s.W,s.H
 west=g['sFracturedWestBridge']+g['sFracturedWestReturn'];east=g['sFracturedEastBridge'];join=g['sFracturedAncientJoin'];bridge={(x,y) for x in (10,11) for y in range(27,32)}
 a=sp.replay(b,p,[west,east,join],W,H);z=sp.replay(b,p,[east,west,join],W,H)
 assert a[-1]==z[-1];assert all(z[0][c][1]==255 for c in bridge)
 assert all(a[0][c][1:]==(0,0) for c in bridge)
 assert all(a[0][(x+W,y)]==(0,0,0) and a[0][(x,y+H)]==(0,0,0) for x,y in bridge)
 assert all(a[2][c]==a[0][c] for c in bridge)

def test_quest_solver_earned_return_and_negative():
 s,b,g,p=state();walk={(x,y) for y in range(s.H) for x in range(s.W) if b[0][y*s.W+x][1]!=255}
 plan={'start':['hall',23,39],'goal':['hall',10,29],'goal_requires':['vale'],'links':[],'puzzles':[{'key':'vale','floor':'hall','at':[7,15],'opens':{'hall':[[9,18,13,2],[10,27,2,5]]}},{'key':'kalay','floor':'hall','at':[32,15],'opens':{'hall':[[24,18,8,2]]}}]}
 r=solve.solve(plan,{'hall':walk});assert r['solvable'] and 'vale' in r['order']
 denied=copy.deepcopy(plan);denied['puzzles'][0]['cast_from']=[[0,0]];assert not solve.solve(denied,{'hall':walk})['solvable']

def test_unchanged_gate_and_canon():
 cur=(ROOT/SCENE).read_text();prev=old(SCENE);a='static void UmbralRift_FracturedGate(void)';assert cur[cur.index(a):]==prev[prev.index(a):]
 assert (ROOT/'games/tbs/text/en.po').read_text()==old('games/tbs/text/en.po')
 assert (ROOT/'games/tbs/include/flags.h').read_text()==old('games/tbs/include/flags.h')
 assert 'for (row = 31; row >= 27; --row)' in cur
