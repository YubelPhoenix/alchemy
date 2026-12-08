"""Exact-source conditional targeting: dedicated relief crew, interruptible coordination."""
from test_pass295_continuity import ROOT, run_c
from test_pass457_xian_aftercare import entries, validate
import json, subprocess


def test_crew_coordination():
    src=(ROOT/'games/tbs/src/battle/battle/boss_ai.c').read_text()
    helper=src[src.index('static s32 BossAI_AltinCrewTarget('):src.index('/// A boss\'s aim at foes')]
    branch=src[src.index('  // The relief ambush uses dedicated row'):src.index('  // Suhalla\'s Heart uses a distinct ordered ability list.')]
    run_c('''#include <assert.h>
typedef int s32;
enum{ENEMY_ID_FIRST=8,ENEMY_ROW_ALTIN_HIRED_THIEF=179,ENEMY_ROW_ALTIN_THIEF_CHIEF=180,ALLY_MAX=7,BOSS_AIM_STOCK=-1,ABILITY_FORMULA_MASK=15,ABILITY_FORMULA_ATTACK=1,ABILITY_EFFECT_NONE=0};
struct Unit {int id,hp,hpMax,defendLevel,defenseStage,sleep,stun;};
struct AbilityDefinition {int range,flags,effect;};
static struct Unit units[129],chief;
static int present=1;
static struct Unit *BossAI_FindRow(int row){assert(row==180);return present?&chief:0;}
static struct Unit *Unit_GetFar(int i){return &units[i];}
'''+helper+'''static int choose(int userId,struct AbilityDefinition *action,const int *unitIds,int count){struct Unit *user=Unit_GetFar(userId);
'''+branch+'''return BOSS_AIM_STOCK;}
int main(void){
 int ids[]={0,1,2,3};struct AbilityDefinition a={1,1,0};units[128].id=187;chief.hp=315;
 units[0]=(struct Unit){.hp=120,.hpMax=200};units[1]=(struct Unit){.hp=40,.hpMax=100};units[2]=(struct Unit){.hp=70,.hpMax=200};units[3]=(struct Unit){.hp=100,.hpMax=100};
 assert(choose(128,&a,ids,4)==2);units[2].defendLevel=1;assert(choose(128,&a,ids,4)==1);units[1].defendLevel=1;assert(choose(128,&a,ids,4)==-1);
 units[0].defenseStage=-1;assert(choose(128,&a,ids,4)==0);units[0].hp=0;assert(choose(128,&a,ids,4)==-1);
 units[1].defendLevel=0;assert(choose(128,&a,ids,4)==1);chief.hp=0;assert(choose(128,&a,ids,4)==-1);chief.hp=315;chief.sleep=1;assert(choose(128,&a,ids,4)==-1);chief.sleep=0;chief.stun=1;assert(choose(128,&a,ids,4)==-1);chief.stun=0;present=0;assert(choose(128,&a,ids,4)==-1);present=1;
 a.range=2;assert(choose(128,&a,ids,4)==-1);a.range=1;a.effect=2;assert(choose(128,&a,ids,4)==-1);a.effect=0;a.flags=2;assert(choose(128,&a,ids,4)==-1);a.flags=1;units[128].id=188;assert(choose(128,&a,ids,4)==-1);units[128].id=187;assert(choose(128,&a,ids,0)==-1);return 0;}
''')


def test_dialogue_and_scope():
    p='games/tbs/text/en.po'; now=entries((ROOT/p).read_text());base=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True));ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text())
    row=next(x for x in ledger['replacements'] if x['id']=='06722')
    assert base['06722']==(row['context'],row['original']);assert now['06722']==(row['context'],row['revised'].replace('\n',r'\n'));validate('06722',base['06722'][1],now['06722'][1])
    assert 'Guard if' in now['12896'][1] and 'Aja' not in now['12896'][1]
    e=(ROOT/'games/tbs/src/game/enemies.c').read_text().split('// Row 179:')[1].split('// Row 180:')[0]
    assert 'TARGET_STRATEGY_RANDOM' in e
