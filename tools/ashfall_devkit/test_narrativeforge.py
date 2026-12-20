import copy
from pathlib import Path
from types import SimpleNamespace
import pytest
import narrativeforge as nf
import forge_review as fr
from narrative.cflow import lit, TRUE, FALSE


LED = {'characters': {'a': 'A', 'b': 'B', 'c': 'C'}, 'meetings': [
    {'id': 'echo', 'participants': ['a', 'b'], 'kind': 'echoes, not physical meetings',
     'review': 'open', 'state_flags': {'FLAG_MET': '0x123'},
     'source': [{'scene': 'demo.c', 'function': 'Meet'}]}]}
CON = {'encounter': 'echo', 'witness_flag': 'FLAG_MET', 'callbacks': ['MsgAfter']}


def run(reach=lit('0x123'), sites=None, contract=None):
    d = SimpleNamespace(symbol='MsgAfter', offset=0, file='demo.c', func='Talk', line=20)
    model = SimpleNamespace(flags=SimpleNamespace(value={'FLAG_MET': 0x123}, key=lambda k: '0x123'),
                            displays=lambda: [(d, reach, None)],
                            set_sites=lambda: sites if sites is not None else [('0x123', TRUE, 'demo.c', 'Meet', 8)])
    cat = SimpleNamespace(resolve=lambda s, o: s)
    return nf.callback_review(model, cat, [contract or CON], LED)[0]


def test_coverage_is_not_contact_or_absence_proof():
    rows = nf.coverage(LED)
    assert len(rows) == 3
    assert rows[0]['status'] == 'indexed_not_proven'
    assert rows[0]['indexed_groups'][0]['kind'] == 'echoes, not physical meetings'
    assert rows[1]['status'] == rows[2]['status'] == 'unaudited'


def test_callback_gated():
    assert run()['status'] == 'static_pass'


def test_callback_missing_witness():
    assert run(TRUE)['status'] == 'failed'


def test_unreachable_display_not_vacuous_pass():
    assert run(FALSE)['status'] == 'unverified'


def test_unregistered_setter():
    assert run(sites=[('0x123', TRUE, 'demo.c', 'Other', 8)])['status'] == 'failed'


def test_missing_setter():
    assert run(sites=[])['status'] == 'unverified'


def test_flag_must_be_in_ledger():
    with pytest.raises(ValueError):
        run(contract=dict(CON, witness_flag='FLAG_UNRELATED'))


def test_unknown_callback():
    assert run(contract=dict(CON, callbacks=['MsgUnknown']))['status'] == 'unverified'


@pytest.mark.parametrize('approved,expected_error', [(None, True), ('Author', False)])
def test_reveal_beat_does_not_bypass_author_approval(approved, expected_error):
    led = {'threads': [{'id': 't', 'beats': [{'id': 'b', 'status': 'implemented', 'route': 'optional',
                                             'summary': 'A line', 'messages': [1], 'reveals': []}]}],
           'concealed': [{'subject': 'identity', 'terms': ['Jezera'], 'reveal_beat': 'b', 'approved_by': approved}]}
    errors = nf.beat_validator.audit(led, {1: 'Jezera'})
    assert bool(errors) == expected_error


def test_adapter_fail_closed():
    assert fr.state({'exit_code': 0, 'report': {'status': 'static_pass'}}, 'narrative') == 'unverified'
    assert fr.state({'exit_code': 1, 'report': {'status': 'failed'}}, 'narrative') == 'failed'
    assert fr.state({'exit_code': 0, 'report': {'status': 'static_pass', 'contracts': [1], 'inputs': {'a': 'b'},
                    'native_status': 'unverified', 'author_acceptance': 'not_evaluated'}}, 'narrative') == 'static_pass'


# Advanced chronology is explicit; a shared flag is not an implicit fact about
# which alternative occurred or who acquired knowledge.
from narrative.cflow import AND, OR, NOT, SceneModel

CHRON_LED = {'characters': {'a': 'A', 'b': 'B'}, 'meetings': [
    {'id': 'first', 'participants': ['a', 'b'], 'state_flags': {'FLAG_FIRST': '0x101'},
     'source': [{'scene': 'one.c', 'function': 'Meet'}, {'scene': 'two.c', 'function': 'Meet'}]},
    {'id': 'later', 'participants': ['a', 'b'], 'state_flags': {'FLAG_LATER': '0x102'},
     'source': [{'scene': 'two.c', 'function': 'Later'}]}]}
FIRST = dict(id='first', encounter='first', flag='FLAG_FIRST', anchors=['one.c:Meet', 'two.c:Meet'],
             requires=[], required_flags=[], forbidden_flags=['FLAG_END'], one_shot=True)
LATER = dict(id='later', encounter='later', flag='FLAG_LATER', anchors=['two.c:Later'],
             requires=['first'], required_flags=[], forbidden_flags=[], one_shot=True)
FIRST_REACH = AND(lit('0x101', False), lit('0x103', False))
LATER_REACH = AND(lit('0x101'), lit('0x102', False))
SITES = [('0x101', FIRST_REACH, 'one.c', 'Meet', 10), ('0x101', FIRST_REACH, 'two.c', 'Meet', 20),
         ('0x102', LATER_REACH, 'two.c', 'Later', 30)]


def chronology(contracts=None, sites=None, clears=()):
    flags = {'FLAG_FIRST': 0x101, 'FLAG_LATER': 0x102, 'FLAG_END': 0x103, 'FLAG_ALIAS': 0x101}
    fn = SimpleNamespace(name='Clear', clears=clears)
    u = SimpleNamespace(name='two.c', functions={'Clear': fn})
    m = SimpleNamespace(flags=SimpleNamespace(value=flags, key=lambda x: hex(flags[x])),
                        units={'two.c': u}, set_sites=lambda: SITES if sites is None else sites)
    return nf.chronology_review(m, contracts if contracts is not None else [FIRST, LATER], CHRON_LED)


def test_chronology_alternatives_and_explicit_order():
    r = chronology([LATER, FIRST])
    assert [x['id'] for x in r] == ['first', 'later']
    assert all(x['status'] == 'static_pass' for x in r)
    assert len(r[0]['setters']) == 2


def test_missing_alternative_unverified():
    assert chronology(sites=SITES[1:])[0]['status'] == 'unverified'


def test_early_return_path_not_hidden_by_other_paths():
    sites = SITES[:2] + [('0x102', OR(LATER_REACH, lit('0x102', False)), 'two.c', 'Later', 30)]
    row = chronology(sites=sites)[1]
    assert row['status'] == 'failed' and row['setters'][0]['required_true_unproven'] == ['FLAG_FIRST']


def test_duplicate_encounter_path():
    sites = SITES[:2] + [('0x102', lit('0x101'), 'two.c', 'Later', 30)]
    assert chronology(sites=sites)[1]['setters'][0]['required_false_unproven'] == ['FLAG_LATER']


def test_premature_after_excluded_flag():
    sites = [('0x101', AND(lit('0x101', False), lit('0x103')), 'one.c', 'Meet', 10)] + SITES[1:]
    assert chronology(sites=sites)[0]['setters'][0]['required_false_unproven'] == ['FLAG_END']


def test_cleared_marker_fails():
    assert chronology(clears=[('0x101', TRUE, 40)])[0]['status'] == 'failed'


def test_unindexed_setter_fails():
    assert chronology(sites=SITES + [('0x101', FIRST_REACH, 'two.c', 'Wrong', 40)])[0]['status'] == 'failed'


@pytest.mark.parametrize('bad', [dict(FIRST, requires=['later']), dict(FIRST, requires=['absent']),
                                 dict(FIRST, required_flags=['FLAG_ALIAS']), dict(FIRST, anchors=['two.c:Wrong']),
                                 dict(FIRST, required_flags=['FLAG_END']), dict(FIRST, one_shot=1)])
def test_invalid_chronology_contract(bad):
    with pytest.raises(ValueError):
        chronology([bad, LATER])


def test_mixed_helper_keeps_unknown_condition_on_both_branches(tmp_path):
    inc = tmp_path / 'games/tbs/include'; inc.mkdir(parents=True)
    scenes = tmp_path / 'games/tbs/src/scene'; scenes.mkdir(parents=True)
    (inc / 'flags.h').write_text('#define FLAG_FIRST 0x101\n#define FLAG_LATER 0x102\n')
    (scenes / 'demo.c').write_text('''
static int Ready(void) { return GameFlag_Get(FLAG_FIRST) && gSaveBlock.entrance == 2; }
static void Later(void) {
  if (Ready()) GameFlag_Set(FLAG_LATER);
  else { Event_SetMessageId(MsgNo); Event_ShowMessageAndWait(ACTOR_PARTY_LEADER, 0); }
}
''')
    old = SceneModel(tmp_path)
    new = SceneModel(tmp_path, mixed_predicates=True)
    assert not nf.implies(next(old.set_sites())[1], '0x101')
    assert nf.implies(next(new.set_sites())[1], '0x101')
    no = next(d for d, r, f in new.displays() if d.symbol == 'MsgNo')
    assert not nf.implies(no.dnf, '0x101', False)  # entrance alone may have blocked the helper


def test_voice_profiles_do_not_infer_speaker_or_grade_text():
    samples = [dict(encounter='later', scene='two.c', function='Later', speakers={'ACTOR_A': 'a', 'ACTOR_B': 'b'})]
    def display(sym, spk, line):
        return SimpleNamespace(symbol=sym, offset=0, speaker=spk, file='two.c', func='Later', line=line)
    m = SimpleNamespace(displays=lambda: [(display('M1', 'ACTOR_A | SPEAKER_WINDOW_BOTTOM_BAND', 1), TRUE, None),
                                          (display('M2', 'ACTOR_B', 2), TRUE, None),
                                          (display('M3', 'ACTOR_UNKNOWN', 3), TRUE, None),
                                          (display('M1', 'ACTOR_A', 4), TRUE, None)])
    cat = SimpleNamespace(resolve=lambda s,o:s, text=lambda s:{'M1':'One two three.', 'M2':'One two three four.'}[s])
    row = nf.voice_review(m, cat, samples, CHRON_LED)[0]
    assert row['status'] == 'static_pass' and row['artistic_status'] == 'not_evaluated'
    assert [p['line_count'] for p in row['profiles']] == [1,1]
    assert row['overlaps'][0]['shared_trigrams'] == ['one two three']
    samples[0]['speakers']['ACTOR_UNKNOWN'] = 'b'
    with pytest.raises(KeyError):  # catalogue fixture has no text for the purported line
        nf.voice_review(m, cat, samples, CHRON_LED)
    samples[0]['speakers']['ACTOR_UNKNOWN'] = 'c'
    with pytest.raises(ValueError):
        nf.voice_review(m, cat, samples, CHRON_LED)


def test_callback_actor_binding_is_independent_of_flag_gate():
    d = SimpleNamespace(symbol='MsgAfter', offset=0, file='demo.c', func='Talk', line=20,
                        speaker='ACTOR_MERCHANT | SPEAKER_WINDOW_BOTTOM_BAND')
    model = SimpleNamespace(flags=SimpleNamespace(value={'FLAG_MET': 0x123}, key=lambda k: '0x123'),
                            displays=lambda: [(d, lit('0x123'), None)],
                            set_sites=lambda: [('0x123', TRUE, 'demo.c', 'Meet', 8)])
    cat = SimpleNamespace(resolve=lambda s,o:s)
    contract = dict(CON, speaker_bindings={'MsgAfter': ['demo.c:ACTOR_MERCHANT']})
    assert nf.callback_review(model, cat, [contract], LED)[0]['status'] == 'static_pass'
    d.speaker = 'ACTOR_PARTY_LEADER'
    r = nf.callback_review(model, cat, [contract], LED)[0]
    assert r['status'] == 'failed' and r['displays'][0]['flag_required_on_all_modeled_paths']
    d.speaker = 'unknown_runtime_actor'
    assert nf.callback_review(model, cat, [contract], LED)[0]['status'] == 'unverified'


def test_voice_missing_sample_retained():
    s = dict(encounter='later', scene='two.c', function='Later', speakers={'ACTOR_A': 'a'})
    model = SimpleNamespace(displays=lambda: [])
    assert nf.voice_review(model, None, [s], CHRON_LED)[0]['status'] == 'unverified'

def test_lifecycle_retired_reference_and_progression_hint(tmp_path):
    import json
    root = tmp_path
    for directory in ('docs/narrative', 'games/tbs/src/scene', 'games/tbs/text'):
        (root / directory).mkdir(parents=True)
    policy = {'lifecycle': {
        'retired_content': [{
            'id': 'old-quest', 'tracker_requirements': ['retired-1'],
            'obsolete_symbols': ['MsgOldOffer'],
            'review_symbols': ['FLAG_OLD_SAVE'],
            'note': 'Preserve legacy saves.'}],
        'dialogue_constraints': [{
            'id': 'early', 'tracker_requirement': 'early-1',
            'message': 'MsgHint', 'forbidden_phrases': ['need frost'],
            'note': 'Before Frost is learned.'}],
        'voice_cues': [{'id': 'voice', 'character': 'fixture',
                        'messages': ['MsgOldOffer', 'MsgHint'],
                        'phrases': ['you'], 'minimum_messages': 2,
                        'note': 'Review repeated wording.'}]}}
    tracker = {'entries': [{'requirements': [
        {'id': 'retired-1', 'status': 'retired'},
        {'id': 'early-1', 'status': 'open'}]}]}
    (root / 'docs/narrative/literary-scope.json').write_text(json.dumps(policy))
    tracker_path = root / 'docs/ashfall-master-tracker.json'
    tracker_path.write_text(json.dumps(tracker))
    po = root / 'games/tbs/text/en.po'
    po.write_text('msgctxt "MsgOldOffer"\nmsgid "10001"\nmsgstr "You can take our boat.{end_wait}"\n\n'
                  'msgctxt "MsgHint"\nmsgid "10002"\nmsgstr "You need Frost.{end_wait}"\n')
    src = root / 'games/tbs/src/scene/demo.c'
    src.write_text('/* MsgOldOffer is retired */\n'
                   'say(MsgOldOffer);\n'
                   'if (GameFlag_Get(FLAG_OLD_SAVE)) say(MsgHint);\n')
    result = nf.lifecycle_review(root)
    assert result['status'] == 'failed'
    assert result['errors'] == []
    assert {f['kind'] for f in result['findings']} == {
        'retired_source_reference', 'obsolete_progression_hint'}
    assert result['findings'][0]['locations'][0]['line'] == 2
    assert result['review'][0]['symbol'] == 'FLAG_OLD_SAVE'
    cue = next(f for f in result['review'] if f['kind'] == 'repeated_voice_cue')
    assert len(cue['matches']) == 2
    # Do not mistake comments, a longer token, or a save compatibility check for an offer.
    src.write_text('// MsgOldOffer\nif (GameFlag_Get(FLAG_OLD_SAVE)) say(MsgOldOfferOther);\n')
    result = nf.lifecycle_review(root)
    assert result['status'] == 'static_inventory_pass'
    assert not result['findings']
    assert result['review']
    # Missing mapping never silently passes.
    tracker['entries'][0]['requirements'].append({'id': 'unmapped', 'status': 'retired'})
    tracker_path.write_text(json.dumps(tracker))
    result = nf.lifecycle_review(root)
    assert result['status'] == 'failed'
    assert result['unregistered_retired_requirements'] == ['unmapped']
    # Invalid tracker status must not waive an obsolete-content policy.
    tracker['entries'][0]['requirements'][0]['status'] = 'open'
    tracker_path.write_text(json.dumps(tracker))
    result = nf.lifecycle_review(root)
    assert any('not retired' in e for e in result['errors'])
