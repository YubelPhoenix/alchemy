"""After Tret is beaten the Water of Hermes heals him at once, as in the original game (the author, 22 December 2026: the fight at his roots is cut)."""
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; SC = ROOT/'games/tbs/src/scene'
def test_nothing_stands_between_the_water_and_tret():
    s = (SC/'kolima_forest_tree.c').read_text(); b = s[s.index('static void KolimaForestTree_UseHermesWater(void) {'):]; b = b[:b.index('\n}\n')]
    assert re.sub(r'\s+', ' ', b).endswith('if (GameFlag_Get(FLAG_TRET_DEFEATED) == 0) { KolimaForestTree_RejectHermesWater(); } else { KolimaForestTree_RestoreTret(); } Event_End();')
    assert 'WEYARD_TRET' not in s and 'WEYARD_TRET' not in (SC/'tree_rooms.c').read_text()
def test_no_line_speaks_of_the_cut_quest():
    t = (ROOT/'games/tbs/text/en.po').read_text(); assert 'MsgWeyardTret' not in t and 'MsgHollowRoots' not in t and 'the blight' not in t.lower()
