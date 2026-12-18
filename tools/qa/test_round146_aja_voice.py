"""Optional Aja voice remediation: preserve the witnesses and knowledge gates."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
SC = ROOT / 'games/tbs/src/scene'


def test_catalogue_and_optional_source():
    rows = (ROOT / 'tools/dark_story/phase459_round146_aja_voice.tsv').read_text().splitlines()[1:]
    po = (ROOT / 'games/tbs/text/en.po').read_text()
    ids = set()
    for row in rows:
        ident, ctx, text = row.split('\t')
        ids.add(int(ident))
        assert f'msgctxt "{ctx}"\nmsgid "{ident}"\nmsgstr "{text}"' in po
        assert all(len(line) <= 27 for page in text.removesuffix('{end_wait}').split('{page_break}') for line in page.split(r'\n'))
        assert all(len(page.split(r'\n')) <= 3 for page in text.split('{page_break}'))
        assert not any(term in text for term in ('Masanari', 'Yatagarasu', 'Hattori'))
    assert ids == {11372,11373,11374,11375,11376,11377,11378,11380,11385,11388,11390,11391,11393,11396,11685}
    # The personal hint is an optional Mind Read, never assumed in later testimony.
    docks = (SC / 'kalay_tolbi_docks.c').read_text()
    assert 'PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_DOCKS_AJA, CONDITION_ALWAYS, MSGNO(MsgWeyardAjaTolbiAjaThought)' in docks
    body = docks.split('static void KalayTolbiDocks_TalkToAja(void) {',1)[1].split('/// The rooms at the docks',1)[0]
    assert re.search(r'if \(GameFlag_Get\(FLAG_ALDERWATCH_AJA_INTRO_DONE\)\) \{\s*Event_SetMessageId\(MsgWeyardAjaTolbiIsaacKnown\);\s*\} else \{\s*Event_SetMessageId\(MsgWeyardAjaTolbiIsaacUnknown\);',body)
    assert body.index('MsgWeyardAjaDockFinalOrder') < body.index('GameFlag_Set(FLAG_WEYARD_AJA_DOCKS_WITNESSED)') < body.index('MsgAjaDockPrivateStatement')
    assert 'FLAG_WEYARD_AJA_DOCKS_WITNESSED' in body.split('Event_Start();',1)[0]
    palace = (SC / 'babi_palace.c').read_text().split('static void BabiPalace_WitnessAjaSupply(void) {',1)[1].split('/// Returns the triggers',1)[0]
    assert palace.index('MsgWeyardAjaPalaceAja02') < palace.index('MsgWeyardAjaPalaceQuartermaster03') < palace.index('MsgWeyardAjaPalaceAja03') < palace.index('GameFlag_Set(FLAG_WEYARD_AJA_SUPPLY_WITNESSED)')
    assert 'MsgWeyardAjaTolbiAjaThought' not in palace
