#ifndef ALCHEMY_ANOTHER_VALE_H
#define ALCHEMY_ANOTHER_VALE_H

/* Another Vale: caller-owned encounter state, not part of SaveBlock.
 * No enemy HP, reward, save flag, RNG or renderer is accessed here. */
enum AnotherValePhase {
  ANOTHER_VALE_WATCHING,
  ANOTHER_VALE_BARRIER_BENDS,
  ANOTHER_VALE_SUMMON_OFFERED,
  ANOTHER_VALE_AFTERMATH,
  ANOTHER_VALE_SKIPPED
};

enum AnotherValeAction {
  ANOTHER_VALE_NO_ACTION,
  ANOTHER_VALE_ENVIRONMENT_HAZARD,
  ANOTHER_VALE_FORCE_SUMMON
};

struct AnotherValeFight {
  unsigned int barrierPressure;
  unsigned int bendThreshold;
  unsigned int summonThreshold;
  unsigned char turn;
  unsigned char turnOpen;
  unsigned char phase;
};

/* The integration supplies calibrated, ordered positive barrier thresholds.
 * The turn deadlines are fixed by the approved storyboard. */
int AnotherVale_Init(struct AnotherValeFight *fight, unsigned int bend,
                     unsigned int summon);
enum AnotherValeAction AnotherVale_BeginTurn(struct AnotherValeFight *fight);
void AnotherVale_RecordBarrierHit(struct AnotherValeFight *fight,
                                  unsigned int pressure);
void AnotherVale_EndTurn(struct AnotherValeFight *fight);
void AnotherVale_PlayerFell(struct AnotherValeFight *fight);
int AnotherVale_SummonPassedBarrier(struct AnotherValeFight *fight);
void AnotherVale_Skip(struct AnotherValeFight *fight);

#endif
