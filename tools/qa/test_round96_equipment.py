"""Preserve distinct equipment roles and the native trace comparison contract."""
import sys
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/runner'))
from round96_vigil_battle import healing_events
from round96_boots_readback import EXPECTED


def test_distinct_gear_definitions():
    table=(ROOT/'games/tbs/src/game/item_table.c').read_text()
    ring=table.split('// Vigil Ring:')[1].split('// Machete')[0]
    silt=table.split('// Silt Boots')[1].split('// Courier Boots')[0]
    courier=table.split('// Courier Boots')[1].split('// Adept Ring')[0]
    assert 'EQUIP_EFFECT_ADD_HP_REGEN, .amount = 6' in ring
    assert 'EQUIP_EFFECT_ADD_VENUS_RESIST, .amount = 15' in ring
    for row in (silt,courier):
        assert 'ITEM_TYPE_BOOTS' in row and '.secondaryBonus = 3' in row
    assert 'EQUIP_EFFECT_ADD_VENUS_RESIST, .amount = 20' in silt
    assert 'EQUIP_EFFECT_ADD_MERCURY_RESIST, .amount = 10' in silt
    assert 'EQUIP_EFFECT_ADD_AGILITY, .amount = 10' in courier
    assert 'EQUIP_EFFECT_ADD_JUPITER_RESIST, .amount = 10' in courier
    assert EXPECTED[0x104]['agility']==0 and EXPECTED[0x105]['venus']==0


@pytest.mark.parametrize('hps,expected',[( [350,350,356,356],[6]),([350,350],[]),([577,580],[3]),([580,580],[]),([350,340,346],[-10,6])])
def test_trace_reports_actual_transitions(hps,expected):
    records=[dict(name=str(i),frame=i*10,battle=dict(party=[dict(unit=0,hp=hp)])) for i,hp in enumerate(hps)]
    assert [v['delta'] for v in healing_events(records)]==expected
