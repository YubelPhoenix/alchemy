from round_anchor import anchored
"""Round169: local sighting staging only; preserve geometry and all other scene code."""
from pathlib import Path
import subprocess, sys
ROOT = Path(__file__).resolve().parents[2]
BASE = 'edcb8b36df701ed22a0a5521e682c67070d772f8'
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab as m

@anchored("32307f5e6b")
def test_scope_and_clear_approach():
    p = 'games/tbs/src/scene/umbral_rift.c'
    old = subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
    new = (ROOT/p).read_text()
    a = old.index('static void UmbralRift_WraithGlimpse(void) {')
    b = old.index('// Near the Ritual arch',a)
    expected = old[:a]+old[a:b].replace('FACING_EAST','FACING_NORTH')+old[b:]
    expected = expected.replace('MOVEMENT_TYPE_STAND, PIXELS(408), 0, PIXELS(104), FACING_SOUTH,','MOVEMENT_TYPE_STAND, PIXELS(392), 0, PIXELS(56), FACING_SOUTH,')
    assert new == expected
    s = m.Source.get('fab_rift_fractured')
    assert s.cell(0,24,3)[1:] == (0,0)
    assert s.cell(0,25,6)[1:] == (0,0)
    assert s.cell(0,23,5)[1] == 40
    assert subprocess.check_output(['git','diff',BASE,'--','games/tbs/src/map/fab_rift_fractured'],cwd=ROOT) == b''
