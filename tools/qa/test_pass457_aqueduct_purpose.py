"""Pin reward allocation and the conditional downstream narrative consequence."""
from pathlib import Path
import re
from test_pass295_continuity import section,run_c,SC
ROOT=SC.parents[1]
def test_ring_definition():
    p=(ROOT/'src/game/item_table.c').read_text();body=p.split('// Regulator Ring:')[1].split('// ?')[0]
    assert 'ITEM_TYPE_RING' in body and 'ITEM_RARE' in body and '0xff' in body
    assert 'EQUIP_EFFECT_ADD_PP, .amount = 12' in body
    assert 'EQUIP_EFFECT_ADD_MERCURY_RESIST, .amount = 15' in body
    assert re.findall(r'ITEM_\w+\s*=\s*0x0d\b',(ROOT/'include/item_ids.h').read_text())==['ITEM_REGULATOR_RING = 0x0d']
    assert re.findall(r'#define\s+\w+\s+0xb3a\b',(ROOT/'include/flags.h').read_text())==['#define FLAG_AQUEDUCT_RING_CLAIMED 0xb3a']
    assert 'msgid "00399"\nmsgstr "{article_class:2}Regulator Ring"' in (ROOT/'text/en.po').read_text()
def test_downstream_callback_only_after_drain():
    body=section('altin.c','static void Altin_TalkToWaterLuckWoman(void) {','static void Altin_TalkToThirstyOldWoman(void) {')
    run_c('''#include <assert.h>\nenum{MsgAltinThankGoodnessTheVillageIsFree,MsgWeyardAltinAqueductRestored,MsgWeyardAltinAqueductRoute,FLAG_HYDROS_STATUES_DEFEATED,ACTOR_WOMAN_WATER_LUCK,FLAG_AQUEDUCT_DRAINED};
static int messages[2],n,active,flag,hydros,m;static void Event_Start(void){assert(!active);active=1;n=0;}static void Event_End(void){assert(active);active=0;}static void Event_SetMessageId(int id){m=id;}static void Event_ShowMessageAndWait(int a,int v){assert(a==ACTOR_WOMAN_WATER_LUCK&&v==0);messages[n++]=m;}static int GameFlag_Get(int f){assert(f==FLAG_AQUEDUCT_DRAINED||f==FLAG_HYDROS_STATUES_DEFEATED);return f==FLAG_AQUEDUCT_DRAINED?flag:hydros;}
'''+body+'''\nint main(void){Altin_TalkToWaterLuckWoman();assert(n==1&&messages[0]==MsgAltinThankGoodnessTheVillageIsFree&&!active);hydros=1;Altin_TalkToWaterLuckWoman();assert(n==2&&messages[1]==MsgWeyardAltinAqueductRoute&&!active);flag=1;Altin_TalkToWaterLuckWoman();assert(n==2&&messages[1]==MsgWeyardAltinAqueductRestored&&!active);return 0;}''')
