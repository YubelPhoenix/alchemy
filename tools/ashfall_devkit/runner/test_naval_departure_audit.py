from stock_terrain_fixture import stock_root
import unittest
from naval_departure_audit import audit
from naval_terrain import Terrain, water

class DepartureAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t=Terrain(stock_root())
        cls.r=audit(cls.t)

    def test_existing_candidates_not_kalay_connected(self):
        self.assertEqual(len(self.r['previous_departures']),4)
        self.assertTrue(all(not c['shares_kalay'] for c in self.r['previous_departures']))
        self.assertEqual(self.r['candidate_count'],0)

    def test_d1_native_test_corridor(self):
        self.assertTrue(self.t.dock(5816,2568,-1,0))
        self.assertTrue(all(self.t.clearance(x,2568,water,8) for x in range(5816,6417)))
        self.assertNotEqual(5816//512,6416//512)

if __name__=='__main__':unittest.main()
