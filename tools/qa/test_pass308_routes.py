"""Exact-source engine-double checks. Not a substitute for mGBA acceptance."""
import re,unittest
from test_pass295_continuity import section,run_c

class Pass308(unittest.TestCase):
 def test_depot_evidence(self):
  code=section('gaol.c','static void DepotLedger','static const struct ActorTemplate depotActors')
  msgs=sorted(set(re.findall(r'MsgWeyard\w+',code)))
  run_c('''#include <assert.h>
enum{FLAG_BLACKMERE_DEPOT_LEDGER,FLAG_BLACKMERE_ACCOUNT_RECORDED,FLAG_BLACKMERE_DEPOT_COMPARED};
enum{ACTOR_PARTY_LEADER,ACTOR_FIRST_PLACED};
static int f[3],msg,sets,starts,ends,dialogues;
static int GameFlag_Get(int a){return f[a];}
static void GameFlag_Set(int a){f[a]=1;sets++;}
static void Event_Start(void){starts++;}
static void Event_End(void){ends++;}
static void BlackmereSay(int a,int m){assert(a==ACTOR_FIRST_PLACED||a==ACTOR_PARTY_LEADER);msg=m;dialogues++;}
static void Read(int a,int m){msg=m;GameFlag_Set(a);}
'''+ 'enum{'+','.join(msgs)+'};\n'+code+'''
int main(void){for(int order=0;order<2;order++){
 f[0]=f[1]=f[2]=sets=starts=ends=dialogues=0;
 DepotClerk();assert(!f[2]&&msg==MsgWeyardBlackmereDepotClerk);
 if(order)f[1]=1;else DepotLedger();
 DepotClerk();assert(!f[2]&&msg==MsgWeyardBlackmereDepotClerk);
 if(order)DepotLedger();else f[1]=1;
 DepotClerk();assert(f[2]&&msg==MsgWeyardBlackmereDepotReply);
 int before=sets;DepotClerk();assert(sets==before&&msg==MsgWeyardBlackmereDepotRepeat&&starts==ends);
 }return 0;}
''')
 def test_trail_victory_gate(self):
  body=section('lamakan_desert.c','static void LamakanDesert_TrailBattleReturn','s32 LamakanDesert_Initialize')
  fs=['FLAG_WEYARD_LAMAKAN_TRAIL_FIGHT','FLAG_WEYARD_LAMAKAN_TRAIL_GUARD','FLAG_WEYARD_LAMAKAN_SURVEY_PENDING','FLAG_WEYARD_LAMAKAN_SURVEY_FOUND','FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED','FLAG_KEEP_PARTY_POSITION']
  run_c('''#include <assert.h>
enum{'''+','.join(fs)+'''};
enum{LAMAKAN_CAVE_AFTER_TRAIL_GUARD=97};
static int f[6];static struct{int entrance,sequenceResult;}gSaveBlock;
static int GameFlag_Get(int a){return f[a];}
static void GameFlag_Clear(int a){f[a]=0;}
'''+body+'''
int main(void){for(int bits=0;bits<64;bits++)for(int entry=0;entry<2;entry++)for(int result=-1;result<4;result++){
 for(int i=0;i<6;i++)f[i]=(bits>>i)&1;
 gSaveBlock.entrance=entry?97:3;gSaveBlock.sequenceResult=result;
 LamakanDesert_TrailBattleReturn();assert(!f[0]);
 assert(f[1]==(((bits>>1)&1)&&!(bits==15&&entry&&result==2)));
 for(int i=2;i<6;i++)assert(f[i]==((bits>>i)&1));
 }return 0;}
''')
 def test_trail_battle_request_and_legacy(self):
  body=section('lamakan_desert.c','static void LamakanDesert_RecordSurvey(void) {','/// Lamakan Desert, step trigger 9')
  run_c('''#include <assert.h>
#include <stdint.h>
typedef intptr_t s32;typedef short s16;
static char SceneId_LamakanDesertCave;
enum{FLAG_WEYARD_LAMAKAN_SURVEY_PENDING,FLAG_WEYARD_LAMAKAN_SURVEY_FOUND,FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED,FLAG_WEYARD_LAMAKAN_TRAIL_GUARD,FLAG_WEYARD_LAMAKAN_TRAIL_FIGHT,FLAG_LINK_BATTLE};
enum{ACTOR_SYSTEM_MAP=0,ACTOR_PARTY_LEADER=0,MsgWeyardLamakanTrailGuard=1,MsgWeyardLamakanSurveyTracks=2,MsgWeyardLamakanUpperTraceHint=3,ENCOUNTER_ZONE_LAMAKAN_TRAIL_GUARD=113,FORMATION_LAMAKAN_TRAIL_GUARD=399,LAMAKAN_CAVE_AFTER_TRAIL_GUARD=97,BATTLE_TYPE_SCRIPTED=1};
static int f[6],msg,req,starts,ends,ok,after,defeat,type,marker,hint;
static struct FieldMock{int encounter,mode;}field;static struct FieldMock*gFieldWork=&field;
static struct{s32 sceneId;int special,battleMusic,sequenceResult;}gSaveBlock;
static int GameFlag_Get(int a){return f[a];}
static void GameFlag_Set(int a){f[a]=1;}
static void Event_Start(void){starts++;}
static void Event_End(void){ends++;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int v){assert(!a&&!v);}
static void Field_RequestBattleFromEncounterTable(int zone,int slot){assert(zone==113&&!slot);req++;field.encounter=ok?399:0;gSaveBlock.special=5;gSaveBlock.battleMusic=9;}
static void Event_SetAfterBattleDestination(s32 s,int e){assert(s==(s32)&SceneId_LamakanDesertCave&&e==97);after++;}
static void Event_SetDefeatDestination(int s,int e){assert(s==-1&&e==-1);defeat++;}
static void Battle_SetType(int a){assert(a==1);type++;}
static int LamakanDesert_UpperTracePending(void){return f[2];}
static void FieldMessage_Show(int m,int v){assert(m==MsgWeyardLamakanUpperTraceHint&&v==1);hint++;}
static void LamakanDesert_UpdateSurveyMarker(void){marker++;}
'''+body+'''
int main(void){gSaveBlock.sceneId=(s32)&SceneId_LamakanDesertCave;
 for(int fresh=0;fresh<2;fresh++)for(int accepted=0;accepted<2;accepted++)for(int busy=0;busy<2;busy++){
 f[0]=f[1]=1;f[2]=f[4]=f[5]=0;f[3]=fresh;ok=accepted;field.encounter=busy;field.mode=0;gSaveBlock.special=17;gSaveBlock.battleMusic=18;msg=req=starts=ends=after=defeat=type=marker=hint=0;
 LamakanDesert_RecordSurvey();assert(starts==ends&&hint==!fresh);
 if(!fresh){assert(f[2]&&marker==1&&!req);}
 else if(busy){assert(!f[2]&&!req&&!starts);}
 else {assert(!f[2]&&req==1&&f[4]==accepted&&after==accepted&&defeat==accepted&&type==accepted);
  if(!accepted)assert(!field.encounter&&gSaveBlock.special==17&&gSaveBlock.battleMusic==18);
 }
 }return 0;}
'''.replace('typeof(field)*gFieldWork','__typeof__(field)*gFieldWork'))
if __name__=='__main__':unittest.main()
