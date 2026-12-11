from round_anchor import anchored
from pathlib import Path
import subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
REL='games/tbs/src/map/map_editor_parishhall/map.txt'
def test_exact_bench_modules_and_collision():
 s=mapfab.Source.get('map_editor_parishhall');old=mapfab.viewer.grid(subprocess.check_output(['git','show','021ad1daaf:'+REL],cwd=ROOT,text=True))[1];new=s.d['cells'];expected=list(old)
 def pos(l,x,y):
  a,b=s.offs[l];return (y+b)*128+x+a
 def stamp(x,y,sx,sy):
  for l in range(3):
   for dy in range(2):
    for dx in range(2):expected[pos(l,x+dx,y+dy)]=old[pos(l,sx+dx,sy+dy)]
 stamp(16,11,2,11)
 for x,y in [(16,10),(4,13),(16,13)]:stamp(x,y,4,7)
 for y in range(15,18):
  for x in (15,16):
   i=pos(0,x,y);expected[i]=(old[pos(0,10+x-15,7+(y-15)%2)][0],*old[i][1:])
 assert list(new)==expected
 assert sum(a!=b for a,b in zip(old,new))==36
 for x in range(2,20):assert s.cell(0,x,14)[1]==0
 for y in (7,10,13):
  for x in (4,5,16,17):assert s.cell(0,x,y)[1]==255
 for x in (15,16):assert s.cell(0,x,18)[1]==1

@anchored('9b9e2702de')  # round guard: checked at its own round
def test_scene_and_exterior_untouched():
 rel='games/tbs/src/map/map_editor_parishexterior/map.txt'
 assert subprocess.check_output(['git','show','2cea7b9562:'+rel],cwd=ROOT)==subprocess.check_output(['git','show','021ad1daaf:'+rel],cwd=ROOT)
 for rel in ['games/tbs/src/scene/gaol.c','games/tbs/src/map/map_editor_parishhall/metatiles.tsv','games/tbs/src/map/map_editor_parishhall/map.s']:
  assert (ROOT/rel).read_bytes()==subprocess.check_output(['git','show','021ad1daaf:'+rel],cwd=ROOT)
