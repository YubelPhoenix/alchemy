import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from detached import audit


def fixture(blocked=()):
    grid=[[0,0,0] for _ in range(128*128)]
    for x,y in blocked:grid[y*128+x][1]=255
    return dict(width=3,height=3,status='detached',grid=grid,header=[0,0,6,6],layers=[[0,0]],blocked=list(blocked),objectives={'entry':[0,0],'door':[2,2]})


class DetachedTests(unittest.TestCase):
    def test_connected(self):
        r=audit(fixture(),'entry');self.assertEqual(r['status'],'design-pass');self.assertEqual(r['cardinal_reachable'],9);self.assertEqual(r['safe_diagonal_pairs'],8)
    def test_sealed_door(self):
        r=audit(fixture([(1,2),(2,1)]),'entry');self.assertEqual(r['status'],'failed');self.assertEqual(r['unreachable_objectives'],['door']);self.assertIn((2,2),r['unreachable_cells'])
    def test_mask_mismatch(self):
        d=fixture();d['grid'][1][1]=255;self.assertEqual(audit(d,'entry')['mask_disagreements'],[[1,0]])
    def test_corner_review(self):
        r=audit(fixture([(1,0)]),'entry');self.assertEqual(r['status'],'design-pass');self.assertIn([[0,0],[1,1]],r['tight_diagonal_candidates'])
    def test_native_disallowed(self):
        d=fixture();d['status']='native';self.assertRaises(ValueError,audit,d,'entry')

if __name__=='__main__':unittest.main()
