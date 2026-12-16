from stock_terrain_fixture import stock_root
import hashlib,json,unittest
from pathlib import Path
import numpy as np
from naval_continents import ROOT,TABLE,apply_edits,generate,validate
from naval_landmass import raster
from naval_terrain import Terrain

class Continents(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest=json.loads((Path(__file__).parent/'data/pass415_continents.json').read_text())
    def test_exact_roundtrip(self):
        t=Terrain(stock_root());d=self.manifest
        def sha():return hashlib.sha256(('\n'.join('\t'.join(row) for row in t.blocks)+'\n').encode()).hexdigest()
        self.assertEqual(hashlib.sha256((stock_root()/TABLE).read_bytes()).hexdigest(),d['base_sha256'])
        apply_edits(t,d['edits']);self.assertEqual(sha(),d['candidate_sha256'])
        apply_edits(t,d['edits'],True);self.assertEqual(sha(),d['base_sha256'])
    def test_no_story_alternates_and_collision(self):
        t=Terrain(stock_root());base=raster(t);d=self.manifest
        self.assertTrue(all(0<=x<8192 and 0<=z<8192 and l in (0,1) and 0<=new<=0xffff for x,z,l,old,new in d['edits']))
        apply_edits(t,d['edits']);report=validate(t,base,d['edits'],[dict(name=r['name'],envelope=r['envelope']) for r in d['regions']]);self.assertTrue(report['unchanged_outside_envelopes'])
        for r in report['regions']:
            self.assertEqual(r['components_at_least_one_cell'],1)
            self.assertGreater(r['largest_walkable_component']/r['walkable_samples'],.999)
    def test_reproducible_design(self):
        edits,_=generate(Terrain(stock_root()));self.assertEqual(edits,self.manifest['edits'])
if __name__=='__main__':unittest.main()
