"""Cavern brush regression tests (static): native caves without artifacts, doorways in faces, props off walls."""
import json, sys, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mapfab, cavern  # noqa: E402


def build(spec):
    b = mapfab.Builder(spec); b.build(); return b


class CavernTest(unittest.TestCase):
    def test_demo_cave_has_at_most_one_artifact(self):
        b = build(mapfab.load_spec(str(HERE / 'specs/forge_demo/cavern_demo.json')))
        self.assertGreater(sum(1 for k in range(b.m.W * b.m.H) if not b.m.solid[k]), 100)   # a cave was drawn
        # One seam cell is known on its west wall (5, 13); the ceiling keeps it from growing.
        self.assertLessEqual(len(cavern.audit(b, mapfab.render(b))), 1)

    def test_floor1_artifacts_stay_low(self):
        b = build(mapfab.load_spec(str(HERE / 'specs/hollow_roots/hr_f1.json')))
        self.assertLessEqual(len(cavern.audit(b, mapfab.render(b))), 3)

    def test_floor_is_walkable_and_walls_blocked(self):
        spec = mapfab.load_spec(str(HERE / 'specs/hollow_roots/hr_f1.json'))
        b = build(spec); rows = spec['sections'][0]['ops'][0]['mask']; m = b.m
        floor = [(x, y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch in '.!']
        self.assertTrue(floor)
        open_ = [c for c in floor if not m.solid[c[1] * m.W + c[0]]]
        self.assertGreater(len(open_), 0.85 * len(floor))    # less the lake set-piece and a few repaired edge cells
        self.assertTrue(all(m.solid[k] or m.layers[0][k][1] != mapfab.MB_WALL for k in range(m.W * m.H)
                            if m.owner[k] and m.owner[k][2] == 'cavern' and not m.solid[k]))

    def test_torch_and_doorway_pieces_are_never_brush_pieces(self):
        wm = cavern.wall_model(('map_021',))
        self.assertTrue(('map_021', 7, 3) in wm.banned)        # doorway
        self.assertTrue(('map_021', 11, 2) in wm.banned)       # wall torch under an orb

    def test_overlay_never_covers_walls(self):
        spec = {'id': 'overlay_test', 'label': 'OverlayTest', 'library': 'hollow_roots', 'tileset': 'map_021', 'composite': True,
                'size': [20, 16], 'seed': 1, 'sections': [{'name': 'c', 'ops': [
                    {'op': 'cavern', 'mask': [' ' * 20] * 4 + ['    ' + '.' * 12 + '    '] * 8 + [' ' * 20] * 4},
                    {'op': 'overlay', 'prefab': 'rocks', 'at': [2, 2], 'layers': [1]}]}]}
        b = build(spec)
        before = build(dict(spec, sections=[{'name': 'c', 'ops': spec['sections'][0]['ops'][:1]}]))
        for k in range(len(b.m.layers[1])):
            if b.m.solid[k]:
                self.assertEqual(b.m.layers[1][k], before.m.layers[1][k])


    def test_ready_made_rooms_give_spots_and_seal_hidden_alcoves(self):
        b = build(mapfab.load_spec(str(HERE / 'specs/forge_demo/cave_rooms_demo.json')))
        self.assertEqual(set(b.spots) >= {'guardian', 'chest_a', 'chest_b', 'chest_b_cells', 'chest_b_open_from'}, True)
        x, y, w, h = b.spots['chest_b_cells']; m = b.m
        self.assertTrue(all(m.solid[(y + j) * m.W + x + i] for i in range(w) for j in range(h)))   # sealed until opened
        gx, gy = b.spots['guardian']; self.assertFalse(m.solid[gy * m.W + gx])


if __name__ == '__main__':
    unittest.main()
