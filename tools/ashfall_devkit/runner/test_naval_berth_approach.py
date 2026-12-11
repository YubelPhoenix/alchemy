"""Host proofs for the exact berth capture helper and actual registered terrain.
These are not native voyage or arbitrary-shore landing acceptance.
"""
import re, subprocess, tempfile, unittest
from pathlib import Path
from naval_extended_world import ExtendedTerrain, ROOT
from naval_terrain import water, land

SOURCE=ROOT/'games/tbs/src/field/field/naval_pilot.inc'
MASK=ROOT/'games/tbs/src/field/naval_sailing_mask.inc'

class BerthApproachTests(unittest.TestCase):
    def test_exact_c_conservative_capture(self):
        s=SOURCE.read_text()
        near=s.split('static s32 NavalPilot_Near(',1)[1].split('\n}\n',1)[0]+'\n}\n'
        helper=s.split('#define NAVAL_PILOT_APPROACH_RADIUS 12',1)[1].split('\n/* A beach lane',1)[0].split('\n#endif',1)[0]
        code=r'''
#include <assert.h>
#include <stdint.h>
typedef int32_t s32;
#define Q16_ONE 65536
struct Actor {struct {s32 fixed;} x,z;};
static int blockedX=-1,blockedZ=-1,checks;
static s32 NavalPilot_Clear(s32 x,s32 z,s32 sailing,s32 radius){
 assert(sailing==1&&radius==8);checks++;
 return !(x>>18==blockedX&&z>>18==blockedZ);
}
static s32 NavalPilot_Near('''+near+'\n#define NAVAL_PILOT_APPROACH_RADIUS 12'+helper+r'''
int main(void){
 struct Actor a;int x,z,dx,dz,bx,bz,cases=0;
 const int docks[2][2]={{6216,3000},{7888,3928}};
 for(int k=0;k<2;k++){
  x=docks[k][0];z=docks[k][1];
  for(dx=-16;dx<=16;dx++)for(dz=-16;dz<=16;dz++){
   blockedX=blockedZ=-1;checks=0;
   a.x.fixed=(x+dx)*Q16_ONE;a.z.fixed=(z+dz)*Q16_ONE;
   int valid=dx>=-12&&dx<=12&&dz>=-12&&dz<=12;
   assert(NavalPilot_CanApproachBerth(&a,x,z)==valid);
   if(!valid){assert(checks==0);continue;}
   for(bx=(dx<0?(x+dx)>>2:x>>2);bx<=(dx>0?(x+dx)>>2:x>>2);bx++){
    for(bz=(dz<0?(z+dz)>>2:z>>2);bz<=(dz>0?(z+dz)>>2:z>>2);bz++){
     blockedX=bx;blockedZ=bz;
     assert(!NavalPilot_CanApproachBerth(&a,x,z));cases++;
    }
   }
  }
  blockedX=blockedZ=-1;
  a.x.fixed=(x+12)*Q16_ONE+1;a.z.fixed=z*Q16_ONE;
  assert(!NavalPilot_CanApproachBerth(&a,x,z));
 }
 assert(cases>6000);
 return 0;
}
'''
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'approach.c';p.write_text(code);exe=p.with_suffix('')
            subprocess.run(['cc','-std=c99','-Wall','-Werror',str(p),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)
    def test_actual_registered_geometry(self):
        t=ExtendedTerrain(block_rows=656)
        text=MASK.read_text()
        def arr(name): return list(map(int,re.findall(r'\d+',text.split(name+'[] = {',1)[1].split('};',1)[0])))
        rows,runs=arr('sNavalRowOffsets'),arr('sNavalRuns')
        def safe(x,z):
            col,row=x//4,z//4
            return any(runs[i*2]<=col<runs[i*2+1] for i in range(rows[row],rows[row+1])) and t.clearance(x,z,water,8)
        for (x,z),(lx,lz),dx in [((6216,3000),(6192,3000),10),((7888,3928),(7912,3928),-10)]:
            self.assertTrue(t.clearance(lx,lz,land,4))
            self.assertTrue(safe(x,z));self.assertTrue(safe(x+dx,z))
            for col in range(min(x,x+dx)//4,max(x,x+dx)//4+1):
                self.assertTrue(safe(col*4,z),(col*4,z))
        self.assertIn('landingDock >= 0 &&',SOURCE.read_text())

if __name__=='__main__':unittest.main()
