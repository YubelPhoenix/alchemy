"""Exact-source host tests for ticket recovery and the optional commander duel.
These are not emulator acceptance tests.
"""
import unittest
from test_pass295_continuity import section, run_c, SC

class Pass298(unittest.TestCase):
 def test_ticket_recovery_and_purchase(self):
  guard=section('kalay_tolbi_docks.c','      ticketHolder = PartyInventory_FindMember(ITEM_BOAT_TICKET);','      Actor_SetAnimationAndWait')
  reissue=section('kalay_tolbi_docks.c','    // Recover a paid-for but missing ticket','  } else {\n    /* The office record is public evidence')
  purchase=section('kalay_tolbi_docks.c','        if (PartyInventory_GiveItem(ITEM_BOAT_TICKET, 0) != -1) {','      }\n    }\n  }\n  Event_End();')
  run_c('''#include <assert.h>
typedef int s32;
enum{ITEM_BOAT_TICKET,FLAG_KALAY_DOCKS_TICKET_HANDED_OVER,FLAG_KALAY_DOCKS_TICKET_BOUGHT,ACTOR_CHECKING_TICKETS,ACTOR_SELLING_TICKETS,MsgWeyardDockTicketMissing,MsgWeyardDockTicketReissue,MsgKalayHandInTicketPlank,FLAG_WEYARD_DOCK_MANIFEST_WORKER,MsgWeyardDockOfficeChoice,ACTOR_PARTY_LEADER,MsgWeyardDockManifestReport,MsgWeyardDockManifestAccepted,MsgKalayTicketsPlease};
static int holder,slot,handed,bought,giveOk,gives,finds,ends,discard,message,coins,manifest,worker,choice,ledger,questions,accepted;
static int PartyInventory_FindMember(int i){assert(i==ITEM_BOAT_TICKET);return holder;}
static int Inventory_Find(int h,int i){assert(h!=-1&&i==ITEM_BOAT_TICKET);finds++;return slot;}
static int GameFlag_Get(int f){if(f==FLAG_WEYARD_DOCK_MANIFEST_WORKER)return worker;assert(f==FLAG_KALAY_DOCKS_TICKET_HANDED_OVER);return handed;}
static int KalayTolbiDocks_ManifestRequired(void){return manifest&&!handed&&bought;}
static void KalayTolbiDocks_ManifestLedger(void){ledger++;worker=1;}
static void Event_OpenMessage(int a,int f){assert(a==ACTOR_SELLING_TICKETS&&!f);questions++;}
static int Event_AskYesNoWithActorAnimation(int a,int f){assert(a==ACTOR_PARTY_LEADER&&!f);return choice;}
static int PartyInventory_GiveItem(int i,int unused){assert(i==ITEM_BOAT_TICKET&&!unused);gives++;if(giveOk){holder=0;slot=2;return holder;}return -1;}
static void Event_SetFlag(int f){assert(f==FLAG_KALAY_DOCKS_TICKET_BOUGHT);bought=1;}
static void Event_SetMessageId(int m){message=m;if(m==MsgWeyardDockManifestAccepted)accepted++;}
static void Event_ShowMessageAndWait(int a,int f){(void)a;(void)f;}
static void Event_ShowMessage(int a,int f){(void)a;(void)f;}
static void Event_End(void){ends++;}
static void Party_AdjustCoins(int v){coins+=v;}
static void guard(void){s32 ticketHolder,ticketSlot;
'''+guard+''' discard++;}
static void reissue(void){'''+reissue+'''}
static void purchase(void){int ticketPrice=600;'''+purchase+'''}
int main(void){
for(int have=0;have<2;have++)for(int valid=0;valid<2;valid++){
 holder=have?0:-1;slot=valid?2:-1;finds=ends=discard=accepted=0;manifest=bought=1;handed=0;guard();
 assert(finds==have&&discard==(have&&valid)&&ends==!(have&&valid)&&accepted==(have&&valid));if(ends)assert(message==MsgWeyardDockTicketMissing);
}
for(int h=0;h<2;h++)for(int have=0;have<2;have++)for(int ok=0;ok<2;ok++){
 handed=h;holder=have?0:-1;giveOk=ok;gives=0;coins=1000;bought=1;reissue();
 assert(gives==(!h&&!have)&&coins==1000&&bought==1);if(ok&&gives){reissue();assert(gives==1);}
}
for(int h=0;h<2;h++)for(int have=0;have<2;have++)for(int known=0;known<2;known++)for(int no=0;no<2;no++){handed=h;holder=have?0:-1;worker=known;manifest=bought=giveOk=1;choice=no;ledger=questions=gives=ends=0;coins=1000;reissue();int offered=!h&&have&&!known;assert(questions==offered&&ledger==(offered&&!no)&&gives==(!h&&!have)&&coins==1000);assert(ends==ledger);if(ledger){reissue();assert(ledger==1&&questions==1);}}
for(int ok=0;ok<2;ok++){holder=-1;giveOk=ok;coins=1000;bought=0;gives=0;purchase();assert(gives==1&&bought==ok&&coins==1000-600*ok);}
return 0;}
''')
 def test_commander_request_and_public_report(self):
  req=section('venus_lighthouse.c','  // Confirm the battle request before displaying','  // Her bind:')
  report=section('venus_lighthouse.c','  // Only a public warning can be raised here','  // Both of us witnessed the fragment inquiry.')
  approach=section('venus_lighthouse.c','static void VenusLighthouse_TalkToMysteryLeader(void) {','/// Back from the "???" battle')
  self.assertLess(approach.index('gFieldWork->encounter != FORMATION_MYSTERY_CAMPAIGN'),approach.index('Party_RemoveMember(GARET);'))
  self.assertLess(approach.index('gFieldWork->encounter != FORMATION_MYSTERY_CAMPAIGN'),approach.index('GameFlag_Set(FLAG_DARK_MYSTERY_PENDING);'))
  self.assertEqual(approach.count('Field_RequestBattleFromEncounterTable('),1)
  for token in ('FLAG_DARK_MYSTERY_PENDING','FLAG_LINK_BATTLE','gFieldWork->mode != ACTOR_SYSTEM_MAP','gFieldWork->encounter != 0'):
   self.assertIn(token,approach[:approach.index('Event_Start();')])
  run_c('''#include <assert.h>
typedef short s16;
enum{FORMATION_MYSTERY_CAMPAIGN=395,ENCOUNTER_ZONE_SCRIPTED_MIA_MENARDI=105,FLAG_WEYARD_CAMPAIGN_PAIR_REPORT_DECIDED=0,FLAG_WEYARD_CAMPAIGN_PAIR_REPORT_SHARED=1,FLAG_WEYARD_GATE_WARNING_RECORDED=2,MsgWeyardMysteryPatrolIsaac,MsgWeyardMysteryPatrolReply,MsgWeyardMysteryGateWarningIsaac,MsgWeyardMysteryGateWarningReply};
static struct{int encounter;}field,*gFieldWork=&field;
static struct{s16 special,battleMusic;}gSaveBlock;
static int valid,ends,continuations,requests,flags[3],msg,count,logbuf[4];
static int GameFlag_Get(int f){return flags[f];}
static void Field_RequestBattleFromEncounterTable(int z,int i){assert(z==105&&i==6);requests++;field.encounter=valid?395:44;gSaveBlock.special=99;gSaveBlock.battleMusic=99;}
static void Event_End(void){ends++;}
static void Event_SetMessageId(int m){msg=m;}
static void VenusLighthouse_IsaacAnswers(void){logbuf[count++]=msg;}
static void VenusLighthouse_MysterySays(void){logbuf[count++]=msg;}
static void request(void){s16 oldSpecial,oldMusic;'''+req+'''continuations++;}
static void report(void){'''+report+'''}
int main(void){
for(int ok=0;ok<2;ok++){valid=ok;requests=ends=continuations=field.encounter=0;gSaveBlock.special=12;gSaveBlock.battleMusic=15;request();assert(requests==1&&ends==!ok&&continuations==ok&&field.encounter==(ok?395:0));assert(gSaveBlock.special==(ok?99:12)&&gSaveBlock.battleMusic==(ok?99:15));}
for(int decided=0;decided<2;decided++)for(int shared=0;shared<2;shared++)for(int gate=0;gate<2;gate++){flags[0]=decided;flags[1]=shared;flags[2]=gate;count=0;report();int n=2*decided*shared;assert(count==n+2*gate);if(n)assert(logbuf[0]==MsgWeyardMysteryPatrolIsaac&&logbuf[1]==MsgWeyardMysteryPatrolReply);if(gate)assert(logbuf[n]==MsgWeyardMysteryGateWarningIsaac&&logbuf[n+1]==MsgWeyardMysteryGateWarningReply);}
return 0;}
''')

if __name__=='__main__':unittest.main()
