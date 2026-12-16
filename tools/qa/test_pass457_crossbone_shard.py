"""Provisional Sol Sanctum shard: narrowly scoped geometry and append-only art."""
from pathlib import Path
from collections import deque
import subprocess,sys
from io import BytesIO
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
BASE='2108e804a7'
MAP='games/tbs/src/map/map_191/'
def old(name):return subprocess.check_output(['git','show',BASE+':'+MAP+name],cwd=ROOT)

def test_shard_changes_only_new_chamber_and_preserves_old_triggers():
 s=mapfab.Source.get('map_191'); orig=mapfab.parse_grid(old('map.txt').decode(),s.W,s.H)
 allowed={(x,y) for x in range(17,23) for y in range(1,5)}|{(x,y) for x in range(18,22) for y in range(5,9)}|{(x,9) for x in (18,19,20)}
 new_floor={(x,y) for x in range(18,22) for y in range(5,9)}|{(x,9) for x in (18,19,20)}
 for li in range(3):
  for y in range(s.H):
   for x in range(s.W):
    a=orig[li][y*s.W+x]; b=s.cell(li,x,y)
    if (x,y) not in allowed or a[1] not in (0,255):assert a==b
    assert a[2]==b[2] and a[0]&0xf000==b[0]&0xf000
    if li==0:assert b[1]==(0 if (x,y) in new_floor else a[1])
 # Both existing doors and trace approaches remain joined to the new room.
 seen={(9,31)};q=deque(seen)
 while q:
  x,y=q.popleft()
  for a,b in ((1,0),(-1,0),(0,1),(0,-1)):
   n=(x+a,y+b)
   if n in seen or not (0<=n[0]<s.W and 0<=n[1]<s.H):continue
   if s.cell(0,*n)[1]!=255 and n not in {(10,8),(29,7)}:seen.add(n);q.append(n)
 assert new_floor<seen and {(28,31),(10,9),(29,8)}<=seen
 assert all(s.cell(0,x,4)[1]==255 for x in range(17,23))
 assert all(s.cell(0,17,y)[1]==255 and s.cell(0,22,y)[1]==255 for y in range(5,9))

def test_old_art_kept_and_graphics_budget():
 p=ROOT/MAP;s=mapfab.Source.get('map_191')
 assert (p/'shapes.tsv').read_bytes()==old('shapes.tsv')
 assert (p/'map.s').read_bytes()==old('map.s')
 old_mt=old('metatiles.tsv').decode().splitlines();new_mt=(p/'metatiles.tsv').read_text().splitlines()
 # Compare numeric words; formatting can differ.
 parse=lambda rows:[tuple(int(v,0) for v in r.split('\t')) for r in rows[1:]]
 assert parse(old_mt)==parse(new_mt)[:len(old_mt)-1]
 a=Image.open(BytesIO(old('palette.png'))).convert('RGB');b=Image.open(p/'palette.png').convert('RGB')
 assert list(a.getdata())[:160]==list(b.getdata())[:160]
 import composite
 c=composite.Composite(p);assert len(c.rows)<=14 and len(c.tiles)<=1024
 assert not (p/'tileset_anims.tsv').exists()
