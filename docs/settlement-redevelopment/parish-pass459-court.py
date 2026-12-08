"""Repair the remaining clipped corner modules and link orchard to court.
Apply only to the pinned pre-Pass459 Parish grid; preserve encoded layer offsets,
shape/behavior, triggers, terrace elevations, orchard, doors and all other art.
"""
from pathlib import Path
import subprocess,sys,json
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab
p=Path('games/tbs/src/map/map_editor_parishexterior/map.txt')
assert p.read_bytes()==subprocess.check_output(['git','show','a7685d7459:'+str(p)])
s=mapfab.Source.get('map_editor_parishexterior');lines=p.read_text().splitlines();rows=[r.split() for r in lines[1:]]
changes=[]
def art(li,x,y,word):
    old=s.cell(li,x,y);new=(word,*old[1:]);ox,oy=s.offs[li]
    if old!=new:
        assert rows[y+oy][x+ox]==mapfab.hexcell(old)
        rows[y+oy][x+ox]=mapfab.hexcell(new);changes.append([li,x,y,old[0],word])
for (x,y),(sx,sy) in [((0,0),(3,15)),((33,0),(33,18)),((0,28),(33,18)),((33,29),(3,15))]:
    for dy in range(3):
        for dx in range(3):
            assert s.cell(0,x+dx,y+dy)[1]==255
            for li in range(3): art(li,x+dx,y+dy,s.cell(li,sx+dx,sy+dy)[0])
# Remnants of previous cut treetops between complete modules; borrow local clean grass.
for x in (3,7,8,12,23,27,28,32):
    for y in range(3):
        for li in range(3): art(li,x,y,s.cell(li,20,19)[0])
for x in range(3):
    for li in range(3): art(li,x,31,s.cell(li,20,19)[0])
# Broaden the footpath into a small orchard-side apron, not into the fenced garden.
for y in range(17,20):
    for x in range(19,22):
        assert s.cell(0,x,y)[1:]==(0,0) and s.cell(1,x,y)[0]==20 and s.cell(2,x,y)[0]==160
        art(0,x,y,0x833a if x==21 else 0x8359 if y==19 else 0x419e)
p.write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
new=mapfab.viewer.grid(p.read_text())[1]
assert len(new)==len(s.d['cells'])==16384 and all(a[1:]==b[1:] for a,b in zip(s.d['cells'],new))
assert sum(a!=b for a,b in zip(s.d['cells'],new))==len(changes)
print(json.dumps({'art_cells':len(changes),'changes':changes,'collision_shape_fields_preserved':len(new)},indent=2))
