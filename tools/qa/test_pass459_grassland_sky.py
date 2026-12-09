"""Sky art regression: native dimensions, hidden daytime celestial pixels."""
import sys, unittest
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/battleforge'))
import grassland_sky as sky

class GrasslandSky(unittest.TestCase):
    def test_art_reproducible(self):
        a=sky.author(); b=Image.open(sky.TARGET)
        self.assertEqual(a.size,(256,120));self.assertEqual(a.tobytes(),b.tobytes());self.assertEqual(a.getpalette(),b.getpalette());self.assertEqual(len(a.getpalette()),384)
    def test_daytime_hidden_celestial_geometry(self):
        src=Image.open(sky.SOURCE); im=sky.author(); a=np.array(src);b=np.array(im);p=im.getpalette();q=src.getpalette()
        for i,(base,_,_) in sky.CELESTIAL.items():
            mask=b==i
            # Slot 92 is deliberately reserved for a cloud-edge star; the
            # current sparse sky does not place one on original colour 94.
            self.assertEqual(bool(mask.any()),i!=92)
            self.assertTrue(np.all(a[mask]==base),i)
            self.assertEqual(p[i*3:i*3+3],q[base*3:base*3+3])
            self.assertTrue(np.all(np.nonzero(mask)[0]<16))
        self.assertGreater(np.count_nonzero(b==60)+np.count_nonzero(b==127),12)
    def test_day_palette_reclamation_is_small(self):
        a=np.array(Image.open(sky.SOURCE).convert('RGB')).astype(int);b=np.array(sky.author().convert('RGB')).astype(int)
        self.assertLess(np.count_nonzero(np.any(a!=b,axis=2)),500)
        self.assertLess(np.mean(abs(a-b)),1)
    def test_sky_endpoints(self):
        s,n=sky.endpoints();self.assertEqual(len(s),128);self.assertEqual(len(n),128)
        for i,(base,_,_) in sky.CELESTIAL.items():
            self.assertEqual(s[i],s[base]);self.assertNotEqual(n[i],n[base]);self.assertLess(n[i],32768)
        self.assertGreater((n[60]>>10)&31,(n[96]>>10)&31)
if __name__=='__main__':unittest.main()
