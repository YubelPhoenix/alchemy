"""Round159: extracted production C policy and actual authored terrain.
Host tests only; no native traversal or approval claimed.
"""
import subprocess, tempfile
from pathlib import Path
from naval_extended_world import ExtendedTerrain, ROOT
from naval_terrain import land, water

SOURCE = ROOT/'games/tbs/src/field/field/naval_pilot.inc'


def can_board(t, ax, az, x, z):
    if max(abs(ax-x), abs(az-z)) > 8:
        return False
    if not (t.clearance(ax, az, land, 4) and t.clearance(x, z, land, 4)):
        return False
    return all(t.clearance(i*4, j*4, land, 4)
               for i in range(min(ax//4,x//4),max(ax//4,x//4)+1)
               for j in range(min(az//4,z//4),max(az//4,z//4)+1))


def test_exact_c_land_approach():
    s=SOURCE.read_text()
    near=s.split('static s32 NavalPilot_Near(',1)[1].split('\n}\n',1)[0]+'\n}\n'
    helper=s.split('#define NAVAL_PILOT_BOARD_RADIUS 8',1)[1].split('\n#endif',1)[0]
    code=r'''
#include <assert.h>
#include <stdint.h>
typedef int32_t s32;
#define Q16_ONE 65536
struct Actor {struct {s32 fixed;} x,z;};
static int blockedX=-1,blockedZ=-1,checks;
static s32 NavalPilot_Clear(s32 x,s32 z,s32 sailing,s32 radius){
 assert(sailing==0 && radius==4);checks++;
 return !(x>>18==blockedX&&z>>18==blockedZ);
}
static s32 NavalPilot_Near('''+near+'\n#define NAVAL_PILOT_BOARD_RADIUS 8'+helper+r'''
int main(void){
 struct Actor a;int x,z,dx,dz,bx,bz,blocked=0;
 const int docks[3][2]={{6192,3000},{7912,3928},{9000,4600}};
 for(int k=0;k<3;k++){
  x=docks[k][0];z=docks[k][1];
  for(dx=-10;dx<=10;dx++)for(dz=-10;dz<=10;dz++){
   blockedX=blockedZ=-1;checks=0;
   a.x.fixed=(x+dx)*Q16_ONE;a.z.fixed=(z+dz)*Q16_ONE;
   int valid=dx>=-8&&dx<=8&&dz>=-8&&dz<=8;
   assert(NavalPilot_CanBoardFromLand(&a,x,z)==valid);
   if(!valid){assert(checks==0);continue;}
   for(bx=(dx<0?(x+dx)>>2:x>>2);bx<=(dx>0?(x+dx)>>2:x>>2);bx++){
    for(bz=(dz<0?(z+dz)>>2:z>>2);bz<=(dz>0?(z+dz)>>2:z>>2);bz++){
     blockedX=bx;blockedZ=bz;
     assert(!NavalPilot_CanBoardFromLand(&a,x,z));blocked++;
    }
   }
  }
  blockedX=blockedZ=-1;
  a.x.fixed=(x+8)*Q16_ONE+1;a.z.fixed=z*Q16_ONE;
  assert(!NavalPilot_CanBoardFromLand(&a,x,z));
 }
 assert(blocked>3000);
 return 0;
}
'''
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/'board.c';p.write_text(code);exe=p.with_suffix('')
        subprocess.run(['cc','-std=c99','-Wall','-Werror',str(p),'-o',str(exe)],check=True)
        subprocess.run([str(exe)],check=True)


def test_live_authored_dock_clearance():
    t=ExtendedTerrain(block_rows=656)
    for x,z,wx,wz,inland in [(6192,3000,6216,3000,-1),(7912,3928,7888,3928,1)]:
        assert t.clearance(wx,wz,water,8)
        assert can_board(t,x,z,x,z)
        assert can_board(t,x+inland*8,z,x,z)
        assert not can_board(t,x+inland*9,z,x,z)
        assert not can_board(t,wx,wz,x,z)


def test_scope_and_order():
    s=SOURCE.read_text()
    old=subprocess.check_output(['git','show','593db2c7b1:'+str(SOURCE.relative_to(ROOT))],cwd=ROOT,text=True)
    acquire=lambda text:text.split('if (!GameFlag_GetFar(FLAG_ASHFALL_NAVAL_OWNED)) {',1)[1].split('if (!NAVAL_PILOT_OWNED_ENTRANCE',1)[0]
    assert acquire(s)==acquire(old)
    b=s.split('if (gSaveBlock.movementMode != NAVAL_PILOT_MODE)',1)[1].split('/* First control frame',1)[0]
    assert '#if ASHFALL_NAVAL_EASTERN && ASHFALL_NAVAL_CAMPAIGN_DRAFT' in b
    assert b.index('hull == NULL || !(gKeysPressed & KEY_A)')<b.index('NavalPilot_CanBoardFromLand')<b.index('NavalPilot_Clear(NAVAL_PILOT_WATER_X')<b.index('gSaveBlock.movementMode = NAVAL_PILOT_BOARDING')
    assert 'NavalPilot_Near(actor, NAVAL_PILOT_LAND_X, NAVAL_PILOT_LAND_Z, 2)' in b
    for p in ['games/tbs/src/map/world/blocks.tsv','games/tbs/src/field/naval_sailing_mask.inc','games/tbs/include/save_block.h','games/tbs/src/scene/lemurian_ship.c']:
        assert (ROOT/p).read_bytes()==subprocess.check_output(['git','show','593db2c7b1:'+p],cwd=ROOT)
