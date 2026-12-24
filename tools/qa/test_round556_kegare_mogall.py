"""Early compulsory encounter is independent of the late fight and save flags."""
from test_pass295_continuity import ROOT, SC, run_c, section
from test_pass457_xian_aftercare import entries


def test_entry_gate_exact_truth_table():
    body = section('mogall_forest.c', 'static s32 MogallForest_ShouldMeetKegare(void)', 'static void MogallForest_FinishKegare')
    run_c('''#include <assert.h>
typedef int s32;
enum{FLAG_KEEP_PARTY_POSITION,FLAG_DARK_MIA_REUNITED,FLAG_MIA_PRESENT,FLAG_WEYARD_KEGARE_EARLY,FLAG_COLOSSO_OVER,FLAG_KEGARE_WALKS};
enum{MOGALL_FOREST_SIGN_FROM_WORLD_MAP=0,MOGALL_FOREST_SIGN_AFTER_KEGARE=10};
#define FLAG_IN_PARTY(x) FLAG_MIA_PRESENT
static struct {int entrance;} gSaveBlock;
static int mask;
static int GameFlag_Get(int x){return (mask>>x)&1;}
'''+body+'''
int main(void){for(int e=0;e<12;e++)for(mask=0;mask<64;mask++){
gSaveBlock.entrance=e;assert(!!MogallForest_ShouldMeetKegare()==((e==0||e==10)&&mask==6));}return 0;}
''')


def test_victory_only_completion_and_concealed_identity():
    scene = section('mogall_forest.c', 'static void MogallForest_MeetKegare(void)', '// Optional witness, never a gate')
    assert scene.count('GameFlag_Set(FLAG_WEYARD_KEGARE_EARLY)') == 1
    assert scene.count('GameFlag_Set(FLAG_KEGARE_MOGALL_WON)') == 1
    assert scene.index('gSaveBlock.sequenceResult == 1') < scene.index('GameFlag_Set(FLAG_KEGARE_MOGALL_WON)') < scene.index('GameFlag_Set(FLAG_WEYARD_KEGARE_EARLY)')
    assert scene.index('gSaveBlock.sequenceResult == 1') < scene.index('GameFlag_Set(FLAG_WEYARD_KEGARE_EARLY)') < scene.index('Field_RequestBattleFromEncounterTable')
    assert 'Battle_SetType(BATTLE_TYPE_SCRIPTED)' in scene
    assert 'Event_SetDefeatDestination(-1, -1)' in scene
    assert 'ENCOUNTER_ZONE_KEGARE_MOGALL, 0' in scene
    assert 'MsgKegareImilMogallRecall' in scene
    assert 'MsgKegareMogallIsaacAfter' in scene
    party = (ROOT / 'games/tbs/src/game/game/party.c').read_text()
    assert '(index == ENEMY_ROW_KEGARE_MOGALL || index == ENEMY_ROW_KEGARE_ALTIN) ? MsgEnemyMiaDouble' in party
    assert 'index == ENEMY_ROW_KEGARE_CAMPAIGN ? 104 + MsgEnemyName' in party
    text = entries((ROOT / 'games/tbs/text/en.po').read_text())
    for i in range(13697,13703):
        page = text[str(i)][1].removesuffix('{end_wait}').replace('{actor_name:1}', 'X' * 8).split(r'\n')
        assert len(page) <= 3 and max(map(len,page)) <= 27
