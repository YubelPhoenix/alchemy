"""Regional courtyard and abandoned eastern lane art, preserving every behavior/shape.
Run on the 7877e50999 parent, using local native ground and weed tiles only.
"""
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab as m
results={}
def revise(name, edits):
 s=m.Source.get(name);p=Path('games/tbs/src/map')/name/'map.txt'; old=p.read_text();lines=old.splitlines();grid=[r.split() for r in lines[1:]];changes=[]
 for li,x,y,art in edits:
  a=s.cell(li,x,y); assert s.cell(0,x,y)[1]==0 and s.cell(0,x,y)[2]==0, (name,x,y,a)
  assert (s.cell(1,x,y)[0],s.cell(2,x,y)[0])==(26,26),(name,x,y)
  assert a[0]!=art
  ox,oy=s.offs[li];grid[y+oy][x+ox]=m.hexcell((art,*a[1:]));changes.append([li,x,y,a[0],art])
 p.write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in grid)+'\n'); new=m.viewer.grid(p.read_text())[1]
 assert all(a[1:]==b[1:] for a,b in zip(s.d['cells'],new));assert sum(a!=b for a,b in zip(s.d['cells'],new))==len(changes)
 results[name]={'changed':changes,'collision_shape_words_preserved':len(new),'before':hashlib.sha256(old.encode()).hexdigest(),'after':hashlib.sha256(p.read_bytes()).hexdigest()}
 # Source cache must refresh after write.
 m.Source._cache.pop(name,None)
# Stone approach across the north edge of the ration yard; connect the well-side path,
# and worn earth connecting the western lanes to the already paved street.
b=[]
for x,y in [(18,8),(19,8),(20,8),(21,8),(22,8),(23,8),(24,8),(20,13),(21,13),(22,13),(20,14),(21,14),(22,14)]:b.append((0,x,y,0x838a))
for x,y in [(8,9),(9,9),(10,9),(10,10),(10,11),(8,21),(9,21),(17,17),(18,17)]:b.append((0,x,y,0x80e7))
revise('map_editor_blackmere',b)
# The eastern residence's broad rectangular road has become disused. Retain the
# central worn route and a clear doorstep, reclaim its shoulders with old grass
# and native weeds; no new solid obstacle or clue.
a=[]
for x,y in [(29,8),(30,8),(35,8),(30,9),(30,10),(30,11),(30,12),(30,14),(30,15),(30,16),(30,17),(30,18),(30,19),(32,12),(32,13),(32,14),(32,15),(32,16),(32,18),(32,19),(35,12),(36,12),(35,13),(35,14),(36,14),(36,15)]:a.append((0,x,y,0x8003))
for x,y in [(30,9),(30,12),(30,16),(30,19),(32,13),(32,16),(35,12),(36,14)]:a.append((1,x,y,934))
revise('map_editor_mournhollow',a)
print(json.dumps(results,indent=2))
