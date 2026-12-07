"""Beacon galleries: verify source geometry without relaxing existing triggers."""
from pathlib import Path
import sys,subprocess
from collections import deque
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab

def test_beacon_galleries_preserve_events_and_route():
 p='games/tbs/src/map/map_190/map.txt'
 s=mapfab.Source.get('map_190'); assert (s.W,s.H)==(17,27)
 old=mapfab.parse_grid(subprocess.check_output(['git','show','2108e804a7:'+p],cwd=ROOT,text=True),s.W,s.H)
 for li in range(3):
  for y in range(s.H):
   for x in range(s.W):
    a=old[li][y*s.W+x]; b=s.cell(li,x,y)
    if a[1] not in (0,255) or a[0]&0xf000: assert a==b
    assert a[2]==b[2]
 assert all(s.cell(0,x,10)[1]==0x20 for x in range(5,12))
 assert all(s.cell(0,x,7)[1]==0x21 for x in range(6,11))
 assert all(s.cell(0,x,y)[1]==0 for x,y in [(3,11),(4,12),(12,12),(13,14),(6,17),(10,18),(8,19)])
 assert all(s.cell(0,x,y)[1]==255 for x,y in [(3,10),(4,10),(3,13),(4,13),(12,11),(13,11),(12,15),(13,15),(5,17),(11,18)])
 assert s.cell(0,12,21)[1]==1
 assert all(s.cell(0,8,y)[1]!=255 for y in range(7,25))

def test_beacon_galleries_native_resources_unchanged():
 for n in ('map.s','shapes.tsv'):
  p='games/tbs/src/map/map_190/'+n
  assert (ROOT/p).read_bytes()==subprocess.check_output(['git','show','2108e804a7:'+p],cwd=ROOT)

 p='games/tbs/src/map/map_190/metatiles.tsv'
 old=mapfab.viewer.table(subprocess.check_output(['git','show','2108e804a7:'+p],cwd=ROOT,text=True),['u16']*4)
 new=mapfab.viewer.table((ROOT/p).read_text(),['u16']*4)
 assert new[:len(old)]==old

def test_beacon_relic_court_preserves_packed_behavior_shape_and_event_bits():
 import hashlib,struct
 _,cells,_=mapfab.viewer.grid((ROOT/'games/tbs/src/map/map_190/map.txt').read_text())
 assert len(cells)==16384
 packed=b''.join(struct.pack('<HBB',c[0]&0xf000,c[1],c[2]) for c in cells)
 # Exact pre-relic gallery geometry, not the original unexpanded room.
 assert hashlib.sha256(packed).hexdigest()=='fb5de335aed3eb32d836db4711a817f0a19ca9697ec6fd660b8db30eafaf4ccf'
