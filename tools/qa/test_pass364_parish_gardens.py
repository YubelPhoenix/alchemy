"""Static source checks, not a substitute for native traversal."""
import unittest
from test_pass358_mournhollow import ROOT, viewer, reachable, adjacent
class ParishGardens(unittest.TestCase):
 def test_native_orchard_and_routes(self):
  p=viewer.Project(ROOT);d=p.load(230);orig=p.load(74);mt=d['mt'];cells=d['cells']
  def get(m,x,y,l):
   ox,oy=[(v+h)//2 for v,h in zip(m['layers'][l][:2],m['header'][:2])]
   return m['cells'][(y+oy)*128+x+ox]
  for y in range(4):
   for x in range(11):
    for l in range(3):
     n,b,s=get(d,22+x,15+y,l);o,_,_=get(orig,4+x,23+y,l)
     self.assertEqual(tuple(mt[n&4095]),tuple(orig['mt'][o&4095]));self.assertEqual(n&0xf000,o&0xf000)
     self.assertEqual((b,s),(255 if l==0 else 0,0))
  r=reachable(d,(17,29));self.assertTrue(adjacent((17,9),r));self.assertIn((12,16),r);self.assertIn((27,14),r);self.assertTrue(adjacent((27,14),r));self.assertTrue(all(c in r for c in [(8,16),(9,16),(17,19),(17,26)]))
  self.assertFalse(p.render(230)[1]);self.assertFalse(d['issues'])
 def test_keeper_wiring(self):
  code=(ROOT/'games/tbs/src/scene/gaol.c').read_text();self.assertIn('PIXELS(440),0,PIXELS(232)',code);self.assertIn('ACTOR_FIRST_PLACED+1,CONDITION_ALWAYS,MSGNO(MsgWeyardParishOrchardKeeper)',code);self.assertIn('ACTOR_FIRST_PLACED+1,CONDITION_ALWAYS,MSGNO(MsgWeyardParishOrchardKeeperMind)',code)
if __name__=='__main__':unittest.main()
