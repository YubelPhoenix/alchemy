#!/usr/bin/env python3
"""Compile actual Aja mandatory-scene additions with host doubles."""
import pathlib, re, subprocess, tempfile, unittest
ROOT = pathlib.Path(__file__).resolve().parents[2]
class AjaOrders(unittest.TestCase):
    def test_orders_and_gate_callback(self):
        scene=ROOT/'games/tbs/src/scene'
        def extract(name, first, last):
            s=(scene/name).read_text(); i=s.index(first); return s[i:s.index(last,i)]
        audience=extract('babi_palace.c','  // The supply deal happens','  Actor_SetAnimationAndWait(ACTOR_IODEM, ANIM_NOD);')
        gate=extract('suhalla_gate.c','  // Acknowledge the compromised route records','  Import_ActorSetAnimation(ACTOR_IODEM, ANIM_WALK);')
        body='static void audience(void){\n'+audience+'}\nstatic void gate(void){\n'+gate+'}\n'
        flags=sorted(set(re.findall(r'FLAG_\w+',body)))
        header=(ROOT/'games/tbs/include/flags.h').read_text()
        defs='\n'.join(re.search(r'^#define '+name+r' 0x[0-9a-f]+\b',header,re.M).group() for name in flags)
        messages=sorted(set(re.findall(r'\bMsg\w+',body)))
        pre='''#include <assert.h>
#include <string.h>
typedef int s32;
enum{ACTOR_IODEM,ACTOR_BABI,ACTOR_PARTY_LEADER,ACTOR_IVAN,ACTOR_WEST_GUARD,FACING_EAST};
static int flags[4096], count, logbuf[16], speakers[16], answer, prompts;
static struct { int coins; } gSaveBlock;
static int Party_AdjustCoins(int delta){return gSaveBlock.coins+=delta;}
static struct { int message; } field, *gFieldWork=&field;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void Event_SetMessageId(int m){field.message=m;}
static void Event_ShowMessageAndWait(int a,int f){assert(!f&&count<16);logbuf[count]=field.message++;speakers[count++]=a;}
static void FieldMessage_ShowAtActor(int a,int f){assert(a==ACTOR_IODEM&&!f&&count<16);logbuf[count]=field.message;speakers[count++]=a;prompts++;}
static int Event_AskYesNoWithActorAnimation(int a,int f){assert(a==ACTOR_PARTY_LEADER&&!f&&prompts==1);return answer;}
static void Actor_FaceActor(int a,int b,int w){(void)a;(void)b;(void)w;}
static void Actor_FaceDirection(int a,int b,int w){(void)a;(void)b;(void)w;}
'''
        tests='''int main(void){
for(int witness=0;witness<2;witness++)for(int dock=0;dock<2;dock++)
for(int cargo=0;cargo<2;cargo++)for(int wage=0;wage<2;wage++)
for(int cleared=0;cleared<2;cleared++)for(int filed=0;filed<2;filed++)for(answer=0;answer<2;answer++)for(int funds=0;funds<3;funds++){
 memset(flags,0,sizeof(flags));count=prompts=0;field.message=42;gSaveBlock.coins=funds==0?99:funds==1?100:241;int initial=gSaveBlock.coins;
 gate();assert(!count&&field.message==42);
 flags[FLAG_WEYARD_AJA_SUPPLY_WITNESSED]=witness;
 flags[FLAG_WEYARD_AJA_DOCKS_WITNESSED]=dock;
 flags[FLAG_WEYARD_AJA_CARGO_ACCOUNT_FILED]=cargo;
 flags[FLAG_WEYARD_AJA_WAGE_STATEMENT]=wage;
 flags[FLAG_WEYARD_ALTIN_SUPPLY_CLEARED]=cleared;
 flags[FLAG_WEYARD_ALTIN_SUPPLY_FILED]=filed;
 int eligible=cargo||(dock&&wage)||(cleared&&filed);
 audience();assert(flags[FLAG_WEYARD_CAMPAIGN_AJA_ORDERS]);
 assert(field.message==42&&prompts==1);
 int n=0;
 assert(logbuf[n]==MsgWeyardCampaignAjaIodem&&speakers[n++]==ACTOR_IODEM);
 if(witness)assert(logbuf[n]==MsgWeyardCampaignAjaWitness&&speakers[n++]==ACTOR_PARTY_LEADER);
 if(dock)assert(logbuf[n]==MsgWeyardCampaignAjaDockWitness&&speakers[n++]==ACTOR_PARTY_LEADER);
 assert(logbuf[n]==MsgWeyardCampaignAjaIvan&&speakers[n++]==ACTOR_IVAN);
 assert(logbuf[n]==MsgWeyardCampaignAjaBabi&&speakers[n++]==ACTOR_BABI);
 assert(logbuf[n]==MsgWeyardCampaignAjaOrders&&speakers[n++]==ACTOR_IODEM);
 if(eligible){
  assert(logbuf[n]==(cargo?MsgWeyardAjaReserveAccount:(dock&&wage)?MsgWeyardAjaWageAudience:MsgWeyardAltinReserveAudience)&&speakers[n++]==ACTOR_PARTY_LEADER);
  assert(logbuf[n]==MsgWeyardAjaReserveProposal&&speakers[n++]==ACTOR_IODEM);
  assert(logbuf[n]==MsgWeyardAjaReserveChoice&&speakers[n++]==ACTOR_IODEM);
  assert(logbuf[n]==(answer?MsgWeyardAjaReserveDeclined:MsgWeyardAjaReserveAccepted)&&speakers[n++]==ACTOR_IODEM);
 }else{
  assert(logbuf[n]==MsgWeyardAjaReserveFundProposal&&speakers[n++]==ACTOR_IODEM);
  assert(logbuf[n]==MsgWeyardAjaReserveFundChoice&&speakers[n++]==ACTOR_IODEM);
  assert(logbuf[n]==(answer?MsgWeyardAjaReserveFundDeclined:initial<100?MsgWeyardAjaReserveFundShort:MsgWeyardAjaReserveFundPaid)&&speakers[n++]==ACTOR_IODEM);
 }
 int granted=!answer&&(eligible||initial>=100);
 assert(gSaveBlock.coins==initial-(!eligible&&granted?100:0));
 assert(count==n&&flags[FLAG_WEYARD_AJA_INDEPENDENT_ORDERS]==granted);
 assert(flags[FLAG_WEYARD_AJA_SUPPLY_WITNESSED]==witness);
 assert(flags[FLAG_WEYARD_AJA_DOCKS_WITNESSED]==dock);
 assert(flags[FLAG_WEYARD_AJA_CARGO_ACCOUNT_FILED]==cargo);
 assert(flags[FLAG_WEYARD_ALTIN_SUPPLY_CLEARED]==cleared&&flags[FLAG_WEYARD_ALTIN_SUPPLY_FILED]==filed);
 count=0;gate();assert(count==3+granted);
 assert(logbuf[0]==MsgWeyardCampaignAjaGateAsk&&speakers[0]==ACTOR_IODEM);
 assert(logbuf[1]==MsgWeyardCampaignAjaGateReply&&speakers[1]==ACTOR_WEST_GUARD);
 assert(logbuf[2]==MsgWeyardCampaignAjaGateResolve&&speakers[2]==ACTOR_IODEM);
 if(granted)assert(logbuf[3]==MsgWeyardAjaGateReserveConfirmed&&speakers[3]==ACTOR_WEST_GUARD);
}return 0;}
'''
        with tempfile.TemporaryDirectory() as td:
            src=pathlib.Path(td)/'test.c'; exe=pathlib.Path(td)/'test'
            src.write_text(pre+defs+'\nenum{'+','.join(messages)+'};\n'+body+tests)
            subprocess.run(['cc','-std=c99','-Wall','-Werror',str(src),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)
if __name__=='__main__': unittest.main()
