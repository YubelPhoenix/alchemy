"""Compulsory early Ash Jenna contract; host evidence, not native acceptance."""
from test_pass295_continuity import ROOT, SC, run_c, section
from test_pass457_xian_aftercare import entries


def test_early_entry_truth_table():
    body=section('bilibin_cave.c','static s32 BilibinCave_ShouldMeetAshJenna(void)', 'static void BilibinCave_AshSay')
    run_c('''#include <assert.h>
typedef int s32;
enum{FLAG_KEEP_PARTY_POSITION, FLAG_ASH_JENNA_BILIBIN_WON, FLAG_SATUROS_BEATEN_AT_MERCURY};
enum{BILIBIN_CAVE_ENTRANCE_FROM_WORLD_MAP=1,BILIBIN_CAVE_ENTRANCE_AFTER_ASH_JENNA=4};
static char SceneId_BilibinCaveEntrance;
static struct{int sceneId, entrance;}gSaveBlock;
static int mask;
static int GameFlag_Get(int f){return (mask>>f)&1;}
'''.replace('typedef int s32;', '#include <stdint.h>\ntypedef intptr_t s32;').replace('int sceneId, entrance;', 's32 sceneId; int entrance;')+body+'''
int main(void){for(int same=0;same<2;same++)for(int e=0;e<7;e++)for(mask=0;mask<8;mask++){
gSaveBlock.sceneId=same?(s32)&SceneId_BilibinCaveEntrance:0;gSaveBlock.entrance=e;
assert(!!BilibinCave_ShouldMeetAshJenna()==(same&&(e==1||e==4)&&mask==0));}return 0;}
''')


def test_earned_win_and_recall():
    body=section('bilibin_cave.c','static void BilibinCave_MeetAshJenna(void)', 'const struct ActorTemplate *BilibinCave_GetActorTemplates')
    assert body.count('GameFlag_Set(FLAG_ASH_JENNA_BILIBIN_WON)')==1
    assert body.index('gSaveBlock.sequenceResult == 1') < body.index('GameFlag_Set(FLAG_ASH_JENNA_BILIBIN_WON)') < body.index('Field_RequestBattleFromEncounterTable')
    assert 'if (!GameFlag_Get(FLAG_WEYARD_ASH_EARLY))' in body
    assert 'MsgAshBilibinRecall' in body and 'MsgAshBilibinIsaacBefore' in body and 'MsgAshBilibinIsaacAfter' in body
    assert 'Event_SetDefeatDestination(-1, -1)' in body
    assert 'Battle_SetType(BATTLE_TYPE_SCRIPTED)' in body
    assert 'ResourceId_SnowfieldBackdrop' in body


def test_new_dialogue_layout():
    text=entries((ROOT/'games/tbs/text/en.po').read_text())
    for i in range(13703,13708):
        page=text[str(i)][1].removesuffix('{end_wait}').split(r'\n')
        assert len(page)<=3 and max(map(len,page))<=27
