"""Exact-source earned filing transaction, including capped wallet and legacy saves."""
from test_pass295_continuity import section, run_c, SC


def test_exact_source_allowance():
    body=section('kalay.c','static void Kalay_OfferReliefTravelAllowance(void) {','static void Kalay_TalkAboutAjaRecords(void) {')
    run_c('''#include <assert.h>
typedef int s32;
enum{FLAG_WEYARD_ALTIN_SUPPLY_CLEARED,FLAG_WEYARD_ALTIN_SUPPLY_FILED,FLAG_COLOSSO_OVER};
enum{ACTOR_PARTY_LEADER,ACTOR_STRONGMAN_ON_HAMMETS_KNACK,MsgWeyardAltinTravelAllowance,MsgWeyardAltinTravelAllowanceAccept,MsgWeyardAltinTravelAllowanceLeave,MsgGotCoins,MESSAGE_ARGUMENT_NUMBER};
static int flags[3], no, asked, offers, responses, receipt, amount, message, adjustments;
static struct{int coins;}gSaveBlock;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void Event_SetMessageId(int m){message=m;}
static void FieldMessage_ShowAtActor(int a,int v){assert(a==ACTOR_STRONGMAN_ON_HAMMETS_KNACK&&!v&&message==MsgWeyardAltinTravelAllowance);offers++;}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v);asked++;return no;}
static void Party_AdjustCoins(int n){assert(n==100&&flags[FLAG_WEYARD_ALTIN_SUPPLY_FILED]);adjustments++;gSaveBlock.coins+=n;if(gSaveBlock.coins>999999)gSaveBlock.coins=999999;}
static void MessageArgument_Push(int n,int kind){assert(kind==MESSAGE_ARGUMENT_NUMBER);amount=n;}
static void FieldMessage_Show(int m,int v){assert(m==MsgGotCoins&&v==1&&amount>0);receipt++;}
static void Event_ShowMessageAndWait(int a,int v){assert(a==ACTOR_STRONGMAN_ON_HAMMETS_KNACK&&!v&&flags[FLAG_WEYARD_ALTIN_SUPPLY_FILED]);assert(message==(no?MsgWeyardAltinTravelAllowanceLeave:MsgWeyardAltinTravelAllowanceAccept));responses++;}
'''+body+'''
int main(void){int purses[]={0,500,999950,999999};for(int b=0;b<8;b++)for(no=0;no<2;no++)for(int k=0;k<4;k++){
int cleared=b&1,filed=(b>>1)&1,over=(b>>2)&1;flags[0]=cleared;flags[1]=filed;flags[2]=over;
asked=offers=responses=receipt=amount=adjustments=0;gSaveBlock.coins=purses[k];int offer=cleared&&!filed&&!over;int payout=offer&&!no;int got=payout?(999999-purses[k]<100?999999-purses[k]:100):0;
Kalay_OfferReliefTravelAllowance();assert(flags[1]==(filed||cleared));assert(offers==offer&&asked==offer&&responses==offer);assert(adjustments==payout&&gSaveBlock.coins==purses[k]+got&&receipt==(got>0)&&amount==got);
Kalay_OfferReliefTravelAllowance();assert(offers==offer&&asked==offer&&adjustments==payout&&gSaveBlock.coins==purses[k]+got);}
return 0;}
''')


def test_filing_wiring():
    body=section('kalay.c','static void Kalay_TalkAboutAjaRecords(void) {','/// A man in Kalay tells why he moved there')
    assert body.index('MsgWeyardAltinSupplyKalayReply') < body.index('Kalay_OfferReliefTravelAllowance();') < body.index('FLAG_KOLIMA_CURSE_LIFTED')
    assert body.count('Kalay_OfferReliefTravelAllowance();')==1
    assert 'FLAG_WEYARD_ALTIN_SUPPLY_CLEARED' in body and '!GameFlag_Get(FLAG_WEYARD_ALTIN_SUPPLY_FILED)' in body
