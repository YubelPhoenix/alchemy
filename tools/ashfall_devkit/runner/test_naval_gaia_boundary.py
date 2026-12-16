import unittest
import numpy as np
from naval_gaia_boundary import interior_basin, check_regions, require_interior_placement, audit, REGIONS
from naval_extended_world import ExtendedTerrain

class GaiaBoundaryTests(unittest.TestCase):
    def test_exterior_water_is_not_an_interior_ocean(self):
        v=np.ones((32,32),dtype=np.uint8)
        v[16,:]=7
        known=np.ones(v.shape,dtype=bool)
        basin=interior_basin(v,known,(32,32))
        self.assertTrue(basin[8,8]);self.assertFalse(basin[24,8])
        m=v.copy();m[8:10,8:10]=7;m[24:26,8:10]=7
        r=check_regions(m,basin,{'inside':(32,32,40,40),'outside':(32,96,40,104)},buffer_px=0)
        self.assertTrue(r[0]['passes_boundary_gate']);self.assertFalse(r[1]['passes_boundary_gate'])
        self.assertEqual(r[1]['outside_interior_ocean_samples'],4)
    def test_unknown_water_blocks_connection(self):
        v=np.ones((32,32),dtype=np.uint8);known=np.ones(v.shape,dtype=bool);known[16,:]=False
        basin=interior_basin(v,known,(32,32));self.assertFalse(basin[24,8])
    def test_invalid_anchor_fails_closed(self):
        with self.assertRaises(ValueError):interior_basin(np.zeros((32,32),dtype=np.uint8),np.ones((32,32),bool),(32,32))
    def test_current_candidate_rejected_before_write(self):
        t=ExtendedTerrain(block_rows=656)
        with self.assertRaisesRegex(ValueError,'Namaris'):
            require_interior_placement(t,{'regions':[{'name':n,'envelope':e} for n,e in REGIONS.items()]})
    def test_current_source_audit(self):
        r,*_=audit();a,b=r['regions'];self.assertTrue(a['passes_boundary_gate']);self.assertEqual(a['outside_interior_ocean_samples'],0)
        self.assertTrue(a['passes_buffer_gate']);self.assertEqual(a['buffer_samples_outside_interior'],0)
        # Namaris was quarantined after the original audit. It must remain absent.
        self.assertFalse(b['passes_boundary_gate']);self.assertEqual(b['land_samples'],0);self.assertEqual(b['outside_interior_ocean_samples'],0)
        self.assertEqual(r['relocation_options'][0]['candidate_count'],0)
        self.assertGreater(r['relocation_options'][-1]['candidate_count'],0)
