"""Local visual repair: complete native trees on existing blocked perimeter.
All behavior/shape fields, other art, buildings, exits and tables remain intact.
Uses Claude's Map Factory reader and source cell encoding.
"""
from pathlib import Path
import hashlib, json, sys
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab
p=Path('games/tbs/src/map/map_editor_parishexterior/map.txt')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='8ed84c0fd41af1c864bf1385588f665e734a61a3a6ff65f5540bf243192fbf97'
s=mapfab.Source.get('map_editor_parishexterior')
lines=p.read_text().splitlines(); grid=[r.split() for r in lines[1:]]
# Two existing complete native tree styles (grass+canopy+trunk), not raw fragments.
placements=[((4,0),(3,15)),((9,0),(33,18)),((24,0),(33,18)),((29,0),(3,15)),((33,26),(33,18))]
changes=[]
for (x,y),(sx,sy) in placements:
 for dy in range(3):
  for dx in range(3):
   assert s.cell(0,x+dx,y+dy)[1]==255
   for layer,(ox,oy) in enumerate(s.offs):
    old=s.cell(layer,x+dx,y+dy); donor=s.cell(layer,sx+dx,sy+dy)
    new=(donor[0],old[1],old[2])
    if new!=old:
     grid[y+dy+oy][x+dx+ox]=mapfab.hexcell(new)
     changes.append([layer,x+dx,y+dy,old[0],new[0]])
p.write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in grid)+'\n')
new=mapfab.viewer.grid(p.read_text())[1]
assert all(a[1:]==b[1:] for a,b in zip(s.d['cells'],new))
assert sum(a!=b for a,b in zip(s.d['cells'],new))==len(changes)
print(json.dumps({'placements':placements,'art_words_changed':len(changes),'changes':changes,'collision_shape_words_preserved':len(new),'base_sha256':'8ed84c0fd41af1c864bf1385588f665e734a61a3a6ff65f5540bf243192fbf97','result_sha256':hashlib.sha256(p.read_bytes()).hexdigest()},indent=2))
