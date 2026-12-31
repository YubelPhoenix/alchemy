"""Exact scene-source check; native staging requires separate mGBA evidence."""
import re
from test_pass295_continuity import section, run_c


def test_first_inquiry_and_optional_spar():
    body=section('vault.c','static void Vault_TalkToSarah(void) {','#include "common/actor_distance.h"')
    messages=sorted(set(re.findall(r'Msg\w+',body)))
    run_c('''#include <assert.h>
enum {ACTOR_VAULT_SARAH=25, ACTOR_WELCOMING_YOUNG_MAN=8, ACTOR_PARTY_LEADER=1, FACING_SOUTHEAST, FLAG_WEYARD_SARAH_VAULT_MET};
#define UNUSED_OK __attribute__((unused))
'''+ 'enum{'+','.join(messages)+'};\n'+'''
enum {SPEAKER_WINDOW_BOTTOM_BAND=0xC000, SPEAKER_WINDOW_ABOVE=0x4000, SPEAKER_PORTRAIT_RIGHT=0x2000, SPEAKER_PORTRAIT_LEFT=0x1000};
#define PIXELS(x) (x)
static int inquiries;
static void Sarah_AskInVault(void){inquiries++;}
#define STORY_CALL(fn,args) fn
#define STORY_CALL_END
static int met,witness,answer,starts,ends,battles,choice,msg,n,walks,camera,arrival;
static void FieldCamera_MoveWithinMapBounds(int x,int y,int z,int wait){assert(x==400&&y==-1&&z==400&&wait==1);camera++;}
static void FieldCamera_WaitForArrival(void){arrival++;}
static int messages[32],speakers[32];
static int GameFlag_Get(int f){assert(f==FLAG_WEYARD_SARAH_VAULT_MET);return met;}
static void GameFlag_Set(int f){assert(f==FLAG_WEYARD_SARAH_VAULT_MET);met=1;}
static int Actor_GetById(int a){assert(a==ACTOR_WELCOMING_YOUNG_MAN);return witness;}
UNUSED_OK static void Actor_WalkToAndWait(int a,int x,int z){(void)a;(void)x;(void)z;walks++;}
static void Actor_FaceActor(int a,int b,int t){(void)a;(void)b;(void)t;}
static void Actor_FaceDirection(int a,int b,int t){(void)a;(void)b;(void)t;}
static void Event_Start(void){starts++;}
static void Event_End(void){ends++;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageThenWait(int a,int b,int t){(void)b;(void)t;assert((a&SPEAKER_WINDOW_BOTTOM_BAND)==SPEAKER_WINDOW_BOTTOM_BAND);assert(a&(SPEAKER_PORTRAIT_LEFT|SPEAKER_PORTRAIT_RIGHT));messages[n]=msg;speakers[n++]=a&0xff;}
#define SARAH_SAYS(a,m) do{Event_SetMessageId(m);Event_ShowMessageThenWait(a,0,20);}while(0)
#define SARAH_ISAAC_SAYS(m) SARAH_SAYS(ACTOR_PARTY_LEADER,m)
#define SARAH_START_BATTLE(stage,scene) do{assert((stage)==0);battles++;}while(0)
static void FieldMessage_ShowAtActor(int a,int b){assert(a==(ACTOR_VAULT_SARAH|SPEAKER_WINDOW_ABOVE)&&!b&&msg==MsgWeyardSarahSparChoice);choice++;}
static int Event_AskYesNoWithActorAnimation(int a,int b){assert(a==ACTOR_PARTY_LEADER&&!b);return answer;}
'''+body+'''
int main(void){
 for(witness=0;witness<2;witness++)for(answer=0;answer<2;answer++){
  inquiries=met=starts=ends=battles=choice=n=walks=camera=arrival=0;
  Vault_TalkToSarah();
  assert(met&&starts==1&&ends==1&&choice==1&&battles==!answer&&camera==1&&arrival==1);
  assert(n==4+3*witness+answer&&walks==0); /* walking up to the witness put her on the leader */
  if(witness){assert(messages[0]==MsgSarahVaultInquiry&&speakers[0]==ACTOR_VAULT_SARAH);assert(messages[1]==MsgSarahVaultWitnessReply&&speakers[1]==ACTOR_WELCOMING_YOUNG_MAN);}
  assert(messages[3*witness]==MsgDarkSarahVaultGreet);
  assert(messages[3*witness+1]==MsgSarahVaultIsaac&&speakers[3*witness+1]==ACTOR_PARTY_LEADER);
  n=0;Vault_TalkToSarah();assert(inquiries==2&&starts==2&&ends==2&&choice==2&&battles==2*!answer&&n==1+answer&&camera==2&&arrival==2);
  assert(messages[0]==MsgSarahVaultSparOffer&&walks==0);
 }
 return 0;
}
''')
