"""Exact-source late Hail targeting: retain the opening, other rows and attacks."""
from test_pass295_continuity import ROOT, run_c


def test_late_hail_aims_at_mia_only_while_she_can_cast():
    s = (ROOT / 'games/tbs/src/battle/battle/boss_ai.c').read_text()
    branch = s[s.index('  // Lalivero Kegare pressures'):s.index('  // The campaign double follows')]
    run_c('''#include <assert.h>
typedef int s32;
enum {ENEMY_ID_FIRST=8, ENEMY_ROW_KEGARE_CAMPAIGN=170, ALLY_MAX=7, MIA=3,
 ABILITY_TARGET_FOES=1, ELEMENT_MERCURY=1, ABILITY_FORMULA_MASK=15,
 ABILITY_FORMULA_DAMAGE=5, BOSS_AIM_STOCK=-1};
struct Unit {int id,hp,pp,psySeal; unsigned aiActionIndex;};
struct Ability {int targetMode,range,element,flags,power;};
static struct Unit party[4];
static struct Unit *Unit_GetFar(int i){assert(i>=0&&i<4);return &party[i];}
static int choose(int row,int userId,int slot,struct Ability a,const int *unitIds,int count){
 struct Unit u={.id=row+8,.aiActionIndex=(unsigned)(slot<<1)},*user=&u;
 struct Ability *action=&a;int i;
'''+branch+'''return BOSS_AIM_STOCK;}
int main(void){
 int ids[]={2,0,3,1};struct Ability a={1,3,1,5,90};
 for(int row=0;row<243;row++)for(int slot=0;slot<8;slot++)
 for(int hp=0;hp<2;hp++)for(int pp=0;pp<2;pp++)for(int seal=0;seal<2;seal++){
  party[3]=(struct Unit){.hp=hp,.pp=pp,.psySeal=seal};
  assert(choose(row,128,slot,a,ids,4)==((row==170&&slot==7&&hp&&pp&&!seal)?2:-1));
 }
 party[3]=(struct Unit){.hp=1,.pp=1};
 assert(choose(170,128,7,a,ids,2)==-1);
 assert(choose(170,0,7,a,ids,4)==-1);
 a.power=190;assert(choose(170,128,7,a,ids,4)==-1);
 a.power=90;a.range=1;assert(choose(170,128,7,a,ids,4)==-1);
 a.range=3;a.element=2;assert(choose(170,128,7,a,ids,4)==-1);
 a.element=1;a.flags=2;assert(choose(170,128,7,a,ids,4)==-1);
 a.flags=5;a.targetMode=0;assert(choose(170,128,7,a,ids,4)==-1);
 return 0;
}''')
