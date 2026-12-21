"""Standalone unittest-compatible tests for the editorial and map QA entry point."""
import unittest
from ashfall_qa import editorial, doorways, ROOT, TOWNS


class AshfallQATests(unittest.TestCase):
    def test_contractions_only_custom_conversation_and_formal_exempt(self):
        entries = {
            'MsgNytheraTalk': (1, 'I am here. You cannot leave.{end_wait}'),
            'MsgDarkSarahFormal': (2, 'I am here.{end_wait}'),
            'MsgDarkSarahMixed': (3, 'I am here.{end_wait}'),
            'MsgVanilla': (4, 'I am here.{end_wait}'),
        }
        r = editorial(entries, {'MsgDarkSarahFormal': {'hama'},
                                'MsgDarkSarahMixed': {'hama', 'sarah'}})
        self.assertEqual([f['id'] for f in r['stiff_contractions']], [1, 3])

    def test_headcounts_are_review_candidates(self):
        r = editorial({'MsgNytheraA': (1, 'Thirteen people died.'),
                       'MsgWeyardB': (2, 'Four of us survived.'),
                       'MsgDarkA': (3, 'There are 11 villagers.'),
                       'MsgVanilla': (4, 'Eleven died.')})
        self.assertEqual([f['id'] for f in r['unverified_headcounts']], [1, 2, 3])

    def test_actual_town_registry_and_nythera_returns(self):
        rows = doorways(ROOT)
        self.assertEqual({r['town'] for r in rows}, set(TOWNS))
        homes = [r for r in rows if r['town']=='NorthroadMoonlightVillage' and r.get('event') in range(2,7)]
        self.assertEqual(len(homes),5)
        self.assertTrue(all(r['status']=='static_pass' and r['return_events'] for r in homes))
        self.assertTrue(all('native' in r['roof_overhang'] for r in homes))


if __name__ == '__main__':
    unittest.main()
