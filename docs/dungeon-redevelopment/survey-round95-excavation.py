from pathlib import Path
import sys,json,subprocess
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab
p=Path('games/tbs/src/map/map_editor_kalaysurveyexcavationoriginal/map.txt')
assert p.read_bytes()==subprocess.check_output(['git','show','59b336fa39:'+str(p)])
s=mapfab.Source.get('map_editor_kalaysurveyexcavationoriginal'); old=list(s.d['cells']); cells=list(old)
def pos(l,x,y):
 ox,oy=s.offs[l];return (y+oy)*128+x+ox
def copy_art(l,x,y,sx,sy):
 i=pos(l,x,y);j=pos(l,sx,sy);a=cells[i];b=old[j];cells[i]=(b[0],a[1],a[2])
# Complete a continuous, capped haulage track from the existing cart to the stone stop.
# Retain the former western cap and all event/actor positions. The track is traversable.
for x in range(15,24):
 for l in (0,1):copy_art(l,x,24,14,24)
for l in (0,1):copy_art(l,24,24,15,24)
# Dress the bland staging floor with native worn stone patches flanking the track,
# preserving the central walking lane and avoiding all triggers and actor footprints.
for x,y,sx,sy in [(18,23,19,20),(19,23,18,20),(22,23,23,25),(23,23,24,25),(20,25,16,27),(21,25,17,27),(22,25,18,27),(20,26,23,25),(21,26,24,25)]:
 assert s.cell(0,x,y)[1]==0
 for l in (0,1):copy_art(l,x,y,sx,sy)
lines=p.read_text().splitlines();rows=[r.split() for r in lines[1:]];changes=[]
for i,(a,b) in enumerate(zip(old,cells)):
 if a!=b:
  yy,xx=divmod(i,128);assert rows[yy][xx]==mapfab.hexcell(a);rows[yy][xx]=mapfab.hexcell(b);changes.append([xx,yy,list(a),list(b)])
p.write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
assert mapfab.viewer.grid(p.read_text())[1]==cells
assert all(a[1:]==b[1:] for a,b in zip(old,cells))
print(json.dumps({'changes':changes,'changed_cells':len(changes),'unchanged_behavior_and_shape':len(cells)},indent=2))
