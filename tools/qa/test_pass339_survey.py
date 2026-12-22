"""Host tests of optional two-point Lamakan survey and preview-only exit gate."""
import unittest,re
from test_pass295_continuity import section,run_c,SC
class UpperTrace(unittest.TestCase):
 def test_two_point_detour(self):
  pred=section('lamakan_desert.c','static s32 LamakanDesert_UpperTracePending','static void LamakanDesert_UpdateSurveyMarker')
  body=section('lamakan_desert.c','static void LamakanDesert_RecordUpperTrace(void) {','static void LamakanDesert_SayMia')
  fs=sorted(set(re.findall(r'FLAG_\w+',pred+body)))
  run_c('''#include <assert.h>
#include <stdint.h>
#include <string.h>
typedef intptr_t s32;
#define PIXELS(x) ((x)*65536)
static char SceneId_LamakanDesertCave;
enum{ACTOR_PARTY_LEADER,MsgWeyardLamakanUpperTraceRead,MsgWeyardLamakanUpperTraceInspect,MsgWeyardLamakanUpperTraceHint,MsgWeyardAshCaveDisproof};
'''+ 'enum{'+','.join(fs)+',FLAG_COUNT};\n'+'''
static int f[FLAG_COUNT],s,e,updates,walk,exitreq,msg,exists;
static struct{ s32 sceneId;}gSaveBlock;
struct Actor{struct{struct{int pixel;}part;}x,z;}actor;
static struct Actor* Actor_GetById(int a){assert(!a);return exists?&actor:0;}
static int GameFlag_Get(int a){return f[a];}
static void GameFlag_Set(int a){f[a]=1;}
static void Event_Start(void){s++;}
static void Event_End(void){e++;}
static void FieldMessage_Show(int m,int a){assert(a==1);msg=m;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int b){assert(!a&&!b);}
static void LamakanDesert_ExamineUpperTrace(void){}
static void LamakanDesert_UpdateSurveyMarker(void){updates++;}
static void Actor_SetSpeed(int a,int b,int c){assert(!a&&b==PIXELS(1)&&c==PIXELS(1)/2);}
static void Actor_WalkToAndWait(int a,int x,int z){assert(!a&&x==136&&z==296);walk++;}
static void LamakanDesert_LeaveForTheWorldMap(void){exitreq++;}
'''+pred+body+'''
int main(void){
for(int p=0;p<2;p++)for(int pending=0;pending<2;pending++)for(int recorded=0;recorded<2;recorded++)for(int same=0;same<2;same++){
 memset(f,0,sizeof(f)); f[FLAG_WEYARD_ASH_CAVE_DETOUR]=p;f[FLAG_WEYARD_LAMAKAN_SURVEY_PENDING]=pending;f[FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED]=recorded;
 gSaveBlock.sceneId=same?(s32)&SceneId_LamakanDesertCave:0;
 int active=recorded&&same, blocking=p&&pending&&active;
 exists=1;actor.x.part.pixel=136;actor.z.part.pixel=280;updates=s=e=walk=exitreq=0;
 LamakanDesert_RevealUpperTrace();assert(!f[FLAG_LAMAKAN_UPPER_TRACE_FOUND]);
 LamakanDesert_RecordUpperTrace();assert(!f[FLAG_LAMAKAN_UPPER_TRACE_RECORDED]);
 LamakanDesert_LeaveAfterSurvey();assert(walk==blocking&&exitreq==!blocking&&s==e);
 actor.z.part.pixel=216;LamakanDesert_RevealUpperTrace();assert(f[FLAG_LAMAKAN_UPPER_TRACE_FOUND]==active&&updates==active);
 LamakanDesert_RevealUpperTrace();assert(updates==active);
 /* The detour offers the guardian first (tested in pass 340). */
 if(p&&pending){LamakanDesert_StepOnUpperTrace();assert(!f[FLAG_LAMAKAN_UPPER_TRACE_RECORDED]);LamakanDesert_RecordUpperTrace();}else LamakanDesert_StepOnUpperTrace();assert(f[FLAG_LAMAKAN_UPPER_TRACE_RECORDED]==active&&updates==2*active);
 LamakanDesert_RecordUpperTrace();assert(updates==2*active);
 exitreq=walk=0;LamakanDesert_LeaveAfterSurvey();assert(exitreq==1&&!walk&&s==e);
}return 0;}
''')
 def test_no_development_switch(self):
  t=(SC/'lamakan_desert.c').read_text();self.assertNotIn('_PREVIEW',t)
  self.assertIn('EVENT(LamakanDesert_LeaveAfterSurvey)',t)
if __name__=='__main__':unittest.main()
