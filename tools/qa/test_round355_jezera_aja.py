"""R355 optional rivalry, author-canon clue, and protected execution outcome."""
from pathlib import Path
import re, json, subprocess
ROOT=Path(__file__).resolve().parents[2]
S=(ROOT/'games/tbs/src/scene/lalivero.c').read_text()
F=(ROOT/'games/tbs/include/flags.h').read_text()
P=(ROOT/'games/tbs/text/en.po').read_text()
def fn(name):
    return re.search(r'^static\s+\w+\s+'+name+r'\([^;\n]*\)\s*\{.*?^}', S,re.M|re.S)[0]
def test_prerequisites_and_commit():
    t=fn('Lalivero_JezeraAjaAvailable')
    for flag in ['FLAG_SUHALLA_GATE_ATTACK_SEEN','FLAG_LALIVERO_WOUNDED_SOLDIERS_SEEN','FLAG_MOONLIGHT_ATTACK_SEEN']:
        assert 'GameFlag_Get('+flag+')' in t
    for flag in ['FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED','FLAG_WEYARD_AJA_EXECUTION_WITNESSED','FLAG_JEZERA_AJA_LALIVERO_MET']:
        assert '!GameFlag_Get('+flag+')' in t
    assert len(re.findall(r'^#define\s+\w+\s+0xbbc\b',F,re.M))==1
    assert S.count('GameFlag_Set(FLAG_JEZERA_AJA_LALIVERO_MET)')==1
    t=fn('Lalivero_JezeraAjaExchange')
    assert t.index('MsgJezeraAjaAjaReply')<t.index('GameFlag_Set(FLAG_JEZERA_AJA_LALIVERO_MET)')
    assert 'Lalivero_WitnessAjaExecution' not in t
    assert 'MsgMoonlightLaliveroVisitor' in t

def test_active_isaac_and_separate_execution():
    t=fn('Lalivero_JezeraAjaExchange')
    ordered=[('Order','WEYARD_AJA'),('Scorn','BURGUNDY_BEFORE_VENUS'),('Aja','WEYARD_AJA'),('Isaac','PARTY_LEADER'),('Captain','WEYARD_CAPTAIN'),('Jezera','BURGUNDY_BEFORE_VENUS'),('IsaacReply','PARTY_LEADER'),('AjaReply','WEYARD_AJA')]
    last=0
    for msg,actor in ordered:
        start=t.index('Event_SetMessageId(MsgJezeraAja'+msg+');'); assert start>last; last=start
        section=t[start:].split('Event_SetMessageId(',2)[1]
        assert 'Event_ShowMessageAndWait(ACTOR_'+actor in section
    assert 'Field_RequestBattle' not in t
    t=fn('Lalivero_WitnessAjaExecution')
    old=subprocess.check_output(['git','show','fe175a958a:games/tbs/src/scene/lalivero.c'],cwd=ROOT,text=True)
    old=re.search(r'^static\s+void\s+Lalivero_WitnessAjaExecution\([^;\n]*\)\s*\{.*?^}',old,re.M|re.S)[0]
    assert re.sub(r'  if \(GameFlag_Get\(FLAG_JEZERA_AJA_LALIVERO_MET\)\) \{.*?\n  \}\n','',t,flags=re.S)==old

def test_no_reveal_and_layout():
    messages=re.findall(r'msgctxt "MsgJezeraAja\w+"\nmsgid "(\d+)"\nmsgstr "([^\n]+)"',P)
    assert [int(i) for i,_ in messages]==list(range(13524,13533))
    assert 'I once led a clan.' in P and 'nation in one stroke.' in P
    for _,msg in messages:
        assert all(w not in msg for w in ['Masanari','Hanzo','Jezera','Kou','Hakkou'])
        lines=msg.replace('{end_wait}','').split('\\n')
        assert len(lines)<=3 and all(len(l)<=27 for l in lines)
    old=subprocess.check_output(['git','show','fe175a958a:games/tbs/text/en.po'],cwd=ROOT,text=True)
    assert P.startswith(old)
