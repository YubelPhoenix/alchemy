"""Scope and native stock contract for Caer Vareth's existing shop."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
BASE = 'ad82c0db93ea4e5bb08870d6a25d2eae0b47cd59'
SCENE = 'games/tbs/src/scene/northroad.c'
TABLE = 'games/tbs/src/scene/northroad_scene_tables.inc'

def old(p):
    return subprocess.check_output(['git', 'show', f'{BASE}:{p}'], cwd=ROOT).decode()

def test_scene_scope():
    current = (ROOT / SCENE).read_text()
    start = current.index('/* Caer Vareth seamstress:')
    end = current.index('enum { ACTOR_CAER_CANDLEKEEPER', start)
    body = current[start:end]
    assert current[:start] + current[end:] == old(SCENE)
    assert 'Shop_Run(38, ACTOR_FIRST_PLACED)' in body
    assert 'MsgCaerVarethCaerVarethIn07' in body
    assert 'Event_Start();' in body and 'Event_End();' in body

def test_trigger_scope():
    current = (ROOT / TABLE).read_text()
    assert current.replace('EVENT(Northroad_TalkCaerVarethShop)', 'MSGNO(MsgCaerVarethCaerVarethIn07)', 1) == old(TABLE)

def test_existing_stock_and_art_unchanged():
    stock = 'games/tbs/src/shop/shop/artifacts.c'
    assert (ROOT / stock).read_text() == old(stock)
    assert subprocess.check_output(['git','diff',BASE,'--','games/tbs/src/map/fab_caer_vareth_in07'],cwd=ROOT) == b''
    sys.path.insert(0,str(ROOT / 'tools/ashfall_devkit'))
    import progressionforge as pf
    row = pf.load()['shops'][38]
    assert row['ordinary'] == [180,181,187,188,226,227]
    assert row['artifacts'] == []
