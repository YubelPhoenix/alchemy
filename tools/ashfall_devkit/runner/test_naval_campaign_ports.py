from stock_terrain_fixture import stock_root
import unittest
from naval_campaign_ports import audit, land_route
from naval_terrain import Terrain, land
import numpy as np

class CampaignPortsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t=Terrain(stock_root()); cls.rows={p['id']:p for p in audit(cls.t)['ports']}
    def test_candidate_clearance_and_paths(self):
        for key in ('tolbi','lalivero'):
            row=self.rows[key]; self.assertTrue(row['main_ocean'] and row['dock_clearance'])
            self.assertTrue(row['strict_water_center'] and row['dry_land_center'])
            route=row['route']; self.assertIsNotNone(route)
            self.assertEqual(route[-1],list(row['land']))
            for x,z in route: self.assertTrue(self.t.clearance(x,z,land,4))
            for (x,z),(a,b) in zip(route,route[1:]): self.assertEqual(abs(x-a)+abs(z-b),4)
    def test_kalay_negative_control(self):
        self.assertIsNone(self.rows['kalay_control']['route'])
    def test_no_wrap_or_disconnected_route(self):
        self.assertIsNone(land_route(np.array([[1,0,2]]),(0,0),(8,0)))
        with self.assertRaises(AssertionError):
            land_route(np.array([[1,0,1]]),(0,0),(8,0))

if __name__=='__main__': unittest.main()
