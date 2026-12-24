"""Pass 366 native map geometry and independent Mogall report contracts (host)."""
import re, unittest
from test_pass295_continuity import ROOT,SC,section,run_c
from round_source_scope import function
from test_pass358_mournhollow import reachable,adjacent,viewer

class Pass366(unittest.TestCase):
 def test_homes(self):
  p=viewer.Project(ROOT); ext=p.load(230); outside=reachable(ext,(17,29)); code=(SC/'gaol.c').read_text(); scenes=(ROOT/'games/tbs/src/field/scenes.s').read_text()
  for i,name,door,(x,y),npc in [(234,'ParishReaderHome',3,(24,21),(8,8)),(235,'ParishShelter',4,(36,30),(7,6))]:
   self.assertEqual(ext['cells'][y*128+x][1],door)
   self.assertIn((x,y+1),outside); self.assertTrue(adjacent((x,y),outside))
   d=p.load(i); inside=reachable(d,(9,12)); self.assertTrue(adjacent(npc,inside)); self.assertEqual(d['cells'][npc[1]*128+npc[0]][1],0)
   self.assertTrue(any(c[1]==1 and adjacent((k%128,k//128),inside) for k,c in enumerate(d['cells'])))
   self.assertIn(f'SCENE_EXIT({door},{name},1)',code); self.assertIn(f'SCENE_EXITS({name}),SCENE_EXIT(1,ForsakenParish,{door})',code)
   self.assertIn(f'scene {name}, 0x468, 0x4a, 2, 0x{i:x}',scenes)
   self.assertIn(f'MsgWeyard{name}Mind',code); self.assertFalse(p.render(i)[1]);self.assertFalse(d['issues'])
if __name__=='__main__':unittest.main()
