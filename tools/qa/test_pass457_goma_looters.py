"""Pin the early formation and absence of invented culpability; native balance is separate."""
import re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def test_looters_exact_and_early():
    s=(ROOT/'games/tbs/src/battle/formations.c').read_text()
    r=re.search(r'// 400:.*?\n    \{(.*?)\n    \},',s,re.S).group(1)
    assert '.memberIds = {22, 110, 112}' in r
    assert '.minimumCounts = {1, 1, 1}' in r and '.maximumCounts = {1, 1, 1}' in r
    e=(ROOT/'games/tbs/src/game/enemies.c').read_text().split('gEnemy_Definitions[] = {')[1]
    rows=re.findall(r'^    \{\n(.*?)^    \},',e,re.M|re.S)
    assert [int(re.search(r'\.hp = (\d+)',rows[i])[1]) for i in (22,110,112)]==[85,60,70]
    assert all(int(re.search(r'\.level = (\d+)',rows[i])[1])<=6 for i in (22,110,112))
    assert 'ITEM_HERB' in rows[22] and 'ABILITY_THREATEN' in rows[110] and 'ABILITY_THREATEN' in rows[112]

def test_early_dialogue_does_not_assign_blame():
    s=(ROOT/'games/tbs/text/en.po').read_text()
    for i in ('12224','12494','05050','05117'):
        t=re.search(rf'msgid "{i}"\nmsgstr "(.*?)"',s)[1]
        assert 'Aja' not in t and 'Felix' not in t and 'Jenna' not in t
