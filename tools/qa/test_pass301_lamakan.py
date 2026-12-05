"""Exact-source engine-double checks for new-victory Lamakan survey (not runtime)."""
import unittest,re
from test_pass295_continuity import section,run_c,SC

class LamakanSurvey(unittest.TestCase):
 def test_fresh_arm_and_local_cast(self):
  arm=section('lamakan_desert.c','      // A new objective is armed','      GameFlag_Set(FLAG_LAMAKAN_MANTICORE_BEATEN);')
  reveal=section('lamakan_desert.c','  // Survey the cave mouth','  GameFlag_Clear(FLAG_DESERT_EVENT_RUNNING);')
  fs=sorted(set(re.findall(r'FLAG_\w+',arm+reveal)) - {'FLAG_IN_PARTY'})
  run_c('''#include <assert.h>
#include <stdint.h>
#include <string.h>
typedef intptr_t s32;
static char SceneId_LamakanDesertCave;
enum{IVAN=0,ACTOR_PARTY_LEADER=0};
#define FLAG_IN_PARTY(x) (FLAG_IVAN_PARTY+x)
static struct{int sequenceResult;s32 sceneId;}gSaveBlock;
struct Actor {struct{struct{int pixel;}part;}x,z;}actor;
static int exists;
static struct Actor* Actor_GetById(int a){assert(!a);return exists?&actor:0;}
'''+ 'enum{'+','.join(fs)+',FLAG_IVAN_PARTY,FLAG_COUNT};\n'+'''
static int flags[FLAG_COUNT];
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void LamakanDesert_UpdateSurveyMarker(void){}
static void arm(void){'''+arm+'''}
static void cast(void){'''+reveal+'''}
int main(void){
for(int bits=0;bits<128;bits++)for(int result=-1;result<3;result++){
 memset(flags,0,sizeof(flags));gSaveBlock.sequenceResult=result;
 flags[FLAG_LAMAKAN_MANTICORE_BEATEN]=bits&1;
 flags[FLAG_KEEP_PARTY_POSITION]=(bits>>1)&1;
 flags[FLAG_XIAN_HEARD_HSU_TRAPPED]=(bits>>2)&1;
 flags[FLAG_IVAN_PARTY]=(bits>>3)&1;
 flags[FLAG_SATUROS_BEATEN_AT_MERCURY]=(bits>>4)&1;
 flags[FLAG_DARK_FINALE_DONE]=(bits>>5)&1;
 flags[FLAG_WEYARD_LAMAKAN_SURVEY_FOUND]=(bits>>6)&1;
 arm();assert(flags[FLAG_WEYARD_LAMAKAN_SURVEY_PENDING]==(bits==28&&result==1));
}
for(int scene=0;scene<2;scene++)for(int p=0;p<2;p++)for(int old=0;old<2;old++)for(int present=0;present<2;present++)for(int x=88;x<185;x+=8)for(int z=240;z<329;z+=8){
 gSaveBlock.sceneId=scene?(s32)&SceneId_LamakanDesertCave:0;
 exists=present;actor.x.part.pixel=x;actor.z.part.pixel=z;
 flags[FLAG_WEYARD_LAMAKAN_SURVEY_PENDING]=p;flags[FLAG_WEYARD_LAMAKAN_SURVEY_FOUND]=old;
 cast();assert(flags[FLAG_WEYARD_LAMAKAN_SURVEY_FOUND]==(old||(scene&&p&&present&&x>=104&&x<=168&&z>=256&&z<=312)));
 assert(flags[FLAG_WEYARD_LAMAKAN_SURVEY_PENDING]==p);
}return 0;}
''')
 def test_exit_and_legacy_route(self):
  body=section('lamakan_desert.c','static void LamakanDesert_LeaveForTheWorldMap(void) {','static void LamakanDesert_RecordUpperTrace')
  run_c('''#include <assert.h>
#define PIXELS(x) ((x)*65536)
enum{FLAG_WEYARD_LAMAKAN_SURVEY_PENDING,FLAG_WEYARD_LAMAKAN_SURVEY_FOUND,FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED,FLAG_HSU_RESCUED,FLAG_HSU_RESCUED_WITHOUT_PARTY};
enum{ACTOR_PARTY_LEADER,MsgWeyardLamakanSurveyHint,MsgWeyardLamakanSurveyInspect,MsgWeyardLamakanSurveyFound,SE_MAP_EXIT,LAMAKAN_DESERT_CAVE_TO_WORLD_MAP};
static int f[5],m,s,e,walk,exitreq,song;
static int GameFlag_Get(int v){return f[v];}
static int Event_GetFlag(int v){return f[v];}
static void GameFlag_Set(int v){f[v]=1;}
static void GameFlag_Clear(int v){f[v]=0;}
static void Event_Start(void){s++;}
static void Event_End(void){e++;}
static void Event_SetMessageId(int v){m=v;}
static void Event_ShowMessageAndWait(int a,int v){assert(!a&&!v&&m);}
static void Actor_SetSpeed(int a,int b,int c){assert(!a&&b==PIXELS(1)&&c==PIXELS(1)/2);}
static void Actor_WalkToAndWait(int a,int x,int z){assert(!a&&x==136&&z==296);walk++;}
static void Event_PlaySong(int v){assert(v==SE_MAP_EXIT);song++;}
static void Import_EventSetExitRequest(int v){assert(v==LAMAKAN_DESERT_CAVE_TO_WORLD_MAP);exitreq++;}
'''+body+'''
int main(void){for(int p=0;p<2;p++)for(int r=0;r<2;r++)for(int h=0;h<2;h++)for(int c=0;c<=r;c++){
 f[0]=p;f[1]=r;f[2]=c;f[3]=h;f[4]=0;m=s=e=walk=exitreq=song=0;
 LamakanDesert_LeaveForTheWorldMap();assert(s==1&&e==1);
 int block=p&&!c;assert(walk==block&&exitreq==!block&&song==!block);
 assert(f[0]==block&&f[1]==r&&f[2]==c&&f[3]==(h||!block)&&f[4]==(!h&&!block));
 assert(m==(p?(block?(r?MsgWeyardLamakanSurveyInspect:MsgWeyardLamakanSurveyHint):MsgWeyardLamakanSurveyFound):0));
}return 0;}
''')
 def test_kegare_restitution_callback(self):
  body=section('kalay.c','static void Kalay_MiaReputationFollowup(void) {','static void Kalay_RepeatMiaDouble')
  run_c('''#include <assert.h>
enum{FLAG_WEYARD_ALTIN_SHOP_CLEARED,FLAG_WEYARD_ALTIN_MEDICINE_REPLACED};
enum{ACTOR_MIA=1,ACTOR_WOMAN_ON_LAMAKAN_DESERT,MsgWeyardKalayMiaShopCleared,MsgWeyardKalayWitnessShopCleared,MsgWeyardKalayMiaRestitution,MsgWeyardKalayWitnessOwnName};
static int f[2],mia,m,n;
static int GameFlag_Get(int v){return f[v];}
static int Actor_GetById(int v){assert(v==ACTOR_MIA);return mia;}
static void Event_SetMessageId(int v){m=v;}
static void Event_ShowMessageAndWait(int a,int v){assert(!v);assert(a==(n%2?ACTOR_WOMAN_ON_LAMAKAN_DESERT:ACTOR_MIA));assert(m==MsgWeyardKalayMiaShopCleared+n);n++;}
'''+body+'''
int main(void){for(int a=0;a<2;a++)for(int b=0;b<2;b++)for(mia=0;mia<2;mia++){f[0]=a;f[1]=b;n=0;Kalay_MiaReputationFollowup();assert(n==(a&&mia)*(2+2*b));}return 0;}
''')
if __name__=='__main__':unittest.main()
