"""Round 148: existing rumor scenes remain independent and earned."""
import re
from pathlib import Path
from test_pass457_xian_aftercare import entries
ROOT = Path(__file__).resolve().parents[2]
SC = ROOT/'games/tbs/src/scene'


def test_edited_messages_and_pagination():
    cat = entries((ROOT/'games/tbs/text/en.po').read_text())
    ids = {11577,11578,11579,11580,11581,11582,11619,11620,12966,12967,12968,12969}
    rows = {}
    for p in (ROOT/'tools/dark_story').glob('*.tsv'):
        for row in p.read_text().splitlines():
            if re.match(r'^\d{5}\t',row):
                k,c,t = row.split('\t',2)
                if int(k) in ids:
                    assert k not in rows
                    rows[k]=(c,t)
    assert {int(k) for k in rows} == ids
    for k,(ctx,text) in rows.items():
        assert cat[k] == (ctx,text)
        for page in text.removesuffix('{end_wait}').split('{page_break}'):
            lines = page.split(r'\n')
            assert len(lines)<=3 and all(0<len(line)<=27 for line in lines)
    assert 'rumor' in rows['12967'][1]
    assert 'seen her' in cat['13121'][1] or 'never saw her' in cat['13121'][1]
    assert 'think of me' in rows['11581'][1]
    assert 'stranger' in rows['11620'][1]


def test_earned_callback_and_distinct_witnesses():
    dock=(SC/'kalay_tolbi_docks.c').read_text().split('static void KalayTolbiDocks_AshLandfallDecoy(void) {',1)[1].split('// A party that chose Ash Jenna',1)[0]
    assert dock.index('MsgWeyardAshDockWitnessResists') < dock.index('MsgWeyardAshDockIsaac') < dock.index('MsgWeyardAshDockThreat')
    assert 'GameFlag_Get(FLAG_COLOSSO_OVER)' in dock
    tolbi=(SC/'tolbi.c').read_text().split('static void Tolbi_ExcitedManAfterColosso(void) {',1)[1].split('/// Ash Jenna',1)[0]
    assert 'GameFlag_Get(FLAG_COLOSSO_OVER)' in tolbi
    assert tolbi.index('MsgWeyardAshLeadReveal') < tolbi.index('MsgWeyardAshLeadIsaac') < tolbi.index('MsgWeyardAshLeadRegret') < tolbi.index('GameFlag_Set(FLAG_WEYARD_ASH_TOLBI_FALSE_LEAD)')
    assert 'FLAG_WEYARD_ASH_DOCKS_DECOY' not in tolbi
    lal=(SC/'lalivero.c').read_text()
    assert re.search(r'if \(GameFlag_Get\(FLAG_WEYARD_ASH_TOLBI_FALSE_LEAD\)\) \{\s*Event_SetMessageId\(MsgWeyardAshLeadConsequenceIsaac\);.*?Event_SetMessageId\(MsgWeyardAshLeadConsequenceJenna\);',lal,re.S)
