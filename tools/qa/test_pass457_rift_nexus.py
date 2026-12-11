"""Exact-source host tests for the Nexus. Static/host evidence, not native acceptance."""
import unittest
from test_pass295_continuity import section, run_c, ROOT

class RiftNexus(unittest.TestCase):
    def test_reveal_locality_and_idempotence(self):
        code=section('umbral_rift.c','static void UmbralRift_NexusReveal(void) {','static void UmbralRift_NexusWest(void)')
        run_c('''#include <assert.h>
typedef int s32;
enum{ACTOR_PARTY_LEADER,FLAG_RIFT_NEXUS_WEST=1,FLAG_RIFT_NEXUS_EAST=2,SE_WARP=3};
struct Coord{struct{int pixel;}part;};struct Actor{struct Coord x,z;};
static struct Actor leader;static int missing,flags[3],sounds,signals[3];
static const int sNexusWestSignal[]={1}, sNexusEastSignal[]={2};
static void UmbralRift_ApplyFracturedBridge(const int *s){signals[*s]++;}
static struct Actor *Actor_GetById(int i){assert(i==ACTOR_PARTY_LEADER);return missing?0:&leader;}
static int GameFlag_Get(int f){return flags[f];}static void GameFlag_Set(int f){flags[f]=1;}
static void Sound_PlaySong(int song){assert(song==SE_WARP);sounds++;}
'''+code+'''
int main(void){for(int x=0;x<640;x+=4)for(int z=0;z<672;z+=4){flags[1]=flags[2]=sounds=signals[1]=signals[2]=0;leader.x.part.pixel=x;leader.z.part.pixel=z;int w=x>=120&&x<=184&&z>=344&&z<=408;int e=x>=456&&x<=520&&z>=344&&z<=408;UmbralRift_NexusReveal();assert(flags[1]==w&&flags[2]==e&&sounds==(w||e));UmbralRift_NexusReveal();assert(sounds==(w||e)&&signals[1]==w&&signals[2]==e);}missing=1;flags[1]=flags[2]=sounds=0;UmbralRift_NexusReveal();assert(!sounds&&!flags[1]&&!flags[2]);return 0;}
''')
    def test_gate_requires_both_or_legacy_crossing(self):
        code=section('umbral_rift.c','static void UmbralRift_NexusGate(void) {','static struct SceneEntrance sUmbralNexusEntrances')
        run_c('''#include <assert.h>
enum{FLAG_DARK_RIFT_BEACON_CROSSED,FLAG_RIFT_NEXUS_WEST,FLAG_RIFT_NEXUS_EAST,UMBRAL_NEXUS_TO_BEACON,SE_WARP,MsgRiftNexusGate};static int flags[3],opened,shown,sounds,start,end;
static int GameFlag_Get(int f){return flags[f];}static void Event_Start(void){start++;}static void Event_End(void){end++;}
static void Sound_PlaySong(int s){assert(s==SE_WARP);sounds++;}static void Import_EventSetExitRequest(int e){assert(e==UMBRAL_NEXUS_TO_BEACON);opened++;}static void FieldMessage_Show(int m,int a){assert(m==MsgRiftNexusGate&&a==1);shown++;}
'''+code+'''
int main(void){for(int m=0;m<8;m++){for(int i=0;i<3;i++)flags[i]=(m>>i)&1;opened=shown=sounds=start=end=0;UmbralRift_NexusGate();int open=flags[0]||(flags[1]&&flags[2]);assert(opened==open&&sounds==open&&shown==!open&&start==1&&end==1);}return 0;}
''')
    def test_scene_append_and_reciprocal_routes(self):
        s=(ROOT/'games/tbs/src/scene/umbral_rift.c').read_text();f=(ROOT/'games/tbs/src/field/scenes.s').read_text()
        for route in ['UMBRAL_CAUSEWAY_TO_THRONE, UmbralNexus, ENTRANCE_DEFAULT','UMBRAL_NEXUS_TO_CAUSEWAY, UmbralCauseway, UMBRAL_CAUSEWAY_FROM_THRONE','UMBRAL_NEXUS_TO_BEACON, UmbralBeacon, ENTRANCE_DEFAULT','UMBRAL_BEACON_TO_CAUSEWAY, UmbralNexus, UMBRAL_NEXUS_FROM_BEACON']:
            self.assertIn('SCENE_EXIT('+route+')',s)
        self.assertIn('scene UmbralNexus, 0x3d5, 0x47, 1, 0xfb',f)
        self.assertIn('TRIGGER_EXIT, UMBRAL_NEXUS_TO_CAUSEWAY, CONDITION_ALWAYS',s)
if __name__=='__main__':unittest.main()
