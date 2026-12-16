from stock_terrain_fixture import stock_root
import unittest
import numpy as np
from naval_terrain import Terrain
from naval_landmass import raster
from naval_region_capacity import candidates, SIZES, BUFFER

class NavalRegionCapacityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=raster(Terrain(stock_root()))
        cls.results=candidates(cls.data)

    def test_sizes_and_capacity(self):
        self.assertEqual([r['footprint'] for r in self.results],list(SIZES))
        counts=[r['grid_centers'] for r in self.results]
        self.assertTrue(all(a>=b for a,b in zip(counts,counts[1:])))
        self.assertGreater(counts[SIZES.index(768)],0)

    def test_full_buffer_and_quarters(self):
        for row in self.results:
            for s in row['options']:
                x,z=s['x']//4,s['z']//4
                r=(s['footprint']//2+BUFFER)//4
                sub=self.data[z-r:z+r+1,x-r:x+r+1]
                self.assertEqual(sub.shape,(2*r+1,2*r+1))
                self.assertTrue(((sub>=1)&(sub<=4)).all())
                half=s['footprint']//2
                q=[j*16+k for j in range((s['z']-half)//512,(s['z']+half-1)//512+1)
                   for k in range((s['x']-half)//512,(s['x']+half-1)//512+1)]
                self.assertEqual(s['quarters'],q)
