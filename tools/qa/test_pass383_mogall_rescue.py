"""Exact-source engine doubles for the resource-free and alternate rescue paths."""
import re,unittest
from test_pass295_continuity import ROOT,SC,section,run_c
from test_pass358_mournhollow import viewer

class MogallRescue(unittest.TestCase):
 def test_rescue_transactions(self):
  body=section('mogall_forest.c','static void MogallForest_RescueSay(s32 message) {','static void MogallForest_CheckRescue(void) {')
  ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+)',body)))
  run_c('''#include <assert.h>
#include <string.h>
typedef int s32;
enum{ACTOR_PARTY_LEADER,ACTOR_THIRD_AREA_STRANDED_TRAVELER,ITEM_HERB};
#define PIXELS(x) ((x)*65536)
#define SPEAKER_WINDOW_ABOVE 0x4000
'''+ 'enum{'+','.join(ids)+'};\n'+'''
static int f[32],depth,herbs,no,removed,moved,updates,last,ash_updates;
static void Event_Start(void){assert(depth++==0);}static void Event_End(void){assert(depth--==1);}
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}static void GameFlag_Clear(int x){f[x]=0;}
static void Event_SetMessageId(int m){last=m;}
static void Event_ShowMessageAndWait(int a,int v){assert((a==(ACTOR_THIRD_AREA_STRANDED_TRAVELER|SPEAKER_WINDOW_ABOVE)||a==ACTOR_PARTY_LEADER)&&!v);}
static void FieldMessage_Show(int m,int v){assert(v==1);last=m;}
static void Event_OpenMessage(int a,int v){assert(a==ACTOR_THIRD_AREA_STRANDED_TRAVELER&&!v);}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v);return no;}
static int PartyInventory_FindMember(int i){assert(i==ITEM_HERB);return herbs?0:-1;}
static void PartyInventory_Remove(int i){assert(i==ITEM_HERB&&herbs);herbs--;removed++;}
static void Actor_SetSpeed(int a,int v,int w){assert((a==ACTOR_THIRD_AREA_STRANDED_TRAVELER||a==ACTOR_PARTY_LEADER)&&v&&w);}
static void Actor_WalkToAndWait(int a,int x,int z){if(a==ACTOR_PARTY_LEADER){assert(x==136&&z==472);return;}assert(a==ACTOR_THIRD_AREA_STRANDED_TRAVELER&&x&&z);moved++;}
static void MogallForest_UpdateRescue(void){updates++;}
static void MogallForest_UpdateAshEscort(void){ash_updates++;assert(f[FLAG_WEYARD_MOGALL_ESCORT_DONE]&&!f[FLAG_WEYARD_MOGALL_ESCORT_PENDING]);}
static void MapGrid_SetMetatileBehaviorAt(int l,int x,int z,int v){assert(!l&&x==PIXELS(168)&&z==PIXELS(456)&&!v);}
'''+body+'''
int main(void){
 MogallForest_TalkRescue();MogallForest_FindSplint();MogallForest_PlyRescue();assert(!depth&&!updates&&!removed&&!moved);
 for(int route=0;route<3;route++){
 memset(f,0,sizeof(f));updates=removed=moved=ash_updates=0;herbs=route==1?2:0;no=1;
 f[FLAG_WEYARD_MOGALL_RESCUE_PENDING]=1;
 MogallForest_TalkRescue();assert(last==MsgWeyardMogallRescueHint&&!removed&&!updates);
 if(route==0){MogallForest_FindSplint();assert(f[FLAG_WEYARD_MOGALL_SPLINT_FOUND]);MogallForest_FindSplint();MogallForest_TalkRescue();}
 if(route==1){no=0;MogallForest_TalkRescue();assert(herbs==1&&removed==1);}
 if(route==2){MogallForest_PlyRescue();}
 assert(!f[FLAG_WEYARD_MOGALL_RESCUE_PENDING]&&f[FLAG_WEYARD_MOGALL_RESCUE_DONE]);
 MogallForest_TalkRescue();MogallForest_FindSplint();MogallForest_PlyRescue();assert(updates==1&&moved==1&&removed==(route==1)&&!depth);
 assert(f[FLAG_WEYARD_MOGALL_ESCORT_PENDING]&&!f[FLAG_WEYARD_MOGALL_ESCORT_DONE]);
 MogallForest_CheckEscort();assert(last==MsgWeyardMogallEscortExit&&f[FLAG_WEYARD_MOGALL_ESCORT_PENDING]);
 f[FLAG_WEYARD_MOGALL_RECORD_PENDING]=1;MogallForest_EscortTraveler();
 assert(last==MsgWeyardMogallEscortRecord&&f[FLAG_WEYARD_MOGALL_ESCORT_PENDING]&&!f[FLAG_WEYARD_MOGALL_ESCORT_DONE]&&moved==1&&updates==1&&!ash_updates);
 f[FLAG_WEYARD_MOGALL_RECORD_PENDING]=0;MogallForest_EscortTraveler();
 assert(last==MsgWeyardMogallEscortDepart&&!f[FLAG_WEYARD_MOGALL_ESCORT_PENDING]&&f[FLAG_WEYARD_MOGALL_ESCORT_DONE]&&updates==2&&moved==2&&ash_updates==1);
 MogallForest_EscortTraveler();assert(updates==2&&moved==2&&ash_updates==1&&!depth);
 }return 0;}
''')
 def test_geometry_and_order(self):
  p=viewer.Project(ROOT);d=p.load(72);self.assertEqual(d['scenes'],['MogallForestKillerApe'])
  for x,y in [(6,28),(7,28),(7,29),(6,29),(8,29),(10,28),(9,28)]:self.assertEqual(d['cells'][y*128+x][1],0)
  t=(SC/'mogall_forest.c').read_text().split('struct Trigger gMogallForestKillerApe_Triggers[] = {')[1]
  self.assertLess(t.index('TRIGGER_STEP, 13, IF_FLAG_SET(FLAG_WEYARD_MOGALL_RESCUE_PENDING)'),t.index('TRIGGER_EXIT, 13, CONDITION_ALWAYS'))
  self.assertLess(t.index('TRIGGER_STEP, 13, IF_FLAG_SET(FLAG_WEYARD_MOGALL_ESCORT_PENDING)'),t.index('TRIGGER_EXIT, 13, CONDITION_ALWAYS'))
  self.assertIn('EXAMINE_TRIGGER(EXAMINE_SILENT), 56',t);self.assertIn('PSYNERGY_ON_ACTOR(ABILITY_PLY)',t)
  self.assertIn('{FLAG_WEYARD_MOGALL_RECORD_READ, FLAG_WEYARD_MOGALL_RESCUE_DONE, FLAG_WEYARD_SARAH_RESCUE_SHARED,',(SC/'../field/story_scenes.c').read_text())
  for file in ('tolbi.c','lalivero.c'):
   text=(SC/file).read_text();i=text.index('MsgWeyardMogallRescueSarahIsaac');self.assertIn('FLAG_WEYARD_MOGALL_RESCUE_DONE',text[i-130:i]);self.assertIn('FLAG_WEYARD_SARAH_RESCUE_SHARED',text[i:i+500]);self.assertIn('FLAG_WEYARD_SARAH_RESCUE_SHARED',text[i-200:i])
if __name__=='__main__':unittest.main()
