"""Pass 318 exact-source host tests; not emulator acceptance."""
import re, unittest
from test_pass295_continuity import section,run_c,SC
class Pass318(unittest.TestCase):
 def test_home_donation(self):
  code=section('gaol.c','static void HomeResident(void)','static void HomeTable(void)')
  msgs=sorted(set(re.findall(r'MsgWeyard\w+',code)))
  run_c('''#include <assert.h>
enum{FLAG_BLACKMERE_HOME_HELPED,ACTOR_FIRST_PLACED=8,ACTOR_PARTY_LEADER=0,ITEM_HERB=1};
static int helped,herbs,choice,asks,starts,ends,msg,removes;
static int GameFlag_Get(int f){assert(f==FLAG_BLACKMERE_HOME_HELPED);return helped;}
static void GameFlag_Set(int f){assert(f==FLAG_BLACKMERE_HOME_HELPED);helped=1;}
static int PartyInventory_FindMember(int i){assert(i==ITEM_HERB);return herbs?0:-1;}
static void PartyInventory_Remove(int i){assert(i==ITEM_HERB&&herbs);herbs--;removes++;}
static void Event_Start(void){starts++;}
static void Event_End(void){ends++;}
static void BlackmereSay(int a,int m){assert(a==ACTOR_FIRST_PLACED);msg=m;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_OpenMessage(int a,int v){assert(a==ACTOR_FIRST_PLACED&&!v);}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v);asks++;return choice;}
'''+ 'enum{'+','.join(msgs)+'};\n'+code+'''
int main(void){
 HomeResident();assert(!helped&&!asks&&!removes&&msg==MsgWeyardBlackmereHomeNoHerb);
 herbs=2;choice=1;HomeResident();assert(!helped&&asks==1&&herbs==2&&msg==MsgWeyardBlackmereHomeDecline);
 choice=0;HomeResident();assert(helped&&asks==2&&herbs==1&&removes==1&&msg==MsgWeyardBlackmereHomeThanks);
 HomeResident();assert(helped&&asks==2&&herbs==1&&removes==1&&msg==MsgWeyardBlackmereHomeThanksAgain&&starts==ends);return 0;}
''')
 def test_bridge_reward(self):
  code=section('bilibin.c','static void Bilibin_GomaBridgeThanks(void)','struct Trigger gBilibinTriggers[]')
  msgs=sorted(set(re.findall(r'Msg\w+',code)))
  run_c('''#include <assert.h>
enum{FLAG_WEYARD_GOMA_BRIDGE_REWARDED,FLAG_KOLIMA_CURSE_LIFTED,FLAG_WEYARD_ASH_TESTIMONY_REPORTED,FLAG_WEYARD_GOMA_CARGO_SEEN,FLAG_WEYARD_GOMA_CARGO_REPORTED,ITEM_NUT,ACTOR_YOUNG_MAN_WELCOME,ACTOR_PARTY_LEADER};
static int f[5],full,adds,starts,ends,msg,cargo;
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){f[x]=1;}
static int PartyInventory_GiveItem(int i,int unused){assert(i==ITEM_NUT&&!unused);if(full)return -1;adds++;return 0;}
static void Event_Start(void){starts++;}static void Event_End(void){ends++;}
static void Event_SetMessageId(int m){msg=m;}static void Event_ShowMessageAndWait(int a,int v){assert((a==ACTOR_YOUNG_MAN_WELCOME||a==ACTOR_PARTY_LEADER)&&!v);if(a==ACTOR_PARTY_LEADER)cargo++;}
'''+ 'enum{'+','.join(msgs)+'};\n'+code+'''
int main(void){full=1;Bilibin_GomaBridgeThanks();assert(!f[0]&&!adds&&msg==MsgWeyardGomaBilibinFull);
 full=0;Bilibin_GomaBridgeThanks();assert(f[0]&&adds==1&&msg==MsgWeyardGomaBilibinReward);
 Bilibin_GomaBridgeThanks();assert(adds==1&&msg==MsgWeyardGomaBilibinRepeat);
 f[1]=1;Bilibin_GomaBridgeThanks();assert(adds==1&&msg==MsgBilibinWelcomeToBilibinWellForgetThat&&starts==ends);
 f[0]=0;f[2]=1;full=1;Bilibin_GomaBridgeThanks();assert(!f[0]&&adds==1&&msg==MsgWeyardBilibinRoadWarningTalk);
 full=0;Bilibin_GomaBridgeThanks();assert(f[0]&&adds==2&&msg==MsgWeyardBilibinRoadWarningTalk);
 Bilibin_GomaBridgeThanks();assert(adds==2&&msg==MsgWeyardBilibinRoadWarningTalk&&starts==ends);f[3]=1;Bilibin_GomaBridgeThanks();assert(f[4]&&cargo==1&&adds==2);Bilibin_GomaBridgeThanks();assert(cargo==1&&adds==2);return 0;}
''')
 def test_bridge_reward_trigger_priority(self):
  source=(SC/'bilibin.c').read_text(); triggers=source[source.index('struct Trigger gBilibinTriggers[]'):]
  self.assertLess(triggers.index('IF_FLAG_SET(FLAG_WEYARD_GOMA_BRIDGE_CLEARED)'),triggers.index('IF_FLAG_SET(FLAG_WEYARD_ASH_TESTIMONY_REPORTED)'))
 def test_ash_witness_matches_world_state(self):
  source=(SC/'bilibin.c').read_text(); body=source[source.index('static void Bilibin_TalkToAshWitness(void)'):source.index('static void Bilibin_ReadRestrictedAreaSign(void)')]
  self.assertRegex(body,r'GameFlag_Get\(FLAG_KOLIMA_CURSE_LIFTED\)\s*\? MsgBilibinIfYoureTalkingAboutTheTravelers\s*: MsgBilibinIHearALargeGroupCrossed')
 def test_aja_callback(self):
  code=section('suhalla.c','  if (GameFlag_Get(FLAG_WEYARD_AJA_ACCOUNT_RETURNED)) {','  Event_SetMessageId(MsgWeyardSuhallaAja03);')
  run_c('''#include <assert.h>
enum{FLAG_WEYARD_AJA_ACCOUNT_RETURNED,ACTOR_PARTY_LEADER,ACTOR_WEYARD_AJA,MsgWeyardAjaSuhallaAccountIsaac,MsgWeyardAjaSuhallaAccountReply};
static int f,n,m;static int GameFlag_Get(int x){assert(x==FLAG_WEYARD_AJA_ACCOUNT_RETURNED);return f;}
static void Event_SetMessageId(int x){m=x;}static void Event_ShowMessageAndWait(int a,int v){assert(!v);assert(a==(n?ACTOR_WEYARD_AJA:ACTOR_PARTY_LEADER));assert(m==(n?MsgWeyardAjaSuhallaAccountReply:MsgWeyardAjaSuhallaAccountIsaac));n++;}
static void test(void){'''+code+'''}
int main(void){test();assert(!n);f=1;test();assert(n==2);return 0;}
''')
if __name__=='__main__':unittest.main()
