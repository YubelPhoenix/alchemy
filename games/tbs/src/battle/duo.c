/// @file
/// Two of the party strike together (Ashfall; the author, 29 December 2026: "I
/// did give you permission to take stuff from other jrpgs"; Chrono Trigger's).
/// One of them has it in the Psynergy list and pays for it, and gives up a turn
/// for it. The other joins in right after and still does what they were told to
/// this round (the author, 30 December 2026: "it takes a way isaac turns. thats
/// actually annoying"), so what they add is about three fifths of a spell. Each
/// part is an attack of its own element: together they answer two weaknesses. Without
/// the other, who may be down or have been made to join someone else, only the
/// first part comes. In the ROM tail.
#include "battle_internal.h"

struct Duo {
  u8 first, second;     ///< abilities
  u8 leader, partner;   ///< units
};
static const struct Duo sDuos[] = {
    {154, 197, ISAAC, GARET}, {155, 198, ISAAC, MIA}, {156, 199, GARET, IVAN},
    {157, 200, MIA, IVAN},    {158, 201, MIA, GARET}, {159, 202, IVAN, ISAAC},
};
#define DUOS ((s32)(sizeof(sDuos) / sizeof(sDuos[0])))

static const struct Duo *Duo_Of(struct BattleAction *entry) {
  s32 i;

  if (entry->unitId < 0 || entry->unitId > ALLY_MAX || entry->command != COMMAND_PSYNERGY)
    return 0;
  for (i = 0; i < DUOS; i++)
    if (entry->parameter == sDuos[i].first && Unit_GetFar(entry->unitId)->id == sDuos[i].leader)
      return &sDuos[i];
  return 0;
}

/// Whether an ability is the second part of one of these.
s32 Duo_IsSecond(s32 abilityId) { return abilityId >= 197 && abilityId <= 202; }

/// The round's actions are in order: right behind whoever calls, the other's part
/// is put in, one a round for each hero. Returns how many actions there are now.
s32 Duo_PairUp(struct BattleAction *entries, s32 count) {
  s32 i, k, joined = 0;

  if (gBattleWork->isLink != 0)
    return count;
  for (i = 0; i < count && count < BATTLE_ACTION_CAPACITY - 1; i++) {
    const struct Duo *duo = Duo_Of(&entries[i]);
    struct Unit *partner;
    s32 unitId;

    if (duo == 0)
      continue;
    for (unitId = 0; unitId <= ALLY_MAX; unitId++) {
      for (k = 0; k < count; k++)
        if (entries[k].unitId == unitId && entries[k].command != COMMAND_NONE)
          break;
      if (k < count && Unit_GetFar(unitId)->id == duo->partner)
        break;
    }
    if (unitId > ALLY_MAX || (joined & (1 << unitId)))
      continue;
    partner = Unit_GetFar(unitId);
    if (partner->hp <= 0 || partner->sleep != 0 || partner->stun != 0)
      continue;
    joined |= 1 << unitId;
    for (k = count; k > i + 1; k--)
      entries[k] = entries[k - 1];
    count++;
    i++;
    entries[i] = entries[i - 1];
    entries[i].unitId = unitId;
    entries[i].parameter = duo->second;
  }
  return count;
}

/// The spells among them grow with whoever casts them.
s32 Duo_Power(struct Unit *unit, s32 abilityId, s32 power) {
  if (unit->classId == CLASS_NONE || !(Duo_IsSecond(abilityId) || (abilityId >= 154 && abilityId <= 159)))
    return power;
  return power * (unit->level + 6) / 26;
}
