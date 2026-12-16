"""R366 optional Xian clash: exhaustive gate, exact generated body, live callback."""
import re, subprocess
from test_pass295_continuity import ROOT,SC,run_c
from round_source_scope import live_function,at
BASE='2bec485bb9'; F='FLAG_ASH_KEGARE_XIAN_MET'

def test_gate_and_conflict():
    g=live_function('xian.c','Xian_AshKegareAvailable');flags=re.findall(r'GameFlag_Get\((FLAG_\w+)\)',g)
    assert len(flags)==11 and len(set(flags))==11
    assert flags[:3]==['FLAG_WEYARD_ASH_EARLY','FLAG_WEYARD_KEGARE_EARLY','FLAG_WEYARD_KEGARE_XIAN_RELIEF']
    assert flags[-1]==F
    run_c('#include <assert.h>\ntypedef int s32;\nenum{'+','.join(flags)+'};\nstatic int bits,active;\nstatic int GameFlag_Get(int f){return (bits>>f)&1;}\nstatic s32 Xian_EmpyrorAvailable(void){return active;}\n'+g+'\nint main(void){for(active=0;active<2;active++)for(bits=0;bits<2048;bits++)assert(!!Xian_AshKegareAvailable()==(!active && bits==7));return 0;}')

def test_generated_dialogue_and_completion():
    s=live_function('xian.c','Xian_AshKegareExchange');assert '!Xian_AshKegareAvailable()' in s
    assert s.count('Event_ShowMessageAndWait(ACTOR_PARTY_LEADER')==4
    assert s.count('Event_ShowMessageAndWait(ACTOR_WEYARD_ASH_XIAN')==6
    assert s.count('Event_ShowMessageAndWait(ACTOR_WEYARD_KEGARE_XIAN')==4
    assert s.rindex('MsgAshKegareXianIsaacEnd')<s.index('GameFlag_Set('+F+')')
    assert s.count('Event_Start();')==s.count('Event_End();')==1
    assert 'Actor_ReleaseById(ACTOR_WEYARD_ASH_XIAN)' in s and 'Actor_ReleaseById(ACTOR_WEYARD_KEGARE_XIAN)' in s
    for d in ('east','west','north','south'):
        t=(ROOT/'docs/round366-evidence'/f'{d}-event.c').read_text();t=t[t.index('  FieldCamera_MoveWithinMapBounds'):t.index('  Event_End();')].replace('  FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);\n','')
        def line(m):
            actor=m[1];flag='FLAG_DARK_ASH_JENNA_SPEAKING' if actor.startswith('ACTOR_WEYARD_ASH_XIAN') else None
            return ('  GameFlag_Set('+flag+');\n' if flag else '')+m[0]+'  Portrait_CloseWindow(0);\n  Portrait_CloseWindow(1);\n'+('  GameFlag_Clear('+flag+');\n' if flag else '')
        t=re.sub(r'  Event_ShowMessageAndWait\(([^\n]+)\);\n',line,t)
        assert ''.join('  '+l+'\n' for l in t.splitlines()) in s

def test_witness_callback_and_original_supplies():
    s=live_function('altin.c','Altin_KegareSupplies');old=at(BASE,'games/tbs/src/scene/altin.c');from round_source_scope import function
    # R369 adds a separately witnessed callback after R366. Compare the original R366 delta and keep the live branch intact.
    live=s; s=function(at('936574f8bc','games/tbs/src/scene/altin.c'),'Altin_KegareSupplies')
    a=s.index('  if (GameFlag_Get('+F+')) {');b=s.index('  Event_SetMessageId(MsgWeyardAltinKegareLeave);',a)
    assert s[a:b] in live
    assert 'MsgAshKegareAltinRecall' in s[a:b] and 'MsgAshKegareAltinAnswer' in s[a:b]
    assert s[:a]+s[b:]==function(old,'Altin_KegareSupplies')

def test_append_only_and_scope():
    p='games/tbs/text/en.po';old=at(BASE,p);s=at('936574f8bc',p);assert s.startswith(old)
    from round_source_scope import catalogue_delta
    catalogue_delta(BASE,'936574f8bc',9)
    lines=re.findall(r'msgstr "([^\n]*)"',s[len(old):]);assert len(lines)==9
    for line in lines:
        line=line.removesuffix('{end_wait}').split(r'\n');assert len(line)<=3 and max(map(len,line))<=27
    p='games/tbs/include/flags.h';old=at(BASE,p);s=(ROOT/p).read_text();assert s.startswith(old);assert s.count('#define '+F+' 0xbc8')==1
    changed=subprocess.check_output(['git','diff','--name-only',BASE,'936574f8bc','--','games'],cwd=ROOT,text=True).splitlines()
    assert set(changed)=={'games/tbs/include/flags.h','games/tbs/text/en.po','games/tbs/src/scene/xian.c','games/tbs/src/scene/altin.c'}
