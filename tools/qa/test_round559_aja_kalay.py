"""Kalay Aja gate: exact-source host contracts, not native acceptance."""
from test_pass295_continuity import ROOT, run_c, section
from test_pass457_xian_aftercare import entries


def test_pending_truth_table():
    body=section('kalay_tolbi_docks.c','static s32 KalayTolbiDocks_AjaGatePending(void)', '/* Caller owns the event.')
    run_c('''#include <assert.h>
typedef int s32;
enum{FLAG_AJA_KALAY_DUEL_WON,FLAG_KALAY_DOCKS_TICKET_HANDED_OVER,FLAG_TOLBI_SHIP_REACHED_TOLBI,FLAG_COLOSSO_OVER};
static int mask;
static int GameFlag_Get(int f){return (mask>>f)&1;}
'''+body+'''int main(void){for(mask=0;mask<16;mask++)assert(!!KalayTolbiDocks_AjaGatePending()==(mask==0));return 0;}''')


def test_ticket_gate_and_win():
    body=(ROOT/'games/tbs/src/scene/kalay_tolbi_docks.c').read_text()
    start=body.index('if (KalayTolbiDocks_AjaGatePending()) {')
    assert body.index('if (ticketSlot == -1)') < start < body.index('Inventory_Discard(ticketHolder, ticketSlot)',start)
    assert 'KalayTolbiDocks_AjaGate();\n        Event_End();\n        return;' in body
    assert body.count('GameFlag_Set(FLAG_AJA_KALAY_DUEL_WON)')==1
    assert body.index('gSaveBlock.sequenceResult == 1 && KalayTolbiDocks_AjaGatePending()') < body.index('GameFlag_Set(FLAG_AJA_KALAY_DUEL_WON)')
    assert 'Event_SetDefeatDestination(-1, -1)' in body
    assert 'MsgAjaKalayGateRecall : MsgAjaKalayGateIntro' in body


def test_dispatch_restricted():
    text=(ROOT/'games/tbs/src/overworld/event_commands/requests.c').read_text()
    assert '(u32)slot > 2' in text and '(slot == 2 &&' in text
    assert 'gSaveBlock.sceneId != (s32)&SceneId_KalayDocks' in text
    assert 'GameFlag_GetFar(FLAG_AJA_KALAY_DUEL_WON)' in text
    assert 'GameFlag_GetFar(FLAG_KALAY_DOCKS_TICKET_HANDED_OVER)' in text
    assert 'work->mode != ACTOR_SYSTEM_MAP' in text and 'GameFlag_GetFar(FLAG_LINK_BATTLE)' in text


def test_dialogue_layout():
    text=entries((ROOT/'games/tbs/text/en.po').read_text())
    for i in range(13708,13715):
        page=text[str(i)][1].removesuffix('{end_wait}').split(r'\n')
        assert len(page)<=3 and max(map(len,page))<=27
