"""Opt-in inherited layer blending for composite cave exports. Static only."""
import tempfile
from pathlib import Path
import unittest
import mapfab

HERE = Path(__file__).resolve().parent

class CompositeBlendTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = mapfab.load_spec(str(HERE / 'specs/hollow_roots/hr_f1.json'))
        cls.raw = mapfab.Builder(cls.original); cls.raw.build()
        cls.spec = dict(cls.original, composite_blend='primary')
        cls.blended = mapfab.Builder(cls.spec); cls.blended.build()

    def test_blend_changes_pixels_not_collision_or_tiles(self):
        a, b = self.raw, self.blended
        self.assertEqual(a.m.layers, b.m.layers)
        self.assertEqual(a.tables.mt, b.tables.mt)
        self.assertEqual(a.m.solid, b.m.solid)
        self.assertEqual(a.comp.anim_script(), b.comp.anim_script())
        da, db = mapfab.scene_data(a), mapfab.scene_data(b)
        self.assertFalse(da['blendExpected'])
        self.assertTrue(db['blendExpected'])
        self.assertEqual(db['blendInventory'], b.primary.d['blendInventory'])
        self.assertNotEqual(mapfab.render(a).tobytes(), mapfab.render(b).tobytes())

    def test_export_and_opt_out(self):
        with tempfile.TemporaryDirectory() as t:
            out = Path(t)
            extra = mapfab.write_output(self.spec, self.blended, out)
            self.assertEqual(extra['BLEND'], 'blend.tsv')
            self.assertIn('ANIMATION', extra)
            self.assertEqual((out/'blend.tsv').read_text(), self.blended.primary.d['blendText'])
            self.assertIn('blend.script.lz', (out/'map.s').read_text())
            extra = mapfab.write_output(self.original, self.raw, out)
            self.assertNotIn('BLEND', extra)
            self.assertFalse((out/'blend.tsv').exists())
            self.assertNotIn('blend.script.lz', (out/'map.s').read_text())

    def test_invalid_option_fails_closed(self):
        with self.assertRaises(mapfab.FabError):
            mapfab.Builder(dict(self.original, composite_blend='anything'))
        with self.assertRaises(mapfab.FabError):
            mapfab.Builder(dict(self.original, composite=False, composite_blend='primary'))
        with self.assertRaises(mapfab.FabError):
            mapfab.Builder(dict(self.original, tileset='map_001', composite_blend='primary'))
