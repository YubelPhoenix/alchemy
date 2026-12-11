"""Native Sol Sanctum floor fragments must not change any Maze behavior or existing art rows."""
from round_anchor import anchored
from pathlib import Path
import hashlib,struct,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab

@anchored('3dbc0d0094')  # round guard: checked at its own round
def test_maze_court_behavior_and_shapes():
 s=mapfab.Source.get('map_182')
 packed=b''.join(struct.pack('<HBB',v&0xf000,b,z) for v,b,z in s.d['cells'])
 assert hashlib.sha256(packed).hexdigest()=='5ad85fce9847141966fa38d65433d9103c997804d0139dbca6c6b9c21313156c'
 assert not s.d['issues']

def test_courts_reference_native_static_floor_and_unused_palette_rows():
 s=mapfab.Source.get('map_182');donor=mapfab.Source.get('map_009');throne=mapfab.Source.get('map_180')
 assert s.d['art']==donor.d['art']; assert not {4,5}&{e>>12 for row in throne.d['mt'] for e in row}
 assert len(s.d['mt'])==150
 for x0,y0,w,h,reverse in [(21,5,7,6,False),(19,22,4,4,True)]:
  for y in range(y0,y0+h):
   for x in range(x0,x0+w):
    p,b,z=s.cell(0,x,y);assert (b,z)==(0,0)
    edge=x in (x0,x0+w-1) or y in (y0,y0+h-1);purple=edge!=reverse;k=(68 if purple else 70)+(x-x0)%2
    native=donor.d['mt'][k]
    assert s.d['mt'][p&4095]==[(e&0xfff)|({0:4,1:5}[e>>12]<<12) for e in native]
