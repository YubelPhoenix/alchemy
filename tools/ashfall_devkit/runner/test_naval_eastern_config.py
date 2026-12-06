"""Compile the actual guarded eastern fixture configuration on the host."""
import subprocess
import tempfile
import unittest
from pathlib import Path
from naval_terrain import ROOT

INCLUDE=ROOT/'games/tbs/include'

class EasternConfig(unittest.TestCase):
    def test_exact_c_endpoints_and_persistence_flags(self):
        c=r'''
#include <assert.h>
#include "flags.h"
#define ASHFALL_NAVAL_PILOT 1
#define ASHFALL_NAVAL_EASTERN 1
#define ASHFALL_EXTENDED_WORLD 1
#define FACING_EAST 0
#define FACING_SOUTH 0x4000
#define FACING_WEST 0x8000
#define FACING_NORTH 0xc000
static int east;
static int GameFlag_GetFar(int n) { assert(n==FLAG_ASHFALL_NAVAL_EAST_DOCK); return east; }
#include "ashfall_naval_pilot.h"
int main(void) {
 assert(FLAG_ASHFALL_NAVAL_TRIAL==0xb13 && FLAG_ASHFALL_NAVAL_OWNED==0xb14 && FLAG_ASHFALL_NAVAL_EAST_DOCK==0xb15);
 assert(NAVAL_PILOT_LAND_X==6008 && NAVAL_PILOT_LAND_Z==2792);
 assert(NAVAL_PILOT_WATER_X==6008 && NAVAL_PILOT_WATER_Z==2768);
 assert(NAVAL_PILOT_DX==0 && NAVAL_PILOT_DZ==-24 && NAVAL_PILOT_DOCK_HEADING==FACING_NORTH);
 east=1;
 assert(NAVAL_PILOT_LAND_X==7912 && NAVAL_PILOT_LAND_Z==3928);
 assert(NAVAL_PILOT_WATER_X==7888 && NAVAL_PILOT_WATER_Z==3928);
 assert(NAVAL_PILOT_DX==-24 && NAVAL_PILOT_DZ==0 && NAVAL_PILOT_DOCK_HEADING==FACING_WEST);
 assert(NAVAL_PILOT_MIN_X>=8 && NAVAL_PILOT_MIN_Z>=8 && NAVAL_PILOT_MAX_X<8192-8 && NAVAL_PILOT_MAX_Z<8192-8);
 return 0;
}
'''
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/'check.c';exe=Path(d)/'check';src.write_text(c)
            subprocess.run(['cc','-std=c99','-I',str(INCLUDE),str(src),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)
    def test_eastern_invalid_combinations_rejected(self):
        for extra in ([],['-DASHFALL_NAVAL_PILOT=1'],['-DASHFALL_EXTENDED_WORLD=1'],['-DASHFALL_EXTENDED_WORLD=1','-DASHFALL_NAVAL_PILOT=1','-DASHFALL_NAVAL_TOLBI=1'],['-DASHFALL_EXTENDED_WORLD=1','-DASHFALL_NAVAL_PILOT=1','-DASHFALL_NAVAL_OPEN_OCEAN=1']):
            with self.subTest(extra=extra):
                r=subprocess.run(['cc','-E','-x','c','-I',str(INCLUDE),'-DASHFALL_NAVAL_EASTERN=1',*extra,'-'],input='#include "ashfall_naval_pilot.h"\n',text=True,capture_output=True)
                self.assertNotEqual(r.returncode,0);self.assertIn('Eastern fixture requires',r.stderr)
if __name__=='__main__':unittest.main()
