"""Regeneration keeps authored work: hand edits outside `locked` stop a rebuild, and locked areas survive a
spec grown east/south (the disk map is read at its own size)."""
import copy
import tempfile
import unittest
from pathlib import Path

import mapfab
from mapfab import Builder, FabError, load_spec, parse_grid, write_output  # noqa: F401

HERE = Path(__file__).resolve().parent


def build(spec, out, **kw):
    b = Builder(spec, mapfab.read_tables(out) if spec.get('locked') and (out / 'metatiles.tsv').is_file() else None, out)
    b.build()
    write_output(spec, b, out, **kw)
    return b


class Regenerate(unittest.TestCase):
    def setUp(self):
        self.spec = load_spec(str(HERE / 'specs/forge_demo/cave_rooms_demo.json'))
        self.spec['id'] = 'test_regenerate_guard'
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name) / 'map'
        self.prov = Path(self.tmp.name) / 'prov'      # isolated provenance: nothing under out/mapfab
        build(self.spec, self.out, prov_root=self.prov)
        self.W, self.H = self.spec['size']

    def tearDown(self):
        self.tmp.cleanup()

    def edit(self, x, y):
        """Hand-edit one ground cell in map.txt (as an author would in the editor)."""
        lines = (self.out / 'map.txt').read_text().split('\n')
        row = lines[1 + y].split(' ')
        a, b_, c = (int(v, 16) for v in row[x].split(':'))
        row[x] = f'{a ^ 1:x}:{b_:x}:{c:x}'
        lines[1 + y] = ' '.join(row)
        (self.out / 'map.txt').write_text('\n'.join(lines))
        return parse_grid((self.out / 'map.txt').read_text(), self.W, self.H)[0][y * self.W + x]

    def test_clean_rebuild_passes(self):
        self.assertEqual(mapfab.authored_cells(self.spec, self.out, self.prov), [])
        build(self.spec, self.out, prov_root=self.prov)

    def test_hand_edit_blocks_rebuild(self):
        self.edit(3, 2)
        self.assertEqual(mapfab.authored_cells(self.spec, self.out, self.prov), [(3, 2)])
        with self.assertRaises(FabError):
            build(self.spec, self.out, prov_root=self.prov)
        build(self.spec, self.out, discard_edits=True, prov_root=self.prov)      # explicit, and the edit is gone
        self.assertEqual(mapfab.authored_cells(self.spec, self.out, self.prov), [])

    def test_locked_edit_survives_growth(self):
        cell = self.edit(3, 2)
        grown = copy.deepcopy(self.spec)
        grown['locked'] = [[3, 2, 1, 1]]
        grown['size'] = [self.W + 4, self.H + 4]
        build(grown, self.out, prov_root=self.prov)
        self.assertEqual(mapfab.built_size(self.out), (self.W + 4, self.H + 4))
        new = parse_grid((self.out / 'map.txt').read_text(), self.W + 4, self.H + 4)
        self.assertEqual(new[0][2 * (self.W + 4) + 3], cell)


if __name__ == '__main__':
    unittest.main()


class PixelsAndIsolation(Regenerate):
    def test_provenance_is_isolated(self):
        self.assertTrue((self.prov / 'fab_test_regenerate_guard.txt').is_file())
        self.assertTrue((self.prov / 'fab_test_regenerate_guard.layer0.png').is_file())
        self.assertFalse(mapfab.provenance(self.spec).is_file())

    def test_locked_pixels_compared_and_art_change_refused(self):
        import numpy as np
        from PIL import Image
        locked = copy.deepcopy(self.spec)
        locked['locked'] = [[0, 0, 8, 6]]
        build(locked, self.out, prov_root=self.prov)          # unchanged art: passes
        # Simulate the saved render differing from today's art (a composite sheet or palette change).
        p = self.prov / 'fab_test_regenerate_guard.layer0.png'
        a = np.asarray(Image.open(p)).copy()
        a[0:16, 0:16] ^= 0x40
        Image.fromarray(a).save(p)
        with self.assertRaises(FabError):
            build(locked, self.out, prov_root=self.prov)
        build(locked, self.out, prov_root=self.prov, accept_pixel_changes=True)

    def test_locked_metatile_change_refused_without_saved_renders(self):
        locked = copy.deepcopy(self.spec)
        locked['locked'] = [[0, 0, 8, 6]]
        build(locked, self.out, prov_root=self.prov)
        for f in self.prov.glob('*.png'):
            f.unlink()                                        # a map built before provenance renders
        b = Builder(locked, mapfab.read_tables(self.out), self.out)
        b.build()
        k = next(i for i, c in enumerate(b.m.layers[0][:8]) if c)  # a locked ground cell's metatile row
        i = b.m.layers[0][k][0] & 0xfff
        row = list(b.tables.mt[i])
        row[0] ^= 0x1                                         # its art changes, the cell value does not
        b.tables.mt[i] = tuple(row)
        with self.assertRaises(FabError):
            write_output(locked, b, self.out, prov_root=self.prov)
