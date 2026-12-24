"""Focused source contract for the optional courtyard confrontation."""
from pathlib import Path
import re
ROOT = Path(__file__).resolve().parents[2]
SCENE = (ROOT / 'games/tbs/src/scene/babi_palace.c').read_text()
FLAGS = (ROOT / 'games/tbs/include/flags.h').read_text()
TEXT = (ROOT / 'games/tbs/text/en.po').read_text()

def function(name):
    return re.search(r'^static\s+\w+\s+' + name + r'\([^;\n]*\)\s*\{.*?^}', SCENE, re.M | re.S).group()

def test_unique_flag():
    assert re.findall(r'^#define\s+(\w+)\s+0xbaf\b', FLAGS, re.M | re.I) == ['FLAG_WEYARD_AJA_COMMANDER_MET']

def test_eligibility():
    gate = function('BabiPalace_AjaCommanderRosterAvailable')
    for flag in ['FLAG_COLOSSO_OVER']:
        assert f'GameFlag_Get({flag})' in gate
    # R351 removes the prior optional pair encounter as an eligibility gate.
    assert 'FLAG_WEYARD_PAIR_EARLY' not in gate
    for flag in ['FLAG_BABI_SPOKE_AFTER_COLOSSO','FLAG_DARK_MYSTERY_DONE','FLAG_DARK_RIFT_BEATEN','FLAG_WEYARD_AJA_COMMANDER_MET']:
        assert f'!GameFlag_Get({flag})' in gate
    assert 'FLAG_WEYARD_AJA_SUPPLY_WITNESSED' in function('BabiPalace_AjaCommanderAvailable')

def test_same_visit_and_completion():
    f = function('BabiPalace_WitnessAjaSupply')
    assert f.index('GameFlag_Set(FLAG_WEYARD_AJA_SUPPLY_WITNESSED)') < f.index('Actor_SetPosition(ACTOR_COURTYARD_COMMANDER, PIXELS(224), PIXELS(392))') < f.index('Event_End()')
    f = function('BabiPalace_AjaCommanderExchange')
    assert f.index('MsgAjaCommanderAjaOrder') < f.index('MsgAjaCommanderQuartermasterReply') < f.index('GameFlag_Set(FLAG_WEYARD_AJA_COMMANDER_MET)') < f.index('Event_End()')
    assert 'leader->y.part.pixel == 0' in f
    assert 'SPRITE_COLOR_NORMAL | SPRITE_COLOR_BLINK' in f
    assert 'PIXELS(-64), PIXELS(-64)' in f

def test_dialogue_fit():
    pages = re.findall(r'msgctxt "MsgAjaCommander\w+"\nmsgid "(\d+)"\nmsgstr "([^\n]+)"', TEXT)
    assert [int(n) for n,_ in pages] == list(range(13448,13459)) + list(range(13504,13508))
    for _, page in pages:
        lines = re.sub(r'\{[^}]+\}', '', page).split(r'\n')
        assert len(lines) <= 3
        assert all(len(line) <= 27 for line in lines)
        assert 'Empyror' not in page

def test_persistent_replies():
    for actor, msg in [('AJA','AjaAfter'),('QUARTERMASTER','QuartermasterAfter')]:
        assert f'TRIGGER_TALK, ACTOR_COURTYARD_{actor}, IF_FLAG_SET(FLAG_WEYARD_AJA_COMMANDER_MET), MSGNO(MsgAjaCommander{msg})' in SCENE


def test_isaac_addresses_commander_before_departure():
    f = function('BabiPalace_AjaCommanderExchange')
    assert f.index('MsgAjaCommanderAjaDefiance') < f.index('MsgAjaCommanderIsaacInterject') < f.index('MsgAjaCommanderReplyIsaac') < f.index('MsgAjaCommanderCommanderDeparture')
    assert 'Event_SetMessageId(MsgAjaCommanderIsaacInterject);\n  Event_ShowMessageAndWait(ACTOR_PARTY_LEADER' in f
    assert 'Event_SetMessageId(MsgAjaCommanderReplyIsaac);\n  Event_ShowMessageAndWait(ACTOR_COURTYARD_COMMANDER' in f


def test_suhalla_callback_after_negotiation_and_only_if_witnessed():
    source = (ROOT / 'games/tbs/src/scene/suhalla.c').read_text()
    f = re.search(r'^static void Suhalla_WitnessAjaCommand\(void\) \{.*?^}', source, re.M | re.S).group()
    assert f.index('MsgWeyardSuhallaAja04') < f.index('if (GameFlag_Get(FLAG_WEYARD_AJA_COMMANDER_MET))') < f.index('MsgAjaCommanderSuhallaAsk') < f.index('MsgAjaCommanderSuhallaReply') < f.index('GameFlag_Set(FLAG_WEYARD_AJA_COMMAND_WITNESSED)')
    assert 'Event_SetMessageId(MsgAjaCommanderSuhallaAsk);\n    Event_ShowMessageAndWait(ACTOR_PARTY_LEADER' in f
