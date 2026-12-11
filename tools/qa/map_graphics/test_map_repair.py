#!/usr/bin/env python3
"""map_repair on a scratch copy of the map sources: a canopy knocked off a tree is found from its trunk,
proposed at high confidence, applied with collision untouched, and undone. Pillow only.
    python3 tools/qa/map_graphics/test_map_repair.py"""
import json, shutil, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import viewer, map_repair as mr  # noqa: E402

MAP = 'map_editor_northroadrefuge'   # reuses its art (Alderwatch's pictures appear once each: nothing to learn)


class Repair(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        for rel in ('games/tbs/src/map', 'games/tbs/src/graphics/tileset', 'games/tbs/src/field', 'games/tbs/src/system/resource'):
            shutil.copytree(ROOT / rel, cls.tmp / rel)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def project(self):
        return viewer.Project(self.tmp)

    @staticmethod
    def row(p):
        return next(k for k, r in enumerate(p.rows) if k != 1 and r[0] in p.headers and Path(p.headers[r[0]][0]).parent.name == MAP)

    def proposals(self, protect=frozenset()):
        # Rules are learned once from the clean sources (the defect is one cell among thousands of uses).
        p = self.project(); rows = [i for i in range(len(p.rows)) if i != 1]
        if not hasattr(Repair, 'learned'):
            Repair.learned = mr.learn(p, rows)
        maps, tables = Repair.learned; fresh = mr.learn(p, [self.row(p)])[0]
        return mr.propose(p, rows, {MAP}, set(protect), ({**maps, **fresh}, tables))[0]

    def test_clean_map_has_no_high_confidence_repairs(self):
        self.assertEqual([x for x in self.proposals() if x['confidence'] == 'high'], [])

    def test_knocked_out_canopy_is_found_applied_and_undone(self):
        p = self.project(); i = self.row(p)
        d = p.load(i); txt = self.tmp / mr.map_text_path(p, i); original = txt.read_text()
        before = self.proposals()
        # Find a high-share vertical pair whose upper cell sits over the commonest ground row... simplest:
        # take a cell the learned rules say must sit above its neighbour, and replace it with open ground.
        self.proposals(); maps, tables = Repair.learned; grid = maps[i]['grid']
        common = __import__('collections').Counter(k for (l, _, _), k in grid.items() if l == 0).most_common(1)[0][0]
        target = None
        for (li, x, y), k in sorted(grid.items()):
            if li != 0 or k == common:
                continue
            want, total, frac = mr.share(tables['below'][k]); back, _, bfrac = mr.share(tables['above'].get(want, {}) or __import__('collections').Counter())
            if want and want != k and total >= mr.UNANIMOUS_MIN and frac == 1.0 and back == k and bfrac == 1.0 and grid.get((0, x, y + 1)) == want:
                target = (x, y); break
        self.assertIsNotNone(target, 'no unanimous two-part object to break in the test map')
        n_common = next(n for n in range(len(d['mt'])) if mr.mq.metatile_key(d, 0, n) == common)
        tokens = mr.raw_tokens(original); gi = mr.grid_index(d, 0, *target); tok = tokens[gi]
        lines = original.splitlines(keepends=True)
        import re
        w, _, left, top = map(int, re.fullmatch(r'grid:(\d+)x(\d+)\tat:(\d+),(\d+)\tfill:(\S+)', lines[0].rstrip()).groups()[:4])
        yy, xx = divmod(gi, w); row = lines[1 + yy - top].rstrip('\n').split(' ')
        parts = tok.split(':'); parts[0] = f'{n_common:x}'; row[xx - left] = ':'.join(parts)
        lines[1 + yy - top] = ' '.join(row) + '\n'; txt.write_text(''.join(lines))
        try:
            props = self.proposals()
            hit = [x for x in props if x['cell'] == list(target) and x['layer'] == 0]
            self.assertEqual(len(hit), 1, props); self.assertEqual(hit[0]['confidence'], 'high', hit[0]['why'])
            # protected cells are never proposed
            self.assertFalse([x for x in self.proposals({(MAP, target[0], target[1], 0)}) if x['cell'] == list(target)])
            r = mr.apply(self.tmp, props, [hit[0]['id']], [])
            self.assertEqual(r['status'], 'applied')
            self.assertEqual(txt.read_text(), original, 'repair restores the exact original token, collision included')
            # undo returns to the damaged text it was applied to
            self.assertEqual(mr.undo(self.tmp, r['journal'])['status'], 'undone')
            self.assertNotEqual(txt.read_text(), original)
        finally:
            txt.write_text(original)

    def test_review_items_are_refused(self):
        fake = [dict(id=0, confidence='review', why=['placeholder or unwritten cell'], map_txt='x', token='fff')]
        with self.assertRaises(SystemExit):
            mr.apply(self.tmp, fake, [0], ['probable'])


if __name__ == '__main__':
    unittest.main(verbosity=1)
