"""R360 early separate Heart/High Empyror contact, exact source contracts."""
import re, subprocess
from test_pass295_continuity import ROOT, SC, section, run_c
from round_source_scope import at, function, live_function, catalogue_delta
TIP="ab9c68d80c"

def test_exact_gate_all_states():
    body=live_function('imil.c','Imil_PairLightAvailable')
    flags=re.findall(r'GameFlag_Get\((FLAG_\w+)\)', body)
    assert len(flags)==10 and len(set(flags))==10
    assert flags[0]=='FLAG_SATUROS_BEATEN_AT_MERCURY'
    assert flags[-1]=='FLAG_WEYARD_PAIR_IMIL_MET'
    run_c('#include <assert.h>\ntypedef int s32;\nenum{'+','.join(flags)+'};\nstatic int bits;\nstatic int GameFlag_Get(int f){return (bits>>f)&1;}\n'+body+'\nint main(void){for(bits=0;bits<1024;bits++)assert(!!Imil_PairLightAvailable()==(bits==1));return 0;}')

def test_event_guard_matches_template_and_speakers():
    gate=live_function('imil.c','Imil_PairLightAvailable')
    event=live_function('imil.c','Imil_PairLightInquiry')
    actual=set(re.findall(r'(!?)GameFlag_Get\((FLAG_\w+)\)',event.split(') return;')[0]))
    assert actual=={('' if neg else '!',flag) for neg,flag in re.findall(r'(!?)GameFlag_Get\((FLAG_\w+)\)',gate)}
    assert event.count('Event_ShowMessageThenWait(ACTOR_PARTY_LEADER')==2
    assert event.count('Event_ShowMessageThenWait(ACTOR_WEYARD_HEART_IMIL')==1
    assert event.count('Event_ShowMessageThenWait(ACTOR_WEYARD_MYSTERY_IMIL')==3
    assert re.findall(r'GameFlag_Set\((FLAG_\w+)\)',event)==['FLAG_DARK_HEART_SPEAKING','FLAG_WEYARD_PAIR_IMIL_MET']
    assert event.index('MsgWeyardImilMysteryExit')<event.index('GameFlag_Set(FLAG_WEYARD_PAIR_IMIL_MET)')
    assert event.count('Event_Start();')==event.count('Event_End();')==1

def test_callback_and_original_pair_preserved():
    for file in ('fuchin_temple.c','altin.c'):
        path='games/tbs/src/scene/'+file
        src=at(TIP,path);old=at('17e4a19911',path)
        name='FuchinTemple_EarlyPairScene' if file=='fuchin_temple.c' else 'Altin_MeetEarlyPair'
        assert live_function(file,name)==function(src,name)
        for a,b in [('MsgWeyardEarlyHeart1','MsgWeyardImilHeartRecall'),('MsgWeyardEarlyMystery1','MsgWeyardImilMysteryRecall'),('MsgWeyardEarlyPairIsaac','MsgWeyardImilIsaacRecall')]:
            needle='  if (GameFlag_Get(FLAG_WEYARD_PAIR_IMIL_MET)) {\n    Event_SetMessageId('+b+');\n  } else {\n    Event_SetMessageId('+a+');\n  }'
            assert src.count(needle)==1
            src=src.replace(needle,'  Event_SetMessageId('+a+');')
        assert src==old

def test_no_existing_dialogue_change():
    catalogue_delta('17e4a19911',TIP,9)

def test_cured_silhouettes_and_no_interlude_change():
    src=(SC/'imil.c').read_text();old=subprocess.check_output(['git','show','17e4a19911:games/tbs/src/scene/imil.c'],cwd=ROOT,text=True)
    def split(t,a,b):return t[t.index(a):t.index(b,t.index(a))]
    assert split(src,'struct ActorTemplate gImil_TownActorTemplates[] = {','struct ActorTemplate gImil_TownActorTemplatesCured[] = {')==split(old,'struct ActorTemplate gImil_TownActorTemplates[] = {','struct ActorTemplate gImil_TownActorTemplatesCured[] = {')
    assert 'Actor_ConfigureSpriteColor(ACTOR_WEYARD_HEART_IMIL, SPRITE_COLOR_BLACK)' in src
    assert 'Actor_ConfigureSpriteColor(ACTOR_WEYARD_MYSTERY_IMIL, SPRITE_COLOR_BLACK)' in src
