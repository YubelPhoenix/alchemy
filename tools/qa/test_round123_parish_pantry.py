"""Local pantry supply bay preserves the prior map's floor and all non-map runtime content."""
from pathlib import Path
from collections import deque
import json, subprocess, sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
REL='games/tbs/src/map/map_editor_parishpantry/map.txt'
BASE='743fc1c643'
def old(rel):return subprocess.check_output(['git','show',BASE+':'+rel],cwd=ROOT)
def test_exact_grid_and_shapes():
 s=mapfab.Source.get('map_editor_parishpantry'); before=mapfab.viewer.grid(old(REL).decode())[1]; expected=list(before)
 manifest=json.loads((ROOT/'docs/settlement-redevelopment/parish-round123-pantry.json').read_text())
 for x,y,a,b in manifest['changes']:
  i=y*128+x;assert expected[i]==tuple(a);expected[i]=tuple(b)
 assert list(s.d['cells'])==expected
 assert sum(a!=b for a,b in zip(before,expected))==24
 assert all(a[2]==b[2] for a,b in zip(before,expected))
 assert [(i%128,i//128) for i,(a,b) in enumerate(zip(before,expected)) if a[1]!=b[1]]==[(5,9),(6,9),(7,9)]
 assert all(a[1]!=0 or b[1]==0 for a,b in zip(before,expected))
def test_stock_bank_and_aisle():
 s=mapfab.Source.get('map_editor_parishpantry'); before=mapfab.viewer.grid(old(REL).decode())[1]
 for y in (8,9):
  for x in range(5,8):
   assert s.cell(1,x,y)[0]==0
   ox,oy=s.offs[1]; assert s.cell(1,x+3,y)[0]==before[(y+oy)*128+x+ox][0]
   assert s.cell(0,x,y)[1]==0
  for x in (8,9,10):
   assert s.cell(0,x,9)[1]==255
 def reachable(cells):
  start=(7,11);seen={start};q=deque([start])
  while q:
   x,y=q.popleft()
   for dx,dy in ((0,1),(0,-1),(1,0),(-1,0)):
    a,b=x+dx,y+dy
    if 0<=a<s.W and 0<=b<s.H and (a,b) not in seen and cells[b*128+a][1]==0:
     seen.add((a,b));q.append((a,b))
  return seen
 a,b=reachable(before),reachable(s.d['cells']);assert a<=b;assert b-a=={(5,9),(6,9),(7,9)}
 assert {(7,10),(7,9),(7,8),(8,8),(8,7)}<=b
 assert s.cell(0,7,12)[1]==1 and s.cell(0,8,12)[1]==1

def test_scene_and_assets_unchanged():
 for rel in ['games/tbs/src/scene/gaol.c','games/tbs/text/en.po',*[REL.rsplit('/',1)[0]+'/'+n for n in ('map.s','shapes.tsv','metatiles.tsv','blend.tsv','tileset_anims.tsv')]]:
  path=ROOT/rel
  if path.exists():assert path.read_bytes()==old(rel)
