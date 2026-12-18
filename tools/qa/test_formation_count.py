"""FORMATION_COUNT must cover every formation formations.c defines; a formation
past it silently becomes formation 1 (a lone Vermin), as Pass 328's flood guard
(403) did while the count still ended at the Tret root defense (402)."""
import re, sys, unittest
from pathlib import Path
G = Path(__file__).resolve().parents[2] / 'games/tbs'
sys.path.insert(0, str(G.parents[1] / 'tools/ashfall_devkit/battleforge'))
import battleforge  # noqa: E402


class FormationCount(unittest.TestCase):
    def test_count_covers_every_formation(self):
        defs = dict(re.findall(r'#define (FORMATION_[A-Z0-9_]+) (\d+)\b', (G / 'include/heart_campaign.h').read_text()))
        expr = re.search(r'#define FORMATION_COUNT \((FORMATION_\w+) \+ 1\)', (G / 'src/battle/battle/formation.c').read_text())
        self.assertIsNotNone(expr, 'FORMATION_COUNT must name the last formation')
        self.assertEqual(int(defs[expr.group(1)]), max(map(int, defs.values())))
        rows = len(battleforge.parse_array(G / 'src/battle/formations.c', 'gFormations'))      # by id, designated entries included
        self.assertEqual(rows, int(defs[expr.group(1)]) + 1, 'gFormations rows must end at FORMATION_COUNT')


if __name__ == '__main__':
    unittest.main()
