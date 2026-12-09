"""Pass 457: earned freight continuity, legacy-safe filing and unknown Venus branch."""
import re, json, subprocess
from test_pass295_continuity import ROOT, run_c, section
from test_pass457_xian_aftercare import entries, validate


def test_escort_freight_flag_after_dialogue():
    body=section('mogall_forest.c','static void MogallForest_EscortTraveler(void) {','static void MogallForest_CheckEscort(void) {')
    assert body.index('} else {') < body.index('MogallForest_RescueSay(MsgWeyardMogallFreightPriority)') < body.index('GameFlag_Set(FLAG_WEYARD_MOGALL_FREIGHT_HEARD)') < body.index('GameFlag_Set(FLAG_WEYARD_MOGALL_ESCORT_DONE)')
    assert body.count('FLAG_WEYARD_MOGALL_FREIGHT_HEARD') == 1


def test_filing_without_optional_or_legacy_testimony():
    body=section('kalay.c','static void Kalay_TalkAboutAjaRecords(void) {','/// A man in Kalay tells why he moved there')
    filing=body.split('  // Independent of the optional signed account and the Bilibin warning.')[1].split('  if (!GameFlag_Get(FLAG_KOLIMA_CURSE_LIFTED))')[0]
    run_c('''#include <assert.h>
enum {FLAG_WEYARD_ALTIN_SUPPLY_CLEARED,FLAG_WEYARD_ALTIN_SUPPLY_FILED,FLAG_WEYARD_MOGALL_FREIGHT_HEARD};
enum {MsgWeyardAltinSupplyKalay,MsgWeyardAltinFreightFiling,MsgWeyardAltinSupplyKalayReply};
enum {ACTOR_PARTY_LEADER,ACTOR_STRONGMAN_ON_HAMMETS_KNACK};
static int f[3], msg, seen[3], n, allowance_calls;
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){assert(x==FLAG_WEYARD_ALTIN_SUPPLY_FILED);f[x]=1;}
static void Kalay_OfferReliefTravelAllowance(void){allowance_calls++;GameFlag_Set(FLAG_WEYARD_ALTIN_SUPPLY_FILED);}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int v){assert(!v);assert(a==(msg==MsgWeyardAltinSupplyKalayReply?ACTOR_STRONGMAN_ON_HAMMETS_KNACK:ACTOR_PARTY_LEADER));seen[msg]++;n++;}
static void file(void){'''+filing+'''}
int main(void){for(int mask=0;mask<8;mask++){for(int i=0;i<3;i++){f[i]=(mask>>i)&1;seen[i]=0;}n=0;allowance_calls=0;file();int active=(mask&1)&&!(mask&2);int heard=!!(mask&4);assert(seen[0]==active&&seen[2]==active&&seen[1]==(active&&heard));assert(f[1]==(!!(mask&2)||active));assert(allowance_calls==active);int before=n;file();assert(n==before&&allowance_calls==active);}return 0;}
''')


def test_venus_revision_and_vanilla_replacement():
    p='games/tbs/text/en.po'; now=entries((ROOT/p).read_text());old=entries(subprocess.check_output(['git','show','0eb37592d8:'+p],cwd=ROOT,text=True));vanilla=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True))
    ctx,line=now['11258'];assert ctx=='MsgDarkMysteryOthersUnknown';assert not any(x in line for x in ('Ash Jenna','Sarah','Kegare','afraid of being left alone'));assert now['10944']==old['10944'];assert now['11259']==old['11259'];validate('11258',old['11258'][1],line)
    for page in line.split('{page_break}'):
        lines=page.replace('{end_wait}','').split(r'\n');assert len(lines)<=3 and max(map(len,lines))<=27
    assert old['06729']==vanilla['06729'] and old['06729']!=now['06729'];validate('06729',old['06729'][1],now['06729'][1]);assert now['12909'][0]=='MsgWeyardAltinFreightRecall' and now['12910'][0]=='MsgWeyardAltinFreightFiling'
