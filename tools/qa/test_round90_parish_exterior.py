from round_anchor import anchored
from pathlib import Path
from collections import deque
import json,subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
REL='games/tbs/src/map/map_editor_parishexterior/map.txt'
BASE='61afc39455'
MAN=json.loads((ROOT/'docs/settlement-redevelopment/parish-round90-exterior.json').read_text())
def baseline():return mapfab.viewer.grid(subprocess.check_output(['git','show',BASE+':'+REL],cwd=ROOT,text=True))[1]
@anchored('9b9e2702de')
def test_exact_grid_and_shapes():
 s=mapfab.Source.get('map_editor_parishexterior');old=baseline();expected=list(old)
 for x,y,a,b in MAN['changes']:
  i=y*128+x;assert expected[i]==tuple(a);expected[i]=tuple(b)
 assert list(s.d['cells'])==expected
 assert len(MAN['changes'])==72 and all(a[2]==b[2] for a,b in zip(old,expected))
 assert [(i%128,i//128) for i,(a,b) in enumerate(zip(old,expected)) if a[1]!=b[1]]==[(15,29),(20,29)]
 for y in range(27,31):
  for x in range(16,20):assert s.cell(0,x,y)[1]==(1 if y==30 and x in (17,18) else 0)
@anchored('9b9e2702de')
def test_complete_native_objects():
 s=mapfab.Source.get('map_editor_parishexterior')
 for x,y,sx,sy in [(3,28,6,28),(26,28,0,28)]:
  for dy in range(4):
   for dx in range(3):
    assert s.cell(0,x+dx,y+dy)[1:]==(255,0)
    for l in range(3):assert s.cell(l,x+dx,y+dy)[0]==s.cell(l,sx+dx,sy+dy)[0]
 for x in (15,20):
  assert s.cell(0,x,28)[1]==0 and s.cell(0,x,29)[1]==255
  for l in (1,2):
   for dy in range(2):assert s.cell(l,x,28+dy)[0]==s.cell(l,21,15+dy)[0]
@anchored('9b9e2702de')  # round guard: checked at its own round
def test_reachability_and_protected_assets():
 s=mapfab.Source.get('map_editor_parishexterior');old=baseline()
 def connected(cells):
  start=(17,29);q=deque([start]);seen={start}
  while q:
   x,y=q.popleft()
   for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
    a,b=x+dx,y+dy
    if (a,b) in seen or not (0<=a<s.W and 0<=b<s.H):continue
    if cells[b*128+a][1]!=0:continue
    seen.add((a,b));q.append((a,b))
  return seen
 assert connected(old)-connected(s.d['cells'])=={(15,29),(20,29)}
 for rel in ['games/tbs/src/scene/gaol.c','games/tbs/src/map/map_editor_parishhall/map.txt',*[REL.rsplit('/',1)[0]+'/'+n for n in ('map.s','shapes.tsv','metatiles.tsv','tiles_a.png','palette.png','blend.tsv','tileset_anims.tsv')],*[f'games/tbs/src/graphics/sprite/{n}.tsv' for n in ('sprites','spriteja','spriteit')]]:
  assert (ROOT/rel).read_bytes()==subprocess.check_output(['git','show',BASE+':'+rel],cwd=ROOT)
