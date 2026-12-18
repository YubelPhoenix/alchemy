"""Harbor contribution is optional, one-time, and never modifies maritime terrain."""
import json, re, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='ab0f1cf09fbf34b74e01de042ea34eef42923dde'
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/quest'))
import quest_factory

def old(p): return subprocess.check_output(['git','show',f'{BASE}:{p}'],cwd=ROOT,text=True)
def current(p): return (ROOT/p).read_text()

def test_scope_and_fallback():
    p='games/tbs/src/scene/northroad.c'
    assert current(p).replace('#include "quest_veylan_signal.inc"\n','')==old(p)
    p='games/tbs/src/scene/northroad_scene_tables.inc'
    assert current(p).replace('    { TRIGGER_TALK, 8, CONDITION_ALWAYS, EVENT(QuestVeylanSignal_TalkDockhand) },\n','')==old(p)
    assert current('games/tbs/src/scene/quest_veylan_register.inc')==old('games/tbs/src/scene/quest_veylan_register.inc')
    src=current('games/tbs/src/scene/quest_veylan_signal.inc')
    assert 'QuestVeylanRegister_TalkDockhand(actor);' in src
    assert src.count('Party_AdjustCoins(-20);')==1
    assert src.index('Party_AdjustCoins(-20);') < src.index('GameFlag_Set(FLAG_VEYLAN_SIGNAL_SUPPLIED);')
    for flag in ('FLAG_VEYLAN_REGISTER_REWARDED','FLAG_ASHFALL_NAVAL_TRIAL','FLAG_ASHFALL_NAVAL_OWNED','FLAG_ASHFALL_NAVAL_EAST_DOCK'):
        assert f'GameFlag_Get({flag})' in src
    assert not re.search(r'GameFlag_(?:Set|Clear)\(FLAG_ASHFALL_NAVAL_',src)
    assert not subprocess.check_output(['git','diff',BASE,'--','games/tbs/src/map','games/tbs/src/overworld','games/tbs/src/scene/world_map.c'],cwd=ROOT)

def test_quest_paths_and_append_only_catalogue():
    cfg=json.loads(current('docs/quests/veylan_signal.json'))
    paths=quest_factory.simulate_paths(cfg)
    for name in ('golden','decline'):
        assert paths[name]['final'].coins==80
        assert 'supplied' in paths[name]['final'].flags
    assert paths['decline']['visits'][0]['after'].coins==100
    p='games/tbs/text/en.po';a=old(p);b=current(p)
    assert b.startswith(a.rstrip('\n'))
    extra=b[len(a.rstrip('\n')):]
    msgs=re.findall(r'^msgctxt "(\w+)"\nmsgid "(\d+)"\nmsgstr "(.*)"$',extra,re.M)
    assert len(msgs)==5
    for _,_,s in msgs:
        for page in re.sub(r'\{end_(?:now|wait)\}$','',s).split('{page_break}'):
            lines=page.split(r'\n'); assert len(lines)<=3 and max(map(len,lines))<=27
