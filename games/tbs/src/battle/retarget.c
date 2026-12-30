/// @file
/// A turn isn't wasted on a foe who has already fallen (Ashfall; asked for by
/// a player, and by the author, 30 December 2026). As the turn of one of the
/// party begins, before its targets are listed and before anything is paid, an
/// aim at a place where nobody stands is moved to the nearest foe who does.
/// Everything after that is the engine's own: the range is counted from the new
/// place, with its usual falloff, and the PP, the Djinni, the item or the
/// standby Djinn are spent once, where they always are.
///
/// Only the aim of the party's abilities against foes is moved. Healing, revival
/// and the rest are aimed at the party's own side. Enemies choose at their own
/// turn among those who stand, so they never need it. A link battle keeps the
/// original rule, because both consoles must play the same round. In the ROM
/// tail.
#include "battle_internal.h"

#define PLACE_MASK 15
#define PLACE_IS_ENEMY 0x80

static s32 Retarget_Stands(s32 place) {
  s32 unitId = gBattleWork->enemyIds[place];

  return unitId != BATTLE_UNIT_REMOVED && Unit_GetFar(unitId)->hp > 0;
}

/// Moves request->target when nobody stands there. The enemies' places run along
/// their line on the field, so the nearest is the one fewest places away, as the
/// range counts them. Of two as near, the one with more foes in range of it; then
/// the first.
void Retarget_FallenFoe(struct BattleAction *request, s32 targetMode) {
  s32 aimed = request->target & PLACE_MASK;
  s32 best = -1;
  s32 bestAway = 0;
  s32 bestReach = 0;
  s32 count;
  s32 place;

  if (request->unitId < 0 || request->unitId > ALLY_MAX || targetMode != ABILITY_TARGET_FOES ||
      !(request->target & PLACE_IS_ENEMY) || gBattleWork->isLink != 0)
    return;
  for (count = 0; gBattleWork->enemyIds[count] != BATTLE_UNIT_LIST_END; count++)
    ;
  if (aimed < count && Retarget_Stands(aimed))
    return;
  for (place = 0; place < count; place++) {
    s32 away = place < aimed ? aimed - place : place - aimed;
    s32 reach = 0;
    s32 other;

    if (!Retarget_Stands(place))
      continue;
    for (other = place - request->range + 1; other < place + request->range; other++)
      if (other >= 0 && other < count && Retarget_Stands(other))
        reach++;
    if (best < 0 || away < bestAway || (away == bestAway && reach > bestReach)) {
      best = place;
      bestAway = away;
      bestReach = reach;
    }
  }
  if (best >= 0)
    request->target = (request->target & ~PLACE_MASK) | best;
}
