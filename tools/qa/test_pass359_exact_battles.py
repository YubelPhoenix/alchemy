"""Scoped enemy escape policy and actual fixed formation counts."""
import re, unittest
from pathlib import Path
from test_pass295_continuity import run_c
ROOT=Path(__file__).resolve().parents[2]
class ExactBattles(unittest.TestCase):
 def test_no_flee_scope(self):
  source=(ROOT/'games/tbs/src/battle/battle/enemy_ai.c').read_text()
  policy=source.split('static s32 BattleAI_RequiresAllDefeated')[1].split('\n}\n')[0]+'\n}'
  header=(ROOT/'games/tbs/include/heart_campaign.h').read_text()
  defines='\n'.join(re.findall(r'^#define FORMATION_\w+ \d+$',header,re.M))
  run_c('''#include <assert.h>
typedef int s32;
enum{BATTLE_TYPE_SCRIPTED=3,FLAG_WEYARD_FUCHIN_APE_PENDING=1};
static struct{int battleType;}gSaveBlock;
static int pending;static int GameFlag_GetFar(int f){return pending;}
'''+defines+'\nstatic s32 BattleAI_RequiresAllDefeated'+policy+'''
int main(void){for(int mode=0;mode<6;mode++)for(int p=0;p<2;p++)for(int f=0;f<406;f++){
gSaveBlock.battleType=mode;pending=p;
assert(!!BattleAI_RequiresAllDefeated(f)==(mode==3&&((f>=397&&f<=403)||f==405||(f==138&&p))));}return 0;}
''')
  for effect in ('FLEE','CALL_ALLY','CALL_HELP'):
   self.assertIn('effect == ABILITY_EFFECT_'+effect,source)
  self.assertIn('request->command != COMMAND_ITEM &&\n        BattleAI_RequiresAllDefeated(',source)
  self.assertIn('abilityId = ABILITY_ATTACK;\n      ability = Ability_Get(abilityId);',source)
 def test_ape_and_tret_rows(self):
  s=(ROOT/'games/tbs/src/battle/formations.c').read_text().split('gFormations[] = {')[1].split('};')[0]
  rows=re.findall(r'\{(?:[^{}]|\{[^{}]*\})*\}',s)
  self.assertEqual(len(rows),412)
  for i,count in {138:1,397:2,398:2,399:2,400:3,401:3,402:3,403:2,405:3,406:3,407:3,408:1,409:1,410:1,411:3}.items():
   for field in ('minimumCounts','maximumCounts'):
    values=re.search(r'\.'+field+r' = \{([^}]+)\}',rows[i]).group(1)
    self.assertEqual(sum(map(int,values.split(','))),count,(i,field))
  self.assertIn('.memberIds = {69}',rows[138]);self.assertIn('.minimumCounts = {1}',rows[138]);self.assertIn('.maximumCounts = {1}',rows[138])
  self.assertIn('.memberIds = {45, 51}',rows[402]);self.assertIn('.minimumCounts = {2, 1}',rows[402]);self.assertIn('.maximumCounts = {2, 1}',rows[402])
  self.assertIn('.memberIds = {ENEMY_ROW_ALTIN_HIRED_THIEF, ENEMY_ROW_ALTIN_THIEF_CHIEF}',rows[411]);self.assertIn('.minimumCounts = {2, 1}',rows[411]);self.assertIn('.maximumCounts = {2, 1}',rows[411])
  src=(ROOT/'games/tbs/src/scene/fuchin_temple.c').read_text().split('static void FuchinTemple_ApeAftermath(void) {')[1].split('Event_Start();')[0]
  self.assertIn('gSaveBlock.sequenceResult == 1',src)
if __name__=='__main__':unittest.main()
