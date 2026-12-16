"""Campaign Heart attack ordering and exact-source target branch, not native victory."""
import re
import unittest
from test_pass295_continuity import ROOT, run_c

class HeartCombat(unittest.TestCase):
    def test_campaign_aim_only(self):
        s = (ROOT/'games/tbs/src/battle/battle/boss_ai.c').read_text()
        start = s.index('  if (user->id == ENEMY_ID_FIRST + ENEMY_ROW_HEART_CAMPAIGN &&')
        branch = s[start:s.index('  // The campaign double follows', start)]
        run_c('''#include <assert.h>
#include <stddef.h>
typedef int s32;
enum {ISAAC=0, ALLY_MAX=7, ENEMY_ID_FIRST=8, ENEMY_ROW_HEART_CAMPAIGN=169,
 ABILITY_TARGET_FOES=1, ABILITY_EFFECT_ATTACK_DOWN_2=8, BOSS_AIM_STOCK=-1};
struct Unit {int id,hp,atk;};
struct Ability {int range,targetMode,effect;};
static struct Unit party[4];
static struct Unit *Unit_GetFar(int id){assert(id>=0&&id<4);return &party[id];}
static int choose(int id,int userId,int range,int targetMode,int effect,const int *unitIds,int count){
 struct Unit u={id,1,1},*user=&u;struct Ability a={range,targetMode,effect},*action=&a;int i;
''' +branch+'''
return -99;
}
int main(void){
 int ids[4]={1,2,3,0};
 for(int j=0;j<4;j++)party[j]=(struct Unit){j,100,100+j};
 for(int row=0;row<184;row++)for(int uid=0;uid<2;uid++)for(int range=1;range<5;range++)for(int mode=0;mode<2;mode++)for(int n=0;n<5;n++)for(int place=-1;place<4;place++){
  for(int j=0;j<4;j++)ids[j]=j==place?0:(j%3)+1;
  int expected=row==169&&uid&&range==1&&mode&&place>=0&&place<n?place:-99;
  assert(choose(row+8,uid?128:0,range,mode,0,ids,n)==expected);
 }
 int order[4]={2,0,3,1};
 party[0].atk=369;party[1].atk=377;party[2].atk=210;party[3].atk=250;
 assert(choose(177,128,1,1,8,order,4)==3);
 party[1].atk=280;assert(choose(177,128,1,1,8,order,4)==1);
 party[1].atk=369;assert(choose(177,128,1,1,8,order,4)==1);
 party[0].hp=0;assert(choose(177,128,1,1,8,order,4)==3);
 party[1].hp=0;assert(choose(177,128,1,1,8,order,4)==2);
 party[2].hp=party[3].hp=0;assert(choose(177,128,1,1,8,order,4)==-99);
 assert(choose(109,128,1,1,8,order,4)==-99);
 assert(choose(173,128,1,1,8,order,4)==-99);
 assert(choose(177,128,3,1,8,order,4)==-99);
 assert(choose(177,128,1,0,8,order,4)==-99);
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
enum {ENEMY_ID_FIRST=8, ENEMY_ROW_HEART_CAMPAIGN=169, ENEMY_ROW_SURVEY_GOLEM=172, ENEMY_ROW_LENS_SENTINEL=177, ENEMY_ROW_RITE_WARDEN=178};
struct Unit {int id;};
static struct Unit heart={ENEMY_ID_FIRST+ENEMY_ROW_HEART_CAMPAIGN}, *unit=&heart;
static unsigned choose(int retry,int failedChoices){unsigned selection;int sarahVault=0;
'''+src[a:b]+'''
return selection;}
int main(void){for(int k=0;k<32;k++){assert(choose(0,0)==(unsigned)(k%8));assert(choose(1,0)==(unsigned)(k%8));assert(choose(1,1)==2);assert(memory.selection==(unsigned)((k+1)%8));}return 0;}
''')
