"""R361 concealed contact is independent of the original Mogall reveal."""
import re, subprocess
from test_pass295_continuity import ROOT, SC, section, run_c
from round_source_scope import catalogue_delta, live_function

def test_exact_gate_all_states():
    body=live_function('imil.c','Imil_KegareGlimpseAvailable')
    body=body.replace('FLAG_IN_PARTY(MIA)','FLAG_MIA_PRESENT')
    flags=re.findall(r'GameFlag_Get\((FLAG_\w+)\)', body)
    assert len(flags)==12 and len(set(flags))==12
    run_c('#include <assert.h>\ntypedef int s32;\nenum{'+','.join(flags)+'};\nstatic int bits;\nstatic int GameFlag_Get(int f){return (bits>>f)&1;}\n'+body+'\nint main(void){for(bits=0;bits<4096;bits++)assert(!!Imil_KegareGlimpseAvailable()==(bits==7));return 0;}')

def test_guard_and_completion():
    g=live_function('imil.c','Imil_KegareGlimpseAvailable')
    e=section('imil.c','static void Imil_KegareGlimpse(void)','static void Imil_SarahEscortTraveler(void)')
    def terms(t):return set(re.findall(r'(!?)GameFlag_Get\((FLAG_\w+)\)',t.replace('FLAG_IN_PARTY(MIA)','FLAG_MIA_PRESENT')))
    assert terms(e.split(') return;')[0])=={('' if neg else '!',f) for neg,f in terms(g)}
    assert e.count('Event_ShowMessageAndWait(ACTOR_PARTY_LEADER')==4
    assert e.count('SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT')==2
    assert e.count('SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT')==2
    assert e.count('if (approachedFromWest)')==4
    assert 'Actor_WalkToAndWait(ACTOR_WEYARD_KEGARE_IMIL, 328, 440);' in e
    assert 'Actor_WalkToAndWait(ACTOR_WEYARD_KEGARE_IMIL, 376, 440);' in e
    assert e.count('Event_ShowMessageAndWait(ACTOR_WEYARD_KEGARE_IMIL')==3
    assert e.index('MsgKegareImilExit')<e.index('GameFlag_Set(FLAG_KEGARE_IMIL_GLIMPSE)')
    assert re.findall(r'GameFlag_Set\((FLAG_\w+)\)',e)==['FLAG_KEGARE_IMIL_GLIMPSE']

def test_exact_mogall_callback_and_append_only():
    live=(SC/'mogall_forest.c').read_text();src=subprocess.check_output(['git','show','c3f01935fd:games/tbs/src/scene/mogall_forest.c'],cwd=ROOT,text=True);old=subprocess.check_output(['git','show','ab9c68d80c:games/tbs/src/scene/mogall_forest.c'],cwd=ROOT,text=True)
    needle='  if (GameFlag_Get(FLAG_KEGARE_IMIL_GLIMPSE)) {\n    Event_SetMessageId(MsgKegareImilMogallRecall);\n  } else {\n    Event_SetMessageId(MsgWeyardEarlyKegareIsaac);\n  }'
    assert src.count(needle)==1 and live.count(needle)==1
    src=src.replace(needle,'  Event_SetMessageId(MsgWeyardEarlyKegareIsaac);')
    echo=needle.replace("MsgKegareImilMogallRecall","MsgKegareImilEcho").replace("MsgWeyardEarlyKegareIsaac","MsgWeyardEarlyKegare2")
    assert src.count(echo)==1 and live.count(echo)==1 and src.replace(echo,'  Event_SetMessageId(MsgWeyardEarlyKegare2);')==old
    catalogue_delta('ab9c68d80c','c3f01935fd',7)

def test_uncured_roster_unchanged():
    src=(SC/'imil.c').read_text();old=subprocess.check_output(['git','show','ab9c68d80c:games/tbs/src/scene/imil.c'],cwd=ROOT,text=True)
    def split(t):return t[t.index('struct ActorTemplate gImil_TownActorTemplates[] = {'):t.index('struct ActorTemplate gImil_TownActorTemplatesCured[] = {')]
    assert split(src)==split(old)
    assert 'Actor_ConfigureSpriteColor(ACTOR_WEYARD_KEGARE_IMIL, SPRITE_COLOR_BLACK)' in src
