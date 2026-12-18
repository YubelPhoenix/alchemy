"""Exact-source host tests; native staging and difficulty require ROM replay."""
from test_pass295_continuity import ROOT, run_c, section
from test_pass457_xian_aftercare import entries


def test_heart_gate_eligibility_all_flag_combinations():
    body = section('gondowan_cave.c', 'static s32 GondowanCave_HeartEligible(void)', 'static void GondowanCave_StageHeart')
    run_c('''#include <assert.h>
typedef int s32;
enum{FLAG_BABI_SPOKE_AFTER_COLOSSO,FLAG_BABI_LIGHTHOUSE_IODEM_ARRIVED,
FLAG_VENUS_LIGHTHOUSE_LIT,FLAG_DARK_HEART_BEATEN,FLAG_HEART_GONDOWAN_WON,
FLAG_WEYARD_GONDOWAN_DISPATCH_PENDING,FLAG_WEYARD_GONDOWAN_DISPATCH_SENT};
static int mask;
static int GameFlag_Get(int f){return (mask>>f)&1;}
'''+body+'''int main(void){for(mask=0;mask<128;mask++){
assert(!!GondowanCave_HeartEligible()==((mask&31)==1 && (mask&96)!=0));}return 0;}''')


def test_separate_victory_and_dispatch_flags():
    text = (ROOT/'games/tbs/src/scene/gondowan_cave.c').read_text()
    entry = section('gondowan_cave.c','static void GondowanCave_ChallengeHeart(void)', 'static void GondowanCave_HeartAftermath(void)')
    assert 'Event_AskYesNo' not in entry
    assert 'Event_SetDefeatDestination(-1, -1)' in entry
    assert 'FORMATION_HEART_GONDOWAN' in entry
    assert 'GameFlag_Set(FLAG_HEART_GONDOWAN_WON)' not in entry
    assert text.count('GameFlag_Set(FLAG_HEART_GONDOWAN_WON)') == 1
    assert 'gSaveBlock.entrance == GONDOWAN_FROM_HEART_BATTLE &&\n          gSaveBlock.sequenceResult == 1' in text
    assert 'GameFlag_Set(FLAG_DARK_HEART_BEATEN)' not in text
    aftermath = section('gondowan_cave.c','static void GondowanCave_HeartAftermath(void)', '/// Leaving GondowanCave by GONDOWAN_CAVE_TO_WORLD_MAP_EAST')
    assert 'GondowanCave_DispatchPending()' in aftermath
    assert 'GondowanCave_DispatchChoose();' in aftermath
    assert 'FLAG_WEYARD_GONDOWAN_TRACKS' in aftermath and 'FLAG_WEYARD_GONDOWAN_SEAL' in aftermath
    trigger = text[text.index('struct Trigger gGondowanPassageTriggersWithIodem[] = {'):]
    assert trigger.index('EVENT(GondowanCave_ChallengeHeart)') < trigger.index('EVENT(GondowanCave_DispatchGate)') < trigger.index('GONDOWAN_PASSAGE_TO_WORLD_MAP_SOUTH')


def test_heart_dialogue_native_layout():
    table=entries((ROOT/'games/tbs/text/en.po').read_text())
    for i in range(13722,13728):
        page=table[str(i)][1].removesuffix('{end_wait}').split(r'\n')
        assert len(page)<=3 and max(map(len,page))<=27
