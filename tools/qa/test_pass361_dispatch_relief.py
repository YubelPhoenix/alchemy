"""Exercise the actual relief and handover C with engine doubles."""
import re, unittest
from test_pass295_continuity import section, run_c, SC

class DispatchRelief(unittest.TestCase):
 def test_relief_and_handover(self):
  code=section('suhalla_gate.c','static void SuhallaGate_DispatchRelief(void) {','static void SuhallaGate_RequestDressings(void) {')+section('suhalla_gate.c','static void SuhallaGate_DeliverDressings(void) {','static void SuhallaGate_TalkToWestGuardAfterAttack(void) {')
  ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+)',code)))
  run_c('''#include <assert.h>
#include <string.h>
enum{ACTOR_PARTY_LEADER,ACTOR_WEST_GUARD,ACTOR_EAST_GUARD,ITEM_HERB};
'''+ 'enum{'+','.join(ids)+'};\n'+'''
static int f[256],msg,full,adds,attempts,shown;
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int v){assert(!v&&a>=0&&a<=2);shown++;}
static int PartyInventory_Add(int i){assert(i==ITEM_HERB);attempts++;if(full)return -1;adds++;return 0;}
'''+code+'''
int main(void){
for(int sent=0;sent<2;sent++)for(int north=0;north<2;north++)for(int mask=0;mask<8;mask++){
 memset(f,0,sizeof(f));adds=attempts=shown=0;full=1;
 f[FLAG_WEYARD_GONDOWAN_DISPATCH_SENT]=sent;f[FLAG_WEYARD_GONDOWAN_WARN_NORTH]=north;
 f[FLAG_WEYARD_GATE_DRESSINGS_REQUEST]=!!(mask&1);f[FLAG_WEYARD_GATE_DRESSINGS_COLLECTED]=!!(mask&2);f[FLAG_WEYARD_GATE_DRESSINGS_DELIVERED]=!!(mask&4);
 SuhallaGate_DispatchRelief();assert(attempts==(sent&&north));assert(!adds&&!f[FLAG_WEYARD_GONDOWAN_NORTH_PARCEL]);
 if(sent&&north)assert(msg==MsgWeyardGondowanParcelFull);
 full=0;SuhallaGate_DispatchRelief();SuhallaGate_DispatchRelief();
 assert(adds==(sent&&north));assert(f[FLAG_WEYARD_GONDOWAN_NORTH_PARCEL]==(sent&&north));
 int courier=sent&&!north&&!(mask&6);assert(f[FLAG_WEYARD_GATE_COURIER_DRESSINGS]==courier);
 assert(f[FLAG_WEYARD_GATE_DRESSINGS_REQUEST]==(courier||!!(mask&1)));assert(f[FLAG_WEYARD_GATE_DRESSINGS_COLLECTED]==(courier||!!(mask&2)));assert(f[FLAG_WEYARD_GATE_DRESSINGS_DELIVERED]==!!(mask&4));
 int delivered=courier||mask==3;shown=0;SuhallaGate_DeliverDressings();assert(shown==2*delivered);if(delivered)assert(msg==(courier?MsgWeyardGondowanCourierThanks:MsgWeyardGateDressingsEastThanks));
 SuhallaGate_DeliverDressings();assert(shown==2*delivered);
}return 0;}
''')
 def test_integration_order(self):
  code=(SC/'suhalla_gate.c').read_text()
  self.assertIn('SuhallaGate_DispatchRelief();\n  SuhallaGate_RequestDressings();',code)
  self.assertIn('MsgWeyardGondowanBriefNorth : MsgWeyardGondowanBriefSouth',code)
  self.assertIn('MsgWeyardGondowanVillageAfter : MsgWeyardGateDressingsVillageAfter',(SC/'suhalla.c').read_text())
if __name__=='__main__':unittest.main()
