#!/usr/bin/env python3
"""Elevation kit tests: terraces on every side, several levels, ladders, waterfalls (Pillow only)."""
import copy, json, sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mapfab  # noqa: E402

SPEC = json.loads((Path(__file__).resolve().parent / 'specs/forge_demo/terrace_goma.json').read_text())


def build(s):
    b = mapfab.Builder(s); b.build(); return b


def cell(b, x, y):
    p, beh, z = b.m.layers[0][y * b.m.W + x]
    return beh, tuple(b.tables.shapes[z])


class Levels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = build(SPEC)

    def test_three_levels_have_their_heights(self):
        self.assertEqual(cell(self.b, 2, 24)[1][1], 0)
        self.assertEqual(cell(self.b, 20, 13)[1][1], 4)
        self.assertEqual(cell(self.b, 10, 5)[1][1], 8)

    def test_edges_are_walls_except_ladders(self):
        self.assertEqual(cell(self.b, 5, 17)[0], mapfab.MB_WALL)
        self.assertEqual(cell(self.b, 2, 9)[0], mapfab.MB_WALL)
        self.assertEqual(cell(self.b, 17, 4)[0], mapfab.MB_WALL)           # east side of the upper level

    def test_ladders_join_upper_and_lower_heights(self):
        for x, ey, hi, lo in ((22, 17, 4, 0), (12, 9, 8, 4)):
            top, bottom = cell(self.b, x, ey), cell(self.b, x, ey + 1)
            self.assertEqual((top[0], top[1][1]), (mapfab.MB_CLIMB, hi))
            self.assertEqual((bottom[0], bottom[1][1]), (mapfab.MB_CLIMB, lo))

    def test_every_level_is_reached_through_the_ladders(self):
        r = mapfab.reachability(self.b)
        self.assertEqual(r['status'], 'passed', r)

    def test_without_ladders_the_levels_are_cut_off(self):
        s = copy.deepcopy(SPEC)
        for sec in s['sections']:
            for op in sec['ops']:
                op.pop('ladders', None)
        r = mapfab.reachability(build(s))
        self.assertEqual(r['status'], 'failed')
        self.assertEqual(len(r['unreachable_targets']), 2)

    def test_waterfall_and_its_channel_are_impassable(self):
        for x, y in ((4, 3), (5, 6), (6, 9)):
            self.assertEqual(cell(self.b, x, y)[0], mapfab.MB_WALL, (x, y))


class Sides(unittest.TestCase):
    def one(self, op):
        s = {'id': 'side_test', 'label': 'SideTest', 'library': 'goma', 'size': [16, 16], 'seed': 1,
             'sections': [{'name': 'all', 'ops': [{'op': 'fill', 'terrain': 'grass'}, op]}]}
        return build(s)

    def test_north_stairs_rise_southward(self):
        b = self.one({'op': 'terrace', 'side': 'north', 'height': 4, 'edge_y': 6, 'stairs_prefab': 'ladder',
                      'stairs': [5], 'treads': [0]})
        z1, z2 = cell(b, 5, 6)[1], cell(b, 5, 7)[1]
        self.assertEqual((z1[0] & 15, z2[0] & 15), (2, 2))
        self.assertLess(z1[1], z2[1] + 1)
        self.assertEqual(cell(b, 3, 6)[0], mapfab.MB_WALL)

    def test_west_stairs_use_slope_x_falling_west(self):
        b = self.one({'op': 'terrace', 'side': 'west', 'height': 4, 'edge_x': 8, 'y0': 2, 'y1': 12, 'stairs': [5]})
        k, a, c = cell(b, 8, 5)[1][:3]
        self.assertEqual(k & 15, 1)
        self.assertLess(a, c)               # SLOPE_X: lower at its west side, the way down
        self.assertEqual(cell(b, 8, 3)[0], mapfab.MB_WALL)

    def test_east_ladder(self):
        b = self.one({'op': 'terrace', 'side': 'east', 'height': 4, 'edge_x': 8, 'y0': 2, 'y1': 12, 'ladders': [6]})
        self.assertEqual(cell(b, 8, 6)[0], mapfab.MB_CLIMB)
        self.assertEqual(cell(b, 9, 6)[0], mapfab.MB_CLIMB)

    def test_bad_side_refused(self):
        with self.assertRaises(mapfab.FabError):
            self.one({'op': 'terrace', 'side': 'up', 'height': 4, 'edge_y': 3})



class Stash(unittest.TestCase):
    def test_stash_keeps_climb_cells_for_growth(self):
        s = {'id': 'stash_test', 'label': 'StashTest', 'library': 'goma', 'size': [16, 16], 'seed': 1,
             'sections': [{'name': 'all', 'ops': [{'op': 'fill', 'terrain': 'grass'},
                                                  {'op': 'stash', 'at': [14, 0], 'cells': [['climb'], [[253, 4]]]}]}]}
        b = build(s)
        self.assertEqual(cell(b, 14, 0)[0], mapfab.MB_CLIMB)
        self.assertEqual(cell(b, 14, 1), (253, cell(b, 14, 1)[1]))
        self.assertEqual(cell(b, 14, 1)[1][1], 4)


if __name__ == '__main__':
    unittest.main()
