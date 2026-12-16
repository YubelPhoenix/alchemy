"""Exact-source engine-double regression for the Venus road encounter."""
import re
import unittest
from test_pass295_continuity import section, run_c, SC


class MysteryRoad(unittest.TestCase):
    def test_choice_recall_and_no_repeat(self):
        contact = section('venus_lighthouse.c', 'static void VenusLighthouse_MysteryRoadContact(void) {', '/// At Venus Lighthouse Entry, talking to the soldier')
        recall = section('venus_lighthouse.c', '  if (GameFlag_Get(FLAG_WEYARD_MYSTERY_ROAD_MET)) {', '  // Both of us witnessed the fragment inquiry.')
        flags = sorted(set(re.findall(r'FLAG_\w+', contact + recall)))
        messages = sorted(set(re.findall(r'MsgWeyard\w+', contact + recall)))
        run_c('''#include <assert.h>
#include <string.h>
enum{ACTOR_PARTY_LEADER,ACTOR_VENUS_MYSTERY_LEADER,ACTOR_SOLDIER_TELLING_OF_THE_ATTACK};
'''+ 'enum{'+','.join(flags)+'};\nenum{'+','.join(messages)+'};\n'+'''
static int flags[8],present,answer,offers,message,n,logbuf[16],actors[16];
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static int Actor_GetById(int a){assert(a==ACTOR_VENUS_MYSTERY_LEADER);return present;}
static void Actor_FaceActor(int a,int b,int w){(void)a;(void)b;(void)w;}
static void Event_SetMessageId(int m){message=m;}
static void Event_ShowMessageThenWait(int a,int f,int w){assert(!f);(void)w;logbuf[n]=message;actors[n++]=a;}
static void FieldMessage_ShowAtActor(int a,int f){Event_ShowMessageThenWait(a,f,0);}
static void VenusLighthouse_MysterySays(void){Event_ShowMessageThenWait(ACTOR_VENUS_MYSTERY_LEADER,0,20);}
static int Event_AskYesNoWithActorAnimation(int a,int f){assert(a==ACTOR_PARTY_LEADER&&!f);offers++;return answer;}
'''+contact+'\nstatic void later(void){\n'+recall+'''}
int main(void){
for(int colosso=0;colosso<2;colosso++)for(int done=0;done<2;done++)for(int pending=0;pending<2;pending++)for(int met=0;met<2;met++)for(int actor=0;actor<2;actor++)for(int no=0;no<2;no++){
 memset(flags,0,sizeof(flags));n=offers=0;present=actor;answer=no;
 flags[FLAG_COLOSSO_OVER]=colosso;flags[FLAG_DARK_MYSTERY_DONE]=done;flags[FLAG_DARK_MYSTERY_PENDING]=pending;flags[FLAG_WEYARD_MYSTERY_ROAD_MET]=met;
 int available=colosso&&!done&&!pending&&!met&&actor;
 VenusLighthouse_MysteryRoadContact();assert(n==4*available&&offers==available);
 assert(flags[FLAG_WEYARD_MYSTERY_ROAD_MET]==(met||available));
 assert(flags[FLAG_WEYARD_MYSTERY_ROAD_ANSWERED]==(available&&!no));
 assert(flags[FLAG_DARK_MYSTERY_DONE]==done&&flags[FLAG_DARK_MYSTERY_PENDING]==pending);
 if(available){assert(logbuf[0]==MsgWeyardMysteryRoadQuestion&&actors[0]==ACTOR_VENUS_MYSTERY_LEADER);assert(logbuf[1]==MsgWeyardMysteryRoadChoice&&actors[1]==ACTOR_PARTY_LEADER);assert(logbuf[2]==(no?MsgWeyardMysteryRoadRefuse:MsgWeyardMysteryRoadAnswer));assert(logbuf[3]==MsgWeyardMysteryRoadReply);}
 VenusLighthouse_MysteryRoadContact();assert(n==4*available&&offers==available);
 later();assert(n==4*available+(met||available));if(met||available){assert(logbuf[n-1]==(available&&!no?MsgWeyardMysteryRoadRecallAnswer:MsgWeyardMysteryRoadRecallRefusal));assert(actors[n-1]==ACTOR_VENUS_MYSTERY_LEADER);}
}return 0;}
''')

    def test_route_and_duel_remain_separate(self):
        soldier = section('venus_lighthouse.c', 'static void VenusLighthouse_HearOfTheAttack(void) {', '/// A scholar who has waited')
        self.assertIn('VenusLighthouse_MysteryRoadContact();', soldier)
        self.assertIn('GameFlag_Set(FLAG_VENUS_LIGHTHOUSE_ATTACK_TOLD);', soldier)
        self.assertIn('MapGrid_CopyCellAttributes(7, 17, 2, 1, 7, 16);', soldier)
        self.assertNotIn('Field_RequestBattleFromEncounterTable', soldier)
        self.assertIn('TRIGGER_TALK, ACTOR_VENUS_MYSTERY_LEADER, FLAG_DARK_MYSTERY_DONE', (SC/'venus_lighthouse.c').read_text())


if __name__ == '__main__':
    unittest.main()
