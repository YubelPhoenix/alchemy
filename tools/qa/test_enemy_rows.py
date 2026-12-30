"""Every numbered row of the enemies' table stands at its number, and the empty name that ends the table stands once, last.
(30 December 2026: a merge left a second one in the middle, and Kaelen fought with the Baker's moves in the Crucible.)"""
import re
from pathlib import Path


def test_rows_stand_at_their_numbers():
    t = (Path(__file__).resolve().parents[2] / 'games/tbs/src/game/enemies.c').read_text()
    t = t[t.index('gEnemy_Definitions['):]
    row, said, wrong = -1, None, []
    for m in re.finditer(r'\n    // Row (\d+)|\n    \{\n', t):
        if m[1]:
            said = int(m[1])
            continue
        row += 1
        if said is not None and said != row:
            wrong.append((said, row))
        said = None
    assert not wrong, f'(row in the comment, row it is): {wrong[:5]}'
    assert t.count('.name = "\\xff"') == 1
