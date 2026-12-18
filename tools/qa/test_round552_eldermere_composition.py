"""Eldermere R552: what outlives its picture. The December 2026 land replaced the pinned cells, with Ayre's agreement;
test_eldermere_land.py covers entrances, doors, ledge, edges and old saves by what they must do."""
from pathlib import Path
import re, sys
from round_source_scope import ROOT, at, function
sys.path[:0] = [str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/qa/collision')]

BASE='dfd5bf01d8deebb9a283b09b1e42c44e93a5714a'
SCENE='games/tbs/src/scene/'

def test_saved_position_repair_is_unchanged():
    body=function((ROOT/(SCENE+'northroad.c')).read_text(),'Northroad_EldermereSettleKeptPosition')
    assert [int(v,16) for v in re.findall(r'0x([0-9a-f]{8}),',body)]==[0x07800780,0x07800780,0x00c00780,0x00c00780,0x00000780,0x00000200]
    assert 'column < 20 ? 184 : 472' in body and 'PIXELS(280)' in body and 'FLAG_KEEP_PARTY_POSITION' in body

def test_existing_quest_scope():
    for p in (SCENE+'quest_eldermere_levy.inc',SCENE+'eldermere_levy_event.inc','games/tbs/include/flags.h','games/tbs/text/en.po'):
        assert (ROOT/p).read_text()==at(BASE,p)
