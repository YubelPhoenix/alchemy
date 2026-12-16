"""Experimental E1 authorization and dock configuration; host tests, not native voyage."""
from pathlib import Path
import subprocess, tempfile, re, unittest
from test_pass295_continuity import ROOT, run_c, section

class NavalCampaignDraft(unittest.TestCase):
    def test_exact_authorization_choices(self):
        code=section('lalivero.c','static void Lalivero_OfferCoastalReliefBoat(s32 actor) {','\n#endif')
        run_c('''#include <assert.h>
#include <string.h>
typedef int s32;
enum {FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED,FLAG_IODEM_FAREWELL_SEEN,FLAG_ASHFALL_NAVAL_TRIAL,FLAG_ASHFALL_NAVAL_OWNED,FLAG_COLOSSO_OVER,FLAG_LALIVERO_WOUNDED_SOLDIERS_SEEN};
enum {ACTOR_EAST_SOLDIER=9,ACTOR_PARTY_LEADER=0};
enum {MsgWeyardCoastalReliefOwned=10,MsgWeyardCoastalReliefDirections,MsgWeyardCoastalReliefBoat,MsgWeyardCoastalReliefOffer,MsgWeyardCoastalReliefDecline};
static int flags[6],answer,m,n,logbuf[4],sets,asks;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){assert(f==FLAG_ASHFALL_NAVAL_TRIAL);sets++;flags[f]=1;}
static void Lalivero_OrderSay(int actor,int msg){assert(actor==ACTOR_EAST_SOLDIER&&n<4);logbuf[n++]=msg;}
static void Event_SetMessageId(int msg){m=msg;}
static void FieldMessage_ShowAtActor(int actor,int opt){assert(actor==ACTOR_EAST_SOLDIER&&!opt&&m==MsgWeyardCoastalReliefOffer);}
static int Event_AskYesNoWithActorAnimation(int actor,int opt){assert(actor==ACTOR_PARTY_LEADER&&!opt);asks++;return answer;}
'''+code+'''
int main(void){
for(int mask=0;mask<64;mask++)for(int choice=0;choice<2;choice++){
  for(int i=0;i<6;i++)flags[i]=(mask>>i)&1;
  int before[6];memcpy(before,flags,sizeof flags);n=sets=asks=0;answer=choice;
  Lalivero_OfferCoastalReliefBoat(ACTOR_EAST_SOLDIER);
  int ready=before[4]&&before[5]&&(!before[0]||before[1]);
  int offer=ready&&!before[2]&&!before[3];
  assert(sets==(offer&&!choice));assert(asks==offer);
  assert(flags[2]==(before[2]||(offer&&!choice)));
  assert(flags[0]==before[0]&&flags[1]==before[1]&&flags[3]==before[3]&&flags[4]==before[4]&&flags[5]==before[5]);
  if(!ready){assert(n==0);}
  else if(before[3]){assert(n==1&&logbuf[0]==MsgWeyardCoastalReliefOwned);}
  else if(before[2]){assert(n==1&&logbuf[0]==MsgWeyardCoastalReliefDirections);}
  else{assert(n==2&&logbuf[0]==MsgWeyardCoastalReliefBoat&&logbuf[1]==(choice?MsgWeyardCoastalReliefDecline:MsgWeyardCoastalReliefDirections));}
}
return 0;}
''')
    def test_configuration_preserves_old_fixture(self):
        c=r'''
#include <assert.h>
#include "flags.h"
#define ASHFALL_NAVAL_PILOT 1
#define ASHFALL_NAVAL_EASTERN 1
#define ASHFALL_EXTENDED_WORLD 1
#define FACING_EAST 0
#define FACING_SOUTH 0x4000
#define FACING_WEST 0x8000
#define FACING_NORTH 0xc000
#define WORLD_MAP_FROM_LALIVERO_WEST 59
#define WORLD_MAP_FROM_LALIVERO_EAST 30
#define WORLD_MAP_FROM_PORT_VEYLAN 105
static int east;
static int GameFlag_GetFar(int n){assert(n==FLAG_ASHFALL_NAVAL_EAST_DOCK||n==FLAG_ASHFALL_NAVAL_BEACH);return n==FLAG_ASHFALL_NAVAL_EAST_DOCK?east:0;}
static int GameFlag_GetByteFar(int n){(void)n;return 0;}
#include "ashfall_naval_pilot.h"
int main(void){
#if ASHFALL_NAVAL_CAMPAIGN_DRAFT
assert(NAVAL_PILOT_LAND_X==6192&&NAVAL_PILOT_LAND_Z==3000);
assert(NAVAL_PILOT_WATER_X==6216&&NAVAL_PILOT_WATER_Z==3000);
assert(NAVAL_PILOT_VALID_ENTRANCE(30)&&!NAVAL_PILOT_VALID_ENTRANCE(59));
assert(NAVAL_PILOT_DX==24&&NAVAL_PILOT_DZ==0&&NAVAL_PILOT_DOCK_HEADING==FACING_EAST);
#else
assert(NAVAL_PILOT_LAND_X==6008&&NAVAL_PILOT_LAND_Z==2792);
assert(NAVAL_PILOT_WATER_X==6008&&NAVAL_PILOT_WATER_Z==2768);
assert(NAVAL_PILOT_VALID_ENTRANCE(59)&&!NAVAL_PILOT_VALID_ENTRANCE(30));
assert(NAVAL_PILOT_DX==0&&NAVAL_PILOT_DZ==-24&&NAVAL_PILOT_DOCK_HEADING==FACING_NORTH);
#endif
assert(NAVAL_PILOT_VALID_ENTRANCE(105));east=1;
assert(NAVAL_PILOT_LAND_X==7912&&NAVAL_PILOT_LAND_Z==3928);
assert(NAVAL_PILOT_WATER_X==7888&&NAVAL_PILOT_WATER_Z==3928);
assert(NAVAL_PILOT_DX==-24&&NAVAL_PILOT_DZ==0&&NAVAL_PILOT_DOCK_HEADING==FACING_WEST);
return 0;}
'''
        inc=ROOT/'games/tbs/include'
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/'check.c'; exe=Path(d)/'check';src.write_text(c)
            for enabled in (0,1):
                subprocess.run(['cc','-std=c99','-Wall','-Werror','-I',str(inc),f'-DASHFALL_NAVAL_CAMPAIGN_DRAFT={enabled}',str(src),'-o',str(exe)],check=True)
                subprocess.run([str(exe)],check=True)
        r=subprocess.run(['cc','-E','-x','c','-I',str(inc),'-DASHFALL_NAVAL_CAMPAIGN_DRAFT=1','-DASHFALL_NAVAL_EASTERN=0','-'],input='#include "ashfall_naval_pilot.h"\n',text=True,capture_output=True)
        self.assertNotEqual(r.returncode,0)
        self.assertIn('Campaign naval draft requires',r.stderr)
    def test_authorized_exit_preserves_ending_redirect(self):
        code=section('lalivero.c','static void Lalivero_TurnBackToTheShip(void) {','/// What the party can talk to')
        run_c('''#include <assert.h>
#define ASHFALL_NAVAL_CAMPAIGN_DRAFT 1
enum {FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED,FLAG_IODEM_FAREWELL_SEEN,FLAG_ASHFALL_NAVAL_TRIAL};
enum {MsgLaliveroWhereGoingArentWeTaking,ACTOR_GARET,ACTOR_PARTY_LEADER};
static int mask,starts,ends,walks,messages;
static int GameFlag_Get(int f){return (mask>>f)&1;}
static void Event_Start(void){starts++;}
static void Event_SetMessageId(int m){assert(m==MsgLaliveroWhereGoingArentWeTaking);}
static void Event_ShowMessage(int a,int f){assert(a==ACTOR_GARET&&!f);messages++;}
static void Actor_WalkByAndWait(int a,int x,int z){assert(a==ACTOR_PARTY_LEADER&&x==0&&z==-16);walks++;}
static void Event_End(void){ends++;}
'''+code+'''
int main(void){for(mask=0;mask<8;mask++){starts=ends=walks=messages=0;Lalivero_TurnBackToTheShip();assert(starts==(mask!=7)&&starts==ends&&starts==walks&&starts==messages);}return 0;}
''')
        src=(ROOT/'games/tbs/src/scene/lalivero.c').read_text()
        after=src.split('struct Trigger gLaliveroTriggersAfterLighthouse[] = {',1)[1].split('};',1)[0]
        self.assertIn('#if ASHFALL_NAVAL_CAMPAIGN_DRAFT\n    { TRIGGER_EXIT, 20, IF_FLAG_SET(FLAG_ASHFALL_NAVAL_TRIAL), LALIVERO_TO_WORLD_MAP_EAST },\n#endif',after)
        self.assertIn('{ TRIGGER_STEP, 51, CONDITION_ALWAYS, EVENT(Lalivero_TurnBackToTheShip) }',after)
        self.assertNotIn('LALIVERO_TO_WORLD_MAP_WEST',after)

    def test_separate_ending_and_acquisition(self):
        hook=section('lalivero.c','static void Lalivero_OfferCoastalReliefBoat(s32 actor) {','\n#endif')
        self.assertEqual(re.findall(r'GameFlag_Set\(([^)]+)\)',hook),['FLAG_ASHFALL_NAVAL_TRIAL'])
        body=section('lalivero.c','static void Lalivero_EastSoldierAfterVenus(void) {','static void Lalivero_ResidentAfterVenus')
        self.assertIn('#if ASHFALL_NAVAL_CAMPAIGN_DRAFT\n  Lalivero_OfferCoastalReliefBoat(ACTOR_EAST_SOLDIER);\n#endif\n  Event_End();',body)
        self.assertIn('Lalivero_OfferCoastalReliefBoat(ACTOR_WHARF_GUARD);', (ROOT/'games/tbs/src/scene/lalivero.c').read_text())
        for path in ['games/tbs/src/scene/lemurian_ship.c','games/tbs/src/scene/lalivero_interiors.c']:
            self.assertEqual((ROOT/path).read_bytes(),subprocess.check_output(['git','show','HEAD:'+path],cwd=ROOT))
        pilot=(ROOT/'games/tbs/src/field/field/naval_pilot.inc').read_text()
        self.assertIn('NavalPilot_Near(actor, NAVAL_MAIN_LAND_X, NAVAL_MAIN_LAND_Z, 2)',pilot)
        # Both registered moorings now use a collision-checked capture zone.
        self.assertIn('NavalPilot_CanApproachBerth(actor, NAVAL_MAIN_WATER_X, NAVAL_MAIN_WATER_Z)',pilot)
        self.assertIn('NavalPilot_CanApproachBerth(actor, 7888, 3928)',pilot)
        self.assertIn('landingDock >= 0 &&',pilot)
        self.assertIn('NavalPilot_Near(actor, NAVAL_PILOT_WATER_X, NAVAL_PILOT_WATER_Z, 4)',pilot)  # legacy fixtures unchanged
        self.assertLess(pilot.index('NavalPilot_EnsureHull() != NULL'),pilot.index('GameFlag_SetFar(FLAG_ASHFALL_NAVAL_OWNED)'))

if __name__=='__main__':unittest.main()
