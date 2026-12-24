"""Altin west exit: exact-source eligibility and event ordering; not native acceptance."""
from test_pass295_continuity import ROOT, run_c, section
from test_pass457_xian_aftercare import entries


def test_eligibility_and_supply_precedence():
    body = section('altin_peak.c', 'static s32 AltinPeak_KegareGateEligible(void)', 'static void AltinPeak_StageKegare')
    run_c('''#include <assert.h>
typedef int s32;
enum{FLAG_HYDROS_STATUES_DEFEATED,FLAG_ALTIN_PEAK_LIFTING_GEM,MIA_PRESENT,
FLAG_KEGARE_ALTIN_GATE_WON,FLAG_LAMAKAN_MANTICORE_BEATEN,FLAG_KALAY_REACHED,
FLAG_COLOSSO_OVER,FLAG_DARK_KEGARE_MET,FLAG_KEGARE_WALKS,FLAG_KEGARE_ALTIN_GATE_PENDING};
#define FLAG_IN_PARTY(x) MIA_PRESENT
static int mask,supply;
static int GameFlag_Get(int f){return (mask>>f)&1;}
static void GameFlag_Set(int f){mask|=1<<f;}
static void GameFlag_Clear(int f){mask&=~(1<<f);}
static int AltinPeak_SupplyActive(void){return supply;}
'''+body+'''int main(void){for(int i=0;i<512;i++)for(supply=0;supply<2;supply++){
mask=i; assert(!!AltinPeak_KegareGateEligible()==(i==7));
AltinPeak_UpdateKegareGate();assert(GameFlag_Get(FLAG_KEGARE_ALTIN_GATE_PENDING)==(i==7&&!supply));
assert((mask&511)==i);}return 0;}''')


def test_gate_and_return_are_distinct():
    text=(ROOT/'games/tbs/src/scene/altin_peak.c').read_text()
    assert text.count('GameFlag_Set(FLAG_KEGARE_ALTIN_GATE_WON)')==1
    assert text.index('gSaveBlock.entrance == ENTRANCE_AFTER_KEGARE &&') < text.index('GameFlag_Set(FLAG_KEGARE_ALTIN_GATE_WON)')
    event=section('altin_peak.c','static void AltinPeak_ChallengeKegare(void)', 'static s32 AltinPeak_SupplyVictory')
    assert 'ENCOUNTER_ZONE_KEGARE_MOGALL, 1' in event
    assert 'gFieldWork->encounter == FORMATION_KEGARE_ALTIN' in event
    assert 'Event_SetDefeatDestination(-1, -1)' in event
    assert 'Event_AskYesNo' not in event
    trigger=text[text.index('struct Trigger gAltinPeak_WestExitTriggers[] = {'):]
    assert trigger.index('EVENT(AltinPeak_ChallengeSupplyGuard)') < trigger.index('EVENT(AltinPeak_ChallengeKegare)') < trigger.index('ALTIN_PEAK_WEST_EXIT_TO_WORLD_MAP')
    assert 'IF_FLAG_SET(FLAG_KEGARE_ALTIN_GATE_PENDING)' in trigger


def test_dialogue_layout():
    text=entries((ROOT/'games/tbs/text/en.po').read_text())
    for i in range(13715,13722):
        page=text[str(i)][1].removesuffix('{end_wait}').split(r'\n')
        assert len(page)<=3 and max(map(len,page))<=27
