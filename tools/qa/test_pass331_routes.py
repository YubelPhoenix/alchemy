"""Exact-source route selection and conditional Aja continuity (host only)."""
import unittest
from test_pass295_continuity import section, run_c, SC

class Pass331(unittest.TestCase):
 def test_statue_selection(self):
  code=section('venus_lighthouse.c','static void VenusLighthouse_SelectPath(s32 first) {','static void VenusLighthouse_SearchStatue(void) {')
  run_c('''#include <assert.h>
typedef int s32;
enum{FLAG_VENUS_LIGHTHOUSE_FIRST_PATH,FLAG_VENUS_LIGHTHOUSE_SECOND_PATH};
static int f[2],firstDraw,secondDraw;
static void GameFlag_Set(int n){f[n]=1;}
static void GameFlag_Clear(int n){f[n]=0;}
static void VenusLighthouse_DrawFirstPath(void){assert(f[0]&&!f[1]);firstDraw++;}
static void VenusLighthouse_DrawSecondPath(void){assert(!f[0]&&f[1]);secondDraw++;}
'''+code+'''
int main(void){for(int a=0;a<2;a++)for(int b=0;b<2;b++)for(int c=0;c<2;c++){
 f[0]=a;f[1]=b;firstDraw=secondDraw=0;VenusLighthouse_SelectPath(c);
 assert(f[0]==c&&f[1]==!c&&firstDraw==c&&secondDraw==!c);
 VenusLighthouse_SelectPath(!c);assert(f[0]==!c&&f[1]==c&&firstDraw==1&&secondDraw==1);
}return 0;}
''')
  src=section('venus_lighthouse.c','static void VenusLighthouse_SearchStatue(void) {','/// In VenusLighthouseGroundFloor, Move on the pillar by the wall')
  self.assertIn('first = Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 1) == 0;',src)
  self.assertNotIn('gFrameCount',src)
  self.assertLess(src.index('MsgWeyardVenusPathChoice'),src.index('VenusLighthouse_SelectPath(first)'))
  self.assertLess(src.index('VenusLighthouse_SelectPath(first)'),src.index('FieldCamera_WaitForArrival()'))
 def test_aja_account_callback(self):
  code=section('lalivero.c','  if (GameFlag_Get(FLAG_WEYARD_AJA_ACCOUNT_RETURNED)) {','  Event_SetMessageId(MsgWeyardExecutionAja02);')
  run_c('''#include <assert.h>
enum{FLAG_WEYARD_AJA_ACCOUNT_RETURNED,MsgWeyardExecutionKalayIsaac,MsgWeyardExecutionKalayAja,ACTOR_PARTY_LEADER,ACTOR_WEYARD_AJA,SPEAKER_WINDOW_ABOVE=0x4000,SPEAKER_PORTRAIT_LEFT=0x1000,SPEAKER_PORTRAIT_RIGHT=0x2000};
static int flag,count,msg;
static int GameFlag_Get(int v){assert(v==FLAG_WEYARD_AJA_ACCOUNT_RETURNED);return flag;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int f){assert(!f);a &= 0xfff;assert((count==0&&a==ACTOR_PARTY_LEADER&&msg==MsgWeyardExecutionKalayIsaac)||(count==1&&a==ACTOR_WEYARD_AJA&&msg==MsgWeyardExecutionKalayAja));count++;}
static void callback(void){
'''+code+'''}
int main(void){callback();assert(count==0);flag=1;callback();assert(count==2);return 0;}
''')
if __name__=='__main__':unittest.main()
