"""Exact-source checks for the two campaign duels; not native victory evidence."""
import unittest
from test_pass295_continuity import section, run_c, ROOT

class Duels(unittest.TestCase):
    def test_mystery_return_gate(self):
        code=section('venus_lighthouse.c','  if (GameFlag_Get(FLAG_DARK_MYSTERY_PENDING) &&\n      gSaveBlock.entrance == VENUS_LIGHTHOUSE_ENTRY_FROM_MYSTERY_BATTLE','\n}\n\n/// Lays one')
        run_c('''#include <assert.h>
enum{FLAG_DARK_MYSTERY_PENDING,FLAG_KEEP_PARTY_POSITION,VENUS_LIGHTHOUSE_ENTRY_FROM_MYSTERY_BATTLE=7};
static int flags[2],aftermath;static struct{int entrance,sequenceResult;}gSaveBlock;
static int GameFlag_Get(int f){return flags[f];}static void GameFlag_Clear(int f){flags[f]=0;}static void VenusLighthouse_MysteryLeaderAftermath(void){aftermath++;flags[0]=0;}
static void setup(void){
'''+code+'''}
int main(void){int counts[]={-1,0,1,2,999};for(int m=0;m<8;m++)for(int i=0;i<5;i++){flags[0]=m&1;flags[1]=(m>>1)&1;gSaveBlock.entrance=m&4?7:0;gSaveBlock.sequenceResult=counts[i];aftermath=0;setup();assert(aftermath==((m==5)&&counts[i]==1));assert(!flags[0]);}return 0;}
''')
    def test_restore_party_on_every_result(self):
        code= (ROOT/'games/tbs/src/overworld/overworld/sequence_manager.c').read_text(); start=code.index('  if (GameFlag_GetFar(FLAG_DARK_MYSTERY_PENDING) != 0)');code=code[start:code.index('\n  if (result == -1) {',start)]
        run_c('''#include <assert.h>
enum{GARET=1,IVAN,MIA,FLAG_DARK_MYSTERY_PENDING=0};static int pending,party;
static int GameFlag_GetFar(int f){assert(f==0);return pending;}static void GameFlag_ClearFar(int f){assert(f==0);pending=0;}static void Party_AddMember(int i){party|=1<<i;}
static void settle(int result){
'''+code+'''}
int main(void){int counts[]={-1,0,1,2,999};for(int f=0;f<2;f++)for(int i=0;i<5;i++){pending=f;party=1;settle(counts[i]);assert(party==(f?15:1));assert(pending==(f&&counts[i]==1));}return 0;}
''')
    def test_confirm_before_reset(self):
        for file,name,formation,end in [('suhalla_desert.c','HEART','FORMATION_HEART_CAMPAIGN','  GameFlag_Set(FLAG_DARK_HEART_FOUGHT);'),('venus_lighthouse.c','MYSTERY','FORMATION_MYSTERY_CAMPAIGN','  // Her bind:')]:
            body=section(file,'  oldSpecial = gSaveBlock.special;\n  oldMusic = gSaveBlock.battleMusic;\n  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SCRIPTED_MIA_MENARDI, '+('3' if name=='HEART' else '6')+');',end)
            self.assertLess(body.index('gFieldWork->encounter != '+formation),body.index('gSaveBlock.sequenceResult = 0;'))
            self.assertLess(body.index('return;'),body.index('gSaveBlock.sequenceResult = 0;'))

if __name__=='__main__':unittest.main()
