"""Exercise actual scene branches without substituting authored dialogue."""
import re
from test_pass295_continuity import section, run_c


def test_suhalla_name_and_aftermath():
    intro = section('suhalla_desert.c', '  recognized = GameFlag_Get(FLAG_WEYARD_PAIR_EARLY)', '  if (GameFlag_Get(FLAG_JEZERA_HEART_DESERT_MET))')
    after = section('suhalla_desert.c', '  Event_SetMessageId((GameFlag_Get(FLAG_WEYARD_PAIR_EARLY) ||', '  SuhallaDesert_HeartSays(SPEAKER_WINDOW_BOTTOM_BAND);')
    messages = sorted(set(re.findall(r'Msg\w+', intro + after)))
    run_c('''#include <assert.h>
enum {FLAG_WEYARD_PAIR_EARLY, FLAG_DARK_RIFT_BEATEN, FLAG_HEART_GONDOWAN_WON, FLAG_WEYARD_HEART_DESERT_CONTACT};
enum {ACTOR_PARTY_LEADER=1,SPEAKER_WINDOW_BOTTOM_BAND=2};
static int mask, count, logbuf[8];
static int GameFlag_Get(int f){return (mask>>f)&1;}
static void Event_SetMessageId(int m){logbuf[count++]=m;}
static void SuhallaDesert_HeartSays(int a){(void)a;}
static void Event_ShowMessageThenWait(int a,int f,int w){(void)a;(void)f;(void)w;}
''' + 'enum {' + ','.join(messages) + '};\nstatic void intro(void){int recognized;\n' + intro + '}\nstatic void after(void){\n' + after + '''}
int main(void){for(mask=0;mask<16;mask++){
 count=0;intro();assert(count==3);
 if(mask&3){assert(logbuf[0]==MsgWeyardHeartDesertReunion);assert(logbuf[1]==MsgWeyardHeartDesertReunionIsaac);}
 else {assert(logbuf[0]==((mask&4)?MsgHeartGondowanRecall:((mask&8)?MsgWeyardHeartDesertRoadAgain:MsgDarkHeartShock)));assert(logbuf[1]==MsgDarkHeartIsaacName);}
 count=0;after();assert(count==1);assert(logbuf[0]==((mask&7)?MsgWeyardHeartDesertReunionLost:MsgDarkHeartBeaten));
}return 0;}''')


def test_rift_neutral_recognition():
    body=section('umbral_rift.c','  if (GameFlag_Get(FLAG_DARK_HEART_BEATEN) || GameFlag_Get(FLAG_WEYARD_PAIR_KALAY)', '  if (GameFlag_Get(FLAG_WEYARD_SURVEY_EVIDENCE_SHARED))')
    run_c('''#include <assert.h>
enum {FLAG_DARK_HEART_BEATEN,FLAG_WEYARD_PAIR_KALAY,FLAG_WEYARD_PAIR_EARLY,FLAG_DARK_HEART_MET,FLAG_DARK_MYSTERY_DONE,FLAG_HEART_GONDOWAN_WON};
enum {MsgDarkRiftPre017,MsgDarkRiftHeartHeard,MsgWeyardRiftHeartEarly,MsgDarkRiftPre019,ACTOR_PARTY_LEADER};
static int mask, msg;
static int GameFlag_Get(int f){return (mask>>f)&1;}
static void UmbralRift_Say(int m,int a){assert(a==ACTOR_PARTY_LEADER);msg=m;}
static void branch(void){
''' + body + '''}
int main(void){for(mask=0;mask<64;mask++){branch();int expected;
 if((mask&3)||((mask&12)&&(mask&16)))expected=MsgDarkRiftPre017;
 else if(mask&16)expected=MsgDarkRiftHeartHeard;
 else if(mask&44)expected=MsgWeyardRiftHeartEarly;
 else expected=MsgDarkRiftPre019;
 assert(msg==expected);}return 0;}''')
