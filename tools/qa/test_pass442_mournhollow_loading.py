"""Source map and clue reachability checks; runtime evidence is separate."""
from collections import deque
from pathlib import Path
import sys
import unittest
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/ashfall_devkit/map_factory'))
import mapfab

class MournhollowLoading(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = mapfab.Source.get('map_editor_mournhollow')

    def test_loading_point_and_collision(self):
        s = self.src
        for x, y in [(27, 36), (28, 35)]:                            # two of the empty freight boxes are read
            _, behavior, shape = s.cell(0, x, y)
            self.assertEqual(behavior, 51)
            self.assertEqual(s.d['shapes'][shape], [0, 16, 0, 0])

    def test_existing_paths_and_exits(self):
        s = self.src
        start = (22, 40); seen = {start}; q = deque([start]); beside = set()
        while q:
            x, y = q.popleft()
            for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                c = (x + dx, y + dy)
                if c in seen or not (0 <= c[0] < s.W and 0 <= c[1] < s.H): continue
                b = s.cell(0, *c)[1]
                if b == 0: seen.add(c); q.append(c)
                elif b != 255: beside.add((c, b))
        for c, b in [((10, 22), 2), ((20, 8), 3), ((31, 30), 4), ((34, 9), 5), ((41, 22), 6), ((22, 21), 50), ((27, 36), 51), ((22, 41), 1)]:
            self.assertIn((c, b), beside)

    def test_inspection_does_not_grant_evidence(self):
        c=(ROOT/'games/tbs/src/scene/gaol.c').read_text()
        body=c.split('static void MournhollowLoadingPoint(void) {',1)[1].split('static const struct Trigger',1)[0]
        self.assertIn('GameFlag_Get(FLAG_MOURNHOLLOW_PROVISIONER_READ)',body)
        self.assertNotIn('GameFlag_Set',body)
        self.assertNotIn('PartyInventory_Add',body)
        self.assertIn('EXAMINE_TRIGGER(EXAMINE_SILENT),51,CONDITION_ALWAYS,EVENT(MournhollowLoadingPoint)',c)

if __name__=='__main__': unittest.main()
