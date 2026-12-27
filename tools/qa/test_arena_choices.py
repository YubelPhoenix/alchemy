"""Boss Arena release regression tests. Compile live selectors against host doubles."""
import re
import sys
from test_pass295_continuity import ROOT, run_c

sys.path.insert(0, str(ROOT / 'tools/ashfall_devkit/battleforge'))
import battleforge as bf

SRC = bf.TBS / 'src'
BOSS = (SRC / 'battle/battle/boss_ai.c').read_text()
ENEMY = (SRC / 'battle/battle/enemy_ai.c').read_text()
HEADER = (bf.TBS / 'include/heart_campaign.h').read_text()


def part(src, first, end):
    start = src.index(first)
    return src[start:src.index(end, start)]


def function(name):
    return part(BOSS, 'static ' + name, '\n}') + '\n}\n'


def test_roster():
    data = bf.load()
    abilities = bf.parse_array(SRC / 'game/abilities.c', 'gAbilityDefinitions')
    ids = {k: int(v, 0) for k, v in re.findall(r'(ABILITY_\w+)\s*=\s*(0x\w+|\d+)',
           (bf.TBS / 'include/ability_ids.h').read_text())}
    fights = re.findall(r'\{(\d+), \d+, MsgArena\w+,', (SRC / 'scene/another_vale.c').read_text())
    assert len(set(fights)) == len(fights) == 31
    rows = {}
    for number in fights:
        for row in data['formations'][int(number)]['fields']['memberIds']:
            entry = data['enemies'][row]['fields']
            moves = [ids.get(x, x) for x in entry['abilities']]
            rows[row] = moves
            assert len(moves) == 8 and len(set(moves)) == {207: 3, 213: 2}.get(row, 8), row
            for move in moves:
                action = abilities[move]['fields']
                assert action.get('ppCost', 0) <= entry.get('pp', 0), (row, move)
                assert 'ABILITY_USABLE_IN_BATTLE' in action['flags'], (row, move)
    assert len(rows) == 32
    assert rows[183][2] == rows[194][2] == 507
    assert rows[152][1] == rows[164][1] == ids['ABILITY_P_STORM_SUMMON']
    assert 'if (stage != 3)' in ENEMY
    assert rows[209][2:4] == [576, 575]
    assert rows[101][1] == rows[165][1] == 92
    assert rows[92][1::6] == [512, 88]
    assert rows[183][4] == 497 and rows[208][5] == 94
    assert rows[218][5] == 484
    assert len(set(rows[172]) & set(rows[173])) <= 4


def test_ordered_defense():
    run_c("""
#include <assert.h>
typedef unsigned u32;
enum {ACTION_STRATEGY_IN_ORDER, ACTION_STRATEGY_RANDOM_START,
      COMMAND_DEFEND, COMMAND_TOTAL_DEFENSE, COMMAND_ENEMY_ABILITY};
struct Request { int command; };
""" + part(ENEMY, 'struct BattleAIState {', '/// Chooses an enemy') + """
static int pick(struct BattleAIState *selectionMemory, int retry, int failedChoices) {
  u32 selection = 0;
  int strategyKind = ACTION_STRATEGY_IN_ORDER;
  switch (strategyKind) {
""" + part(ENEMY, '  case ACTION_STRATEGY_IN_ORDER:', '  case ACTION_STRATEGY_NEXT_PICK:') + """
  }
  struct Request next = {selection == 2 ? COMMAND_DEFEND : COMMAND_ENEMY_ABILITY};
  struct Request *request = &next;
""" + part(ENEMY, '    if (retry == 0) {\n      switch (request->command)', '    // Psynergy:') + """
done:
  return selection;
}
int main(void) {
  struct BattleAIState state = {0};
  for (int i = 0; i < 64; ++i) {
    int slot = i % 8;
    assert(pick(&state, 0, 0) == slot);
    if (slot != 2) {
      assert(pick(&state, 1, 0) == slot);
      pick(&state, 1, 1);
    }
    assert(state.selection == (unsigned)((slot + 1) % 8));
  }
}
""")


def test_special_actions():
    run_c(HEADER + """
#include <assert.h>
typedef int s32;
typedef unsigned u32;
typedef unsigned char u8;
#define STATIC_ASSERT(x) _Static_assert(x,#x)
#define BOSS_RESERVED_BITS (0xfu|0xc0000000u)
#define BOSS_LAST_AIM_BITS (7u<<26)
#define MYSTERY_ENRAGED (1u<<8)
#define BOSS_AI_ASH_JENNA 1
#define BOSS_AI_HEART 1
#define BOSS_AI_KEGARE 1
enum {ENEMY_ROW_HEART=101, ENEMY_RIFT_MYSTERY_LEADER=160, ENEMY_ID_FIRST=8, ENEMY_ASH_JENNA_VALE=92, COMMAND_ENEMY_ABILITY,
      COMMAND_PSYNERGY, COMMAND_ATTACK, ABILITY_VENGEANCE, MsgMysteryEnraged,
      MsgMysteryEnragedContinuation};
struct Unit {u32 aiActionIndex; int hp,hpMax,id,actionsPerRound,pp,psySeal,attackStage;};
struct BattleAction {int command,parameter;};
struct BossPartyView {int alive,down,haunted,pp,buffed;};
static struct BossPartyView party = {4,0,0,100,1};
static struct Unit u, partner;
static int rolls[3], pos, allies;
static int Battle_RandomFar(void) { return rolls[pos++ % 3]; }
static void BossAI_ViewParty(struct BossPartyView *view) { *view = party; }
static void BossAI_GuardSide(int *hurt,int *plain,int mode) { *hurt = allies & 1; *plain = allies & 2; }
static struct Unit *BossAI_FindRow(int row) { return row==152 ? &partner : &u; }
static int BossAI_RequestSlot(struct Unit *a, struct BattleAction *r) {return r->parameter;}
static unsigned BossAI_RememberAim(unsigned m, struct BattleAction *r) {return m;}
static int PartyJoin_TakeBrinkTurn(void) {return 0;}
static void PartyJoin_SayKeyLine(int key) {}
static void MessageArgument_ClearAllFar(void) {}
static void BossAI_MysteryAwaken(struct Unit *a) {a->aiActionIndex |= MYSTERY_ENRAGED;}
""" + part(BOSS, 'enum AshSlot', '/// Ash Jenna\'s memory')
          + part(BOSS, 'enum MysterySlot', '/// Count down tactical-move')
          + part(BOSS, 'enum KegareSlot', '/// Out of 256: how often she keeps')
          + part(BOSS, 'enum HeartSlot', 'static void BossAI_HeartBeginRound')
          + part(BOSS, 'enum GuardSlot', '/// By guard and slot')
          + part(BOSS, 'enum MothSlot', 'STATIC_ASSERT(((MOTH_LIT_BITS')
          + part(BOSS, 'enum AtroposSlot', 'static void BossAI_AtroposBeginRound')
          + part(BOSS, 'static s32 BossAI_Spread', 'static s32 BossAI_MothChooseSlot')
          + ''.join(function('void BossAI_' + n) for n in ('AshBeginRound','AshNoteTurn','MysteryNoteTurn','HeartBeginRound','HeartNoteTurn'))
          + ''.join(function('s32 BossAI_' + n + 'ChooseSlot') for n in
                    ('Ash','Mystery','RiftCommander','Guard','Moth','Atropos','Kegare','Heart')) + """
#define SEE(i, expr) do { pos = 0; int s = (expr); assert(s>=0 && s<8); seen[i] |= 1u<<s; } while(0)
int main(void) {
  unsigned seen[11] = {0};
  u.hpMax = 100;
  u.pp = 999;
  for (int stage=0; stage<4; stage++) {
    u.hp = stage & 1 ? 38 : 100;
    u.aiActionIndex = stage & 2 ? MYSTERY_SUMMON_USED : 0;
    party.buffed = stage & 2;
    for (int x=0; x<256; ++x) for (int y=0; y<256; ++y) {
      rolls[0]=x; rolls[1]=y; rolls[2]=x;
      SEE(0, BossAI_AshChooseSlot(&u,0,1));
      SEE(1, BossAI_MysteryChooseSlot(&u,0,1));
      SEE(2, BossAI_RiftCommanderChooseSlot(&u,x&7,1));
      SEE(3, BossAI_HeartChooseSlot(&u,0,1));
      SEE(4, BossAI_KegareChooseSlot(&u,0,1));
      SEE(5, BossAI_AtroposChooseSlot(&u,1));
      unsigned before = u.aiActionIndex;
      u.aiActionIndex = y & 1 ? ATROPOS_NEXT_DEATH_SIZE : ATROPOS_EXECUTION_RECOVERY;
      SEE(5, BossAI_AtroposChooseSlot(&u,1));
      u.aiActionIndex = before;
      for (allies=0; allies<4; allies++) for (int g=0;g<3;g++) {
        u.id = ENEMY_ID_FIRST + ENEMY_ROW_ACHLYS + g;
        SEE(6+g, BossAI_GuardChooseSlot(&u,1));
      }
      unsigned save = u.aiActionIndex;
      u.aiActionIndex = stage & 1 ? MOTH_LIT_BITS : 0;
      SEE(9, BossAI_MothChooseSlot(&u,1));
      u.aiActionIndex = save;
    }
  }
  for(int i=0;i<10;i++) assert(seen[i]==255);
  u.hp=50;
  u.id=ENEMY_ID_FIRST+165;
  u.aiActionIndex=0;
  partner.hpMax=200;
  partner.hp=80;
  assert(BossAI_HeartChooseSlot(&u,0,1)!=HEART_POTENT_CURE);
  partner.hp=79;
  assert(BossAI_HeartPatient(&u)==&partner);
  assert(BossAI_HeartChooseSlot(&u,0,1)==HEART_POTENT_CURE);
  struct BattleAction cure={COMMAND_PSYNERGY,HEART_POTENT_CURE};
  BossAI_HeartNoteTurn(&u,&cure);
  for(int i=0;i<3;i++){
    BossAI_HeartBeginRound();
    assert(BossAI_HeartChooseSlot(&u,0,1)!=HEART_POTENT_CURE);
  }
  BossAI_HeartBeginRound();
  u.hp=25;
  assert(BossAI_HeartPatient(&u)==&u);
  assert(BossAI_HeartChooseSlot(&u,0,1)==HEART_POTENT_CURE);
  BossAI_HeartNoteTurn(&u,&cure);
  for(int i=0;i<5;i++) BossAI_HeartBeginRound();
  assert(BossAI_HeartChooseSlot(&u,0,1)!=HEART_POTENT_CURE);
  partner.hp=0;
  assert(BossAI_HeartPatient(&u)==&u);
  u.aiActionIndex=0;
  assert(BossAI_AshChooseSlot(&u,0,1)==ASH_HEALING_AURA);
  struct BattleAction aura={COMMAND_PSYNERGY,ASH_HEALING_AURA};
  BossAI_AshNoteTurn(&u,&aura);
  BossAI_AshBeginRound();
  assert(BossAI_AshChooseSlot(&u,0,1)!=ASH_HEALING_AURA);
  u.aiActionIndex=2u << ARENA_HEAL_COUNT_SHIFT;
  assert(BossAI_KegareChooseSlot(&u,7,1)!=KEGARE_PURE_PLY);
  u.hp=50;
  u.aiActionIndex=0;
  struct BattleAction summon={COMMAND_ENEMY_ABILITY,MYSTERY_P_STORM};
  assert(BossAI_MysteryChooseSlot(&u,0,0)==MYSTERY_RANSNETZ);
  assert(BossAI_MysteryChooseSlot(&u,0,1)==MYSTERY_P_STORM);
  assert(BossAI_RiftCommanderChooseSlot(&u,0,1)==MYSTERY_P_STORM);
  BossAI_MysteryNoteTurn(&u,&summon);
  for(int i=0;i<256;i++){
    rolls[0]=rolls[1]=rolls[2]=i;
    assert(BossAI_MysteryChooseSlot(&u,0,1)!=MYSTERY_P_STORM);
    assert(BossAI_RiftCommanderChooseSlot(&u,i%8,1)!=MYSTERY_P_STORM);
  }
  rolls[0]=rolls[1]=rolls[2]=0;
  u.aiActionIndex=0;
  struct BattleAction kill={COMMAND_ENEMY_ABILITY,ASH_ANNIHILATION};
  BossAI_AshNoteTurn(&u,&kill);
  assert(BossAI_AshChooseSlot(&u,0,1)!=ASH_ANNIHILATION);
  BossAI_AshBeginRound();
  assert(BossAI_AshChooseSlot(&u,0,1)!=ASH_ANNIHILATION);
  BossAI_AshBeginRound();
  assert(BossAI_AshChooseSlot(&u,0,1)==ASH_ANNIHILATION);
}
""")


def test_veyra_recovery():
    abilities = bf.parse_array(SRC / 'game/abilities.c', 'gAbilityDefinitions')
    assert abilities[497]['comment'].strip() == 'Recovery'
    assert bf.load()['enemies'][200]['fields']['abilities'][6] == 452
    run_c(HEADER + """
#include <assert.h>
enum { ENEMY_ID_FIRST=1000, COMMAND_ENEMY_ABILITY=5 };
struct TestUnit {int id, hp, hpMax; unsigned aiActionIndex;};
static int choose(struct TestUnit *unit, int selection) {
  int abilityId = 452;
""" + part(ENEMY, '  // Veyra can trade', "  // Corvus's relief") + """
  return abilityId;
}
int main(void) {
  struct TestUnit v = {1200,400,1000,13}, *unit = &v;
  struct Action {int command, parameter;} action = {5,497}, *request = &action;
  assert(choose(unit,6)==452);
  v.hp--;
  for(int i=0;i<8;i++) assert(choose(unit,i)==(i==6?497:452));
""" + part(BOSS, '  if (((unit->id == ENEMY_ID_FIRST + ARENA_VEYRA_ROW', '  if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_LAMP_MOTH)') + """
  assert(choose(unit,6)==452 && (v.aiActionIndex & 15)==13);
}
""")


def test_last_arena_win():
    scene = (SRC / 'scene/another_vale.c').read_text()
    assert scene.count('Arena_Result(line, finished);') == 2
    assert 'if (won) finished = Arena_RecordVictory(pending - 1);' in scene
    run_c("""
#include <assert.h>
#include <string.h>
typedef int s32;
enum {ARENA_FIGHTS=31};
static unsigned char ARENA_BEATEN[ARENA_FIGHTS];
""" + part(scene, 'static s32 Arena_RecordVictory', 'static void Arena_Result') + """
int main(void) {
  for(int last=0;last<ARENA_FIGHTS;last++) {
    memset(ARENA_BEATEN,0,sizeof ARENA_BEATEN);
    for(int i=0;i<ARENA_FIGHTS;i++) if(i!=last) {
      assert(!Arena_RecordVictory(i));
      assert(!Arena_RecordVictory(i));
    }
    assert(Arena_RecordVictory(last));
    assert(!Arena_RecordVictory(last));
  }
}
""")
