"""Veilrest water quest, reciprocal eastern doors and native inn delegation.
These are exact-source host tests, not emulator acceptance."""
import re,unittest
from test_pass295_continuity import ROOT,SC,section,run_c
from test_pass358_mournhollow import reachable,adjacent,viewer

class Pass382Veilrest(unittest.TestCase):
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
  for name in ('MsgGomaAsk','MsgWeyardVeilrestWaterChoice'):
   m=re.search(r'msgctxt "'+name+r'"\nmsgid "\d+"\nmsgstr "([^"\n]+)"',source)
   self.assertIsNotNone(m); self.assertTrue(m[1].endswith('{end_now}'))
 def test_inn_price(self):
  code=(ROOT/'games/tbs/src/shop/shop/inn.c').read_text();self.assertIn('if (innId == INN_VEILREST_REFUGE)\n    return 6;',code)
  self.assertEqual(code.count('|| innId == INN_VEILREST_REFUGE'),2)
if __name__=='__main__':unittest.main()
