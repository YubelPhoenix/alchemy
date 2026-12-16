"""Compile both historical and live eastern fixture configurations on the host."""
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
static int east, beach, data;
static int GameFlag_GetFar(int n) {
 if(n==FLAG_ASHFALL_NAVAL_EAST_DOCK) return east;
 assert(n==FLAG_ASHFALL_NAVAL_BEACH); return beach;
}
static int GameFlag_GetByteFar(int n) {
 if(n==FLAG_ASHFALL_NAVAL_BEACH_DATA0) return data&255;
 if(n==FLAG_ASHFALL_NAVAL_BEACH_DATA1) return (data>>8)&255;
 assert(n==FLAG_ASHFALL_NAVAL_BEACH_DATA2); return (data>>16)&255;
}
#include "ashfall_naval_pilot.h"
static void check_lane(int lx,int lz,int wx,int wz,int heading) {
 assert(NAVAL_PILOT_LAND_X==lx && NAVAL_PILOT_LAND_Z==lz);
 assert(NAVAL_PILOT_WATER_X==wx && NAVAL_PILOT_WATER_Z==wz);
 assert(NAVAL_PILOT_DX==wx-lx && NAVAL_PILOT_DZ==wz-lz);
 assert(NAVAL_PILOT_DOCK_HEADING==heading);
 assert(Ashfall_ExtendedPositionInBounds(lx<<16,lz<<16));
 assert(Ashfall_ExtendedPositionInBounds(wx<<16,wz<<16));
}
int main(void) {
 int dir;
 const int dx[]={24,0,-24,0}, dz[]={0,24,0,-24};
 const int heading[]={FACING_WEST,FACING_NORTH,FACING_EAST,FACING_SOUTH};
 assert(FLAG_ASHFALL_NAVAL_TRIAL==0xb13 && FLAG_ASHFALL_NAVAL_OWNED==0xb14 && FLAG_ASHFALL_NAVAL_EAST_DOCK==0xb15);
 assert(FLAG_ASHFALL_NAVAL_BEACH==0xb40 && FLAG_ASHFALL_NAVAL_BEACH_DATA0==0xb48 && FLAG_ASHFALL_NAVAL_BEACH_DATA1==0xb50 && FLAG_ASHFALL_NAVAL_BEACH_DATA2==0xb58);
#if ASHFALL_NAVAL_CAMPAIGN_DRAFT
 check_lane(6192,3000,6216,3000,FACING_EAST);
#else
 check_lane(6008,2792,6008,2768,FACING_NORTH);
#endif
 east=1;
 check_lane(7912,3928,7888,3928,FACING_WEST);
 /* Test the encoded beach coordinates, not terrain navigability. */
 beach=1;
 for(dir=0;dir<4;dir++) {
  data=100|(200<<9)|(dir<<18);
  check_lane(8048+dx[dir],4096+dz[dir],8048,4096,heading[dir]);
 }
 beach=0;
 check_lane(7912,3928,7888,3928,FACING_WEST);
 return 0;
}
'''
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/'check.c';exe=Path(d)/'check';src.write_text(c)
            for campaign in (0,1):
                with self.subTest(campaign=campaign):
                    subprocess.run(['cc','-std=c99','-I',str(INCLUDE),f'-DASHFALL_NAVAL_CAMPAIGN_DRAFT={campaign}',str(src),'-o',str(exe)],check=True)
                    subprocess.run([str(exe)],check=True)
    def test_eastern_invalid_combinations_rejected(self):
        # The defaults now enable the eastern campaign. Missing defines
        # are not disabled features; explicitly disable each requirement.
        for extra in (['-DASHFALL_NAVAL_PILOT=0'],['-DASHFALL_EXTENDED_WORLD=0'],['-DASHFALL_NAVAL_PILOT=0','-DASHFALL_EXTENDED_WORLD=0'],['-DASHFALL_NAVAL_TOLBI=1'],['-DASHFALL_NAVAL_OPEN_OCEAN=1']):
            with self.subTest(extra=extra):
                r=subprocess.run(['cc','-E','-x','c','-I',str(INCLUDE),'-DASHFALL_NAVAL_EASTERN=1',*extra,'-'],input='#include "ashfall_naval_pilot.h"\n',text=True,capture_output=True)
                self.assertNotEqual(r.returncode,0);self.assertIn('Eastern fixture requires',r.stderr)
    def test_default_configuration_is_valid(self):
        r=subprocess.run(['cc','-E','-x','c','-I',str(INCLUDE),'-'],input='#include "ashfall_naval_pilot.h"\n',text=True,capture_output=True)
        self.assertEqual(r.returncode,0,r.stderr)
if __name__=='__main__':unittest.main()
