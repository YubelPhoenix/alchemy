"""Campaign Heart attack ordering and exact-source target branch, not native victory."""
import re
import unittest
from test_pass295_continuity import ROOT, run_c

class HeartCombat(unittest.TestCase):
    def test_campaign_aim_only(self):
        s = (ROOT/'games/tbs/src/battle/battle/boss_ai.c').read_text()
        start = s.index('  if (user->id == ENEMY_ID_FIRST + ENEMY_ROW_HEART_CAMPAIGN &&')
        branch = s[start:s.index('\n\n  if (user->id == ENEMY_ID_FIRST + ENEMY_ROW_KEGARE)', start)]
        run_c('''#include <assert.h>
#include <stddef.h>
enum {ISAAC=0, ALLY_MAX=7, ENEMY_ID_FIRST=8, ENEMY_ROW_HEART_CAMPAIGN=169};
struct Unit {int id;};
struct Ability {int range;};
static int choose(int id,int userId,int range,const int *unitIds,int count){
 struct Unit u={id},*user=&u;struct Ability a={range},*action=&a;int i;
'''+branch+'''
return -99;
}
int main(void){
 int ids[4]={1,2,3,4};
 for(int row=0;row<175;row++)for(int uid=0;uid<2;uid++)for(int range=1;range<5;range++)for(int n=0;n<5;n++)for(int place=-1;place<4;place++){
  for(int j=0;j<4;j++)ids[j]=j==place?0:j+1;
  int expected=row==169&&uid&&range==1&&place>=0&&place<n?place:-99;
  assert(choose(row+8,uid?128:0,range,ids,n)==expected);
 }
 return 0;
}
''')
    def test_native_in_order_cycle(self):
        s=(ROOT/'games/tbs/src/game/enemies.c').read_text()
        row=s[s.index('// Row 169:'):s.index('// Row 170:')]
        self.assertIn('.turns = 2,',row)
        self.assertIn('.actionStrategy = ACTION_STRATEGY_IN_ORDER,',row)
        self.assertIn('.targetStrategy = TARGET_STRATEGY_RANDOM,',row)
        abilities=re.search(r'\.abilities\s*=\s*\{([^}]+)\}',row)[1]
        slots=[x.strip() for x in abilities.split(',')]
        self.assertEqual(slots,['ABILITY_HEARTRENDER','429','ABILITY_ATTACK','166','176','429','ABILITY_ATTACK','429'])
        src=(ROOT/'games/tbs/src/battle/battle/enemy_ai.c').read_text()
        a=src.index('    selection = selectionMemory->selection;');b=src.index('    break;',a)
        run_c('''#include <assert.h>
struct State{unsigned selection:3;unsigned initialized:1;};
static struct State memory,*selectionMemory=&memory;
static unsigned choose(int retry){unsigned selection;
'''+src[a:b]+'''
return selection;}
int main(void){for(int k=0;k<32;k++){assert(choose(0)==(unsigned)(k%8));assert(choose(1)==(unsigned)(k%8));}return 0;}
''')
