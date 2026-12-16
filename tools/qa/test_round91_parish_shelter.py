"""Preserve complete furniture, routes, and only intended map changes."""
from round_anchor import anchored
from pathlib import Path
from collections import deque
import json, subprocess, sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
REL='games/tbs/src/map/map_editor_parishshelter/map.txt'
BASE='9b9e2702de'
def old(rel):return subprocess.check_output(['git','show',BASE+':'+rel],cwd=ROOT)
def test_exact_grid_and_unchanged_shapes():
 s=mapfab.Source.get('map_editor_parishshelter');before=mapfab.viewer.grid(old(REL).decode())[1];expected=list(before)
 manifest=json.loads((ROOT/'docs/settlement-redevelopment/parish-round91-shelter.json').read_text())
 for x,y,a,b in manifest['changes']:
  i=y*128+x;assert expected[i]==tuple(a);expected[i]=tuple(b)
 assert list(s.d['cells'])==expected
 assert sum(a!=b for a,b in zip(before,expected))==67
 assert all(a[2]==b[2] for a,b in zip(before,expected))
 assert [(i%128,i//128) for i,(a,b) in enumerate(zip(before,expected)) if a[1]==0 and b[1]==255]==[tuple(x) for x in manifest['new_blocked_cells']]
def test_duplicate_bed_complete_and_accessible():
 s=mapfab.Source.get('map_editor_parishshelter')
 for y in range(4,7):
  for x in range(4,7):
   assert s.cell(2,x,y)[0]==s.cell(2,x+7,y)[0]
   assert s.cell(0,x,y)[1]==s.cell(0,x+7,y)[1]==255
 start=(9,12);seen={start};q=deque([start])
 while q:
  x,y=q.popleft()
  for dx,dy in [(0,1),(0,-1),(1,0),(-1,0)]:
   a,b=x+dx,y+dy
   if (a,b) not in seen and 0<=a<s.W and 0<=b<s.H and s.cell(0,a,b)[1]==0:
    seen.add((a,b));q.append((a,b))
 assert {(5,7),(12,7),(7,7),(7,6),(8,4),(9,11)}<=seen
 assert s.cell(0,8,13)[1]==1 and s.cell(0,9,13)[1]==1

@anchored('6ad529028e')  # round guard: checked at its own round
def test_unchanged_scene_and_assets():
 for rel in ['games/tbs/src/scene/gaol.c','games/tbs/text/en.po',*[REL.rsplit('/',1)[0]+'/'+n for n in ('map.s','shapes.tsv','metatiles.tsv','palette.png','blend.tsv','tileset_anims.tsv')],*[f'games/tbs/src/graphics/sprite/{n}.tsv' for n in ('sprites','spriteja','spriteit')]]:
  assert (ROOT/rel).read_bytes()==old(rel)
