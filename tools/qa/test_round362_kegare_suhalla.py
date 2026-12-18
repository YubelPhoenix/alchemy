"""Exact R362 scope and chronology; native diagnostics separate."""
import re, subprocess
from test_pass295_continuity import ROOT, SC, section, run_c
from round_source_scope import catalogue_delta, changed_games, live_function, at
TIP="95a4206a02"
BASE='c3f01935fd'
def prior(path):return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT,text=True)
def test_gate_every_state():
    body=live_function('suhalla.c','Suhalla_KegareRoadAvailable').replace('FLAG_IN_PARTY(MIA)','FLAG_MIA_PRESENT')
    flags=re.findall(r'GameFlag_Get\((FLAG_\w+)\)',body)
    assert len(flags)==11 and len(set(flags))==11
    run_c('#include <assert.h>\ntypedef int s32;\nenum{'+','.join(flags)+'};\nstatic int bits;\nstatic int GameFlag_Get(int f){return (bits>>f)&1;}\n'+body+'\nint main(void){for(bits=0;bits<2048;bits++)assert(!!Suhalla_KegareRoadAvailable()==(bits==15));return 0;}')
def test_guard_and_completion():
    g=live_function('suhalla.c','Suhalla_KegareRoadAvailable');e=live_function('suhalla.c','Suhalla_KegareRoadExchange')
    terms=lambda t:set(re.findall(r'(!?)GameFlag_Get\((FLAG_\w+)\)',t.replace('FLAG_IN_PARTY(MIA)','FLAG_MIA_PRESENT')))
    assert terms(e.split(') return;')[0])=={('' if neg else '!',f) for neg,f in terms(g)}
    assert re.findall(r'GameFlag_Set\((FLAG_\w+)\)',e)==['FLAG_KEGARE_SUHALLA_MET']
    assert e.count('Event_ShowMessageAndWait(ACTOR_PARTY_LEADER')==4
    assert e.count('Event_ShowMessageAndWait(ACTOR_WEYARD_KEGARE')==6
    assert e.count('FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);')==2
    assert e.rindex('MsgKegareSuhallaFear')<e.index('GameFlag_Set(FLAG_KEGARE_SUHALLA_MET)')
    assert 'Actor_ReleaseById(ACTOR_WEYARD_KEGARE)' in e

def test_exact_lalivero_callback():
    src=at(TIP,'games/tbs/src/scene/lalivero.c');old=prior('games/tbs/src/scene/lalivero.c')
    needle='''    if (GameFlag_Get(FLAG_KEGARE_SUHALLA_MET)) {
      Event_SetMessageId(MsgKegareSuhallaMiaRecall);
      Event_ShowMessageThenWait(Lalivero_KegareSpeaker(ACTOR_MIA, framed), 0, 20);
      Event_SetMessageId(MsgKegareSuhallaAnswer);
      Event_ShowMessageThenWait(Lalivero_KegareSpeaker(actor, framed), 0, 20);
    }
'''
    assert src.count(needle)==1 and src.replace(needle,'')==old
    assert (SC/'lalivero.c').read_text().count(needle)==1

def test_append_only_dialogue_and_pre_audience_roster():
    src=(SC/'suhalla.c').read_text();old=prior('games/tbs/src/scene/suhalla.c')
    for a,b in [('struct ActorTemplate gSuhallaActorTemplates[] = {','struct ActorTemplate gSuhallaActorTemplatesLater[] = {'),('struct Trigger gSuhallaTriggers[] = {','struct Trigger gSuhallaTriggersLater[] = {')]:
        part=lambda t:t[t.index(a):t.index(b)]
        assert part(src)==part(old)
    catalogue_delta(BASE,TIP,7)

def test_runtime_scope():
    changed=changed_games(BASE,TIP)
    assert set(changed)=={'games/tbs/include/flags.h','games/tbs/text/en.po','games/tbs/src/scene/suhalla.c','games/tbs/src/scene/import/suhalla.s','games/tbs/src/scene/lalivero.c'}
