from literary import pagination as p
from narrative.catalogue import parse_po

HELPER = '''static void Say(s32 actor, s32 msg) {
 Event_SetMessageId(msg);
 Event_ShowMessageAndWait(actor, 0);
}
'''
ENTRIES = {'MsgA':(1, 'I thought you had come to finish what it{end_wait}'),
           'MsgB':(2, 'started.{end_wait}'), 'MsgNo':(3, 'No.{end_wait}'),
           'MsgQuestion':(4, 'Did you mean it?{end_wait}'),
           'MsgPage':(5, 'This was only the{page_break}beginning.{end_wait}'),
           'MsgName':(6, '{actor_name:1} returned.{end_wait}')}


def defects(entries, source):
    return [f for f in p.audit(entries, {'scene.inc':HELPER+source})['findings'] if f['severity']=='defect_candidate']


def test_exact_jezera_regression():
    rows = defects(ENTRIES, 'Say(ACTOR_FIRST_PLACED + 9, MsgA);\nSay(ACTOR_FIRST_PLACED + 9, MsgB);')
    assert {(f['rule'], f['message_id']) for f in rows} == {('orphan_message', 2), ('orphan_page', 5)}


def test_short_reply_is_review_not_defect():
    r = p.audit(ENTRIES, {'x.inc':HELPER+'Say(ACTOR_FIRST_PLACED, MsgQuestion);\nSay(ACTOR_PARTY_LEADER, MsgNo);'})
    assert any(f['message_id']==3 and f['severity']=='review' for f in r['findings'])
    assert not any(f['message_id']==3 and f['severity']=='defect_candidate' for f in r['findings'])
    assert not any(f['message_id']==6 for f in r['findings'])


def test_branch_and_actor_changes_break_adjacency():
    for middle in ('if (flag) {\n', 'GameFlag_Set(FLAG_X);\n'):
        assert not any(f['rule']=='orphan_message' for f in defects(ENTRIES, 'Say(ACTOR_A, MsgA);\n'+middle+'Say(ACTOR_A, MsgB);'))
    assert not any(f['rule']=='orphan_message' for f in defects(ENTRIES,'Say(ACTOR_A, MsgA);\nSay(ACTOR_B, MsgB);'))


def test_direct_calls_and_blank_lines():
    source = 'Event_SetMessageId(MsgA);\nEvent_ShowMessageAndWait(ACTOR_A, 0);\n\nEvent_SetMessageId(MsgB);\nEvent_ShowMessageAndWait(ACTOR_A, 0);'
    assert any(f['rule']=='orphan_message' for f in defects(ENTRIES, source))


def test_same_actor_complete_sentence_not_defect():
    assert not any(f['rule']=='orphan_message' for f in defects(ENTRIES, 'Say(ACTOR_A, MsgQuestion);\nSay(ACTOR_A, MsgNo);'))


def test_unverified_helper_not_assumed():
    source = 'Other(ACTOR_A, MsgA);\nOther(ACTOR_A, MsgB);'
    assert not any(f['rule']=='orphan_message' for f in defects(ENTRIES, source))


def test_reflow_preserves_words_and_removes_fragment():
    entries = dict(ENTRIES, MsgA=(1, 'You smelled of the\nmountain.{end_wait}'), MsgB=(2, 'I thought you had come\nto finish what it started.{end_wait}'))
    assert not any(f['rule']=='orphan_message' for f in defects(entries,'Say(ACTOR_A, MsgA);\nSay(ACTOR_A, MsgB);'))


def test_real_catalogue_no_new_orphans():
    import json
    root = p.ROOT
    entries = parse_po((root/p.PO).read_text())
    scene = root/'games/tbs/src/scene'
    sources = {str(path.relative_to(root)):path.read_text() for path in scene.rglob('*') if path.suffix in ('.c','.inc')}
    baseline = json.loads((root/'docs/round603-evidence/pagination-baseline.json').read_text())
    known = {p.fingerprint(f) for f in baseline['findings']}
    r = p.audit(entries, sources)
    assert not [f for f in r['findings'] if f['severity']=='defect_candidate' and p.fingerprint(f) not in known]


def test_fingerprint_ignores_only_line_shift():
    a = {'text':'started.', 'line':1, 'source':'a.inc'}
    assert p.fingerprint(a)==p.fingerprint(dict(a,line=9))
    assert p.fingerprint(a)!=p.fingerprint(dict(a,text='ended.'))


def test_substituted_item_ability_class_and_number_are_not_orphaned_words():
    for control in ('argument_item_name:2', 'argument_ability_name', 'argument_class_name:1', 'argument_signed_number'):
        entries = {'MsgA': (1, 'Received {' + control + '}.{end_wait}')}
        assert not p.audit(entries, {})['findings']
