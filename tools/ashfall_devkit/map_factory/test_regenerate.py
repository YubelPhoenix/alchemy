"""Regeneration keeps authored work: hand edits outside `locked` stop a rebuild, and locked areas survive a
spec grown east/south (the disk map is read at its own size)."""
import copy
import tempfile
import unittest
from pathlib import Path

import mapfab
from mapfab import Builder, FabError, load_spec, parse_grid, write_output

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
        self.out = Path(self.tmp.name)
        build(self.spec, self.out)
        self.W, self.H = self.spec['size']

    def tearDown(self):
        self.tmp.cleanup()
        mapfab.provenance(self.spec).unlink(missing_ok=True)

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
        self.assertEqual(mapfab.authored_cells(self.spec, self.out), [])
        build(self.spec, self.out)

    def test_hand_edit_blocks_rebuild(self):
        self.edit(3, 2)
        self.assertEqual(mapfab.authored_cells(self.spec, self.out), [(3, 2)])
        with self.assertRaises(FabError):
            build(self.spec, self.out)
        build(self.spec, self.out, discard_edits=True)      # explicit, and the edit is gone
        self.assertEqual(mapfab.authored_cells(self.spec, self.out), [])

    def test_locked_edit_survives_growth(self):
        cell = self.edit(3, 2)
        grown = copy.deepcopy(self.spec)
        grown['locked'] = [[3, 2, 1, 1]]
        grown['size'] = [self.W + 4, self.H + 4]
        build(grown, self.out)
        self.assertEqual(mapfab.built_size(self.out), (self.W + 4, self.H + 4))
        new = parse_grid((self.out / 'map.txt').read_text(), self.W + 4, self.H + 4)
        self.assertEqual(new[0][2 * (self.W + 4) + 3], cell)


if __name__ == '__main__':
    unittest.main()
