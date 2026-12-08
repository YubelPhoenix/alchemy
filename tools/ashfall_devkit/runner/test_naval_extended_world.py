from stock_terrain_fixture import stock_root
import json,unittest,subprocess,tempfile
from pathlib import Path
import numpy as np
from scipy.ndimage import maximum_filter
from naval_extended_world import ROOT,block_id,build,address
from naval_terrain import Terrain

class ExtendedWorld(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.t,cls.base,cls.result,cls.report,cls.cells=build(stock_root())
    def test_unique_sector_ids_and_original_layout(self):
        ids=[block_id(x,z,l) for l in (0,1) for z in range(24) for x in range(24)]
        self.assertEqual(len(set(ids)),1152);self.assertEqual(max(ids),1279)
        for l in (0,1):
            for z in range(16):
                for x in range(16):self.assertEqual(block_id(x,z,l),z*16+x+l*320)
            self.assertEqual(block_id(24,16,l),1280+l);self.assertEqual(block_id(-1,0,l),1280+l)
    def test_all_authored_cells_buffered_and_only_original_edits(self):
        safe=maximum_filter((~self.cells).astype('uint8'),size=5,mode='constant',cval=1)==0
        old=Terrain(stock_root());allowed={(x,z,l) for x,z,l,*_ in self.report['edits']}
        for x,z,l,a,b in self.report['edits']:
            self.assertTrue(safe[z//32,x//32]);self.assertEqual(self.t.cell(x,z,l),b)
            if x<8192 and z<8192:self.assertEqual(old.cell(x,z,l),a)
        for l in (0,1):
            for z in range(0,8192,32):
                for x in range(0,8192,32):
                    if (x,z,l) not in allowed:self.assertEqual(self.t.cell(x,z,l),old.cell(x,z,l))
    def test_playable_extents_and_seam(self):
        for region in self.report['regions']:
            self.assertGreater(min(region['walkable_extent']),1800)
            self.assertGreater(region['largest_component']/region['walkable_samples'],.999)
            x,z=region['walking_fixture'];self.assertIn(self.t.collision(x,z),range(5,13));self.assertGreater(x,8192)
        self.assertTrue(all(5<=self.t.collision(x,z)<=12 for x in range(8128,8288,4) for z in range(3804,3837,4)))
    def test_exact_native_selector_matches_host(self):
        source='''#include <stdio.h>\n#include "ashfall_extended_world.h"\nint main(void){unsigned short original[256]; int x,z,l,i;for(i=0;i<256;i++)original[i]=i;for(l=0;l<2;l++)for(z=-1;z<=24;z++)for(x=-1;x<=24;x++)printf("%d\\n",Ashfall_ExtendedBlockId(x,z,l,original));original[10]=266;printf("%d\\n",Ashfall_ExtendedBlockId(10,0,1,original));return 0;}'''
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'check.c';p.write_text(source);exe=Path(d)/'check';subprocess.run(['cc','-I',str(ROOT/'games/tbs/include'),str(p),'-o',str(exe)],check=True);actual=list(map(int,subprocess.check_output([str(exe)]).split()))
        expected=[block_id(x,z,l) for l in (0,1) for z in range(-1,25) for x in range(-1,25)]+[586];self.assertEqual(actual,expected)
