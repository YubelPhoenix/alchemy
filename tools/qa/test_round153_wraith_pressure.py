"""Exercise the actual Wraith chooser and ensure its slot costs match native data."""
import sys
from test_pass295_continuity import ROOT, run_c

sys.path.insert(0, str(ROOT / 'tools/ashfall_devkit/battleforge'))
import battleforge as bf


def test_wraith_slots_and_costs_match_native_tables():
    data = bf.load()
    row = data['enemies'][166]['fields']
    assert row['abilities'] == [190, 'ABILITY_ASURA', 232, 'ABILITY_HEALING_GUST', 178, 513, 102, 127]
    assert (row['hp'], row['turns']) == (9000, 2)      # 25 December 2026: three actions cost a level 30 party 39% a round; the Fusion Dragon costs 17%
    assert data['formations'][390]['fields']['memberIds'] == [166]
    abilities = bf.parse_array(bf.TBS/'src/game/abilities.c', 'gAbilityDefinitions')
    assert [abilities[i]['fields'].get('ppCost', 0) for i in (190,236,232,152,178,513,102,127)] == [39,0,0,14,18,0,7,5]
    assert abilities[152]['fields']['flags'] == 'ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP'
    assert abilities[152]['fields']['targetMode'] == 'ABILITY_TARGET_ALLIES'
    assert abilities[152]['fields']['element'] == 'ELEMENT_JUPITER'
    assert abilities[152]['fields']['range'] == 'ABILITY_RANGE_ALL'
    assert abilities[152]['fields']['power'] == 160
    assert abilities[434]['fields']['effect'] == 'ABILITY_EFFECT_STUN'
    assert any(434 in e['fields'].get('abilities', []) for i,e in enumerate(data['enemies']) if i != 166)
    assert 'BATTLE_ANIM_GUST | (ANIM_VARIANT_HEALING_GUST << ANIM_VARIANT_SHIFT), // Healing Gust' in (bf.TBS/'src/battle/ability_staging.c').read_text()


def test_wraith_staged_healing_budget_and_affordability():
    path = ROOT/'games/tbs/src/battle/battle/boss_ai.c'
    text = path.read_text()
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
static const int cost[8]={39,0,0,14,18,0,7,5};
static int pick(void){return BossAI_WraithChooseSlot(&w,1);}
static void stage(int s){struct BattleAction a={s};BossAI_WraithNoteTurn(&w,&a);}
int main(void){
  const unsigned other=0x84000003u;
  w=(struct Unit){other,9000,9000,0,100,0};alive=4;buffed=0;roll=150;
  BossAI_WraithBeginRound();stage(pick());
  BossAI_WraithBeginRound(); /* death recovery round */
  assert(pick()==WRAITH_CYCLONE_SLASH); /* full HP */
  w.hp=4500;w.aiActionIndex|=WRAITH_AWAKENED_BIT;roll=160;
  unsigned saved=w.aiActionIndex;
  assert(pick()==WRAITH_HEALING_GUST);assert(pick()==WRAITH_HEALING_GUST);
  assert(w.aiActionIndex==saved); /* no state on a refused/uncommitted choice */
  stage(pick());assert(pick()==WRAITH_CYCLONE_SLASH);stage(pick());
  assert(pick()==WRAITH_CYCLONE_SLASH);
  BossAI_WraithBeginRound();assert(!(w.aiActionIndex&WRAITH_HEAL_USED_BIT));
  assert(pick()==WRAITH_DEATH_SIZE);stage(pick());assert(pick()==WRAITH_HEALING_GUST);
  /* Every roll, HP phase, party status, PP threshold, and relevant memory state. */
  for(int pp=0;pp<=40;pp++)for(int phase=0;phase<2;phase++)
  for(int seal=0;seal<2;seal++)for(alive=1;alive<=4;alive++)
  for(buffed=0;buffed<2;buffed++)for(int m=0;m<16;m++)for(roll=0;roll<256;roll++){
    w.hp=phase?4500:9000;w.pp=pp;w.psySeal=seal;w.attackStage=0;
    w.aiActionIndex=other|(phase?WRAITH_AWAKENED_BIT:0)|(m&1?WRAITH_DEATH_USED_BIT:0)|(m&2?WRAITH_DEATH_RECOVERY_BIT:0)|
      (m&4?WRAITH_HEAL_USED_BIT:0)|(m&8?WRAITH_UTILITY_USED_BIT:0);
    unsigned before=w.aiActionIndex;int s=pick();assert(s>=0&&s<8);
    assert(cost[s]<=pp);if(seal)assert(cost[s]==0);
    if((m&4)||!phase||pp<14||alive==1)assert(s!=WRAITH_HEALING_GUST);
    if((m&3)||alive==1)assert(s!=WRAITH_ANNIHILATION&&s!=WRAITH_DEATH_SIZE);
    if(m&8)assert(s!=WRAITH_IMPACT&&s!=WRAITH_BREAK);
    assert(w.aiActionIndex==before);
    assert(BossAI_WraithChooseSlot(&w,0)==WRAITH_ASURA);
    stage(s);assert((w.aiActionIndex&other)==other);
  }
  /* Healing above the threshold cannot revert awakened attack selection. */
  w.hp=5000;w.hpMax=9000;w.pp=100;w.psySeal=0;alive=4;buffed=0;
  w.aiActionIndex=other|WRAITH_AWAKENED_BIT|WRAITH_DEATH_RECOVERY_BIT;
  roll=120;assert(pick()==WRAITH_THUNDERSTORM);
  roll=160;assert(pick()==WRAITH_CYCLONE_SLASH);
  BossAI_WraithBeginRound();assert(w.aiActionIndex&WRAITH_AWAKENED_BIT);
  return 0;
}''')


def test_healing_gust_dispatch_and_stationary_effect():
    src = (bf.TBS/'src/battle_anim/parts/burst_sequence.c').read_text()
    wrapper = src[src.index('void BattleAnim_RunGust('):src.index('/// The user strikes the first target five times.')]
    run_c('''#include <assert.h>
enum { BATTLE_ANIM_GUST=219, BATTLE_ANIM_RAPID_SMASH=244 };
enum { ANIM_VARIANT_BASIC, ANIM_VARIANT_STRONGER, ANIM_VARIANT_STRONGEST, ANIM_VARIANT_HEALING_GUST };
enum { BURST_SEQUENCE_GUST, BURST_SEQUENCE_GUST_DOUBLE, BURST_SEQUENCE_GUST_TRIPLE };
struct BattleAnimArgs {int kind,variant;};
static int selected;
static void BattleAnim_RunBurstSequence(struct BattleAnimArgs *args,int mode){(void)args;selected=mode;}
'''+wrapper+'''
int main(void){
  for(int kind=0;kind<2;kind++) for(int v=0;v<4;v++) {
    struct BattleAnimArgs a={kind?BATTLE_ANIM_GUST:BATTLE_ANIM_RAPID_SMASH,v};
    BattleAnim_RunGust(&a);
    assert(selected==(v==0?BURST_SEQUENCE_GUST:v==1||(kind&&v==3)?BURST_SEQUENCE_GUST_DOUBLE:BURST_SEQUENCE_GUST_TRIPLE));
  }
  return 0;
}
''')
    assert 'BATTLE_ANIM_GUST, // Gust' in (bf.TBS/'src/battle/ability_staging.c').read_text()
    assert 'if (!healing)\n      BattleCamera_Shake(8, 8);' in src
    assert 'if (!healing && gBurstSequence_Styles[mode][BURST_SEQUENCE_FLASH] == 1)' in src
    approach = src[src.index('  if (healing) {'):src.index('  // Each frame draws')]
    assert 'BattleMotion_ApproachTargetFar' not in approach.split('} else if')[0]
    hit = src[src.index('        if (healing) {'):src.index('        for (j = 0; j !=')]
    heal = hit.split('} else {')[0]
    assert 'ANIM_SHOW_DAMAGE(SE_RECOVERY)' in heal
    assert 'POSE_DAMAGE' not in heal and 'Knockback' not in heal and 'shakeFrames' not in heal
