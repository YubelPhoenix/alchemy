"""Kalay's first explanation and subsequent challenge are independent of evidence relays."""
from pathlib import Path
import re
ROOT = Path(__file__).resolve().parents[2]

def test_kalay_revisit_gate_preserves_first_explanation_and_challenge():
    s=(ROOT/'games/tbs/src/scene/kalay.c').read_text()
    s=s[s.index('static void Kalay_TalkToSarah(void) {'):s.index('/// Back from Sarah\'s battle')]
    assert 'returning = GameFlag_Get(FLAG_WEYARD_SARAH_KALAY_MET) ||\n              GameFlag_Get(FLAG_WEYARD_SARAH_KALAY_NOTICE);' in s
    assert re.search(r'if \(returning\) \{[^}]*MsgWeyardSarahKalayReturn[^}]*\} else \{[^}]*MsgDarkSarahGreet[^}]*MsgWeyardSarahKalayChecked[^}]*\}',s,re.S)
    assert re.search(r'if \(!returning\) \{[^}]*MsgDarkSarahIsaac[^}]*MsgDarkSarahChallenge[^}]*\}',s,re.S)
    for flag in ('TRACKS_SHARED','UPPER_TRACE_SHARED','MOGALL_SHARED','RESCUE_SHARED','ESCORT_SHARED','MOURNHOLLOW_SHARED'):
        assert 'GameFlag_Set(FLAG_WEYARD_SARAH_'+flag+');' in s
    assert s.index('GameFlag_Set(FLAG_WEYARD_SARAH_KALAY_MET);') < s.index('FLAG_WEYARD_SARAH_TRACKS_SHARED') < s.index('MsgWeyardSarahSparChoice') < s.index('SARAH_START_BATTLE(1, SceneId_Kalay)')
    flags=(ROOT/'games/tbs/include/flags.h').read_text()
    assert re.findall(r'#define\s+(\w+)\s+0xb37\b',flags)==['FLAG_WEYARD_SARAH_KALAY_MET']
