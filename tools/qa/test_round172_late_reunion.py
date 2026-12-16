"""Round 172: protect old text and ensure optional reunion branch selection is independent of Rift victory."""
import re, subprocess
from pathlib import Path
from test_pass295_continuity import ROOT, section, run_c
BASE='0d379a75e2ecd357572f101c718757b28c7ceb2b'

def test_catalogue_append_only():
    p='games/tbs/text/en.po'
    old=subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
    new=(ROOT/p).read_text()
    assert new.startswith(old)
    assert len(re.findall(r'^msgctxt "MsgWeyard(?:HeartDesert|MysteryVenus)',new[len(old):],re.M))==32
    for p in ('games/tbs/include/flags.h','games/tbs/src/game/enemies.c','games/tbs/src/scene/suhalla_gate.c','games/tbs/src/scene/umbral_rift.c'):
        assert (ROOT/p).read_bytes()==subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT)

def test_recognition_flags():
    for file,start,end,checks in (
        ('suhalla_desert.c','  recognized = GameFlag_Get(FLAG_WEYARD_PAIR_EARLY)','  if (recognized) {',2),
        ('venus_lighthouse.c','  recognized = GameFlag_Get(FLAG_WEYARD_PAIR_EARLY)','  Event_SetMessageId(recognized ?',3)):
        body=section(file,start,end)
        flags=list(dict.fromkeys(re.findall(r'FLAG_\w+',body)))
        assert len(flags)==checks
        run_c('#include <assert.h>\nenum{'+','.join(flags)+'};\nstatic int mask; static int GameFlag_Get(int f){return !!(mask&(1<<f));}\nstatic int choose(void){int recognized;\n'+body+'return recognized;}\nint main(void){for(mask=0;mask<(1<<'+str(checks)+');mask++)assert(!!choose()==!!mask);return 0;}')

def test_aftermath_messages_and_mechanics():
    h=section('suhalla_desert.c','static void SuhallaDesert_HeartAftermath(void) {','static void SuhallaDesert_SetupHeart(void) {')
    m=section('venus_lighthouse.c','static void VenusLighthouse_MysteryLeaderAftermath(void) {','static void VenusLighthouse_SetupMystery(void) {')
    assert h.index('MsgWeyardHeartDesertReunionLost')<h.index('GameFlag_Set(FLAG_DARK_HEART_BEATEN)')
    assert m.index('Party_AddMember(MIA);')<m.index('MsgWeyardMysteryVenusAfterQuestion')<m.index('GameFlag_Set(FLAG_DARK_MYSTERY_DONE)')
    assert 'Event_SetMessageId(MsgDarkMystery22);' in m
    assert 'Event_SetMessageId(MsgDarkMysteryMiaAfter)' in m
