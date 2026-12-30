/// @file
/// Two of the party strike together (Ashfall; the author, 29 December 2026: "I
/// did give you permission to take stuff from other jrpgs"; Chrono Trigger's).
/// One of them has it in the Psynergy list and pays for it. It takes both their
/// turns: the other's own command for the round is given up, and the two act one
/// right after the other, when the slower of them would have. Each part is an
/// attack of its own element, so together they answer two weaknesses. Without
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

/// The round's actions are in order: whoever was called on gives up their own
/// and stands next to the one who called.
void Duo_PairUp(struct BattleAction *entries, s32 count) {
  s32 i, j, k;

  if (gBattleWork->isLink != 0)
    return;
  for (i = 0; i < count; i++) {
    const struct Duo *duo = Duo_Of(&entries[i]);
    struct BattleAction first, second;

    if (duo == 0)
      continue;
    for (j = 0; j < count; j++)
      if (entries[j].unitId >= 0 && entries[j].unitId <= ALLY_MAX && Unit_GetFar(entries[j].unitId)->id == duo->partner &&
          entries[j].command != COMMAND_NONE && !Duo_IsSecond(entries[j].command == COMMAND_PSYNERGY ? entries[j].parameter : 0))
        break;
    if (j == count || Unit_GetFar(entries[j].unitId)->hp <= 0)
      continue;
    first = entries[i];
    second = entries[j];
    second.command = COMMAND_PSYNERGY;
    second.parameter = duo->second;
    second.target = first.target;
    second.range = first.range;
    if (i < j) {
      for (k = i; k < j - 1; k++)
        entries[k] = entries[k + 1];
      entries[j - 1] = first;
      entries[j] = second;
      i--; /* what has moved up into its place has yet to be looked at */
    } else {
      for (k = j; k < i - 1; k++)
        entries[k] = entries[k + 1];
      entries[i - 1] = first;
      entries[i] = second;
    }
  }
}

/// The spells among them grow with whoever casts them.
s32 Duo_Power(struct Unit *unit, s32 abilityId, s32 power) {
  if (unit->classId == CLASS_NONE || !(Duo_IsSecond(abilityId) || (abilityId >= 154 && abilityId <= 159)))
    return power;
  return power * (unit->level + 6) / 26;
}
