import json
from flag_usage_report import audit


def fixture(tmp_path, body, header=''):
    reg = tmp_path / 'tools/ashfall_qa'
    reg.mkdir(parents=True)
    (reg / 'flag_registry.json').write_text(json.dumps({'allocations': {
        '0xa11': {'name': 'FLAG_A'},
        '0xa12': {'name': 'FLAG_B'},
    }}))
    src = tmp_path / 'games/tbs/src'
    inc = tmp_path / 'games/tbs/include'
    src.mkdir(parents=True)
    inc.mkdir(parents=True)
    (src / 'event.c').write_text(body)
    (inc / 'flags.h').write_text('#define FLAG_A 0xa11\n#define FLAG_B 0xa12\n' + header)
    return audit(tmp_path)


def test_direct_reads_and_sets(tmp_path):
    r = fixture(tmp_path, 'GameFlag_Set(FLAG_A);\nGameFlag_GetFar(\nFLAG_A);')
    assert r['FLAG_A']['counts'] == {'set': 1, 'read': 1}
    assert r['FLAG_A']['references'][1]['line'] == 3
    assert r['FLAG_B']['classification'] == 'no_symbolic_reference_found'


def test_comments_and_strings_excluded(tmp_path):
    r = fixture(tmp_path, '/* FLAG_A */\n// GameFlag_Set(FLAG_A)\n"FLAG_A"')
    assert not r['FLAG_A']['references']


def test_clear_is_not_set(tmp_path):
    r = fixture(tmp_path, 'GameFlag_Get(FLAG_A);\nGameFlag_ClearFar(FLAG_A);')
    assert r['FLAG_A']['classification'] == 'read_without_direct_set_or_toggle'
    assert r['FLAG_A']['counts'] == {'read': 1, 'clear': 1}


def test_indirect_references_retained(tmp_path):
    r = fixture(tmp_path, '{TRIGGER_TALK, 8, FLAG_A, 12}\nReward(FLAG_B);',
                '#define ALIAS FLAG_B\n')
    assert r['FLAG_A']['counts'] == {'other': 1}
    assert r['FLAG_B']['counts'] == {'other': 2}
    assert r['FLAG_A']['classification'] == 'other_or_clear_only'


def test_computed_operand_not_direct(tmp_path):
    r = fixture(tmp_path, 'GameFlag_Set(FLAG_A + i);')
    assert r['FLAG_A']['counts'] == {'other': 1}


def test_toggle_counted_separately(tmp_path):
    r = fixture(tmp_path, 'GameFlag_Get(FLAG_A); GameFlag_Toggle(FLAG_A);')
    assert r['FLAG_A']['counts'] == {'read': 1, 'toggle': 1}
    assert r['FLAG_A']['classification'] == 'direct_access_found'
