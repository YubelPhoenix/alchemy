/// @file
/// Every boss changes halfway (Ashfall; the author, 29 December 2026: "Ok I
/// like that"). The first turn a boss has at half its HP it spends getting
/// ready for something. What will stop it is never said (the author, 29 December
/// 2026: "You don't want the hints too obvious"), only shown, and always the same
/// way: fire is put out by Mercury, water and ice by Mars, wind and sparks by
/// Venus, rocks by Jupiter, and a swing by three weapon hits. Stopped, nothing
/// comes of it, and the boss has lost a turn. Not stopped, it comes at the
/// end of the next round, when everyone has had a turn to answer, harder than any other move of that boss, and from then on the boss
/// uses it now and again, at its usual strength. Defending always halves it, and
/// Break always stops it.
///
/// Not here: those with a change of their own (Heart and Kegare of the Crucible,
/// "???", the Wraith, Atropos, Veyra, the Wise One) and the four of Namaris, who
/// warn of a blow already. In the ROM tail, for the battle bank is full.
#include "battle_internal.h"
#include "heart_campaign.h"
#include "sarah_stage.h"
#include "text/msg_ids.h"

enum { STOP_BLOWS = 5, STOP_NOTHING };
struct HalfTurn {
  s16 row, ability;
  u16 share; ///< of each hero's full HP, at the least
  u16 stop;  ///< an element, or one of the above
  s32 message;
};
static const struct HalfTurn sHalf[] = {
    {0 /* Ash Jenna, Suhalla */, 53, 45, ELEMENT_MERCURY, MsgHalfAshJenna},
    {70 /* Killer Ape */, 4, 35, ELEMENT_JUPITER, MsgHalfApe},
    {81 /* Manticore */, 58, 40, ELEMENT_MERCURY, MsgHalfManticore},
    {113 /* Kraken */, 425, 42, ELEMENT_MARS, MsgHalfKraken},
    {115 /* Saturos, Mercury Lighthouse */, 52, 40, ELEMENT_MERCURY, MsgHalfSaturosMercury},
    {116 /* Saturos, Venus Lighthouse */, 53, 45, ELEMENT_MERCURY, MsgHalfSaturosMercury},
    {123 /* Hydros Statue */, 37, 40, ELEMENT_MARS, MsgHalfHydros},
    {133 /* Toadonpa */, 431, 42, STOP_BLOWS, MsgHalfToadonpa},
    {137 /* Storm Lizard */, 80, 42, ELEMENT_VENUS, MsgHalfLizard},
    {138 /* Tempest Lizard */, 80, 42, ELEMENT_VENUS, MsgHalfLizard},
    {140 /* Fusion Dragon */, 514, 55, STOP_NOTHING, MsgHalfDragon},
    {141 /* Deadbeard */, 32, 55, ELEMENT_MARS, MsgHalfIce},
    {ENEMY_ROW_SARAH, 530, 35, STOP_BLOWS, MsgHalfSarah},
    {ENEMY_ROW_HEART_CAMPAIGN, 166, 45, ELEMENT_JUPITER, MsgHalfRocks},
    {ENEMY_ROW_HEART_GONDOWAN, 166, 40, ELEMENT_JUPITER, MsgHalfRocks},
    {ENEMY_ROW_KEGARE_CAMPAIGN, 32, 45, ELEMENT_MARS, MsgHalfIce},
    {ENEMY_ROW_KEGARE_MOGALL, 30, 35, ELEMENT_MARS, MsgHalfIce},
    {ENEMY_ROW_KEGARE_ALTIN, 28, 38, ELEMENT_MARS, MsgHalfIce},
    {ENEMY_ROW_SURVEY_GOLEM, 165, 38, ELEMENT_JUPITER, MsgHalfRocks},
    {ENEMY_ROW_LENS_SENTINEL, 71, 45, ELEMENT_VENUS, MsgHalfLight},
    {ENEMY_ROW_RITE_WARDEN, 73, 45, ELEMENT_VENUS, MsgHalfSparks},
    {ENEMY_ROW_AJA_XIAN, 76, 40, ELEMENT_VENUS, MsgHalfLizard},
    {ENEMY_ROW_AJA_KALAY, 76, 40, ELEMENT_VENUS, MsgHalfLizard},
    {ENEMY_ROW_CISTERN_BEAST, 35, 38, ELEMENT_MARS, MsgHalfBeast},
    {ENEMY_ROW_ROYAL_SENTINEL, 558, 42, ELEMENT_JUPITER, MsgHalfRocks},
    {ENEMY_ROW_JEZERA, 443, 35, STOP_BLOWS, MsgHalfJezera},
    {ENEMY_ROW_NYTHERA_SENTINEL, 4, 28, STOP_BLOWS, MsgHalfBraces},
    {ENEMY_ROW_GAOL_CAPTAIN, 530, 35, STOP_BLOWS, MsgHalfRusk},
    {ENEMY_ROW_NERETH_REEFBACK, 562, 40, ELEMENT_MARS, MsgHalfReefback},
    {ENEMY_ROW_CORVUS, 567, 42, ELEMENT_MARS, MsgHalfKraken},
    {ENEMY_ROW_MAELIS, 572, 45, ELEMENT_MARS, MsgHalfIce},
    {ENEMY_ROW_VAELEN, 574, 50, ELEMENT_MERCURY, MsgHalfVaelen},
    {ENEMY_ROW_SALTMAW, 581, 45, ELEMENT_MARS, MsgHalfSaltmaw},
    {ENEMY_ROW_DRESK, 585, 42, STOP_BLOWS, MsgHalfDresk},
    {ENEMY_ROW_LAMP_MOTH, 589, 42, ELEMENT_VENUS, MsgHalfMoth},
    {ENEMY_ROW_ACHLYS, 166, 35, ELEMENT_JUPITER, MsgHalfRocks},
    {ENEMY_ROW_LETHE, 596, 35, ELEMENT_MERCURY, MsgHalfLethe},
    {ENEMY_ROW_NEMESIS, 600, 38, ELEMENT_MARS, MsgHalfNemesis},
    {ENEMY_ROW_UNDERTOW, 31, 45, ELEMENT_MARS, MsgHalfIce},
    {ENEMY_ROW_WHEELBACK, ABILITY_TRAMPLE, 40, STOP_BLOWS, MsgHalfWheelback},
    {ENEMY_ROW_KAELEN, ABILITY_KAELEN_LAST_ORDER, 45, STOP_BLOWS, MsgHalfKaelen},
    {ENEMY_ROW_PERSEPHONE, ABILITY_PERSEPHONE_LET_THEM_OUT, 55, STOP_NOTHING, MsgHalfPersephone},
    {ENEMY_ROW_CINDERBACK, ABILITY_LAVA_ERUPTION, 42, ELEMENT_MERCURY, MsgHalfLava},
};

/// BattleWork.half, for each enemy place.
#define HALF_READY 1 ///< getting ready
#define HALF_FRESH 2 ///< since this round
#define HALF_DONE 4  ///< has had its turn of it
#define HALF_KEEPS 8 ///< it came, and may come again
#define HALF_BLOW 16 ///< each weapon hit that has landed, in bits 4 and 5
#define HALF_SPOKE 64 ///< Nemesis has been asked
#define HALF_AGAIN 128 ///< on Hard, a second time at a quarter
#define HALF(unitId) (gBattleWork->half[(unitId) - FIRST_ENEMY_UNIT])

static const struct HalfTurn *Half_Of(struct Unit *unit) {
  s32 i;

  if (unit->classId != CLASS_NONE || gBattleWork->isLink != 0)
    return 0;
  for (i = 0; i < (s32)(sizeof(sHalf) / sizeof(sHalf[0])); i++)
    if (UNIT_KIND(unit) == ENEMY_ID_FIRST + sHalf[i].row)
      return &sHalf[i];
  return 0;
}

/// Whether it fights with no company; with it, a boss keeps to one turn a round.
static s32 Half_Alone(void) {
  s32 i, standing = 0;

  for (i = 0; gBattleWork->enemyIds[i] != BATTLE_UNIT_LIST_END; i++)
    if (gBattleWork->enemyIds[i] != BATTLE_UNIT_REMOVED && Unit_GetFar(gBattleWork->enemyIds[i])->hp > 0)
      standing++;
  return standing == 1;
}

static void Half_Flash(void) {
  u16 blend = REG_BLDCNT;
  s32 frame;

  Sound_PlaySongFar(SE_THUNDER);
  REG_BLDCNT = BLDCNT_TGT1_ALL | BLDCNT_EFFECT_LIGHTEN;
  for (frame = 12; frame > 0; frame--) {
    REG_BLDY = frame;
    WaitFrames(1);
  }
  REG_BLDY = 0;
  REG_BLDCNT = blend;
}

/// Under the false sun Lethe asks to be helped up, and Nemesis's next turn answers her.
static void Guard_HelpMeUp(s32 unitId, struct Unit *unit) {
  s32 i;

  if (unit->id != ENEMY_ID_FIRST + ENEMY_ROW_NEMESIS || (HALF(unitId) & HALF_SPOKE) || !GameFlag_GetFar(FLAG_SUN_PENDING) || unit->hp <= 0)
    return;
  for (i = 0; gBattleWork->enemyIds[i] != BATTLE_UNIT_LIST_END; i++)
    if (gBattleWork->enemyIds[i] != BATTLE_UNIT_REMOVED && Unit_GetFar(gBattleWork->enemyIds[i])->id == ENEMY_ID_FIRST + ENEMY_ROW_LETHE && Unit_GetFar(gBattleWork->enemyIds[i])->hp > 0)
      return;
  HALF(unitId) |= HALF_SPOKE;
  BattleMessage_ShowAndWaitFar(MsgSunHelp);
  BattleMessage_ShowAndWaitFar(MsgSunNo);
}

/// A unit's turn has come. 1 when it spends it getting ready.
s32 Half_TakesTurn(s32 unitId) {
  const struct HalfTurn *half;
  struct Unit *unit;

  if (unitId <= ALLY_MAX)
    return 0;
  unit = Unit_GetFar(unitId);
  Guard_HelpMeUp(unitId, unit);
  if (HALF(unitId) & HALF_DONE) {
    /* On Hard it gathers itself once more, at a quarter of its HP. */
    if (!GameFlag_GetFar(FLAG_ASHFALL_HARD) || (HALF(unitId) & (HALF_AGAIN | HALF_READY)) || unit->hp * 4 > unit->hpMax)
      return 0;
    HALF(unitId) |= HALF_AGAIN;
  }
  if (unit->hp <= 0 || unit->hp * 2 > unit->hpMax || (half = Half_Of(unit)) == 0)
    return 0;
  HALF(unitId) = (HALF(unitId) & (HALF_AGAIN | HALF_SPOKE)) | HALF_DONE | HALF_READY | HALF_FRESH;
  if (unit->baseActionCount < 2 && Half_Alone())
    unit->baseActionCount = unit->actionsPerRound = 2; /* no more waiting its turn */
  Half_Flash();
  MessageArgument_PushFar(unitId, MESSAGE_ARGUMENT_ACTOR);
  BattleMessage_ShowAndWaitFar(half->message);
  return 1;
}

void Half_BeginRound(void) {
  s32 i;

  for (i = 0; i < BATTLE_ENEMY_CAPACITY; i++)
    gBattleWork->half[i] &= ~HALF_FRESH;
  Hunt_RoundStart();
}

/// Whether what a unit warned of comes this round: then it waits for the rest.
s32 Half_GoesLast(s32 unitId) {
  if (unitId <= ALLY_MAX || unitId == BATTLE_UNIT_LIST_END || gBattleWork->isLink != 0)
    return 0;
  return (HALF(unitId) & (HALF_READY | HALF_FRESH)) == HALF_READY || Four_Release(Unit_GetFar(unitId)) != 0;
}

/// What it was getting ready for, now that its next round has come; or, some
/// turns, the same again; or 0.
s32 Half_Release(struct Unit *unit, s32 unitId) {
  const struct HalfTurn *half;

  if (unitId <= ALLY_MAX || (HALF(unitId) & HALF_FRESH) || !(HALF(unitId) & (HALF_READY | HALF_KEEPS)) || (half = Half_Of(unit)) == 0)
    return 0;
  if (!(HALF(unitId) & HALF_READY) && (Battle_RandomFar() & 0xff) >= 52)
    return 0;
  return half->ability;
}

s32 Half_Damage(struct BattleTurn *plan, s32 targetId, s32 amount) {
  const struct HalfTurn *half;
  struct Unit *unit;
  s32 least;

  if (plan->unitId <= ALLY_MAX || targetId > ALLY_MAX || (HALF(plan->unitId) & (HALF_READY | HALF_FRESH)) != HALF_READY || (half = Half_Of(Unit_GetFar(plan->unitId))) == 0 || plan->abilityId != half->ability)
    return amount;
  /* A share of what each can take, so that it is worth stopping at any level; and
   * whoever defends takes half. */
  unit = Unit_GetFar(targetId);
  least = unit->hpMax * half->share / 100 + (Battle_RandomFar() & 7);
  if (unit->defendLevel != 0)
    least /= 2;
  return amount < least ? least : amount;
}

/// It is hit so that it stops, or its guard is broken.
void Half_Stop(s32 unitId) {
  if (unitId <= ALLY_MAX || !(HALF(unitId) & HALF_READY))
    return;
  HALF(unitId) = HALF_DONE | (HALF(unitId) & (HALF_AGAIN | HALF_SPOKE));
  BattlePlayback_Push(PLAYBACK_CLEAR_ARGUMENTS, 0);
  BattlePlayback_Push(PLAYBACK_UNIT_NAME, unitId);
  BattlePlayback_Push(PLAYBACK_MESSAGE, MsgHalfStopped);
}

/// After one target of a move has been dealt with.
void Half_After(struct Unit *target, struct BattleTurn *plan, s32 targetId, s32 element, s32 damageDealt, s32 spell) {
  const struct HalfTurn *half;

  if (plan->unitId > ALLY_MAX) {
    if ((HALF(plan->unitId) & (HALF_READY | HALF_FRESH)) != HALF_READY || targetId != plan->targetIds[plan->targetCount - 1] || (half = Half_Of(Unit_GetFar(plan->unitId))) == 0 || plan->abilityId != half->ability)
      return;
    HALF(plan->unitId) = HALF_DONE | HALF_KEEPS | (HALF(plan->unitId) & (HALF_AGAIN | HALF_SPOKE));
    BattlePlayback_Push(PLAYBACK_CLEAR_ARGUMENTS, 0);
    BattlePlayback_Push(PLAYBACK_UNIT_NAME, plan->unitId);
    BattlePlayback_Push(PLAYBACK_MESSAGE, MsgHalfStronger);
    return;
  }
  if (targetId <= ALLY_MAX || damageDealt <= 0 || target->hp <= 0 || !(HALF(targetId) & HALF_READY) || (half = Half_Of(target)) == 0)
    return;
  if (half->stop == STOP_BLOWS) {
    if (spell)
      return;
    if (HALF(targetId) / HALF_BLOW < 2) {
      HALF(targetId) += HALF_BLOW;
      BattlePlayback_Push(PLAYBACK_CLEAR_ARGUMENTS, 0);
      BattlePlayback_Push(PLAYBACK_UNIT_NAME, targetId);
      BattlePlayback_Push(PLAYBACK_MESSAGE, MsgHalfStaggers);
      return;
    }
  } else if (half->stop != element)
    return;
  Half_Stop(targetId);
}
