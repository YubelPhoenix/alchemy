"""Every place we added is read by the collision scan, none skipped (25 December 2026: it had passed over eighteen of Nereth's in silence)."""
import sys, re, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT/'tools/qa/collision'), str(ROOT/'tools/qa/map_graphics')]
import worldscan
class All(unittest.TestCase):
    def test_no_place_is_skipped(self):
        skipped = [r['scene'] + ': ' + r['skipped'] for r in (worldscan.one((str(ROOT), n, i, body)) for n, (i, body) in worldscan.tables(str(ROOT)).items()) if 'skipped' in r]
        self.assertEqual(skipped, [])
if __name__ == '__main__': unittest.main()
