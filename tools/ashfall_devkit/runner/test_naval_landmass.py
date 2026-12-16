from stock_terrain_fixture import stock_root
import unittest
import numpy as np
from naval_terrain import Terrain
from naval_landmass import survey


class LandmassSurveyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t=Terrain(stock_root())
        cls.data,cls.sea,_,cls.candidates,cls.report=survey(cls.t)

    def test_exact_raster(self):
        self.assertEqual(self.data.shape,(2048,2048))
        rng=np.random.default_rng(409)
        for x,z in rng.integers(0,8192,(4096,2)):
            self.assertEqual(self.data[z//4,x//4],self.t.collision(int(x),int(z)))

    def test_basin_distinct(self):
        self.assertGreater(self.report['pilot_component'],0)
        self.assertNotEqual(self.report['pilot_component'],self.report['main_ocean_component'])
        self.assertGreater(self.report['main_ocean_samples'],self.report['pilot_component_samples'])

    def test_sites_and_departures(self):
        self.assertEqual(len(self.candidates),6)
        for a in self.candidates:
            x,z=a['x']//4,a['z']//4
            self.assertTrue(self.sea[z-40:z+41,x-40:x+41].all())
        for a in self.report['candidate_departures']:
            x,z=a['water'];lx,lz=a['land']
            self.assertTrue(self.t.dock(x,z,(lx-x)//24,(lz-z)//24))

if __name__=='__main__':unittest.main()
