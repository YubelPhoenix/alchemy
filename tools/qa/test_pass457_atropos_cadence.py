"""Compile Atropos's real chooser; scheduling is not native balance approval."""
from test_pass295_continuity import ROOT, run_c


def test_atropos_execution_budget_and_recovery():
    p = ROOT / 'games/tbs/src/battle/battle/boss_ai.c'
    text = p.read_text()
    body = text[text.index('enum AtroposSlot {'):text.index('/// Starts a round for the bosses')]
    run_c('''#include <assert.h>
typedef int s32;typedef unsigned u32;
#define STATIC_ASSERT(x) _Static_assert(x,#x)
#define BOSS_RESERVED_BITS (0xfu|0xc0000000u)
#define BOSS_LAST_AIM_BITS (7u<<26)
#define ENEMY_ROW_MENARDI_ATROPOS 167
struct Unit {u32 aiActionIndex;int hp,hpMax,psySeal,pp,attackStage;};
struct BattleAction {int slot;};
struct BossPartyView {int alive,buffed;};
static struct Unit w;static int alive,buffed,roll;
static struct Unit *BossAI_FindRow(int row){assert(row==167);return &w;}
static int BossAI_RequestSlot(struct Unit *u,struct BattleAction *a){assert(u==&w);return a->slot;}
static void BossAI_ViewParty(struct BossPartyView *v){v->alive=alive;v->buffed=buffed;}
static int Battle_RandomFar(void){return roll;}
'''+body+'''
static int pick(void){return BossAI_AtroposChooseSlot(&w,1);}
static int critical(int s){return s==ATROPOS_DEATH_SIZE||s==ATROPOS_ANNIHILATION||s==ATROPOS_SEVERE_BLOW;}
static void stage(int s){struct BattleAction a={s};BossAI_AtroposNoteTurn(&w,&a);}
static void safe_round(void){for(int late=0;late<2;late++){w.hp=late?4500:9000;for(buffed=0;buffed<2;buffed++)for(roll=0;roll<256;roll++)assert(!critical(pick()));}}
int main(void){
  unsigned other=0x84000003u;
  w=(struct Unit){other,9000,9000,0,100,0};alive=4;buffed=0;roll=0;
  BossAI_AtroposBeginRound();assert(pick()==ATROPOS_ANNIHILATION);assert(pick()==ATROPOS_ANNIHILATION);
  assert(w.aiActionIndex==other);stage(pick());safe_round();
  BossAI_AtroposBeginRound();safe_round();
  BossAI_AtroposBeginRound();roll=0;assert(pick()==ATROPOS_DEATH_SIZE);stage(pick());
  BossAI_AtroposBeginRound();safe_round();BossAI_AtroposBeginRound();
  w.hp=9000;roll=120;assert(pick()==ATROPOS_SEVERE_BLOW);stage(pick());safe_round();
  BossAI_AtroposBeginRound();safe_round();BossAI_AtroposBeginRound();
  roll=0;assert(pick()==ATROPOS_ANNIHILATION);w.psySeal=1;assert(pick()==ATROPOS_DEATH_SIZE);
  w.psySeal=0;w.pp=17;assert(pick()==ATROPOS_DEATH_SIZE);w.pp=100;
  alive=1;safe_round();alive=4;
  /* Utility and Mars slots remain reachable in recovery, not just damage fallback. */
  w.hp=9000;roll=0;stage(pick());BossAI_AtroposBeginRound();
  unsigned seen=0;for(buffed=0;buffed<2;buffed++)for(roll=0;roll<256;roll++)seen|=1u<<pick();
  assert(seen==((1u<<ATROPOS_IMPACT)|(1u<<ATROPOS_BREAK)|(1u<<ATROPOS_PYROCLASM)|(1u<<ATROPOS_SUPERNOVA)|(1u<<ATROPOS_DRAGON_DRIVER)));
  buffed=1;roll=80;assert(pick()==ATROPOS_BREAK);stage(pick());assert(pick()!=ATROPOS_BREAK);
  assert((w.aiActionIndex&other)==other);assert(BossAI_AtroposChooseSlot(&w,0)==ATROPOS_DRAGON_DRIVER);
  w.psySeal=1;for(roll=0;roll<256;roll++)assert(pick()==ATROPOS_DRAGON_DRIVER);
  return 0;
}''')
