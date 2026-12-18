"""Compile the actual Wraith chooser and staging callbacks with a controlled party.

This proves scheduling, not difficulty or native battle completion.
"""
from test_pass295_continuity import ROOT, run_c


def test_wraith_round_recovery_and_move_variety():
    p = ROOT / 'games/tbs/src/battle/battle/boss_ai.c'
    text = p.read_text()
    body = text[text.index('enum WraithSlot {'):text.index('/// Menardi Atropos, independent of Wraith')]
    run_c('''#include <assert.h>
typedef int s32;typedef unsigned u32;
#define STATIC_ASSERT(x) _Static_assert(x,#x)
#define BOSS_RESERVED_BITS (0xfu|0xc0000000u)
#define BOSS_LAST_AIM_BITS (7u<<26)
#define ENEMY_ROW_VENGEFUL_WRAITH 166
#define WRAITH_AWAKENED_BIT (1u << 10)
struct Unit {u32 aiActionIndex;int hp,hpMax,psySeal,pp,attackStage;};
struct BattleAction {int slot;};
struct BossPartyView {int alive,buffed;};
static struct Unit w;static int alive,buffed,roll;
static struct Unit *BossAI_FindRow(int row){assert(row==166);return &w;}
static int BossAI_RequestSlot(struct Unit *u,struct BattleAction *a){assert(u==&w);return a->slot;}
static void BossAI_ViewParty(struct BossPartyView *v){v->alive=alive;v->buffed=buffed;}
static int Battle_RandomFar(void){return roll;}
'''+body+'''
static int pick(void){return BossAI_WraithChooseSlot(&w,1);}
static int lethal(int s){return s==WRAITH_ANNIHILATION||s==WRAITH_DEATH_SIZE;}
static void stage(int s){struct BattleAction a={s};BossAI_WraithNoteTurn(&w,&a);}
int main(void){
  unsigned other=0x84000003u;
  w=(struct Unit){other,9000,9000,0,100,0};alive=4;buffed=0;
  BossAI_WraithBeginRound();assert(pick()==WRAITH_ANNIHILATION);
  assert(pick()==WRAITH_ANNIHILATION); /* uncommitted choices are side-effect-free */
  stage(pick());
  for(roll=0;roll<256;roll++)assert(!lethal(pick()));
  BossAI_WraithBeginRound();
  unsigned seen=0;
  for(int phase=0;phase<2;phase++){
    w.hp=phase?4500:9000;
    if(phase)w.aiActionIndex|=WRAITH_AWAKENED_BIT;else w.aiActionIndex&=~WRAITH_AWAKENED_BIT;
    for(buffed=0;buffed<2;buffed++)for(roll=0;roll<256;roll++){
      int s=pick();assert(!lethal(s));seen|=1u<<s;
    }
  }
  assert(seen==((1u<<WRAITH_THUNDERSTORM)|(1u<<WRAITH_ASURA)|(1u<<WRAITH_CYCLONE_SLASH)|(1u<<WRAITH_HEALING_GUST)|(1u<<WRAITH_IMPACT)|(1u<<WRAITH_BREAK)));
  BossAI_WraithBeginRound();assert(pick()==WRAITH_DEATH_SIZE);stage(pick());
  BossAI_WraithBeginRound();assert(!lethal(pick()));
  BossAI_WraithBeginRound();assert(pick()==WRAITH_ANNIHILATION);
  w.psySeal=1;assert(pick()==WRAITH_DEATH_SIZE);stage(pick());
  BossAI_WraithBeginRound();for(roll=0;roll<256;roll++)assert(pick()==WRAITH_ASURA||pick()==WRAITH_CYCLONE_SLASH);
  BossAI_WraithBeginRound();w.psySeal=0;w.pp=17;assert(pick()==WRAITH_DEATH_SIZE);
  w.pp=100;alive=1;for(roll=0;roll<256;roll++)assert(!lethal(pick()));
  assert((w.aiActionIndex&other)==other);
  assert(BossAI_WraithChooseSlot(&w,0)==WRAITH_ASURA);
  alive=4;w.hp=9000;w.aiActionIndex|=WRAITH_DEATH_RECOVERY_BIT;buffed=1;roll=0;assert(pick()==WRAITH_BREAK);stage(pick());assert(pick()==WRAITH_THUNDERSTORM);
  BossAI_WraithBeginRound();assert(pick()==WRAITH_ANNIHILATION);
  return 0;
}''')
