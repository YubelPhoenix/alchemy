from round_anchor import anchored
"""Pin the original south-belt repair and the later north-grove visual repair.
No shape, behavior, trigger or art outside either explicit repair region may change.
"""
from pathlib import Path
import hashlib,json,sys,unittest,subprocess
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
from test_pass459_parish import baseline,DELIVERED,REL

def digest(cells):
 return hashlib.sha256(json.dumps(cells,separators=(',',':')).encode()).hexdigest()
class ParishSouth(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.s=mapfab.Source.get('map_editor_parishexterior')
  cls.historical=mapfab.viewer.grid(subprocess.check_output(['git','show',DELIVERED+':'+REL],cwd=ROOT,text=True))[1]
 def old_cell(self,li,x,y):
  ox,oy=self.s.offs[li];return self.historical[(y+oy)*128+x+ox]
 def test_entire_grid_and_other_regions(self):
  s=self.s;current=s.d['cells'];c=baseline();self.assertEqual(len(current),16384);self.assertEqual([x[1:] for x in mapfab.viewer.grid(subprocess.check_output(['git','show','a01069f487:'+REL],cwd=ROOT,text=True))[1]],[x[1:] for x in c])
  # The later scoped art edit is independently pinned cell-for-cell by test_pass459_parish.
  allowed={(y+oy)*128+x+ox for ox,oy in s.offs for x in [*range(3,15),*range(22,33)] for y in range(28,32)}
  self.assertEqual(digest([list(x[1:]) for x in c]),'08d292b1e6f62cb60d53c9c48fc5a63948d30d48b911a30271484378fcc2eaf7')
  north={(y+dy+oy)*128+x+dx+ox for ox,oy in s.offs for x,y in [(4,0),(9,0),(24,0),(29,0),(33,26)] for dx in range(3) for dy in range(3)}
  # Prior south-only hash ea0cf850... was checked against the exact preserved pre-grove map.
  self.assertEqual(digest([list(x) for i,x in enumerate(c) if i not in allowed|north]),'84ff94ac4d6646248f6e98a996bb4998fb4b2d3ab72be1f669da8b1c79a1713f')
  self.assertEqual(digest([list(x) for i,x in enumerate(c) if i not in north]),'9ed4cc65eb348c7deab0ce77a8581b5d827bc2ca36c82fa92f2a0e01d80a7eaf')
 @anchored('9b9e2702de')
 def test_complete_native_trees_on_blocked_cells(self):
  s=self.s
  for x,y in [(3,28),(6,29),(9,29),(12,28),(22,28),(26,29),(30,28)]:
   for dy in range(3):
    for dx in range(3):
     self.assertEqual(s.cell(0,x+dx,y+dy)[1],255)
     for l in range(3):self.assertEqual(self.old_cell(l,x+dx,y+dy)[0],self.old_cell(l,3+dx,15+dy)[0])
 def test_north_grove_complete_native_art(self):
  s=self.s
  for (x,y),(sx,sy) in [((4,0),(3,15)),((9,0),(33,18)),((24,0),(33,18)),((29,0),(3,15)),((33,26),(33,18))]:
   for dy in range(3):
    for dx in range(3):
     self.assertEqual(s.cell(0,x+dx,y+dy)[1],255)
     for l in range(3):self.assertEqual(self.old_cell(l,x+dx,y+dy)[0],self.old_cell(l,sx+dx,sy+dy)[0])
 @anchored('9b9e2702de')
 def test_exit_triggers_unchanged(self):
  for x in (17,18):self.assertEqual(self.s.cell(0,x,30)[1],1)
if __name__=='__main__':unittest.main()
