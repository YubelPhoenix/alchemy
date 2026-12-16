#!/usr/bin/env python3
"""Compile actual road and guard functions against controlled host stubs."""
import re, unittest
from test_pass295_continuity import section, run_c

class Road(unittest.TestCase):
    def test_approach_once_and_retry(self):
        src=section('bilibin.c','static void Bilibin_ApproachAshAmbush(void) {','static void Bilibin_AshAmbushAftermath(void) {')
        run_c('''#include <assert.h>
#include <string.h>
enum {FLAG_WEYARD_ASH_ROAD_APPROACHED,FLAG_WEYARD_ASH_AMBUSH_PENDING,FLAG_LINK_BATTLE};
enum {ACTOR_BARRICADE_ASH_JENNA,ACTOR_BARRICADE_ASH_CHIEF,ACTOR_BARRICADE_ASH_HIRELING,ACTOR_SYSTEM_MAP=8};
static int flags[3],actors[3],active,calls;
static struct {int encounter,mode;} field,*gFieldWork=&field;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static int Actor_GetById(int a){return actors[a];}
static int Bilibin_AshAmbushActive(void){return active;}
static void Bilibin_AshAmbush(void){calls++;}
'''+src+'''
int main(void){
for(int bits=0;bits<512;bits++){
 active=bits&1;flags[0]=!!(bits&2);flags[1]=!!(bits&4);flags[2]=!!(bits&8);field.encounter=!!(bits&16);field.mode=(bits&32)?8:0;
 for(int a=0;a<3;a++){actors[a]=!!(bits&(64<<a));}calls=0;
 int allowed=active&&!flags[0]&&!flags[1]&&!flags[2]&&!field.encounter&&field.mode==8&&actors[0]&&actors[1]&&actors[2];
 Bilibin_ApproachAshAmbush();assert(calls==allowed);assert(flags[0]==(allowed||!!(bits&2)));Bilibin_ApproachAshAmbush();assert(calls==allowed);
}
return 0;}
''')
    def test_witness_hands_over_to_road_evidence_once(self):
        src=section('mccoy_palace_grounds.c','static void McCoyPalaceGrounds_AshTestimony(void) {',"/// McCoy's Palace, outside: Catch")
        msgs=sorted(set(re.findall(r'MsgWeyard\w+',src)))
        run_c('''#include <assert.h>
typedef int s32;
enum{FLAG_WEYARD_ASH_AMBUSH_DONE,FLAG_WEYARD_ASH_TESTIMONY_AGREED,FLAG_WEYARD_ASH_TESTIMONY_REPORTED};
enum{ACTOR_ASH_AMBUSH_WITNESS,ACTOR_EAST_GUARD,ACTOR_PARTY_LEADER,FACING_SOUTHEAST,FACING_STEP};
static int f[3],actor[2],depth,handoff,starts,ends;
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){f[x]=1;}
static int Actor_GetById(int x){return actor[x];}
static void Event_Start(void){assert(!depth);depth++;starts++;}
static void Event_End(void){assert(depth==1);depth--;ends++;}
static void Event_SetMessageId(int m){(void)m;}
static void Event_ShowMessageAndWait(int a,int v){assert(depth==1&&!v);(void)a;}
static void Actor_FaceActor(int a,int b,int c){(void)a;(void)b;(void)c;}
static void Actor_FaceDirection(int a,int b,int c){(void)a;(void)b;(void)c;}
static void McCoyPalaceGrounds_RoadEvidence(void){assert(!depth&&f[2]);handoff++;}
'''+ 'enum{'+','.join(msgs)+'};\n'+src+'''
int main(void){
for(int bits=0;bits<32;bits++){
 for(int i=0;i<3;i++)f[i]=!!(bits&(1<<i));
 actor[0]=!!(bits&8);actor[1]=!!(bits&16);handoff=starts=ends=depth=0;
 int eligible=f[0]&&f[1]&&actor[0],fresh=eligible&&!f[2]&&actor[1],before=f[2];
 McCoyPalaceGrounds_AshTestimony();assert(f[2]==(before||fresh));assert(handoff==fresh);assert(starts==eligible&&ends==starts);
 McCoyPalaceGrounds_AshTestimony();assert(handoff==fresh&&starts==2*eligible&&ends==starts);
}
return 0;}
''')
    def test_report_and_gear_paths(self):
        src=section('mccoy_palace_grounds.c','static void McCoyPalaceGrounds_RoadEvidence(void) {','// Keep the original three guard states intact.')
        msgs=sorted(set(re.findall(r'MsgWeyard\w+',src)))
        run_c('''#include <assert.h>
#include <string.h>
typedef int s32;
enum {FLAG_WEYARD_ASH_CACHE_FOUND,FLAG_WEYARD_ASH_ROAD_REWARD,FLAG_WEYARD_ASH_ROAD_LETTER_REPORTED,FLAG_WEYARD_ASH_AMBUSH_DONE,FLAG_WEYARD_ASH_TESTIMONY_REPORTED};
enum {ACTOR_EAST_GUARD,ACTOR_PARTY_LEADER,ITEM_BRONZE_SHIELD=0x77,ITEM_LEATHER_GLOVES=0x80};
static int flags[5],actor,full,choice,starts,ends,adds,shown,received;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static int Actor_GetById(int a){return a==ACTOR_EAST_GUARD&&actor;}
static void Event_Start(void){starts++;}
static void Event_End(void){ends++;}
static void Event_SetMessageId(int m){(void)m;}
static void Event_ShowMessageAndWait(int a,int f){(void)a;(void)f;}
static void FieldMessage_ShowAtActor(int a,int f){(void)a;(void)f;}
static int Event_AskYesNoWithActorAnimation(int a,int f){(void)a;(void)f;return choice;}
static int PartyInventory_Add(int item){adds++;if(full)return -1;received=item;return 0;}
static void ItemDisplay_ShowItem(int item,int type){assert(type==3&&item==received);shown++;}
'''+ 'enum{'+','.join(msgs)+'};\n'+src+'''
int main(void){
for(int bits=0;bits<256;bits++){
 for(int i=0;i<5;i++){flags[i]=!!(bits&(1<<i));}actor=!!(bits&32);full=!!(bits&64);choice=!!(bits&128);starts=ends=adds=shown=received=0;
 int report=flags[0]&&!flags[1]&&actor&&(!flags[2]||(flags[3]&&flags[4])),eligible=report&&flags[3]&&flags[4],reward=eligible&&!full,already=flags[1],reported=flags[2];
 McCoyPalaceGrounds_RoadEvidence();assert(starts==report&&starts==ends);assert(adds==eligible);assert(shown==reward);assert(flags[1]==(already||reward));assert(flags[2]==(reported||report));
 if(reward){assert(received==(choice?ITEM_LEATHER_GLOVES:ITEM_BRONZE_SHIELD));McCoyPalaceGrounds_RoadEvidence();assert(adds==1&&shown==1);}
 if(eligible&&full){full=0;McCoyPalaceGrounds_RoadEvidence();assert(adds==2&&shown==1&&flags[1]);}
}
return 0;}
''')
if __name__=='__main__':unittest.main()
