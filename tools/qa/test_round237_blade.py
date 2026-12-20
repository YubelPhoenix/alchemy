"""Prevent a quantity-only pass from being mistaken for native unequip."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import pytest
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/ashfall_devkit/runner'))
from round237_blade_readback import compare


def fixture():
    off = dict(inventory=[0x19], level=1, class_id=200, attack=19,
               defense=8, agility=13, base_attack=18, base_defense=8,
               base_agility=12, flags={'0xbfa':1,'0x8f8':1,'0x8f9':1})
    on = deepcopy(off)
    on.update(inventory=[0x219], attack=160)
    return on, off


def test_exact_equipped_effect():
    on, off = fixture()
    assert compare(on, off)['delta'] == dict(attack=141, defense=0, agility=0)


@pytest.mark.parametrize('bad', ['still_equipped','wrong_attack','duplicate','lost_claim','wrong_class'])
def test_quantity_alone_cannot_pass(bad):
    on, off = fixture()
    if bad == 'still_equipped': off['inventory'] = [0x219]
    elif bad == 'wrong_attack': off['attack'] = 160
    elif bad == 'duplicate': off['inventory'] = [0x19,0x19]
    elif bad == 'lost_claim': off['flags']['0x8f9'] = 0
    elif bad == 'wrong_class': off['class_id'] = 1
    with pytest.raises(AssertionError): compare(on, off)


def test_scenario_scope_and_retry_contract():
    p = ROOT / 'tools/ashfall_devkit/runner/scenarios/pass459/round237'
    retry = json.loads((p/'blade-retry.json').read_text())
    equip = json.loads((p/'blade-equip.json').read_text())
    assert retry['start']['fill_inventory']=='party'
    assert equip['start']['clear_inventory']=='party'
    for s in (retry,equip):
        assert s['start']['scene']=='SceneId_UmbralRitual'
        assert '0x8f9' in s['start']['clear']
        assert '0xbfa' in s['start']['flags']
    assert sum('native_save' in s for s in equip['steps'])==2
    assert sum('reload' in s for s in equip['steps'])==2
    assert any(s.get('expect',{}).get('item_delta')=={'0xb4':-1,'0x18':0,'0x19':1} for s in retry['steps'])
    table=(ROOT/'games/tbs/src/game/item_table.c').read_text().split('// Kikuichimonji')[1].split('// Kusanagi')[0]
    assert '.primaryBonus = 128' in table and '.unleashAbility = 236' in table
