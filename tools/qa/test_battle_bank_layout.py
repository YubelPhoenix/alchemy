"""Battle bank capacity (docs/battle-bank-capacity.md): the formation table and the debug party presets live at
the open end of the ROM, not in the pinned battle bank, and stay plain C data reached only through symbols."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class BattleBankLayout(unittest.TestCase):
    def rows(self):
        return [l.split('\t') for l in (ROOT / 'games/tbs/objects.tsv').read_text().splitlines() if l.startswith('main\t')]

    def test_moved_objects_are_in_the_rom_tail(self):
        place = {r[2]: r[1] for r in self.rows()}
        for obj in ('games/tbs/src/battle/formations', 'games/tbs/src/battle/debug_presets'):
            self.assertEqual(place.get(obj), 'rom_tail_02', obj)

    def test_they_come_after_everything_else_in_rom_tail_02(self):
        tail = [r[2] for r in self.rows() if r[1] == 'rom_tail_02']
        self.assertEqual(tail[-2:], ['games/tbs/src/battle/formations', 'games/tbs/src/battle/debug_presets'])

    def test_no_assembly_refers_to_them(self):
        for s in (ROOT / 'games/tbs/src').rglob('*.s'):
            text = s.read_text(errors='ignore')
            self.assertIsNone(re.search(r'\b(gFormations|gDebug_PartyPresets|gBattleFormation_LevelMatchedEnemies)\b', text), s)


if __name__ == '__main__':
    unittest.main()
