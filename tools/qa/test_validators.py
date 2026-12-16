"""Campaign and narrative validators: static findings grounded in source, never creative decisions."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import campaign_validator as cv  # noqa: E402
import continuity_validator as nv  # noqa: E402

CAMP = cv.analyse()
NARR = nv.analyse()


def ids(res, prefix):
    return {f['id'] for f in res['findings'] if f['id'].startswith(prefix)}


def test_every_mandatory_segment_has_source():
    assert len(CAMP['segments']) == 18 and all(s['files'] for s in CAMP['segments'])
    assert not ids(CAMP, 'CAMPAIGN-NOSOURCE')


def test_helpers_and_chests_count_as_setters():
    # gaol.c sets its records through Read(FLAG, msg); chests are written back by the engine.
    never = ids(CAMP, 'CAMPAIGN-NEVERSET')
    assert 'CAMPAIGN-NEVERSET-FLAG_GAOL_INTAKE_LEDGER' not in never
    assert 'CAMPAIGN-NEVERSET-FLAG_WEYARD_SURVEY_CHEST' not in never
    assert 'CAMPAIGN-NEVERSET-FLAG_WEYARD_VALE_FIRST_PENDING' not in never


def test_macro_setters_in_headers_count():
    # Pass 457 correction: SARAH_START_BATTLE in include/sarah_fight.h sets stage bit 1.
    assert 'CAMPAIGN-NEVERSET-FLAG_DARK_SARAH_STAGE_BIT1' not in ids(CAMP, 'CAMPAIGN-NEVERSET')


def test_recorded_experiments_are_not_defects():
    # Pass 457: Lamakan's preview flags are intentionally disabled; the tracker records them as experiments.
    assert 'CAMPAIGN-NEVERSET-FLAG_LAMAKAN_SENTINEL_PREVIEW' not in ids(CAMP, 'CAMPAIGN-NEVERSET')
    assert 'CAMPAIGN-EXPERIMENTAL-FLAG_LAMAKAN_SENTINEL_PREVIEW' in ids(CAMP, 'CAMPAIGN-EXPERIMENTAL')


def test_naval_authorization_setter_counts():
    # The current campaign draft sets this at the Lalivero wharf guard.
    assert 'CAMPAIGN-NEVERSET-FLAG_ASHFALL_NAVAL_TRIAL' not in ids(CAMP, 'CAMPAIGN-NEVERSET')
    source = (cv.SCENES / 'lalivero.c').read_text()
    assert 'GameFlag_Set(FLAG_ASHFALL_NAVAL_TRIAL)' in source


def test_far_clears_are_seen():
    assert 'CAMPAIGN-PENDING-FLAG_WEYARD_VALE_FIRST_PENDING' not in ids(CAMP, 'CAMPAIGN-PENDING')


def test_divergence_measured_against_upstream_code():
    seg = {s['row']: s for s in CAMP['segments']}
    assert seg['lalivero']['code_share'] > 0.1 and seg['vault']['code_share'] < 0.05


def test_rules_flag_for_review_only():
    retired = ['Tideglass']
    assert nv.rule_hits('MsgX', 'The Tideglass Queen waits.', retired)[0][0] == 'retired'
    assert nv.rule_hits('MsgDarkRiftKaris001', 'Karis, stop!', [])[0][0] == 'karis'
    assert nv.rule_hits('MsgDarkSarahX', 'Sarah: Sheba is my sister.', [])[0][0] == 'sarah-kin'
    assert not nv.rule_hits('MsgX', 'An ordinary awakening at dawn.', retired)
    assert all(f['severity'] in ('review', 'minor') for f in NARR['findings'])


def test_timelines_place_text_invoked_by_number():
    aja = {e['segment'] for e in NARR['timeline']['aja']}
    assert {'bilibin', 'kalay', 'babi', 'gondowan', 'lalivero', 'alderwatch'} <= aja
    assert 'venus' in {e['segment'] for e in NARR['timeline']['mystery']}


def test_heart_and_high_empyror_are_distinct_source_identities():
    assert nv.characters_in('MsgWeyardEarlyHeart1', "That face...") == {'heart'}
    assert nv.characters_in('MsgWeyardEarlyMystery1', "Look again.") == {'mystery'}
    assert nv.characters_in('MsgJezeraHeartHeart', "Do not mock me.") == {'jezera', 'heart'}
    scenes = nv.scene_index()
    for name in ('fuchin_temple.c', 'altin.c'):
        assert {'heart', 'mystery'} <= scenes[name]['actors']
        assert 'heart' not in scenes[name]['sprites']  # shared generic sprite is not identity
    for c in ('heart', 'mystery'):
        assert {'fuchin', 'altin'} <= {e['segment'] for e in NARR['timeline'][c] if e['actor_reference']}
    assert not any(e['segment'] == 'babi' and e['actor_reference'] for e in NARR['timeline']['heart'])


def test_jezera_is_recognized_without_revealing_name_or_other_villagers():
    assert nv.characters_in('MsgMoonlightBilibinVisitor', "You again.") == {'jezera'}
    assert 'jezera' not in nv.characters_in('MsgMoonlightVillager', "It is dark.")
    assert 'jezera' in nv.scene_index()['northroad_scene_tables.inc']['sprites']
    assert {'bilibin', 'tolbi', 'gondowan', 'lalivero'} <= {e['segment'] for e in NARR['timeline']['jezera'] if e['sprite']}
    assert 'NARRATIVE-gap-jezera-bilibin-tolbi' not in ids(NARR, 'NARRATIVE-gap')
    assert any(e['scene'] == 'xian.c' and e['segment'] == 'mogall' and e['sprite'] for e in NARR['timeline']['jezera'])
    assert nv.scene_index()['xian.c']['segment'] == 'mogall'


import connectivity_validator as wv  # noqa: E402

CONN = wv.analyse(use_terrain=False)


def test_connectivity_reads_every_scene_table():
    assert CONN['scenes'] > 250 and CONN['ways'] > 1400 and CONN['reachable'] > 230


def test_local_enums_defines_and_shared_tables_resolve():
    # alderwatch_scene_tables.inc enums, survey_cavern.c #define, AltmillerCave's shared table, world map macro rows.
    c1 = {f['id'] for f in CONN['findings'] if f['id'].startswith('CONNECT-C1-') and f['severity'] != 'minor'}
    assert not any(x for x in c1 if 'Alderwatch' in x or 'SurveyCavern' in x or 'Altmiller' in x or 'UmbralFountain' in x)


def test_unlinked_original_locations_found():
    c5 = {f['id'] for f in CONN['findings'] if f['id'].startswith('CONNECT-C5-')}
    assert {'CONNECT-C5-Veilrest', 'CONNECT-C5-ForsakenParish', 'CONNECT-C5-AqueductGallery'} <= c5
    assert 'CONNECT-C5-Alderwatch' not in c5


def test_naval_gate_no_longer_never_set():
    assert not any(f['id'] == 'CONNECT-C8-FLAG_ASHFALL_NAVAL_TRIAL' for f in CONN['findings'])
