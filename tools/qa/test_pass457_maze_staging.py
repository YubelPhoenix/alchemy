"""Maze entry/echo composition: preserve native art and reciprocal exits."""
from round_anchor import anchored
from pathlib import Path
import sys, subprocess, re
from collections import deque
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
BASE='2108e804a7'
def old(path):
 return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT,text=True)
def section(text,name):
 return text.split(name+'[] = {',1)[1].split('};',1)[0]
@anchored('3dbc0d0094')  # round guard: checked at its own round
def test_echo_step_moves_only_two_cells_without_art_or_collision_changes():
 p='games/tbs/src/map/map_182/map.txt'
 original=mapfab.viewer.grid(old(p))[1]
 current=mapfab.viewer.grid((ROOT/p).read_text())[1]
 assert len(original)==len(current)==128*128
 changes={}; art_changes=set()
 for i,(a,b) in enumerate(zip(original,current)):
  x,y=i%128,i//128
  assert a[0]&0xf000==b[0]&0xf000 and a[2]==b[2]
  if a[0]!=b[0]:art_changes.add((x,y))
  if a[1]!=b[1]:changes[(x,y)]=(a[1],b[1])
 # The later floor-fragment round changes exactly two named courts, not
 # the echo staging, other art, any shape, or any packed event bits.
 assert art_changes==({(x,y) for y in range(5,11) for x in range(21,28)}|{(x,y) for y in range(22,26) for x in range(19,23)})
 assert changes=={(24,31):(32,0),(24,32):(32,0),(22,31):(0,32),(22,32):(0,32)}
def test_echo_gate_precedes_fork_and_clear_arrival():
 s=mapfab.Source.get('map_182'); start=(26,31); gate={(22,31),(22,32)}
 seen={start}; q=deque([start])
 while q:
  x,y=q.popleft()
  for p in [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]:
   if p not in seen and p not in gate and 0<=p[0]<s.W and 0<=p[1]<s.H and s.cell(0,*p)[1]!=255:
    seen.add(p);q.append(p)
 assert all(x>22 for x,y in seen)
 assert (26,30) in seen # exit is still immediately accessible
 p='games/tbs/src/scene/umbral_rift.c'; c=(ROOT/p).read_text(); prior=old(p)
 for name in ['sUmbralMazeEntrances','sUmbralMazeTriggers','sUmbralThroneExits']:
  assert section(c,name)==section(prior,name)
 actors=section(c,'sUmbralMazeActorTemplates'); pos=[tuple(map(int,m)) for m in re.findall(r'PIXELS\((\d+)\), 0, PIXELS\((\d+)\)',actors)]
 assert pos==[(296,520),(272,520)]
 assert all(s.cell(0,x//16,z//16)[1]==0 for x,z in pos)
 assert all(424-x>=128 for x,z in pos)
 assert all(352-x>=56 for x,z in pos)
