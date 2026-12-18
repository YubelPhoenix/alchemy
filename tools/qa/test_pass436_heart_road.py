"""Exact-source engine-double test for the new desert encounter and warning."""
import re
import unittest
from test_pass295_continuity import section, run_c, SC


class HeartRoad(unittest.TestCase):
    def test_choice_and_gate_report(self):
        contact = section('suhalla_desert.c', 'static void SuhallaDesert_HeartRoadContact(void) {', 'static void SuhallaDesert_IodemAsksWhetherToPressOn(void) {')
        gate = section('suhalla_gate.c', '  // The desert warning is voluntary', '  if (GameFlag_Get(FLAG_WEYARD_GONDOWAN_DISPATCH_SENT)) {')
        flags = sorted(set(re.findall(r'FLAG_\w+', contact + gate)))
        messages = sorted(set(re.findall(r'MsgWeyard\w+', contact + gate)))
        run_c('''#include <assert.h>
#include <stdint.h>
#include <string.h>
typedef intptr_t s32;
static char SceneId_SuhallaDesertSouth;
static struct {s32 sceneId;} gSaveBlock;
enum{ACTOR_DESERT_HEART,ACTOR_IODEM,ACTOR_PARTY_LEADER,ACTOR_WEST_GUARD};
'''+'enum{'+','.join(flags)+'};\nenum{'+','.join(messages)+'};\n'+'''
static int flags[8],present,answer,offers,message,n,logbuf[16],actors[16];
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static int Actor_GetById(int a){assert(a==ACTOR_DESERT_HEART);return present;}
static void Actor_FaceActor(int a,int b,int w){(void)a;(void)b;(void)w;}
static void Event_SetMessageId(int m){message=m;}
static void Event_ShowMessageThenWait(int a,int f,int w){assert(!f);(void)w;logbuf[n]=message;actors[n++]=a;}
static void Event_ShowMessageAndWait(int a,int f){Event_ShowMessageThenWait(a,f,0);}
static void FieldMessage_ShowAtActor(int a,int f){Event_ShowMessageThenWait(a,f,0);}
static void SuhallaDesert_HeartSays(int framing){assert(!framing);Event_ShowMessageThenWait(ACTOR_DESERT_HEART,0,20);}
static int Event_AskYesNoWithActorAnimation(int a,int f){assert(a==ACTOR_PARTY_LEADER&&!f);offers++;return answer;}
'''+contact+'\nstatic void report(void){\n'+gate+'''}
int main(void){
for(int rightscene=0;rightscene<2;rightscene++)for(int colosso=0;colosso<2;colosso++)for(int beaten=0;beaten<2;beaten++)for(int contact=0;contact<2;contact++)for(int actor=0;actor<2;actor++)for(int no=0;no<2;no++){
 memset(flags,0,sizeof(flags));n=offers=0;present=actor;answer=no;gSaveBlock.sceneId=rightscene?(s32)&SceneId_SuhallaDesertSouth:0;
 flags[FLAG_COLOSSO_OVER]=colosso;flags[FLAG_DARK_HEART_BEATEN]=beaten;flags[FLAG_WEYARD_HEART_DESERT_CONTACT]=contact;
 int available=rightscene&&colosso&&!beaten&&!contact&&actor;
 SuhallaDesert_HeartRoadContact();assert(n==5*available&&offers==available);
 assert(flags[FLAG_WEYARD_HEART_DESERT_CONTACT]==(contact||available));
 assert(flags[FLAG_WEYARD_HEART_DESERT_WARN]==(available&&!no));
 if(available){assert(logbuf[0]==MsgWeyardHeartRoadContact&&actors[0]==ACTOR_DESERT_HEART);assert(logbuf[2]==MsgWeyardHeartRoadThreat&&actors[2]==ACTOR_DESERT_HEART);assert(logbuf[3]==MsgWeyardHeartRoadWarnChoice);assert(logbuf[4]==(no?MsgWeyardHeartRoadWarnNo:MsgWeyardHeartRoadWarnYes));}
 SuhallaDesert_HeartRoadContact();assert(n==5*available&&offers==available);
 report();assert(n==5*available+2*(available&&!no));if(available&&!no){assert(logbuf[5]==MsgWeyardHeartRoadGateReport&&actors[5]==ACTOR_IODEM);assert(logbuf[6]==MsgWeyardHeartRoadGateReply&&actors[6]==ACTOR_WEST_GUARD);}
}return 0;}
''')

    def test_existing_duel_remains_optional(self):
        s = (SC / 'suhalla_desert.c').read_text()
        original = section('suhalla_desert.c', 'static void SuhallaDesert_IodemAsksWhetherToPressOn(void) {', 'static s32 SuhallaDesert_ChaseLeader(')
        self.assertIn('SuhallaDesert_HeartRoadContact();', original)
        self.assertNotIn('Field_RequestBattleFromEncounterTable', original)
        self.assertIn('TRIGGER_TALK, ACTOR_DESERT_HEART, FLAG_DARK_HEART_BEATEN', s)
        self.assertIn('EVENT(SuhallaDesert_TalkToHeart)', s)


if __name__ == '__main__':
    unittest.main()
