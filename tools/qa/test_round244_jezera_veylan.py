"""Scope and narrative invariants for the existing optional Veylan aid interaction."""
from pathlib import Path
import subprocess, re
ROOT=Path(__file__).resolve().parents[2]
BASE='4faa30f9bb'
SCENE='games/tbs/src/scene/northroad.c'
PO='games/tbs/text/en.po'

def old(p): return subprocess.check_output(['git','show',f'{BASE}:{p}'],cwd=ROOT,text=True)
def read(p): return (ROOT/p).read_text()
def extract(t): return re.search(r'^static void Northroad_TalkBurgundyAtVeylan\(void\) \{.*?^}',t,re.M|re.S)[0]

def test_exact_scope():
    assert set(subprocess.check_output(['git','diff','--name-only',BASE,'--','games/tbs'],cwd=ROOT,text=True).splitlines())=={SCENE,PO}
    assert read(SCENE).replace(extract(read(SCENE)),extract(old(SCENE)),1)==old(SCENE)
    assert read(PO).startswith(old(PO))
    assert len(re.findall(r'^msgid "1344[4-7]"$',read(PO),re.M))==4

def test_reward_only_after_yes_and_success():
    f=extract(read(SCENE))
    assert f.index('GameFlag_Get(FLAG_MOONLIGHT_VISITOR_AID)') < f.index('MsgMoonlightVeylanIsaac') < f.index('Event_AskYesNoWithActorAnimation') < f.index('PartyInventory_GiveItem(ITEM_VIAL') < f.index('GameFlag_Set(FLAG_MOONLIGHT_VISITOR_AID)')
    assert f.count('PartyInventory_GiveItem(ITEM_VIAL')==f.count('GameFlag_Set(FLAG_MOONLIGHT_VISITOR_AID)')==1
    assert 'MsgMoonlightVeylanDecline' in f and 'MsgMoonlightVeylanVisitorFull' in f
    assert 'SPEAKER_PORTRAIT_LEFT' in f

def test_existing_gate_and_mind_read_unchanged():
    p='games/tbs/src/scene/northroad_scene_tables.inc'
    assert read(p)==old(p)
    assert 'TRIGGER_TALK, ACTOR_VEYLAN_BURGUNDY, IF_FLAG_SET(FLAG_MOONLIGHT_ATTACK_SEEN)' in read(p)
    assert 'PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_VEYLAN_BURGUNDY, IF_FLAG_SET(FLAG_MOONLIGHT_ATTACK_SEEN)' in read(p)

def test_new_lines():
    import json
    for i in range(13444,13448):
        s=re.search(fr'^msgid "{i}"\nmsgstr (.+)$',read(PO),re.M)[1]
        v=json.loads(s).split('{end_')[0]
        assert len(v.splitlines())<=3 and all(len(l)<=27 for l in v.splitlines())
        assert 'Jezera' not in v
