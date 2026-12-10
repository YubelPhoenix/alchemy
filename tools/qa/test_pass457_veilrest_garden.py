"""Compile actual callbacks and exercise independent bed order, aid gates, inventory retry."""
from test_pass295_continuity import run_c, section, ROOT

def test_garden_transaction():
    body=section('gaol.c','static void VeilrestGardenBed(s32 flag)', 'static void VeilrestReliefAttendant(void)')
    run_c('''#include <assert.h>
typedef int s32;
enum{FLAG_VEILREST_HERB_GIVEN,FLAG_VEILREST_WATER_DELIVERED,FLAG_VEILREST_GARDEN_WEST,FLAG_VEILREST_GARDEN_EAST,FLAG_VEILREST_GARDEN_CLAIMED};
enum{MsgVeilrestGardenNeed,MsgVeilrestGardenTended,MsgVeilrestGardenWest,MsgVeilrestGardenEast,MsgVeilrestGardenRepeat,MsgVeilrestGardenHint,MsgVeilrestGardenFull,MsgVeilrestGardenReward,ITEM_VIAL};
static int f[5],full,items,displayed,depth,msg;
static void Event_Start(void){depth++;}static void Event_End(void){depth--;}
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void FieldMessage_Show(int m,int a){assert(a==1);msg=m;}
static int PartyInventory_Add(int x){assert(x==ITEM_VIAL);if(full)return -1;items++;return 0;}
static void ItemDisplay_ShowItem(int x,int a){assert(x==ITEM_VIAL&&a==3);displayed++;}
'''+body+'''
int main(void){for(int order=0;order<2;order++){
for(int aid=0;aid<3;aid++){f[0]=aid&1;f[1]=aid>>1;f[2]=f[3]=f[4]=items=displayed=depth=0;VeilrestGardenWest();VeilrestGardenEast();VeilrestGardenBasket();assert(!f[2]&&!f[3]&&!f[4]&&!items&&msg==MsgVeilrestGardenNeed&&depth==0);}
f[0]=f[1]=1;full=1;VeilrestGardenBasket();assert(msg==MsgVeilrestGardenHint);
if(order)VeilrestGardenEast();else VeilrestGardenWest();assert(f[2+order]&&!f[3-order]);
VeilrestGardenBasket();assert(msg==MsgVeilrestGardenHint&&!items);
if(order)VeilrestGardenWest();else VeilrestGardenEast();assert(f[2]&&f[3]);VeilrestGardenWest();assert(msg==MsgVeilrestGardenTended);
VeilrestGardenBasket();assert(!items&&!f[4]&&msg==MsgVeilrestGardenFull);
full=0;VeilrestGardenBasket();assert(items==1&&f[4]&&displayed==1&&msg==MsgVeilrestGardenReward);
VeilrestGardenBasket();assert(items==1&&displayed==1&&msg==MsgVeilrestGardenRepeat&&depth==0);
}return 0;}
''')

def test_map_examine_bindings():
    p=ROOT/'games/tbs/src/map/map_editor_veilrestexterior/map.txt'
    r=p.read_text().splitlines(); expected={(15,15):'80d4:33:0',(20,16):'80d4:34:0',(13,17):'8015:35:0'}
    for (x,y),v in expected.items():assert r[y+1].split()[x].split(':')[1:]==v.split(':')[1:]
