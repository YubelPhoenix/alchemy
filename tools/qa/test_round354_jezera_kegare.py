"""R354 dialogue gates and speaker ordering; native evidence recorded separately."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[2]
S=(ROOT/'games/tbs/src/scene/lalivero.c').read_text()
F=(ROOT/'games/tbs/include/flags.h').read_text()
P=(ROOT/'games/tbs/text/en.po').read_text()
def fn(name):
    return re.search(r'^static\s+\w+\s+'+name+r'\([^;\n]*\)\s*\{.*?^}', S,re.M|re.S)[0]
def test_prerequisites():
    t=fn('Lalivero_JezeraKegareAvailable')
    for flag in ['FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED','FLAG_COLOSSO_OVER','FLAG_MOONLIGHT_ATTACK_SEEN','FLAG_WEYARD_KEGARE_LALIVERO_TRUST']:
        assert 'GameFlag_Get('+flag+')' in t
    for flag in ['FLAG_DARK_KEGARE_MET','FLAG_DARK_KEGARE_BEATEN','FLAG_DARK_KEGARE_PENDING','FLAG_DARK_KEGARE_WON','FLAG_JEZERA_KEGARE_LALIVERO_MET']:
        assert '!GameFlag_Get('+flag+')' in t
    assert len(re.findall(r'^#define\s+\w+\s+0xbbb\b',F,re.M))==1
    assert S.count('GameFlag_Set(FLAG_JEZERA_KEGARE_LALIVERO_MET)')==1

def test_active_isaac_and_separate_battle():
    t=fn('Lalivero_JezeraKegareExchange')
    ordered=[('Scorn','BURGUNDY_AFTER_VENUS'),('Retort','KEGARE_AFTER_VENUS'),('Isaac','PARTY_LEADER'),('Kegare','KEGARE_AFTER_VENUS'),('Jezera','BURGUNDY_AFTER_VENUS'),('IsaacReply','PARTY_LEADER'),('KegareReply','KEGARE_AFTER_VENUS')]
    last=0
    for msg,actor in ordered:
        start=t.index('Event_SetMessageId(MsgJezeraKegare'+msg+');'); assert start>last; last=start
        section=t[start:].split('Event_SetMessageId(',2)[1]
        assert 'Event_ShowMessageAndWait(ACTOR_'+actor in section
    assert last<t.index('GameFlag_Set(FLAG_JEZERA_KEGARE_LALIVERO_MET)')
    assert 'Field_RequestBattle' not in t
    assert 'MsgMoonlightLaliveroAfterVisitor' in t

def test_witness_callback_and_name_order():
    t=fn('Lalivero_TalkToKegare')
    gate=t.index('if (GameFlag_Get(FLAG_WEYARD_KEGARE_LALIVERO_TRUST) &&\n        GameFlag_Get(FLAG_JEZERA_KEGARE_LALIVERO_MET))')
    mia=t.index('MsgJezeraKegareChallengeMia'); reply=t.index('MsgJezeraKegareChallengeKegare')
    assert gate<mia<reply<t.index('MsgWeyardKegareReunionName')
    assert 'Lalivero_KegareSpeaker(ACTOR_MIA, framed)' in t[mia:reply]
    assert 'Lalivero_KegareSpeaker(actor, framed)' in t[reply:t.index('MsgWeyardKegareReunionName')]

def test_no_reveal_and_layout():
    messages=re.findall(r'msgctxt "MsgJezeraKegare\w+"\nmsgid "(\d+)"\nmsgstr "([^\n]+)"',P)
    assert [int(i) for i,_ in messages]==list(range(13515,13524))
    for _,msg in messages:
        assert 'Jezera' not in msg and 'Empyror' not in msg
        # A name is measured as the layout rule measures it, eight columns.
        lines=msg.replace('{end_wait}','').replace('{actor_name:1}','X'*8).split('\\n')
        assert len(lines)<=3 and all(len(l)<=27 for l in lines)
