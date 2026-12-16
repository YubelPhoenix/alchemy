"""Pin Sarah's post-Venus eyewitness relay and its independent spar gate."""
from pathlib import Path
import re
ROOT = Path(__file__).resolve().parents[2]

def test_venus_witness_relay_and_repeat_gate():
    s=(ROOT/'games/tbs/src/scene/lalivero.c').read_text()
    s=s[s.index('static void Lalivero_TalkToSarah(void) {'):s.index('static s32 Lalivero_KegareActor(void)')]
    gate=re.search(r'if \(GameFlag_Get\(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED\) &&\s*!GameFlag_Get\(FLAG_WEYARD_SARAH_VENUS_FALL_SHARED\)\) \{([^}]+)\}',s)
    assert gate is not None
    assert gate[1].index('SARAH_ISAAC_SAYS(MsgWeyardSarahVenusFallReport)') < gate[1].index('SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahVenusFallReply)') < gate[1].index('GameFlag_Set(FLAG_WEYARD_SARAH_VENUS_FALL_SHARED)')
    assert s.index('MsgWeyardSarahLaliveroHome') < gate.start() < gate.end() < s.index('MsgWeyardSarahSearchBoats') < s.index('MsgWeyardSarahSparChoice') < s.index('SARAH_START_BATTLE(3, SceneId_Lalivero)')
    assert s.count('MsgWeyardSarahVenusFallReport') == s.count('MsgWeyardSarahVenusFallReply') == 1
    assert s.count('GameFlag_Set(FLAG_WEYARD_SARAH_VENUS_FALL_SHARED)')==1
    flags=(ROOT/'games/tbs/include/flags.h').read_text()
    assert re.findall(r'#define\s+(\w+)\s+0xb39\b',flags)==['FLAG_WEYARD_SARAH_VENUS_FALL_SHARED']
    aerie=(ROOT/'games/tbs/src/scene/venus_lighthouse_aerie.c').read_text()
    assert aerie.index('VenusLighthouseAerie_PlayShebasFall();') < aerie.index('GameFlag_Set(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED);')

def test_venus_report_does_not_assert_family_or_survival():
    s=(ROOT/'games/tbs/text/en.po').read_text()
    report=re.search(r'msgctxt "MsgWeyardSarahVenusFallReport"\nmsgid "12742"\nmsgstr "([^\n]+)"',s)[1].replace(r'\n',' ').replace('{page_break}',' ')
    reply=re.search(r'msgctxt "MsgWeyardSarahVenusFallReply"\nmsgid "12743"\nmsgstr "([^\n]+)"',s)[1].replace(r'\n',' ')
    assert 'Sheba fell at Venus Lighthouse. Felix went after her.' in report
    assert 'We lost sight of them both.' in report
    assert 'look for both' in reply and "We don't know what happened to them." in reply
    assert not re.search(r'\b(sister|daughter|mother|alive|dead)\b',report+' '+reply,re.I)
