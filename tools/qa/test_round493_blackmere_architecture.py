"""Current scope guard for the authorized Blackmere exterior retrofit."""
from pathlib import Path
import collections,subprocess,sys,io
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/qa/collision')]
import mapfab,core,sim,townforge
BASE='0ee568f8d9';P='games/tbs/src/map/map_editor_blackmere/'
def old(name):return subprocess.check_output(['git','show',BASE+':'+P+name],cwd=ROOT)
def test_terrace_and_boundary():
 s=mapfab.Source.get('map_editor_blackmere');m=core.Map(ROOT,'Field_EditorBlackmere');seen,_=sim.reach(m,[(14,22)],strict=True)
 assert len(seen)==551
 assert collections.Counter(m.cell(x,y)['shape_def'][1]*8 for x,y in seen if m.cell(x,y)['shape_def'][0]&15==0)=={0:525,16:24}
 assert all(p in seen for p in [(14,22),(11,21),(5,9),(24,7),(5,21),(24,21),(7,12),(8,12),(7,14),(10,14)])
 assert townforge.connected_public_ground(seen,set(),{(14,22)})
 assert {(x,y) for x in range(s.W) for y in range(s.H) if (x in (0,s.W-1) or y in (0,s.H-1)) and s.cell(0,x,y)[1]!=255}=={(14,23),(15,23),(35,23),(36,23)}  # the world gate and the gaol gate
 assert all(sim.edge(m,x,14,'N') for x in (7,8))
 assert all(not sim.edge(m,x,y,d) for x,y,d in [(3,12,'W'),(9,12,'E'),(6,10,'N'),(13,22,'S'),(16,22,'S')])
def test_exact_protected_grid_and_art():
 s=mapfab.Source.get('map_editor_blackmere');a=mapfab.viewer.grid(old('map.txt').decode())[1];b=s.d['cells']
 changed={i for i,(v,w) in enumerate(zip(a,b)) if v!=w};scope={(x,y) for x in range(2,12) for y in range(10,14)}|{(x,14) for x in (7,8,9,10)}|{(x,y) for x in (27,28) for y in range(1,5)}|{(x,23) for x in (12,13,16,17)}
 assert changed <= {(y+oy)*128+x+ox for x,y in scope for ox,oy in s.offs}
 assert {i:v for i,v in enumerate(a) if 1<=v[1]<=239}=={i:v for i,v in enumerate(b) if 1<=v[1]<=239}
 mt=mapfab.viewer.table(old('metatiles.tsv').decode(),['u16']*4);assert s.d['mt'][:len(mt)]==mt
 assert len(s.d['mt'])==len(mt)+2
 assert (ROOT/P/'shapes.tsv').read_bytes()==old('shapes.tsv')
 busy={base*512+(w&1023) for row in mt for w in row for base in (0,2)};busy.update(512+i for i in s.d['animationInventory']['destinationTiles'])
 i1=Image.open(io.BytesIO(old('tiles_a.png')));i2=Image.open(ROOT/P/'tiles_a.png');assert i1.size==i2.size
 changed_tiles={512+(y//8)*32+x//8 for y in range(i1.height) for x in range(i1.width) if i1.getpixel((x,y))!=i2.getpixel((x,y))}
 assert changed_tiles and not changed_tiles&busy
 for f in ('palette.png','tiles_b.png','tiles_c.png','tiles_d.png','map.s','tileset_anims.tsv'):
  assert (ROOT/P/f).read_bytes()==old(f)
