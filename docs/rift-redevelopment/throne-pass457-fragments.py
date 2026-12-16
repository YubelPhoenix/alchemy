"""Insert a coherent Altin cavern fragment and broken masonry in the new galleries.
The donor shares the native Set08 tile sheets and layer bases; no palette,
animation or runtime table is replaced. Copy pictures only, keep local collision.
Run after throne-pass457-wings.py on the continuity baseline.
"""
from pathlib import Path
from types import SimpleNamespace
import sys,json
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab
s=mapfab.Source.get('map_180'); alt=mapfab.Source.get('map_086'); maze=mapfab.Source.get('map_182')
assert s.d['header'][7:10]==alt.d['header'][7:10]==maze.d['header'][7:10]
p=Path('games/tbs/src/map/map_180');t=mapfab.Tables(s,full=True)
layers=[[s.cell(li,x,y) for y in range(s.H) for x in range(s.W)] for li in range(3)]
changed=set()
def art(src,x,y,sx,sy,block=None):
 i=y*s.W+x; a=layers[0][i];assert a[1] in (0,255)
 for li in range(3):
  old=layers[li][i];d=t.adopt(src,src.cell(li,sx,sy),li)
  layers[li][i]=((old[0]&0xf000)|(d[0]&4095), (255 if block else 0) if li==0 and block is not None else old[1],old[2])
 changed.add((x,y))
# A compact fragment of Altin rock and paved cavern floor, with its perimeter
# backed by the existing wall; no donor door or climb behavior is imported.
for y in range(15,18):
 for x in range(10,14):art(alt,x,y,x-7,y+10,block=True if y<17 else None)
for y in range(18,22):
 for x in range(10,14):
  sx=x-7;sy=y+9 if y<21 else 29
  # Rocks must be solid, but the outer room retains a clear eastern walkway.
  sh=alt.cell(0,sx,sy)[2]
  art(alt,x,y,sx,sy,block=bool(sh))
# Eastern gallery: broken wall and native purple sconce, followed by a
# contrasting aisle in the throne's own engraved paving. Never fake an exit.
for y in range(23,26):
 for x in range(27,32):art(maze,x,y,x-10,y-4,block=True)
for y in range(26,31):
 for x in range(28,31):art(s,x,y,19+(x-28),18)
header=(p/'map.txt').read_text().splitlines()[0];fill=mapfab.viewer.hexcell(header.split('fill:')[1],True)
(p/'map.txt').write_text(header+'\n'+mapfab.grid_text(SimpleNamespace(W=s.W,H=s.H,layers=layers),fill).split('\n',1)[1])
(p/'metatiles.tsv').write_text(mapfab.table_text((p/'metatiles.tsv').read_text().splitlines()[0],t.mt,True))
# Only metatile art was adopted; donor shapes are not used in the map.
print(json.dumps({'art_cells':len(changed),'native_tilesheets':'Set08','original_palette_and_animation_preserved':True,'metatile_count':len(t.mt)},indent=2))
