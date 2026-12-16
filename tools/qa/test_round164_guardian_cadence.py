"""Round 164: exact-source ordered-selector test, not a native battle."""
import sys
from test_pass295_continuity import ROOT, run_c
sys.path.insert(0, str(ROOT / 'tools/ashfall_devkit/battleforge'))
import battleforge as bf


def test_guardian_tables_and_fallback_slots():
    data = bf.load()
    for row, fid, hp, fallback, sequence in (
        (169, 393, 4400, 2, ['ABILITY_HEARTRENDER', 429, 'ABILITY_ATTACK', 166, 176, 429, 'ABILITY_ATTACK', 429]),
        (172, 396, 1500, 3, [106, 4, 108, 'ABILITY_ATTACK', 2, 165, 'ABILITY_ATTACK', 4]),
        (177, 409, 3600, 5, [106, 70, 127, 473, 71, 'ABILITY_ATTACK', 108, 165]),
        (178, 410, 5200, 6, [127, 31, 102, 176, 112, 165, 'ABILITY_ATTACK', 73]),
    ):
        fields = data['enemies'][row]['fields']
        assert fields['abilities'] == sequence
        assert fields['abilities'][fallback] == 'ABILITY_ATTACK'
        assert fields['hp'] == hp and fields['turns'] == 2
        assert fields['actionStrategy'] == 'ACTION_STRATEGY_IN_ORDER'
        assert data['formations'][fid]['fields']['memberIds'] == [row]
    assert not bf.allocation(data)['problems']


def test_exact_ordered_selector_retries_and_wrap():
    text = (bf.TBS/'src/battle/battle/enemy_ai.c').read_text()
    struct = text[text.index('struct BattleAIState {'):text.index('/// Chooses an enemy')]
    branch = text[text.index('  case ACTION_STRATEGY_IN_ORDER:'):text.index('  case ACTION_STRATEGY_NEXT_PICK:')]
    run_c('''#include <assert.h>
typedef int s32;typedef unsigned u32;
#define ENEMY_ID_FIRST 8
#define ENEMY_ROW_SURVEY_GOLEM 172
#define ENEMY_ROW_HEART_CAMPAIGN 169
#define ENEMY_ROW_LENS_SENTINEL 177
#define ENEMY_ROW_RITE_WARDEN 178
#define ACTION_STRATEGY_IN_ORDER 0
struct Unit {int id;};
'''+struct+'''
static u32 pick(struct Unit *unit, struct BattleAIState *selectionMemory, int retry, int failedChoices){
  u32 selection=0;
  switch(ACTION_STRATEGY_IN_ORDER){
'''+branch+'''
  }
  return selection;
}
int main(void){
  /* All actual enemy rows, cycle places, build/turn states and retry counts. */
  for(int row=0;row<183;row++)for(int slot=0;slot<8;slot++)
  for(int retry=0;retry<2;retry++)for(int fails=0;fails<18;fails++){
    struct Unit unit={ENEMY_ID_FIRST+row};
    struct BattleAIState m={1,slot,0x0abcdef};
    int fallback=row==169?2:row==172?3:row==177?5:row==178?6:-1;
    int special=retry&&fails&&fallback>=0;
    assert(pick(&unit,&m,retry,fails)==(u32)(special?fallback:slot));
    assert(m.selection==(u32)((slot+(retry&&!special))&7));
    assert(m.initialized==1&&m.remaining==0x0abcdef);
  }
  /* Every refusal pattern over two complete cycles. A rejected physical
     fallback may still be retried by the original bounded engine loop. */
  for(int i=0;i<4;i++)for(unsigned mask=0;mask<65536;mask++){
    int row=(int[]){169,172,177,178}[i];
    struct Unit unit={ENEMY_ID_FIRST+row};struct BattleAIState m={0,0,0};
    for(int turn=0;turn<16;turn++){
      assert(pick(&unit,&m,0,0)==(u32)(turn&7));
      assert(pick(&unit,&m,1,0)==(u32)(turn&7));
      if(mask&(1u<<turn)){
        assert(pick(&unit,&m,1,1)==(u32)(row==169?2:row==172?3:row==177?5:6));
        assert(pick(&unit,&m,1,2)==(u32)(row==169?2:row==172?3:row==177?5:6));
      }
      assert(m.selection==(u32)((turn+1)&7));
    }
  }
  return 0;
}''')


def test_exact_golem_committed_guard_advances_once():
    text = (bf.TBS/'src/battle/battle/enemy_ai.c').read_text()
    struct = text[text.index('struct BattleAIState {'):text.index('/// Chooses an enemy')]
    branch = text[text.index('    if (retry == 0) {\n      switch (request->command)'):text.index('    // Psynergy:')]
    run_c('''#include <assert.h>
typedef int s32;typedef unsigned u32;
#define ENEMY_ID_FIRST 8
#define ENEMY_ROW_SURVEY_GOLEM 172
#define ACTION_STRATEGY_IN_ORDER 0
#define COMMAND_DEFEND 1
#define COMMAND_TOTAL_DEFENSE 2
struct Unit {int id;};struct Request {int command;};
'''+struct+'''
static int gather(struct Unit *unit, struct BattleAIState *selectionMemory,
                  int retry, int strategy, int command) {
  unsigned selection=selectionMemory->selection;
  int *actionStrategy=&strategy;
  struct Request r={command},*request=&r;
'''+branch+'''
  return 1;
done:
  return 0;
}
int main(void){
  for(int row=0;row<183;row++)for(int slot=0;slot<8;slot++)
  for(int retry=0;retry<2;retry++)for(int strat=0;strat<2;strat++)
  for(int cmd=0;cmd<4;cmd++){
    struct Unit unit={ENEMY_ID_FIRST+row};
    struct BattleAIState m={1,slot,0x0abcdef};
    int guard=cmd==1||cmd==2;
    int advance=row==172&&!retry&&!strat&&guard;
    assert(gather(&unit,&m,retry,strat,cmd)==(retry||guard));
    assert(m.selection==(u32)((slot+advance)&7));
    assert(m.initialized==1&&m.remaining==0x0abcdef);
  }
  struct Unit unit={180};struct BattleAIState m={1,4,0};
  assert(gather(&unit,&m,0,0,1)&&m.selection==5);
  assert(!gather(&unit,&m,0,0,3)&&m.selection==5);
  return 0;
}''')
