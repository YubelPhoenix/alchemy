"""Exact-source checks for root return and recovery cue; not combat balance."""
import unittest
from test_pass295_continuity import section, run_c

class TretRecovery(unittest.TestCase):
    def test_return_requires_exact_three_and_all_gates(self):
        pending=section('kolima_forest_tree.c','static s32 KolimaForestTree_RootsPending(void) {','static s32 KolimaForestTree_RootHint')
        ret=section('kolima_forest_tree.c','static void KolimaForestTree_RootBattleReturn(void) {','// Called inside')
        run_c('''#include <assert.h>
typedef int s32;
enum{FLAG_WEYARD_TRET_ROOTS_PENDING,FLAG_TRET_DEFEATED,FLAG_KOLIMA_CURSE_LIFTED,FLAG_WEYARD_TRET_ROOTS_FIGHT,FLAG_WEYARD_TRET_LAUREL_HEARD,FLAG_WEYARD_TRET_ROOTS_HEARD,FLAG_KEEP_PARTY_POSITION,FLAG_WEYARD_TRET_ROOTS_CONFIRM,TRET_ROOT_DEFENSE_RETURN=3};
static int flags[8];
static struct{int entrance,sequenceResult;}gSaveBlock;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Clear(int f){flags[f]=0;}
static void GameFlag_Set(int f){flags[f]=1;}
'''+pending+ret+'''
int main(void){for(int mask=0;mask<256;mask++)for(int entry=0;entry<5;entry++)for(int result=-1;result<5;result++){
for(int f=0;f<8;f++)flags[f]=(mask>>f)&1;
int success=flags[0]&&flags[1]&&!flags[2]&&flags[3]&&flags[4]&&flags[5]&&!flags[6]&&entry==3&&result==3;
int was=flags[0];gSaveBlock.entrance=entry;gSaveBlock.sequenceResult=result;KolimaForestTree_RootBattleReturn();assert(flags[0]==(success?0:was));assert(flags[3]==0);assert(flags[7]==(success||((mask>>7)&1)));assert(flags[2]==((mask>>2)&1));}return 0;}
''')
    def test_cue_requires_both_clues_and_preserves_legacy(self):
        code=section('kolima_forest_tree.c','      // Fresh Ashfall root-defense','      Event_ShowMessage(ACTOR_TRET, 0);')
        run_c('''#include <assert.h>
enum{FLAG_WEYARD_TRET_LAUREL_HEARD,FLAG_WEYARD_TRET_ROOTS_HEARD,MsgWeyardTretRootsSecured,MsgKolimaSilence2};
static int flags[2],msg;
static int GameFlag_Get(int f){return flags[f];}
static void Event_SetMessageId(int m){msg=m;}
static void cue(void){
'''+code+'''}
int main(void){for(int l=0;l<2;l++)for(int r=0;r<2;r++){flags[0]=l;flags[1]=r;cue();assert(msg==(l&&r?MsgWeyardTretRootsSecured:MsgKolimaSilence2));}return 0;}
''')
        talk=section('kolima_forest_tree.c','static void KolimaForestTree_TalkToTret(void) {','/// Kolima Forest (SceneId_KolimaForestTree), Mind Read on Laurel')
        self.assertLess(talk.index('else if (KolimaForestTree_RootsPending())'),talk.index('MsgWeyardTretRootsSecured'))
        self.assertLess(talk.index('MsgWeyardTretRootsSecured'),talk.index('PartyInventory_FindMember(ITEM_HERMES_WATER)'))
