"""Approved Draft 2 section 4. Static source regression, not native acceptance."""
import json
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
SOURCE = (ROOT / 'games/tbs/src/scene/lalivero.c').read_text()
PO = (ROOT / 'games/tbs/text/en.po').read_text()
PLAN = json.loads((ROOT / 'tools/ashfall_devkit/scene/plans/r562_captain.json').read_text())
BODY = SOURCE.split('static void Lalivero_WitnessAjaExecution(void) {',1)[1].split('\n}',1)[0]
INIT = SOURCE.split('s32 Lalivero_Initialize(void) {',1)[1].split('\n}',1)[0]

def test_main_road_runs_after_briefing():
    assert INIT.index('Lalivero_WatchWoundedSoldiers();') < INIT.index('Lalivero_WitnessAjaExecution();')
    hook = INIT.split('// Mandatory on fresh world-map arrival',1)[1].split('Lalivero_SetupKegare();',1)[0]
    for flag in ('FLAG_LALIVERO_WOUNDED_SOLDIERS_SEEN', 'FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED', 'FLAG_WEYARD_AJA_EXECUTION_WITNESSED', 'FLAG_KEEP_PARTY_POSITION'):
        assert flag in hook
    assert 'FLAG_SUHALLA_GATE_ATTACK_SEEN' not in hook
    assert 'LALIVERO_FROM_WORLD_MAP_EAST' in hook and 'LALIVERO_FROM_WORLD_MAP_WEST' in hook

def test_approved_exchange_speaker_order():
    actual = re.findall(r'Event_SetMessageId\((MsgWeyardCaptain\w+)\);\s*Event_ShowMessageAndWait\((ACTOR_\w+)', BODY)
    assert actual == [(b['msg'],b['say']) for b in PLAN['beats'] if 'say' in b]
    assert BODY.index('MsgWeyardCaptainDifficulty') < BODY.index('SE_HEAVY_IMPACT') < BODY.index('MsgWeyardCaptainGaret') < BODY.index('MsgWeyardCaptainLast')
    assert 'MsgWeyardExecutionIsaacKnown' in BODY and 'MsgWeyardExecutionIsaacUnknown' in BODY

def test_legacy_cut_and_one_time_cleanup():
    assert 'EVENT(Lalivero_JezeraAjaExchange)' not in SOURCE
    assert 'MsgJezeraAjaOrder' in PO
    assert 'FLAG_JEZERA_AJA_LALIVERO_MET' not in BODY
    assert BODY.count('GameFlag_Set(FLAG_WEYARD_AJA_EXECUTION_WITNESSED)') == 1
    for actor in ('ACTOR_GARET','ACTOR_MIA','ACTOR_AJA_GUARD_WEST','ACTOR_AJA_GUARD_EAST'):
        assert BODY.index('Actor_ReleaseById('+actor+')') < BODY.index('GameFlag_Set(FLAG_WEYARD_AJA_EXECUTION_WITNESSED)')
    assert BODY.index('MsgWeyardCaptainChoice') < BODY.index('GameFlag_Set(FLAG_WEYARD_AJA_EXECUTION_WITNESSED)')
