"""Eldermere local branch consequence, not a public route or whole-region approval."""
import json, re, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
BASE = 'dbbcbc0385'
SCENE = 'games/tbs/src/scene/'

def old(p): return subprocess.check_output(['git','show',f'{BASE}:{p}'],cwd=ROOT,text=True)
def read(p): return (ROOT/p).read_text()

def test_owned_scope():
    p=SCENE+'northroad.c'; t=read(p)
    t=re.sub(r'/\* Eldermere choice consequences: generated quest remains unchanged\. \*/.*?(?=/\* Local inn uses)', '',t,flags=re.S)
    t=t.replace('if (NORTHROAD_SCENE_IS(NorthroadEldermere)) {\n        GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);\n        Northroad_EldermereRestoreConsequence();\n    }','if (NORTHROAD_SCENE_IS(NorthroadEldermere)) { GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA); }')
    assert t==old(p)
    p=SCENE+'northroad_scene_tables.inc'
    assert read(p).replace('EVENT(Northroad_TalkEldermerePetitioner)','EVENT(QuestEldermereLevy_TalkPetitioner)',1)==old(p)
    for p in (SCENE+'quest_eldermere_levy.inc',SCENE+'quest_varethia_hearing.inc',SCENE+'quest_varethia_return.inc','games/tbs/include/flags.h'):
        assert read(p)==old(p)

def test_branch_guard_and_clearance():
    t=read(SCENE+'northroad.c')
    assert 'if (!wasResolved && GameFlag_Get(FLAG_ELDERMERE_LEVY_RESOLVED))' in t
    assert 'if (GameFlag_Get(FLAG_ELDERMERE_LEVY_NAMED)) Northroad_EldermereNamedConsequence();' in t
    assert 'else Northroad_EldermereSealedConsequence();' in t
    assert 'if (!GameFlag_Get(FLAG_ELDERMERE_LEVY_RESOLVED)) return;' in t
    assert 'dx > -24 && dx < 24 && dz > -24 && dz < 24) x += 48' in t

def test_append_only_dialogue():
    p='games/tbs/text/en.po'; text=read(p); base=old(p);assert text.startswith(base)
    extra=text[len(base):]
    assert re.findall(r'^msgid "(\d+)"',extra,re.M)==['13487','13488']
    for line in re.findall(r'^msgstr "(.*)"',extra,re.M):
        rows=line.replace('{end_wait}','').split('\\n');assert len(rows)<=3 and max(map(len,rows))<=27

def test_config_progression_contract_retains_original():
    p='docs/quests/eldermere_levy.json'; current=json.loads(read(p)); contract=current.pop('progression_review')
    assert current==json.loads(old(p))
    assert set(contract['goals'])=={'named','sealed'}
    assert contract['award_limits']=={'coins':0}
