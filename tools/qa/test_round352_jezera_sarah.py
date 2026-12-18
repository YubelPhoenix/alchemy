"""R352 optional relationship and knowledge gates; native routes separately recorded."""
from pathlib import Path
import re
ROOT = Path(__file__).resolve().parents[2]
S = (ROOT / 'games/tbs/src/scene/tolbi.c').read_text()
F = (ROOT / 'games/tbs/include/flags.h').read_text()
P = (ROOT / 'games/tbs/text/en.po').read_text()

def function(name):
    return re.search(r'^static\s+\w+\s+'+name+r'\([^;\n]*\)\s*\{.*?^}', S, re.M | re.S)[0]

def test_gate_and_persistent_flag():
    gate = function('Tolbi_JezeraSarahAvailable')
    for flag in ('FLAG_COLOSSO_OVER','FLAG_MOONLIGHT_ATTACK_SEEN','!GameFlag_Get(FLAG_DARK_SARAH_TOLBI_FOUGHT)','!GameFlag_Get(FLAG_JEZERA_SARAH_TOLBI_MET)'):
        assert flag in gate
    assert len(re.findall(r'^#define\s+\w+\s+0xbba\b', F, re.M)) == 1
    assert S.count('GameFlag_Set(FLAG_JEZERA_SARAH_TOLBI_MET)') == 1

def test_direct_isaac_sarah_and_jezera():
    s = function('Tolbi_JezeraSarahExchange')
    assert s.index('MsgJezeraSarahAsk') < s.index('MsgJezeraSarahScorn') < s.index('MsgJezeraSarahIsaac') < s.index('MsgJezeraSarahReply') < s.index('MsgJezeraSarahDismiss') < s.index('MsgJezeraSarahIsaacChoice') < s.index('MsgJezeraSarahLast') < s.index('GameFlag_Set(FLAG_JEZERA_SARAH_TOLBI_MET)')
    for ctx, actor in [('Ask','SARAH'),('Scorn','BURGUNDY'),('Isaac','PARTY_LEADER'),('Reply','BURGUNDY'),('Dismiss','SARAH'),('IsaacChoice','PARTY_LEADER'),('Last','BURGUNDY')]:
        section = s.split('Event_SetMessageId(MsgJezeraSarah'+ctx+');',1)[1].split('Event_SetMessageId(',1)[0]
        assert 'Event_ShowMessageAndWait(ACTOR_'+('TOLBI_' if actor!='PARTY_LEADER' else '')+actor in section
    assert 'MsgMoonlightTolbiAfterVisitor' in s and 'Event_End();' in s

def test_no_reveal_and_layout():
    for i, block in enumerate(re.findall(r'msgctxt "MsgJezeraSarah\w+"\nmsgid "\d+"\nmsgstr "([^\n]+)"', P)):
        assert 'Jezera' not in block and 'Empyror' not in block
        assert all(len(line)<=27 for line in block.replace('{end_wait}','').split('\\n'))
    assert i==6
