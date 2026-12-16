"""Round170: exact optional relay staging and dialogue scope."""
import json, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
BASE = '32307f5e6b972796461691c9f3f695d0ab8fb9c0'
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/scene'))
import eventforge
from round_anchor import anchored

def original(p):
    return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)

@anchored("2406249b7f08df5c9eddfd3e5fdd1a0900489ce4")
def test_eventforge_adapted_to_existing_portrait_routing():
    p='games/tbs/src/scene/kalay.c'
    old=original(p)
    ev=json.loads((ROOT/'docs/sarah/kalay-road-watch-round170.json').read_text())
    assert not eventforge.check(ev)
    generated=eventforge.to_c(ev).split('  Event_Start();\n')[1].split('  Event_End();')[0]
    generated=generated.replace('Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0);','Event_ShowMessageThenWait(ACTOR_PARTY_LEADER | SARAH_SCENE_SPEAKER_FLAGS, 0, 2);').replace('Event_ShowMessageAndWait(ACTOR_SARAH, 0);','Kalay_SarahSays();')
    a=old.index('    Event_SetMessageId(MsgSarahXianRelayIsaac);')
    b=old.index('    GameFlag_Set(FLAG_WEYARD_SARAH_XIAN_WATCH_RELAYED);',a)
    assert (ROOT/p).read_text()==old[:a]+''.join('  '+l+'\n' for l in generated.splitlines())+old[b:]

@anchored("2406249b7f08df5c9eddfd3e5fdd1a0900489ce4")
def test_only_two_existing_messages_changed():
    p='games/tbs/text/en.po'
    def messages(s):
        return dict(re.findall(r'^msgctxt "(\w+)"\nmsgid "\d+"\nmsgstr "(.*)"$',s,re.M))
    old=messages(original(p));new=messages((ROOT/p).read_text())
    assert set(old)==set(new)
    assert {k for k in old if old[k]!=new[k]}=={'MsgSarahXianRelayAnswer','MsgSarahXianRelayPlan'}
    for k in ('MsgSarahXianRelayAnswer','MsgSarahXianRelayPlan'):
        lines=new[k].removesuffix('{end_wait}').split(r'\n')
        assert len(lines)==3 and max(map(len,lines))<=27
    for p in ('games/tbs/src/scene/lalivero.c','games/tbs/include/flags.h','games/tbs/include/sarah_stage.h'):
        assert (ROOT/p).read_text()==original(p)
