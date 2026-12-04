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
static int flags[4096], count, logbuf[16], speakers[16];
static struct { int message; } field, *gFieldWork=&field;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void Event_SetMessageId(int m){field.message=m;}
static void Event_ShowMessageAndWait(int a,int f){(void)f;logbuf[count]=field.message++;speakers[count++]=a;}
static void Actor_FaceActor(int a,int b,int w){(void)a;(void)b;(void)w;}
static void Actor_FaceDirection(int a,int b,int w){(void)a;(void)b;(void)w;}
'''
        tests='''int main(void){
for(int witness=0;witness<2;witness++){
 memset(flags,0,sizeof(flags));count=0;field.message=42;
 gate();assert(!count&&field.message==42);
 flags[FLAG_WEYARD_AJA_SUPPLY_WITNESSED]=witness;
 audience();assert(flags[FLAG_WEYARD_CAMPAIGN_AJA_ORDERS]);
 assert(count==4+witness && field.message==42);
 assert(logbuf[0]==MsgWeyardCampaignAjaIodem&&speakers[0]==ACTOR_IODEM);
 if(witness)assert(logbuf[1]==MsgWeyardCampaignAjaWitness&&speakers[1]==ACTOR_PARTY_LEADER);
 assert(logbuf[1+witness]==MsgWeyardCampaignAjaIvan&&speakers[1+witness]==ACTOR_IVAN);
 assert(logbuf[2+witness]==MsgWeyardCampaignAjaBabi&&speakers[2+witness]==ACTOR_BABI);
 assert(logbuf[3+witness]==MsgWeyardCampaignAjaOrders);
 count=0;gate();assert(count==3);
 assert(logbuf[0]==MsgWeyardCampaignAjaGateAsk);
 assert(logbuf[1]==MsgWeyardCampaignAjaGateReply&&speakers[1]==ACTOR_WEST_GUARD);
 assert(logbuf[2]==MsgWeyardCampaignAjaGateResolve);
}return 0;}
'''
        with tempfile.TemporaryDirectory() as td:
            src=pathlib.Path(td)/'test.c'; exe=pathlib.Path(td)/'test'
            src.write_text(pre+defs+'\nenum{'+','.join(messages)+'};\n'+body+tests)
            subprocess.run(['cc','-std=c99','-Wall','-Werror',str(src),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)
if __name__=='__main__': unittest.main()
