from stock_terrain_fixture import stock_root
import subprocess,tempfile,unittest
from pathlib import Path
from naval_extended_world import ROOT,build,payload,address
from naval_extended_stability import add_pads,PADS

class ExtendedStability(unittest.TestCase):
    def test_exact_native_q16_bounds(self):
        source='''#include <assert.h>\n#include <limits.h>\n#include "ashfall_extended_world.h"\nint main(void){int e=ASHFALL_WORLD_PIXELS<<16; assert(Ashfall_ExtendedPositionInBounds(0,0)); assert(Ashfall_ExtendedPositionInBounds(e-1,e-1)); assert(Ashfall_ExtendedPositionInBounds(8192<<16,8192<<16)); assert(!Ashfall_ExtendedPositionInBounds(-1,0)); assert(!Ashfall_ExtendedPositionInBounds(0,-1)); assert(!Ashfall_ExtendedPositionInBounds(e,0)); assert(!Ashfall_ExtendedPositionInBounds(0,e)); assert(!Ashfall_ExtendedPositionInBounds(e,e)); assert(!Ashfall_ExtendedPositionInBounds(INT_MIN,INT_MAX)); return 0;}'''
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'check.c';p.write_text(source);exe=Path(d)/'check'
            subprocess.run(['cc','-I',str(ROOT/'games/tbs/include'),str(p),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)
    def test_disposable_pads_reversible(self):
        t,base,candidate,report,cells=build(stock_root());edits=add_pads(t,cells)
        self.assertEqual(set(name for name,*_ in edits),set(PADS))
        for name,(x0,z0,x1,z1) in PADS.items():
            for z in range(z0,z1,4):
                for x in range(x0,x1,4):self.assertIn(t.collision(x,z),range(5,13))
        for name,x,z,layer,old,new in reversed(edits):
            self.assertEqual(t.cell(x,z,layer),new);a,b=address(x,z,layer);t.blocks[a][b]=format(old,'x')
        self.assertEqual(payload(t.blocks),candidate)
