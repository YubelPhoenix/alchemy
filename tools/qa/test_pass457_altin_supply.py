"""Exercise exact-source relief-route battle gates, request rollback and earned filing."""
import unittest
from test_pass295_continuity import section, run_c, SC, ROOT

class AltinSupply(unittest.TestCase):
 def test_exact_source(self):
  funcs=section('altin_peak.c','enum {\n  ACTOR_WEST_EXIT_ROOM_BOULDER = ACTOR_FIRST_PLACED,','/// The rooms\' actors')
  run_c('''#include <assert.h>
#include <stdint.h>
#include <string.h>
typedef intptr_t s32;typedef short s16;
static char SceneId_AltinPeakWestExit;
enum{FLAG_WEYARD_ALTIN_SUPPLY_PENDING,FLAG_WEYARD_ALTIN_SUPPLY_CLEARED,FLAG_KALAY_REACHED,FLAG_COLOSSO_OVER,FLAG_WEYARD_ALTIN_SUPPLY_FIGHT,FLAG_KEEP_PARTY_POSITION,FLAG_LINK_BATTLE,FLAG_WEYARD_MOGALL_FREIGHT_HEARD};
enum{ENTRANCE_AFTER_SUPPLY=95,ACTOR_SYSTEM_MAP=8,ENCOUNTER_ZONE_ALTIN_SUPPLY_GUARD=123,FORMATION_ALTIN_SUPPLY_GUARD=411,BATTLE_TYPE_SCRIPTED=1,MsgWeyardAltinSupplyDocket,MsgWeyardAltinSupplyThreat,MsgWeyardAltinFreightRecall,MsgWeyardAltinSupplyPrepare,MsgWeyardAltinSupplyWithdraw,MsgWeyardAltinReliefChief,ACTOR_PARTY_LEADER,ACTOR_FIRST_PLACED=8};
static int flags[8],recalls,valid,requests,starts,ends,after,defeat,btype,refuse,retreats,positions[16],faces,chiefLines,last;
static struct{int entrance,sequenceResult;s16 special,battleMusic;}gSaveBlock;
static struct{int encounter,mode;}field,*gFieldWork=&field;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void Event_Start(void){starts++;}static void Event_End(void){ends++;}
static void Event_SetMessageId(int m){last=m;assert(m==MsgWeyardAltinReliefChief||m==MsgWeyardAltinSupplyDocket||m==MsgWeyardAltinSupplyThreat||m==MsgWeyardAltinFreightRecall||m==MsgWeyardAltinSupplyPrepare||m==MsgWeyardAltinSupplyWithdraw);if(m==MsgWeyardAltinFreightRecall)recalls++;}
#define SPEAKER_WINDOW_BELOW 0x8000
#define SPEAKER_PORTRAIT_RIGHT 0x2000
#define SPEAKER_PORTRAIT_LEFT 0x1000
static void Event_ShowMessageAndWait(int a,int f){assert(!f);a&=0xfff;if(last==MsgWeyardAltinReliefChief){assert(a==11);chiefLines++;}else assert(a==ACTOR_PARTY_LEADER);}
static void Event_OpenMessage(int a,int f){assert((a&0xfff)==ACTOR_PARTY_LEADER&&!f);}
static int Event_AskYesNoWithActorAnimation(int a,int f){assert(a==ACTOR_PARTY_LEADER&&!f);return refuse;}
#define PIXELS(x) ((x)*65536)
static int Actor_GetById(int a){assert(a>=11&&a<=13);return 1;}
static void Actor_SetPosition(int a,int x,int z){assert(a>=11&&a<=13);positions[a]=x;assert((x==PIXELS(-64)&&z==PIXELS(-64))||(x==PIXELS(168)&&z==PIXELS(120))||(x==PIXELS(232)&&z==PIXELS(120))||(x==PIXELS(264)&&z==PIXELS(120)));}
static void Actor_FaceActor(int a,int b,int c){assert(!c&&a!=b);faces++;}
static void FieldCamera_MoveWithinMapBounds(int x,int y,int z,int glide){assert(x==PIXELS(184)&&!y&&z==PIXELS(120)&&!glide);}
static void FieldCamera_FollowActor(int a,int v){assert(a==ACTOR_PARTY_LEADER&&v==1);}
static void Event_WaitFrames(int n){assert(n==12);}
static void Actor_SetSpeed(int a,int s,int t){assert(a==ACTOR_PARTY_LEADER&&s==PIXELS(1)&&t==PIXELS(1)/2);}
static void Actor_WalkToAndWait(int a,int x,int z){assert(a==ACTOR_PARTY_LEADER&&((x==73&&z==190)||(x==64&&z==176)||(x==72&&z==160)||(x==104&&z==136)||(x==120&&z==120)));retreats++;}
static void Field_RequestBattleFromEncounterTable(int z,int i){assert(z==123&&!i);requests++;field.encounter=valid?411:44;gSaveBlock.special=99;gSaveBlock.battleMusic=99;}
static void Event_SetAfterBattleDestination(s32 s,int e){assert(s==(s32)&SceneId_AltinPeakWestExit&&e==95);after++;}
static void Event_SetDefeatDestination(int s,int e){assert(s==-1&&e==-1);defeat++;}
static void Battle_SetType(int t){assert(t==1);btype++;}
'''+funcs+'''
int main(void){for(int bits=0;bits<64;bits++)for(int e=0;e<2;e++)for(int r=-1;r<5;r++){
for(int j=0;j<6;j++){flags[j]=(bits>>j)&1;}gSaveBlock.entrance=e?95:4;gSaveBlock.sequenceResult=r;
int active=flags[0]&&!flags[1]&&!flags[2]&&!flags[3];assert(!!AltinPeak_SupplyActive()==active);assert(!!AltinPeak_SupplyVictory()==(active&&flags[4]&&!flags[5]&&e&&r==3));}
memset(flags,0,sizeof(flags));field.mode=ACTOR_SYSTEM_MAP;gSaveBlock.special=12;gSaveBlock.battleMusic=15;gSaveBlock.sequenceResult=3;
AltinPeak_ChallengeSupplyGuard();assert(!requests);flags[0]=1;AltinPeak_ChallengeSupplyGuard();assert(requests==1&&!field.encounter&&!flags[4]&&gSaveBlock.special==12&&gSaveBlock.battleMusic==15&&!after&&!recalls&&chiefLines==1&&faces==4&&positions[11]==PIXELS(-64)&&positions[12]==PIXELS(-64)&&positions[13]==PIXELS(-64));
refuse=1;AltinPeak_ChallengeSupplyGuard();assert(requests==1&&retreats==14&&flags[0]&&!flags[4]&&!flags[1]&&!field.encounter&&starts==ends&&chiefLines==2&&positions[11]==PIXELS(-64));refuse=0;
valid=1;flags[FLAG_WEYARD_MOGALL_FREIGHT_HEARD]=1;AltinPeak_ChallengeSupplyGuard();assert(requests==2&&field.encounter==411&&flags[4]&&gSaveBlock.sequenceResult==0&&after==1&&defeat==1&&btype==1&&starts==ends&&recalls==1&&chiefLines==3&&positions[11]==PIXELS(168)&&positions[12]==PIXELS(232)&&positions[13]==PIXELS(264));AltinPeak_ChallengeSupplyGuard();assert(requests==2);return 0;}
''')
 def test_filing_and_route(self):
  t=(SC/'altin_peak.c').read_text();k=(SC/'kalay.c').read_text();self.assertIn('if (AltinPeak_RemnantsVictory())',t);self.assertIn('GameFlag_Set(FLAG_WEYARD_ALTIN_SUPPLY_PENDING)',t);self.assertIn('GameFlag_Clear(FLAG_WEYARD_ALTIN_SUPPLY_PENDING)',t);self.assertIn('TRIGGER_STEP, 4, IF_FLAG_SET(FLAG_WEYARD_ALTIN_SUPPLY_PENDING)',t);self.assertIn('TRIGGER_EXIT, 4, FLAG_WEYARD_ALTIN_SUPPLY_PENDING, ALTIN_PEAK_WEST_EXIT_TO_WORLD_MAP',t);self.assertIn('FLAG_WEYARD_ALTIN_SUPPLY_CLEARED) &&\n      !GameFlag_Get(FLAG_WEYARD_ALTIN_SUPPLY_FILED)',k)

 def test_hired_thief_formation(self):
  formations=(ROOT/'games/tbs/src/battle/formations.c').read_text()
  self.assertIn('.memberIds = {ENEMY_ROW_ALTIN_HIRED_THIEF, ENEMY_ROW_ALTIN_THIEF_CHIEF},\n        .minimumCounts = {2, 1},\n        .maximumCounts = {2, 1}',formations)
  self.assertIn('.memberIds = {22, 110, 112}', formations)
  enemies=(ROOT/'games/tbs/src/game/enemies.c').read_text()
  self.assertIn('Row 179: Aja\'s Altin hired thief',enemies)
  self.assertIn('Row 180: paid crew leader',enemies)
  po=(ROOT/'games/tbs/text/en.po').read_text()
  # Check the actual ambush message, not obsolete prose in an unrelated entry.
  threat=po.split('msgctxt "MsgWeyardAltinSupplyThreat"',1)[1].split('\n\n',1)[0]
  self.assertIn('Thieves!',threat)
  self.assertIn('cargo.',threat)
  self.assertNotIn('Monsters are blocking\\nthe way out. No relief',po)
