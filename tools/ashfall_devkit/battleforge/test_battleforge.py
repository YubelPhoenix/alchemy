import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import battleforge as bf  # noqa: E402


@pytest.fixture(scope='module')
def data():
    return bf.load()


def test_reads_the_game_tables(data):
    assert len(data['enemies']) > bf.VANILLA_ROWS            # Ashfall rows follow the base game's
    assert len(data['formations']) > bf.VANILLA_FORMATIONS
    assert len(data['zones']) > 100
    assert all(isinstance(e['fields'].get('hp'), int) for e in data['enemies'])   # sentinel row left out


def test_allocation_is_clean(data):
    a = bf.allocation(data)
    assert a['problems'] == []
    assert a['next_formation'] == len(data['formations'])
    for fid in bf.FORMATION_CLAIMS:
        assert fid in a['ashfall_formations']


def test_curve_grows_with_level(data):
    fit = bf.curve(data)
    assert fit['samples'] > 100
    for s in ('hp', 'atk', 'def', 'agi'):
        assert fit[s]['b'] > 0


def test_propose_scales_with_level_and_role(data):
    low = bf.propose(37, 10, data=data)['fields']
    high = bf.propose(37, 25, data=data)['fields']
    boss = bf.propose(37, 25, 'boss', data=data)['fields']
    assert high['hp'] > low['hp'] and high['atk'] > low['atk']
    assert boss['hp'] > high['hp'] and boss['turns'] == 2
    assert bf.propose(37, 25, data=data)['row'] == len(data['enemies'])


def test_formation_limits():
    assert '.memberIds = {183, 12}' in bf.formation_c(412, [(183, 1, 1), (12, 1, 2)], 'test')
    with pytest.raises(ValueError):
        bf.formation_c(412, [(1, 1, 4), (2, 1, 3)], 'too many')
    with pytest.raises(ValueError):
        bf.formation_c(412, [(i, 1, 1) for i in range(6)], 'too many kinds')


def test_estimate_is_monotonic(data):
    party = {'members': [dict(name=n, level=20, hp=200, atk=120, def_=60, agi=90) for n in 'abcd']}
    for m in party['members']:
        m['def'] = m.pop('def_')
    weak = bf.estimate(None, party, data, enemy=dict(hp=500, atk=150, level=20, agi=80, turns=1, **{'def': 40}))
    strong = bf.estimate(None, party, data, enemy=dict(hp=1500, atk=200, level=20, agi=80, turns=2, **{'def': 40}))
    assert strong['rounds_to_fell'] > weak['rounds_to_fell']
    assert strong['enemy_round_share_of_party_hp'] > weak['enemy_round_share_of_party_hp']
