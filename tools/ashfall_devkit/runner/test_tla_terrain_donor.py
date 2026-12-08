from stock_terrain_fixture import stock_root
import unittest
import numpy as np
from naval_terrain import Terrain, ROOT
from tla_terrain_donor import donor_plan, palette_mapping, animation_slots, ANIM, DONOR_META

class DonorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t=Terrain(stock_root());cls.slots,cls.ids,cls.meta,cls.free=donor_plan(cls.t,stock_root())

    def test_palette_preserves_transparency_and_opaque_black(self):
        src=np.array([[0,0,0],[0,0,0],[31,31,31]])
        dst=np.array([[0,0,0],[1,1,1],[31,31,31]])
        mapping,_=palette_mapping(src,dst)
        self.assertEqual(list(mapping),[0,1,2])

    def test_allocation_preserves_all_original_metatile_references(self):
        used={k for row in self.t.metatiles for k in row}
        animated={v%256 for v in animation_slots(stock_root()/ANIM)}
        dest={s['slot'] for s in self.slots}
        self.assertEqual(len(dest),len(self.slots))
        self.assertFalse(dest&(used|animated|{0,10,11,12,26,27,28}))
        self.assertEqual(list(self.ids.values()),list(range(len(self.t.metatiles),len(self.t.metatiles)+len(DONOR_META))))
        self.assertLessEqual((len(self.t.metatiles)+len(DONOR_META))*4,0x8000)

    def test_converted_art_indices_and_error_budget(self):
        for s in self.slots:
            a=np.asarray(s['pixels']);self.assertEqual(a.shape,(8,8))
            self.assertTrue(((a>0)&(a<224)).all());self.assertLessEqual(s['max_rgb5_squared_error'],16)
        self.assertEqual({s['source'] for s in self.slots},{int(k) for i in DONOR_META for k in self.meta[i]})

if __name__=='__main__':unittest.main()
