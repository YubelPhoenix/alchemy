"""Varethia is not empty: its open ground and two tombs have monsters of the party's own level, and its towns have none."""
import re
from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / 'games/tbs/src'
ZONES = re.findall(r'\n    \{(0\}|\n.*?\n    \}),', (SRC / 'overworld/encounter_zones.c').read_text().split('gEncounterZones[] = {')[1], re.S)


def zone(n):
    b = ZONES[n]
    return int(re.search(r'\.level = (\d+)', b)[1]), [int(v) for v in re.search(r'\.enemies = \{([^}]*)\}', b)[1].split(',')]


def test_the_zones_are_where_the_code_looks():
    assert 'FORMATION_GAOL_CAPTAIN' in ZONES[131] and len(ZONES) == 135
    for n in (132, 133, 134):
        level, groups = zone(n)
        assert 27 <= level <= 30 and all(329 <= g <= 343 or g in (414, 415) for g in groups), (n, groups)


def test_the_rules():
    rules = (SRC / 'overworld/encounter_rules.s').read_text()
    assert 'encounter_rule NorthroadHollowCrownF2, -1, -1, 1, 133' in rules
    assert 'encounter_rule NorthroadSepulcherF1, -1, -1, 1, 134' in rules
    assert 'encounter_rule NorthroadSepulcherF2, -1, -1, 1, 134' in rules
    assert not re.search(r'encounter_rule Northroad(PortVeylan|Eldermere|CaerVareth|Dunrath|HollowCrownF1)', rules)
    ground = (SRC / 'overworld/overworld/encounter.c').read_text()
    assert 'return ENCOUNTER_ZONE_NERETH_GROUND;' in ground


def test_class_names_are_all_different_and_fit():
    names = re.findall(r'\n    // ([^\n?]+)\n    \{', (SRC / 'game/classes.c').read_text())[1:89]
    assert len(names) == len(set(names)) == 88 and max(map(len, names)) <= 11
    assert names[:5] == ['Valeborn', 'Wayfarer', 'Stoneward', 'Sealkeeper', 'Pathfinder']


def test_the_open_ground_has_nereths_own_sky():
    assert 'ResourceId_NerethGroundBackdrop' in (SRC / 'overworld/overworld/encounter.c').read_text()
    assert (SRC / 'graphics/battle_bg/nereth_ground.png').exists()


def test_no_sun_shade_in_nereth():
    capital = (SRC / 'scene/capital_regional_profiles.inc').read_text()
    assert 'Canopy' not in capital and 'Smoke' not in capital
