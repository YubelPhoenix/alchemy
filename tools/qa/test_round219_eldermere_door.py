"""Round219 exact scope and manifest regression (run on this round's tree)."""
import json
from pathlib import Path
import subprocess
ROOT=Path(__file__).resolve().parents[2]
BASE='16fc8b3f87'
ROUND219='aa70e54dc48170a439dff39ca81b499d86b9be5a'
TABLE='games/tbs/src/scene/northroad_scene_tables.inc'
DIR=ROOT/'docs/maritime-redevelopment/round218/eldermere'

def test_owned_runtime_scope():
    assert subprocess.check_output(['git','diff','--name-only',BASE,ROUND219,'--','games/tbs'],cwd=ROOT,text=True).splitlines()==[TABLE]
    old=subprocess.check_output(['git','show',BASE+':'+TABLE],cwd=ROOT,text=True)
    before='{ 6, CONDITION_ALWAYS, 408, 0, 472, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },'
    after=before.replace('408','392')
    assert old.count(before)==1
    assert subprocess.check_output(['git','show',ROUND219+':'+TABLE],cwd=ROOT,text=True)==old.replace(before,after)

def test_manifest_and_native_diagnostic_agree():
    spec=json.loads((DIR/'eldermere.json').read_text())
    plan=json.loads((DIR/'eldermere_plan.json').read_text())
    pos=next(e for e in spec['entrances'] if e['id']==6)
    assert (pos['x']*16+8,pos['y']*16+8)==(392,472)
    exterior=next(e for e in plan['scenes']['scenes'] if e['name']=='NorthroadEldermere')
    loc=next(e for e in exterior['entrances'] if e['id']==6)
    assert (loc['x'],loc['z'])==(392,472)
    scenario=json.loads((ROOT/'tools/ashfall_devkit/runner/scenarios/pass459/round219/shop-door.json').read_text())
    assert scenario['start']['xz']==[392,472]
    assert scenario['steps'][4]['expect']['near']==[392,472,12]
