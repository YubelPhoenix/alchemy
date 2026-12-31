/// @file
/// Enemy units, the active party, coins and counters, and summons.
// Part of game.c.

#include "heart_campaign.h"
#include "../game_internal.h"
#include "sarah_stage.h"

// The letter that tells apart enemies of one kind: digits from 1 abroad, the
// alphabet in Japan.
#if (LANGUAGE != LANGUAGE_JAPANESE)
#define ENEMY_SUFFIX_FIRST '1' ///< suffix 0's character
#define ENEMY_SUFFIX_LAST 8    ///< the last suffix shown, '9'
#else
#define ENEMY_SUFFIX_FIRST 'A' ///< suffix 0's character
#define ENEMY_SUFFIX_LAST 25   ///< the last suffix shown, 'Z'
#endif

/// Fills battle unit `unitId` (0x80 to 0x86) with enemy `enemyId`: stats, name
/// with its suffix letter, the items it carries, rewards and elements. The
/// Djinn the party fights (ENEMY_VENUS_DJINNI_QUARTZ to
/// ENEMY_JUPITER_DJINNI_LUFF) are put on the party's side, so that a beaten
/// Djinni is not felled as an enemy is: the battle gives the downed pose, greys
/// out and releases only BATTLE_SIDE_ENEMY units (BattleMotion_ShowDowned,
/// BattlePlayback_Run, BattleObject_DestroyTemporaryObject), so the Djinni
/// takes a party member's held pose instead,
/// a knock-out says `<unit> goes down!` as for a party member, and the
/// formation's suffix letters pass it by. Returns 0 for an id out of range, 1
/// otherwise; enemy ids 173 to 250, past the table's 165 rows but within the
/// check, are filled from row 0. Called by the battle set-up (Battle_Run,
/// BattleFormation_BuildEnemyList) and by BattleAbility_ApplyToTarget when an
/// enemy calls for help.
/// Sarah keeps up with the party she meets, from her second fight on: a
/// party stronger than her fight was tuned for raises her Attack and HP, a
/// weaker one leaves her stage's figures. Her Attack is set so a plain blow
/// takes about 30 percent of the party's average max HP (26 with three
/// actions a round; Battle_CalculateAttackDamage: half of Attack minus
/// Defense), so her heavier techniques threaten a member, and her HP so the party's plain attacks, a quarter
/// more for Psynergy and Djinn, need about her fight's planned rounds.
static void Sarah_MatchParty(struct Unit *unit, const struct SarahStage *stage) {
  s32 count = Party_CountMembers();
  s32 i, hp = 0, def = 0, atk = 0, wanted, perHit, rounds;

  if (count <= 0)
    return;
  for (i = 0; i < count; i++) {
    struct Unit *member = Unit_Get(gSaveBlock.party[i]);

    hp += member->hpMax;
    def += member->def;
    atk += member->atk;
  }
  hp /= count;
  def /= count;
  atk /= count;
  // A plain blow: 30 percent of the average max HP with two actions a round,
  // 26 percent with three; Vaulting Strike (power 18) near half.
  wanted = def + hp * (stage->turns >= 3 ? 52 : 60) / 100;
  if (wanted > 999)
    wanted = 999;
  if (wanted > unit->baseAttack)
    unit->baseAttack = wanted;
  rounds = stage->turns >= 3 ? 10 : (stage->hp >= 3000 ? 9 : 8);
  perHit = (atk - stage->def) / 2;
  if (perHit > 0) {
    wanted = count * perHit * rounds * 5 / 4;
    if (wanted > 9999)
      wanted = 9999;
    if (wanted > unit->baseHp) {
      unit->baseHp = wanted;
      unit->hp = wanted;
      unit->hpMax = wanted;
    }
  }
}

/// Captain Rusk is matched to the party both ways, stronger or weaker, so the
/// fight is the same length whenever the player comes: about eight rounds, a
/// plain blow near a quarter of an average member's HP, and a little faster
/// than the party's average. He stands two levels above it.
static void Captain_MatchParty(struct Unit *unit) {
  s32 count = Party_CountMembers();
  s32 i, hp = 0, def = 0, atk = 0, agi = 0, level = 0, perHit;

  if (count <= 0)
    return;
  for (i = 0; i < count; i++) {
    struct Unit *member = Unit_Get(gSaveBlock.party[i]);

    hp += member->hpMax;
    def += member->def;
    atk += member->atk;
    agi += member->agi;
    level += member->level;
  }
  hp /= count;
  def /= count;
  atk /= count;
  agi /= count;
  level = level / count + 2;
  unit->level = level > 99 ? 99 : level;
  unit->baseAttack = def + hp / 2 > 999 ? 999 : def + hp / 2;
  unit->baseDefense = atk / 3;
  unit->baseAgility = agi + agi / 10;
  perHit = (atk - unit->baseDefense) / 2;
  if (perHit < 1)
    perHit = 1;
  hp = count * perHit * 10; // eight rounds of blows, and a quarter for Psynergy
  if (hp > 9999)
    hp = 9999;
  unit->baseHp = hp;
  unit->hp = hp;
  unit->hpMax = hp;
}

/// Nereth's enemies grow with the party and are never weaker than their row.
/// Percent of an ordinary one (about three blows to fell, and a blow worth
/// three eighths of an average member's HP): HP, Attack, Defense, Agility.
static const u16 sNerethShare[][4] = {
    {105, 104, 90, 120},  // Dusk Wolf
    {230, 116, 114, 105}, // Wyvern
    {95, 100, 95, 130},   // Little Death
    {120, 108, 112, 90}, // Soul Army
    {165, 116, 138, 70}, // Crown Armor
    {1100, 110, 150, 130}, // Veyra
    {160, 112, 106, 95}, // Headsman
    {105, 102, 92, 125}, // Horn Raptor
    {108, 104, 98, 98}, // Wrecker
    {340, 106, 120, 84}, // Reefback
    {60, 94, 74, 92}, // Lamp Jelly
    {850, 112, 137, 120}, // Corvus
    {190, 104, 116, 92}, // Salt-Warden
    {1000, 126, 140, 132}, // Maelis
    {1950, 140, 155, 142}, // Vaelen
    {1250, 134, 143, 104}, // Saltmaw
    {95, 100, 112, 78}, // Salt Louse
    {900, 120, 140, 116}, // Dresk
    {170, 106, 116, 94}, // Drill-Keeper
    {200, 108, 118, 98}, // a soldier of the king's
    {1650, 164, 143, 132}, // Achlys
    {660, 118, 124, 142}, // Lethe
    {680, 128, 126, 120}, // Nemesis
    {590, 88, 128, 122}, // Lamp Moth
    {90, 92, 84, 134}, // Soot Moth
    {600, 94, 124, 104}, // the Sepulcher's Royal Sentinel
};

/// Makaria, Keres, Melinoe and Alecto, the same way.
static const u16 sNamarisShare[][4] = {
    {1300, 140, 140, 118}, // Makaria
    {1050, 136, 122, 150}, // Keres
    {1120, 134, 128, 126}, // Melinoe
    {1150, 146, 124, 132}, // Alecto
};

/// What lives in the Undertow Cisterns, the same way.
static const u16 sDrainShare[][4] = {
    {560, 70, 108, 106}, // Undertow
    {80, 74, 104, 100}, // Drain Urchin
    {160, 110, 124, 86}, // Sluice Crab
    {138, 98, 118, 72}, // Pipe Snail
};

/// Ropewalk Canyon's, the same way.
static const u16 sCanyonShare[][4] = {
    {150, 116, 98, 96}, // Cliff Ape
    {190, 100, 128, 66}, // Frost Trunk
};
/// What lives in Namaris, the same way.
static const u16 sBeastShare[][4] = {
    {112, 108, 90, 132}, // Snow Jackal
    {165, 112, 98, 118}, // Rime Vulture
    {118, 106, 100, 112}, // Thicket Imp
    {185, 114, 142, 88}, // Choir Knight
    {158, 112, 136, 84}, // Slag Scorpion
    {225, 122, 112, 74}, // Stoker
};
/// The Cascade Grotto's, the same way.
static const u16 sFallsShare[][4] = {
    {78, 84, 96, 130}, // Falls Heron
    {205, 112, 112, 78}, // Grotto Maw
};

/// The hunts, the same way.
static const u16 sHuntShare[][4] = {
    {820, 118, 150, 96}, // Wheelback
    {820, 112, 140, 80}, // Saltpaw
    {840, 112, 140, 88}, // False Lamp
    {780, 112, 130, 118}, // Old Thatch
    {880, 114, 140, 100}, // the Baker
    {1150, 112, 145, 112}, // Kaelen
    {1900, 108, 150, 122}, // Persephone
    {1080, 110, 140, 84}, // Cinderback
    {150, 108, 136, 100}, // Glassback
};

/// Menardi Atropos at the Lava Altar, the same way.
static const u16 sAltarShare[4] = {1050, 64, 138, 104};

/// New Game Plus: Weyard's own, an ordinary one and a boss, the same way.
static const u16 sPlusShare[][4] = {
    {125, 104, 104, 106},
    {980, 118, 136, 118},
};

/// Jezera's duel at Nythera is open from early on and stays open: "she is too
/// strong for an early game party" (the author, 29 December 2026). It is
/// beside Vault, met at level 8 at most and often by Isaac and Garet alone,
/// and one kick took more than a hero had. She is as hard whenever they come,
/// and has less HP for fewer of them.
static const u16 sJezeraShare[4] = {690, 96, 106, 112};

static void Nereth_MatchParty(struct Unit *unit, const u16 *share) {
  s32 count = Party_CountMembers();
  s32 i, hp = 0, def = 0, atk = 0, agi = 0, level = 0, value;

  if (count <= 0)
    return;
  for (i = 0; i < count; i++) {
    struct Unit *member = Unit_Get(gSaveBlock.party[i]);

    hp += member->hpMax;
    def += member->def;
    atk += member->atk;
    agi += member->agi;
    level += member->level;
  }
  level /= count;
  if (level > unit->level)
    unit->level = level;
  value = (def + hp * 3 / 8) / count * share[1] / 100;
  if (value > unit->baseAttack)
    unit->baseAttack = value > 999 ? 999 : value;
  value = atk * 3 / 10 / count * share[2] / 100;
  if (value > unit->baseDefense)
    unit->baseDefense = value > 999 ? 999 : value;
  value = agi * 4 / 5 / count * share[3] / 100;
  if (value > unit->baseAgility)
    unit->baseAgility = value > 999 ? 999 : value;
  value = atk / count * 13 / 10 * share[0] / 100;
  if (value > 9999)
    value = 9999;
  if (value > unit->baseHp) {
    unit->baseHp = value;
    unit->hp = value;
    unit->hpMax = value;
  }
}

static void Jezera_MatchParty(struct Unit *unit) {
  s32 count = Party_CountMembers();

  Nereth_MatchParty(unit, sJezeraShare);
  if (count > 0 && count < 4) {
    unit->baseHp = unit->baseHp * count / 5;
    unit->hp = unit->baseHp;
    unit->hpMax = unit->baseHp;
  }
}

/// How far the party has outgrown an enemy of `level`, in levels. A row's level
/// runs about a third above the party it was made for, so three quarters of it,
/// and four more, is a party that has kept up; and a Djinni set for every four
/// of those levels. Each Djinni past that counts as two levels.
static s32 Party_Lead(s32 level) {
  s32 count = Party_CountMembers();
  s32 i, j, levels = 0, djinn = 0, lead;

  if (count <= 0)
    return 0;
  for (i = 0; i < count; i++) {
    struct Unit *member = Unit_Get(gSaveBlock.party[i]);

    levels += member->level;
    for (j = 0; j < ELEMENT_COUNT; j++)
      djinn += member->djinnSetCounts[j];
  }
  level = level * 3 / 4;
  lead = levels / count - (level + 4);
  if (lead < 0)
    lead = 0;
  djinn = djinn / count - (level / 4 + 1);
  if (djinn > 0)
    lead += djinn * 2;
  return lead > 30 ? 30 : lead;
}

static s32 Lead_Grow(s32 value, s32 percent, s32 most) {
  s32 grown = value + value * percent / 100;

  return value >= most ? value : grown > most ? most : grown;
}

/// Match the physical threat of a scaled arena boss to the starting party.
/// A neutral blow does half of Attack minus Defense. Leave room for the
/// extra power and three possible hits of Swift Strike, or a second guard.
static s32 Arena_AttackLimit(s32 index) {
  s32 i, hp = 0, defense = 0, count = Party_CountMembers();
  s32 percent = index == ENEMY_ROW_GAOL_CAPTAIN ? 48 : 68;
  if (count <= 0)
    return 999;
  if (index == ENEMY_ROW_AJA_XIAN || index == ENEMY_ROW_JEZERA)
    percent = 64;
  else if (index == ENEMY_ROW_OSSUARY_GHOST_GUARD ||
           index == ENEMY_ROW_OSSUARY_GHOST_MAGE)
    percent = 50;
  for (i = 0; i < count; ++i) {
    struct Unit *member = Unit_Get(gSaveBlock.party[i]);
    hp += member->hpMax;
    defense += member->def;
  }
  return (defense + hp * percent / 100) / count;
}

/// Enemies keep pace with a party that has outgrown them, so that levels,
/// Djinn and classes make it stronger without making the fight nothing. A
/// party that has only kept up meets every enemy as its row has it.
static void Enemy_KeepPace(struct Unit *unit, s32 index) {
  s32 lead = Party_Lead(unit->level);
  s32 boss = unit->baseHp >= BOSS_LEARN_HP, late, limit;

  /* Aja in Alderwatch, beside Vault, and Ash Jenna in Bilibin: met at level 5
   * or at 15. Each grows from level 7 (8) on, and from 12 (11) has the HP of
   * a boss that learns. */
  if (index == ENEMY_ROW_AJA || index == ENEMY_ROW_ASH_JENNA_EARLY) {
    boss = index == ENEMY_ROW_AJA;
    lead = Party_Lead(boss ? 4 : 6);
    if (lead > 10)
      lead = 10;
    unit->baseHp = Lead_Grow(unit->baseHp, lead * (boss ? 34 : 32), 9999);
    unit->hp = unit->baseHp;
    unit->hpMax = unit->baseHp;
    unit->baseAttack = Lead_Grow(unit->baseAttack, lead * (boss ? 12 : 6), 999);
    unit->baseDefense = Lead_Grow(unit->baseDefense, lead * 6, 999);
    unit->baseAgility = Lead_Grow(unit->baseAgility, lead * (boss ? 10 : 5), 999);
    return;
  }

  if (lead == 0)
    return;
  /* A boss met long after its time: past twelve levels it gains faster, or a
   * late party would walk over it (the author, 26 December 2026). */
  late = boss && lead > 12 ? lead - 12 : 0;
  unit->baseHp = Lead_Grow(unit->baseHp, lead * (boss ? 4 : 3) + late * 12, 9999);
  unit->hp = unit->baseHp;
  unit->hpMax = unit->baseHp;
  unit->baseAttack = Lead_Grow(unit->baseAttack, lead * (boss ? 2 : 1), 999);
  if (boss) {
    limit = Arena_AttackLimit(index);
    if (unit->baseAttack > limit)
      unit->baseAttack = limit;
  }
  unit->baseDefense = Lead_Grow(unit->baseDefense, lead * (boss ? 2 : 1) + late * 4, 999);
  unit->baseAgility = Lead_Grow(unit->baseAgility, lead + late * 6, 999);
}

/// The enemies Enemy_KeepPace leaves alone: those with a match of their own,
/// and the figures of scripted fights.
static s32 Enemy_HasOwnMatch(s32 index) {
  return index == ENEMY_ROW_SARAH || index == ENEMY_ROW_GAOL_CAPTAIN || index == ENEMY_ROW_ROYAL_SENTINEL ||
         (index >= ENEMY_ROW_NERETH_WOLF && index <= ENEMY_ROW_DRILL_KEEPER) || index == ENEMY_ROW_LAMP_MOTH || index == ENEMY_ROW_SOOT_MOTH || (index >= ENEMY_ROW_ACHLYS && index <= ENEMY_ROW_STOKER) || (index >= ENEMY_ROW_SALTPAW && index <= ENEMY_ROW_PERSEPHONE) || index == 0 || index == 114 || index == 117 || index == 190;
}

s32 BattleUnit_Set(s32 unitId, s32 enemyId, s32 suffix) {
  struct Unit *unit;
  const struct EnemyDefinition *enemy;
  u16 name[15];
  s32 i;
  u32 index;
  s32 q;
  s32 count;

  index = enemyId - ENEMY_ID_FIRST;
  if (unitId <= 127)
    return 0;
  if (unitId > 134)
    return 0;
  unit = Unit_Get(unitId);
  Iwram_ClearWords(unit, BATTLE_UNIT_SIZE);
  if (index > ENEMY_ROW_LAST)
    index = 0;
  enemy = &gEnemy_Definitions[index];
  unit->level = enemy->level;
  unit->baseHp = enemy->hp;
  unit->hp = enemy->hp;
  unit->hpMax = enemy->hp;
  unit->basePp = enemy->pp;
  unit->pp = enemy->pp;
  unit->ppMax = enemy->pp;
  unit->hpGauge = 0x4000;
  unit->ppGauge = 0x4000;
  unit->baseAttack = enemy->atk;
  unit->baseDefense = enemy->def;
  unit->baseAgility = enemy->agi;
  unit->baseLuck = enemy->luck;
  unit->baseActionCount = enemy->turns;
  if (index == ENEMY_ROW_SARAH) {
    // Sarah grows with each of her four fights; the row holds the last.
    const struct SarahStage *stage =
        &gSarahStages[(GameFlag_Get(FLAG_DARK_SARAH_STAGE_BIT0) != 0) |
                      ((GameFlag_Get(FLAG_DARK_SARAH_STAGE_BIT1) != 0) << 1)];

    unit->level = stage->level;
    unit->baseHp = stage->hp;
    unit->hp = stage->hp;
    unit->hpMax = stage->hp;
    unit->baseAttack = stage->atk;
    unit->baseDefense = stage->def;
    unit->baseAgility = stage->agi;
    unit->baseLuck = stage->luck;
    unit->baseActionCount = stage->turns;
    if (stage != &gSarahStages[0])
      Sarah_MatchParty(unit, stage);
  }
  if (index == ENEMY_ROW_GAOL_CAPTAIN || index == ENEMY_ROW_GAOL_GUARD)
    Captain_MatchParty(unit);
  if (index == ENEMY_ROW_GAOL_CAPTAIN || index == ENEMY_ROW_GAOL_GUARD) { /* three of them share out what was his alone */
    unit->baseHp = unit->baseHp * (index == ENEMY_ROW_GAOL_GUARD ? 14 : 55) / 100;
    unit->hp = unit->hpMax = unit->baseHp;
    if (index == ENEMY_ROW_GAOL_GUARD) {
      unit->baseAttack = unit->baseAttack * 62 / 100;
      unit->level--;
    }
  }
  if (index >= ENEMY_ROW_NERETH_WOLF && index <= ENEMY_ROW_DRILL_KEEPER)
    Nereth_MatchParty(unit, sNerethShare[index - ENEMY_ROW_NERETH_WOLF]);
  if (index == ENEMY_ROW_LAMP_MOTH || index == ENEMY_ROW_SOOT_MOTH)
    Nereth_MatchParty(unit, sNerethShare[sizeof(sNerethShare) / sizeof(sNerethShare[0]) - 3 + index - ENEMY_ROW_LAMP_MOTH]);
  if (index >= ENEMY_ROW_ACHLYS && index <= ENEMY_ROW_NEMESIS)
    Nereth_MatchParty(unit, sNerethShare[sizeof(sNerethShare) / sizeof(sNerethShare[0]) - 6 + index - ENEMY_ROW_ACHLYS]);
  if (index >= ENEMY_ROW_MAKARIA && index <= ENEMY_ROW_ALECTO)
    Nereth_MatchParty(unit, sNamarisShare[index - ENEMY_ROW_MAKARIA]);
  if (index >= ENEMY_ROW_UNDERTOW && index <= ENEMY_ROW_PIPE_SNAIL)
    Nereth_MatchParty(unit, sDrainShare[index - ENEMY_ROW_UNDERTOW]);
  if (index >= ENEMY_ROW_FALLS_HERON && index <= ENEMY_ROW_GROTTO_MAW)
    Nereth_MatchParty(unit, sFallsShare[index - ENEMY_ROW_FALLS_HERON]);
  if (index >= ENEMY_ROW_CLIFF_APE && index <= ENEMY_ROW_FROST_TRUNK)
    Nereth_MatchParty(unit, sCanyonShare[index - ENEMY_ROW_CLIFF_APE]);
  if (index >= ENEMY_ROW_SNOW_JACKAL && index <= ENEMY_ROW_STOKER)
    Nereth_MatchParty(unit, sBeastShare[index - ENEMY_ROW_SNOW_JACKAL]);
  if (index == ENEMY_ROW_WHEELBACK)
    Nereth_MatchParty(unit, sHuntShare[0]);
  if (index >= ENEMY_ROW_SALTPAW && index <= ENEMY_ROW_GLASSBACK)
    Nereth_MatchParty(unit, sHuntShare[1 + index - ENEMY_ROW_SALTPAW]);
  if (index == ENEMY_ROW_KINGS_SOLDIER)
    Nereth_MatchParty(unit, sNerethShare[sizeof(sNerethShare) / sizeof(sNerethShare[0]) - 7]);
  if (index == ENEMY_ROW_ROYAL_SENTINEL)
    Nereth_MatchParty(unit, sNerethShare[sizeof(sNerethShare) / sizeof(sNerethShare[0]) - 1]);
  /* By the works of the Mirror-Foundry they are two. */
  if (GameFlag_Get(FLAG_FOUNDRY_PENDING) && (index == ENEMY_ROW_MAKARIA || index == ENEMY_ROW_ALECTO)) {
    unit->baseHp = unit->baseHp * 38 / 100;
    unit->baseAttack = unit->baseAttack * 76 / 100;
    unit->hp = unit->hpMax = unit->baseHp;
  }
  /* Under the false sun too. */
  if (GameFlag_Get(FLAG_SUN_PENDING) && (index == ENEMY_ROW_LETHE || index == ENEMY_ROW_NEMESIS)) {
    unit->baseHp = unit->baseHp * (index == ENEMY_ROW_LETHE ? 43 : 39) / 100;
    unit->baseAttack = unit->baseAttack * 62 / 100;
    unit->hp = unit->hpMax = unit->baseHp;
  }
  /* At Ropewalk Canyon they are two. */
  if (GameFlag_Get(FLAG_CANYON_PENDING) && (index == ENEMY_ROW_KERES || index == ENEMY_ROW_MELINOE)) {
    unit->baseHp = unit->baseHp * 40 / 100;
    unit->baseAttack = unit->baseAttack * 70 / 100;
    unit->hp = unit->hpMax = unit->baseHp;
  }
  /* By the boat at Reedhaven there are three of them. */
  if (GameFlag_Get(FLAG_HAVEN_STEWARD_PENDING) && (index == ENEMY_ROW_MAELIS || index == ENEMY_ROW_KINGS_SOLDIER)) {
    unit->baseHp = unit->baseHp * (index == ENEMY_ROW_MAELIS ? 56 : 44) / 100;
    unit->baseAttack = unit->baseAttack * (index == ENEMY_ROW_MAELIS ? 76 : 70) / 100;
  }
  /* At Duskwatch Veyra stands beside her. */
  if (GameFlag_Get(FLAG_MAELIS_PENDING) && (index == ENEMY_ROW_MAELIS || index == 200)) {
    unit->baseHp = unit->baseHp * (index == 200 ? 50 : 60) / 100;
    unit->baseAttack = unit->baseAttack * 74 / 100;
    unit->hp = unit->hpMax = unit->baseHp;
  }
  /* Menardi Atropos at the Lava Altar has no more than the party can answer; in the Rift, long after, she is as she was made. */
  if (GameFlag_Get(FLAG_ALTAR_PENDING) && index == ENEMY_ROW_MENARDI_ATROPOS) {
    unit->baseHp = unit->baseAttack = unit->baseDefense = unit->baseAgility = 1;
    Nereth_MatchParty(unit, sAltarShare);
  }
  /* On the way up from the mine two of the guard stand together, and before the seal Vaelen has one beside her. */
  if (GameFlag_Get(FLAG_SEAL_GUARDS_PENDING) && (index == ENEMY_ROW_ACHLYS || index == ENEMY_ROW_NEMESIS)) {
    unit->baseHp = unit->baseHp * (index == ENEMY_ROW_ACHLYS ? 44 : 62) / 100;
    unit->baseAttack = unit->baseAttack * 70 / 100;
    unit->hp = unit->hpMax = unit->baseHp;
  }
  if (GameFlag_Get(FLAG_VAELEN_PENDING) && (index == ENEMY_ROW_ACHLYS || index == ENEMY_ROW_VAELEN)) {
    unit->baseHp = unit->baseHp * (index == ENEMY_ROW_ACHLYS ? 26 : 50) / 100;
    unit->baseAttack = unit->baseAttack * 54 / 100;
    unit->hp = unit->hpMax = unit->baseHp;
  }
  if (!Enemy_HasOwnMatch(index)) {
    /* In a game begun from a finished one they are all as strong as the party, from the first wolf on. */
    if (GameFlag_Get(FLAG_NEW_GAME_PLUS) && !GameFlag_Get(FLAG_CHILDHOOD))
      Nereth_MatchParty(unit, sPlusShare[enemy->hp >= BOSS_LEARN_HP]);
    else
      Enemy_KeepPace(unit, index);
  }
  unit->baseHpRegen = enemy->hpRegen;
  unit->basePpRegen = enemy->ppRegen;
  // The "???" commander's name is its own message: row 0's is Ash Jenna's.
  // Umbral Rift: "???" (row 152) shares that name; Heart (row 165) takes
  // her own row 101's name.
  Message_DecodeRawFar(index == ENEMY_ROW_MYSTERY_LEADER || index == ENEMY_ROW_MYSTERY_CAMPAIGN || index == 152
                           ? MsgDarkMystery25
                           : (index == 165 || index == ENEMY_ROW_HEART_CAMPAIGN || index == ENEMY_ROW_HEART_GONDOWAN) ? 101 + MsgEnemyName
                           : index == ENEMY_ROW_ASH_JENNA_BILIBIN ? MsgEnemyName
                           : (index == ENEMY_ROW_KEGARE_MOGALL || index == ENEMY_ROW_KEGARE_ALTIN) ? MsgEnemyMiaDouble
                           : index == ENEMY_ROW_KEGARE_CAMPAIGN ? 104 + MsgEnemyName
                           : index == 166 ? MsgEnemyVengefulWraith
                           : index == ENEMY_ROW_MENARDI_ATROPOS ? MsgEnemyMenardiAtropos
                           : (index == ENEMY_ROW_AJA || index == ENEMY_ROW_AJA_XIAN || index == ENEMY_ROW_AJA_KALAY) ? MsgEnemyAja
                           : index == ENEMY_ROW_SURVEY_GOLEM ? MsgSurveyRiftGolem
                           : index == ENEMY_ROW_DUNE_SENTINEL ? MsgEnemyDuneSentinel
                           : index == ENEMY_ROW_CISTERN_BEAST ? MsgEnemyCisternBeast
                           : index == ENEMY_ROW_ROYAL_SENTINEL ? MsgEnemyRoyalSentinel
                           : index == ENEMY_ROW_NYTHERA_SENTINEL ? 122 + MsgEnemyName
                           : index == ENEMY_ROW_JEZERA ? MsgEnemyJezera
                           : index == ENEMY_ROW_GAOL_CAPTAIN ? MsgEnemyGaolCaptain
                           : index == ENEMY_ROW_GAOL_GUARD ? MsgEnemyGaolGuard
                           : index == ENEMY_ROW_STRAY_WOLF ? MsgEnemyNerethWolf
                           : index == ENEMY_ROW_LAMP_MOTH ? MsgEnemyLampMoth
                           : index == ENEMY_ROW_SOOT_MOTH ? MsgEnemySootMoth
                           : index == ENEMY_ROW_KINGS_SOLDIER ? MsgEnemyKingsSoldier
                           : index >= ENEMY_ROW_MAKARIA && index <= ENEMY_ROW_ALECTO ? MsgEnemyMakaria + index - ENEMY_ROW_MAKARIA
                           : index >= ENEMY_ROW_FALLS_HERON && index <= ENEMY_ROW_GROTTO_MAW ? MsgEnemyFallsHeron + index - ENEMY_ROW_FALLS_HERON
                           : index == ENEMY_ROW_WHEELBACK ? MsgEnemyWheelback
                           : index == ENEMY_ROW_CINDERBACK ? MsgEnemyCinderback
                           : index == ENEMY_ROW_GLASSBACK ? MsgEnemyGlassback
                           : index >= ENEMY_ROW_KAELEN && index <= ENEMY_ROW_PERSEPHONE ? MsgEnemyKaelen + index - ENEMY_ROW_KAELEN
                           : index >= ENEMY_ROW_SALTPAW && index <= ENEMY_ROW_BAKER ? MsgEnemySaltpaw + index - ENEMY_ROW_SALTPAW
                           : index >= ENEMY_ROW_LONGLEGS && index <= ENEMY_ROW_OLD_GOLD ? MsgEnemyLonglegs + index - ENEMY_ROW_LONGLEGS
                           : index >= ENEMY_ROW_NIGHT_ORB && index <= ENEMY_ROW_SANCTUM_FIEND ? MsgEnemyNightOrb + index - ENEMY_ROW_NIGHT_ORB
                           : index >= ENEMY_ROW_SNOW_JACKAL && index <= ENEMY_ROW_STOKER ? MsgEnemySnowJackal + index - ENEMY_ROW_SNOW_JACKAL
                           : index >= ENEMY_ROW_CLIFF_APE && index <= ENEMY_ROW_FROST_TRUNK ? MsgEnemyCliffApe + index - ENEMY_ROW_CLIFF_APE
                           : index >= ENEMY_ROW_UNDERTOW && index <= ENEMY_ROW_PIPE_SNAIL ? MsgEnemyUndertow + index - ENEMY_ROW_UNDERTOW
                           : index >= ENEMY_ROW_ACHLYS && index <= ENEMY_ROW_NEMESIS ? MsgEnemyAchlys + index - ENEMY_ROW_ACHLYS
                           : index >= ENEMY_ROW_NERETH_WOLF && index <= ENEMY_ROW_NERETH_RAPTOR ? MsgEnemyNerethWolf + index - ENEMY_ROW_NERETH_WOLF
                           : index >= ENEMY_ROW_NERETH_WRECKER && index <= ENEMY_ROW_NERETH_LAMP_JELLY ? MsgEnemyBelowWrecker + index - ENEMY_ROW_NERETH_WRECKER
                           : index >= ENEMY_ROW_CORVUS && index <= ENEMY_ROW_SALT_WARDEN ? MsgEnemyCorvus + index - ENEMY_ROW_CORVUS
                           : index == ENEMY_ROW_SALTMAW || index == ENEMY_ROW_SALT_LOUSE ? MsgEnemySaltmaw + index - ENEMY_ROW_SALTMAW
                           : index == ENEMY_ROW_DRESK || index == ENEMY_ROW_DRILL_KEEPER ? MsgEnemyDresk + index - ENEMY_ROW_DRESK
                           : index == ENEMY_ROW_MAELIS || index == ENEMY_ROW_VAELEN ? MsgEnemyMaelis + index - ENEMY_ROW_MAELIS
                           : index == ENEMY_ROW_WISE_ONE ? MsgEnemyWiseOnePrologue
                           : index == ENEMY_ROW_ALTIN_HIRED_THIEF ? 110 + MsgEnemyName
                           : index == ENEMY_ROW_ALTIN_THIEF_CHIEF ? 111 + MsgEnemyName
                           : index == ENEMY_ROW_OSSUARY_GHOST_GUARD ? MsgEnemyGraveKeeper
                           : index == ENEMY_ROW_OSSUARY_GHOST_MAGE ? MsgEnemyBoneScribe
                           : index >= ENEMY_ROW_CART_DRIVER && index <= ENEMY_ROW_RITE_WARDEN
                               ? MsgEnemyCartDriver + index - ENEMY_ROW_CART_DRIVER
                                          : index + MsgEnemyName,
                       name, 15);
  for (i = 0; i < 14 && name[i] != 0; i++)
    unit->name[i] = name[i];
  // Enemies of one kind are told apart by a letter after the name; past the
  // last letter the name stays bare.
  if (suffix <= ENEMY_SUFFIX_LAST) {
    unit->name[i] = ENEMY_SUFFIX_FIRST + suffix;
    i++;
  }
  unit->name[i] = 0;
  unit->name[14] = 0;
  count = 0;
  for (i = 0; i < 4; i++) {
    if (enemy->items[i] != 0) {
      // Only the Vault Bandit's confiscated bomb is absent. His herb and
      // the accomplices' supplies remain; never change other encounters.
      if (enemyId == ENEMY_BANDIT && enemy->items[i] == ITEM_SMOKE_BOMB &&
          GameFlag_Get(FLAG_WEYARD_VAULT_SMOKE_SECURED))
        continue;
      for (q = 0; q < enemy->counts[i]; q++) {
        if (count < INVENTORY_SLOTS)
          unit->inventory[count++] = enemy->items[i];
      }
    }
  }
  // Same alternate Jenna as Another Vale. Enemy stats remain authored;
  // the equipped weapon is not a drop or a usable consumable.
  if (IS_ASH_JENNA_ENEMY(enemyId) && count < INVENTORY_SLOTS)
    unit->inventory[count++] = ITEM_TISIPHONE_EDGE | INVENTORY_EQUIPPED;
  if (index == ENEMY_ROW_SARAH) {
    // Sarah carries as many Potions as her fight allows; her row holds the
    // most.
    const struct SarahStage *stage =
        &gSarahStages[(GameFlag_Get(FLAG_DARK_SARAH_STAGE_BIT0) != 0) |
                      ((GameFlag_Get(FLAG_DARK_SARAH_STAGE_BIT1) != 0) << 1)];

    for (i = stage->potions; i < INVENTORY_SLOTS; i++)
      unit->inventory[i] = 0;
  }
  unit->aiActionIndex = enemy->aiActionIndex;
  unit->classId = 0;
  unit->id = enemyId < ENEMY_ID_WIDE ? enemyId : ENEMY_ID_WIDE;
  unit->enemyId = enemyId;
#ifdef UBFIX
  Unit_CalculateBaseElements(unitId, unit->baseElement);
#else
  Unit_CalculateBaseElements(unitId, (s16 (*)[2])unit->baseElement);
#endif
  Unit_Calculate(unitId);
  unit->side = BATTLE_SIDE_ENEMY;
  switch (unit->id) {
  case ENEMY_VENUS_DJINNI_QUARTZ:
  case ENEMY_VENUS_DJINNI_VINE:
  case ENEMY_MERCURY_DJINNI_SLEET:
  case ENEMY_MERCURY_DJINNI_SPRITZ:
  case ENEMY_MERCURY_DJINNI_HAIL:
  case ENEMY_MERCURY_DJINNI_DEW:
  case ENEMY_MARS_DJINNI_FORGE:
  case ENEMY_MARS_DJINNI_CORONA:
  case ENEMY_MARS_DJINNI_FLASH:
  case ENEMY_JUPITER_DJINNI_BREEZE:
  case ENEMY_JUPITER_DJINNI_ZEPHYR:
  case ENEMY_JUPITER_DJINNI_SQUALL:
  case ENEMY_JUPITER_DJINNI_LUFF:
    unit->side = BATTLE_SIDE_PARTY;
    break;
  }
  return 1;
}

// The party: the FLAG_IN_PARTY flags say who is in it, and
// gSaveBlock.party lists them in order.

/// Returns the number of party members, counted from its FLAG_IN_PARTY flags.
s32 Party_CountMembers(void) {
  s32 unitId;
  s32 count;

  count = 0;
  unitId = 0;
  do {
    if (GameFlag_Get(FLAG_IN_PARTY(unitId)) != 0)
      count++;
    unitId++;
  } while (unitId <= PIERS);
  return count;
}

/// Adds character `unitId` to the end of the party: sets its game flag and
/// appends it to gSaveBlock.party unless it is already listed.
/// Returns the party size. Called by the events where a character joins, by
/// the party member chooser and the File Screen, and by the debug presets.
s32 Party_AddMember(s32 unitId) {
  s32 partySize = Party_CountMembers();
  s32 partyIndex;

  GameFlag_Set(FLAG_IN_PARTY(unitId));
  partyIndex = 0;
  while (partyIndex < partySize) {
    if (gSaveBlock.party[partyIndex] == unitId)
      return partySize;
    partyIndex++;
  }
  gSaveBlock.party[partyIndex] = unitId;
  return partySize + 1;
}

/// Takes character `unitId` out of the party: clears its game flag and closes
/// the gap it leaves in gSaveBlock.party. Returns the party size.
/// Called by the events where a character leaves, by the party member chooser
/// and the File Screen, and by the debug presets.
s32 Party_RemoveMember(s32 unitId) {
  s32 partySize = Party_CountMembers();
  s32 removedIndex;
  s32 partyIndex;

  GameFlag_Clear(FLAG_IN_PARTY(unitId));
  for (removedIndex = 0; removedIndex < partySize; removedIndex++) {
    if (gSaveBlock.party[removedIndex] == unitId)
      break;
  }
  for (partyIndex = removedIndex; partyIndex < partySize - 1; partyIndex++)
    gSaveBlock.party[partyIndex] = gSaveBlock.party[partyIndex + 1];
  return Party_CountMembers();
}

/// Writes the party members to `unitIds`, ending with BATTLE_UNIT_LIST_END, and
/// returns how many there are. Every screen that lists the party starts here:
/// the menus, the shops, the inn and the party inventory searches.
s32 Party_ListMembers(s16 *unitIds) {
  s32 count = 0;

  if (unitIds != NULL) {
    s32 index;

    count = Party_CountMembers();
    index = 0;
    if (count != 0) {
      do {
        *unitIds++ = gSaveBlock.party[index];
        index++;
      } while (index != count);
    }
    *unitIds = BATTLE_UNIT_LIST_END;
  }
  return count;
}

/// Adds `amount` to the party's coins, kept between 0 and 999999, and returns
/// the new total. Called by the shops, the inn and the sanctum to charge,
/// by the battle spoils to pay, and by the Lucky Dice game.
s32 Party_AdjustCoins(s32 amount) {
  s32 value;
  struct SaveBlock *work;
  struct SaveBlock *store;

  work = &gSaveBlock;
  value = work->coins;
  value += amount;
  store = work;
  if (value > 999999) {
    value = 999999;
  }
  if (value < 0) {
    value = 0;
  }
  work = store;
  work->coins = value;
  return value;
}

/// The party's Djinn recovery table as the summon list reads it: a mask of
/// summons, bit n for summon n.
struct TradeFlags {
  /// Bit n set: the party's Djinn meet summon n's requirement, as
  /// BattleSummon_UpdateAvailability last worked it out.
  u32 flags;
};

/// Each adds `amount` to a save block counter, kept between 0 and `max`, and
/// returns the new value. The shops call the two: each purchase adds its
/// price to the credit, and each Game Ticket given spends credit and counts
/// one more gift.
#define PARTY_DEFINE_ADJUST(name, field, max)                                  \
  s32 name(s32 amount) {                                                       \
    s32 value;                                                                 \
    struct SaveBlock *progress = &gSaveBlock;                                  \
                                                                               \
    value = progress->field;                                                   \
    value += amount;                                                           \
    if (value > max)                                                           \
      value = max;                                                             \
    if (value < 0)                                                             \
      value = 0;                                                               \
    progress->field = value;                                                   \
    return value;                                                              \
  }

PARTY_DEFINE_ADJUST(Party_AdjustShopCredit, shopCredit, 999999)
PARTY_DEFINE_ADJUST(Party_AdjustShopGifts, shopGifts, 28)

/// Writes the summons whose bit is set in the first word of the party's Djinn
/// table to `output`, in menu order, ending with SUMMON_END. Returns how many.
/// Called by BattleSummonMenu_Run to list the battle's Summon command.
/// The bits are those BattleSummon_UpdateAvailability sets at the battle's
/// start and each round. `output` needs room for 17 bytes: up to 16 summons
/// and SUMMON_END.
s32 Summon_ListLearned(u8 *output) {
  u8 *source = (u8 *)gSummon_OrderList;
  u8 *end = (u8 *)gSummon_OrderList + 15;
  s32 count = 0;

  do {
    u8 value = *source++;
    if ((((struct TradeFlags *)Djinn_GetRecoveryTable(0))->flags &
         (1 << value)) != 0) {
      *output++ = value;
      count++;
    }
  } while (source <= end);
  *output = SUMMON_END;
  return count;
}

/// Returns summon `summonId`'s definition, or NULL past the sixteenth. Reached
/// only through GAME.S, as SummonDefinition_Get.
const struct SummonDefinition *SummonDefinition_GetNear(u32 summonId) {
  if (summonId > 15)
    return NULL;
  return &gSummon_DefinitionTable[summonId];
}

#undef ENEMY_SUFFIX_FIRST
#undef ENEMY_SUFFIX_LAST
#undef PARTY_DEFINE_ADJUST
