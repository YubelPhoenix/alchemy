from stock_terrain_fixture import stock_root
import json,unittest,hashlib
from pathlib import Path
import numpy as np
from naval_eastern_regions import survey, payload
from naval_continents import Terrain, apply_edits

class EasternRegions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest=json.loads((Path(__file__).parent/'data/pass418_eastern_regions.json').read_text())
        cls.report,cls.t,cls.b,cls.a,cls.k,cls.m=survey(stock_root())
    def test_exact_reproducibility_and_reversal(self):
        self.assertEqual(json.loads(json.dumps(self.report)),self.manifest)
        self.assertEqual(hashlib.sha256(payload(self.t)).hexdigest(),self.report['candidate_sha256'])
        t=Terrain(stock_root());apply_edits(t,self.manifest['edits']);apply_edits(t,self.manifest['edits'],True)
        self.assertEqual(hashlib.sha256(payload(t)).hexdigest(),self.report['base_sha256'])
    def test_every_edited_cell_and_halo_safe(self):
        for x,z,*_ in self.manifest['edits']:
            sl=np.s_[(z-64)//4:(z+96)//4,(x-64)//4:(x+96)//4]
            self.assertTrue(np.isin(self.b[sl],[1,2,3,4]).all())
            self.assertTrue((np.isin(self.a[sl],[1,2,3,4])&self.k[sl]).all())
    def test_distinct_connected_authored_land(self):
        for r in self.report['regions']:
            self.assertGreater(r['authored_largest_component']/r['authored_walkable_samples'],.999)
            self.assertGreater(r['authored_land_samples'],30000)
        a,b=[r['envelope'] for r in self.report['regions']];self.assertLessEqual(a[3]+128,b[1])
