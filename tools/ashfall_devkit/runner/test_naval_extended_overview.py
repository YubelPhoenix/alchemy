from stock_terrain_fixture import stock_root
import subprocess,tempfile,unittest
from pathlib import Path
import numpy as np
from naval_extended_world import ROOT,EXTENT,build
from naval_extended_overview import transform,chart,extended_raster,LEFT,TOP,WIDTH,HEIGHT

class ExtendedOverview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t,_,_,cls.report,cls.cells=build(stock_root())
    def test_exact_c_coordinates_all_world_pixels_and_edges(self):
        source='''#include <stdio.h>\n#include <limits.h>\n#include "ashfall_extended_world.h"\nint main(void){int i;for(i=0;i<ASHFALL_WORLD_PIXELS;i++)printf("%d %d\\n",Ashfall_OverviewX((i<<16)+65535),Ashfall_OverviewY((i<<16)+65535));printf("%d %d\\n",Ashfall_OverviewX(INT_MIN),Ashfall_OverviewY(INT_MIN));printf("%d %d\\n",Ashfall_OverviewX(INT_MAX),Ashfall_OverviewY(INT_MAX));return 0;}'''
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'check.c';p.write_text(source);exe=Path(d)/'check'
            subprocess.run(['cc','-I',str(ROOT/'games/tbs/include'),str(p),'-o',str(exe)],check=True)
            actual=[tuple(map(int,l.split())) for l in subprocess.check_output([str(exe)]).splitlines()]
        expected=[transform(i,i) for i in range(EXTENT)]+[transform(-32768,-32768),transform(32767,32767)]
        self.assertEqual(actual,expected)
        self.assertEqual(transform(0,0),(LEFT,TOP));self.assertEqual(transform(EXTENT-1,EXTENT-1),(LEFT+WIDTH-1,TOP+HEIGHT-1))
    def test_raster_matches_scalar_in_all_quarters(self):
        raster=extended_raster(self.t);self.assertEqual(raster.shape,(3072,3072))
        for z in range(0,3072,48):
            for x in range(0,3072,48):self.assertEqual(raster[z,x],self.t.collision(x*4,z*4),(x,z))
    def test_picture_format_fixtures_and_unverified_terrain(self):
        im,reduced=chart(self.t,self.report,self.cells)
        self.assertEqual(im.size,(240,160));self.assertEqual(im.mode,'P');self.assertEqual(len(im.getpalette()),224*3)
        self.assertTrue(all(c%8==0 for c in im.getpalette()));self.assertTrue(np.all(np.asarray(im)[TOP:TOP+HEIGHT,LEFT:LEFT+WIDTH]==reduced))
        for r in self.report['regions']:
            x,z=transform(*r['walking_fixture']);self.assertIn(im.getpixel((x,z)),(6,7,8,9),r['name'])
        self.assertGreater(int((reduced==12).sum()),1000) # excluded / unconfirmed visible, not all ocean
