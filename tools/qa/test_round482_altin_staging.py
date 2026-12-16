"""R482: exact generated staging-only delta; preserve transaction and actor cleanup."""
import re
from round_source_scope import ROOT, at, function, live_function
BASE='b7d89abd3313138991d610972fb47500d4f82269'
PATH='games/tbs/src/scene/altin.c'

def wrapped(t):
    t=t[t.index('  FieldCamera_MoveWithinMapBounds'):t.index('  Event_End();')]
    t=re.sub(r'(  Event_ShowMessageAndWait\((ACTOR_WEYARD_SARAH_ALTIN)[^\n]+;\n)',r'  GameFlag_Set(FLAG_DARK_SARAH_SPEAKING);\n\1  GameFlag_Clear(FLAG_DARK_SARAH_SPEAKING);\n',t)
    t=re.sub(r'(  Event_ShowMessageAndWait\([^\n]+;\n)',r'\1  Portrait_CloseWindow(0);\n  Portrait_CloseWindow(1);\n',t)
    return ''.join('  '+line+'\n' for line in t.splitlines())

def test_exact_scene_scope_and_generated_branches():
    source=(ROOT/PATH).read_text()
    for d in ('east','west','north','south'):
        a=wrapped((ROOT/f'docs/round476-evidence/{d}-event.c').read_text())
        b=wrapped((ROOT/f'docs/round482-evidence/{d}-event.c').read_text())
        assert source.count(b)==1
        source=source.replace(b,a,1)
    assert source==at(BASE,PATH)
    body=live_function('altin.c','Altin_SarahKegareExchange')
    prior=function(at(BASE,PATH),'Altin_SarahKegareExchange')
    for pattern in (r'Event_SetMessageId\([^\n]+',r'GameFlag_(?:Get|Set|Clear)\([^\n]+',r'Event_ShowMessageAndWait\([^\n]+'):
        assert re.findall(pattern,body)==re.findall(pattern,prior)
    assert body.count('PIXELS(328)')==4
    assert body.count('Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 200, 296)')==1
    assert body.count('Actor_WalkToAndWait(ACTOR_WEYARD_SARAH_ALTIN, 200, 272)')==4
