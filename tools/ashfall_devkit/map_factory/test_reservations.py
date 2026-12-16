"""Reservations: cells a Forge map's events address, in map and grid-window coordinates."""
import json
import unittest
from pathlib import Path

import reservations as R
from mapfab import Builder, load_spec

HERE = Path(__file__).resolve().parent


class Reservations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = load_spec(str(HERE / 'specs/forge_demo/cave_rooms_demo.json'))
        cls.b = Builder(cls.spec)
        cls.b.build()
        cls.res = R.with_grid(R.from_builder(cls.b), *cls.spec['size'])

    def test_hidden_room_keep_at_is_reserved(self):
        keep = [r for r in self.res if r['kind'] == 'keep']
        self.assertEqual(len(keep), 1)
        # The kept alcove is the copy source the Reveal event reads (near keep_at [35, 25]).
        self.assertEqual(keep[0]['rect'][:2], list(self.b.spots['chest_b_open_from']))
        target = next(r for r in self.res if r['kind'] == 'target')
        self.assertEqual(keep[0]['rect'][2:], target['rect'][2:])

    def test_grid_windows_and_planner_cells(self):
        W, H = self.spec['size']
        for r in self.res:
            x, y, w, h = r['rect']
            self.assertEqual(r['grid'], [[x, y, w, h], [x + W, y, w, h], [x, y + H, w, h]])
            self.assertFalse(r.get('outside_map'))
        cells = R.planner_cells(self.res)
        self.assertEqual(cells, sorted(cells))
        self.assertTrue(all(0 <= x < 128 and 0 <= y < 128 for x, y in cells))

    def test_stash_and_quest_puzzles(self):
        self.b.stashes = [[2, 3, 2, 1]]
        res = R.from_builder(self.b)
        self.assertIn([2, 3, 2, 1], [r['rect'] for r in res if r['kind'] == 'stash'])
        cfg = {'puzzles': {
            'vine': {'kind': 'growth_vine', 'scene': 'A', 'cells': [5, 6, 1, 3], 'attrs_from': [30, 2]},
            'hollow': {'kind': 'reveal_hollow', 'scene': 'B', 'cells': [8, 8, 2, 2], 'open_from': [33, 20]},
            'plate': {'kind': 'pillar_plate', 'scene': 'A', 'target': [4, 4], 'gate': [9, 1, 2, 1], 'open_from': [30, 5]}}}
        got = {(r['source'], tuple(r['rect'])) for r in R.from_quest(cfg, 'A')}
        self.assertIn(('puzzle vine.attrs_from', (30, 2, 1, 3)), got)
        self.assertIn(('puzzle plate.open_from', (30, 5, 2, 1)), got)
        self.assertIn(('puzzle plate.target', (4, 4, 1, 1)), got)
        self.assertFalse(any(s.startswith('puzzle hollow') for s, _ in got))

    def test_spec_report_is_json(self):
        json.dumps(self.res)


if __name__ == '__main__':
    unittest.main()
