#include "another_vale_phase.h"

#define BEND_TURN 3
#define OFFER_TURN 6
#define FORCE_TURN 9

static int IsFighting(const struct AnotherValeFight *fight) {
  return fight->phase < ANOTHER_VALE_AFTERMATH;
}

static void AdvancePhase(struct AnotherValeFight *fight) {
  if (!IsFighting(fight))
    return;
  if (fight->turn >= OFFER_TURN ||
      fight->barrierPressure >= fight->summonThreshold) {
    fight->phase = ANOTHER_VALE_SUMMON_OFFERED;
  } else if (fight->turn >= BEND_TURN ||
             fight->barrierPressure >= fight->bendThreshold) {
    fight->phase = ANOTHER_VALE_BARRIER_BENDS;
  }
}

int AnotherVale_Init(struct AnotherValeFight *fight, unsigned int bend,
                     unsigned int summon) {
  /* Invalid configurations cannot open a playable encounter. */
  fight->barrierPressure = 0;
  fight->bendThreshold = bend;
  fight->summonThreshold = summon;
  fight->turn = 0;
  fight->turnOpen = 0;
  fight->phase = ANOTHER_VALE_SKIPPED;
  if (bend == 0 || summon <= bend)
    return 0;
  fight->phase = ANOTHER_VALE_WATCHING;
  return 1;
}

enum AnotherValeAction AnotherVale_BeginTurn(struct AnotherValeFight *fight) {
  if (!IsFighting(fight) || fight->turnOpen || fight->turn >= FORCE_TURN)
    return ANOTHER_VALE_NO_ACTION;
  ++fight->turn;
  fight->turnOpen = 1;
  AdvancePhase(fight);
  /* On turn nine the scripted summon takes priority over another hazard.
   * The caller plays it and reports barrier passage, not enemy defeat. */
  if (fight->turn == FORCE_TURN)
    return ANOTHER_VALE_FORCE_SUMMON;
  if (fight->phase >= ANOTHER_VALE_BARRIER_BENDS)
    return ANOTHER_VALE_ENVIRONMENT_HAZARD;
  return ANOTHER_VALE_NO_ACTION;
}

void AnotherVale_RecordBarrierHit(struct AnotherValeFight *fight,
                                  unsigned int pressure) {
  unsigned int remaining;
  if (!IsFighting(fight) || !fight->turnOpen)
    return;
  /* Saturate before adding, including unusually large summon damage. */
  remaining = fight->summonThreshold - fight->barrierPressure;
  if (pressure >= remaining)
    fight->barrierPressure = fight->summonThreshold;
  else
    fight->barrierPressure += pressure;
  AdvancePhase(fight);
}

void AnotherVale_EndTurn(struct AnotherValeFight *fight) {
  /* Keep the forced summon pending until its animation resolves, HP reaches
   * zero, or the player skips. Duplicate end-turn notifications are safe. */
  if (IsFighting(fight) && fight->turn != FORCE_TURN)
    fight->turnOpen = 0;
}

void AnotherVale_PlayerFell(struct AnotherValeFight *fight) {
  if (IsFighting(fight)) {
    fight->phase = ANOTHER_VALE_AFTERMATH;
    fight->turnOpen = 0;
  }
}

int AnotherVale_SummonPassedBarrier(struct AnotherValeFight *fight) {
  if (fight->phase != ANOTHER_VALE_SUMMON_OFFERED || !fight->turnOpen)
    return 0;
  fight->phase = ANOTHER_VALE_AFTERMATH;
  fight->turnOpen = 0;
  return 1;
}

void AnotherVale_Skip(struct AnotherValeFight *fight) {
  fight->phase = ANOTHER_VALE_SKIPPED;
  fight->turnOpen = 0;
}
