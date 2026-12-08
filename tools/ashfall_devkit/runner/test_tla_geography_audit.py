from stock_terrain_fixture import stock_root
import unittest
from tla_geography_audit import audit

class GeographyAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report,cls.parts=audit(stock_root())

    def test_registration(self):
        best=self.report['best_registration']
        self.assertEqual(best['scale'],1)
        self.assertEqual(best['offset_cells'],[128,128])
        self.assertGreater(best['score'],.9)
        self.assertEqual(self.report['scalar_checks'],4096)

    def test_existing_prototype_conflicts(self):
        for r in self.report['prototypes']:
            self.assertGreater(r['overlaps_tla_land'],0)
            self.assertEqual(r['new_land_samples'],r['overlaps_tla_land']+r['overlaps_tla_strict_water']+r['other_or_unknown'])

    def test_water_envelopes(self):
        _,tb,_,tl,_,_=self.parts
        for row in self.report['joint_water_options']:
            half=row['square_side']//2+row['buffer_each_side']
            for x,z in row['separated_centers']:
                self.assertGreaterEqual(x-half,0)
                self.assertGreaterEqual(z-half,0)
                self.assertLessEqual(x+half,8192)
                self.assertLessEqual(z+half,8192)
                self.assertTrue(tb[(z-half)//4:(z+half)//4,(x-half)//4:(x+half)//4].all())
                self.assertTrue(tl[(z-half)//4:(z+half)//4,(x-half)//4:(x+half)//4].all())
