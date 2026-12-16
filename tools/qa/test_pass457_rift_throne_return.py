"""Exact-source host tests for the two-opponent Rift encounter; not native acceptance."""
import unittest
from test_pass295_continuity import section, run_c, ROOT

class RiftThrone(unittest.TestCase):
    def test_return_requires_two_defeated_and_fresh_destination(self):
        code=section('umbral_rift.c','static s32 UmbralRift_ThroneVictoryReturn(void) {','static s32 UmbralRift_KarisVictoryReturn')
        run_c('''#include <assert.h>
typedef int s32;
enum{UMBRAL_THRONE_FROM_RIFT_BATTLE=1,FLAG_KEEP_PARTY_POSITION,FLAG_DARK_RIFT_FOUGHT,FLAG_DARK_RIFT_BEATEN};
static struct{int sceneId,entrance,sequenceResult;}gSaveBlock;
#define UMBRAL_SCENE_IS(n) (gSaveBlock.sceneId==1)
static int flags[4];static int GameFlag_Get(int f){return flags[f];}
'''+code+'''
int main(void){int results[]={-1,0,1,2,3,999};for(int m=0;m<32;m++)for(int i=0;i<6;i++){
gSaveBlock.sceneId=m&1;gSaveBlock.entrance=(m>>1)&1;flags[FLAG_KEEP_PARTY_POSITION]=(m>>2)&1;flags[FLAG_DARK_RIFT_FOUGHT]=(m>>3)&1;flags[FLAG_DARK_RIFT_BEATEN]=(m>>4)&1;gSaveBlock.sequenceResult=results[i];assert(UmbralRift_ThroneVictoryReturn()==(m==11&&results[i]==2));}return 0;}
''')
    def test_request_rejection_preserves_state(self):
        code=section('umbral_rift.c','  oldSpecial = gSaveBlock.special;\n  oldMusic = gSaveBlock.battleMusic;\n  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SCRIPTED_MIA_MENARDI, 7);','  Event_End();\n}')
        run_c('''#include <assert.h>
#include <stdint.h>
typedef intptr_t s32;typedef short s16;
enum{ENCOUNTER_ZONE_SCRIPTED_MIA_MENARDI=105,FLAG_DARK_RIFT_FOUGHT,UMBRAL_THRONE_FROM_RIFT_BATTLE=1,BATTLE_TYPE_SCRIPTED=1};
static char SceneId_UmbralThrone;static struct{int special,battleMusic,sequenceResult;}gSaveBlock;static struct{int encounter;}field,*gFieldWork=&field;
static int formation,pending,after,defeat,type;
static void Field_RequestBattleFromEncounterTable(int z,int slot){assert(z==105&&slot==7);field.encounter=formation;gSaveBlock.special=99;gSaveBlock.battleMusic=99;}
static void GameFlag_Set(int f){assert(f==FLAG_DARK_RIFT_FOUGHT);pending++;}
static void Event_SetAfterBattleDestination(s32 s,int e){assert(s==(s32)&SceneId_UmbralThrone&&e==1);after++;}
static void Event_SetDefeatDestination(int s,int e){assert(s==-1&&e==-1);defeat++;}
static void Battle_SetType(int t){assert(t==1);type++;}
static void request(void){s16 oldSpecial,oldMusic;
'''+code+'''}
int main(void){int formations[]={0,389,390};for(int i=0;i<3;i++){formation=formations[i];pending=after=defeat=type=0;gSaveBlock.special=7;gSaveBlock.battleMusic=8;gSaveBlock.sequenceResult=999;request();int ok=formation==389;assert(pending==ok&&after==ok&&defeat==ok&&type==ok);assert(field.encounter==(ok?389:0));assert(gSaveBlock.special==(ok?99:7));assert(gSaveBlock.battleMusic==(ok?99:8));assert(gSaveBlock.sequenceResult==(ok?0:999));}return 0;}
''')
    def test_initialize_uses_verified_predicate(self):
        body=section('umbral_rift.c','s32 UmbralRift_Initialize(void) {','/// Flickers two actors')
        self.assertIn('!UmbralRift_ThroneVictoryReturn()) {\n    GameFlag_Clear(FLAG_DARK_RIFT_FOUGHT);',body)
        self.assertIn('if (UmbralRift_ThroneVictoryReturn())\n    UmbralRift_Aftermath();',body)

if __name__=='__main__':unittest.main()
