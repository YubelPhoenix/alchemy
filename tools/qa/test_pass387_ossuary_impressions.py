"""Exact-source Reveal proximity, revealed impressions and compatible record comparison."""
import re,unittest
from test_pass295_continuity import ROOT,SC,section,run_c
from test_pass358_mournhollow import reachable,adjacent,viewer
class OssuaryImpressions(unittest.TestCase):
 def test_reveal_and_comparison(self):
  code=section('gaol.c','static void OssuaryRevealImpressions(void)','static const struct Trigger ossuaryGalleryTriggers[]')
  code+=section('gaol.c','static void OssuaryVigilHint(void)','static void OssuaryNamelessCrypt(void)')
  code+=section('gaol.c','static s32 OssuaryVigilMarksReady(void)','static void OssuaryVigilReward(void)')
  code=code.replace('static void OssuaryVigilHint(void)', 'static s32 OssuaryVigilMarksReady(void);\nstatic void OssuaryVigilHint(void)',1)
  ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+)',code)))
  run_c('''#include <assert.h>
#include <string.h>
typedef int s32;
enum{ACTOR_PARTY_LEADER,ITEM_VIGIL_RING};
'''+ 'enum{'+','.join(ids)+',N};\n'+'''
static int f[N],last,depth,register_calls,missing;
struct Actor {struct{struct{int pixel;}part;}x,z;} actor;
static struct Actor* Actor_GetById(int a){assert(!a);return missing?0:&actor;}
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void Event_Start(void){assert(depth++==0);}static void Event_End(void){assert(depth--==1);}
static void FieldMessage_Show(int m,int a){assert(a==1);last=m;}
static void OssuaryRegister(void){register_calls++;}
'''+code+'''
int main(void){for(int order=0;order<2;order++){
 memset(f,0,sizeof(f));register_calls=0;
 OssuaryWestImpression();assert(last==MsgWeyardOssuaryImpressionHint&&!f[FLAG_OSSUARY_WEST_COPIED]);
 actor.x.part.pixel=104;actor.z.part.pixel=280;missing=1;OssuaryRevealImpressions();missing=0;assert(!f[FLAG_OSSUARY_WEST_IMPRESSION]);
 actor.x.part.pixel=232;OssuaryRevealImpressions();assert(!f[FLAG_OSSUARY_WEST_IMPRESSION]&&!f[FLAG_OSSUARY_EAST_IMPRESSION]);
 actor.x.part.pixel=104;actor.z.part.pixel=184;OssuaryRevealImpressions();assert(!f[FLAG_OSSUARY_WEST_IMPRESSION]);
 actor.z.part.pixel=280;actor.x.part.pixel=order?344:104;OssuaryRevealImpressions();
 if(order){OssuaryEastImpression();assert(f[FLAG_OSSUARY_EAST_COPIED]&&!f[FLAG_OSSUARY_WEST_COPIED]);}else{OssuaryWestImpression();assert(f[FLAG_OSSUARY_WEST_COPIED]&&!f[FLAG_OSSUARY_EAST_COPIED]);}
 if(order)OssuaryEastImpression();else OssuaryWestImpression();assert(last==MsgWeyardOssuaryCopiedMark);
 f[FLAG_OSSUARY_WEST_READ]=f[FLAG_OSSUARY_EAST_READ]=1;OssuaryRegisterWithImpressions();assert(!f[FLAG_OSSUARY_IMPRESSIONS_COMPARED]);
 actor.x.part.pixel=order?104:344;OssuaryRevealImpressions();
 f[FLAG_OSSUARY_WEST_READ]=0;OssuaryRegisterWithImpressions();assert(!f[FLAG_OSSUARY_IMPRESSIONS_COMPARED]);
 f[FLAG_OSSUARY_WEST_READ]=1;OssuaryRegisterWithImpressions();assert(f[FLAG_OSSUARY_IMPRESSIONS_COMPARED]);
 assert(!(f[FLAG_OSSUARY_WEST_COPIED]&&f[FLAG_OSSUARY_EAST_COPIED]));
 OssuaryRegisterWithImpressions();assert(f[FLAG_OSSUARY_IMPRESSIONS_COMPARED]&&register_calls==4&&!depth);
 }return 0;}
''')
 def test_marker_access_and_unchanged_art(self):
  p=viewer.Project(ROOT);d=p.load(220);r=reachable(d,(14,21));src=(SC/'gaol.c').read_text()
  for x,y,m in [(6,16,55),(21,16,56)]:
   self.assertEqual(d['cells'][128*y+x][1:],(m,0));self.assertTrue(adjacent((x,y),r));self.assertNotIn((x,y),r)
  self.assertFalse(p.render(220)[1]);self.assertIn('PSYNERGY_ANYWHERE(ABILITY_REVEAL,PSYNERGY_PHASE_ACTS)',src)
if __name__=='__main__':unittest.main()
