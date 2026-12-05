"""Pass374 static native resource wiring and exact hearing-state dialogue branches."""
import unittest
from test_pass295_continuity import ROOT,SC,section,run_c
from test_pass358_mournhollow import reachable,adjacent,viewer

class Pass374(unittest.TestCase):
 def test_remaining_doors(self):
  p=viewer.Project(ROOT);ext=p.load(230);outside=reachable(ext,(17,29));code=(SC/'gaol.c').read_text();world=(SC/'world_map.c').read_text();scenes=(ROOT/'games/tbs/src/field/scenes.s').read_text()
  for i,name,door,(x,y),spawn,npc in [(238,'ParishMenderHome',5,(6,24),(9,10),(6,6)),(239,'ParishPantry',6,(28,24),(7,11),(8,7))]:
   self.assertEqual(ext['cells'][y*128+x][1],door);self.assertIn((x,y+1),outside)
   d=p.load(i);inside=reachable(d,spawn);self.assertIn(npc,inside);self.assertTrue(adjacent(npc,inside));self.assertEqual(d['cells'][npc[1]*128+npc[0]][2],0)
   exits=[(k%128,k//128) for k,c in enumerate(d['cells']) if c[1]==1];self.assertEqual(exits,[(7,12),(8,12)]);self.assertTrue(all(adjacent(e,inside) for e in exits))
   self.assertIn(f'SCENE_EXIT({door},{name},1)',code);self.assertIn(f'SCENE_EXITS({name}),SCENE_EXIT(1,ForsakenParish,{door})',code);self.assertIn(f'scene {name}, 0x468, 0x4a, 2, 0x{i:x}',scenes)
   self.assertIn(f'MsgWeyard{name}Mind',code);self.assertNotIn(f', {name}, 1)',world);self.assertFalse(p.render(i)[1]);self.assertFalse(d['issues'])
 def test_hearing_branches(self):
  a=section('gaol.c','static void parishMenderHomeTalk(void) {','static const struct SceneEntrance parishMenderHomeEntrances')
  b=section('gaol.c','static void parishPantryTalk(void) {','static const struct SceneEntrance parishPantryEntrances')
  run_c('''#include <assert.h>
enum{ACTOR_FIRST_PLACED,FLAG_PARISH_HEARING,MsgWeyardParishMenderHomeAfter,MsgWeyardParishMenderHomeBefore,MsgWeyardParishPantryAfter,MsgWeyardParishPantryBefore};
static int f,depth,last;
static int GameFlag_Get(int flag){assert(flag==FLAG_PARISH_HEARING);return f;}
static void Event_Start(void){assert(depth++==0);}static void Event_End(void){assert(depth--==1);}
static void BlackmereSay(int a,int m){assert(a==ACTOR_FIRST_PLACED);last=m;}
'''+a+b+'''
int main(void){for(f=0;f<=1;f++){parishMenderHomeTalk();assert(!depth&&last==(f?MsgWeyardParishMenderHomeAfter:MsgWeyardParishMenderHomeBefore));parishPantryTalk();assert(!depth&&last==(f?MsgWeyardParishPantryAfter:MsgWeyardParishPantryBefore));}return 0;}
''')
 def test_altmiller_feedback(self):
  c=section('altmiller_cave.c','static void AltmillerCave_TurnRock(s32 rock) {','/// Divides the nonnegative')
  self.assertLess(c.index('if (ROCK_PUZZLE->state == PUZZLE_SOLVED)'),c.index('Event_SetMessageId(MsgAltmillerRotatedRock)'))
  self.assertIn('MsgWeyardAltmillerAlreadyOpen, 1);\n    Event_End();\n    return;',c)
  self.assertIn('MsgWeyardAltmillerFirstRock',c);self.assertIn('MsgWeyardAltmillerActivationRetry',c)
