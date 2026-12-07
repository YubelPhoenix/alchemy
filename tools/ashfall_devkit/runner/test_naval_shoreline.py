"""Run on default terrain: verify regenerated shoreline against the exact authored prototype."""
import unittest
import os
from pathlib import Path
import numpy as np
from naval_terrain import Terrain, ROOT
from naval_extended_world import build, payload
from naval_extended_overview import extended_raster
from naval_shoreline import retile, WATER, STRICT
from naval_continents import lookup

class Shoreline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root=Path(os.environ.get("ASHFALL_NAVAL_PRISTINE_ROOT",str(ROOT)))
        cls.original=Terrain(root)
        cls.t,cls.base,cls.before_bytes,cls.report,cls.cells=build(root)
        cls.before=extended_raster(cls.t)
        cls.result=retile(cls.t,cls.original,cls.report,cls.cells)
        cls.after=extended_raster(cls.t)
    def test_exact_land_and_water_topology(self):
        m,n=self.before,self.after
        water=np.isin(m,WATER)
        self.assertTrue(np.array_equal(water,np.isin(n,WATER)))
        self.assertTrue(np.array_equal(m[~water],n[~water]))
        self.assertGreater(int((m!=n).sum()),0)
        self.assertEqual(len(self.result['regions']),2)
    def test_protected_native_geography(self):
        masks=lookup(self.original)
        for x,z,l,old,new in self.result['edits']:
            self.assertEqual(l,0)
            self.assertTrue(self.cells[z//32,x//32])
            if x<8192 and z<8192:
                self.assertEqual(self.original.cell(x,z,1),0xc80)
                self.assertTrue(np.isin(masks[self.original.cell(x,z,0)&0xffff],STRICT).all())
    def test_dock_keeps_visual_and_land_coordinates_distinct(self):
        self.assertIn(self.after[3948//4,7896//4],WATER)
        self.assertIn(self.after[3928//4,7888//4],WATER)
        self.assertIn(self.after[3928//4,7912//4],(5,7,8,9,10,11,12))
        self.assertEqual(self.before[3928//4,7912//4],self.after[3928//4,7912//4])

if __name__=='__main__':unittest.main()
