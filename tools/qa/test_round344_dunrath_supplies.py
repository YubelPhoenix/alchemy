"""Scoped regression: optional rescue supplies do not change unrelated game source."""
from pathlib import Path
import subprocess, re
ROOT=Path(__file__).resolve().parents[2]
BASE='64b1882ee7'
SCENE='games/tbs/src/scene/northroad.c'
def prior(p): return subprocess.check_output(['git','show',f'{BASE}:{p}'],cwd=ROOT,text=True)
def current(p): return (ROOT/p).read_text()
def test_only_warder_talk_changed():
    start='static void Northroad_DunrathTalkWarder('; end='/// Lead the freed prisoner'
    old,new=prior(SCENE),current(SCENE)
    assert old[:old.index(start)]==new[:new.index(start)]
    assert old[old.index(end):]==new[new.index(end):]
    for p in ('games/tbs/src/scene/quest_dunrath_records.inc','games/tbs/src/scene/northroad_scene_tables.inc','games/tbs/src/game/enemies.c','games/tbs/src/game/item_table.c'):
        assert prior(p)==current(p)
def test_reward_is_rescue_guarded_retry_safe():
    s=current(SCENE).split('static void Northroad_DunrathTalkWarder(',1)[1].split('/// Lead the freed prisoner',1)[0]
    assert s.index('GameFlag_Get(FLAG_DUNRATH_PRISONER_RESCUED)')<s.index('GameFlag_Get(FLAG_DUNRATH_RESCUE_SUPPLIES)')<s.index('PartyInventory_Add(ITEM_SLEEP_BOMB) == -1')<s.index('GameFlag_Set(FLAG_DUNRATH_RESCUE_SUPPLIES)')
    assert s.count('PartyInventory_Add(ITEM_SLEEP_BOMB)')==1
    assert 'else {\n                GameFlag_Set(FLAG_DUNRATH_RESCUE_SUPPLIES);' in s
    assert 'MsgDunrathRescueSuppliesFull' in s
def test_append_only_messages_and_flags():
    for p in ('games/tbs/include/flags.h','games/tbs/text/en.po'): assert current(p).startswith(prior(p))
    assert '#define FLAG_DUNRATH_RESCUE_SUPPLIES 0xbb8' in current('games/tbs/include/flags.h')
    added=current('games/tbs/text/en.po')[len(prior('games/tbs/text/en.po')):]
    for msg in re.findall(r'^msgstr "(.*)\{end_wait\}"$',added,re.M):
        assert len(msg.split(r'\n'))<=3 and all(len(x)<=27 for x in msg.split(r'\n'))
    assert added.count('msgctxt ')==3
