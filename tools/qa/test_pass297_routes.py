"""Pass 297 exact-source host route tests; no gameplay claim."""
import re, unittest
from test_pass295_continuity import section, run_c, SC

class Pass297(unittest.TestCase):
 def test_ash_gate_request_and_victory(self):
  source=(SC/'suhalla_gate.c').read_text()
  talk=section('suhalla_gate.c','static void SuhallaGate_TalkToAshJenna(void) {','/// Back from Ash Jenna')
  end=section('suhalla_gate.c','  if (gSaveBlock.entrance != 0 ||','/// Suhalla Gate\'s second scene')
  msgs=sorted(set(re.findall(r'Msg\w+',talk+end)))
  run_c('''#include <assert.h>
#include <stdint.h>
#include <string.h>
typedef intptr_t s32;typedef short s16;
enum{FLAG_DARK_ASH_GATE_PENDING,FLAG_DARK_ASH_GATE_FOUGHT,FLAG_LINK_BATTLE,FLAG_SUHALLA_GATE_ATTACK_SEEN,FLAG_DARK_FINALE_DONE,FLAG_WEYARD_KOLIMA_ROAD_WARNING_SHARED,FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED,FLAG_KEEP_PARTY_POSITION,FLAG_WEYARD_ASH_TESTIMONY_REPORTED};
enum{ACTOR_PARTY_LEADER,ACTOR_ASH_JENNA,ACTOR_SYSTEM_MAP=8,ENCOUNTER_ZONE_SCRIPTED_MIA_MENARDI=105,BATTLE_TYPE_SCRIPTED=1};
#define SCENE_TRANSITION(a,b) 17
#define PIXELS(a) (a)
#define SPEAKER_WINDOW_BOTTOM_BAND 0x100
#define SPEAKER_PORTRAIT_LEFT 0x200
static void FieldCamera_MoveWithinMapBounds(int x,int y,int z,int speed){assert((x==176&&z==428)||(x==168&&z==448));assert(y==-1&&speed==1);}
static void FieldCamera_WaitForArrival(void){}
static char SceneId_SuhallaGateCheckpoint;
static int f[10],starts,ends,guard_calls,request_ok,requests,after,defeat,btype,warps,logbuf[20],count,msg;
static struct{int mode,encounter,transition;}field,*gFieldWork=&field;
static struct{int sequenceResult,entrance;s16 special,battleMusic;}gSaveBlock;
static int GameFlag_Get(int flag){return f[flag];}static void GameFlag_Set(int flag){f[flag]=1;}
static void SuhallaGate_IodemQuestionsGuards(void){guard_calls++;}
static void Event_Start(void){starts++;}static void Event_End(void){ends++;}
static void Event_SetMessageId(int m){msg=m;}
static void SuhallaGate_AshJennaSays(void){logbuf[count++]=msg;}
static void Event_ShowMessageThenWait(int a,int b,int c){(void)a;(void)b;(void)c;logbuf[count++]=msg;}
static void Field_RequestBattleFromEncounterTable(int z,int s){assert(z==105&&s==5);requests++;field.encounter=request_ok?387:44;gSaveBlock.special=99;gSaveBlock.battleMusic=99;}
static void Event_SetAfterBattleDestination(s32 s,int e){assert(s==(s32)&SceneId_SuhallaGateCheckpoint&&e==0);after++;}
static void Event_SetDefeatDestination(int s,int e){assert(s==-1&&e==-1);defeat++;}
static void Battle_SetType(int t){assert(t==1);btype++;}
static void AshWarp_Out(int a){assert(a==ACTOR_ASH_JENNA);warps++;}
static void Actor_SetPosition(int a,int x,int z){assert(a==ACTOR_ASH_JENNA&&!x&&!z);}
static void FieldCamera_MoveTo(int a,int b,int c,int d){assert(a==-1&&b==-1&&c==-1&&!d);}
'''+ 'enum{'+','.join(msgs)+'};\n'+talk+'\nstatic void aftermath(void){\n'+end+'''
int main(void){
for(int p=0;p<2;p++)for(int done=0;done<2;done++)for(int link=0;link<2;link++)for(int mode=0;mode<2;mode++)for(int enc=0;enc<2;enc++)for(int seen=0;seen<2;seen++)for(int ok=0;ok<2;ok++)for(int clues=0;clues<8;clues++){
 memset(f,0,sizeof(f)); f[FLAG_DARK_FINALE_DONE]=clues&1;f[FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED]=!!(clues&2);f[FLAG_WEYARD_ASH_TESTIMONY_REPORTED]=!!(clues&4); f[FLAG_DARK_ASH_GATE_PENDING]=p;f[FLAG_DARK_ASH_GATE_FOUGHT]=done;f[FLAG_LINK_BATTLE]=link;f[FLAG_SUHALLA_GATE_ATTACK_SEEN]=seen;
 field.mode=mode?8:0;field.encounter=enc;field.transition=0;gSaveBlock.special=12;gSaveBlock.battleMusic=15;gSaveBlock.sequenceResult=9;
 starts=ends=guard_calls=requests=after=defeat=btype=count=0;request_ok=ok;SuhallaGate_TalkToAshJenna();
 int valid=!p&&!done&&!link&&mode&&!enc,call=valid&&seen,accepted=call&&ok;
 assert(guard_calls==valid*!seen&&requests==call&&after==accepted&&defeat==accepted&&btype==accepted&&starts==ends&&starts==call);
 int finale=!!(clues&1),survey=!!(clues&2),testimony=!!(clues&4);
 assert(count==call*(3+2*finale+2*finale*survey+2*testimony));
 if(call&&testimony)assert(logbuf[count-2]==MsgWeyardAshGateTestimonyIsaac&&logbuf[count-1]==MsgWeyardAshGateTestimonyReply);
 if(call&&finale&&survey)assert(logbuf[5]==MsgWeyardAshGateSurveyIsaac&&logbuf[6]==MsgWeyardAshGateSurveyReply);
 assert(f[FLAG_DARK_ASH_GATE_PENDING]==(p||accepted));assert(f[FLAG_DARK_ASH_GATE_FOUGHT]==done);
 assert(gSaveBlock.sequenceResult==(accepted?0:9));assert(field.encounter==(accepted?387:enc));assert(gSaveBlock.special==(accepted?99:12)&&gSaveBlock.battleMusic==(accepted?99:15));
}
int results[]={-1,0,1,999};for(int r=0;r<4;r++)for(int warning=0;warning<2;warning++)for(int keep=0;keep<2;keep++)for(int entrance=0;entrance<2;entrance++){
 memset(f,0,sizeof(f));f[FLAG_WEYARD_KOLIMA_ROAD_WARNING_SHARED]=warning;f[FLAG_KEEP_PARTY_POSITION]=keep;gSaveBlock.entrance=entrance;gSaveBlock.sequenceResult=results[r];count=warps=ends=0;aftermath();int win=results[r]==1&&!keep&&!entrance;
 assert(f[FLAG_DARK_ASH_GATE_FOUGHT]==win&&warps==win&&ends==1&&count==win*(1+2*warning));
 if(win){assert(logbuf[0]==MsgDarkAshGateBeaten);if(warning)assert(logbuf[1]==MsgWeyardAshGatePublicWarning&&logbuf[2]==MsgWeyardAshGatePublicReply);}
}
return 0;}
''')
 def test_gaol_talk_and_northroad_mind_read(self):
  s=(SC/'gaol.c').read_text()
  for name in ('IntakeWitness','WardWitness'):
   self.assertIn('{TRIGGER_TALK,ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT('+name+')}',s)
   self.assertIn('{EXAMINE_TRIGGER(EXAMINE_SILENT),51,CONDITION_ALWAYS,EVENT('+name+')}',s)
  s=(SC/'northroad_services.inc').read_text()
  # First matching trigger wins; default fallback must be last.
  pattern=r'PSYNERGY_ON_ACTOR\(ABILITY_MIND_READ\), NORTHROAD_SHELTERED_GUEST, (.*?), MSGNO\((\w+)\)'
  self.assertEqual(re.findall(pattern,s),[('IF_FLAG_SET(FLAG_WEYARD_NORTHROAD_ROAD_PACKS)','MsgWeyardNorthroadGuestPacksMind'),('IF_FLAG_SET(FLAG_WEYARD_NORTHROAD_DECIDED)','MsgWeyardNorthroadGuestReserveMind'),('CONDITION_ALWAYS','MsgWeyardNorthroadGuestThought')])

if __name__=='__main__':unittest.main()
