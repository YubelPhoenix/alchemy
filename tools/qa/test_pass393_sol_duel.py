"""Sol Sanctum candidate: one-shot exact victory and isolated Menardi tactics."""
import unittest
from pathlib import Path
from test_pass295_continuity import section, run_c
ROOT=Path(__file__).resolve().parents[2]

class SolDuel(unittest.TestCase):
    def test_return_exact_count(self):
        s=section('sol_sanctum_luna_sol_rooms.c','  // Consume the armed duel return once.', '  // The arrival after the Wise One')
        run_c('''#include <assert.h>
enum {FLAG_WEYARD_SANCTUM_DUEL_PENDING,FLAG_DARK_MENARDI_DUEL_DONE,FLAG_KEEP_PARTY_POSITION,SOL_SANCTUM_LUNA_SOL_ROOMS_AFTER_DUEL=9};
static int f[3],calls;
static struct {int entrance,sequenceResult;} gSaveBlock;
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Clear(int x){f[x]=0;}
static void SolSanctumLunaSolRooms_MenardiDuelEnds(void){calls++;f[1]=1;}
static void resolve(void){
'''+s+'''}
int main(void){for(int bits=0;bits<8;bits++)for(int entry=0;entry<12;entry++)for(int result=-1;result<5;result++){
 for(int i=0;i<3;i++){f[i]=!!(bits&(1<<i));}calls=0;gSaveBlock.entrance=entry;gSaveBlock.sequenceResult=result;
 int award=f[0]&&!f[1]&&!f[2]&&entry==9&&result==1,done=f[1];
 resolve();assert(!f[0]&&calls==award&&f[1]==(done||award));
 resolve();assert(calls==award);
}return 0;}
''')
    def test_request_and_defeat_scope(self):
        s=section('sol_sanctum_luna_sol_rooms.c','static void SolSanctumLunaSolRooms_MenardiDuelBegins(void) {','static void SolSanctumLunaSolRooms_MenardiDuelEnds(void) {')
        self.assertIn('if (gFieldWork->encounter || GameFlag_Get(FLAG_LINK_BATTLE)) return;',s)
        self.assertIn('Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SCRIPTED_VALE_VAULT, 7);',s)
        self.assertIn('if (gFieldWork->encounter == 6) {\n    gSaveBlock.sequenceResult = 0;\n    GameFlag_Set(FLAG_WEYARD_SANCTUM_DUEL_PENDING);',s)
        r=(ROOT/'games/tbs/src/overworld/overworld/sequence_manager.c').read_text()
        self.assertIn('GameFlag_ClearFar(FLAG_WEYARD_SANCTUM_DUEL_PENDING);',r.split('if (result == -1) {',1)[1].split('sceneId = gSaveBlock.defeatScene;',1)[0])
    def test_tactics_scope(self):
        s=(ROOT/'games/tbs/src/game/enemies.c').read_text().split('    // Menardi\n',1)[1].split('    // Lizard Man',1)[0]
        for part in ['.hp = 145,','.def = 13,','.turns = 1,','.actionStrategy = ACTION_STRATEGY_IN_ORDER,','.abilities = {ABILITY_ATTACK, 45, 2, ABILITY_ATTACK, 48, 2, 45, ABILITY_ATTACK}']:
            self.assertIn(part,s)
        z=(ROOT/'games/tbs/src/overworld/encounter_zones.c').read_text()
        self.assertIn('.enemies = {1, 2, 3, 4, 5, 29, 28, 6}',z)
        f=(ROOT/'games/tbs/src/battle/formations.c').read_text()
        self.assertEqual(f.count('.memberIds = {118}'),1)

if __name__=='__main__':unittest.main()
