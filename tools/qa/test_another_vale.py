"""Compile and execute the isolated game C module, not a Python battle model."""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / 'games/tbs'


def test_phase_and_exit_contract(tmp_path):
    source = tmp_path / 'test.c'
    source.write_text(r'''
#include <assert.h>
#include <limits.h>
#include "another_vale_phase.h"

static void deadline_route(void) {
  struct AnotherValeFight f;
  unsigned int turn;
  assert(AnotherVale_Init(&f, 20, 50));
  assert(!AnotherVale_SummonPassedBarrier(&f));
  for (turn = 1; turn <= 9; ++turn) {
    enum AnotherValeAction action = AnotherVale_BeginTurn(&f);
    assert(f.turn == turn);
    assert(AnotherVale_BeginTurn(&f) == ANOTHER_VALE_NO_ACTION);
    assert(f.turn == turn);
    if (turn < 3) {
      assert(f.phase == ANOTHER_VALE_WATCHING);
      assert(action == ANOTHER_VALE_NO_ACTION);
    } else if (turn < 6) {
      assert(f.phase == ANOTHER_VALE_BARRIER_BENDS);
      assert(action == ANOTHER_VALE_ENVIRONMENT_HAZARD);
    } else {
      assert(f.phase == ANOTHER_VALE_SUMMON_OFFERED);
      assert(action == (turn == 9 ? ANOTHER_VALE_FORCE_SUMMON :
                        ANOTHER_VALE_ENVIRONMENT_HAZARD));
    }
    AnotherVale_EndTurn(&f);
    AnotherVale_EndTurn(&f);
  }
  assert(f.turnOpen);
  assert(AnotherVale_BeginTurn(&f) == ANOTHER_VALE_NO_ACTION);
  assert(AnotherVale_SummonPassedBarrier(&f));
  assert(f.phase == ANOTHER_VALE_AFTERMATH);
  assert(!AnotherVale_SummonPassedBarrier(&f));
  assert(AnotherVale_BeginTurn(&f) == ANOTHER_VALE_NO_ACTION);
}

static void early_pressure_route(void) {
  struct AnotherValeFight f, other;
  assert(AnotherVale_Init(&f, 20, 50));
  assert(AnotherVale_Init(&other, 20, 50));
  AnotherVale_RecordBarrierHit(&f, UINT_MAX);
  assert(f.barrierPressure == 0);
  AnotherVale_BeginTurn(&f);
  AnotherVale_RecordBarrierHit(&f, 19);
  assert(f.phase == ANOTHER_VALE_WATCHING);
  AnotherVale_RecordBarrierHit(&f, 1);
  assert(f.phase == ANOTHER_VALE_BARRIER_BENDS);
  AnotherVale_RecordBarrierHit(&f, UINT_MAX);
  assert(f.phase == ANOTHER_VALE_SUMMON_OFFERED);
  assert(f.barrierPressure == 50);
  assert(other.turn == 0 && other.barrierPressure == 0);
  assert(AnotherVale_SummonPassedBarrier(&f));
  AnotherVale_RecordBarrierHit(&f, 100);
  assert(f.barrierPressure == 50 && f.phase == ANOTHER_VALE_AFTERMATH);
  assert(AnotherVale_Init(&f, 20, 50));
  assert(f.phase == ANOTHER_VALE_WATCHING && !f.turn && !f.barrierPressure);
}

static void all_exit_turns(void) {
  unsigned int turn, i;
  struct AnotherValeFight f;
  for (turn = 0; turn <= 9; ++turn) {
    assert(AnotherVale_Init(&f, 20, 50));
    for (i = 0; i < turn; ++i) {
      AnotherVale_BeginTurn(&f);
      if (i + 1 < turn) AnotherVale_EndTurn(&f);
    }
    AnotherVale_PlayerFell(&f);
    assert(f.phase == ANOTHER_VALE_AFTERMATH && !f.turnOpen);
    assert(!AnotherVale_SummonPassedBarrier(&f));
    assert(AnotherVale_BeginTurn(&f) == ANOTHER_VALE_NO_ACTION);
    assert(AnotherVale_Init(&f, 20, 50));
    for (i = 0; i < turn; ++i) {
      AnotherVale_BeginTurn(&f);
      if (i + 1 < turn) AnotherVale_EndTurn(&f);
    }
    AnotherVale_Skip(&f);
    AnotherVale_PlayerFell(&f);
    assert(f.phase == ANOTHER_VALE_SKIPPED && !f.turnOpen);
    assert(AnotherVale_BeginTurn(&f) == ANOTHER_VALE_NO_ACTION);
  }
}

int main(void) {
  struct AnotherValeFight f;
  assert(!AnotherVale_Init(&f, 0, 10));
  assert(!AnotherVale_Init(&f, 10, 10));
  assert(!AnotherVale_Init(&f, 20, 10));
  assert(AnotherVale_BeginTurn(&f) == ANOTHER_VALE_NO_ACTION);
  deadline_route();
  early_pressure_route();
  all_exit_turns();
  return 0;
}
''')
    exe = tmp_path / 'test'
    subprocess.run(['cc', '-std=c89', '-pedantic', '-Wall', '-Wextra', '-Werror',
                    '-I', str(GAME / 'include'), str(source),
                    str(GAME / 'src/battle/prologue/another_vale.c'),
                    '-o', str(exe)], check=True)
    subprocess.run([str(exe)], check=True)
