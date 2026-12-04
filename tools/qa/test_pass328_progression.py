"""Exact-source engine doubles for the optional preparation branch and item allocation."""
import unittest,re
from test_pass295_continuity import section,run_c,SC
class Pass328(unittest.TestCase):
 def test_flood_guard(self):
  code=section('altin_peak.c','static void AltinPeak_FightThirdWaterBeast(void) {','/// Move on AltinPeakSpritz')
  run_c('''#include <assert.h>
#include <stdint.h>
typedef intptr_t s32;
static char SceneId_AltinPeakThirdWaterBeast;
enum{FLAG_ALTIN_PEAK_PUDDLE_FROZEN,MsgWeyardAltinFloodGuard,ACTOR_PARTY_LEADER,BATTLE_TYPE_SCRIPTED,ENTRANCE_AFTER_BATTLE=99,ENCOUNTER_ZONE_SCRIPTED_MOGALL_ALTIN_LAMAKAN=53,ENCOUNTER_ZONE_ALTIN_FLOOD_GUARD=117};
static int frozen,choice,starts,ends,requests,zone,index,after,type,asked;
static int GameFlag_Get(int f){assert(f==FLAG_ALTIN_PEAK_PUDDLE_FROZEN);return frozen;}
static void Event_Start(void){starts++;}static void Event_End(void){ends++;}
static void Event_SetMessageId(int m){assert(m==MsgWeyardAltinFloodGuard);}
static void Event_OpenMessage(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v);}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v);asked++;return choice;}
static void Battle_SetType(int v){assert(v==BATTLE_TYPE_SCRIPTED);type++;}
static void Event_SetAfterBattleDestination(s32 s,int e){assert(s==(s32)&SceneId_AltinPeakThirdWaterBeast&&e==99);after++;}
static void Field_RequestBattleFromEncounterTable(int z,int i){requests++;zone=z;index=i;}
'''+code+'''
int main(void){for(frozen=0;frozen<2;frozen++)for(choice=0;choice<2;choice++){starts=ends=requests=after=type=asked=0;AltinPeak_FightThirdWaterBeast();assert(starts==ends&&asked==!frozen);int battle=frozen||!choice;assert(requests==battle&&after==battle&&type==battle);if(battle)assert(zone==(frozen?53:117)&&index==(frozen?2:0));}return 0;}
''')
 def test_item_allocation(self):
  root=SC.parents[1];t=(root/'src/game/item_table.c').read_text();ids=(root/'include/item_ids.h').read_text();self.assertIn('ITEM_SILT_BOOTS = 0x104',ids);b=t.split('// Silt Boots (previously unused 0x104).')[1].split('// Adept Ring')[0];self.assertIn('EQUIP_EFFECT_ADD_VENUS_RESIST, .amount = 10',b);self.assertIn('EQUIP_EFFECT_ADD_MERCURY_RESIST, .amount = 10',b);self.assertIn('ITEM_TYPE_BOOTS',b)
if __name__=='__main__':unittest.main()
