from stock_terrain_fixture import stock_root
import unittest
import numpy as np
from naval_eastern_campaign import audit
from naval_landmass import raster

class EasternCampaign(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t,cls.report=audit(stock_root());cls.m=raster(cls.t)
    def test_two_valid_docks(self):
        for r in self.report['regions']:
            self.assertTrue(self.t.dock(*r['water'],*r['direction']))
            self.assertTrue(r['same_ocean_component_as_lalivero'])
            self.assertGreater(r['dock_candidates'],0)
    def test_all_ten_sites_have_clear_walks(self):
        self.assertEqual(sum(len(r['sites']) for r in self.report['regions']),10)
        for r in self.report['regions']:
            for site,path in zip(r['sites'],r['walk_paths']):
                self.assertEqual(path[0],r['egress']);self.assertEqual(path[-1],site['position'])
                self.assertGreaterEqual(site['clearance_px'],24)
                self.assertEqual(site['walk_length_px'],4*(len(path)-1))
                for x,z in path:self.assertTrue(np.isin(self.m[z//4-1:z//4+2,x//4-1:x//4+2],range(5,13)).all())
                for a,b in zip(path,path[1:]):self.assertEqual(sum(abs(x-y) for x,y in zip(a,b)),4)
    def test_site_spacing_and_capital_clearance(self):
        for r in self.report['regions']:
            for i,a in enumerate(r['sites']):
                for b in r['sites'][:i]:self.assertGreaterEqual(np.linalg.norm(np.array(a['position'])-b['position']),112)
                if a['role']=='Capital':self.assertGreaterEqual(a['clearance_px'],48)
