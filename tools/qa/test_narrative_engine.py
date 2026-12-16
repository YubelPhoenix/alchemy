"""Regression tests for the Narrative Continuity Engine (tools/qa/narrative).

Synthetic scenes keep the tests independent of live content; the last tests run on the real tree.
Run: python3 -m pytest -q tools/qa/test_narrative_engine.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from narrative.cflow import SceneModel, Flags, AND, NOT, OR, lit, implies, TRUE, FALSE  # noqa: E402
from narrative.engine import Engine, new_proven_findings  # noqa: E402

PO = '''msgctxt "MsgTestMeet"
msgid "20000"
msgstr "I'm the double."

msgctxt "MsgTestRecall"
msgid "20001"
msgstr "You took the medicine."

msgctxt "MsgTestRecallNext"
msgid "20002"
msgstr "And then you ran."

msgctxt "MsgTestKegare"
msgid "20003"
msgstr "Kegare, stop!"

msgctxt "MsgTestReveal"
msgid "20004"
msgstr "The Empyror sends me."
'''

SCENE = '''
#define FLAG_TEST_MEDICINE 0xd00
#define FLAG_TEST_MET 0xd01
#define FLAG_TEST_PENDING 0xd02
#define FLAG_TEST_WON 0xd03
enum { ACTOR_DOUBLE = ACTOR_FIRST_PLACED, ACTOR_ELDER };

static void Test_Meet(void) {
  Event_Start();
  GameFlag_Set(FLAG_TEST_MET);
  Event_SetMessageId(MsgTestMeet);
  Event_ShowMessage(ACTOR_DOUBLE, 0);
  GameFlag_Set(FLAG_TEST_PENDING);
  Event_End();
}

static void Test_AfterBattle(void) {
  if (!GameFlag_Get(FLAG_TEST_PENDING)) return;
  GameFlag_Clear(FLAG_TEST_PENDING);
  GameFlag_Set(FLAG_TEST_WON);
}

// Earned: shown only after the medicine was taken; two lines follow sequentially.
static void Test_EarnedCallback(void) {
  Event_Start();
  if (GameFlag_Get(FLAG_TEST_MEDICINE)) {
    Event_SetMessageId(MsgTestRecall);
    Event_ShowMessage(ACTOR_MIA, 0);
    Event_ShowMessage(ACTOR_MIA, 0);
  }
  Event_End();
}

// Unearned: the else branch shows the callback when the medicine was never taken.
static void Test_UnearnedCallback(void) {
  Event_Start();
  if (GameFlag_Get(FLAG_TEST_MET)) {
    Event_SetMessageId(MsgTestMeet);
  } else {
    Event_SetMessageId(MsgTestRecall);
  }
  Event_ShowMessage(ACTOR_ELDER, 0);
  Event_End();
}

// The name only after meeting her, through a flag (WON) whose setter needs a cleared flag (PENDING) set after MET.
static void Test_NameAfterWin(void) {
  if (GameFlag_Get(FLAG_TEST_WON)) {
    Event_SetMessageId(MsgTestKegare);
    Event_ShowMessage(ACTOR_MIA, 0);
  }
}

static void Test_NameTooEarly(void) {
  Event_SetMessageId(MsgTestKegare);
  Event_ShowMessage(ACTOR_PARTY_LEADER, 0);
}

static const struct ActorTemplate gTest_Actors[] = {
  { SPRITE_KEGARE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, 0, 0, 0, 0, 0 },
  { SPRITE_ELDER, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, 0, 0, 0, 0, 0 },
  { -1 }
};

static const struct Trigger gTest_Triggers[] = {
  { TRIGGER_TALK, ACTOR_DOUBLE, FLAG_TEST_MET, EVENT(Test_Meet) },
  { TRIGGER_TALK, ACTOR_DOUBLE, CONDITION_ALWAYS, EVENT(Test_AfterBattle) },
  { TRIGGER_TALK, ACTOR_ELDER, IF_FLAG_SET(FLAG_TEST_MEDICINE), EVENT(Test_EarnedCallback) },
  { TRIGGER_TALK, ACTOR_ELDER, CONDITION_ALWAYS, EVENT(Test_UnearnedCallback) },
  { TRIGGER_STEP, 1, CONDITION_ALWAYS, EVENT(Test_NameAfterWin) },
  { TRIGGER_STEP, 2, CONDITION_ALWAYS, EVENT(Test_NameTooEarly) },
  { -1 }
};
'''

CANON = {
    'names': {'Kegare': {'learned': ['FLAG_TEST_MET'], 'introduced_by': []}},
    'facts': [{'id': 'medicine', 'learned': ['FLAG_TEST_MEDICINE'], 'references': ['MsgTestRecall', 'MsgTestRecallNext']}],
    'revelations': {'terms': [{'term': 'Empyror', 'protects': "???'s identity", 'allowed': []}]},
    'revisions': [{'id': 'ash-jenna-vale-only', 'superseded': 'Ash Jenna may appear only in Vale',
                   'by': 'Vale holds only her superboss battle', 'rule_must_stay_retired': 'ashjenna-vale'}],
}


def make(tmp_path, scene=SCENE, canon=CANON, validator=None):
    root = tmp_path
    (root / 'games/tbs/include').mkdir(parents=True)
    (root / 'games/tbs/src/scene').mkdir(parents=True)
    (root / 'games/tbs/text').mkdir(parents=True)
    (root / 'games/tbs/text/en.po').write_text(PO)
    (root / 'games/tbs/include/flags.h').write_text('#define FLAG_COLOSSO_OVER 0x900\n')
    (root / 'games/tbs/src/scene/test.c').write_text(scene)
    if validator is not None:
        (root / 'tools/qa').mkdir(parents=True)
        (root / 'tools/qa/continuity_validator.py').write_text(validator)
    eng = Engine(root=root, canon=canon, vanilla=None)
    eng.run(semantic=False)
    return eng


def ids(eng, cls=None):
    return {f['id'] for f in eng.findings if cls is None or f['cls'] == cls}


# --- the condition algebra ---------------------------------------------------------------------------------------
def test_dnf_algebra():
    a, b = lit('a'), lit('b')
    assert AND(a, NOT(a)) == FALSE
    assert OR(a, NOT(a)) == OR(NOT(a), a)
    assert implies(AND(a, b), 'a')
    assert not implies(OR(a, b), 'a')
    assert NOT(OR(a, b)) == AND(NOT(a), NOT(b))
    assert implies(lit('w'), 'm', closure={'w': {'m'}})


# --- earned versus unearned callbacks -----------------------------------------------------------------------------
def test_earned_callback_is_not_reported(tmp_path):
    eng = make(tmp_path)
    assert not any('Test_EarnedCallback' in i for i in ids(eng))


def test_sequential_line_is_resolved_and_earned(tmp_path):
    eng = make(tmp_path)
    shown = {(ctx, d.func) for ctx, d, _, _ in eng.shown}
    assert ('MsgTestRecallNext', 'Test_EarnedCallback') in shown      # reached through the message cursor
    assert not any('MsgTestRecallNext' in i for i in ids(eng))


def test_unearned_callback_is_proven(tmp_path):
    eng = make(tmp_path)
    assert 'NCE-unearned-MsgTestRecall-Test_UnearnedCallback' in ids(eng, 'proven')
    f = next(f for f in eng.findings if f['id'] == 'NCE-unearned-MsgTestRecall-Test_UnearnedCallback')
    assert '!FLAG_TEST_MET' in f['failing_path']      # the else branch
    assert f['source'].endswith('Test_UnearnedCallback')


def test_trigger_order_shadows_later_rows(tmp_path):
    """The unearned event's second trigger row only runs when the first (medicine set) does not."""
    eng = make(tmp_path)
    f = next(f for f in eng.findings if f['id'] == 'NCE-unearned-MsgTestRecall-Test_UnearnedCallback')
    assert '!FLAG_TEST_MEDICINE' in f['failing_path']


def test_fixing_the_guard_resolves_the_finding(tmp_path):
    fixed = SCENE.replace('''  } else {
    Event_SetMessageId(MsgTestRecall);
  }''', '''  } else if (GameFlag_Get(FLAG_TEST_MEDICINE)) {
    Event_SetMessageId(MsgTestRecall);
  }''')
    eng = make(tmp_path, scene=fixed)
    assert not any(i.startswith('NCE-unearned-MsgTestRecall-Test_Unearned') for i in ids(eng))


# --- character knowledge ---------------------------------------------------------------------------------------
def test_name_through_derived_implication_is_earned(tmp_path):
    eng = make(tmp_path)
    assert eng.closure.get('0xd03', set()) >= {'0xd01'}            # WON implies MET via the cleared PENDING flag
    assert '0xd02' not in eng.closure.get('0xd03', set())          # a cleared flag is never implied afterwards
    assert not any('Test_NameAfterWin' in str(f.get('source')) for f in eng.findings)


def test_party_saying_name_too_early_is_proven(tmp_path):
    eng = make(tmp_path)
    assert 'NCE-name-before-learned-Kegare-MsgTestKegare' in ids(eng, 'proven')


# --- revelation guard -----------------------------------------------------------------------------------------
def test_revelation_reported_and_allowed_is_a_mystery(tmp_path):
    eng = make(tmp_path)
    assert 'NCE-revelation-Empyror-MsgTestReveal' in ids(eng, 'review')
    canon = json.loads(json.dumps(CANON))
    canon['revelations']['terms'][0]['allowed'] = ['MsgTestReveal']
    eng = make(tmp_path / 'b', canon=canon)
    assert 'NCE-revelation-approved-Empyror-MsgTestReveal' in ids(eng, 'mystery')
    assert not any(i.startswith('NCE-revelation-Empyror') for i in ids(eng))


# --- canon revisions: Ash Jenna's former Vale-only restriction ----------------------------------------------------
RETIRED_RULE = '''RULES = (
    ('ashjenna-vale', lambda c, t: 'Ash Jenna' in t and 'vale' not in c.lower(), 'Ash Jenna outside Vale'),
)
'''


def test_reintroducing_ash_jenna_vale_only_rule_is_proven(tmp_path):
    eng = make(tmp_path, validator=RETIRED_RULE)
    assert 'NCE-superseded-rule-ash-jenna-vale-only' in ids(eng, 'proven')


def test_live_validator_keeps_ash_jenna_vale_rule_retired():
    eng = Engine.__new__(Engine)
    eng.root, eng.findings = ROOT, []
    eng.canon = json.loads((ROOT / 'docs/ashfall-narrative-canon.json').read_text())
    eng.revisions()
    assert not eng.findings


def test_live_canon_records_ash_jenna_decision():
    canon = (ROOT / 'docs/ashfall-current-canon.md').read_text()
    assert 'Vale is her permanent optional superboss location only' in canon
    assert 'not a restriction on narrative appearances' in canon
    assert 'do not move the superboss' in canon


# --- the real tree ---------------------------------------------------------------------------------------------
def test_live_tree_has_no_unbaselined_proven_findings():
    eng = Engine()
    eng.run(semantic=False)
    base = json.loads((ROOT / 'docs/ashfall-narrative-findings.json').read_text())['findings']
    new = [f['id'] for f in new_proven_findings(eng.findings, base)]
    assert not new, new


def test_live_kegare_callbacks_are_earned():
    """Pass 375: Mia never claims restitution she did not make; the Altin callbacks need their own events."""
    eng = Engine()
    eng.knowledge()
    assert not [f for f in eng.findings if f['rule'] == 'unearned'], eng.findings


# --- reader regressions found during the 2026-12-07 audit ---------------------------------------------------------
HELPERS = SCENE.replace('''static void Test_NameTooEarly(void) {''', '''static void Test_LeaderSays(void) {
  Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 20);
}

// A helper that shows a line advances the caller's cursor (Venus aftermath, Heart's defeat).
static void Test_HelperCursor(void) {
  Event_SetMessageId(MsgTestRecall);
  Test_LeaderSays();
  Event_ShowMessage(ACTOR_ELDER, 0);
}

// A cursor saved and restored around inserted lines (Babi's audience).
static void Test_SavedCursor(void) {
  Event_SetMessageId(MsgTestMeet);
  {
    s32 next = gFieldWork->message;
    Event_SetMessageId(MsgTestReveal);
    Event_ShowMessage(ACTOR_ELDER, 0);
    gFieldWork->message = next;
  }
  Event_ShowMessage(ACTOR_DOUBLE, 0);
}

static void Test_NameTooEarly(void) {''').replace('''  { -1 }
};
''', '''  { TRIGGER_STEP, 3, IF_FLAG_SET(FLAG_TEST_MEDICINE), EVENT(Test_HelperCursor) },
  { TRIGGER_STEP, 4, CONDITION_ALWAYS, EVENT(Test_SavedCursor) },
  { -1 }
};
''', 1)


def test_helper_advances_cursor_with_its_speaker(tmp_path):
    eng = make(tmp_path, scene=HELPERS)
    got = {(ctx, d.speaker) for ctx, d, _, _ in eng.shown if d.func == 'Test_HelperCursor'}
    assert got == {('MsgTestRecall', 'ACTOR_PARTY_LEADER'), ('MsgTestRecallNext', 'ACTOR_ELDER')}


def test_saved_cursor_is_restored(tmp_path):
    eng = make(tmp_path, scene=HELPERS)
    got = {(ctx, d.speaker) for ctx, d, _, _ in eng.shown if d.func == 'Test_SavedCursor'}
    assert got == {('MsgTestReveal', 'ACTOR_ELDER'), ('MsgTestMeet', 'ACTOR_DOUBLE')}


def test_many_branches_never_invent_an_implication():
    """Umbral Rift: more paths than CAP once dropped the branch without ???'s duel and implied an order that
    does not exist (Rift beaten => ??? done). Overflow must widen the reach, not narrow it."""
    from narrative import cflow
    reach = TRUE
    for i in range(10):
        reach = AND(reach, OR(lit(f'x{i}'), lit(f'y{i}')))
    reach = AND(reach, OR(lit('done'), lit('early')))
    assert len(reach) <= cflow.CAP
    assert not implies(reach, 'done')
    assert not implies(reach, 'early')


def test_live_rift_does_not_imply_mystery_duel():
    from narrative.cflow import SceneModel
    m = SceneModel(ROOT)
    imp = m.implications()
    assert m.flags.key('FLAG_DARK_MYSTERY_DONE') not in imp.get(m.flags.key('FLAG_DARK_RIFT_BEATEN'), set())


def test_pending_protected_revelation_is_review_not_approval(tmp_path):
    canon = json.loads(json.dumps(CANON))
    canon['revelations']['terms'][0]['pending_author_review'] = ['MsgTestReveal']
    eng = make(tmp_path, canon=canon)
    assert 'NCE-revelation-pending-Empyror-MsgTestReveal' in ids(eng, 'review')
    assert not ids(eng, 'mystery')

def test_gate_blocks_promoted_and_reintroduced_findings():
    finding = {'id': 'example', 'cls': 'proven'}
    for status, cls in [('open', 'review'), ('open', 'mystery'), ('resolved', 'proven')]:
        assert new_proven_findings([finding], {'example': {'status': status, 'cls': cls}}) == [finding]
    assert not new_proven_findings([finding], {'example': {'status': 'open', 'cls': 'proven'}})


def test_sarah_macro_knowledge_paths(tmp_path):
    """The actual shared Sarah dialogue macros preserve gates and speaker."""
    eng = make(tmp_path, scene=SCENE + '''
static void Test_SarahEarned(void) {
  if (GameFlag_Get(FLAG_TEST_MEDICINE)) {
    SARAH_ISAAC_SAYS(MsgTestRecall);
    SARAH_SAYS(ACTOR_DOUBLE, MsgTestRecallNext);
  }
}
static void Test_SarahUnearned(void) {
  SARAH_ISAAC_SAYS(MsgTestRecall);
}
''')
    assert not any('Test_SarahEarned' in i for i in ids(eng))
    assert 'NCE-unearned-MsgTestRecall-Test_SarahUnearned' in ids(eng)
    assert any(ctx == 'MsgTestRecall' and d.func == 'Test_SarahEarned' and d.speaker == 'ACTOR_PARTY_LEADER' for ctx,d,_,_ in eng.shown)
    assert any(ctx == 'MsgTestRecallNext' and d.func == 'Test_SarahEarned' and d.speaker == 'ACTOR_DOUBLE' for ctx,d,_,_ in eng.shown)


# --- reader regressions found during the Pass 457 audit (2026-12-07) ----------------------------------------------
NUMERIC = SCENE.replace('''static void Test_NameTooEarly(void) {''', '''// Alderwatch shows lines by raw message number.
static void Test_NumericId(void) {
  Event_SetMessageId(20001);
  Event_ShowMessageAndWait(ACTOR_ELDER, 0);
}

// Laurel at Tret: a branch that shows its line and returns must not leak its cursor into the shared tail.
static void Test_ReturningBranch(void) {
  if (GameFlag_Get(FLAG_TEST_MET)) {
    Event_SetMessageId(MsgTestMeet);
    Event_ShowMessageAndWait(ACTOR_ELDER, 0);
    Event_End();
    return;
  } else {
    Event_SetMessageId(MsgTestKegare);
  }
  Event_ShowMessageAndWait(ACTOR_ELDER, 0);
}

static void Test_NameTooEarly(void) {''').replace('''  { -1 }
};
''', '''  { TRIGGER_STEP, 5, CONDITION_ALWAYS, EVENT(Test_NumericId) },
  { TRIGGER_STEP, 6, CONDITION_ALWAYS, EVENT(Test_ReturningBranch) },
  { -1 }
};
''', 1)


def test_numeric_message_ids_are_resolved(tmp_path):
    eng = make(tmp_path, scene=NUMERIC)
    got = {ctx for ctx, d, _, _ in eng.shown if d.func == 'Test_NumericId'}
    assert got == {'MsgTestRecall'}


def test_returning_branch_does_not_leak_its_cursor(tmp_path):
    eng = make(tmp_path, scene=NUMERIC)
    got = {ctx for ctx, d, _, _ in eng.shown if d.func == 'Test_ReturningBranch'}
    assert got == {'MsgTestMeet', 'MsgTestKegare'}       # never MsgTestRecall (MsgTestMeet + 1)


def test_retired_message_cannot_be_reconnected(tmp_path):
    eng = make(tmp_path)
    path = tmp_path / 'docs/ashfall-retired-story-messages.json'
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps({'messages': {'MsgTestMeet': {'id': 20000, 'protected': True},
                                             'MsgTestAbsent': {'id': 20099, 'protected': False}}}))
    eng.orphans()
    assert 'NCE-retired-message-MsgTestMeet' in ids(eng, 'proven')
    assert 'NCE-retired-slot-MsgTestAbsent' in ids(eng, 'proven')
    assert 'NCE-retired-slot-MsgTestMeet' not in ids(eng, 'proven')
