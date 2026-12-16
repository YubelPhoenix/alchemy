#!/usr/bin/env python3
"""expand.py on a scratch copy of the sources: python3 tools/ashfall_devkit/map_factory/test_expand.py"""
import json, re, shutil, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent; REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
import expand, mapfab  # noqa: E402

MAP = 'map_editor_kalaysurveyexcavationoriginal'
SAFE = dict(map=MAP, place=[dict(copy=[3, 18, 9, 10], at=[1, 1])])


class Expand(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = Path(tempfile.mkdtemp())
        for rel in ('games/tbs/src/map', 'games/tbs/src/graphics/tileset', 'games/tbs/src/field',
                    'games/tbs/src/system/resource', 'games/tbs/src/scene', 'games/tbs/src/terrain' if (REPO / 'games/tbs/src/terrain').exists() else None):
            if rel:
                shutil.copytree(REPO / rel, cls.t / rel)
        for f in (REPO / 'games/tbs/src/field').parent.glob('**/terrain*.c'):
            dst = cls.t / f.relative_to(REPO); dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, dst)
        cls.dir = cls.t / 'games/tbs/src/map' / MAP

    @classmethod
    def tearDownClass(cls):
        mapfab.ROOT = REPO; mapfab._PROJECT = None; mapfab.Source._cache.clear()
        shutil.rmtree(cls.t)

    def plan(self, spec):
        return expand.plan(spec, self.t)[1]

    def test_safe_apply_changes_only_the_target_and_undo_restores(self):
        before = {f: (self.dir / f).read_text() for f in ('map.txt', 'metatiles.tsv', 'shapes.tsv')}
        r = expand.apply(SAFE, self.t)
        self.assertTrue(r['applied'], r['blocks'])
        old = before['map.txt'].splitlines(); new = (self.dir / 'map.txt').read_text().splitlines()
        self.assertEqual(old[0], new[0])
        changed = set()
        for y, (a, b) in enumerate(zip(old[1:], new[1:])):
            for x, (ta, tb) in enumerate(zip(a.split(), b.split())):
                if ta != tb:
                    changed.add((x, y))
        s = mapfab.Source.get(MAP)
        allowed = {(s.offs[li][0] + x, s.offs[li][1] + y) for li in range(3) for x in range(1, 10) for y in range(1, 11)}
        self.assertTrue(changed and changed <= allowed, sorted(changed - allowed)[:5])
        self.assertTrue((self.dir / 'metatiles.tsv').read_text().startswith(before['metatiles.tsv'].rstrip('\n')))   # only grows
        self.assertEqual(expand.undo(r['journal'])['status'], 'undone')
        self.assertEqual({f: (self.dir / f).read_text() for f in before}, before)

    def test_guarded_actor_table_protects_target(self):
        f = self.t / 'games/tbs/src/scene/survey_excavation_scene.inc'
        text = f.read_text()
        self.assertIn('sSurveyExcavationActors', expand.guarded_table_names(text, 'SurveyCavernExcavation', 'ActorTemplate'))
        self.assertEqual(expand.guarded_table_names(text, 'UnrelatedScene', 'ActorTemplate'), set())
        f.write_text(text.replace('PIXELS(200),0,PIXELS(392)', 'PIXELS(40),0,PIXELS(40)', 1))
        try:
            r = self.plan(SAFE)
            self.assertEqual(r['status'], 'blocked')
            self.assertTrue(any('actor SPRITE_MINE_CART' in b and 'inside the target' in b for b in r['blocks']), r['blocks'])
        finally:
            f.write_text(text)

    def test_guarded_helper_does_not_accept_ambiguous_dispatch(self):
        text = 'const struct ActorTemplate *Get(s32 scene){ if(scene!=(s32)&SceneId_Test) return NULL; if(x) return sOther; return sActors; }'
        self.assertEqual(expand.guarded_table_names(text, 'Test', 'ActorTemplate'), set())

    def test_target_not_void_is_blocked(self):
        r = self.plan(dict(map=MAP, place=[dict(copy=[3, 18, 9, 10], at=[14, 10])]))
        self.assertEqual(r['status'], 'blocked'); self.assertTrue(any('not void' in b for b in r['blocks']))

    def test_entrance_in_target_is_blocked(self):
        f = self.t / 'games/tbs/src/scene/survey_port_tables.inc'; text = f.read_text()
        m = re.search(r'(static const struct SceneEntrance sSurveyCavernExcavationEntrances\[\] = \{\n)', text)
        f.write_text(text[:m.end()] + '{ 9, CONDITION_ALWAYS, 40, 0, 40, FACING_SOUTH, 0, -1, -1, -1, -1, 0 },\n' + text[m.end():])
        try:
            r = self.plan(SAFE)
            self.assertEqual(r['status'], 'blocked'); self.assertTrue(any('entrance' in b for b in r['blocks']), r['blocks'])
        finally:
            f.write_text(text)

    def test_touching_existing_floor_is_blocked(self):
        # On this map a wall ring always separates void from floor, so the void check alone keeps areas apart.
        # Make the ring cell (13,10) void in the scratch copy: new floor at (12..13,10) then sits beside the
        # chamber's floor at (14,10), and the guard must refuse it.
        txt = self.dir / 'map.txt'; original = txt.read_text()
        s = mapfab.Source.get(MAP); dom = s.cell(0, 0, 0)
        lines = original.splitlines(keepends=True)
        w, _, left, top = map(int, re.fullmatch(r'grid:(\d+)x(\d+)\tat:(\d+),(\d+)\tfill:(\S+)', lines[0].rstrip()).groups()[:4])
        row = lines[1 + 10 - top].rstrip('\n').split(' ')
        row[13 - left] = f'{dom[0]:x}:{dom[1]:x}:{dom[2]:x}'; lines[1 + 10 - top] = ' '.join(row) + '\n'
        txt.write_text(''.join(lines)); mapfab._PROJECT = None; mapfab.Source._cache.clear()
        try:
            r = self.plan(dict(map=MAP, place=[dict(copy=[18, 10, 1, 1], at=[13, 10])]))
            self.assertEqual(r['status'], 'blocked', r)
            self.assertTrue(any('touches existing walkable' in b for b in r['blocks']), r['blocks'])
        finally:
            txt.write_text(original); mapfab._PROJECT = None; mapfab.Source._cache.clear()

if __name__ == '__main__':
    unittest.main(verbosity=1)
