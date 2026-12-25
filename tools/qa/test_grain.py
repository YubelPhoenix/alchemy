"""Port Veylan's side of the grain boat: asked for once, and both towns and the smith are changed by it."""
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; S = ROOT/'games/tbs/src/scene'
NORTH, TABLES, BLEAK, LOWER, PO = (S/'northroad.c').read_text(), (S/'northroad_scene_tables.inc').read_text(), (S/'bleakwatch.inc').read_text(), (S/'lower_world.c').read_text(), (ROOT/'games/tbs/text/en.po').read_text()
SHOP = (ROOT/'games/tbs/src/shop/shop/artifacts.c').read_text()

def test_it_is_asked_only_after_the_square_and_once():
    assert 'if (GameFlag_Get(FLAG_BLEAK_TOLD) && !GameFlag_Get(FLAG_GRAIN_AGREED)) {\n        Northroad_AskForGrain(actor);' in NORTH

def test_pell_is_in_one_place_at_a_time():
    assert '{ SPRITE_NERETH_PELL, IF_FLAG_SET(FLAG_GRAIN_AGREED)' in TABLES and 'MIREHAVEN_IS_HERE && GameFlag_Get(FLAG_GRAIN_AGREED)) Actor_SetPosition(MIRE_PELL' in LOWER

def test_the_innkeeper_has_bread_only_when_it_has_come():
    assert 'GameFlag_Get(FLAG_GRAIN_AGREED) ? MsgAfterInnkeeper : MsgGrainInnWaits' in BLEAK

def test_the_new_counters_are_real_rows():
    body = SHOP.split('sStockTable[SHOP_STOCK_ROWS][SHOP_STOCK_COLUMNS] = {', 1)[1].split('};', 1)[0]
    rows = [[int(n) for n in re.findall(r'-?\d+', re.sub(r'/\*.*?\*/', '', r))] for r in re.findall(r'\{(.*?)\}', body, re.S)]
    assert len(rows) == int(re.search(r'SHOP_STOCK_ROWS = (\d+)', SHOP)[1]) == 46 and all(len(r) == 33 for r in rows)
    assert 'Shop_Run(40, pell)' in NORTH and 'Shop_Run(41, BLEAK_SELLER)' in BLEAK

def test_words():
    for m in set(re.findall(r'Msg(?:Grain|Pell|VeylanSmithy)\w*', NORTH+TABLES+BLEAK)): assert f'msgctxt "{m}"' in PO, m
