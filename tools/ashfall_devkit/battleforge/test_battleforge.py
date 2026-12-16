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


# --------------------------------------------------------------------------- enemy alignment (align)

import alignment  # noqa: E402


@pytest.fixture(scope='module')
def align(data):
    return alignment.audit(data['defines'], bf.enemy_names(data['defines']), data['formations'])


def test_align_reads_every_enemy_sprite(align):
    assert len(align['enemies']) > 150
    assert all(r['rest_foot_margin'] is not None for r in align['enemies'].values())


def test_align_projection_matches_sprite_draw():
    # Witch (404): adjust_y 4, idle feet 5 rows above the frame bottom, scale 0xc0, drawn at 1.3:
    # (4 - 5) * 0.75 * 1.3 = -0.975 px, i.e. a hair above the spot.
    r = alignment.measure(404, alignment.metadata(), alignment.frame_sources()[404])
    assert r['rest'] == -1.0 and r['adjust_y'] == 4 and r['rest_foot_margin'] == 5


def test_align_base_game_is_clean_and_aja_is_excluded(align):
    assert align['problems'] == []
    assert all(r['aja_table'] for r in align['enemies'].values() if r['draw'] == alignment.KIND_AJA)


def test_align_ossuary_guardian_formation(align):
    f = next(r for r in align['formations'] if r['formation'] == 405)
    assert f['depths'] == [-80]                                  # one depth plane for all three
    assert f['grounded_spread'] <= alignment.GROUND_TOLERANCE


def test_align_flags_a_bad_anchor(monkeypatch, data):
    meta = alignment.metadata()
    meta[507] = dict(meta[507], adjust_y=12)                     # feet pushed ~8 px below the spot
    monkeypatch.setattr(alignment, 'metadata', lambda: meta)
    res = alignment.audit(data['defines'], bf.enemy_names(data['defines']), data['formations'])
    assert any('sprite 507' in p for p in res['problems'])
    assert any(p.startswith('formation 405:') for p in res['problems'])


def test_align_catches_the_round86_native_defect(monkeypatch, data):
    # Round 86 native capture (Grave Keeper battle): the Skull Mage, drawn in the middle, stood forward of the
    # Mummy and the Lich. With its imported TLA anchor (adjust_y 4) back, the check must fail on formation 405.
    meta = alignment.metadata()
    meta[508] = dict(meta[508], adjust_y=4)
    monkeypatch.setattr(alignment, 'metadata', lambda: meta)
    res = alignment.audit(data['defines'], bf.enemy_names(data['defines']), data['formations'])
    assert any('formation 405: ossuary_ghost_mage (sprite 508) stands +3.5 px below' in p for p in res['problems'])


def test_align_skull_mage_anchor_is_its_measured_feet():
    r = alignment.measure(508, alignment.metadata(), alignment.frame_sources()[508])
    assert r['rest_foot_margin'] == 0 and r['adjust_y'] == 2

@pytest.mark.parametrize('row', [-1, 256, '256', 'arbitrary_symbol'])
def test_formation_rejects_bad_native_member(row):
    with pytest.raises(ValueError):
        bf.formation_c(420, [(row, 1, 1)], 'invalid')


def test_proposal_refuses_overflow_and_negative_row(data):
    for row, level in [(-1, 20), (37, 100), (37, 0)]:
        with pytest.raises(ValueError):
            bf.propose(row, level, data=data)
    with pytest.raises(ValueError):
        bf.propose(37, 25, row=256, data=data)


def test_estimate_rejects_dead_party_and_flags_focused_risk(data):
    party={'members':[dict(name='A', level=20,hp=100,atk=100,agi=100,**{'def':30}),
                      dict(name='B', level=20,hp=400,atk=100,agi=100,**{'def':100})]}
    enemy=dict(hp=1000,level=25,atk=200,agi=50,turns=2,hpRegen=500,**{'def':30})
    r=bf.estimate(None,party,data,enemy)
    assert r['focused_burst_share']>r['enemy_round_share_of_weakest']
    assert r['regeneration_warning']
    party['members'][0]['hp']=0
    with pytest.raises(ValueError):
        bf.estimate(None,party,data,enemy)


def test_recorded_parties_by_level(data):
    assert [p['level'] for p in bf.parties()] == sorted(p['level'] for p in bf.parties())
    assert bf.party_for('9')['level'] == 8 and bf.party_for(99)['level'] == 35
    for p in bf.parties():
        assert (Path(bf.__file__).resolve().parents[3] / p['source']).is_file()
    one, two = bf.levels([(188, 1)], data), bf.levels([(188, 2)], data)
    assert all(b['rounds_to_fell'] == round(2 * a['rounds_to_fell'], 1) for a, b in zip(one, two))
    assert [r['rounds_to_fell'] for r in one] == sorted((r['rounds_to_fell'] for r in one), reverse=True)


def test_a_whole_formation_is_weighed(data):
    group = next(i for i, f in enumerate(data['formations']) if sum(f['fields'].get('maximumCounts') or [0]) > 2)
    foes = bf.formation_foes(group, data)
    assert sum(n for _, n in foes) > 2 and bf.levels(foes, data)[0]['rounds_to_fell'] >= bf.levels(foes[:1], data)[0]['rounds_to_fell']
