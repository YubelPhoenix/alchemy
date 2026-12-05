"""Full-object border regression, based on the native layered map.
This is static artwork/collision validation, not live collision acceptance.
"""
import unittest
from test_pass358_mournhollow import ROOT, viewer, reachable, adjacent

PLACEMENTS = [(0,0,False),(4,0,True),(9,0,False),(14,0,True),(19,0,False),(24,0,True),(29,0,False),(33,0,True),
              (0,4,True),(0,8,False),(0,12,True),(0,17,False),(0,21,True),(0,25,False),(0,29,True),
              (33,4,False),(33,9,True),(33,13,False),(33,18,True),(33,22,False),(33,26,True),(33,29,False)]

class ParishTrees(unittest.TestCase):
 def test_complete_native_modules_and_collision(self):
  p=viewer.Project(ROOT);d=p.load(230);cells=d['cells'];mt=d['mt']
  offsets=[(0,0),(0,32),(36,0)]
  def get(x,y,l):
   ox,oy=offsets[l];return cells[(y+oy)*128+x+ox]
  used=set()
  for xx,yy,mir in PLACEMENTS:
   for y in range(3):
    for x in range(3):
     target=(xx+x,yy+y);self.assertNotIn(target,used);used.add(target)
     self.assertTrue(0<=target[0]<36 and 0<=target[1]<32)
     for l in range(3):
      orig=get(3+(2-x if mir else x),14+y,l);actual=get(*target,l)
      self.assertEqual(orig[1:],actual[1:]);self.assertEqual(orig[0]&0xf000,actual[0]&0xf000)
      values=mt[orig[0]&4095]
      if mir:values=tuple(values[i]^0x400 for i in [1,0,3,2])
      self.assertEqual(tuple(mt[actual[0]&4095]),tuple(values))
     self.assertEqual(get(*target,0)[1],255)
  for y in range(32):
   for x in range(36):
    if (y<3 or x<3 or x>=33) and (x,y) not in used:
     self.assertIn(get(x,y,0)[0]&4095,(0x183,0x1ab));self.assertEqual(get(x,y,1)[0],20);self.assertEqual(get(x,y,2)[0],160)
     self.assertEqual(get(x,y,0)[1],255 if x in (0,35) or y==0 else 0)
  r=reachable(d,(17,29));self.assertTrue(adjacent((17,9),r));self.assertIn((12,16),r)
  self.assertFalse(p.render(230)[1]);self.assertFalse(d['issues'])
if __name__=='__main__':unittest.main()
