"""R477 source guard: exact scope and closed-seal alternate route proof."""
import subprocess
from io import BytesIO
from PIL import Image
import mapfab as m
import dungeon_architecture as da
import forbidden_approaches as f
BASE='5e8861bf96d70156d285bd67ee253bceb5bdb43c'
P=m.ROOT/m.MAPDIR/f.REF

def old(p):return subprocess.check_output(['git','show',f'{BASE}:{p.relative_to(m.ROOT)}'],cwd=m.ROOT)

def test_scope_and_palette():
 s=m.Source.get(f.REF);assert not s.d['issues']
 a=old(P/'map.txt').decode().splitlines();b=(P/'map.txt').read_text().splitlines();assert a[0]==b[0] and len(a)==len(b)
 before=[l.split() for l in a[1:]];after=[l.split() for l in b[1:]]
 add=da.cells(f.WEST,48,42)|da.cells(f.EAST,48,42)
 changed={(x,y) for y,(u,v) in enumerate(zip(before,after)) for x,(c,d) in enumerate(zip(u,v)) if c!=d}
 assert len(add)==78 and add<=changed
 assert all(before[y][x].split(':')[1]=='ff' and (x,y) in add or before[y][x].split(':')[1]=='ff' and after[y][x].split(':')[1]=='ff' for x,y in changed)
 assert all(x<48 and y<42 for x,y in changed)
 assert all(s.cell(0,x,y)[1:]==(0,0) for x,y in add)
 assert (P/'metatiles.tsv').read_bytes().startswith(old(P/'metatiles.tsv'))
 for name in ('map.s','palette.png','shapes.tsv','tiles_b.png','tiles_c.png','tiles_d.png'):
  assert (P/name).read_bytes()==old(P/name)
 a=Image.open(BytesIO(old(P/'tiles_a.png')));b=Image.open(P/'tiles_a.png')
 for i in range(468):
  x,y=i%32*8,i//32*8;assert a.crop((x,y,x+8,y+8)).tobytes()==b.crop((x,y,x+8,y+8)).tobytes()

def test_routes_and_locked_archive():
 s=m.Source.get(f.REF);floor={(x,y) for y in range(42) for x in range(48) if s.cell(0,x,y)[1]!=255}-{(10,28),(38,28),(10,17),(23,12),(24,12)}
 def reachable(mask):return da.distances({p:da.neighbors(p)&mask for p in mask},(23,39))
 assert (23,5) not in reachable(floor)
 assert (23,5) in reachable(floor|{(23,12),(24,12)})
 assert {(10,29),(38,29)}<=reachable(floor-{(23,29),(24,29),(23,30),(24,30)}).keys()
 for name in ('games/tbs/src/scene/forbidden_sanctum.inc','games/tbs/text/en.po','games/tbs/include/flags.h'):
  p=m.ROOT/name;assert p.read_bytes()==old(p)
