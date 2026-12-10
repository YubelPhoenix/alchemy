"""Round97 scope guard: earlier, weaker Ember Burst as tactical support."""
from pathlib import Path
import subprocess
import re
ROOT = Path(__file__).resolve().parents[2]
BASE = '8fa651469dc8632840a09fb7a6aa6566b7440795'

def old(path):
    return subprocess.check_output(['git', 'show', BASE+':'+path], cwd=ROOT, text=True)

def test_ember_burst_only_changes_power_cost():
    path='games/tbs/src/game/abilities.c'; before=old(path); after=(ROOT/path).read_text()
    start=before.index('    // Ember Burst (Ashfall)'); end=before.index('    // ?', start)
    expected=before[start:end].replace('Mars bursts on up to three foes that lower their','Early tactical Mars bursts on up to three foes that lower their').replace('.ppCost = 10','.ppCost = 8').replace('.power = 70','.power = 50')
    assert after==before[:start]+expected+before[end:]
    assert '.range = 2' in expected and '.effect = ABILITY_EFFECT_RESISTANCE_DOWN' in expected
    assert '.element = ELEMENT_MARS' in expected and '.flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE' in expected

def test_garet_unlock_only_changes_one_level():
    path='games/tbs/src/game/game/levels.c'; before=old(path); after=(ROOT/path).read_text()
    assert before.count('{131, 16}, {132, 24}')==1
    assert after==before.replace('{131, 16}, {132, 24}','{131, 12}, {132, 24}')
    assert '{167, 12, {168}}' in after

def test_existing_name_and_description_unchanged():
    path='games/tbs/text/en.po'; after=(ROOT/path).read_text()
    for id in ('00950','01469'):
        pattern=r'msgid "'+id+r'"\n.*?(?=\n\n)'
        assert re.search(pattern,after,re.S).group()==re.search(pattern,old(path),re.S).group()
    assert '"Burn foes, lower Resist."' in after
