"""R359 pre-Kalay chronology, exact-source host gates and scope."""
import re, json, subprocess
from test_pass295_continuity import ROOT, SC, section, run_c


def test_exact_gate_all_states():
    body=section('altin.c','static s32 Altin_ShouldMeetSarah(void)', 'const struct ActorTemplate *Scene_GetActorTemplates(void)')
    flags=re.findall(r'GameFlag_Get\((FLAG_\w+)\)', body)
    assert len(flags)==11 and len(set(flags))==11
    assert flags[:5]==['FLAG_ALTIN_MINE_FIRST_DRAIN','FLAG_ALTIN_MINE_SECOND_DRAIN','FLAG_ALTIN_MINE_THIRD_DRAIN','FLAG_HYDROS_STATUES_DEFEATED','FLAG_WEYARD_SARAH_VAULT_MET']
    assert flags[5:]==['FLAG_LAMAKAN_MANTICORE_BEATEN','FLAG_KALAY_REACHED','FLAG_COLOSSO_OVER','FLAG_WEYARD_SARAH_KALAY_MET','FLAG_DARK_SARAH_FOUGHT','FLAG_SARAH_ALTIN_MET']
    run_c('#include <assert.h>\ntypedef int s32;\nenum{'+','.join(flags)+'};\nstatic int bits;\nstatic int GameFlag_Get(int f){return (bits>>f)&1;}\n'+body+'\nint main(void){for(bits=0;bits<2048;bits++)assert(!!Altin_ShouldMeetSarah()==(bits==31));return 0;}')


def test_event_guard_matches_template_and_speakers():
    gate=section('altin.c','static s32 Altin_ShouldMeetSarah(void)', 'const struct ActorTemplate *Scene_GetActorTemplates(void)')
    event=section('altin.c','static void Altin_SarahRoadExchange(void)', 'static void Altin_KegareSupplies(void)')
    actual=set(re.findall(r'(!?)GameFlag_Get\((FLAG_\w+)\)',event.split(') return;')[0]))
    assert actual=={('' if neg else '!',flag) for neg,flag in re.findall(r'(!?)GameFlag_Get\((FLAG_\w+)\)',gate)}
    assert event.count('Event_ShowMessageThenWait(ACTOR_PARTY_LEADER')==2
    assert event.count('Event_ShowMessageThenWait(ACTOR_WEYARD_SARAH_ALTIN')==3
    assert re.findall(r'GameFlag_Set\((FLAG_\w+)\)',event)==['FLAG_DARK_SARAH_SPEAKING']*3+['FLAG_SARAH_ALTIN_MET']
    assert event.index('MsgSarahAltinReply')<event.index('GameFlag_Set(FLAG_SARAH_ALTIN_MET)')
    assert event.count('Event_Start();')==event.count('Event_End();')==1
    assert 'Actor_ReleaseById(ACTOR_WEYARD_SARAH_ALTIN)' in event


def test_callback_and_original_greeting_preserved():
    kalay=(SC/'kalay.c').read_text(); old=subprocess.check_output(['git','show','9fd6689d15:games/tbs/src/scene/kalay.c'],cwd=ROOT,text=True)
    addition='    if (GameFlag_Get(FLAG_SARAH_ALTIN_MET)) {\n      Event_SetMessageId(MsgSarahAltinRecall);\n      Kalay_SarahSays();\n    }\n'
    assert kalay.count(addition)==1 and kalay.replace(addition,'').replace('Event_ShowMessageThenWait(ACTOR_SARAH | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0, 20);','Event_ShowMessageThenWait(ACTOR_SARAH | SARAH_SCENE_SPEAKER_FLAGS, 0, 20);',1)==old
    assert kalay.index('MsgDarkSarahGreet')<kalay.index('MsgSarahAltinRecall')<kalay.index('MsgWeyardSarahKalayChecked')


def test_no_existing_dialogue_change():
    po=(ROOT/'games/tbs/text/en.po').read_text();old=subprocess.check_output(['git','show','9fd6689d15:games/tbs/text/en.po'],cwd=ROOT,text=True)
    assert po.startswith(old)
    # Historical R359 additions remain exact; later rounds may append their own lines.
    round359=subprocess.check_output(['git','show','17e4a19911:games/tbs/text/en.po'],cwd=ROOT,text=True)
    assert po.startswith(round359) and round359.startswith(old)
    lines=re.findall(r'msgstr "([^\n]*)"',round359[len(old):]);assert len(lines)==6
    for line in lines:
        lines=line.removesuffix('{end_wait}').split(r'\n');assert len(lines)<=3 and max(map(len,lines))<=27


def test_xian_is_before_kalay_and_new_contact_not_retroactive():
    from continuity_validator import scene_index
    scene=scene_index(); assert scene['xian.c']['order']<scene['altin.c']['order']<scene['kalay.c']['order']
    plan=json.loads((ROOT/'docs/round359-evidence/narrative-plan.json').read_text());last=plan['chronology'][-1]
    assert last['anchors']==['altin.c:Altin_SarahRoadExchange']
    assert 'FLAG_KALAY_REACHED' in last['forbidden_flags'] and 'FLAG_LAMAKAN_MANTICORE_BEATEN' in last['forbidden_flags']
    assert not any('KALAY' in f for f in last['required_flags'])
