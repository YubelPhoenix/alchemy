"""Mechanism states come from source: strip runs and their restore conditions."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mechanism_states as ms  # noqa: E402

INC = '''static const struct GaolStrip sOpen[] = {
  {90, 0, 2, 12, 8},
  {-1, 0, 0, 0, 0}
};
static const struct GaolStrip sDrain[] = {
  {91, 1, 1, 3, 4},
  {-1, 0, 0, 0, 0}
};'''
SRC = ''' if(GAOL_IS(Hall)&&GameFlag_Get(FLAG_A))Apply(sOpen);
 if(GAOL_IS(Hall)){if(GameFlag_Get(FLAG_A)&&GameFlag_Get(FLAG_B))Apply(sDrain);}'''


def test_parse_and_enumerate_states():
    arrays = ms.strip_arrays(INC)
    assert arrays == {'sOpen': [(90, 0, 2, 12, 8)], 'sDrain': [(91, 1, 1, 3, 4)]}
    rules = ms.restore_rules(SRC, arrays)
    assert [(s, n) for s, _, n in rules] == [('Hall', 'sOpen'), ('Hall', 'sDrain')]
    assert sorted(tuple(s['runs']) for s in ms.states(rules)) == [(), ('sOpen',), ('sOpen', 'sDrain')]


def test_apply_runs_copies_whole_cells_and_rejects_runs_off_the_grid():
    cells = [(0, 0, 0)] * (128 * 128); cells[0 * 128 + 90] = (7, 255, 1); cells[91] = (8, 0, 2)
    out, errors = ms.apply_runs(cells, {'sOpen': [(90, 0, 2, 12, 8)]}, ['sOpen'])
    assert out[8 * 128 + 12] == (7, 255, 1) and out[8 * 128 + 13] == (8, 0, 2) and not errors
    assert ms.apply_runs(cells, {'s': [(127, 0, 4, 0, 0)]}, ['s'])[1]


def test_real_scenes_have_no_errors():
    assert ms.main(['--root', str(Path(__file__).resolve().parents[4])]) == 0
