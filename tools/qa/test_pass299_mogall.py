"""Exact-source trail record arming/read tests and trigger ordering."""
import unittest
from test_pass295_continuity import section, run_c, SC
from round_source_scope import function

class Mogall(unittest.TestCase):
 def test_fresh_victory_and_read(self):
  arm=section('mogall_forest.c','      // Do not arm a new objective','      GameFlag_Set(FLAG_MOGALL_FOREST_KILLER_APE_BEATEN);')
  read=section('mogall_forest.c','static void MogallForest_ReadTrailRecord(void) {','static void MogallForest_CheckTrailRecord')
  run_c('''#include <assert.h>
enum{FLAG_MOGALL_FOREST_KILLER_APE_BEATEN,FLAG_KEEP_PARTY_POSITION,FLAG_WEYARD_MOGALL_RECORD_READ,FLAG_WEYARD_MOGALL_RECORD_PENDING,FLAG_WEYARD_MOGALL_RESCUE_PENDING,FLAG_WEYARD_MOGALL_RESCUE_DONE,MsgWeyardMogallRecord,ACTOR_PARTY_LEADER};
static int flags[6],start,end,msg;
static struct{int sequenceResult;}gSaveBlock;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void GameFlag_Clear(int f){flags[f]=0;}
static void Event_Start(void){start++;}
static void Event_End(void){end++;}
static void MogallForest_UpdateTrailMarker(void){}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int f){assert(a==ACTOR_PARTY_LEADER&&f==0&&msg==MsgWeyardMogallRecord);}
static void arm(void){'''+arm+'''}
'''+read+'''
int main(void){int results[]={-1,0,1,999};
for(int b=0;b<2;b++)for(int k=0;k<2;k++)for(int d=0;d<2;d++)for(int q=0;q<2;q++)for(int r=0;r<4;r++){
flags[0]=b;flags[1]=k;flags[2]=d;flags[3]=flags[4]=0;flags[5]=q;gSaveBlock.sequenceResult=results[r];arm();assert(flags[3]==(!b&&!k&&!d&&results[r]==1));assert(flags[4]==(!b&&!k&&!q&&results[r]==1));}
flags[2]=0;flags[3]=1;MogallForest_ReadTrailRecord();assert(flags[2]==1&&!flags[3]&&start==1&&end==1);return 0;}
''')
 def test_trigger_and_callback(self):
  t=(SC/'mogall_forest.c').read_text().split('struct Trigger gMogallForestKillerApe_Triggers[] = {')[1]
  self.assertLess(t.index('TRIGGER_STEP, 13, IF_FLAG_SET(FLAG_WEYARD_MOGALL_RECORD_PENDING)'),t.index('TRIGGER_EXIT, 13, CONDITION_ALWAYS'))
  self.assertIn('EXAMINE_TRIGGER(EXAMINE_SILENT), 55, IF_FLAG_SET(FLAG_WEYARD_MOGALL_RECORD_PENDING)',t)
  follow=function((SC/'tolbi.c').read_text(),'Tolbi_SarahMogallReports')
  talk=section('tolbi.c','static void Tolbi_TalkToSarah(void) {','// Optional direct manipulation of a civilian;')
  self.assertIn('Tolbi_SarahMogallReports();',talk)
  run_c('''#include <assert.h>
enum {FLAG_WEYARD_MOGALL_RECORD_READ,FLAG_WEYARD_SARAH_MOGALL_SHARED,FLAG_WEYARD_MOGALL_RESCUE_DONE,FLAG_WEYARD_SARAH_RESCUE_SHARED,FLAG_WEYARD_MOGALL_ESCORT_DONE,FLAG_WEYARD_SARAH_ESCORT_SHARED};
enum {MsgWeyardMogallRecordSarahIsaac,MsgWeyardMogallRecordSarahReply,MsgWeyardMogallRescueSarahIsaac,MsgWeyardMogallRescueSarahReply,MsgSarahEscortIsaac,MsgSarahEscortLateReply,ACTOR_TOLBI_SARAH};
static int f[6],count,logbuf[6];
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){f[x]=1;}
#define SARAH_ISAAC_SAYS(m) (logbuf[count++]=(m))
#define SARAH_SAYS(a,m) (logbuf[count++]=(m))
'''+follow+'''
int main(void){
for(int bits=0;bits<64;bits++){
 for(int i=0;i<6;i++)f[i]=!!(bits&(1<<i));
 int record=f[0]&&!f[1],rescue=f[0]&&f[2]&&!f[3],old1=f[1],old3=f[3],escort=f[4]&&!f[5],old5=f[5];count=0;
 Tolbi_SarahMogallReports();assert(count==2*(record+rescue+escort));
 assert(f[1]==(old1||record)&&f[3]==(old3||rescue)&&f[5]==(old5||escort));
 if(record){assert(logbuf[0]==MsgWeyardMogallRecordSarahIsaac&&logbuf[1]==MsgWeyardMogallRecordSarahReply);}
 if(rescue){assert(logbuf[2*record]==MsgWeyardMogallRescueSarahIsaac&&logbuf[2*record+1]==MsgWeyardMogallRescueSarahReply);}
 if(escort){assert(logbuf[2*(record+rescue)]==MsgSarahEscortIsaac&&logbuf[2*(record+rescue)+1]==MsgSarahEscortLateReply);}
 Tolbi_SarahMogallReports();assert(count==2*(record+rescue+escort));
}return 0;}
''')
