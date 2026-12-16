"""Pass307 exact-source branch coverage; host only, not emulator."""
import unittest,re
from test_pass295_continuity import section,run_c,SC
class Pass307(unittest.TestCase):
 def test_blackmere_account(self):
  code=section('gaol.c','static void BlackmereSay','static const struct SceneEntrance blackmereEntrances')
  msgs=sorted(set(re.findall(r'MsgWeyard\w+',code)))
  run_c('''#include <assert.h>
typedef int s32;
enum{FLAG_BLACKMERE_WITNESS,FLAG_BLACKMERE_NOTICE_READ,FLAG_BLACKMERE_ACCOUNT_RECORDED,FLAG_OSSUARY_WEST_READ,FLAG_OSSUARY_EAST_READ,FLAG_OSSUARY_ACCOUNT_SHARED,FLAG_OSSUARY_IMPRESSIONS_COMPARED,FLAG_OSSUARY_IMPRESSIONS_SHARED,ACTOR_FIRST_PLACED=8,ACTOR_PARTY_LEADER=0};
static int f[8],msg,choice,asks,starts,ends,last_actor,sets;
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){f[x]=1;sets++;}
static void Event_Start(void){starts++;}
static void Event_End(void){ends++;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int v){assert(!v);last_actor=a;}
static void Event_OpenMessage(int a,int v){assert(a==ACTOR_FIRST_PLACED&&!v);}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v);asks++;return choice;}
'''+ 'enum{'+','.join(msgs)+'};\n'+code+'''
int main(void){
 for(int order=0;order<2;order++){
  f[0]=f[1]=f[2]=f[3]=f[4]=f[5]=f[6]=f[7]=asks=sets=starts=ends=0;choice=1;
  if(order){BlackmereNotice();BlackmereWitness();}else{BlackmereWitness();BlackmereNotice();}
  assert(f[0]&&f[1]&&!f[2]&&!asks);
  BlackmereWitness();assert(!f[2]&&asks==1&&msg==MsgWeyardBlackmereAccountDecline);
  choice=0;BlackmereWitness();assert(f[2]&&asks==2&&msg==MsgWeyardBlackmereAccountAccept);
  int before=sets;BlackmereWitness();assert(asks==2&&sets==before&&msg==MsgWeyardBlackmereAccountRepeat);
  f[3+order]=1;BlackmereWitness();assert(!f[5]&&msg==MsgWeyardBlackmereAccountRepeat);
  f[4-order]=1;BlackmereWitness();assert(f[5]&&msg==MsgWeyardOssuaryAccountReply&&sets==before+1);
  BlackmereWitness();assert(msg==MsgWeyardOssuaryAccountRepeat&&sets==before+1);
  f[6]=1;BlackmereWitness();assert(f[7]&&msg==MsgWeyardOssuaryImpressionsReply&&sets==before+2);
  BlackmereWitness();assert(msg==MsgWeyardOssuaryAccountRepeat&&sets==before+2);
  BlackmereNotice();assert(msg==MsgWeyardBlackmereAccountFamily&&last_actor==ACTOR_FIRST_PLACED+1);
  assert(starts==ends);
 }
 return 0;
}
''')
 def test_lalivero_report(self):
  code=section('lalivero.c','  // Cross-check the Suhalla testimony','  // Iodem walks back into the leader.')
  run_c('''#include <assert.h>
enum{FLAG_WEYARD_GATE_WARNING_RECORDED,ACTOR_PARTY_LEADER,ACTOR_IODEM,MsgWeyardLaliveroGateReport,MsgWeyardLaliveroGateIodem};
static int flag,count,msg;
static int GameFlag_Get(int f){assert(f==FLAG_WEYARD_GATE_WARNING_RECORDED);return flag;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int v){assert(!v);assert(a==(count==0?ACTOR_PARTY_LEADER:ACTOR_IODEM));assert(msg==(count==0?MsgWeyardLaliveroGateReport:MsgWeyardLaliveroGateIodem));count++;}
static void test(void){'''+code+'''}
int main(void){test();assert(!count);flag=1;test();assert(count==2);return 0;}
''')
if __name__=='__main__':unittest.main()
