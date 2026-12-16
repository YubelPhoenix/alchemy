"""Round238: local maritime window scope and diagnostic fixture/route safeguards."""
import ast, json, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
BASE = '82ecf385b2'
SOURCE = 'games/tbs/src/scene/lalivero.c'
RUNNER = ROOT/'tools/ashfall_devkit/runner/round238_veylan_roundtrip.py'

def base(path):
    return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT,text=True)

def test_maritime_speaker_scope():
    current=(ROOT/SOURCE).read_text(); old=base(SOURCE)
    a=current.index('    Lalivero_OrderSay(actor | SPEAKER_WINDOW_BOTTOM_BAND, MsgWeyardCoastalReliefOwned)'); b=current.index('\n  } else if (GameFlag_Get(FLAG_ASHFALL_NAVAL_TRIAL))',a)
    assert current[:a]+current[a:b].replace('actor | SPEAKER_WINDOW_BOTTOM_BAND','actor')+current[b:]==old
    assert current[a:b].count('SPEAKER_WINDOW_BOTTOM_BAND')==6
    assert current[a:b].count('GameFlag_Set(FLAG_VEYLAN_DISPATCH_RECEIVED)')==1
    assert current[a:b].count('GameFlag_Set(FLAG_VEYLAN_MEDICAL_LOADED)')==1

def test_all_quest_flags_initially_clear_and_adult_fixture():
    tree=ast.parse(RUNNER.read_text()); start=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='START' for t in n.targets))
    assert {'0xb8b','0xb47','0xb8c','0xb8d','0xb8e','0xb95','0x20','0x21','0x834'} <= set(start['clear'])
    assert not set(start['flags']) & set(start['clear'])
    assert start['coins']==100 and start['clear_inventory']=='party'
    assert '0x160' in start['flags']

def test_legacy_route_and_world_unchanged():
    route='tools/ashfall_devkit/runner/naval_ship_chart_return.json'
    assert (ROOT/route).read_text()==base(route)
    legs=json.loads(base(route));assert len(legs)==65 and legs[-1]['end']==[6218,3003]
    for path in ('games/tbs/src/field/field/naval_pilot.inc','games/tbs/include/ashfall_naval_pilot.h','games/tbs/src/scene/world_map.c','games/tbs/src/scene/northroad.c','games/tbs/src/scene/northroad_scene_tables.inc'):
        assert (ROOT/path).read_text()==base(path)
