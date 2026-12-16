#!/usr/bin/env python3
"""R477 lower ritual approach galleries. Preserve all old walk cells and state strips.
Uses native reviewed ground patches, Dunforge geometry and Quest Factory solver.
Run from exact R476 Sanctum map; never rerun on the result.
"""
import argparse,json,sys
from pathlib import Path
from PIL import Image,ImageDraw
import mapfab as m
import assetforge as af
import dungeon_architecture as da
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'quest'))
import solve
REF='fab_forbidden_sanctum'
WEST=[[9,35,9,4],[11,34,3,1]]
EAST=[[30,35,9,4],[34,34,3,1]]
# Distinct branches preserve old entrance spine, and merge into the southern rite rooms.

def build(out):
 s=m.Source.get(REF);W,H=s.W,s.H;assert (W,H,s.offs)==(48,42,[(0,0),(48,0),(0,42)])
 p=m.ROOT/m.MAPDIR/REF;lines=(p/'map.txt').read_text().splitlines();rows=[r.split() for r in lines[1:]]
 prior=[r[:] for r in rows];mt=[tuple(t) for t in s.d['mt']];assert len(mt)==186
 west=da.cells(WEST,W,H);east=da.cells(EAST,W,H);added=west|east
 old={ (x,y) for y in range(H) for x in range(W) if s.cell(0,x,y)[1]!=255 }
 assert not added&old and da.connected(west) and da.connected(east)
 reviews=[af.ground_patch_review(REF,r) for r in ([5,25,4,4],[5,29,4,4])]
 # Native floor, complete original same-map ground words; no palette remap.
 for group,ox,oy in ((west,5,25),(east,5,29)):
  for x,y in sorted(group):
   assert all(s.cell(li,x,y)==(0,0,0) for li in (1,2))
   c=s.cell(0,ox+x%4,oy+y%4);assert c[1:]==(0,0)
   rows[y][x]=m.hexcell(c)
 # Add a continuous solid perimeter where the original boundary was bare void.
 # Only old solid cells may be touched; leave all legacy architecture elsewhere.
 wall=set()
 for x,y in added:
  for dx,dy in da.DIRS:
   q=(x+dx,y+dy)
   if q in old|added or q in wall:continue
   a,b=q
   assert s.cell(0,a,b)[1]==255
   if s.cell(0,a,b)[0]&4095==s.cell(0,0,0)[0]&4095:
    donor=s.cell(0,4+(a+b)%4,34) if dy==1 else s.cell(0,3,26+(b%3))
    assert donor[1:]==(255,0);rows[b][a]=m.hexcell(donor);wall.add(q)
 # Complete ground-only, flat inlays: west converging paths, east broken ring.
 # Encode using existing row 8 and deduplicate 8x8 art; do not touch any old tile.
 sheet=Image.open(p/'tiles_a.png').copy();pal=Image.open(p/'palette.png').getpalette();colors=[tuple(pal[(8*16+j)*3:(8*16+j+1)*3]) for j in range(16)]
 n=1+max(v&1023 for r in mt for v in r);assert n==468
 seen={tuple(sheet.crop((i%32*8,i//32*8,i%32*8+8,i//32*8+8)).getdata()):i for i in range(n)}
 art=set()
 for cx,kind in ((12,'converge'),(35,'fracture')):
  # Three-cell engraving, flush with floor and visually separate from examine plaques.
  q=Image.new('P',(48,16));d=ImageDraw.Draw(q);d.rectangle((0,0,47,15),fill=5);d.rectangle((1,1,46,14),outline=7);d.line((3,3,44,3),fill=8);d.line((3,13,44,13),fill=3)
  if kind=='converge':
   d.line((4,5,16,5,24,8,32,5,43,5),fill=13,width=2);d.line((4,11,16,11,24,8,32,11,43,11),fill=14,width=2);d.rectangle((22,6,26,10),outline=15)
  else:
   d.arc((11,3,25,13),25,300,fill=13,width=2);d.arc((23,3,37,13),205,120,fill=14,width=2);d.line((22,3,26,7,22,10,26,13),fill=3,width=2)
  for j in range(3):
   words=[]
   for k in range(4):
    x=j*16+k%2*8;y=k//2*8;t=q.crop((x,y,x+8,y+8));key=tuple(t.getdata())
    if key not in seen:
     assert n<512;seen[key]=n;sheet.paste(t,(n%32*8,n//32*8));n+=1
    words.append((8<<12)|seen[key])
   if tuple(words) not in mt:mt.append(tuple(words))
   x,y=cx-1+j,37;assert (x,y) in added;rows[y][x]=m.hexcell((0x8000|mt.index(tuple(words)),0,0));art.add((x,y))
 floor=old|added;gate={(23,12),(24,12)};actors={(10,28),(38,28),(10,17)}
 def graph(mask):return {p:sorted(da.neighbors(p)&mask) for p in mask}
 closed=floor-gate-actors;reachable=da.distances(graph(closed),(23,39));assert added<=reachable.keys() and (23,5) not in reachable
 before=da.distances(graph(old-gate-actors),(23,39));assert before.keys()<=reachable.keys()
 # Every new approach can be crossed without the original central passage.
 cut={(23,29),(24,29),(23,30),(24,30)};reach=da.distances(graph(closed-cut),(23,39));assert {(10,29),(38,29)}<=reach.keys()
 plan=dict(start=['sanctum',23,39],goal=['sanctum',23,5],goal_requires=['frost','growth','move','reveal'],blocked={'sanctum':[[23,12,2,1]]},puzzles=[dict(key='frost',floor='sanctum',at=[10,28]),dict(key='growth',floor='sanctum',at=[38,28],requires=['frost']),dict(key='move',floor='sanctum',at=[10,17],requires=['growth']),dict(key='reveal',floor='sanctum',cast_from=[[38,18]],requires=['move'],opens={'sanctum':[[23,12,2,1]]})]);base={'sanctum':floor-actors}
 for nstage in range(4):assert ('sanctum',23,5) not in solve.reach(solve.walkable_now(base,plan,['frost','growth','move','reveal'][:nstage]),plan)
 result=solve.solve(plan,base);assert result['solvable'] and result['order']==['frost','growth','move','reveal']
 changed={(x,y) for y in range(len(rows)) for x in range(len(rows[y])) if rows[y][x]!=prior[y][x]};assert changed==added|wall
 assert all(rows[y][x]==prior[y][x] for x,y in old)
 out.mkdir(parents=True,exist_ok=True);(out/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n');(out/'metatiles.tsv').write_text(m.table_text((p/'metatiles.tsv').read_text().splitlines()[0],mt,True));sheet.save(out/'tiles_a.png')
 report=dict(new_floor=len(added),wall_cells=len(wall),inlays=sorted(art),new_tiles=n-468,metatiles=len(mt),donor_reviews=reviews,closed_reach=len(reachable),prior_closed_reach=len(before),rite_solver=result,old_cells_preserved=True)
 (out/'receipt.json').write_text(json.dumps(report,indent=2)+'\n');return report
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--out',type=Path,required=True);print(json.dumps(build(a.parse_args().out),indent=2))
