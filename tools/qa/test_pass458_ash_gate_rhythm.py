"""Suhalla row 0 only: exact-source attack budgeting and fair target preference."""
from test_pass295_continuity import ROOT, run_c
from test_pass457_xian_aftercare import entries,validate
import json,subprocess,sys
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/battleforge'))
import battleforge

def test_exact_gate_ai():
    s=(ROOT/'games/tbs/src/battle/battle/boss_ai.c').read_text()
    helpers=s[s.index('#define ASH_GATE_ROW 0'):s.index('/// Heart: immediate pressure')]
    run_c('''#include <assert.h>
typedef int s32;typedef unsigned u32;
#define STATIC_ASSERT(x) _Static_assert(x,#x)
#define BOSS_RESERVED_BITS 0xc000000fU
#define BOSS_LAST_AIM_BITS (7u<<26)
enum {BOSS_AIM_STOCK=-1,ABILITY_TARGET_FOES=1,ABILITY_FORMULA_MASK=15,ABILITY_FORMULA_ATTACK=1,ABILITY_EFFECT_NONE=0,ABILITY_EFFECT_HAUNT=5,ABILITY_EFFECT_DEFENSE_DOWN_2=6};
struct Unit {int hp,defendLevel,haunt,defenseStage,def;u32 aiActionIndex;};
struct BattleAction {int slot;};struct AbilityDefinition {int range,targetMode,flags,effect;};
static struct Unit units[4],ash;static int present=1;
static struct Unit *Unit_GetFar(int i){assert(i>=0&&i<4);return &units[i];}
static struct Unit *BossAI_FindRow(int row){assert(row==0);return present?&ash:0;}
static int BossAI_RequestSlot(struct Unit *u,struct BattleAction *a){return a->slot;}
'''+helpers+'''
int main(void){
 for(unsigned bits=0;bits<8;bits++)for(int slot=0;slot<8;slot++){
  ash.aiActionIndex=(bits<<4)|BOSS_RESERVED_BITS|BOSS_LAST_AIM_BITS;
  unsigned saved=ash.aiActionIndex;int used=(slot==0&&(bits&2))||(slot==1&&(bits&4))||((slot>=4)&&(bits&1));
  assert(BossAI_AshGateChooseSlot(&ash,slot)==(used?2:slot));assert(ash.aiActionIndex==saved);
  struct BattleAction a={slot};BossAI_AshGateNoteTurn(&ash,&a);assert(ash.aiActionIndex==(saved|BossAI_AshGateSlotBit(slot)));
  BossAI_AshGateBeginRound();assert(ash.aiActionIndex==(BOSS_RESERVED_BITS|BOSS_LAST_AIM_BITS));
 }
 struct BattleAction bad={-1};BossAI_AshGateNoteTurn(&ash,&bad);assert(!(ash.aiActionIndex&ASH_GATE_BITS));
 present=0;ash.aiActionIndex=ASH_GATE_BITS;BossAI_AshGateBeginRound();assert(ash.aiActionIndex==ASH_GATE_BITS);
 int ids[]={0,1,2,3};struct AbilityDefinition a={1,1,1,5};
 units[0]=(struct Unit){.hp=30,.haunt=1};units[1]=(struct Unit){.hp=30,.defendLevel=1,.defenseStage=-4};units[2]=(struct Unit){.hp=0,.defenseStage=-4};units[3]=(struct Unit){.hp=100,.defenseStage=-2};
 assert(BossAI_AshGateChooseTarget(&a,ids,4)==3);units[3].haunt=1;assert(BossAI_AshGateChooseTarget(&a,ids,4)==-1);
 a.effect=0;assert(BossAI_AshGateChooseTarget(&a,ids,4)==3);units[3].defenseStage=0;assert(BossAI_AshGateChooseTarget(&a,ids,4)==-1);
 units[0].defenseStage=-1;assert(BossAI_AshGateChooseTarget(&a,ids,4)==0);
 units[3].defenseStage=-2;assert(BossAI_AshGateChooseTarget(&a,ids,4)==3);units[3].defendLevel=1;assert(BossAI_AshGateChooseTarget(&a,ids,4)==0);
 // Meltdown prefers the highest intact defense, but never intentionally
 // selects a guarded, downed, or already broken target.
 a.effect=ABILITY_EFFECT_DEFENSE_DOWN_2;
 units[0]=(struct Unit){.hp=30,.def=100};
 units[1]=(struct Unit){.hp=30,.def=220};
 units[2]=(struct Unit){.hp=0,.def=999};
 units[3]=(struct Unit){.hp=100,.def=350,.defenseStage=-2};
 assert(BossAI_AshGateChooseTarget(&a,ids,4)==1);
 units[1].defendLevel=1;assert(BossAI_AshGateChooseTarget(&a,ids,4)==0);
 units[0].defenseStage=-1;assert(BossAI_AshGateChooseTarget(&a,ids,4)==-1);
 units[3].defenseStage=0;assert(BossAI_AshGateChooseTarget(&a,ids,4)==3);
 a.range=2;assert(BossAI_AshGateChooseTarget(&a,ids,4)==-1);a.range=1;a.targetMode=0;assert(BossAI_AshGateChooseTarget(&a,ids,4)==-1);return 0;
}''')

def test_formation_scope_and_slot_contract():
    d=battleforge.load(); assert [i for i,f in enumerate(d['formations']) if 0 in f['fields'].get('memberIds',[])]==[387]
    r=d['enemies'][0]['fields'];assert r['abilities']==[226,223,'ABILITY_ATTACK','ABILITY_ATTACK',52,50,53,422] and r['turns']==2 and r['targetStrategy']=='TARGET_STRATEGY_RANDOM'
    s=(ROOT/'games/tbs/src/battle/battle/boss_ai.c').read_text();assert 'if (result != 0 || request->unitId == BATTLE_UNIT_LIST_END)' in s
    assert 'else if (unit->id == ENEMY_ID_FIRST + ASH_GATE_ROW)\n    BossAI_AshGateNoteTurn(unit, request);' in s
    assert 'if (unit->id == ENEMY_ID_FIRST + ASH_GATE_ROW)\n    return BossAI_AshGateChooseSlot(unit, slot);' in s
    assert 'if (user->id == ENEMY_ID_FIRST + ASH_GATE_ROW && userId > ALLY_MAX)' in s
    from combat_data_export import table_rows
    abilities=table_rows((ROOT/'games/tbs/src/game/abilities.c').read_text(),'gAbilityDefinitions')
    assert [abilities[i][0] for i in [226,223,52,50,53,422]]==['Demon Fire','Meltdown','Eruption','Inferno','Pyroclasm','Fire Blessing']
    assert all('.range = 2' in abilities[i][1] or '.range = 3' in abilities[i][1] for i in [52,50,53,422])
    assert not battleforge.allocation(d)['problems']

def test_registered_vanilla():
    p='games/tbs/text/en.po';old=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True));new=entries((ROOT/p).read_text());r=next(x for x in json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text())['replacements'] if x['id']=='07588');assert old['07588']==(r['context'],r['original']);assert new['07588']==(r['context'],r['revised']);validate('07588',old['07588'][1],new['07588'][1])
