"""Exact C beach lane policy with synthetic shoreline and persistent encoding.
Native tests are separate, and map-wide candidate counts are not native acceptance."""
import subprocess,tempfile,unittest
from pathlib import Path
from naval_terrain import ROOT

class BeachLandingTests(unittest.TestCase):
 def test_exact_c_lane_policy_and_encoding(self):
  src=(ROOT/'games/tbs/src/field/field/naval_pilot.inc').read_text()
  lane=src.split('static s32 NavalPilot_BeachLane(',1)[1].split('static s32 NavalPilot_FindBeach(',1)[0]
  code=r'''
#include <assert.h>
#include <stdint.h>
#include "flags.h"
#define Q16_ONE 65536
#define ASHFALL_NAVAL_EASTERN 1
#define ASHFALL_NAVAL_PILOT 1
#define ASHFALL_EXTENDED_WORLD 1
static unsigned char flags[512];
static int GameFlag_GetFar(int n){return (flags[n>>3]>>(n&7))&1;}
static int GameFlag_GetByteFar(int n){return flags[n>>3];}
#include "ashfall_naval_pilot.h"
typedef int32_t s32;
struct WorldPosition {s32 x,y,height;};
static int wx,wz,dx,dz,bad,mask=1;
static int WorldMap_GetCollision(struct WorldPosition *p){
 int x=(p->x>>16)-wx,z=(p->y>>16)-wz,along=x*dx+z*dz,side=-x*dz+z*dx;
 if(bad==1 && along==16 && side==4)return 13;
 if(bad==2 && along==20 && side==0)return 2;
 if(bad==3 && along==24 && side==0)return 7;
 return along<=8?3:along<=36?5:7;
}
static int NavalPilot_Clear(s32 x,s32 z,s32 sailing,s32 radius){
 struct WorldPosition p; int a,b,v;
 if(sailing&&!mask)return 0;
 for(a=-radius;a<=radius;a+=4)for(b=-radius;b<=radius;b+=4){p.x=x+a*Q16_ONE;p.y=z+b*Q16_ONE;v=WorldMap_GetCollision(&p);if(sailing?(v<1||v>4):(v<5||v>12))return 0;}
 return 1;
}
static s32 NavalPilot_BeachLane('''+lane+r'''
int main(void){
 int dir,d,code,x,z;
 wx=9000;wz=4600;
 for(dir=0;dir<4;dir++){
  dx=NAVAL_BEACH_DX(dir)/24;dz=NAVAL_BEACH_DZ(dir)/24;
  bad=0;mask=1;assert(NavalPilot_BeachLane(wx,wz,dir));
  for(d=0;d<4;d++)if(d!=dir)assert(!NavalPilot_BeachLane(wx,wz,d));
  for(bad=1;bad<=3;bad++)assert(!NavalPilot_BeachLane(wx,wz,dir));
  bad=0;mask=0;assert(!NavalPilot_BeachLane(wx,wz,dir));mask=1;
  assert(!NavalPilot_BeachLane(1000,1000,dir));assert(!NavalPilot_BeachLane(7888,3928,dir));
  code=((wx-NAVAL_BEACH_X0)>>2)|(((wz-NAVAL_BEACH_Z0)>>2)<<9)|(dir<<18);
  flags[FLAG_ASHFALL_NAVAL_BEACH>>3]=1;
  flags[FLAG_ASHFALL_NAVAL_BEACH_DATA0>>3]=code;
  flags[FLAG_ASHFALL_NAVAL_BEACH_DATA1>>3]=code>>8;
  flags[FLAG_ASHFALL_NAVAL_BEACH_DATA2>>3]=code>>16;
  x=NAVAL_PILOT_LAND_X;z=NAVAL_PILOT_LAND_Z;
  assert(NAVAL_PILOT_WATER_X==wx&&NAVAL_PILOT_WATER_Z==wz&&x==wx+dx*24&&z==wz+dz*24);
 }
 flags[FLAG_ASHFALL_NAVAL_BEACH>>3]=0;assert(NAVAL_PILOT_LAND_X==6192&&NAVAL_PILOT_WATER_X==6216);
 flags[FLAG_ASHFALL_NAVAL_EAST_DOCK>>3]|=1<<(FLAG_ASHFALL_NAVAL_EAST_DOCK&7);assert(NAVAL_PILOT_LAND_X==7912&&NAVAL_PILOT_WATER_X==7888);
 return 0;
}
'''
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'lane.c';p.write_text(code);exe=p.with_suffix('');subprocess.run(['cc','-std=c99','-Wall','-Werror','-I',str(ROOT/'games/tbs/include'),str(p),'-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)
if __name__=='__main__':unittest.main()
