#!/usr/bin/env python3
"""Author a relay-gated two-height maintenance wing from the original native ascent.

The original two entrances and first ladder remain byte-exact. No foreign palette,
new scene ID or shared renderer. Statepack packs the east service doorway; the
Quest solver uses separate lower/upper components and explicit ladder links.
"""
import argparse, copy, json, shutil, tempfile
from pathlib import Path
from types import SimpleNamespace
import mapfab as m
import observatory_ascent as legacy
import statepack
import assetforge as af
import dunforge as df
import observatory_maintenance_furnish as furnishings
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'quest'))
import solve
W,H=32,20
GATE={(16,14),(16,15)}
LADDER_TOP=(24,10); LADDER_BOTTOM=(24,11); CHEST=(26,8)
FLAG='FLAG_OBSERVATORY_MAINTENANCE_CACHE'
CONDUIT_COLUMNS=range(22,27)
CONDUIT_ROWS=range(14,17)
PULSE_FRAMES=6

HEADS=[(5, 8), (6, 8), (7, 8), (8, 8), (12, 8), (13, 8), (14, 8), (15, 8), (19, 8), (20, 8), (21, 8), (22, 8), (26, 8), (27, 8), (28, 8), (29, 8)]
def heads_clear(text):
 """Standing against the north walls, a person takes priority 1, or the wall's own art covers their head (tools/qa/collision/hidden.py)."""
 lines=text.split('\n')
 for x,y in HEADS:
  row=lines[y+1].split();w,*rest=row[x].split(':');row[x]=':'.join(['%x'%(int(w,16)&0x3fff|0x4000),*rest]);lines[y+1]=' '.join(row)
 return '\n'.join(lines)

def build(out):
 out=Path(out);out.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory() as d:
  old=Path(d);legacy.build(old)
  base=m.parse_grid((old/'map.txt').read_text(),20,20)
  for n in ('metatiles.tsv','shapes.tsv','palette.png','tiles_a.png','tiles_b.png','tiles_c.png','tiles_d.png'):
   shutil.copyfile(old/n,out/n)
  layers=[[(0,255 if li==0 else 0,0)]*(W*H) for li in range(3)]
  def get(li,x,y):return base[li][y*20+x]
  def put(li,x,y,v):layers[li][y*W+x]=v
  def tile(x,y,sx,sy,behavior=None,shape=None):
   for li in range(3):
    p,b,z=get(li,sx,sy)
    if li==0:b=b if behavior is None else behavior;z=z if shape is None else shape
    put(li,x,y,(p,b,z))
  for y in range(H):
   for x in range(20):tile(x,y,x,y)
  # Authored rooms, vertical link and lower service throat. Two complete native
  # Ankohl wall modules and the original projected ladder are reused as a unit.
  f=df.Floor.__new__(df.Floor);f.rooms=[(5,11,11,6),(19,11,11,6),(19,6,11,4)];f.edges=[(0,1),(1,2)]
  for y in range(2,17):
   for x in range(4,17):tile(x+14,y,x,y)
  # Remove the duplicated exit and its aperture: native masonry backing,
  # with both original four-cell recess modules intact. The outer wall is closed.
  for y in range(2,6):
   for x in range(23,26):
    # only replace the visual words; keep the original physical plane
    for li in range(3):
     p=get(li,6+(x%2),y)[0] if li==0 else 0; _,b,z=layers[li][y*W+x];put(li,x,y,(p,b,z))
  tile(24,6,10,7,0,1)
  # Cap the lower maintenance chamber using native solid masonry; no second exit.
  for x in range(19,30):tile(x,17,5+(x%4),17,255,0)
  for y in (14,15):
   for x in (17,18):tile(x,y,11+(x+y)%3,y,0,0)
  # Complete the short service passage's side boundaries, with wall art at both ends.
  for y in (13,16):
   for x in (17,18):tile(x,y,16,y,255,0)
  p,_,z=layers[0][CHEST[1]*W+CHEST[0]];put(0,*CHEST,(p,102,z))
  powered,projection,furnishing_report=furnishings.furnish(out,layers,W,H)
  # Original wall serves as a closed, solid shutter; the existing relay opens it.
  closed=copy.deepcopy(layers)
  for x,y in GATE:tile(x,y,12,y,0,0)
  opened=powered
  for x,y in GATE:
   for li in range(3):opened[li][y*W+x]=layers[li][y*W+x]
  # A local optical demonstration: dim only the flush conduit, then restore
  # the powered art column by column. Every phase preserves the physical grid,
  # raised instruments, gate and upper chart. The last phase is the entry state.
  dim=copy.deepcopy(opened)
  for y in CONDUIT_ROWS:
   for x in CONDUIT_COLUMNS:
    i=y*W+x
    assert closed[2][i][1:]==opened[2][i][1:]
    dim[2][i]=closed[2][i]
  phases=[dim]
  for x in CONDUIT_COLUMNS:
   phase=copy.deepcopy(phases[-1])
   for y in CONDUIT_ROWS:phase[2][y*W+x]=opened[2][y*W+x]
   phases.append(phase)
  assert phases[-1]==opened
  # The return pulse reuses the forward columns in reverse order.
  # Pack only two additional chart states, never the ladder or chest.
  projection[:2]=copy.deepcopy(opened[:2])
  states=[closed,opened]+phases+[projection,opened]
  spare,strips=statepack.pack(states,W,H)
  assert not statepack.verify(states,spare,strips,W,H)
  assert all(p[:2]==opened[:2] for p in phases)
  assert all(p[2][i]==opened[2][i] for p in phases for i in range(W*H)
             if (i%W not in CONDUIT_COLUMNS or i//W not in CONDUIT_ROWS))
  # Preserve every existing traversable cell, shape, exit and art word.
  for li in range(3):
   for y in range(H):
    for x in range(16):assert closed[li][y*W+x]==get(li,x,y)
  # Model each actual height as a distinct floor, not a flat flood fill over the lip.
  hall=m.Source.get('fab_observatory_desert_hall')
  hall_walk={(x,y) for y in range(hall.H) for x in range(hall.W) if hall.cell(0,x,y)[1]!=255}
  low={(x,y) for y in range(H) for x in range(W) if closed[0][y*W+x][1]!=255 and closed[0][y*W+x][2]==0 and (x,y) not in furnishings.BENCH}
  high={(x,y) for y in range(H) for x in range(W) if closed[0][y*W+x][1]!=255 and closed[0][y*W+x][2]==1 and (x,y) not in furnishings.BENCH}
  base={'hall':hall_walk,'low':low,'high':high}
  plan=dict(start=['hall',17,29],goal=['high',26,9],goal_requires=['relay'],links=[['hall',17,3,'low',10,19],['low',10,11,'high',10,10],['low',24,11,'high',24,10]],puzzles=[dict(key='move',floor='hall',at=[6,14]),dict(key='force',floor='hall',at=[40,12]),dict(key='reveal',floor='hall',at=[40,26]),dict(key='alignment',floor='hall',at=None,requires=['move','force','reveal'],opens={'hall':[[16,3,4,1]]}),dict(key='relay',floor='hall',at=[29,19],requires=['alignment'],opens={'low':[[16,14,1,2]],'hall':[[29,21,2,1]]})])
  for solved in ([],['move','force','reveal','alignment']):
   reached=solve.reach(solve.walkable_now(base,plan,solved),plan)
   assert tuple(plan['goal']) not in reached
   if solved:assert ('high',10,6) in reached
  result=solve.solve(plan,base);assert result['solvable'] and result['order'][-1]=='relay'
  assert af._connected(low|GATE) and af._connected({p for p in high if p[0]<16}) and af._connected({p for p in high if p[0]>16})
  (out/'map.txt').write_text(heads_clear(statepack.grid_text(closed,spare,W,H,(0,255,0))))
  asm=(old/'map.s').read_text().replace('map_header 0, 0, 40, 40','map_header 0, 0, 64, 40').replace('map_layer 40, 0','map_layer 64, 0').replace('\ttreasure_spots_end','\ttreasure_spot 26, 8, 102\n\ttreasure_spots_end')
  (out/'map.s').write_text(asm)
  header='/* Generated by observatory_maintenance.py using Statepack. */\nstatic void Observatory_OpenMaintenance(void) {\n'+''.join(f'  MapGrid_CopyCells({x},{y},{w},1,{dx},{dy});\n' for x,y,w,dx,dy in strips[0])+'}\n'
  header+='\n/* Replay only the conduit light; the relay and reward never change. */\n'
  header+=f'#define OBS_MAINTENANCE_PULSE_FRAMES {PULSE_FRAMES}\n'
  header+='static void Observatory_PulseMaintenance(void) {\n'
  for phase in strips[1:-2]:
   assert phase, 'Every optical phase must change at least one cell'
   header+=''.join(f'  MapGrid_CopyCells({x},{y},{w},1,{dx},{dy});\n' for x,y,w,dx,dy in phase)
   header+='  Event_WaitFrames(OBS_MAINTENANCE_PULSE_FRAMES);\n'
  header+='}\n'
  (out/'observatory_maintenance.inc').write_text(header)
  optics='/* Generated by observatory_maintenance.py. */\n'
  for name,sequence,delay in [('ReturnLight',[strips[1]]+strips[2:-2][::-1],6),
                              ('ExposeChart',strips[-2:-1],48),
                              ('ResetChart',strips[-1:],0)]:
   optics+=f'static void Observatory_{name}(void) {{\n'
   for phase in sequence:
    assert phase
    optics+=''.join(f'  MapGrid_CopyCells({x},{y},{w},1,{dx},{dy});\n' for x,y,w,dx,dy in phase)
    if delay:optics+=f'  Event_WaitFrames({delay});\n'
   optics+='}\n'
  (out/'observatory_return_light.inc').write_text(optics)
  # The clue is on the terrace. Neither wheel is a prerequisite for the cache.
  for dest in (('high',24,6),('low',27,14),('low',28,14)):
   assert dest in solve.reach(solve.walkable_now(base,plan,result['order']),plan)
   assert dest not in reached
  report=dict(dimensions=[W,H],rooms=f.rooms,edges=f.edges,original_floor=sum(1 for c in base['low']|base['high'] if c[0]<16),additional_floor=len([p for p in low|high if p[0]>16]),gate=sorted(GATE),ladder=[LADDER_TOP,LADDER_BOTTOM],cache=CHEST,statepack=strips,solver=result,locked_main_route_preserved=True,furnishings=furnishing_report)
  (out/'receipt.json').write_text(json.dumps(report,indent=2)+'\n');return report
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',required=True,type=Path);print(json.dumps(build(p.parse_args().out),indent=2))
