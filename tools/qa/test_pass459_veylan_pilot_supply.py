"""Compile the actual pilot event and exercise both persistent choices."""
from test_pass295_continuity import ROOT, run_c, section
import re

def test_pilot_supply_state_matrix():
    body=section('northroad.c','static void Northroad_TalkVeylanPilot(void) {','#include "northroad_scene_tables.inc"')
    flags=re.findall(r'FLAG_VEYLAN_\w+',body)
    names=sorted(set(re.findall(r'Msg\w+',body)))
    run_c('''#include <assert.h>
enum {FLAG_VEYLAN_REGISTER_REWARDED,FLAG_VEYLAN_FAMILY_NOTICE_ACCEPTED,FLAG_VEYLAN_FAMILY_NOTICE_DELIVERED,FLAG_VEYLAN_PILOT_SUPPLY_CLAIMED,FLAG_VEYLAN_PILOT_SUPPLY_RESERVED};
enum {ITEM_SMOKE_BOMB=226};
'''+ 'enum{'+','.join(names)+'};\n'+'''
static int f[5],active,answer,full,attempts,received,asked,last;
static void Event_Start(void){assert(!active);active=1;}
static void Event_End(void){assert(active);active=0;}
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){assert(active&&x>=3);f[x]=1;}
static void QuestVeylanRegister_Say(int a,int m){assert(active&&a==8);last=m;}
static int QuestVeylanRegister_Ask(int a,int m){assert(active&&a==8&&m==MsgVeylanPilotSupplyChoice);asked++;return answer;}
static int PartyInventory_GiveItem(int item,int unused){assert(active&&item==226&&!unused);attempts++;if(full)return -1;received++;return 0;}
'''+body+'''
int main(void){for(int bits=0;bits<32;bits++)for(int yes=0;yes<2;yes++)for(int pack=0;pack<2;pack++){
 for(int i=0;i<5;i++)f[i]=(bits>>i)&1;
 active=asked=attempts=received=last=0;answer=yes;full=pack;
 int available=(bits&7)==7&&!(bits&24);
 Northroad_TalkVeylanPilot();assert(!active);
 assert(asked==available);assert(attempts==available*yes);assert(received==available*yes*!pack);
 assert(f[3]==(!!(bits&8)||(available&&yes&&!pack)));assert(f[4]==(!!(bits&16)||(available&&!yes)));
 if(available&&yes&&pack){assert(last==MsgVeylanPilotSupplyFull);full=0;Northroad_TalkVeylanPilot();assert(received==1);}
 Northroad_TalkVeylanPilot();assert(received<=1);assert(!active);
 }return 0;}
''')

def test_pilot_trigger_and_flag_allocation():
    s=(ROOT/'games/tbs/src/scene/northroad_scene_tables.inc').read_text().split('static struct Trigger sNorthroadVeylanPilotHomeTriggers[]')[1].split('};')[0]
    assert 'EVENT(Northroad_TalkVeylanPilot)' in s and 'TRIGGER_EXIT' in s
    f=(ROOT/'games/tbs/include/flags.h').read_text()
    for value in ('0xcf1','0xcf2'): assert len(re.findall(r'\b'+value+r'\b',f,re.I))==1
