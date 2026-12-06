"""Pinned native-cell redevelopment, preserving all prior collision and doors."""
from pathlib import Path
import sys, subprocess, json
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab
p=Path('games/tbs/src/map/map_editor_parishexterior/map.txt')
assert p.read_bytes()==subprocess.check_output(['git','show','9a6b39b293:'+str(p)])
s=mapfab.Source.get('map_editor_parishexterior')
# A paved court among the four existing memorial lanterns, and a southern
# assembly apron linking the mender's residence and main path. Keep art overlays.
rects=[(6,14,8,5),(9,23,7,3),(13,19,3,4)]
proposed={(x,y) for a,b,w,h in rects for x in range(a,a+w) for y in range(b,b+h)}
road={0x419e,0x4337,0x833a,0x831b,0x8359}
# Only replace native grass/flower ground; preserve stones and special tiles.
editable={q for q in proposed if s.cell(0,*q)[0] in (0x8183,0x1ab,0x1ad,0x1ae,0x5,0x81d5) and s.cell(0,*q)[1] in (0,255)}
# Blocked grass under existing lantern bases stays blocked. All scenery layers stay intact.
# Where an existing road joins the new court, repaint the interior seam.
existing={(x,y) for x in range(s.W) for y in range(s.H) if s.cell(0,x,y)[0] in road and s.cell(0,x,y)[1]==0}
union=existing|editable
seams={q for q in existing if any((q[0]+dx,q[1]+dy) in editable for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)))}
# Keep old decorative overlay and exact behaviour/shape. No new blocked cells.
lines=p.read_text().splitlines(); rows=[l.split() for l in lines[1:]]
changes=[]
for x,y in sorted(editable|seams):
 old=s.cell(0,x,y)
 if (x-1,y) not in union: tile=0x4337
 elif (x+1,y) not in union: tile=0x833a
 elif (x,y-1) not in union: tile=0x831b
 elif (x,y+1) not in union: tile=0x8359
 else: tile=0x419e
 new=(tile,old[1],old[2])
 if new!=old:
  rows[y][x]=mapfab.hexcell(new);changes.append([x,y])
p.write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
print(json.dumps({'base':'9a6b39b293','rects':rects,'changed_ground_cells':len(changes),'changes':changes,'new_blocked_cells':0,'source':'same map native art via Map Factory'},indent=2))
