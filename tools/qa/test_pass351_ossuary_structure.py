"""Both native Ossuary maps must contain functional openings, not false doors."""
from pathlib import Path
import sys,unittest
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/qa/map_graphics'))
import viewer
class Structure(unittest.TestCase):
 def test_no_fake_door_metatiles(self):
  p=viewer.Project(ROOT)
  for idx in (220,221):
   d=p.load(idx); w,h=d['header'][2]//2,d['header'][3]//2
   for y in range(h):
    for x in range(w):
     self.assertNotIn(d['cells'][128*y+x][0]&4095,(0x5e,0x5f,0x6b,0x6e,0x67),(idx,x,y))
 def test_chambers_open_and_walled(self):
  d=viewer.Project(ROOT).load(220); cell=lambda x,y:d['cells'][128*y+x][1:]
  for x in (5,21):
   for y in range(6,11):
    for xx in (x,x+1): self.assertEqual(cell(xx,y),(0,0))
   self.assertEqual(cell(x,5),(50 if x==5 else 51,0))
   for y in (3,4):self.assertEqual(cell(x,y),(255,0))
  for x,first in ((11,4),(19,4),(27,3)):                          # family stones stand where the dark strips were
   for y in range(first,8): self.assertEqual(cell(x,y),(255,0))
  for x in (11,19): self.assertEqual(cell(x,3),(0,0))
if __name__=='__main__':unittest.main()
