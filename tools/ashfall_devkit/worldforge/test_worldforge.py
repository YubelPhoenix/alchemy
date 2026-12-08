"""Worldforge regression tests (no ROM needed)."""
import os
import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import canon  # noqa: E402
import place as P  # noqa: E402
from coast import NativeModel, target_classes, tile  # noqa: E402
from check import geography, terrain  # noqa: E402

from reference import stock_reference  # noqa: E402

REFERENCE = stock_reference()   # stock table: env override, this checkout, or main from Git
CLS, INFO = canon.classify(REFERENCE)
APOJII_EAST = INFO['apojii']['bbox_px'][2]


class Canon(unittest.TestCase):
    def test_gaia_falls_exterior_is_never_sea(self):
        # South of the rim (where the rejected Namaris envelope lay) nothing is sea.
        self.assertFalse((CLS[280:, 192:] == canon.SEA).any())
        self.assertGreater((CLS == canon.EXTERIOR).sum(), 0)
        self.assertGreater((CLS == canon.RIM).sum(), 0)

    def test_interior_sea_and_reservations(self):
        self.assertEqual(CLS[5088 // 32, 2784 // 32], canon.SEA)
        x0, z0, x1, z1 = canon.DEFAULT_RESERVED[0]['rect']
        self.assertTrue((CLS[z0 // 32:z1 // 32, x0 // 32:x1 // 32] == canon.RESERVED).all())

    def test_apojii_is_measured(self):
        x0, z0, x1, z1 = INFO['apojii']['bbox_px']
        self.assertTrue(9800 <= x0 < x1 <= 10700 and 4050 <= z0 < z1 <= 4850)


class Placement(unittest.TestCase):
    def test_full_namaris_has_no_legitimate_placement(self):
        nam = P.from_shape('Namaris', 2304, 2560, 1)
        self.assertEqual(P.place(CLS, nam, apojii_east=APOJII_EAST, top=1), [])

    def test_candidates_pass_geography(self):
        nam = P.from_shape('Namaris', 2304, 2560, 1)
        cands = P.place(CLS, nam, apojii_east=APOJII_EAST, scales=(0.7,), top=3)
        self.assertTrue(cands)
        for c in cands:
            self.assertEqual(geography(CLS, c, APOJII_EAST), [])

    def test_geography_rejects_land_and_apojii(self):
        nam = P.from_shape('Namaris', 2304, 2560, 1).transformed(scale=0.5)
        c = dict(x=10240, z=4096, landmass=nam)
        self.assertTrue(geography(CLS, c, APOJII_EAST))

    def test_clearance_outside_grid_is_rejected(self):
        lm=P.Landmass('edge',np.ones((8,8),bool),np.zeros((8,8),bool),np.zeros((8,8),bool))
        c=dict(x=0,z=0,landmass=lm)
        self.assertIn('clearance halo leaves the world grid',geography(CLS,c,APOJII_EAST,64))

    def test_archipelago_reproducible(self):
        pieces = P.split(P.from_shape('Namaris', 2304, 2560, 1), 3, 128)
        a = P.archipelago(CLS, pieces, apojii_east=APOJII_EAST)
        b = P.archipelago(CLS, pieces, apojii_east=APOJII_EAST)
        self.assertEqual([(c['x'], c['z']) for c in a], [(c['x'], c['z']) for c in b])
        for c in a:
            self.assertEqual(geography(CLS, c, APOJII_EAST, 96), [])


class Terrain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = NativeModel(canon.Terrain(REFERENCE))

    def test_collision_matches_actual_two_bank_raster(self):
        from naval_landmass import raster
        t=canon.Terrain(REFERENCE)
        self.assertTrue(np.array_equal(self.m._vanilla_collision(t,*self.m.vanilla),raster(t)))

    def test_vanilla_has_only_native_joins(self):
        lo, up = self.m.vanilla
        self.assertEqual(terrain(self.m, lo[:40, 200:240], up[:40, 200:240])['nonnative_joins'], 0)

    def test_tiling_quality_floor_and_seeded(self):
        lm = P.from_shape('Namaris', 2304, 2560, 1).transformed(scale=0.4)
        tg = np.pad(target_classes(lm), 32)
        lo, up = tile(self.m, tg)
        r = terrain(self.m, lo, up)
        self.assertEqual(r['unknown_stacks'], 0)
        self.assertLessEqual(r['straight_seams'], 2)   # vanilla block: 21 per 3600 cells
        self.assertLess(r['nonnative_share'], 0.2)   # open item: drive toward 0
        lo2, _ = tile(self.m, tg)
        self.assertTrue((lo == lo2).all())


if __name__ == '__main__':
    unittest.main()
