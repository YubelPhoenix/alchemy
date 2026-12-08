#!/usr/bin/env python3
"""Exercise the exact new dock objective helpers using host engine doubles."""
from pathlib import Path
import re, subprocess, tempfile, unittest
ROOT=Path(__file__).resolve().parents[2]
class Manifest(unittest.TestCase):
    def test_gate_order_and_existing_saves(self):
        s=(ROOT/'games/tbs/src/scene/kalay_tolbi_docks.c').read_text()
        body=s[s.index('static s32 KalayTolbiDocks_ManifestInvestigationOpen'):s.index('/// Kalay Docks: the ticket taker at the ship\'s plank.')]
        header=(ROOT/'games/tbs/include/flags.h').read_text()
        defs='\n'.join(re.search(r'^#define '+name+r' 0x[0-9a-f]+\b',header,re.M).group() for name in sorted(set(re.findall(r'FLAG_\w+',body))))
        msgs=sorted(set(re.findall(r'\bMsg\w+',body)))
        pre='''#include <assert.h>
#include <string.h>
typedef int s32;
enum{ACTOR_PARTY_LEADER,ACTOR_CHECKING_TICKETS,ACTOR_DOCK_WORKER,ACTOR_WOMAN_IN_A_PICKLE};
static int flags[4096],msg,count,last,depth;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int f){(void)a;(void)f;count++;last=msg;}
static void Event_Start(void){depth++;}
static void Event_End(void){assert(depth==1);depth--;}
'''
        tests='''int main(void){
for(int left=0;left<2;left++)for(int bought=0;bought<2;bought++)for(int handed=0;handed<2;handed++)for(int witness_first=0;witness_first<2;witness_first++)for(int mind=0;mind<2;mind++){
 memset(flags,0,sizeof(flags));count=depth=0;
 flags[FLAG_KALAY_COLOSSO_TOUR_LEFT]=left;flags[FLAG_KALAY_DOCKS_TICKET_BOUGHT]=bought;flags[FLAG_KALAY_DOCKS_TICKET_HANDED_OVER]=handed;
 int open=left&&!handed; int required=open&&bought;
 assert(KalayTolbiDocks_ManifestInvestigationOpen()==open);
 assert(KalayTolbiDocks_ManifestRequired()==required);
 assert(KalayTolbiDocks_ManifestReady()==!required);
 if(required)assert(last==MsgWeyardDockManifestRequest);
 if(witness_first){
  KalayTolbiDocks_ManifestWitness();assert(!depth&&flags[FLAG_WEYARD_DOCK_MANIFEST_WITNESS]==open);
  assert(!flags[FLAG_WEYARD_DOCK_MANIFEST_WORKER]);
  assert(KalayTolbiDocks_ManifestReady()==!required);
  if(open&&!bought){flags[FLAG_KALAY_DOCKS_TICKET_BOUGHT]=1;assert(!KalayTolbiDocks_ManifestReady());assert(last==MsgWeyardDockManifestRequest);flags[FLAG_KALAY_DOCKS_TICKET_BOUGHT]=0;}
  if(mind){KalayTolbiDocks_ManifestWorkerMind();}else{KalayTolbiDocks_ManifestWorker();}assert(flags[FLAG_WEYARD_DOCK_MANIFEST_WORKER]==open&&!depth);
  if(open)assert(last==(mind?MsgWeyardDockManifestWorkerMind:MsgWeyardDockCargoReleaseWorker));
 }else{
  if(mind){KalayTolbiDocks_ManifestWorkerMind();}else{KalayTolbiDocks_ManifestWorker();}assert(flags[FLAG_WEYARD_DOCK_MANIFEST_WORKER]==open&&!depth);
  assert(KalayTolbiDocks_ManifestReady()==!required);
  if(required)assert(last==MsgWeyardDockManifestReminder);
  if(open&&!bought){flags[FLAG_KALAY_DOCKS_TICKET_BOUGHT]=1;assert(!KalayTolbiDocks_ManifestReady());assert(last==MsgWeyardDockManifestReminder);flags[FLAG_KALAY_DOCKS_TICKET_BOUGHT]=0;}
  KalayTolbiDocks_ManifestWitness();assert(!depth&&flags[FLAG_WEYARD_DOCK_MANIFEST_WITNESS]==open);
 }
 int released=open&&witness_first&&!mind;
 assert(flags[FLAG_WEYARD_DOCK_CARGO_RELEASE]==released);
 assert(KalayTolbiDocks_ManifestReady()==(!required||released));
 if(required&&!released)assert(last==MsgWeyardDockCargoReleaseRequest);
 KalayTolbiDocks_ManifestWorker();
 assert(flags[FLAG_WEYARD_DOCK_CARGO_RELEASE]==open);
 assert(KalayTolbiDocks_ManifestReady());
 /* Purchasing after discovery must preserve both clues and permit boarding. */
 if(open&&!bought){flags[FLAG_KALAY_DOCKS_TICKET_BOUGHT]=1;assert(KalayTolbiDocks_ManifestRequired());assert(KalayTolbiDocks_ManifestReady());}
 int before=count;KalayTolbiDocks_ManifestWorker();assert(count==before);
 KalayTolbiDocks_ManifestWorkerMind();assert(count==before+1&&!depth);
 assert(last==(open?MsgWeyardDockManifestWorkerMind:MsgKalayTolbiDocksTheReplacementShipHasntArrivedSo));
 assert(flags[FLAG_WEYARD_DOCK_MANIFEST_WITNESS]==open);before=count;
 KalayTolbiDocks_ManifestWitness();assert(count==before+1&&!depth);
 assert(flags[FLAG_KALAY_DOCKS_TICKET_HANDED_OVER]==handed);
 memset(flags,0,sizeof(flags));flags[FLAG_KALAY_COLOSSO_TOUR_LEFT]=left;flags[FLAG_KALAY_DOCKS_TICKET_BOUGHT]=bought;flags[FLAG_KALAY_DOCKS_TICKET_HANDED_OVER]=handed;
 KalayTolbiDocks_ManifestLedger();assert(!depth&&flags[FLAG_WEYARD_DOCK_MANIFEST_WORKER]==open&&!flags[FLAG_WEYARD_DOCK_MANIFEST_WITNESS]);assert(KalayTolbiDocks_ManifestReady()==!required);assert(flags[FLAG_KALAY_DOCKS_TICKET_HANDED_OVER]==handed);
}
/* Earned relief docket gate is independent of every optional Aja flag. */
for(int bits=0;bits<256;bits++){
 memset(flags,0,sizeof(flags));count=depth=0;
 int left=bits&1, bought=(bits>>1)&1, handed=(bits>>2)&1, over=(bits>>3)&1;
 int cleared=(bits>>4)&1, filed=(bits>>5)&1, witnessed=(bits>>6)&1, released=(bits>>7)&1;
 flags[FLAG_KALAY_COLOSSO_TOUR_LEFT]=left; flags[FLAG_KALAY_DOCKS_TICKET_BOUGHT]=bought;
 flags[FLAG_KALAY_DOCKS_TICKET_HANDED_OVER]=handed; flags[FLAG_COLOSSO_OVER]=over;
 flags[FLAG_WEYARD_ALTIN_SUPPLY_CLEARED]=cleared; flags[FLAG_WEYARD_ALTIN_SUPPLY_FILED]=filed;
 flags[FLAG_WEYARD_DOCK_MANIFEST_WORKER]=1;flags[FLAG_WEYARD_DOCK_MANIFEST_WITNESS]=witnessed;flags[FLAG_WEYARD_DOCK_CARGO_RELEASE]=released;
 int new_gate=bought&&!handed&&!over&&cleared&&!filed;
 int old_gate=left&&bought&&!handed&&(!witnessed||!released);
 assert(!!KalayTolbiDocks_ManifestReady()==!(new_gate||old_gate));
 if(new_gate)assert(last==MsgWeyardDockAltinDocketRequired);
 assert(flags[FLAG_WEYARD_ALTIN_SUPPLY_FILED]==filed);
}
/* Lamakan check is independent of the docket and optional refusal stays optional. */
for(int bits=0;bits<1024;bits++){
 memset(flags,0,sizeof(flags));count=depth=0;
 int bought=bits&1,handed=(bits>>1)&1,over=(bits>>2)&1,pending=(bits>>3)&1;
 int found=(bits>>4)&1,recorded=(bits>>5)&1,chosen=(bits>>6)&1,preview=(bits>>7)&1;
 int upper=(bits>>8)&1,done=(bits>>9)&1;
 flags[FLAG_KALAY_DOCKS_TICKET_BOUGHT]=bought;flags[FLAG_KALAY_DOCKS_TICKET_HANDED_OVER]=handed;flags[FLAG_COLOSSO_OVER]=over;
 flags[FLAG_WEYARD_LAMAKAN_SURVEY_PENDING]=pending;flags[FLAG_WEYARD_LAMAKAN_SURVEY_FOUND]=found;flags[FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED]=recorded;
 flags[FLAG_WEYARD_ASH_CAVE_DETOUR]=chosen;flags[FLAG_LAMAKAN_SURVEY_PREVIEW]=preview;
 flags[FLAG_LAMAKAN_UPPER_TRACE_FOUND]=upper;flags[FLAG_LAMAKAN_UPPER_TRACE_RECORDED]=done;
 int active=bought&&!handed&&!over&&pending;
 int lower_block=active&&!recorded;
 int upper_block=active&&recorded&&(chosen||preview)&&!done;
 assert(!!KalayTolbiDocks_ManifestReady()==!(lower_block||upper_block));
 assert(count==(lower_block||upper_block));
 if(lower_block)assert(last==(found?MsgWeyardLamakanSurveyInspect:MsgWeyardLamakanSurveyHint));
 if(upper_block)assert(last==(upper?MsgWeyardLamakanUpperTraceInspect:MsgWeyardLamakanUpperTraceHint));
 assert(flags[FLAG_WEYARD_LAMAKAN_SURVEY_PENDING]==pending&&flags[FLAG_WEYARD_ASH_CAVE_DETOUR]==chosen);
 assert(flags[FLAG_KALAY_DOCKS_TICKET_HANDED_OVER]==handed);
}
return 0;}'''
        with tempfile.TemporaryDirectory() as td:
            src=Path(td)/'test.c';exe=Path(td)/'test'
            src.write_text(pre+defs+'\nenum{'+','.join(msgs)+'};\n'+body+tests)
            subprocess.run(['cc','-std=c99','-Wall','-Werror',str(src),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)
        self.assertIn("PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_DOCK_WORKER, CONDITION_ALWAYS, EVENT(KalayTolbiDocks_ManifestWorkerMind)",s)
        # Never discard the ticket or set the native handed-over flag before gate approval.
        start=s.index('static void KalayTolbiDocks_TalkToTicketTaker(void) {')
        end=s.index('static void KalayTolbiDocks_TalkToDockWorker',start)
        handler=s[start:end]
        self.assertLess(handler.index('if (ticketSlot == -1)'),handler.index('MsgWeyardDockManifestAccepted'))
        self.assertLess(handler.index('!KalayTolbiDocks_ManifestReady()'),handler.index('Inventory_Discard(ticketHolder, ticketSlot)'))
        self.assertLess(handler.index('!KalayTolbiDocks_ManifestReady()'),handler.index('GameFlag_Set(FLAG_KALAY_DOCKS_TICKET_HANDED_OVER)'))
if __name__=='__main__':unittest.main()
