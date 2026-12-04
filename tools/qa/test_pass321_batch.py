"""Check physical cargo evidence placement and optional character continuity."""
from pathlib import Path
import unittest
from test_pass295_continuity import SC, section, run_c
class Pass321(unittest.TestCase):
 def test_cargo_office_route(self):
  s=(SC/'kalay_tolbi_docks.c').read_text()
  self.assertNotIn('ACTOR_CARGO_LEDGER',s)
  self.assertNotIn('EXAMINE_TRIGGER(EXAMINE_SILENT), 50, CONDITION_ALWAYS, EVENT(KalayTolbiDocks_ManifestLedger)',s)
  body=section('kalay_tolbi_docks.c','static void KalayTolbiDocks_TalkToTicketSeller(void) {','/* Append the record')
  self.assertIn('if (Event_GetFlag(FLAG_KALAY_DOCKS_TICKET_BOUGHT) != 0)',body)
  self.assertLess(body.index('MsgWeyardDockTicketReissue'),body.index('MsgWeyardDockOfficeChoice'))
  self.assertIn('KalayTolbiDocks_ManifestRequired() &&',body)
  self.assertIn('!GameFlag_Get(FLAG_WEYARD_DOCK_MANIFEST_WORKER)',body)
  self.assertIn('Event_End();\n          KalayTolbiDocks_ManifestLedger();\n          return;',body)
  grid=(SC.parent/'map/map_101/map.txt').read_text().splitlines()
  self.assertEqual(grid[1+86].split()[13],'4fff')
 def test_ash_letter_callback(self):
  s=section('lalivero.c','  // The barricade letter is physical evidence;', '  // Only recall the false lead')
  run_c('''#include <assert.h>
enum{FLAG_WEYARD_ASH_CACHE_FOUND,MsgWeyardAshLetterRecall,MsgWeyardAshLetterReply,ACTOR_PARTY_LEADER,ACTOR_LALIVERO_ASH_JENNA};
static int found, count, msg; static int GameFlag_Get(int f){assert(f==FLAG_WEYARD_ASH_CACHE_FOUND);return found;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageThenWait(int a,int v,int t){assert(v==0&&t==20);assert((count==0&&a==ACTOR_PARTY_LEADER&&msg==MsgWeyardAshLetterRecall)||(count==1&&a==ACTOR_LALIVERO_ASH_JENNA&&msg==MsgWeyardAshLetterReply));count++;}
static void callback(void){
'''+s+'''\n} int main(void){callback();assert(!count);found=1;callback();assert(count==2);return 0;}''')
if __name__=='__main__':unittest.main()
