"""Exact-source rematch targeting; preserve Vault and unrelated encounter scope."""
from test_pass295_continuity import ROOT, run_c


def test_rematch_targeting():
    s = (ROOT / 'games/tbs/src/battle/battle/boss_ai.c').read_text()
    branch = s[s.index('  // Sarah\'s rematches:'):s.index('  // Xian Aja tests')]
    run_c('''#include <assert.h>
typedef int s32;
enum {ENEMY_ID_FIRST=8, ENEMY_ROW_SARAH=135, ALLY_MAX=7,
 ABILITY_TARGET_FOES=1, ABILITY_FORMULA_MASK=15,
 ABILITY_FORMULA_ATTACK_MULTIPLIED=2, BOSS_AIM_STOCK=-1,
 ABILITY_EFFECT_ATTACK_DOWN=1, ABILITY_EFFECT_DEFENSE_DOWN=2,
 ABILITY_EFFECT_NONE=0, FLAG_DARK_SARAH_STAGE_BIT0=1,
 FLAG_DARK_SARAH_STAGE_BIT1=2};
struct Unit {int id,hp,defendLevel,attackStage,defenseStage,atk,def;};
struct Ability {int targetMode,range,flags,effect,power;};
static struct Unit party[4]; static int stage;
static int GameFlag_GetFar(int f){return stage&f;}
static struct Unit *Unit_GetFar(int i){assert(i>=0&&i<4);return &party[i];}
static int choose(int row,int userId,struct Ability a,const int *unitIds,int count){
 struct Unit u={.id=row+8},*user=&u;struct Ability *action=&a;int i;
'''+branch+'''
return -99;
}
int main(void){
 int ids[]={2,0,3,1};struct Ability a={1,1,2,1,11};
 party[0]=(struct Unit){.hp=100,.atk=300,.def=100};
 party[1]=(struct Unit){.hp=100,.atk=400,.def=200};
 party[2]=(struct Unit){.hp=100,.atk=100,.def=400};
 party[3]=(struct Unit){.hp=0,.atk=999,.def=999};
 for(stage=0;stage<4;stage++)for(int row=0;row<243;row++)
 assert(choose(row,128,a,ids,4)==(stage&&row==135?3:-99));
 stage=1;party[1].defendLevel=1;assert(choose(135,128,a,ids,4)==1);
 party[0].attackStage=-1;assert(choose(135,128,a,ids,4)==0);
 party[2].attackStage=-1;assert(choose(135,128,a,ids,4)==-99);
 a.effect=2;a.power=13;assert(choose(135,128,a,ids,4)==0);
 party[2].defenseStage=-2;assert(choose(135,128,a,ids,4)==1);
 a.effect=0;a.power=18;assert(choose(135,128,a,ids,4)==0);
 party[0].defenseStage=-3;assert(choose(135,128,a,ids,4)==1);
 party[0].defendLevel=1;assert(choose(135,128,a,ids,4)==0);
 party[2].defendLevel=1;assert(choose(135,128,a,ids,4)==-99);
 party[0].defendLevel=0;a.power=10;assert(choose(135,128,a,ids,4)==-99);
 a.power=18;a.range=3;assert(choose(135,128,a,ids,4)==-99);
 a.range=1;a.flags=1;assert(choose(135,128,a,ids,4)==-99);
 a.flags=2;a.targetMode=0;assert(choose(135,128,a,ids,4)==-99);
 a.targetMode=1;assert(choose(135,0,a,ids,4)==-99);
 assert(choose(135,128,a,ids,0)==-99);return 0;
}''')
