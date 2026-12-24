"""The allocation rules, each broken on purpose in a copy of the game's own tables."""
import shutil

import pytest

import allocation_registry as ar
import battleforge as bf

FILES = ('src/game/enemies.c', 'src/battle/formations.c', 'src/battle/battle_sprites.c', 'src/game/game/party.c', 'src/battle/battle/formation.c',
         'include/enemy_ids.h', 'include/heart_campaign.h', 'src/overworld/encounter_zones.c')


@pytest.fixture
def tbs(tmp_path):
    out = tmp_path / 'games/tbs'
    for f in FILES:
        (out / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy(bf.TBS / f, out / f)
    return out


def load(tbs):
    d = bf._defines(tbs); rows = bf.parse_array(tbs / FILES[0], 'gEnemy_Definitions', d)
    return dict(enemies=[e for e in rows if not ar.is_sentinel(e)], formations=bf.parse_array(tbs / FILES[1], 'gFormations', d),
                zones=bf.parse_array(tbs / FILES[7], 'gEncounterZones', d), defines=d)


def edit(tbs, f, old, new):
    p = tbs / f; t = p.read_text(); assert t.count(old) >= 1, old; i = t.rindex(old); p.write_text(t[:i] + new + t[i + len(old):])


def problems(tbs):
    return ' | '.join(ar.check(load(tbs), tbs))


ROW, FORMATION = (ar.next_free(bf.load())['ayre'][k] for k in ('enemy_row', 'formation'))      # whatever is free today
END = '    {\n        .name = "\\xff",\n    },\n'
ENEMY = '    {\n        .name = " ",\n        .level = 20,\n        .hp = 90,\n        .agi = 9,\n    },\n'
FORM = '    {\n        .memberIds = {20},\n        .minimumCounts = {1},\n        .maximumCounts = {1},\n    },\n};'


def test_the_tree_is_clean_and_offers_agreed_ids(tbs):
    assert problems(tbs) == ''
    assert ar.next_free(load(tbs)) == dict(ayre=dict(enemy_row=ROW, formation=FORMATION), claude=dict(enemy_row=224, formation=470))


def test_designated_ids_are_read_and_duplicates_refused(tbs):
    edit(tbs, FILES[1], '};\n\n/// The 20', '    [470] = ' + FORM.lstrip() + '\n\n/// The 20')
    f = load(tbs)['formations']
    assert len(f) == 471 and f[470]['fields']['memberIds'] == [20] and f[421].get('hole') and not f[469]['fields']
    edit(tbs, FILES[1], '[470] =', '[420] =')
    with pytest.raises(ValueError, match='defined twice'):
        load(tbs)


def test_an_enemy_arrives_complete(tbs):
    edit(tbs, FILES[0], END, ENEMY + END); r = problems(tbs)
    assert f'row {ROW} has no battle sprite' in r and f'row {ROW} has no name mapping' in r and f'ENEMY_ROW_LAST is {ROW - 1}' in r


def test_a_gap_in_the_enemy_rows_is_refused(tbs):
    edit(tbs, FILES[0], END, '    [224] = ' + ENEMY.lstrip() + END)
    assert 'empty enemy rows below ENEMY_ROW_LAST' in problems(tbs)


def test_no_row_the_game_refuses(tbs):
    edit(tbs, FILES[0], END, '    [243] = ' + ENEMY.lstrip() + END)
    assert 'refuses rows above 242' in problems(tbs)
    with pytest.raises(ValueError, match='242'):
        bf.propose(20, 30, row=243)


def test_no_zero_hp_placeholder(tbs):
    edit(tbs, FILES[0], END, ENEMY.replace('.hp = 90', '.hp = 0') + END)
    assert f'row {ROW}: hp is zero' in problems(tbs)


def test_sentinel_is_last_and_single(tbs):
    edit(tbs, FILES[0], END, END + ENEMY)
    assert 'sentinel must be the last entry' in problems(tbs)
    edit(tbs, FILES[0], ENEMY, END)
    assert 'sentinel must be the last entry' in problems(tbs)


def test_references_to_empty_ids_are_refused(tbs):
    edit(tbs, 'include/heart_campaign.h', '#define FORMATION_AJA_XIAN 420', '#define FORMATION_AJA_XIAN 420\n#define FORMATION_SOON 421')
    assert 'FORMATION_SOON = 421 names an empty formation' in problems(tbs)
    d = load(tbs); d['zones'][0] = dict(fields=dict(enemies=[FORMATION]))
    assert f'encounter zone 0: formation {FORMATION} is empty' in ' '.join(ar.check(d, tbs))


def test_picker_stays_in_the_base_game(tbs):
    t = (tbs / FILES[4]).read_text(); i = t.index('BattleFormation_SelectLevelMatchedCandidate('); j = t.index('{', i)
    (tbs / FILES[4]).write_text(t[:j + 1] + '\n  if (i < FORMATION_COUNT) return 0;\n' + t[j + 1:])
    assert 'level-matched picker' in problems(tbs)


def test_requests_outside_the_agreement():
    d = bf.load()
    assert ar.formation_problems(10, ['20'], d) and ar.formation_problems(421, ['20'], d, 'ayre') and ar.formation_problems(500, ['20'], d)
    assert ar.formation_problems(470, ['224'], d, 'claude') and ar.formation_problems(470, ['20'], d, 'ayre')
    assert not ar.formation_problems(470, ['20'], d, 'claude') and not ar.formation_problems(421, ['20'], d, 'claude')
    assert ar.enemy_row_problems(243, d) and ar.enemy_row_problems(20, d) and ar.enemy_row_problems(224, d, 'ayre') and not ar.enemy_row_problems(224, d, 'claude')


@pytest.mark.parametrize("member", [ROW, 224, 242, 243, 255, -1, "UNKNOWN_ENEMY_ROW"])
def test_existing_formation_rejects_non_live_member(tbs, member):
    data = load(tbs)
    data['formations'][420]['fields']['memberIds'] = [member]
    assert f'formation 420: member row {member}' in ' | '.join(ar.check(data, tbs))


def test_cistern_append_reservation():
    d = bf.load()
    assert ar.enemy_row_problems(189, d, 'claude') == ['enemy row 189 is already used']
    assert ar.enemy_row_problems(189, d, 'ayre')
    assert ar.formation_problems(427, ['20'], d, 'claude') == ['formation 427 is already used']
    assert ar.formation_problems(427, ['20'], d, 'ayre')
