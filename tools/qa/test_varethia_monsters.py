"""Varethia is not empty: its open ground and two tombs have monsters of the party's own level, and its towns have none."""
import re
from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / 'games/tbs/src'
ZONES = re.findall(r'\n    \{(0\}|\n.*?\n    \}),', (SRC / 'overworld/encounter_zones.c').read_text().split('gEncounterZones[] = {')[1], re.S)


def test_nereth_meets_only_its_own_monsters():
    assert 'FORMATION_GAOL_CAPTAIN' in ZONES[131] and len(ZONES) == 141
    for n in (132, 133, 134, 135, 136, 137, 139, 140):
        assert int(re.search(r'\.level = (\d+)', ZONES[n])[1]) >= 28
        groups = re.search(r'\.enemies = \{([^}]*)\}', ZONES[n])[1].split(', ')
        assert groups and all(g.startswith('FORMATION_NERETH_') for g in groups), (n, groups)


def test_every_nereth_enemy_is_complete():
    """Row, art, name and its share of the party's strength; one missing shows a nameless or weightless enemy."""
    rows = {n: int(v) for n, v in re.findall(r'#define ENEMY_ROW_(NERETH_\w+|SWORDSWOMAN|CORVUS|SALT_WARDEN|MAELIS|VAELEN|SALTMAW|SALT_LOUSE|DRESK|DRILL_KEEPER) (\d+)', (SRC.parent / 'include/heart_campaign.h').read_text())}
    assert sorted(rows.values()) == list(range(195, 214))
    names = re.findall(r'msgctxt "MsgEnemy(?:Nereth\w+|Swordswoman|Below\w+|Corvus|SaltWarden|Maelis|Vaelen|Saltmaw|SaltLouse|Dresk|DrillKeeper)"\nmsgid "(\d+)"\nmsgstr "(.*)"', (SRC.parent / 'text/en.po').read_text())
    assert [int(i) for i, _ in names] == [*range(14658, 14666), *range(14690, 14693), 14925, 14926, 15014, 15015, 15106, 15107, 15344, 15345] and all(len(n) <= 12 for _, n in names)
    shares = re.search(r'sNerethShare\[\]\[4\] = \{(.*?)\n\};', (SRC / 'game/game/party.c').read_text(), re.S)[1]
    assert shares.count('// ') == 25 and 'sNerethShare[sizeof(sNerethShare) / sizeof(sNerethShare[0]) - 3 + index - ENEMY_ROW_LAMP_MOTH]' in (SRC / 'game/game/party.c').read_text() and 'sNerethShare[sizeof(sNerethShare) / sizeof(sNerethShare[0]) - 1]' in (SRC / 'game/game/party.c').read_text()
    cache = (SRC / 'system/resource/animdata.s').read_text()
    assert all(f', {n}\n' in cache for n in (*range(519, 531), 586, 587, 588, 589, 603, 604, 636, 637))


def test_the_rules():
    rules = (SRC / 'overworld/encounter_rules.s').read_text()
    assert 'encounter_rule NorthroadHollowCrownF2, -1, -1, 1, 133' in rules
    assert 'encounter_rule NorthroadSepulcherF1, -1, -1, 1, 134' in rules
    assert 'encounter_rule NorthroadSepulcherF2, -1, -1, 1, 134' in rules
    assert not re.search(r'encounter_rule Northroad(PortVeylan|Eldermere|CaerVareth|Dunrath|HollowCrownF1)', rules)
    ground = (SRC / 'overworld/overworld/encounter.c').read_text()
    assert 'return ENCOUNTER_ZONE_NERETH_GROUND;' in ground and 'return ENCOUNTER_ZONE_ZEALANDIA_GROUND;' in ground


def test_class_names_climb_and_fit():
    """The author, 24 December: real ranks, one above another; the Djinn screen has room for 11 letters."""
    rows = re.findall(r'\n    // ([^\n]+)\n    \{\n        \.series = (\d+),\n(?:        \.required = \{([\d, ]+)\},)?', (SRC / 'game/classes.c').read_text())
    names = [n for n, s, q in rows if s != '0'][1:93]
    assert len(names) == 92 and max(map(len, names)) <= 11
    assert names[:6] == ['Page', 'Squire', 'Knight', 'Vanguard', 'High Knight', 'Lord Knight'] and 'Dark Knight' in names
    own = {'Knight Captain', 'Captain', 'Admiral', 'Champion', 'Hero', 'Soldier', 'Guard', 'Paragon', 'Angel', 'Scribe', 'Gallant', 'Lord', 'Slayer', 'Magister', 'Magician'}
    assert not own & set(names)                                      # one person's own classes in the originals (the author: Paragon was Mia's)
    top = {n: q for n, s, q in rows}
    assert [top[n] for n in ('Lord Knight', 'Warmaster', 'Archmage', 'Saint')] == ['14', '0, 0, 14', '0, 0, 0, 14', '0, 14']   # all nine of their own


def test_the_open_ground_has_nereths_own_sky():
    assert 'ResourceId_NerethGroundBackdrop' in (SRC / 'overworld/overworld/encounter.c').read_text()
    assert (SRC / 'graphics/battle_bg/nereth_ground.png').exists()


def test_no_sun_shade_in_nereth():
    capital = (SRC / 'scene/capital_regional_profiles.inc').read_text()
    assert 'Canopy' not in capital and 'Smoke' not in capital


def test_nereth_moves_are_whole():
    """Each new move needs its number, its record, its animation and its name, all in the same order."""
    ids = (SRC.parent / 'include/ability_ids.h').read_text()
    first, last = 0x21c, 0x21c + 37
    assert f'ABILITY_VEYRA_MOON_CUT = {first:#x}' in ids and f'ABILITY_VAELEN_MY_CHOSEN_FEW = {last:#x}' in ids
    table = (SRC / 'game/abilities.c').read_text().split('[] = {', 1)[1]
    assert len(re.findall(r'\n    \{', table)) >= last + 1      # and the unleashes of Nereth's weapons after them (test_nereth_arms.py)
    names = re.findall(r'msgctxt "Msg(?:Below|Salt|High)Move\w+"\nmsgid "(\d+)"\nmsgstr "(.*)"', (SRC.parent / 'text/en.po').read_text())
    assert [int(i) for i, _ in names] == [*range(14666, 14690), *range(14919, 14925), *range(15006, 15014)]
    records = re.findall(r'\n    // ([\w ]+)\. (?:Veyra|Headsman|Horn Raptor|Dusk Wolf|Wyvern|Little Death|Soul Army|Crown Armor|Royal Sentinel|Wrecker|Reefback|Lamp Jelly|Corvus|Salt-Warden|Maelis|Vaelen)\b', table)
    staged = re.findall(r'// ([\w ]+), as ', (SRC / 'battle/ability_staging.c').read_text())[-47:-9]
    assert [n for _, n in names] == records == staged


def test_the_sea_is_sailed_and_fought_on():
    """As in The Lost Age: the ship's distance counts towards a battle, met on its deck, with the sea's own monsters."""
    zone = (SRC / 'overworld/overworld/encounter.c').read_text()
    assert zone.index('NAVAL_PILOT_ACTIVE') < zone.index('ResourceId_NerethDeckBackdrop') < zone.index('return ENCOUNTER_ZONE_NERETH_SEA;')
    assert 'leader->speedLimit != 0' in (SRC / 'overworld/overworld/walking.c').read_text()
    assert 'actor->speedLimit = move ? step[0][0] : 0;' in (SRC / 'field/field/naval_pilot.inc').read_text()
    contact = (SRC / 'scene/lower_world.c').read_text().split('static void ContactTask', 1)[1].split('\n}\n', 1)[0]
    assert 'GameFlag_Set(FLAG_NO_ENCOUNTERS' not in contact
