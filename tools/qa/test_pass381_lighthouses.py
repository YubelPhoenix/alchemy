"""Verify native map-copy convergence and exact-source partial pipe restoration."""
import re,sys,unittest
from pathlib import Path
from test_pass295_continuity import section,run_c,SC,ROOT
class LighthouseTests(unittest.TestCase):
 def test_partial_pipe_restore(self):
  code=section('mercury_lighthouse.c','static void MercuryLighthouse_RestoreJoinedPipes(void) {','static s32 MercuryLighthouse_ChannelCanJoin')
  run_c('''#include <assert.h>
#define PIXELS(n) (n)
enum{FLAG_PIPE_1_JOINED,FLAG_PIPE_2_JOINED,FLAG_PIPE_3_JOINED,ACTOR_FIRST_PIPE=0,ACTOR_SECOND_PIPE,ACTOR_THIRD_PIPE};
static int f[3],pos[3][2],calls[3];
static int GameFlag_Get(int flag){return f[flag];}
static void Actor_SetPosition(int a,int x,int z){pos[a][0]=x;pos[a][1]=z;calls[a]++;}
'''+code+'''
int main(void){int dest[3][2]={{672,128},{704,192},{648,240}};for(int mask=0;mask<8;mask++){for(int i=0;i<3;i++){f[i]=(mask>>i)&1;pos[i][0]=111;pos[i][1]=222;calls[i]=0;}
MercuryLighthouse_RestoreJoinedPipes();for(int i=0;i<3;i++){assert(calls[i]==f[i]);assert(pos[i][0]==(f[i]?dest[i][0]:111));assert(pos[i][1]==(f[i]?dest[i][1]:222));}}return 0;}
''')
  restore=section('mercury_lighthouse.c','case MERCURY_LIGHTHOUSE_LOWER_FROM_MERCURY_LIGHTHOUSE_ENTRANCE_PIPE:','case MERCURY_LIGHTHOUSE_LOWER_STATUE_FROM_POOL:')
  self.assertLess(restore.index('GameFlag_Set(FLAG_PIPE_3_JOINED)'),restore.index('MercuryLighthouse_RestoreJoinedPipes()'))
  self.assertLess(restore.index('GameFlag_Clear(FLAG_PIPE_3_JOINED)'),restore.index('MercuryLighthouse_RestoreJoinedPipes()'))
  self.assertLess(restore.index('MercuryLighthouse_RestoreJoinedPipes()'),restore.index('Scene_RedrawActorFootprint(ACTOR_FIRST_PIPE)'))
 def test_venus_real_map_switching(self):
  sys.path.insert(0,str(ROOT/'tools/qa/map_graphics'));import viewer
  p=viewer.Project(ROOT); scene=(ROOT/'games/tbs/src/field/scenes.s').read_text();row=int(re.search(r'^\s*scene VenusLighthouseGroundFloor, [^\n]*, (0x[0-9a-f]+)',scene,re.M)[1],16)
  orig=p.load(row)['cells'];s=(SC/'venus_lighthouse.c').read_text()
  def runs(name):
   t=s.split('void VenusLighthouse_Draw'+name+'Path(void) {')[1].split('}')[0]
   return [tuple(map(int,x)) for x in re.findall(r'MapGrid_CopyCellsTo\((\d+), (\d+), (\d+), (\d+), (\d+), (\d+)\)',t)]
  def apply(c,r):
   c=list(c)
   for x,y,a,b,w,h in r:
    for n in range(h):c[(b+n)*128+a:(b+n)*128+a+w]=c[(y+n)*128+x:(y+n)*128+x+w]
   return c
  first,second=runs('First'),runs('Second');a,b=apply(orig,first),apply(orig,second)
  self.assertNotEqual(a,b);self.assertEqual(apply(a,second),b);self.assertEqual(apply(b,first),a)
  self.assertEqual(apply(a,first),a);self.assertEqual(apply(b,second),b)
 def test_revisit_faster_but_same_camera_targets(self):
  code=section('venus_lighthouse.c','static void VenusLighthouse_SearchStatue(void) {','/// In VenusLighthouseGroundFloor, Move on the pillar by the wall')
  self.assertIn('revisiting ? 20 : 120',code);self.assertIn('revisiting ? 16 : 100',code)
  self.assertIn('revisiting ? PIXELS(2) : PIXELS(1) / 2',code)
  self.assertIn('FieldCamera_MoveTo(PIXELS(456), -1, PIXELS(542), 1)',code)
  self.assertIn('FieldCamera_MoveTo(PIXELS(456), -1, PIXELS(423), 1)',code)
