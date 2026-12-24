"""R363: exact gate, generated Eventforge scope, append-only dialogue."""
import json,re,subprocess
from test_pass295_continuity import ROOT,SC,section,run_c
from round_source_scope import at, catalogue_delta, changed_games, live_function
TIP="554d6c0dec"
BASE='95a4206a02'
FLAG='FLAG_JEZERA_EMPYROR_XIAN_MET'

def prior(path): return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT,text=True)

def test_exact_gate_exhaustive():
    relief=section('xian.c','static s32 Xian_ReliefAvailable(void)','// Independent, optional pre-Altin presence').replace('FLAG_IN_PARTY(MIA)','FLAG_MIA_PRESENT')
    gate=live_function('xian.c','Xian_EmpyrorAvailable')
    names=list(dict.fromkeys(re.findall(r'GameFlag_Get\((FLAG_\w+)\)',relief+gate)))
    req=['FLAG_SATUROS_BEATEN_AT_MERCURY','FLAG_MOONLIGHT_ATTACK_SEEN','FLAG_WEYARD_PAIR_EARLY'];forbid=['FLAG_ALTIN_MINE_FIRST_DRAIN','FLAG_HYDROS_STATUES_DEFEATED','FLAG_XIAN_HEARD_HSU_TRAPPED','FLAG_KALAY_REACHED','FLAG_COLOSSO_OVER','FLAG_DARK_KEGARE_MET',FLAG]
    expected=' && '.join(['GameFlag_Get('+v+')' for v in req]+['!GameFlag_Get('+v+')' for v in forbid]+['!(GameFlag_Get(FLAG_WEYARD_KEGARE_EARLY) && GameFlag_Get(FLAG_MIA_PRESENT) && !GameFlag_Get(FLAG_WEYARD_KEGARE_XIAN_RELIEF) && !GameFlag_Get(FLAG_KEGARE_WALKS))'])
    run_c('#include <assert.h>\ntypedef int s32;\nenum{'+','.join(names)+'};\nstatic int bits;\nstatic int GameFlag_Get(int f){return (bits>>f)&1;}\n'+relief+gate+'\nint main(void){for(bits=0;bits<'+str(1<<len(names))+';bits++)assert(!!Xian_EmpyrorAvailable()==!!('+expected+'));return 0;}')

def test_guard_and_generated_branches():
    s=(SC/'xian.c').read_text();g=live_function('xian.c','Xian_EmpyrorAvailable');e=section('xian.c','static void Xian_JezeraEmpyrorExchange(void)','static void Xian_TalkToReliefKegare')
    terms=lambda t:set(re.findall(r'(!?)GameFlag_Get\((FLAG_\w+)\)',t))
    assert terms(e.split(') return;')[0])=={('' if neg else '!',f) for neg,f in terms(g)}
    assert 'Xian_ReliefAvailable()' in e.split(') return;')[0]
    assert re.findall(r'GameFlag_Set\((FLAG_\w+)\)',e)==[FLAG]
    assert e.count('Event_ShowMessageAndWait(ACTOR_PARTY_LEADER')==4
    assert e.count('Event_ShowMessageAndWait(ACTOR_WEYARD_BURGUNDY_XIAN')==4
    assert e.count('Event_ShowMessageAndWait(ACTOR_WEYARD_MYSTERY_XIAN')==6
    assert e.rindex('MsgJezeraEmpyrorXianIsaacEnd')<e.index('GameFlag_Set('+FLAG+')')
    for d in ('east','west'):
        t=(ROOT/'docs/round363-evidence'/f'{d}-event.c').read_text();t=t[t.index('  FieldCamera_MoveWithinMapBounds'):t.index('  Event_End();')];t=re.sub(r'(  Event_ShowMessageAndWait\([^\n]+\);\n)',r'\1  Portrait_CloseWindow(0);\n  Portrait_CloseWindow(1);\n',t);t=''.join('  '+l+'\n' for l in t.splitlines());assert t in e
    assert 'Actor_ConfigureSpriteColor(ACTOR_WEYARD_MYSTERY_XIAN, SPRITE_COLOR_BLACK)' in s

def test_callback_scope():
    path='games/tbs/src/scene/suhalla_desert.c';s=at(TIP,path);old=prior(path);a=s.index('  if (GameFlag_Get('+FLAG+')) {');b=s.index('  Event_SetMessageId(MsgJezeraHeartIsaac);',a);assert s[:a]+s[b:]==old
    assert 'MsgJezeraEmpyrorHeartRecall' in s[a:b] and 'MsgJezeraEmpyrorHeartAnswer' in s[a:b]
    assert (ROOT/path).read_text().count(s[a:b])==1

def test_text_and_flag_append_only():
    catalogue_delta(BASE,TIP,9)
    p='games/tbs/include/flags.h';old=prior(p);s=(ROOT/p).read_text();assert s.startswith(old);assert s.count('#define '+FLAG+' 0xbc5')==1

def test_runtime_scope():
    changed=changed_games(BASE,TIP)
    assert set(changed)=={'games/tbs/include/flags.h','games/tbs/text/en.po','games/tbs/src/scene/xian.c','games/tbs/src/scene/import/xian.s','games/tbs/src/scene/suhalla_desert.c'}
