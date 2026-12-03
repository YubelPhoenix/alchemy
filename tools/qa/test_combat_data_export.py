import csv
import tempfile
import unittest
from pathlib import Path
from tools.qa.combat_data_export import enum_ids, slots, table_rows, export

ROOT = Path(__file__).resolve().parents[2]

class CombatExportTests(unittest.TestCase):
    def test_enum_alias_and_numeric_are_equivalent(self):
        ids = enum_ids('enum { ABILITY_ATTACK = 0x01, ABILITY_ALIAS = ABILITY_ATTACK };')
        self.assertEqual(slots('.abilities={ABILITY_ALIAS, 0x1}', ids),
                         slots('.abilities={1, ABILITY_ATTACK}', ids))
    def test_missing_and_overflow_slots(self):
        self.assertEqual(slots('.hp=42', {}), [0]*8)
        with self.assertRaises(ValueError):
            slots('.abilities={1,2,3,4,5,6,7,8,9}', {})
        with self.assertRaises(KeyError):
            slots('.abilities={ABILITY_UNKNOWN}', {})
    def test_source_comments_and_multiline_slots(self):
        source = 'gTable[] = {\n    // Sample\n    {\n        .abilities={1,\n        2}, // test\n    },\n};'
        rows = table_rows(source, 'gTable')
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0], 'Sample')
        self.assertEqual(slots(rows[0][1], {}), [1,2,0,0,0,0,0,0])
    def test_linked_tables_if_available(self):
        elf = ROOT/'out/tbs-en/symbols.elf'
        if not elf.exists(): self.skipTest('native ELF absent')
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            report = export(ROOT, elf, out, ROOT)
            self.assertGreaterEqual(report['ability_rows'], 540)
            self.assertEqual(report['source_verified_slots'], report['enemy_rows']*8)
            self.assertEqual(report['changed_slots'], 0)
            with (out/'sarah_stages.csv').open() as f: stages=list(csv.DictReader(f))
            self.assertEqual([int(x['hp']) for x in stages], [520,1600,3400,7000])
            self.assertEqual([int(x['turns']) for x in stages], [1,2,2,3])
            with (out/'abilities.csv').open() as f: abilities=list(csv.DictReader(f))
            self.assertEqual((abilities[531]['power'], abilities[531]['formula']), ('18','attack_multiplied'))

if __name__ == '__main__': unittest.main()
