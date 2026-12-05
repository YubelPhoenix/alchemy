"""Veilrest water quest, reciprocal eastern doors and native inn delegation.
These are exact-source host tests, not emulator acceptance."""
import re,unittest
from test_pass295_continuity import ROOT,SC,section,run_c
from test_pass358_mournhollow import reachable,adjacent,viewer

class Pass382Veilrest(unittest.TestCase):
 def test_eastern_routes(self):
  p=viewer.Project(ROOT); ext=p.load(232); outside=reachable(ext,(16,28)); code=(SC/'gaol.c').read_text()
  self.assertEqual(ext['cells'][20*128+17][1],50);self.assertTrue(adjacent((17,20),outside))
  for i,name,door,(x,y),spawn,npc in [(242,'VeilrestKitchen',5,(24,10),(4,14),(4,10)),(243,'VeilrestLodging',6,(25,21),(8,15),(9,12))]:
   self.assertEqual(ext['cells'][y*128+x][1],door);self.assertIn((x,y+1),outside)
   d=p.load(i); inside=reachable(d,spawn);self.assertIn(npc,inside);self.assertTrue(adjacent(npc,inside))
   exits=[(j%128,j//128) for j,c in enumerate(d['cells']) if c[1]==1];self.assertEqual(len(exits),2);self.assertTrue(all(adjacent(e,inside) for e in exits))
   self.assertIn(f'SCENE_EXIT({door},{name},1)',code);self.assertIn(f'SCENE_EXITS({name}),SCENE_EXIT(1,Veilrest,{door})',code)
   self.assertFalse(p.render(i)[1]);self.assertFalse(d['issues'])
 def test_transaction(self):
  code=section('gaol.c','static void VeilrestKitchenTalk(void) {','static const struct SceneEntrance veilrestKitchenEntrances')
  ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+)',code)))
  run_c('''#include <assert.h>
enum{ACTOR_FIRST_PLACED,ACTOR_PARTY_LEADER,INN_VEILREST_REFUGE=14};
'''+ 'enum{'+','.join(ids)+'};\n'+'''
static int f[32],depth,no,inn,last;
static void Event_Start(void){assert(depth++==0);}static void Event_End(void){assert(depth--==1);}
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void BlackmereSay(int a,int m){assert(a==ACTOR_FIRST_PLACED);last=m;}
static void FieldMessage_Show(int m,int v){assert(v==1);last=m;}
static void Event_SetMessageId(int m){last=m;}
static void Event_OpenMessage(int a,int v){assert(a==ACTOR_FIRST_PLACED&&!v);}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v);return no;}
static int Inn_CheckIn(int i,int a){assert(i==14&&a==ACTOR_FIRST_PLACED);inn++;return 0;}
'''+code+'''
int main(void){
 VeilrestWell();assert(last==MsgWeyardVeilrestWellEmpty&&!f[FLAG_VEILREST_WATER_DRAWN]);
 VeilrestLodgingTalk();assert(!inn&&!f[FLAG_VEILREST_BUCKET_BORROWED]);
 no=1;VeilrestKitchenTalk();assert(last==MsgWeyardVeilrestWaterDecline&&!f[FLAG_VEILREST_WATER_REQUEST]);
 no=0;VeilrestKitchenTalk();assert(f[FLAG_VEILREST_WATER_REQUEST]&&last==MsgWeyardVeilrestBucketHint);
 VeilrestWell();assert(!f[FLAG_VEILREST_WATER_DRAWN]);
 VeilrestLodgingTalk();assert(f[FLAG_VEILREST_BUCKET_BORROWED]&&!inn&&last==MsgWeyardVeilrestBorrowBucket);
 VeilrestLodgingTalk();assert(!inn&&last==MsgWeyardVeilrestWellHint);
 VeilrestWell();assert(f[FLAG_VEILREST_WATER_DRAWN]&&last==MsgWeyardVeilrestWaterDrawn);
 VeilrestWell();assert(last==MsgWeyardVeilrestBringWater);VeilrestLodgingTalk();assert(!inn);
 VeilrestKitchenTalk();assert(f[FLAG_VEILREST_WATER_DELIVERED]&&last==MsgWeyardVeilrestWaterThanks);
 VeilrestKitchenTalk();assert(last==MsgWeyardVeilrestKitchenAfter);VeilrestWell();assert(last==MsgWeyardVeilrestWellAfter);
 VeilrestLodgingTalk();VeilrestLodgingTalk();assert(inn==2&&!depth);return 0;}
''')
 def test_prompt_terminators(self):
  source=(ROOT/'games/tbs/text/en.po').read_text()
  for name in ('MsgWeyardGomaBridgeChoice','MsgWeyardVeilrestWaterChoice'):
   m=re.search(r'msgctxt "'+name+r'"\nmsgid "\d+"\nmsgstr "([^"\n]+)"',source)
   self.assertIsNotNone(m); self.assertTrue(m[1].endswith('{end_now}'))
 def test_inn_price(self):
  code=(ROOT/'games/tbs/src/shop/shop/inn.c').read_text();self.assertIn('if (innId == INN_VEILREST_REFUGE)\n    return 6;',code)
  self.assertEqual(code.count('|| innId == INN_VEILREST_REFUGE'),2)
if __name__=='__main__':unittest.main()
