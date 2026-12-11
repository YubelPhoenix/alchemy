"""Optional Vault Cave examination feedback without altering puzzle state."""
from test_pass295_continuity import ROOT, run_c, section
import subprocess

def test_locked_door_state_matrix():
    body=section('vault_cave.c','static void VaultCave_ShowLockedDoor(void) {','/// Selects the cave scene')
    run_c('''#include <assert.h>
typedef long s32;
static char SceneId_VaultCaveMouth;
static struct {long sceneId;} gSaveBlock;
enum{FLAG_VAULT_CAVE_NORTH_PILLAR_ON_SWITCH,FLAG_VAULT_CAVE_NORTH_PILLAR_STRUCK};
enum{MsgFieldDoorTightlyLocked,MsgVaultCavePillarExtinguished,MsgVaultCavePillarWaterClue};
#define MSGNO(x) (x)
static int flags[2],msg;
static int GameFlag_Get(int f){return flags[f];}
static void FieldMessage_Show(int m,int a){assert(a==1);msg=m;}
'''+body+'''
int main(void){for(int scene=0;scene<2;scene++){gSaveBlock.sceneId=scene?(long)&SceneId_VaultCaveMouth:0;for(int f=0;f<4;f++){flags[0]=f&1;flags[1]=f>>1;msg=-1;VaultCave_ShowLockedDoor();assert(msg==(!scene||flags[0]?0:flags[1]?1:2));}}return 0;}
''')

def test_existing_puzzle_actions_and_reward_tables_unchanged():
    path='games/tbs/src/scene/vault_cave.c'
    old=subprocess.check_output(['git','show','e07b86b2fd:'+path],cwd=ROOT,text=True)
    live=(ROOT/path).read_text()
    for start,end in [('static inline void VaultCave_CompleteNorthernSwitch(void) {','/// Frost freezes'),('s32 Scene_Initialize(void) {','struct SceneEntrance gVaultCave_FallbackEntrances[]'),('struct Trigger gVaultCavePassage_Triggers[] = {','u32 gVaultCave_ScheduleFrames[]')]:
        def extract(s):return s[s.index(start):s.index(end,s.index(start))]
        assert extract(old)==extract(live)
    assert 'else {\n    FieldMessage_Show(MSGNO(MsgVaultCaveSwitchAlreadySet), 1);' in live
