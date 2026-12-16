"""Exact-source wall-state checks; native tests are separate."""
import unittest
from test_pass295_continuity import section,run_c,SC
class AltmillerPersistence(unittest.TestCase):
 def test_wall_restore(self):
  code=section('altmiller_cave.c','    // A completed route remains open','    if (state[0] == PUZZLE_LIGHTS_SHOWN) {')
  run_c('''#include <assert.h>
typedef signed char s8;
enum{FLAG_WEYARD_ALTMILLER_WALL_OPEN,FLAG_ALTMILLER_CAVE_MYSTIC_DRAUGHT,FLAG_BABI_SAVED,PUZZLE_SOLVED=99,ACTOR_RED_LIGHT=15,ACTOR_FIRST_LIGHT=11};
static int f[3],gfx,collision;static unsigned char gSceneLocalState[3];
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void MapGrid_CopyCellsLayered(int a,int b,int c,int d,int e,int z){assert(a==41&&b==55&&c==3&&d==2&&e==30&&z==55);gfx++;}
static void MapGrid_CopyCellAttributes(int a,int b,int c,int d,int e,int z){assert(a==42&&b==8&&c==1&&d==1&&e==31&&z==8);collision++;}
static void restore(void){s8 *state;\n'''+code+'''}
int main(void){for(int bits=0;bits<8;bits++)for(int prior=0;prior<4;prior++){
 f[0]=bits&1;f[1]=(bits>>1)&1;f[2]=(bits>>2)&1;gfx=collision=0;gSceneLocalState[0]=0;gSceneLocalState[1]=prior==3?99:prior;gSceneLocalState[2]=1;
 restore();assert(f[0]==!!bits);assert(gfx==collision&&gfx==!!(bits||prior==3));
 if(bits)assert(gSceneLocalState[0]==3&&gSceneLocalState[1]==99&&gSceneLocalState[2]==4);
 else assert(gSceneLocalState[1]==(prior==3?99:prior));
 }return 0;}''')
 def test_flag_after_wall_animation(self):
  s=(SC/'altmiller_cave.c').read_text();self.assertEqual(s.count('GameFlag_Set(FLAG_WEYARD_ALTMILLER_WALL_OPEN);'),2)
  self.assertIn('AltmillerCave_ReleaseWallBurst();\n      GameFlag_Set(FLAG_WEYARD_ALTMILLER_WALL_OPEN);',s)
if __name__=='__main__':unittest.main()
