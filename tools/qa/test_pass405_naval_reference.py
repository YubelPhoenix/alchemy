"""Host execution of exact TBS/TLA collision functions; not a sailing implementation."""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


def function(path, name):
    source = (ROOT / path).read_text()
    start = source.index('s32 ' + name + '(')
    opening = source.index('{', start)
    depth = 1
    end = opening + 1
    while depth:
        depth += (source[end] == '{') - (source[end] == '}')
        end += 1
    return source[start:end]


class NavalReference(unittest.TestCase):
    def test_exact_collision_functions(self):
        tla = 'games/tla/src/field/common/map/world_collision.c'
        tbs = 'games/tbs/src/field/field/terrain.c'
        program = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
typedef int32_t s32; typedef uint32_t u32;
typedef int8_t s8; typedef uint8_t u8;
struct WorldPosition {s32 x,y;};
static u8 event_work[0xd3b];
static struct {u8 *eventWork;} slots = {event_work};
#define Ram_HeapSlots (&slots)
static s32 block, terrain;
static s32 Func_0802da88(struct WorldPosition *p) {(void)p;return block;}
static s32 GetWorldMapCollision(struct WorldPosition *p) {(void)p;return terrain;}
static s32 WorldMap_GetCollision(struct WorldPosition *p) {(void)p;return terrain;}
#define WORLD_MAP_COLLISION_WALKABLE_FIRST 5
#define WORLD_MAP_COLLISION_WALKABLE_LAST 12
''' + '\n'.join([function(tla,'Func_0802db64'), function(tla,'Func_0802db88'), function(tbs,'WorldMap_IsWalkable')]) + r'''
int main(void) {
 struct WorldPosition p={0,0}; unsigned n=0;
 for (block=0;block<=255;block++) {
  for (int mode=-1;mode<=4;mode++) {
   event_work[0xd3a]=(u8)mode;
   for (terrain=0;terrain<=15;terrain++) {
    int land=(terrain>=5 && terrain<=12);
    int water=(terrain>=1 && terrain<=4)||terrain==6;
    assert((WorldMap_IsWalkable(0,&p)==0)==land); n++;
    assert((Func_0802db64(0,&p)==0)==(block!=255 && land)); n++;
    assert((Func_0802db88(0,&p)==0)==(block!=255 && mode>=0 && mode<=2 && water)); n++;
   }
  }
 }
 printf("%u exact-source predicate checks passed\n",n);
 return 0;
}
'''
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / 'reference.c'
            exe = Path(d) / 'reference'
            src.write_text(program)
            subprocess.run(['cc','-std=gnu99','-O2',str(src),'-o',str(exe)],check=True,capture_output=True,text=True)
            result = subprocess.run([str(exe)],check=True,capture_output=True,text=True)
            self.assertIn('73728 exact-source predicate checks passed',result.stdout)

    def test_native_script_command_non_equivalence(self):
        tbs = (ROOT/'games/tbs/src/field/actor_script.c').read_text()
        tla = (ROOT/'games/tla/src/field/common/script/object_script.c').read_text()
        self.assertRegex(tbs,r'ActorScript_HideSprites,\s*// 0x20')
        self.assertRegex(tbs,r'ActorScript_InvokeCallback,\s*// 0x22')
        self.assertRegex(tla,r'Func_08028534,\s*// 0x20')
        self.assertRegex(tbs,r'ActorScript_End,\s*// 0x24')

    def test_ship_asset_and_restore_hazards(self):
        import struct
        p = ROOT/'games/tbs/src/graphics/sprite/spr_161.png'
        self.assertEqual(struct.unpack('>II',p.read_bytes()[16:24]),(32,768))
        ids=(ROOT/'games/tbs/include/sprite_ids.h').read_text()
        self.assertIn('SPRITE_SHIP = 0xa1',ids)
        actors=(ROOT/'games/tbs/src/overworld/overworld/actors.c').read_text()
        self.assertIn('gSaveBlock.movementMode = LEADER_MOVEMENT_WALK;',actors)
        self.assertIn('actorLimit = ACTOR_FIRST_PLACED;',actors)
        walking=(ROOT/'games/tbs/src/overworld/overworld/walking.c').read_text()
        self.assertLess(walking.index('Field_CheckExitRegions(x, y, z);'),walking.index('gSaveBlock.movementMode == LEADER_MOVEMENT_WALK'))


if __name__ == '__main__':
    unittest.main()
