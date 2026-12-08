"""Exact-source chief coordination; dedicated row only, no stock RNG override otherwise."""
from test_pass295_continuity import ROOT, run_c
from test_pass457_xian_aftercare import entries,validate
import json,subprocess

def test_chief_coordination_exact_source():
    p=ROOT/'games/tbs/src/battle/battle/boss_ai.c';s=p.read_text()
    helpers=s[s.index('static s32 BossAI_AltinChiefHasCrew('):s.index('/// A boss\'s aim at foes')]
    branch=s[s.index('  // The chief joins the crew'):s.index('  // The relief ambush uses dedicated row')]
    run_c('''#include <assert.h>
typedef int s32;
enum{ENEMY_ID_FIRST=8,ENEMY_ROW_ALTIN_HIRED_THIEF=179,ENEMY_ROW_ALTIN_THIEF_CHIEF=180,ALLY_MAX=7,BOSS_AIM_STOCK=-1,BATTLE_UNIT_LIST_END=-1,BATTLE_UNIT_REMOVED=-2,ABILITY_FORMULA_MASK=15,ABILITY_FORMULA_ATTACK=1,ABILITY_FORMULA_ATTACK_MULTIPLIED=2,ABILITY_EFFECT_NONE=0,ABILITY_EFFECT_DOUBLE_BLOW_60=65,ABILITY_TARGET_FOES=1};
struct Unit {int id,hp,hpMax,defendLevel,defenseStage,sleep,stun;};
struct AbilityDefinition {int range,flags,effect,targetMode;};
static struct Unit units[132];
static struct {int enemyIds[5];}work,*gBattleWork=&work;
static struct Unit *Unit_GetFar(int i){assert(i>=0&&i<132);return &units[i];}
static struct Unit *BossAI_FindRow(int row){assert(row==180);return &units[128];}
'''+helpers+'''static int choose(int userId,struct AbilityDefinition *action,const int *unitIds,int count){struct Unit *user=Unit_GetFar(userId);
'''+branch+'''return BOSS_AIM_STOCK;}
int main(void){
 int ids[]={0,1,2,3};struct AbilityDefinition a={1,1,0,1};
 work.enemyIds[0]=128;work.enemyIds[1]=129;work.enemyIds[2]=130;work.enemyIds[3]=-1;
 units[128]=(struct Unit){.id=188,.hp=315};units[129]=(struct Unit){.id=187,.hp=0};units[130]=(struct Unit){.id=187,.hp=158};
 units[0]=(struct Unit){.hp=120,.hpMax=200};units[1]=(struct Unit){.hp=40,.hpMax=100};units[2]=(struct Unit){.hp=70,.hpMax=200};units[3]=(struct Unit){.hp=100,.hpMax=100};
 assert(choose(128,&a,ids,4)==2);a.flags=2;a.effect=65;assert(choose(128,&a,ids,4)==2);
 units[2].defendLevel=1;assert(choose(128,&a,ids,4)==1);units[1].defendLevel=1;assert(choose(128,&a,ids,4)==-1);
 units[0].defenseStage=-1;assert(choose(128,&a,ids,4)==0);
 units[130].sleep=1;assert(choose(128,&a,ids,4)==-1);units[130].sleep=0;units[130].stun=1;assert(choose(128,&a,ids,4)==-1);units[130].stun=0;
 work.enemyIds[2]=-2;assert(choose(128,&a,ids,4)==-1);work.enemyIds[2]=130;units[130].hp=0;assert(choose(128,&a,ids,4)==-1);
 units[129].hp=158;assert(choose(128,&a,ids,4)==0);units[128].sleep=1;assert(choose(128,&a,ids,4)==-1);units[128].sleep=0;
 a.effect=64;assert(choose(128,&a,ids,4)==-1);a.effect=65;a.range=2;assert(choose(128,&a,ids,4)==-1);a.range=1;a.targetMode=0;assert(choose(128,&a,ids,4)==-1);a.targetMode=1;units[128].id=189;assert(choose(128,&a,ids,4)==-1);return 0;}
''')

def test_hook_before_weighted_return_and_ledger():
    s=(ROOT/'games/tbs/src/battle/battle/targeting.c').read_text();i=s.index('  // The relief chief otherwise returns');j=s.index('    // A single-target ability',i);assert 'ENEMY_ROW_ALTIN_THIEF_CHIEF' in s[i:j] and 'return targetPositions[selected]' in s[i:j]
    p='games/tbs/text/en.po'; now=entries((ROOT/p).read_text());base=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True));key='06557';row=next(x for x in json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text())['replacements'] if x['id']==key);assert base[key]==(row['context'],row['original']);assert now[key]==(row['context'],row['revised'].replace('\n',r'\n'));validate(key,base[key][1],now[key][1])
