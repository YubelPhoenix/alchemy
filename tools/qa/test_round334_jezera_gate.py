"""Optional Jezera observation: exact scope and unchanged gates."""
from pathlib import Path
import subprocess,re
ROOT=Path(__file__).resolve().parents[2]
BASE='d66848717d507c2aa515c0c5c8d569d4aae20d75'
SCENE='games/tbs/src/scene/suhalla_gate.c'
TEXT='games/tbs/text/en.po'
def old(path): return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT,text=True)
def current(path): return (ROOT/path).read_text()
def body(): return current(SCENE).split('static void SuhallaGate_TalkToBurgundy(void) {')[1].split('\n}\n')[0]
def test_scoped_scene():
    s=current(SCENE)
    s=re.sub(r'/\* Optional visitor: observe the existing wounded-guard healing branch\..*?^}\n\n','',s,flags=re.M|re.S)
    s=s.replace('IF_FLAG_SET(FLAG_MOONLIGHT_ATTACK_SEEN), EVENT(SuhallaGate_TalkToBurgundy) }','IF_FLAG_SET(FLAG_MOONLIGHT_ATTACK_SEEN), MSGNO(MsgMoonlightGateVisitor) }')
    assert s==old(SCENE)
def test_only_append_dialogue():
    a=old(TEXT); b=current(TEXT); assert b.startswith(a)
    tail=b[len(a):]; assert re.findall(r'msgid "(\d+)"',tail)==['13478','13479']
    for t in re.findall(r'msgstr "(.*?)\{end_wait\}"',tail):
        lines=t.split(r'\n'); assert len(lines)<=3 and max(map(len,lines))<=27

def test_guard_and_fallback():
    b=body(); assert 'GameFlag_Get(FLAG_SUHALLA_GATE_ATTACK_SEEN) &&\n      Actor_GetById(ACTOR_EAST_GUARD)' in b
    assert 'GameFlag_Get(FLAG_WEYARD_GATE_PLY_AID) ?\n        MsgMoonlightGateHealed : MsgMoonlightGateHealingHint' in b
    assert 'else {\n    Event_SetMessageId(MsgMoonlightGateVisitor)' in b
    assert b.count('Event_Start();')==b.count('Event_End();')==1
    assert not any(x in b for x in ('GameFlag_Set','GameFlag_Clear','PartyInventory','Field_RequestBattle','Actor_Walk'))
def test_staging_matches_plan():
    b=body(); assert b.index('Actor_FaceActor(ACTOR_GATE_BURGUNDY, ACTOR_EAST_GUARD, 0)') < b.index('Event_WaitFrames(12)') < b.index('Actor_FaceActor(ACTOR_GATE_BURGUNDY, ACTOR_PARTY_LEADER, 0)') < b.index('Event_SetMessageId(')
