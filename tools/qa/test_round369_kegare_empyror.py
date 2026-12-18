"""R369 forecast, progression gate and original Altin transaction."""
import re
from round_source_scope import before_round372,ROOT,at,function,live_function
from test_pass295_continuity import run_c
BASE='975cd858ff'; F='FLAG_KEGARE_EMPYROR_XIAN_MET'

def test_gate_and_exclusions():
    g=live_function('xian.c','Xian_KegareEmpyrorAvailable')
    flags=re.findall(r'GameFlag_Get\((FLAG_\w+)\)',g)
    assert len(flags)==12 and len(set(flags))==12
    assert flags[:4]==['FLAG_SATUROS_BEATEN_AT_MERCURY','FLAG_WEYARD_PAIR_EARLY','FLAG_WEYARD_KEGARE_EARLY','FLAG_WEYARD_KEGARE_XIAN_RELIEF']
    assert flags[-1]==F
    run_c('#include <assert.h>\ntypedef int s32;\nenum{'+','.join(flags)+'};\nstatic int bits,active;\nstatic int GameFlag_Get(int f){return (bits>>f)&1;}\nstatic s32 Xian_EmpyrorAvailable(void){return active&1;}\nstatic s32 Xian_AshKegareAvailable(void){return active&2;}\n'+g+'\nint main(void){for(active=0;active<4;active++)for(bits=0;bits<4096;bits++)assert(!!Xian_KegareEmpyrorAvailable()==(!active && bits==15));return 0;}')

def test_generated_dialogue_and_completion():
    s=live_function('xian.c','Xian_KegareEmpyrorExchange')
    assert '!Xian_KegareEmpyrorAvailable()' in s
    assert s.count('Event_ShowMessageAndWait(ACTOR_PARTY_LEADER')==4
    assert s.rindex('MsgKegareEmpyrorXianIsaacEnd')<s.index('GameFlag_Set('+F+')')
    assert s.count('Event_Start();')==s.count('Event_End();')==1
    assert 'Actor_ReleaseById(ACTOR_WEYARD_EMPYROR_FORECAST)' in s and 'Actor_ReleaseById(ACTOR_WEYARD_KEGARE_FORECAST)' in s
    for d in ('east','west','north','south'):
        t=(ROOT/'docs/round369-evidence'/f'{d}-event.c').read_text(); t=t[t.index('  FieldCamera_MoveWithinMapBounds'):t.index('  Event_End();')].replace('  FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);\n','')
        t=re.sub(r'(  Event_ShowMessageAndWait\([^\n]+\);\n)',r'\1  Portrait_CloseWindow(0);\n  Portrait_CloseWindow(1);\n',t)
        assert ''.join('  '+l+'\n' for l in t.splitlines()) in s

def test_callback_preserves_original():
    s=live_function('altin.c','Altin_KegareSupplies'); a=s.index('  if (GameFlag_Get('+F+')) {'); b=s.index('  Event_SetMessageId(MsgWeyardAltinKegareLeave);',a)
    assert 'MsgKegareEmpyrorAltinRecall' in s[a:b] and 'MsgKegareEmpyrorAltinReply' in s[a:b]
    assert s[:a]+s[b:]==function(at(BASE,'games/tbs/src/scene/altin.c'),'Altin_KegareSupplies')
    for name in ['Xian_AshKegareAvailable','Xian_EmpyrorAvailable','Xian_ReliefAvailable','Xian_AshKegareExchange','Xian_JezeraEmpyrorExchange']:
        assert live_function('xian.c',name)==function(at(BASE,'games/tbs/src/scene/xian.c'),name)

def test_append_only():
    p='games/tbs/text/en.po';old=at(BASE,p);new=at('7afaeb708d',p);assert new.startswith(old);assert before_round372((ROOT/p).read_text()).startswith(new)
    assert re.findall(r'msgid "(\d+)"',new[len(old):])==list(map(str,range(13642,13651)))
    for line in re.findall(r'msgstr "([^\n]*)"',new[len(old):]):
        x=line.removesuffix('{end_wait}').split(r'\n');assert len(x)<=3 and max(map(len,x))<=27
    p='games/tbs/include/flags.h';assert (ROOT/p).read_text().startswith(at(BASE,p));assert (ROOT/p).read_text().count('#define '+F+' 0xbcb')==1
