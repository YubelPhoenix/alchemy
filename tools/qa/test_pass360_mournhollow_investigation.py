"""Exact-source state transitions, not native acceptance."""
import re,unittest
from test_pass295_continuity import section,run_c,SC
class Investigation(unittest.TestCase):
 def test_investigation(self):
  code=section('gaol.c','static void ClerkHomeTalk(void) {','static const struct SceneEntrance clerkhomeEntrances')+section('gaol.c','static void WorkshopTalk(void) {','static const struct SceneEntrance workshopEntrances')+section('gaol.c','static void MournhollowMemorial(void) {','static const struct SceneEntrance MournhollowRecordsEntrances')
  ids=sorted(set(re.findall(r'(?:FLAG_(?:MOURNHOLLOW|OSSUARY)_\w+|MsgWeyard\w+)',code)))
  run_c('''#include <assert.h>
#include <string.h>
enum{ACTOR_PARTY_LEADER,ACTOR_FIRST_PLACED,ITEM_SMOKE_BOMB,ITEM_HARD_NUT};
'''+ 'enum{'+','.join(ids)+'};\n'+'''
static int f[256],depth,choice,asks,full,adds,attempts,last,deduction,deduction1,deduction2;
static void Event_Start(void){assert(depth++==0);}static void Event_End(void){assert(depth--==1);}
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void FieldMessage_Show(int m,int v){assert(v==1);last=m;}
static void BlackmereSay(int a,int m){assert(a==0||a==1);last=m;}
static void Event_SetMessageId(int m){last=m;}static void Event_OpenMessage(int a,int v){assert((a==0||a==1)&&!v);}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(a==0&&!v);if(deduction){if(last==MsgWeyardMournhollowCompareCargo)return deduction1;if(last==MsgWeyardMournhollowCompareFate)return deduction2;assert(0);}asks++;return choice;}
static int PartyInventory_Add(int i){assert(i==ITEM_SMOKE_BOMB);attempts++;if(full)return -1;adds++;return 0;}
static void Read(int flag,int msg){Event_Start();FieldMessage_Show(msg,1);GameFlag_Set(flag);Event_End();}
'''+code+'''
int main(void){
for(int mask=0;mask<16;mask++){
 memset(f,0,sizeof(f));asks=adds=attempts=depth=0;
 if(mask&1)ReadMournhollowRecords();
 if(mask&2)Read(FLAG_MOURNHOLLOW_COTTAGE_READ,0);
 if(mask&4)Read(FLAG_MOURNHOLLOW_HOME_READ,0);
 if(mask&8)Read(FLAG_MOURNHOLLOW_PROVISIONER_READ,0);
 deduction=1;deduction1=1;deduction2=1;MournhollowMemorial();assert(!f[FLAG_MOURNHOLLOW_RECONSTRUCTED]);
 if(mask==15)assert(last==MsgWeyardMournhollowCargoReview);
 deduction1=0;deduction2=0;MournhollowMemorial();assert(!f[FLAG_MOURNHOLLOW_RECONSTRUCTED]);
 if(mask==15)assert(last==MsgWeyardMournhollowFateReview);
 deduction1=0;deduction2=1;MournhollowMemorial();assert(f[FLAG_MOURNHOLLOW_RECONSTRUCTED]==(mask==15));
 deduction=0;
 choice=1;ClerkHomeTalk();assert(asks==(mask==15));assert(!f[FLAG_MOURNHOLLOW_CLERK_COMPARED]);WorkshopTalk();assert(!attempts);
 choice=0;ClerkHomeTalk();assert(f[FLAG_MOURNHOLLOW_CLERK_COMPARED]==(mask==15));
 full=1;WorkshopTalk();assert(attempts==(mask==15)&&!adds&&!f[FLAG_MOURNHOLLOW_WORKSHOP_REWARD]);
 full=0;WorkshopTalk();WorkshopTalk();assert(adds==(mask==15)&&f[FLAG_MOURNHOLLOW_WORKSHOP_REWARD]==(mask==15));
 if(mask==15){int a=asks;ClerkHomeTalk();assert(asks==a);MournhollowMemorial();assert(last==MsgWeyardMournhollowMemorialRepeat);}
 assert(!depth);
}return 0;}
''')
 def test_relay_independent(self):
  for file in ('kalay.c','lalivero.c'):
   s=(SC/file).read_text();self.assertIn('GameFlag_Get(FLAG_MOURNHOLLOW_CLERK_COMPARED) &&\n      !GameFlag_Get(FLAG_WEYARD_SARAH_MOURNHOLLOW_SHARED)',s);self.assertEqual(s.count('GameFlag_Set(FLAG_WEYARD_SARAH_MOURNHOLLOW_SHARED)'),1)
if __name__=='__main__':unittest.main()
