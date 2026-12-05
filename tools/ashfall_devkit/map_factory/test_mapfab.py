#!/usr/bin/env python3
"""Map Factory tests: python3 tools/ashfall_devkit/map_factory/test_mapfab.py (Pillow only; ags-graphics optional)."""
import copy, json, shutil, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mapfab  # noqa: E402

SPECS = Path(__file__).resolve().parent / 'specs'


def spec(name):
    return json.loads((SPECS / f'{name}.json').read_text())


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def build(self, s, out, only=None):
        existing = mapfab.read_tables(out) if only else None
        b = mapfab.Builder(s, existing); b.build(); mapfab.write_output(s, b, out, only); return b


class Determinism(Base):
    def test_same_spec_same_bytes(self):
        a, b = self.tmp / 'a', self.tmp / 'b'
        self.build(spec('demo_yard'), a); self.build(spec('demo_yard'), b)
        for f in ('map.txt', 'metatiles.tsv', 'shapes.tsv', 'map.s'):
            self.assertEqual((a / f).read_bytes(), (b / f).read_bytes(), f)

    def test_selective_regeneration_touches_only_its_section(self):
        out = self.tmp / 'm'; s = spec('demo_yard'); b0 = self.build(s, out)
        before = mapfab.parse_grid((out / 'map.txt').read_text(), b0.m.W, b0.m.H)
        s2 = copy.deepcopy(s); east = next(x for x in s2['sections'] if x['name'] == 'east_wood'); east['seed'] = 'reroll'
        self.build(s2, out, only='east_wood')
        after = mapfab.parse_grid((out / 'map.txt').read_text(), b0.m.W, b0.m.H)
        changed = {(x, y) for li, x, y, _, _ in mapfab.diff_layers(before, after, b0.m.W, b0.m.H)}
        self.assertTrue(changed, 'reroll changed nothing')
        r = east['rect']
        self.assertTrue(all(mapfab.Builder.clip(r, x, y) for x, y in changed), 'cells outside the section changed')

    def test_sections_are_independent(self):
        """Rerolling one section in a FULL rebuild leaves every other section's cells as they were."""
        s = spec('demo_yard'); b1 = mapfab.Builder(s); b1.build()
        s2 = copy.deepcopy(s); next(x for x in s2['sections'] if x['name'] == 'west_wood')['seed'] = 9
        b2 = mapfab.Builder(s2); b2.build()
        r = next(x for x in s['sections'] if x['name'] == 'west_wood')['rect']
        for li in range(3):
            for k in range(b1.m.W * b1.m.H):
                x, y = k % b1.m.W, k // b1.m.W
                if not mapfab.Builder.clip(r, x, y):
                    a, b = b1.m.layers[li][k], b2.m.layers[li][k]
                    self.assertEqual(b1.tables.mt[a[0] & 4095], b2.tables.mt[b[0] & 4095], (li, x, y))


class Native(Base):
    def test_rebasing_moves_collision_with_the_picture(self):
        """Vale's houses stand at height 20: the door trigger sits 10 rows below the drawn door in Vale,
        and on the generated map (ground 0) it must sit directly in front of the drawn door."""
        lib = mapfab.Library('vale'); self.assertEqual(lib.base_of(lib.prefabs['house_thatch_gable']), 20)
        b = mapfab.Builder(spec('demo_yard')); b.build()
        doors = [k for k, c in enumerate(b.m.layers[0]) if c[1] == 1]
        self.assertEqual([(k % b.m.W, k // b.m.W) for k in doors], [(10, 8)])

    def test_door_remap_strips_foreign_triggers(self):
        b = mapfab.Builder(spec('demo_cottage')); b.build()
        trig = {c[1] for c in b.m.layers[0] if 1 <= c[1] <= 239}
        self.assertEqual(trig, {1}, 'source-scene triggers must not leak into the generated scene')

    def test_overlapping_sections_rejected(self):
        s = spec('demo_yard'); s['sections'][2]['rect'] = [5, 0, 7, 18]
        with self.assertRaises(mapfab.FabError):
            mapfab.Builder(s)

    def test_library_rejects_mixed_tilesets(self):
        p = self.tmp / 'mixed.tsv'
        p.write_text('terrain\tgrass\tmap_002\t5\t5\t1\t1\n' 'prefab\troom\tmap_005\t2\t1\t12\t15\troom\t\t\n')
        with self.assertRaises(mapfab.FabError):
            mapfab.Library(str(p))


class Autotile(Base):
    def test_patch_picks_each_border_piece_from_its_neighbours(self):
        lib = self.tmp / 'auto.tsv'
        lib.write_text((SPECS.parent / 'prefabs' / 'vale_interior.tsv').read_text() +
                       'autotile\tsample\tmap_005\t5\t5\t3\t3\t\t\t\t3x3 sample for the test\n')
        s = dict(id='auto_test', label='AutoTest', library=str(lib), size=[8, 6], seed=1, sections=[dict(name='s', ops=[
            dict(op='fill', terrain='void'), dict(op='patch', autotile='sample', rects=[[1, 1, 5, 3], [3, 4, 1, 1]])])])
        b = mapfab.Builder(s); b.build(); L = mapfab.Library(str(lib))
        def picture(x, y): return b.tables.mt[b.m.layers[0][y * 8 + x][0] & 4095]
        def piece(r, c):
            src, cells = L.autotile_piece('sample', r, c); return tuple(src.d['mt'][dict(cells)[0][0] & 4095])
        expect = {(1, 1): (0, 0), (3, 1): (0, 1), (5, 1): (0, 2), (1, 2): (1, 0), (3, 2): (1, 1), (5, 2): (1, 2),
                  (1, 3): (2, 0), (2, 3): (2, 1), (3, 3): (1, 1), (5, 3): (2, 2), (3, 4): (2, 0)}   # one cell wide: left edge
        for (x, y), (r, c) in expect.items():
            self.assertEqual(picture(x, y), piece(r, c), (x, y, r, c))


class Checks(Base):
    def test_clean_build_passes(self):
        out = self.tmp / 'm'; self.build(spec('demo_yard'), out)
        r, _ = mapfab.check(spec('demo_yard'), out)
        self.assertEqual(r['status'], 'passed', r['summary']); self.assertEqual(r['reachability']['status'], 'passed')

    def test_intentional_defect_detected_and_repaired(self):
        out = self.tmp / 'm'; s = spec('demo_yard'); b = self.build(s, out)
        layers = mapfab.parse_grid((out / 'map.txt').read_text(), b.m.W, b.m.H)
        # Knock a hole in the house: a roof cell on the ground layer becomes plain grass.
        roof = next(k for k, o in enumerate(b.m.owner) if o and o[2] == 'house_thatch_gable' and k // b.m.W == 3)
        grass = next(c for k, c in enumerate(layers[0]) if b.m.owner[k] and b.m.owner[k][2] == 'grass')
        layers[0][roof] = grass
        b.m.layers = layers; (out / 'map.txt').write_text(mapfab.grid_text(b.m, b.fill[0]))
        r, _ = mapfab.check(s, out)
        self.assertEqual(r['status'], 'failed'); self.assertEqual(len(r['prefab_damage']), 1)
        rep = mapfab.repair(s, out, apply=True)
        self.assertTrue(rep['applied']); self.assertTrue(Path(rep['undo']).is_file())
        r, _ = mapfab.check(s, out); self.assertEqual(r['status'], 'passed', r['summary'])
        shutil.rmtree(mapfab.ROOT / 'out/mapfab_journal' / s['id'], ignore_errors=True)

    def test_manual_edit_outside_prefabs_is_reported_not_repaired(self):
        out = self.tmp / 'm'; s = spec('demo_yard'); b = self.build(s, out)
        layers = mapfab.parse_grid((out / 'map.txt').read_text(), b.m.W, b.m.H)
        k = next(k for k, o in enumerate(b.m.owner) if o and o[2] == 'grass')
        p, _, z = layers[0][k]; layers[0][k] = (p, mapfab.MB_WALL, z)
        b.m.layers = layers; (out / 'map.txt').write_text(mapfab.grid_text(b.m, b.fill[0]))
        r, _ = mapfab.check(s, out)
        self.assertEqual(len(r['manual_edits']), 1); self.assertEqual(r['prefab_damage'], [])
        self.assertEqual(mapfab.repair(s, out, apply=False)['proposals'], [])

    def test_blocked_door_fails_reachability(self):
        s = spec('demo_yard'); s['entrances'] = [{'id': 1, 'x': 1, 'y': 1}]
        out = self.tmp / 'm'; b = self.build(s, out)
        layers = mapfab.parse_grid((out / 'map.txt').read_text(), b.m.W, b.m.H)
        for x in range(b.m.W):                 # a wall across the map below the start row
            p, _, z = layers[0][3 * b.m.W + x]; layers[0][3 * b.m.W + x] = (p, mapfab.MB_WALL, z)
        r = mapfab.reachability(b, layers)
        self.assertEqual(r['status'], 'failed'); self.assertIn(1, r['unreachable_triggers'])

    @unittest.skipUnless(mapfab.ags_graphics(), 'tools/out/ags-graphics not built')
    def test_encodes_with_build_encoder(self):
        out = self.tmp / 'm'; self.build(spec('demo_cottage'), out)
        r = mapfab.budget(out, {'ANIMATION': 'tileset_anims.tsv', 'BLEND': 'blend.tsv'})
        self.assertEqual(r['status'], 'passed', r); self.assertLess(r['total'], 8192)


if __name__ == '__main__':
    unittest.main(verbosity=1)
