"""Regression tests for the pinned, additive Twin Maze redevelopment."""
from pathlib import Path
import sys, subprocess, re, json, unittest
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/ashfall_devkit/runner'),str(ROOT/'tools')]
import mapfab
from dark_story_rewrite import decode_msgstr
BASE='a51e57000c'
def original(path):return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT,text=True)
class Maze(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.m=mapfab.Source.get('map_182'); cls.old=mapfab.viewer.grid(original('games/tbs/src/map/map_182/map.txt'))[1]
  cls.before={(x,y) for y in range(cls.m.H) for x in range(cls.m.W) if cls.old[y*128+x][1]!=255}
  cls.after={(x,y) for y in range(cls.m.H) for x in range(cls.m.W) if cls.m.cell(0,x,y)[1]!=255}
 def test_no_old_walkable_positions_removed(self):
  self.assertEqual((self.m.W,self.m.H),(40,35));self.assertTrue(self.before<=self.after)
  for x,y in self.before:self.assertEqual(self.old[y*128+x][1:],self.m.cell(0,x,y)[1:])
  self.assertEqual((ROOT/'games/tbs/src/map/map_182/map.s').read_text(),original('games/tbs/src/map/map_182/map.s'))
  self.assertEqual((ROOT/'games/tbs/src/scene/umbral_rift.c').read_text(),original('games/tbs/src/scene/umbral_rift.c'))
 def test_no_trigger_drift(self):
  triggers=lambda source:{(x,y,source(x,y)[1]) for y in range(self.m.H) for x in range(self.m.W) if source(x,y)[1] not in (0,255)}
  self.assertEqual(triggers(lambda x,y:self.old[y*128+x]),triggers(lambda x,y:self.m.cell(0,x,y)))
  self.assertEqual({b for _,_,b in triggers(lambda x,y:self.m.cell(0,x,y))},{1,2,3,4,5,32})
 def test_walkable_component_and_no_leaks(self):
  rects=[(17,22,8,6),(14,24,3,3),(19,28,3,3),(20,8,10,5),(21,5,3,3),(22,13,3,4),(20,10,2,2),(24,5,12,2),(24,7,9,2)]
  allowed=self.before|{(x,y) for a,b,w,h in rects for x in range(a,a+w) for y in range(b,b+h)}
  self.assertTrue(self.after<=allowed);self.assertEqual(len(self.before),223)
  seen={(26,31)};q=list(seen)
  for x,y in q:
   for p in [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]:
    if p in self.after and p not in seen:seen.add(p);q.append(p)
  self.assertEqual(seen,self.after)
  self.assertGreaterEqual(len(self.after-self.before),160)
 def test_rubble_blocks_and_bypass_lane(self):
  for x,y in [(18,23),(23,26),(28,9),(28,11)]:self.assertEqual(self.m.cell(0,x,y)[1],255)
  for x in range(21,36):self.assertIn((x,6),self.after)
 def test_vanilla_ledger(self):
  p='games/tbs/text/en.po';old=subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True);base=original(p);now=(ROOT/p).read_text()
  ledger=json.loads((ROOT/'docs/ashfall-pass450-vanilla-revisions.json').read_text());self.assertEqual(len(ledger['replacements']),5);self.assertEqual(ledger['additions'],[])
  def get(text,id):return decode_msgstr(next(b for b in re.split(r'\n\s*\n',text) if re.search(r'^msgid "'+id+r'"$',b,re.M)))
  for r in ledger['replacements']:
   self.assertEqual(get(old,r['id']),get(base,r['id']));self.assertEqual(get(old,r['id']),r['original']);self.assertEqual(get(now,r['id']).replace('\\n','\n'),r['revised']);self.assertNotEqual(get(old,r['id']),get(now,r['id']))
   for page in r['revised'].split('{page_break}'):
    lines=re.sub(r'\{[^}]+\}','',page).splitlines();self.assertLessEqual(len(lines),3);self.assertLessEqual(max(map(len,lines)),27)
if __name__=='__main__':unittest.main()
