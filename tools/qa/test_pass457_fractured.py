"""Compile the actual new gate/discovery handlers against test doubles."""
import unittest
from test_pass295_continuity import section, run_c, ROOT

class Fractured(unittest.TestCase):
    def test_gate_and_legacy_saves(self):
        code=section('umbral_rift.c','static void UmbralRift_FracturedGate(void) {','static struct SceneEntrance sUmbralFracturedEntrances')
        run_c('''#include <assert.h>
enum{FLAG_DARK_RIFT_PAIR_MAZE,FLAG_DARK_RIFT_SHORTCUT_OPEN,FLAG_RIFT_FRACTURED_VALE,FLAG_RIFT_FRACTURED_KALAY,SE_WARP,UMBRAL_FRACTURED_TO_MAZE,MsgRiftFracturedGate};
static int flags[4],start,end,exit_req,sounds,shown,retreated,speed,glimpses;
static void UmbralRift_WraithGlimpse(void){glimpses++;}
#define PIXELS(x) ((x)*65536)
#define ACTOR_PARTY_LEADER 0
static void Actor_SetSpeed(int a,int v,int accel){assert(a==0&&v==PIXELS(1)&&accel==PIXELS(1)/2);speed++;}
static void Actor_WalkToAndWait(int a,int x,int z){assert(a==0&&x==376&&z==120&&shown==1&&end==0);retreated++;}
static int GameFlag_Get(int f){return flags[f];}static void Event_Start(void){start++;}static void Event_End(void){end++;}
static void Sound_PlaySong(int x){assert(x==SE_WARP);sounds++;}static void Import_EventSetExitRequest(int x){assert(x==UMBRAL_FRACTURED_TO_MAZE);exit_req++;}static void FieldMessage_Show(int x,int a){assert(x==MsgRiftFracturedGate&&a==1);shown++;}
'''+code+'''int main(void){for(int m=0;m<16;m++){for(int i=0;i<4;i++)flags[i]=(m>>i)&1;start=end=exit_req=sounds=shown=retreated=speed=glimpses=0;UmbralRift_FracturedGate();int open=flags[0]||flags[1]||(flags[2]&&flags[3]);assert(start==1&&end==1&&exit_req==open&&sounds==open&&shown==!open&&retreated==!open&&speed==!open&&glimpses==open);}return 0;}''')
    def test_two_independent_discoveries_and_repeats(self):
        code=section('umbral_rift.c','static void UmbralRift_FracturedRemember(s32 flag, s32 message) {','static void UmbralRift_FracturedGate(void)')
        run_c('''#include <assert.h>
typedef int s32; enum{FLAG_RIFT_FRACTURED_VALE,FLAG_RIFT_FRACTURED_KALAY,SE_WARP,MsgRiftFracturedRepeat,MsgRiftFracturedVale,MsgRiftFracturedKalay};
static int flags[2],sounds,msg,start,end;static int GameFlag_Get(int f){return flags[f];}static void GameFlag_Set(int f){flags[f]=1;}
static void Event_Start(void){start++;}static void Event_End(void){end++;}static void Sound_PlaySong(int s){assert(s==SE_WARP);sounds++;}static void FieldMessage_Show(int m,int a){assert(a==1);msg=m;}
'''+code+'''int main(void){for(int order=0;order<2;order++){flags[0]=flags[1]=sounds=start=end=0;void(*first)(void)=order?UmbralRift_FracturedKalay:UmbralRift_FracturedVale;void(*second)(void)=order?UmbralRift_FracturedVale:UmbralRift_FracturedKalay;first();assert(flags[order]&&!flags[!order]&&sounds==1&&msg==(order?MsgRiftFracturedKalay:MsgRiftFracturedVale));first();assert(sounds==1&&msg==MsgRiftFracturedRepeat);second();assert(flags[0]&&flags[1]&&sounds==2&&start==3&&end==3);}return 0;}''')
    def test_routes_and_registration(self):
        s=(ROOT/'games/tbs/src/scene/umbral_rift.c').read_text();f=(ROOT/'games/tbs/src/field/scenes.s').read_text()
        for route in ['UMBRAL_MAZE_TO_FOUNTAIN, UmbralFractured, UMBRAL_FRACTURED_FROM_MAZE','UMBRAL_CROSSBONE_TO_MAZE, UmbralFractured, ENTRANCE_DEFAULT','UMBRAL_FRACTURED_TO_CROSSBONE, UmbralCrossbone, UMBRAL_CROSSBONE_FROM_MAZE','UMBRAL_FRACTURED_TO_MAZE, UmbralMaze, ENTRANCE_DEFAULT','EDITOR_MAZE_TO_HARMEL_WEST, EditorExportTrial, ENTRANCE_DEFAULT','EDITOR_MAZE_TO_HARMEL_EAST, EditorExportTrial, EDITOR_HARMEL_FROM_EAST']:
            self.assertIn('SCENE_EXIT('+route+')',s)
        self.assertIn('scene UmbralFractured, 0x3d5, 0x47, 1, 0xfc',f)
        self.assertIn('TRIGGER_EXIT, UMBRAL_FRACTURED_TO_CROSSBONE, CONDITION_ALWAYS',s)
if __name__=='__main__':unittest.main()
