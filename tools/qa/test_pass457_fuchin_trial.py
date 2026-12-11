"""Exact-source host tests for the Fuchin draft; not native acceptance."""
import unittest
from test_pass295_continuity import section, run_c

class FuchinTrial(unittest.TestCase):
    def test_exact_ape_request(self):
        code = section('fuchin_temple.c', '  oldSpecial = gSaveBlock.special;\n  oldMusic = gSaveBlock.battleMusic;', '  Event_End();')
        run_c('''#include <assert.h>
#include <stdint.h>
typedef intptr_t s32; typedef short s16;
static char SceneId_FuchinTempleGrounds;
enum{ENCOUNTER_ZONE_SCRIPTED_MOGALL_ALTIN_LAMAKAN=7,FUCHIN_APE_FORMATION=138,FLAG_WEYARD_FUCHIN_APE_PENDING=1,FUCHIN_APE_RETURN=6,FUCHIN_TEMPLE_GROUNDS_AFTER_DEFEAT=5,TRANSITION_WINDOW=1,WINDOW_TRANSITION_BARS=2,BATTLE_TYPE_SCRIPTED=3};
#define SCENE_TRANSITION(a,b) ((a)+(b))
static struct{int encounter,transition;} fw,*gFieldWork=&fw;
static struct{int sequenceResult;s16 special,battleMusic;}gSaveBlock;
static int valid,pending,dest,defeat,btype;
static void Field_RequestBattleFromEncounterTable(int z,int i){assert(z==7&&i==0);fw.encounter=valid?138:12;gSaveBlock.special=55;gSaveBlock.battleMusic=22;}
static void GameFlag_Set(int f){assert(f==1);pending++;}
static void Event_SetAfterBattleDestination(s32 s,int e){assert(s==(s32)&SceneId_FuchinTempleGrounds&&e==6);dest++;}
static void Event_SetDefeatDestination(s32 s,int e){assert(s==(s32)&SceneId_FuchinTempleGrounds&&e==5);defeat++;}
static void Battle_SetType(int t){assert(t==3);btype++;}
static void request(void){s16 oldSpecial,oldMusic;
'''+code+'''}
int main(void){for(valid=0;valid<2;valid++){pending=dest=defeat=btype=0;fw.encounter=0;fw.transition=9;gSaveBlock.sequenceResult=2;gSaveBlock.special=12;gSaveBlock.battleMusic=15;request();assert(pending==valid&&dest==valid&&defeat==valid&&btype==valid);assert(fw.encounter==(valid?138:0));assert(fw.transition==(valid?3:9));assert(gSaveBlock.sequenceResult==(valid?0:2));assert(gSaveBlock.special==(valid?55:12));assert(gSaveBlock.battleMusic==(valid?22:15));}return 0;}
''')
        pre=section('fuchin_temple.c','static void FuchinTemple_ConfrontApe(void) {','  Event_Start();')
        self.assertIn('FLAG_WEYARD_FUCHIN_APE_PENDING',pre)
        self.assertIn('gFieldWork->mode != ACTOR_SYSTEM_MAP',pre)

    def test_trial_aid_once_only(self):
        code=section('fuchin_temple.c','  // The monks tend to the party','  Event_End();')
        run_c('''#include <assert.h>
enum{FLAG_WEYARD_FUCHIN_APE_RESOLVED,FLAG_FUCHIN_FALLS_GROTTO_OPENED,MsgWeyardFuchinApeTrialAid,ACTOR_FALLS_MONK};
static int flags[2],msg,shown,heals;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void Event_SetMessageId(int m){assert(m==MsgWeyardFuchinApeTrialAid);msg=m;}
static void Event_ShowMessageAndWait(int a,int f){assert(a==ACTOR_FALLS_MONK&&!f&&msg==MsgWeyardFuchinApeTrialAid);shown++;}
static void Party_RestoreHpPp(int cure){assert(cure==0);heals++;}
static void finish_opening(void){
'''+code+'''}
int main(void){for(int resolved=0;resolved<2;resolved++)for(int opened=0;opened<2;opened++){flags[0]=resolved;flags[1]=opened;shown=heals=0;finish_opening();assert(flags[0]==resolved&&flags[1]==1);assert(shown==heals&&heals==(resolved&&!opened));finish_opening();assert(shown==heals&&heals==(resolved&&!opened));}return 0;}
''')

if __name__=='__main__':unittest.main()
