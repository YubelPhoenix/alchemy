"""Regression checks for the exterior's collision footprints and actor priority."""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'qa/map_graphics'),
                str(HERE.parents[1] / 'qa/collision')]

import nythera_blockout as nb
import composition_bench as bench
import sim


class NytheraClearance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cv, cls.plan = nb.build()
        cls.m = nb.as_map(cls.cv, nb.render(cls.cv))
        cls.play = bench.play_area(cls.m, [tuple(cls.plan['entry'])])

    def test_transparent_house_margins_are_walkable(self):
        # Actor-grid coordinates: western inn margin and east of two houses.
        for cell in [(29, 20), (30, 20), (30, 19), (31, 19), (32, 19),
                     *[(35, z) for z in range(11, 16)],
                     *[(33, z) for z in range(29, 34)]]:
            self.assertIn(cell, self.play, cell)
        # Structural walls remain solid.
        for cell in [(29, 23), (31, 23), (32, 32), (33, 14)]:
            self.assertIn(cell, self.cv.blocked, cell)

    def test_door_head_and_feet_clearance(self):
        for name, (x, gz) in nb.door_thresholds().items():
            for z in (gz, gz + 1):
                y = z - self.cv.shape[x, z][1] // 2
                for row in (y - 1, y):
                    self.assertFalse(any(self.cv.cells[2][row][x]), (name, row))

    def test_stair_lip_and_treads_behind_actor(self):
        for x, lip, _, _ in nb.STAIRS:
            for col in (x, x + 1):
                for y in range(lip - 1, lip + 4):
                    self.assertFalse(any(self.cv.cells[2][y][col]), (col, y))

    def test_connected_and_reciprocal(self):
        self.assertEqual(self.play, set(self.cv.shape) - self.cv.blocked)
        for cell in self.plan['targets'].values():
            self.assertIn(tuple(cell), self.play)
        reverse = {'N': 'S', 'S': 'N', 'E': 'W', 'W': 'E'}
        for x, z in self.play:
            for d, (_, dx, dz) in sim.CARD.items():
                if (x + dx, z + dz) in self.play:
                    self.assertEqual(sim.edge(self.m, x, z, d),
                                     sim.edge(self.m, x + dx, z + dz, reverse[d]))


if __name__ == '__main__':
    unittest.main()
