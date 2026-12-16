"""Compile the actual transition routine with minimal actor API stubs.
Not emulator evidence. Test all cardinal directions and allocation rollback.
"""
import subprocess
import tempfile
import unittest
from pathlib import Path
from naval_terrain import ROOT

class DirectionalDockTests(unittest.TestCase):
    def test_exact_c_transition(self):
        src=(ROOT/'games/tbs/src/field/field/naval_pilot.inc').read_text()
        # Extract the exact function body, not the following sailing controller.
        routine=src.split('static s32 NavalPilot_Transit(',1)[1].split('\n}\n',1)[0]+'\n}\n'
        stub=r'''
#include <assert.h>
#include <stdint.h>
typedef int32_t s32; typedef uint16_t u16;
#define Q16_ONE 65536
#define NAVAL_PILOT_LAND_X 4000
#define NAVAL_PILOT_LAND_Z 3000
#define NAVAL_PILOT_MODE 3
#define ACTOR_FOLLOWS_TERRAIN 1
#define ACTOR_FALLS 2
#define SPRITE_SHIP 161
#define ANIM_LEADER_SPRING 6
#define ANIM_LEADER_LEAP 7
struct Actor { struct {s32 fixed;} x,z; s32 y; u16 facing; s32 motionFlags; };
struct {int movementMode;} gSaveBlock;
static int fail, released, pose;
static struct Actor hull;
static struct Actor *NavalPilot_ParkedHull(void){return &hull;}
static void Actor_Release(struct Actor *a){assert(a==&hull);released++;}
static int NavalPilot_ReplaceSprite(struct Actor *a,int id){assert(id==161);return !fail;}
static void Actor_SelectAnimation(struct Actor *a,int anim){pose=anim;}
static void Actor_SetPositionAndResetMotion(struct Actor *a,s32 x,s32 y,s32 z){a->x.fixed=x;a->z.fixed=z;a->y=y;}
'''
        main=r'''
int main(void){
 struct Actor a={0}; int i;
 a.x.fixed=NAVAL_PILOT_LAND_X*Q16_ONE; a.z.fixed=NAVAL_PILOT_LAND_Z*Q16_ONE;
 gSaveBlock.movementMode=4;
 for(i=1;i<=24;i++){
  assert(NavalPilot_Transit(&a,1)==1);
  assert(a.x.fixed==(NAVAL_PILOT_LAND_X+NAVAL_PILOT_DX/24*i)*Q16_ONE);
  assert(a.z.fixed==(NAVAL_PILOT_LAND_Z+NAVAL_PILOT_DZ/24*i)*Q16_ONE);
  assert(a.facing==NAVAL_PILOT_DOCK_HEADING);
  assert(a.y==(i<12?i:24-i)*Q16_ONE/2);
  assert(gSaveBlock.movementMode==(i==24?3:4));
  assert(pose==(i==24?1:(i<=4 || i>=20?6:7)));
 }
 assert(released==1);gSaveBlock.movementMode=5;
 for(i=23;i>=0;i--){
  NavalPilot_Transit(&a,0);
  assert(a.x.fixed==(NAVAL_PILOT_LAND_X+NAVAL_PILOT_DX/24*i)*Q16_ONE);
  assert(a.z.fixed==(NAVAL_PILOT_LAND_Z+NAVAL_PILOT_DZ/24*i)*Q16_ONE);
  assert(a.facing==(u16)(NAVAL_PILOT_DOCK_HEADING+0x8000));
  assert(gSaveBlock.movementMode==(i?5:0));
  assert(pose==(i==0?1:(i<=4 || i>=20?6:7)));
 }
 fail=1;gSaveBlock.movementMode=4;
 for(i=0;i<24;i++)NavalPilot_Transit(&a,1);
 assert(a.x.fixed==NAVAL_PILOT_LAND_X*Q16_ONE && a.z.fixed==NAVAL_PILOT_LAND_Z*Q16_ONE);
 assert(a.y==0 && gSaveBlock.movementMode==0 && released==1 && pose==1);
 return 0;
}
'''
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'dock.c'; exe=Path(d)/'dock'
            p.write_text(stub+'static s32 NavalPilot_Transit('+routine+main)
            for dx,dz,heading in ((24,0,0),(-24,0,0x8000),(0,24,0x4000),(0,-24,0xc000)):
                with self.subTest(dx=dx,dz=dz):
                    subprocess.run(['cc','-std=c99',f'-DNAVAL_PILOT_DX={dx}',f'-DNAVAL_PILOT_DZ={dz}',f'-DNAVAL_PILOT_DOCK_HEADING={heading}',str(p),'-o',str(exe)],check=True)
                    subprocess.run([str(exe)],check=True)

if __name__=='__main__':unittest.main()
