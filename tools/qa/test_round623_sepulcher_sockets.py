"""Eastern court's physical Move sockets and reward are independent of royal proof."""
import json,re,sys
from round_source_scope import ROOT,at,function
from test_pass295_continuity import run_c
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/ashfall_devkit/quest')]
import mapfab as m
import solve
Q='games/tbs/src/scene/quest_sepulcher.inc'
T='games/tbs/src/scene/northroad_scene_tables.inc'
BASE='34961cea10'

def test_geometry_and_solver():
    s=m.Source.get('fab_sepulcher_f2')
    assert s.cell(0,51,15)==s.cell(0,59,15)==(40,0,0)
    for x in (51,59):
        for y in (12,13,14,15):
            assert s.cell(0,x,y)[1:]==(0,0)
    base={'f2':{(x,y) for x in range(s.W) for y in range(s.H) if s.cell(0,x,y)[1]!=255}}
    plan={'start':['f2',48,10],'goal':['f2',55,14],'links':[],'blocked':{'f2':[[51,14,1,1],[59,14,1,1]]},'puzzles':[
        {'key':'west','floor':'f2','at':[51,14],'cast_from':[[51,12],[51,13]],'opens':{'f2':[[51,14,1,1]]},'closes':{'f2':[[51,15,1,1]]}},
        {'key':'east','floor':'f2','at':[59,14],'cast_from':[[59,12],[59,13]],'opens':{'f2':[[59,14,1,1]]},'closes':{'f2':[[59,15,1,1]]}}], 'goal_requires':['west','east']}
    for order in (['west','east'],['east','west']):
        plan['puzzles'].sort(key=lambda p:order.index(p['key']))
        receipt=solve.solve(plan,base)
        assert receipt['solvable'] and set(receipt['order'])==set(order)
    for solved in ([],['west'],['east'],['west','east']):
        assert {('f2',51,12),('f2',59,12),('f2',55,19),('f2',20,37)}<=solve.reach(solve.walkable_now(base,plan,solved),plan)


def test_existing_rites_unchanged():
    old=at(BASE,Q);new=(ROOT/Q).read_text()
    for name in ('StateDescent','StateInner','TryDescent','ForceWeight','TalkEast','TalkWest','TalkMemorial','TalkRam'):
        name='QuestSepulcher_'+name
        assert function(old,name)==function(new,name)
    flags=(ROOT/'games/tbs/include/flags.h').read_text()
    for value in ('0xbed','0xbee','0xbef'):
        assert len(re.findall(r'^#define FLAG_\w+ '+value+r'$',flags,re.M))==1
    old=at(BASE,'games/tbs/text/en.po');new=(ROOT/'games/tbs/text/en.po').read_text();assert new.startswith(old)
    for text in re.findall(r'msgstr "([^\n]*)"',new[len(old):]):
        assert max(map(len,text.removesuffix('{end_wait}').split(r'\n')))<=27
    # R624 adds exactly one dedicated battle-return entrance; retain all earlier entrances and exits.
    marker='static struct ActorTemplate sNorthroadSepulcherF2Actors[]'
    added='{ SEPULCHER_GUARD_RETURN, CONDITION_ALWAYS, SEPULCHER_GUARD_X, 0, SEPULCHER_GUARD_Z+32, FACING_NORTH, 0, -1, -1, -1, -1, 0 },\n'
    assert at(BASE,T).split(marker)[0]==(ROOT/T).read_text().split(marker)[0].replace(added,'')


def test_reward_actual_c_all_states():
    src=function((ROOT/Q).read_text(),'QuestSepulcher_TalkOffering')
    run_c('''#include <assert.h>
typedef int s32;
enum {FLAG_SEPULCHER_WEST_SOCKET,FLAG_SEPULCHER_EAST_SOCKET,FLAG_SEPULCHER_OFFERING};
enum {MsgSepulcherOfferingTaken,MsgSepulcherSocketHint,MsgSepulcherOfferingOpen,MsgSepulcherOfferingFull,MsgSepulcherOfferingReceived};
enum {ITEM_WATER_OF_LIFE=189};
enum {MUS_TREASURE_FOUND=83};
static int flags[3],full,result,calls,starts,ends,logbuf[4],n,sounds;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void Event_Start(void){starts++;}
static void Event_End(void){ends++;}
static void FieldMessage_Show(int msg,int mode){assert(mode==1);logbuf[n++]=msg;}
static void Sound_PlaySong(int song){assert(song==83);sounds++;}
static int PartyInventory_Add(int item){assert(item==189);calls++;return full?-1:result;}
'''+src+'''
int main(void){for(int w=0;w<2;w++)for(int e=0;e<2;e++)for(int taken=0;taken<2;taken++)for(int f=0;f<2;f++)for(int success=0;success<2;success++){
flags[0]=w;flags[1]=e;flags[2]=taken;full=f;result=success?0:-1;calls=starts=ends=n=sounds=0;
QuestSepulcher_TalkOffering(10);assert(starts==1&&ends==1&&flags[0]==w&&flags[1]==e);
assert(calls==(!taken&&w&&e));assert(flags[2]==(taken||(w&&e&&!f&&success)));
assert(sounds==(!taken&&w&&e&&!f&&success));
assert(logbuf[0]==(taken?MsgSepulcherOfferingTaken:(!w||!e?MsgSepulcherSocketHint:MsgSepulcherOfferingOpen)));
if(!taken&&w&&e){assert(n==2&&logbuf[1]==((f||!success)?MsgSepulcherOfferingFull:MsgSepulcherOfferingReceived));}else{assert(n==1);}
}return 0;}
''')


def test_reward_real_inventory_stack_and_retry():
    """Both offering transactions exercise the actual native inventory functions."""
    inv=(ROOT/'games/tbs/src/game/game/inventory.c').read_text()
    quest=(ROOT/Q).read_text()
    src='\n'.join(function(re.sub(r'^s32 '+name+r'\(', 'static s32 '+name+'(', inv, flags=re.M),name)
                  for name in ('Inventory_AddItem','PartyInventory_Add'))
    src+='\n'+function(quest,'QuestSepulcher_TalkOffering')
    src+='\n'+function(quest,'QuestSepulcher_TalkMemorial')
    run_c('''#include <assert.h>
#include <string.h>
typedef int s32;
typedef unsigned int u32;
typedef unsigned short u16;
typedef short s16;
enum {INVENTORY_SLOTS=15, INVENTORY_ITEM_ID_MASK=0x1ff,
      INVENTORY_ENTRY_MASK=0x7ff, INVENTORY_QUANTITY_SHIFT=11, ITEM_STACKABLE=0x10};
enum {ITEM_WATER_OF_LIFE=189, ITEM_PSY_CRYSTAL=186, ACTOR_PARTY_LEADER=0,
      MUS_TREASURE_FOUND=83};
enum {FLAG_SEPULCHER_WEST_SOCKET,FLAG_SEPULCHER_EAST_SOCKET,
      FLAG_SEPULCHER_OFFERING,FLAG_SEPULCHER_WEIGHT,FLAG_SEPULCHER_PROOF,
      FLAG_SEPULCHER_REWARDED};
enum {MsgSepulcherOfferingTaken,MsgSepulcherSocketHint,MsgSepulcherOfferingOpen,
      MsgSepulcherOfferingFull,MsgSepulcherOfferingReceived,MsgSepulcherAgain,
      MsgSepulcherMemorial,MsgSepulcherIsaacMemorial,MsgSepulcherMemorialEnd,
      MsgSepulcherFull,MsgSepulcherMemorialReceived,MsgSepulcherMemorialLocked};
struct Unit {u16 inventory[INVENTORY_SLOTS];};
struct ItemDefinition {int flags;};
static struct Unit units[4];
static struct ItemDefinition itemdef={ITEM_STACKABLE};
static int count, flags[6], starts, ends, sound, last;
static struct Unit *Unit_Get(s32 u){assert(u>=0&&u<count);return &units[u];}
static struct ItemDefinition *Item_GetDirect(s32 i){assert(i==186||i==189);return &itemdef;}
static s32 Party_ListMembers(s16 *out){for(int i=0;i<count;i++)out[i]=i;return count;}
static int GameFlag_Get(int i){return flags[i];}
static void GameFlag_Set(int i){flags[i]=1;}
static void Event_Start(void){starts++;}
static void Event_End(void){ends++;}
static void FieldMessage_Show(int msg,int mode){assert(mode==1);last=msg;}
static void QuestSepulcher_Say(int actor,int msg){last=msg;}
static void Sound_PlaySong(int id){assert(id==83);sound++;}
'''+src+'''
static void reward(int memorial){if(memorial)QuestSepulcher_TalkMemorial(8);else QuestSepulcher_TalkOffering(10);}
static void fill(int item,int quantity){for(int u=0;u<count;u++)for(int i=0;i<15;i++)units[u].inventory[i]=100+i;
    if(quantity)units[count-1].inventory[14]=item|((quantity-1)<<11);}
static int total(int item){int n=0;for(int u=0;u<count;u++)for(int i=0;i<15;i++){
    int v=units[u].inventory[i];if((v&511)==item)n+=(v>>11)+1;}return n;}
int main(void){
  for(int mem=0;mem<2;mem++)for(count=1;count<=4;count++)for(int qty=0;qty<=30;qty++){
    int item=mem?186:189,flag=mem?FLAG_SEPULCHER_REWARDED:FLAG_SEPULCHER_OFFERING;
    memset(flags,0,sizeof(flags));flags[0]=flags[1]=flags[3]=1;starts=ends=sound=0;
    fill(item,qty);reward(mem);
    int success=qty>0&&qty<30;
    assert(flags[flag]==success&&total(item)==qty+success&&sound==success);
    assert(last==(success?(mem?MsgSepulcherMemorialReceived:MsgSepulcherOfferingReceived):(mem?MsgSepulcherFull:MsgSepulcherOfferingFull)));
    if(mem)assert(flags[FLAG_SEPULCHER_PROOF]);
    if(!success){
      reward(mem);assert(!flags[flag]&&total(item)==qty&&sound==0);
      if(qty==30){ /* consume one item in capped stack, still no empty slot */
        units[count-1].inventory[14]=item|(28<<11);
        reward(mem);assert(flags[flag]&&total(item)==qty&&sound==1);
      }else{ /* free one ordinary slot and retry */
        units[0].inventory[14]=0;reward(mem);
        assert(flags[flag]&&total(item)==1&&sound==1);
      }
    }
    int before=total(item);reward(mem);assert(total(item)==before&&sound==1&&starts==ends);
  }
  return 0;
}
''')
