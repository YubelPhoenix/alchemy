"""Pass446 native-source invariants; not a substitute for runtime traversal."""
from pathlib import Path
from collections import deque
import sys, subprocess, unittest
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
class VeilrestRelief(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.m=mapfab.Source.get('map_editor_veilrestexterior')
  cls.c=(ROOT/'games/tbs/src/scene/gaol.c').read_text()
  # The original flat courtyard contract belongs to the actual R446 map.
  rel='games/tbs/src/map/map_editor_veilrestexterior/map.txt'
  cls.historical=mapfab.viewer.grid(subprocess.check_output(['git','show','ceadf585eb:'+rel],cwd=ROOT,text=True))[1]
 def old_cell(self,x,y): return self.historical[y*128+x]
 def test_no_exit_or_well_reallocation(self):
  rel='games/tbs/src/map/map_editor_veilrestexterior/map.txt'
  old=subprocess.check_output(['git','show','1fc79f65d9:'+rel],cwd=ROOT,text=True).splitlines()[1:129]
  old=[r.split() for r in old]
  for y in range(self.m.H):
   for x in range(self.m.W):
    p,b,z=map(lambda v:int(v,16),old[y][x].split(':'))
    if b not in (0,255): self.assertEqual(self.old_cell(x,y),(p,b,z))
 def test_supply_props_and_road(self):
  for cell in ((19,10),(20,10),(21,10)):self.assertEqual(self.old_cell(*cell)[1],255)
  for y in (11,12,13,14):
   for x in range(18,24):self.assertEqual(self.old_cell(x,y)[1:],(0,0))
 def test_reachability_with_residents(self):
  m=self.m;blocked={(12,14),(21,11)};start=(16,28);seen={start};q=deque([start])
  while q:
   x,y=q.popleft()
   for dx,dy in ((0,1),(0,-1),(1,0),(-1,0)):
    n=(x+dx,y+dy)
    if n in seen or n in blocked or not(0<=n[0]<m.W and 0<=n[1]<m.H):continue
    if self.old_cell(*n)[1]==0:seen.add(n);q.append(n)
  for n in ((17,11),(7,13),(6,22),(24,11),(25,22),(17,21),(21,12)):self.assertIn(n,seen)
 def test_reaction_has_only_earned_water_delivery_mutation(self):
  body=self.c.split('static void VeilrestReliefAttendant(void) {',1)[1].split('static const struct ActorTemplate',1)[0]
  # Pass458: the attendant may accept an actual drawn bucket, never grant items.
  self.assertEqual(body.count('GameFlag_Set('),1)
  self.assertIn('GameFlag_Set(FLAG_VEILREST_WATER_DELIVERED)',body)
  self.assertNotIn('PartyInventory_',body)
  self.assertIn('FLAG_VEILREST_HERB_GIVEN) && GameFlag_Get(FLAG_VEILREST_WATER_DELIVERED)',body)
if __name__=='__main__':unittest.main()
