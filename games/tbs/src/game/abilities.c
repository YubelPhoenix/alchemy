/// @file
/// The 519 abilities, by ability id: Psynergy, the party's and enemies'
/// moves, item uses, Djinn and summons. Each name is the English release's
/// (MsgAbilityName plus the ability's number).

#include "game.h"

// clang-format off
const struct AbilityDefinition gAbilityDefinitions[] = {
    // Nothing
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_NONE,
        .range = 1,
    },
    // Attack
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_NONE,
        .range = 1,
    },
    // Defend
    {
        .targetMode = ABILITY_TARGET_SELF,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DEFEND,
        .range = 1,
    },
    // Quake
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .icon = 1,
        .range = 2,
        .ppCost = 4,
        .power = 12,
    },
    // Earthquake
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .icon = 2,
        .range = 3,
        .ppCost = 7,
        .power = 35,
    },
    // Quake Sphere
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .icon = 3,
        .range = 4,
        .ppCost = 15,
        .power = 65,
    },
    // Spire
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .icon = 4,
        .range = 1,
        .ppCost = 5,
        .power = 40,
    },
    // Clay Spire
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .icon = 5,
        .range = 2,
        .ppCost = 13,
        .power = 85,
    },
    // Stone Spire
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .icon = 6,
        .range = 2,
        .ppCost = 22,
        .power = 160,
    },
    // Gaia
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .icon = 7,
        .range = 2,
        .ppCost = 7,
        .power = 40,
    },
    // Mother Gaia
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .icon = 8,
        .range = 3,
        .ppCost = 17,
        .power = 100,
    },
    // Grand Gaia
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .icon = 9,
        .range = 3,
        .ppCost = 32,
        .power = 200,
    },
    // Growth
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .icon = 10,
        .range = 1,
        .ppCost = 4,
        .power = 25,
        .fieldPsynergy = 12,
    },
    // Mad Growth
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .icon = 11,
        .range = 2,
        .ppCost = 10,
        .power = 60,
    },
    // Wild Growth
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .icon = 12,
        .range = 3,
        .ppCost = 19,
        .power = 110,
    },
    // Thorn
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .icon = 13,
        .range = 2,
        .ppCost = 6,
        .power = 35,
    },
    // Briar
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .icon = 14,
        .range = 2,
        .ppCost = 11,
        .power = 70,
    },
    // Nettle
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .icon = 15,
        .range = 3,
        .ppCost = 23,
        .power = 140,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // Frost
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MERCURY,
        .icon = 16,
        .range = 2,
        .ppCost = 5,
        .power = 20,
        .fieldPsynergy = 6,
    },
    // Tundra
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MERCURY,
        .icon = 17,
        .range = 2,
        .ppCost = 8,
        .power = 45,
    },
    // Glacier
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MERCURY,
        .icon = 18,
        .range = 2,
        .ppCost = 15,
        .power = 100,
    },
    // Ice
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MERCURY,
        .icon = 19,
        .range = 1,
        .ppCost = 5,
        .power = 35,
    },
    // Ice Horn
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MERCURY,
        .icon = 20,
        .range = 2,
        .ppCost = 11,
        .power = 70,
    },
    // Ice Missile
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MERCURY,
        .icon = 21,
        .range = 2,
        .ppCost = 23,
        .power = 160,
    },
    // Prism
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MERCURY,
        .icon = 22,
        .range = 2,
        .ppCost = 7,
        .power = 40,
    },
    // Hail Prism
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MERCURY,
        .icon = 23,
        .range = 3,
        .ppCost = 16,
        .power = 90,
    },
    // Freeze Prism
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MERCURY,
        .icon = 24,
        .range = 3,
        .ppCost = 31,
        .power = 190,
    },
    // Douse
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MERCURY,
        .icon = 28,
        .range = 2,
        .ppCost = 5,
        .power = 25,
        .fieldPsynergy = 5,
    },
    // Drench
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MERCURY,
        .icon = 29,
        .range = 2,
        .ppCost = 10,
        .power = 60,
    },
    // Deluge
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MERCURY,
        .icon = 30,
        .range = 3,
        .ppCost = 20,
        .power = 120,
    },
    // Froth
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MERCURY,
        .icon = 25,
        .range = 2,
        .ppCost = 5,
        .power = 28,
    },
    // Froth Sphere
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MERCURY,
        .icon = 26,
        .range = 3,
        .ppCost = 12,
        .power = 65,
    },
    // Froth Spiral
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MERCURY,
        .icon = 27,
        .range = 4,
        .ppCost = 31,
        .power = 150,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // Flare
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 31,
        .range = 2,
        .ppCost = 4,
        .power = 15,
    },
    // Flare Wall
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 32,
        .range = 2,
        .ppCost = 7,
        .power = 40,
    },
    // Flare Storm
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 33,
        .range = 2,
        .ppCost = 12,
        .power = 80,
    },
    // Fire
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 34,
        .range = 2,
        .ppCost = 6,
        .power = 35,
    },
    // Fireball
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 35,
        .range = 3,
        .ppCost = 12,
        .power = 65,
    },
    // Inferno
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 36,
        .range = 3,
        .ppCost = 23,
        .power = 140,
    },
    // Volcano
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 37,
        .range = 1,
        .ppCost = 6,
        .power = 45,
    },
    // Eruption
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 38,
        .range = 2,
        .ppCost = 14,
        .power = 90,
    },
    // Pyroclasm
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 39,
        .range = 3,
        .ppCost = 29,
        .power = 180,
    },
    // Blast
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 40,
        .range = 2,
        .ppCost = 5,
        .power = 25,
    },
    // Mad Blast
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 41,
        .range = 2,
        .ppCost = 9,
        .power = 50,
    },
    // Fiery Blast
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 42,
        .range = 3,
        .ppCost = 19,
        .power = 110,
    },
    // Blast
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 43,
        .range = 2,
        .ppCost = 7,
        .power = 40,
    },
    // Nova
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 44,
        .range = 3,
        .ppCost = 13,
        .power = 70,
    },
    // Supernova
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 45,
        .range = 4,
        .ppCost = 31,
        .power = 150,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // Bolt
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 46,
        .range = 1,
        .ppCost = 4,
        .power = 20,
    },
    // Flash Bolt
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 47,
        .range = 2,
        .ppCost = 7,
        .power = 40,
    },
    // Blue Bolt
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 48,
        .range = 2,
        .ppCost = 14,
        .power = 90,
    },
    // Ray
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 49,
        .range = 2,
        .ppCost = 6,
        .power = 35,
    },
    // Storm Ray
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 50,
        .range = 2,
        .ppCost = 10,
        .power = 65,
    },
    // Destruct Ray
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 51,
        .range = 2,
        .ppCost = 21,
        .power = 150,
    },
    // Plasma
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 52,
        .range = 2,
        .ppCost = 8,
        .power = 45,
    },
    // Shine Plasma
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 53,
        .range = 3,
        .ppCost = 18,
        .power = 100,
    },
    // Spark Plasma
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 54,
        .range = 4,
        .ppCost = 37,
        .power = 180,
    },
    // Slash
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 55,
        .range = 1,
        .ppCost = 4,
        .power = 25,
    },
    // Wind Slash
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 56,
        .range = 2,
        .ppCost = 9,
        .power = 50,
    },
    // Sonic Slash
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 57,
        .range = 3,
        .ppCost = 20,
        .power = 120,
    },
    // Whirlwind
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 58,
        .range = 2,
        .ppCost = 5,
        .power = 20,
        .fieldPsynergy = 14,
    },
    // Tornado
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 59,
        .range = 3,
        .ppCost = 14,
        .power = 80,
    },
    // Tempest
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 60,
        .range = 3,
        .ppCost = 27,
        .power = 160,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // Aura (TLA, learned only by Another Vale Jenna)
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_MARS,
        .icon = 160,
        .range = ABILITY_RANGE_ALL,
        .ppCost = 7,
        .power = 50,
    },
    // Healing Aura (TLA, learned only by Another Vale Jenna)
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_MARS,
        .icon = 161,
        .range = ABILITY_RANGE_ALL,
        .ppCost = 11,
        .power = 100,
    },
    // Cool Aura (TLA, learned only by Another Vale Jenna)
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_MARS,
        .icon = 162,
        .range = ABILITY_RANGE_ALL,
        .ppCost = 16,
        .power = 200,
    },
    // Cure
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_VENUS,
        .icon = 61,
        .range = 1,
        .ppCost = 3,
        .power = 70,
    },
    // Cure Well
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_VENUS,
        .icon = 62,
        .range = 1,
        .ppCost = 7,
        .power = 150,
    },
    // Potent Cure
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_VENUS,
        .icon = 63,
        .range = 1,
        .ppCost = 10,
        .power = 300,
    },
    // Ply
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_MERCURY,
        .icon = 64,
        .range = 1,
        .ppCost = 4,
        .power = 100,
        .fieldPsynergy = 3,
    },
    // Ply Well
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_MERCURY,
        .icon = 65,
        .range = 1,
        .ppCost = 8,
        .power = 200,
        .fieldPsynergy = 3,
    },
    // Pure Ply
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_MERCURY,
        .icon = 66,
        .range = 1,
        .ppCost = 12,
        .power = 1000,
        .fieldPsynergy = 3,
    },
    // Wish
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_MERCURY,
        .icon = 67,
        .range = ABILITY_RANGE_ALL,
        .ppCost = 9,
        .power = 80,
    },
    // Wish Well
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_MERCURY,
        .icon = 68,
        .range = ABILITY_RANGE_ALL,
        .ppCost = 13,
        .power = 160,
    },
    // Pure Wish
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_MERCURY,
        .icon = 69,
        .range = ABILITY_RANGE_ALL,
        .ppCost = 20,
        .power = 400,
    },
    // Cure Poison
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_CURE_POISON,
        .icon = 70,
        .range = 1,
        .ppCost = 2,
    },
    // Restore
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_RESTORE,
        .icon = 71,
        .range = 1,
        .ppCost = 3,
    },
    // Revive
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_REVIVE,
        .icon = 72,
        .range = 1,
        .ppCost = 15,
    },
    // Impact
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_ATTACK_UP_2,
        .icon = 73,
        .range = 1,
        .ppCost = 7,
    },
    // High Impact
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_ATTACK_UP,
        .icon = 74,
        .range = ABILITY_RANGE_ALL,
        .ppCost = 12,
    },
    // Dull
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_ATTACK_DOWN_2,
        .icon = 75,
        .range = 1,
        .ppCost = 6,
    },
    // Blunt
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_ATTACK_DOWN,
        .icon = 76,
        .range = 2,
        .ppCost = 11,
    },
    // Guard
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_DEFENSE_UP_2,
        .icon = 77,
        .range = 1,
        .ppCost = 3,
    },
    // Protect
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_DEFENSE_UP,
        .icon = 78,
        .range = ABILITY_RANGE_ALL,
        .ppCost = 5,
    },
    // Impair
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN_2,
        .icon = 79,
        .range = 1,
        .ppCost = 4,
    },
    // Debilitate
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN,
        .icon = 80,
        .range = 2,
        .ppCost = 6,
    },
    // Ward
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_RESISTANCE_UP_2,
        .icon = 81,
        .range = 1,
        .ppCost = 3,
    },
    // Resist
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_RESISTANCE_UP,
        .icon = 82,
        .range = ABILITY_RANGE_ALL,
        .ppCost = 5,
    },
    // Weaken
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_RESISTANCE_DOWN_2,
        .icon = 83,
        .range = 1,
        .ppCost = 4,
    },
    // Enfeeble
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_RESISTANCE_DOWN,
        .icon = 84,
        .range = 2,
        .ppCost = 6,
    },
    // Taint
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_POISON,
        .range = 1,
        .ppCost = 4,
    },
    // Poison
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_VENOM,
        .range = 1,
        .ppCost = 6,
    },
    // Delude
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_DELUSION,
        .icon = 85,
        .range = 2,
        .ppCost = 4,
    },
    // Confuse
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_CONFUSION,
        .range = 2,
        .ppCost = 6,
    },
    // Charm
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_CHARM,
        .range = 1,
        .ppCost = 9,
    },
    // Paralyze
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_STUN,
        .range = 1,
        .ppCost = 7,
    },
    // Sleep
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_SLEEP,
        .icon = 86,
        .range = 2,
        .ppCost = 5,
    },
    // Bind
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_SEAL,
        .icon = 87,
        .range = 1,
        .ppCost = 4,
    },
    // Haunt
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_HAUNT,
        .icon = 88,
        .range = 2,
        .ppCost = 5,
    },
    // Curse
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_CURSE,
        .icon = 90,
        .range = 1,
        .ppCost = 6,
    },
    // Condemn
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_INSTANT_DEATH,
        .icon = 89,
        .range = 1,
        .ppCost = 8,
    },
    // Drain
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_DRAIN_HP,
        .icon = 91,
        .range = 1,
        .ppCost = 3,
        .power = 50,
    },
    // Psy Drain
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_DRAIN_PP,
        .icon = 92,
        .range = 1,
        .power = 15,
    },
    // Break
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_BREAK,
        .icon = 93,
        .range = ABILITY_RANGE_ALL,
        .ppCost = 5,
    },
    // Regenerate. Ashfall finishes it (battle/regenerate.c): the original
    // left it out of reach with no icon, and its power of 60 hurt the ally
    // it was cast on, so it has Wish's icon and no power.
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_REGENERATE,
        .icon = 67,
        .range = 1,
        .ppCost = 4,
    },
    // Reflect
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_REFLECT,
        .icon = 94,
        .range = 1,
        .ppCost = 5,
    },
    // ?
    // Djinn's Grace (Ashfall): a Djinni heals every ally and leaves each
    // regenerating (regenerate.c); unused Djinn Heal animation.
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_MERCURY,
        .icon = 69,
        .range = ABILITY_RANGE_ALL,
        .ppCost = 16,
        .power = 250,
        .effect = ABILITY_EFFECT_REGENERATE,
    },
    // ?
    // Ember Burst (Ashfall): Early tactical Mars bursts on up to three foes that lower their
    // Resistance; unused Target Bursts.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 33,
        .range = 2,
        .ppCost = 8,
        .power = 50,
        .effect = ABILITY_EFFECT_RESISTANCE_DOWN,
    },
    // ?
    // Sky Breaker (Ashfall): a leaping blow through half the foe's Defense;
    // the unused Severe Blow leap.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MARS,
        .icon = 134,
        .range = 1,
        .ppCost = 9,
        .power = 45,
        .effect = ABILITY_EFFECT_HALVE_DEFENSE,
    },
    // ?
    // Rune Strike (Ashfall): a blow through a rune that seals the foe's
    // Psynergy; unused Triangle Strike.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .icon = 87,
        .range = 1,
        .ppCost = 8,
        .power = 40,
        .effect = ABILITY_EFFECT_SEAL,
    },
    // ?
    // Starfall (Ashfall): stars gather, strike and daze every foe (Delusion);
    // unused Swirling Stars.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 54,
        .range = 4,
        .ppCost = 22,
        .power = 100,
        .effect = ABILITY_EFFECT_DELUSION,
    },
    // ?
    // Vertigo (Ashfall): confuses every foe, where Confuse takes three;
    // unused Orbiting Spirals.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_CONFUSION,
        .icon = 85,
        .range = ABILITY_RANGE_ALL,
        .ppCost = 10,
    },
    // ?
    // Death Knell (Ashfall): curses one foe; unused Orbiting Skulls. For
    // enemies only, so it never stands beside the party's Curse.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_CURSE,
        .icon = 89,
        .range = 1,
        .ppCost = 10,
    },
    // Falling Wind (Ashfall): Mia's two-part move, after the leaf-and-wind
    // ability she uses in a pre-release screenshot. This is its storm, on
    // every enemy, slowing them; its revive (139) follows at once.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_AGILITY_DOWN,
        .icon = 72,
        .range = 4,
        .ppCost = 34,
        .power = 130,
    },
    // The commander's custom Judgment-style finishing move (Kaiserdammerung slot).
    // This is the ANIMATED attack, ABILITY_P_STORM_SUMMON, staged through
    // the summon sequence with her figure. Do not balance only the unused
    // ABILITY_P_STORM row at the end of the ability table.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 3,
        .power = 640,
    },
    // Falling Wind's revive (Ashfall): the leaves settle on every fallen ally,
    // who rises at half HP. Played after the storm (137) by
    // FallingWind_RunAfterAction; nobody learns it, and it costs nothing.
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_REVIVE_HALF,
        .icon = 72,
        .range = ABILITY_RANGE_ALL,
    },
    // Move
    {
        .targetMode = ABILITY_TARGET_ONE,
        .flags = ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_MARS,
        .icon = 95,
        .range = 1,
        .ppCost = 2,
        .fieldPsynergy = 1,
    },
    // Mind Read
    {
        .targetMode = ABILITY_TARGET_ONE,
        .flags = ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_JUPITER,
        .icon = 96,
        .range = 1,
        .ppCost = 1,
        .fieldPsynergy = 2,
    },
    // Force
    {
        .targetMode = ABILITY_TARGET_ONE,
        .flags = ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_NONE,
        .icon = 97,
        .range = 1,
        .ppCost = 2,
        .fieldPsynergy = 4,
    },
    // Lift
    {
        .targetMode = ABILITY_TARGET_ONE,
        .flags = ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_MERCURY,
        .icon = 98,
        .range = 1,
        .ppCost = 2,
        .fieldPsynergy = 7,
    },
    // Reveal
    {
        .targetMode = ABILITY_TARGET_ONE,
        .flags = ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_JUPITER,
        .icon = 99,
        .range = 1,
        .ppCost = 1,
        .fieldPsynergy = 8,
    },
    // Halt
    {
        .targetMode = ABILITY_TARGET_ONE,
        .flags = ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_JUPITER,
        .icon = 100,
        .range = 1,
        .ppCost = 2,
        .fieldPsynergy = 9,
    },
    // Cloak
    {
        .targetMode = ABILITY_TARGET_ONE,
        .flags = ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_MERCURY,
        .icon = 101,
        .range = 1,
        .ppCost = 1,
        .fieldPsynergy = 10,
    },
    // Carry
    {
        .targetMode = ABILITY_TARGET_ONE,
        .flags = ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_VENUS,
        .icon = 102,
        .range = 1,
        .ppCost = 2,
        .fieldPsynergy = 11,
    },
    // Catch
    {
        .targetMode = ABILITY_TARGET_ONE,
        .flags = ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_VENUS,
        .icon = 103,
        .range = 1,
        .ppCost = 1,
        .fieldPsynergy = 13,
    },
    // Retreat
    {
        .targetMode = ABILITY_TARGET_ONE,
        .flags = ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_VENUS,
        .icon = 156,
        .range = 1,
        .ppCost = 6,
        .fieldPsynergy = 15,
    },
    // Avoid
    {
        .targetMode = ABILITY_TARGET_ONE,
        .flags = ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_MERCURY,
        .icon = 157,
        .range = 1,
        .ppCost = 5,
        .fieldPsynergy = 16,
    },
    // Outer Space (Ashfall): Heart's stronger version, her revenge on Matthew.
    // Isaac, with Matthew's face, takes more (BattleAbility_ApplyToTarget).
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_SUMMON,
        .element = ELEMENT_MARS,
        .range = 6,
        .power = 240,
    },
    // Healing Gust (Dark Dawn): Karis's Jupiter healing Psynergy.
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_JUPITER,
        .icon = 68,
        .range = ABILITY_RANGE_ALL,
        .ppCost = 14,
        .power = 160,
    },
    // Bond: Isaac's (battle/added_effects.c).
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .icon = 77,
        .range = 1,
        .ppCost = 6,
    },
    // Twin Blades: Isaac and Garet (battle/duo.c)
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .icon = 137,
        .range = 1,
        .ppCost = 16,
        .power = 55,
    },
    // Frozen Earth: Isaac and Mia
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .icon = 6,
        .range = 2,
        .ppCost = 20,
        .power = 110,
    },
    // Firestorm: Garet and Ivan
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 44,
        .range = 3,
        .ppCost = 22,
        .power = 95,
    },
    // Ice Storm: Mia and Ivan
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MERCURY,
        .icon = 23,
        .range = 3,
        .ppCost = 24,
        .power = 95,
    },
    // Steam Burst: Mia and Garet
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MERCURY,
        .icon = 26,
        .range = 3,
        .ppCost = 24,
        .power = 95,
    },
    // Dust Storm: Ivan and Isaac
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 59,
        .range = 2,
        .ppCost = 20,
        .power = 110,
    },
    // Dragon Cloud
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 117,
        .range = 1,
        .ppCost = 6,
        .power = 80,
    },
    // Demon Night
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_HAUNT,
        .icon = 119,
        .range = 2,
        .ppCost = 12,
        .power = 60,
    },
    // Helm Splitter
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_INSTANT_DEATH,
        .icon = 116,
        .range = 1,
        .ppCost = 8,
        .power = 30,
    },
    // Quick Strike
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .icon = 118,
        .range = 1,
        .ppCost = 12,
        .power = 18,
    },
    // Rockfall
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .icon = 104,
        .range = 2,
        .ppCost = 5,
        .power = 30,
    },
    // Rockslide
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .icon = 105,
        .range = 3,
        .ppCost = 15,
        .power = 90,
    },
    // Avalanche
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .icon = 106,
        .range = 3,
        .ppCost = 30,
        .power = 160,
    },
    // Lava Shower
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 107,
        .range = 1,
        .ppCost = 4,
        .power = 40,
    },
    // Molten Bath
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 108,
        .range = 2,
        .ppCost = 12,
        .power = 70,
    },
    // Magma Storm
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 109,
        .range = 3,
        .ppCost = 27,
        .power = 120,
    },
    // Demon Spear
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_ATTACK_UP_2,
        .icon = 110,
        .range = 1,
        .ppCost = 7,
    },
    // Angel Spear
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_ATTACK_UP,
        .icon = 111,
        .range = ABILITY_RANGE_ALL,
        .ppCost = 12,
    },
    // Guardian
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_DEFENSE_UP_2,
        .icon = 114,
        .range = 1,
        .ppCost = 3,
    },
    // Protector
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_DEFENSE_UP,
        .icon = 115,
        .range = ABILITY_RANGE_ALL,
        .ppCost = 5,
    },
    // Magic Shell
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_RESISTANCE_UP_2,
        .icon = 112,
        .range = 1,
        .ppCost = 3,
    },
    // Magic Shield
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_RESISTANCE_UP,
        .icon = 113,
        .range = ABILITY_RANGE_ALL,
        .ppCost = 5,
    },
    // Death Plunge
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_STUN,
        .icon = 134,
        .range = 1,
        .ppCost = 14,
        .power = 40,
    },
    // Shuriken
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .icon = 135,
        .range = 2,
        .ppCost = 8,
        .power = 8,
    },
    // Annihilation
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_INSTANT_DEATH,
        .icon = 133,
        .range = 1,
        .ppCost = 18,
        .power = 15,
    },
    // Punji
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .icon = 120,
        .range = 2,
        .ppCost = 7,
        .power = 45,
    },
    // Punji Trap
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .icon = 121,
        .range = 2,
        .ppCost = 13,
        .power = 85,
    },
    // Punji Strike
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .icon = 122,
        .range = 3,
        .ppCost = 24,
        .power = 150,
    },
    // Fire Bomb
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 123,
        .range = 2,
        .ppCost = 5,
        .power = 35,
    },
    // Cluster Bomb
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 124,
        .range = 3,
        .ppCost = 11,
        .power = 65,
    },
    // Carpet Bomb
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 125,
        .range = 4,
        .ppCost = 29,
        .power = 130,
    },
    // Gale
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 126,
        .range = 2,
        .ppCost = 3,
        .power = 18,
        .fieldPsynergy = 14,
    },
    // Typhoon
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 127,
        .range = 3,
        .ppCost = 12,
        .power = 75,
    },
    // Hurricane
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 128,
        .range = 3,
        .ppCost = 25,
        .power = 150,
    },
    // Thunderclap
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 129,
        .range = 2,
        .ppCost = 9,
        .power = 50,
    },
    // Thunderbolt
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 130,
        .range = 3,
        .ppCost = 19,
        .power = 110,
    },
    // Thunderstorm
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 131,
        .range = 4,
        .ppCost = 39,
        .power = 190,
    },
    // Mist
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_DELUSION,
        .icon = 132,
        .range = 2,
        .ppCost = 4,
    },
    // Ragnarok
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .icon = 137,
        .range = 1,
        .ppCost = 7,
        .power = 35,
    },
    // Cutting Edge
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MERCURY,
        .icon = 136,
        .range = 1,
        .ppCost = 5,
        .power = 32,
    },
    // Heat Wave
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MARS,
        .icon = 138,
        .range = 1,
        .ppCost = 6,
        .power = 33,
    },
    // Astral Blast
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_JUPITER,
        .icon = 158,
        .range = 1,
        .ppCost = 5,
        .power = 32,
    },
    // Planet Diver
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MARS,
        .icon = 139,
        .range = 1,
        .ppCost = 7,
        .power = 36,
    },
    // Twin Blades, Garet's part
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MARS,
        .icon = 138,
        .range = 1,
        .power = 8,
    },
    // Frozen Earth, Mia's part
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MERCURY,
        .icon = 21,
        .range = 2,
        .power = 66,
    },
    // Firestorm, Ivan's part
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 59,
        .range = 3,
        .power = 57,
    },
    // Ice Storm, Ivan's part
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_JUPITER,
        .icon = 53,
        .range = 3,
        .power = 57,
    },
    // Steam Burst, Garet's part
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .icon = 42,
        .range = 3,
        .power = 57,
    },
    // Dust Storm, Isaac's part
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .icon = 13,
        .range = 2,
        .power = 66,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // Vengeance (TLA ability 529)
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_VENGEANCE,
        .range = 1,
        .power = 71,
    },
    // Terra Strike
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .range = 1,
        .power = 20,
    },
    // Poison Cloud
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_POISON,
        .range = 1,
        .power = 55,
    },
    // Deadly Poison
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_VENOM,
        .range = 1,
        .power = 53,
    },
    // Mortal Danger
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_INSTANT_DEATH,
        .range = 1,
        .power = 28,
    },
    // Bad Omen
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_HAUNT,
        .range = 1,
        .power = 43,
    },
    // Life Nourish
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DRAIN_HP,
        .range = 1,
        .power = 25,
    },
    // Aqua Sock
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MERCURY,
        .range = 1,
        .power = 42,
    },
    // Blizzard
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_ATTACK_DOWN_2,
        .range = 1,
        .power = 18,
    },
    // Frost Bite
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_STUN,
        .range = 1,
        .power = 28,
    },
    // Drown
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_INSTANT_DEATH,
        .range = 1,
        .power = 47,
    },
    // Life Leech
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_DRAIN_HP,
        .range = 1,
        .power = 29,
    },
    // Psy Leech
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_PSY_LEECH,
        .range = 1,
        .power = 22,
    },
    // Broil
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MARS,
        .range = 1,
        .power = 23,
    },
    // Meltdown
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN_2,
        .range = 1,
        .power = 47,
    },
    // Heat Mirage
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 1,
        .power = 21,
    },
    // Barrage
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_STUN,
        .range = 1,
        .power = 20,
    },
    // Demon Fire
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_HAUNT,
        .range = 1,
        .power = 60,
    },
    // Acid Bath
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_ATTACK_DOWN_2,
        .range = 1,
        .power = 34,
    },
    // Vorpal Slash
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_JUPITER,
        .range = 1,
        .power = 16,
    },
    // Stun Voltage
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_STUN,
        .range = 1,
        .power = 12,
    },
    // Blinding Smog
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 1,
        .power = 49,
    },
    // Murk
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_SLEEP,
        .range = 1,
        .power = 10,
    },
    // Cyclone Slash
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_RESISTANCE_DOWN_2,
        .range = 1,
        .power = 38,
    },
    // Psyphon Seal
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_SEAL,
        .range = 1,
        .power = 14,
    },
    // Rapid Smash
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_DOUBLE_BLOW_60,
        .range = 1,
        .power = 9,
    },
    // Sonic Smash
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_TRIPLE_BLOW_60,
        .range = 1,
    },
    // Asura
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_HALVE_DEFENSE,
        .range = 1,
        .power = 64,
    },
    // Titan Blade
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .range = 1,
        .power = 70,
    },
    // Shining Star
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 1,
        .power = 57,
    },
    // Dawnbreak (Ashfall): the Sealed Sol Blade's Unleash, in an empty slot. A
    // sunfire blow that outdoes Titan Blade, drawn with Blade Rain, swords the
    // original game drew but never showed (ability_staging.c).
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MARS,
        .range = 1,
        .power = 80,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // Herb
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 50,
    },
    // Nut
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 200,
    },
    // Vial
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 500,
    },
    // Potion
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 9999,
    },
    // Soothing Water
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 9999,
    },
    // Psy Crystal
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_PP,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 9999,
    },
    // Antidote
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_CURE_POISON,
        .range = 1,
    },
    // Elixir
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_RESTORE,
        .range = 1,
    },
    // Water of Life
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_REVIVE,
        .range = 1,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // Power Bread
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 8,
    },
    // Cookie
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 6,
    },
    // Apple
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 5,
    },
    // Hard Nut
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 3,
    },
    // Mint
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 5,
    },
    // Lucky Pepper
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 2,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // Smoke Bomb
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 1,
    },
    // Sleep Bomb
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_SLEEP,
        .range = 1,
    },
    // Adept Ring
    {
        .targetMode = ABILITY_TARGET_SELF,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_PP,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 7,
    },
    // Corn
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_FIELD | ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 100,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // Flint
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_GROUND,
        .range = 1,
    },
    // Granite
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_VENOM,
        .range = 1,
        .power = 75,
    },
    // Quartz
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DRAIN_HALF_HP,
        .range = 1,
        .power = 60,
    },
    // Vine
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .range = 1,
        .power = 20,
    },
    // Sap
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_AGILITY_DOWN,
        .range = ABILITY_RANGE_ALL,
    },
    // Ground
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT_ONLY,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DEFEND,
        .range = ABILITY_RANGE_ALL,
    },
    // Bane
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_REVIVE_HALF,
        .range = 1,
    },
    // Cairn
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_RESISTANCE_DOWN_2,
        .range = ABILITY_RANGE_ALL,
    },
    // Root
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_REGENERATE,
        .range = ABILITY_RANGE_ALL,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // Fizz
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_HEAL_HP_30,
        .range = ABILITY_RANGE_ALL,
    },
    // Sleet
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_REVIVE_80,
        .range = 1,
    },
    // Mist
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_CURE_ALL,
        .range = ABILITY_RANGE_ALL,
    },
    // Spritz
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_ATTACK_DOWN_2,
        .range = 1,
        .power = 40,
    },
    // Hail
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_HEAL_HP_60,
        .range = 1,
    },
    // Tonic
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN_2,
        .range = 1,
        .power = 50,
    },
    // Dew
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_SLEEP,
        .range = 1,
        .power = 16,
    },
    // Tide
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_BREAK,
        .range = 1,
        .power = 45,
    },
    // Hoar
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_REFLECT,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // Forge
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_DEFENSE_UP_2,
        .range = ABILITY_RANGE_ALL,
    },
    // Fever
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT_ONLY,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_TOTAL_DEFENSE,
        .range = ABILITY_RANGE_ALL,
    },
    // Corona
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_PP,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_HEAL_PP_7,
        .range = ABILITY_RANGE_ALL,
    },
    // Scorch
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 1,
        .power = 40,
    },
    // Ember
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_ATTACK_UP_2,
        .range = ABILITY_RANGE_ALL,
    },
    // Flash
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_HALVE_DEFENSE,
        .range = 1,
        .power = 40,
    },
    // Torch
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_STUN,
        .range = 1,
        .power = 65,
    },
    // Slag
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_INSTANT_DEATH,
        .range = 1,
        .power = 60,
    },
    // Wick
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_TRIPLE_BLOW_60,
        .range = 1,
        .power = 30,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // Gust
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_RESISTANCE_UP_2,
        .range = ABILITY_RANGE_ALL,
    },
    // Breeze
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_AGILITY_UP,
        .range = ABILITY_RANGE_ALL,
    },
    // Zephyr
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_STUN,
        .range = 1,
        .power = 17,
    },
    // Smog
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_DOUBLE_BLOW_60,
        .range = 1,
        .power = 13,
    },
    // Kite
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 1,
        .power = 75,
    },
    // Squall
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_SEAL_2_TURNS,
        .range = 1,
    },
    // Luff
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT_ONLY,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_ACT_TWICE,
        .range = 1,
    },
    // Hush
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_DRAIN_PP,
        .range = 1,
        .power = 40,
    },
    // Umbra
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_CURSE,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // =
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // Venus
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_SUMMON,
        .element = ELEMENT_VENUS,
        .icon = 140,
        .range = 6,
        .power = 30,
    },
    // Ramses
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_SUMMON,
        .element = ELEMENT_VENUS,
        .icon = 141,
        .range = 6,
        .power = 60,
    },
    // Cybele
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_SUMMON,
        .element = ELEMENT_VENUS,
        .icon = 142,
        .range = 6,
        .power = 120,
    },
    // Judgment
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_SUMMON,
        .element = ELEMENT_VENUS,
        .icon = 143,
        .range = 6,
        .power = 240,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // Mercury
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_SUMMON,
        .element = ELEMENT_MERCURY,
        .icon = 144,
        .range = 6,
        .power = 30,
    },
    // Nereid
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_SUMMON,
        .element = ELEMENT_MERCURY,
        .icon = 145,
        .range = 6,
        .power = 60,
    },
    // Neptune
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_SUMMON,
        .element = ELEMENT_MERCURY,
        .icon = 146,
        .range = 6,
        .power = 120,
    },
    // Boreas
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_SUMMON,
        .element = ELEMENT_MERCURY,
        .icon = 147,
        .range = 6,
        .power = 240,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // Mars
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_SUMMON,
        .element = ELEMENT_MARS,
        .icon = 148,
        .range = 6,
        .power = 30,
    },
    // Kirin
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_SUMMON,
        .element = ELEMENT_MARS,
        .icon = 149,
        .range = 6,
        .power = 60,
    },
    // Tiamat
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_SUMMON,
        .element = ELEMENT_MARS,
        .icon = 150,
        .range = 6,
        .power = 120,
    },
    // Meteor
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_SUMMON,
        .element = ELEMENT_MARS,
        .icon = 151,
        .range = 6,
        .power = 240,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // Jupiter
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_SUMMON,
        .element = ELEMENT_JUPITER,
        .icon = 152,
        .range = 6,
        .power = 30,
    },
    // Atalanta
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_SUMMON,
        .element = ELEMENT_JUPITER,
        .icon = 153,
        .range = 6,
        .power = 60,
    },
    // Procne
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_SUMMON,
        .element = ELEMENT_JUPITER,
        .icon = 154,
        .range = 6,
        .power = 120,
    },
    // Thor
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_SUMMON,
        .element = ELEMENT_JUPITER,
        .icon = 155,
        .range = 6,
        .power = 240,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // Fire Blessing
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MARS,
        .range = 2,
        .power = 60,
    },
    // Fire Blessing
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MARS,
        .range = 2,
        .power = 90,
    },
    // Fire Blessing
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MARS,
        .range = 2,
        .power = 130,
    },
    // Water Blessing
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MERCURY,
        .range = 2,
        .power = 25,
    },
    // Water Blessing
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MERCURY,
        .range = 2,
        .power = 50,
    },
    // Water Blessing
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MERCURY,
        .range = 2,
        .power = 100,
    },
    // Ice Blessing
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MERCURY,
        .range = 2,
        .power = 50,
    },
    // Ice Blessing
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MERCURY,
        .range = 2,
        .power = 90,
    },
    // Ice Blessing
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MERCURY,
        .range = 2,
        .power = 180,
    },
    // Dark Blessing
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 2,
        .power = 70,
    },
    // Dark Blessing
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 2,
        .power = 110,
    },
    // Dark Blessing
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN,
        .range = 2,
        .power = 170,
    },
    // Acid Blessing
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN,
        .range = 2,
        .power = 190,
    },
    // Storm Blessing
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_STUN,
        .range = 2,
        .power = 190,
    },
    // Storm Blessing
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_STUN,
        .range = 2,
        .power = 220,
    },
    // Sonic Wave
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_JUPITER,
        .range = 1,
        .power = 5,
    },
    // Sonic Wave
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_JUPITER,
        .range = 1,
        .power = 45,
    },
    // Shriek
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_JUPITER,
        .range = 1,
        .power = 30,
    },
    // Banshee Howl
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_STUN,
        .range = 1,
        .power = 70,
    },
    // Crazy Voice
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_PP_DAMAGE,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_CRAZY_VOICE,
        .range = 1,
        .power = 10,
    },
    // War Cry
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_GROUND,
        .range = 1,
        .power = 45,
    },
    // Wicked Howl
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_GROUND,
        .range = 1,
        .power = 60,
    },
    // Wing Beat
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_JUPITER,
        .range = 1,
        .power = 35,
    },
    // Wing Flutter
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_JUPITER,
        .range = 2,
        .power = 70,
    },
    // Wing Stroke
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_JUPITER,
        .range = 2,
        .power = 140,
    },
    // Evil Blessing
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_HAUNT,
        .range = 2,
        .power = 80,
    },
    // Deadly Gas
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_VENOM,
        .range = 2,
        .power = 30,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // ?
    {
        .targetMode = ABILITY_TARGET_ONE,
        .element = ELEMENT_VENUS,
    },
    // Rumble
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
        .power = 9,
    },
    // Bone Chiller
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MERCURY,
        .range = 1,
        .power = 7,
    },
    // Slice
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_DOUBLE_BLOW_60,
        .range = 1,
        .power = 9,
    },
    // Bone Charge
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .range = 1,
        .power = 17,
    },
    // Mystic Flame
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .range = 1,
        .power = 16,
    },
    // Numbing Sting
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_STUN,
        .range = 1,
        .power = 8,
    },
    // Brute Force
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .range = 1,
        .power = 22,
    },
    // Sticky Goo
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN,
        .range = 1,
        .power = 13,
    },
    // Cannibal Fang
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DRAIN_HP,
        .range = 1,
        .power = 24,
    },
    // Bear Claw
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 16,
    },
    // Poisonous Bite
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_POISON,
        .range = 1,
    },
    // Flying Attack
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_DOUBLE_BLOW_1_IN_4,
        .range = 1,
        .power = 8,
    },
    // Undead Sword
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .range = 1,
        .power = 15,
    },
    // Ransack
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .range = 1,
        .power = 35,
    },
    // Sticky Poison
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_POISON,
        .range = 1,
        .power = 16,
    },
    // Poison Fang
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_POISON,
        .range = 1,
    },
    // Electric Bite
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_STUN,
        .range = 1,
    },
    // Poison Tail
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_VENOM,
        .range = 1,
        .power = 30,
    },
    // Onslaught
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .range = 1,
        .power = 24,
    },
    // Vampiric Fang
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DRAIN_HP,
        .range = 1,
        .power = 35,
    },
    // Bacteria Rush
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_POISON,
        .range = 1,
        .power = 16,
    },
    // Swift Strike
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_TRIPLE_BLOW_1_IN_4,
        .range = 1,
        .power = 15,
    },
    // Rotten Blood
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN_2,
        .range = 1,
        .power = 44,
    },
    // Forcible Arm
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .range = 1,
        .power = 40,
    },
    // Double Fang
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DOUBLE_BLOW_1_IN_4,
        .range = 1,
        .power = 35,
    },
    // Mortal Blow
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_SELF_DESTRUCT,
        .range = 1,
        .power = 35,
    },
    // Freebite Rush
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_ATTACK_DOWN,
        .range = 1,
        .power = 40,
    },
    // Twin Beaks
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_DOUBLE_BLOW_1_IN_4,
        .range = 1,
        .power = 30,
    },
    // Rabid Fang
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_VENOM,
        .range = 1,
        .power = 36,
    },
    // Acid Bite
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN,
        .range = 1,
        .power = 36,
    },
    // Dynamite
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_SELF_DESTRUCT,
        .range = 2,
        .power = 200,
    },
    // Headbutt
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .range = 1,
        .power = 60,
    },
    // Poison Ink
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_VENOM,
        .range = 1,
    },
    // Truncheon Fist
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_LEAVE_ONE_HP,
        .range = 1,
        .power = 60,
    },
    // Counterstrike
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .range = 1,
        .power = 50,
    },
    // Mad Dash
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .range = 1,
        .power = 70,
    },
    // Soothing Star
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_VENUS,
        .range = 2,
        .power = 10,
    },
    // Spider Web
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN_2,
        .range = 1,
    },
    // Heartrender
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_ATTACK_DOWN_2,
        .range = 1,
    },
    // Mad Spatter
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 2,
    },
    // Spasm
    {
        .targetMode = ABILITY_TARGET_SELF,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_VENUS,
        .range = 1,
        .power = 40,
    },
    // Sleep Star
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_SLEEP,
        .range = 2,
    },
    // Decompose
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_ATTACK_DOWN,
        .range = 2,
    },
    // Haunting
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_HAUNT,
        .range = 1,
    },
    // Worms
    {
        .targetMode = ABILITY_TARGET_SELF,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_VENUS,
        .range = 1,
        .power = 50,
    },
    // Berserk
    {
        .targetMode = ABILITY_TARGET_SELF,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_ATTACK_UP_2,
        .range = 1,
    },
    // Lucid Prophecy
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_CURSE,
        .range = 1,
    },
    // Recovery
    {
        .targetMode = ABILITY_TARGET_SELF,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 150,
    },
    // Flee
    {
        .targetMode = ABILITY_TARGET_ONE,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_FLEE,
        .range = 1,
    },
    // Contain
    {
        .targetMode = ABILITY_TARGET_ONE,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_THREATEN,
        .range = 1,
    },
    // Threaten
    {
        .targetMode = ABILITY_TARGET_ONE,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_THREATEN,
        .range = 1,
    },
    // Tremble
    {
        .targetMode = ABILITY_TARGET_ONE,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_THREATEN,
        .range = 1,
    },
    // Fortify
    {
        .targetMode = ABILITY_TARGET_SELF,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DEFEND,
        .range = 1,
    },
    // Speed Surge
    {
        .targetMode = ABILITY_TARGET_ONE,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_CALL_ALLY,
        .range = 1,
    },
    // Ally Search
    {
        .targetMode = ABILITY_TARGET_ONE,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_CALL_ALLY,
        .range = 1,
    },
    // Sidestep
    {
        .targetMode = ABILITY_TARGET_SELF,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_SIDESTEP,
        .range = 1,
    },
    // Total Defense
    {
        .targetMode = ABILITY_TARGET_SELF,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_TOTAL_DEFENSE,
        .range = 1,
    },
    // Stand Ready
    {
        .targetMode = ABILITY_TARGET_SELF,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DEFEND,
        .range = 1,
    },
    // Search for Help
    {
        .targetMode = ABILITY_TARGET_ONE,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_NO_POWER,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_CALL_HELP,
        .range = 1,
    },
    // Can't Use
    {
        .targetMode = ABILITY_TARGET_ONE,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // Poison Beat
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_POISON,
        .range = 1,
        .power = 20,
    },
    // Spinning Beat
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_HALVE_DEFENSE,
        .range = 1,
        .power = 40,
    },
    // Heat Flash
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 1,
        .power = 20,
    },
    // Death Size
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_INSTANT_DEATH,
        .range = 1,
        .power = 35,
    },
    // Outer Space
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_SUMMON,
        .element = ELEMENT_MARS,
        .range = 6,
        .power = 200,
    },
    // Dragon Driver
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_SUMMON,
        .element = ELEMENT_MARS,
        .range = 6,
        .power = 120,
    },
    // Drain Fang
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DRAIN_HP,
        .range = 1,
        .power = 80,
    },
    // Severe Blow
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_LEAVE_ONE_HP,
        .range = 1,
        .power = 12,
    },
    // Thrash
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_LEAVE_ONE_HP,
        .range = 1,
        .power = 30,
    },
    // Gotterkanone: Mystery Leader (ability ID 519).
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_JUPITER,
        .range = 1,
        .power = 370,
    },
    // The Mystery Leader's other attacks (abilities 520 to 526). Their
    // fixed damage is tuned for an endgame party instead of the weaker
    // borrowed monster moves. None is an instant-KO or sealing move.
    // They cost no PP and cannot be sealed by Psynergy Seal.
    // EX Gotterkanone, for Quick Strike: a blow times 1.8.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .range = 1,
        .power = 25,
    },
    // Ransnetz, for Rockslide: serious spread damage against endgame gear.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 3,
        .power = 380,
    },
    // Explosion, for Grand Gaia.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 3,
        .power = 450,
    },
    // P-Vortex, for Break: undoes raised stats.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_BREAK,
        .range = ABILITY_RANGE_ALL,
    },
    // Glepnir, for Psy Drain: takes PP.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_DRAIN_PP,
        .range = 1,
        .power = 15,
    },
    // EX Sternbrecher, for Avalanche.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 3,
        .power = 410,
    },
    // Kaiserdammerung, her finisher below half HP, in Demon Night's slot: strong
    // spread damage, but no lingering status or arbitrary instant defeat.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 3,
        .power = 440,
    },
    // Sarah's pike techniques (abilities 527 to 531): a human's weapon work,
    // with no element and no PP, each a blow times power / 10.
    // Piercing Thrust: drives through armour, lowering Defense.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN,
        .range = 1,
        .power = 13,
    },
    // Haft Strike: the butt of the pike to the head; may stun.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_STUN,
        .range = 1,
        .power = 10,
    },
    // Disarm: a strike at the weapon hand, lowering Attack.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_ATTACK_DOWN,
        .range = 1,
        .power = 11,
    },
    // Sweeping Arc: the pike's reach, across three foes.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 3,
        .power = 10,
    },
    // Vaulting Strike: she vaults on the pike and drives it down; her
    // heaviest blow.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 18,
    },
    // Aja diagnostic candidate: Wind Break
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .ppCost = 0,
        .power = 10,
    },
    // Aja diagnostic candidate: Dark Claw
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .ppCost = 0,
        .power = 10,
    },
    // Aja diagnostic candidate: Flame Finisher
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .ppCost = 0,
        .power = 10,
    },
    // Aja diagnostic candidate: Fire Slash
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .ppCost = 0,
        .power = 10,
    },
    // Aja diagnostic candidate: Shockwave
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .ppCost = 0,
        .power = 10,
    },
    // Aja diagnostic candidate: Tornado Slasher
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .ppCost = 0,
        .power = 10,
    },
    // Aja early encounter trial: Wind Arc
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .ppCost = 0,
        .power = 12,
    },
    // Aja diagnostic candidate: Flare Combo
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .ppCost = 0,
        .power = 10,
    },
    // Moon Cut. Veyra: her ordinary cut, often more than one.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_TRIPLE_BLOW_1_IN_4,
        .range = 1,
        .power = 8,
    },
    // Silencing Cut. Veyra: may seal Psynergy.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_SEAL,
        .range = 1,
        .power = 10,
    },
    // Crescent Sweep. Veyra: three foes.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 3,
        .power = 11,
    },
    // Last Light. Veyra: the blow she waits a round for.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 20,
    },
    // Verdict. Headsman: marks one, lowering Defense.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN,
        .range = 1,
        .power = 8,
    },
    // Execution. Headsman: comes the turn after the Verdict.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 32,
    },
    // Gore. Horn Raptor: horns first.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 14,
    },
    // Ember Rush. Horn Raptor: runs through three foes.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MARS,
        .range = 3,
        .power = 8,
    },
    // Dusk Howl. Dusk Wolf: takes the heart out of three foes.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_ATTACK_DOWN,
        .range = 3,
    },
    // Pack Bite. Dusk Wolf: two bites as often as not.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DOUBLE_BLOW_60,
        .range = 1,
        .power = 8,
    },
    // Roof Dive. Wyvern: from the crystal roof.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .range = 1,
        .power = 16,
    },
    // Pale Breath. Wyvern: cold over everyone near.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MERCURY,
        .range = 3,
        .power = 120,
    },
    // Grave Whisper. Little Death: haunts.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_HAUNT,
        .range = 3,
    },
    // Snuff Out. Little Death: takes HP for itself.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DRAIN_HP,
        .range = 1,
        .power = 95,
    },
    // Shield Line. Soul Army: raises everyone's Defense.
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DEFENSE_UP,
        .range = 3,
    },
    // Long Spear. Soul Army.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 14,
    },
    // Empty Blow. Crown Armor: slow and very heavy.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 17,
    },
    // Royal Decree. Royal Sentinel: lowers everyone's Resistance.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_RESISTANCE_DOWN,
        .range = 7,
    },
    // Tomb Gate. Royal Sentinel: the floor of the tomb itself.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 5,
        .power = 150,
    },
    // Boarding Hook. Wrecker: drags the guard down.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN,
        .range = 1,
        .power = 12,
    },
    // False Light. Wrecker: the light that wrecks ships.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 3,
    },
    // Hull Breaker. Reefback: its shell against the hull.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .range = 1,
        .power = 16,
    },
    // Black Tide. Reefback: the whole deck awash.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MERCURY,
        .range = 5,
        .power = 120,
    },
    // Lamp Sting. Lamp Jelly: may stun.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_STUN,
        .range = 1,
        .power = 10,
    },
    // Take a Name. Corvus: he writes one down, and that one is easier to hurt.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN,
        .range = 1,
    },
    // One Goes. Corvus: the turn after a name is taken.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .range = 1,
        .power = 18,
    },
    // Kind Letter. Corvus: may blind.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 3,
    },
    // Salt and Sea. Corvus: the tide over everyone.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MERCURY,
        .range = 5,
        .power = 125,
    },
    // Long Rake. Salt-Warden.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 13,
    },
    // Hold the Wall. Salt-Warden: shields up on their side.
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DEFENSE_UP,
        .range = ABILITY_RANGE_ALL,
    },
    // Quiet Knife. Maelis: may stun.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_STUN,
        .range = 1,
        .power = 14,
    },
    // Sealed Order. Maelis: may seal Psynergy.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_SEAL,
        .range = 3,
    },
    // Winter Tax. Maelis: something from everyone.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MERCURY,
        .range = 5,
        .power = 120,
    },
    // Shut the Gates. Maelis: her side's defense.
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DEFENSE_UP,
        .range = ABILITY_RANGE_ALL,
    },
    // Crown of Rays. Vaelen: light on everyone.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MARS,
        .range = 5,
        .power = 150,
    },
    // No Room for You. Vaelen: her heaviest, on one.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .range = 1,
        .power = 19,
    },
    // Left Behind. Vaelen: one is no longer protected.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN_2,
        .range = 1,
    },
    // My Chosen Few. Vaelen: heals her own.
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_MERCURY,
        .range = ABILITY_RANGE_ALL,
        .power = 240,
    },
    // Undying Grudge (Ashfall): the Moon Sword calls the Fury for one stroke, a
    // smaller thing than the summon.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_JUPITER,
        .range = 1,
        .power = 85,
    },
    // Weight of Guilt (Ashfall): Weigher's Axe calls Zagan, who breaks one enemy's
    // guard.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN_2,
        .range = 1,
        .power = 75,
    },
    // Thread of Life (Ashfall): Clotho's Distaff calls Coatlicue, and what the
    // blow takes goes to the party (target_exec.c).
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MERCURY,
        .range = 1,
        .power = 60,
    },
    // Brine Breath. Saltmaw: over everyone.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MERCURY,
        .range = 5,
        .power = 130,
    },
    // Bear Down. Saltmaw: its weight, on one.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .range = 1,
        .power = 16,
    },
    // Salt Over. Saltmaw: its own defense.
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DEFENSE_UP_2,
        .range = 1,
    },
    // Back to Work. Dresk: he drives his men on.
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_ATTACK_UP,
        .range = ABILITY_RANGE_ALL,
    },
    // Open the Sluice. Dresk: the sea, over everyone.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MERCURY,
        .range = 5,
        .power = 130,
    },
    // Bore Through. Drill-Keeper: it may take the guard down with it.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN,
        .range = 1,
        .power = 14,
    },
    // Last Fare (Ashfall): the Ferryman's Mace calls Charon, who may take the
    // enemy with him outright.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_INSTANT_DEATH,
        .range = 1,
        .power = 85,
    },
    // Lamp Dive. The Lamp Moth: at whoever has made fire (boss_ai.c).
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .range = 1,
        .power = 28,
    },
    // Wing Dust. The Lamp Moth: over everyone, and in their eyes.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 5,
        .power = 270,
    },
    // Lights Out. The Lamp Moth: whatever they raised is undone.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_BREAK,
        .range = ABILITY_RANGE_ALL,
    },
    // Close Ranks. Achlys: everyone on her side stands behind her.
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DEFENSE_UP,
        .range = ABILITY_RANGE_ALL,
    },
    // Treason. Achlys: one is accused, and the guard turns on them (boss_ai.c).
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN,
        .range = 1,
    },
    // Cull. Achlys: on whoever she has accused.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .range = 1,
        .power = 19,
    },
    // On Your Feet. Achlys: an order to her own.
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_HEAL_HP,
        .element = ELEMENT_MERCURY,
        .range = ABILITY_RANGE_ALL,
        .power = 260,
    },
    // Twin Cut. Lethe: one blade, and often the other.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_DOUBLE_BLOW_60,
        .range = 1,
        .power = 13,
    },
    // Red Wheel. Lethe: both blades round.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MARS,
        .range = 3,
        .power = 240,
    },
    // Hamstring. Lethe: whoever is quickest is so no longer.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_AGILITY_DOWN,
        .range = 1,
        .power = 12,
    },
    // Black Oath. Nemesis: her side hits harder.
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_ATTACK_UP,
        .range = ABILITY_RANGE_ALL,
    },
    // Blood Price. Nemesis: takes back what she lost.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DRAIN_HP,
        .range = 1,
        .power = 260,
    },
    // Dark Tide. Nemesis: over everyone.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_HAUNT,
        .range = 5,
        .power = 230,
    },
    // Last Rites. Nemesis: her heaviest, on one.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .range = 1,
        .power = 27,
    },
    // Surround. The king's soldiers: one of the party is shut in, and the others go for that one (boss_ai.c).
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_AGILITY_DOWN,
        .range = 1,
        .power = 11,
    },
    // King's Order. The king's soldiers: all of them hit harder.
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_ATTACK_UP,
        .range = ABILITY_RANGE_ALL,
    },
    // Still Heart. Makaria: the next Psynergy, Djinni or summon that strikes her heals her.
    {
        .targetMode = ABILITY_TARGET_SELF,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .range = 1,
    },
    // Last Measure. Makaria: half of what the healthiest has; never fells.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_VENUS,
        .range = 1,
        .power = 1,
    },
    // Mercy's Mark. Makaria: the blow is next turn.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN,
        .range = 1,
    },
    // Final Mercy. Makaria: more the more is missing.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .range = 1,
        .power = 20,
    },
    // First Light. Keres: the quickest; and she is quicker.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .range = 1,
        .power = 15,
    },
    // Crosswind. Keres.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_AGILITY_DOWN,
        .range = 3,
        .power = 12,
    },
    // Set Spear. Keres: the chase is next turn.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_AGILITY_DOWN,
        .range = 1,
    },
    // Fatal Pursuit. Keres: whoever is marked, then the rest, unless that one defends.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .range = 5,
        .power = 16,
    },
    // Borrowed Light. Melinoe: takes what was raised.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_ATTACK_DOWN,
        .range = 1,
    },
    // False Dawn. Melinoe: and the Djinn who are recovering take a turn longer.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MERCURY,
        .range = 3,
        .power = 120,
    },
    // Echo. Melinoe: whoever last cast; the song is next turn.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_RESISTANCE_DOWN,
        .range = 1,
    },
    // Phantom Requiem. Melinoe: and a third of the PP of whoever carries the echo, unless that one defends.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MERCURY,
        .range = 5,
        .power = 215,
    },
    // Red Reprisal. Alecto: the next blow struck at her is struck back.
    {
        .targetMode = ABILITY_TARGET_SELF,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MARS,
        .range = 1,
    },
    // Blood Spark. Alecto: costs her a twelfth of her HP; no guard helps.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_HALVE_DEFENSE,
        .range = 1,
        .power = 21,
    },
    // Raise Blade. Alecto: Crimson Judgment is next turn.
    {
        .targetMode = ABILITY_TARGET_SELF,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MARS,
        .range = 1,
    },
    // Crimson Judgment. Alecto: more the more she has lost.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MARS,
        .range = 5,
        .power = 235,
    },
    // Three Jaws. Undertow: one head each, on three.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MERCURY,
        .range = 3,
        .power = 8,
    },
    // Drag Under. Undertow: it pulls one of them down, and he is slow to rise.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_AGILITY_DOWN,
        .range = 1,
        .power = 13,
    },
    // Black Spray. Undertow: what lay at the bottom of the drain, in everybody's eyes.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 5,
        .power = 55,
    },
    // Coil. Undertow: it winds itself round its own heads.
    {
        .targetMode = ABILITY_TARGET_SELF,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_DEFENSE_UP_2,
        .range = 1,
    },
    // Grow Back. Undertow: a hurt head heals (namaris_four.c says how much).
    {
        .targetMode = ABILITY_TARGET_SELF,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MERCURY,
        .range = 1,
    },
    // Rising Water. Undertow: the drain fills; what comes of it is next turn, unless somebody freezes it.
    {
        .targetMode = ABILITY_TARGET_SELF,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MERCURY,
        .range = 1,
    },
    // Undertow. Undertow: all that water, going out at once.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_AGILITY_DOWN,
        .range = 5,
        .power = 160,
    },
    // Spine Burst. Drain Urchin: its spines, on three.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .range = 3,
        .power = 7,
    },
    // Sluice Grip. Sluice Crab: it takes hold and does not let go.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_STUN,
        .range = 1,
        .power = 12,
    },
    // Pipe Water. Pipe Snail: foul water, over three.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ENEMY_DAMAGE,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_POISON,
        .range = 3,
        .power = 70,
    },
    // Skim. Falls Heron: low over the water, with both wings, and the spray goes in three faces.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 3,
        .power = 7,
    },
    // Gulp. Grotto Maw: half of what it takes, it keeps.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_DRAIN_HALF_HP,
        .range = 1,
        .power = 12,
    },
    // Cart Slam. Wheelback: it swings the whole cart round into somebody.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_STUN,
        .range = 1,
        .power = 14,
    },
    // Spilt Grain. Wheelback: a sack bursts over everyone.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 7,
        .power = 6,
    },
    // Claw Snap. Wheelback: through whatever they have on.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN,
        .range = 1,
        .power = 13,
    },
    // Sidelong. Wheelback without its cart: sideways through three of them.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_AGILITY_DOWN,
        .range = 3,
        .power = 8,
    },
    // Trample. Wheelback: what it gets ready for at half its HP.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .range = 7,
        .power = 10,
    },
    // Rockfall. Cliff Ape: a piece of the ledge, and whoever it lands beside.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_STUN,
        .range = 3,
        .power = 9,
    },
    // Root Grip. Frost Trunk: it holds on, and lives on what it holds.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DRAIN_HALF_HP,
        .range = 1,
        .power = 12,
    },
    // Hamstring. Snow Jackal: one of them low, at the back of the leg.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_AGILITY_DOWN,
        .range = 1,
        .power = 13,
    },
    // Cold Feathers. Rime Vulture: a wing full of frost over three of them.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_ATTACK_DOWN,
        .range = 3,
        .power = 9,
    },
    // Barbed Snare. Thicket Imp: a loop of thorn, and then the knife.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_STUN,
        .range = 1,
        .power = 12,
    },
    // Hush. Choir Knight: whoever it strikes cannot call their Psynergy.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_SEAL,
        .range = 3,
        .power = 8,
    },
    // Slag Sting. Slag Scorpion: what is in the tail is still molten.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_VENOM,
        .range = 1,
        .power = 13,
    },
    // Open Furnace. Stoker: it opens its mouth.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MARS,
        .range = 7,
        .power = 8,
    },
    // Howl. Snow Jackal: the whole pack hits harder.
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_ATTACK_UP,
        .range = ABILITY_RANGE_ALL,
        .power = 0,
    },
    // Pick Clean. Rime Vulture: it eats half of what it takes.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DRAIN_HALF_HP,
        .range = 1,
        .power = 12,
    },
    // Thorn Dust. Thicket Imp: thrown in three faces.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 3,
        .power = 8,
    },
    // Shield Wall. Choir Knight: its whole side is harder to hurt.
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DEFENSE_UP,
        .range = ABILITY_RANGE_ALL,
        .power = 0,
    },
    // Claw Lock. Slag Scorpion: it holds on and crushes what they wear.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN,
        .range = 1,
        .power = 14,
    },
    // Stoke. Stoker: its whole side burns hotter.
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_ATTACK_UP,
        .range = ABILITY_RANGE_ALL,
        .power = 0,
    },
    // Dim. Night Orb: it takes the light away.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 3,
        .power = 5,
    },
    // Cold Spark. Night Orb.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MERCURY,
        .range = 1,
        .power = 13,
    },
    // Lullaby. Grave Sprite: it sings to one of them.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_SLEEP,
        .range = 1,
        .power = 8,
    },
    // Pinprick. Grave Sprite.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_POISON,
        .range = 1,
        .power = 12,
    },
    // Rust. Rust Beetle: it eats at what they wear.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN,
        .range = 1,
        .power = 12,
    },
    // Scuttle. Rust Beetle: through three of them.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 3,
        .power = 8,
    },
    // Foul Spray. Cistern Drake: what stands in the cistern.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_POISON,
        .range = 3,
        .power = 8,
    },
    // Dive. Cistern Drake.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_STUN,
        .range = 1,
        .power = 13,
    },
    // Lamp Swing. Lantern Mole: the lamp on its tail, in somebody's face.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 1,
        .power = 13,
    },
    // Cave-In. Lantern Mole: it knows which stone holds the roof.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .range = 7,
        .power = 7,
    },
    // Dry Sting. Dust Scorpion.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_POISON,
        .range = 1,
        .power = 13,
    },
    // Dig In. Dust Scorpion: all of them, down to the eyes.
    {
        .targetMode = ABILITY_TARGET_ALLIES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DEFENSE_UP,
        .range = ABILITY_RANGE_ALL,
    },
    // Noon. Sundial Hawk: it puts the sun behind it.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 5,
        .power = 9,
    },
    // Stoop. Sundial Hawk.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .range = 1,
        .power = 34,
    },
    // Kneel. Rite Keeper.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_ATTACK_DOWN,
        .range = 3,
        .power = 8,
    },
    // Four Knives. Rite Keeper: one for each hand.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 15,
    },
    // Old Fire. Sanctum Fiend.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MARS,
        .range = 7,
        .power = 9,
    },
    // Broken Oath. Sanctum Fiend: one of them cannot call their Psynergy.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_SEAL,
        .range = 1,
        .power = 14,
    },
    // Snatch. Thicket Imp: it takes a Djinni off somebody (battle/pressure.c).
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 9,
    },
    // Circle. Sundial Hawk: it has picked somebody; Stoop comes next.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_NONE,
        .range = 1,
    },
    // Raise Axe, the Headsman's: the same, before Execution (battle/pressure.c).
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_NONE,
        .range = 1,
    },
    // On Guard, Crown Armor's: it stands in front of the others (battle/pressure.c).
    {
        .targetMode = ABILITY_TARGET_SELF,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DEFENSE_UP,
        .range = 1,
    },
    // Bolt, Longlegs: straight at one of them.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 16,
    },
    // Kick Dust, Longlegs.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 5,
        .power = 7,
    },
    // Stamp, Longlegs.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN,
        .range = 3,
        .power = 10,
    },
    // Swallow, Old Briar: it holds on to whoever it gets (battle/pressure.c).
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DRAIN_HALF_HP,
        .range = 1,
        .power = 13,
    },
    // Pollen, Old Briar.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_SLEEP,
        .range = 5,
        .power = 6,
    },
    // Bramble Lash, Old Briar.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_POISON,
        .range = 3,
        .power = 11,
    },
    // Bone Club, Grumm.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_STUN,
        .range = 1,
        .power = 16,
    },
    // Bellow, Grumm.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_ATTACK_DOWN,
        .range = 7,
        .power = 6,
    },
    // Rockfall, Grumm: he hits the roof.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .range = 5,
        .power = 11,
    },
    // Wrap Up, Linen Jack.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_AGILITY_DOWN,
        .range = 1,
        .power = 13,
    },
    // Tomb Dust, Linen Jack.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_POISON,
        .range = 7,
        .power = 7,
    },
    // Cold Hand, Linen Jack.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MERCURY,
        .range = 1,
        .power = 18,
    },
    // Rattle, Marrow: it is hard to think while it goes on.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_SEAL,
        .range = 3,
        .power = 8,
    },
    // Grave Fire, Marrow.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MARS,
        .range = 5,
        .power = 12,
    },
    // Skull Bolt, Marrow.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 1,
        .power = 17,
    },
    // Paw the Ground, Brand: it has picked somebody; Gore comes next (battle/pressure.c).
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_NONE,
        .range = 1,
    },
    // Gore, Brand.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 32,
    },
    // Hot Iron, Brand.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN,
        .range = 3,
        .power = 12,
    },
    // Cloak, Verdigris.
    {
        .targetMode = ABILITY_TARGET_SELF,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DEFENSE_UP,
        .range = 1,
    },
    // Tarnish, Verdigris.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN,
        .range = 7,
        .power = 8,
    },
    // Green Lance, Verdigris.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .range = 1,
        .power = 20,
    },
    // Roar, Kingsmane.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_ATTACK_DOWN,
        .range = 7,
        .power = 8,
    },
    // Maul, Kingsmane.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 21,
    },
    // Snake Tail, Kingsmane: the tail bites by itself.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_VENOM,
        .range = 1,
        .power = 14,
    },
    // Hook, Hobnail.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_STUN,
        .range = 1,
        .power = 16,
    },
    // Reap, Hobnail: all across.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 5,
        .power = 13,
    },
    // Forge Breath, Hobnail.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MARS,
        .range = 7,
        .power = 10,
    },
    // Carry Off, Deepwing: it takes hold of one of them (battle/pressure.c).
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 15,
    },
    // Black Brine, Deepwing.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 5,
        .power = 12,
    },
    // Deep Scream, Deepwing.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_AGILITY_DOWN,
        .range = 7,
        .power = 8,
    },
    // Tail Swing, Burrtail.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 5,
        .power = 14,
    },
    // Loose Spines, Burrtail.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_POISON,
        .range = 7,
        .power = 9,
    },
    // Crush Bite, Burrtail.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN,
        .range = 1,
        .power = 20,
    },
    // Gilded Breath, Old Gold.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MARS,
        .range = 7,
        .power = 13,
    },
    // Tithe, Old Gold: it takes its share.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DRAIN_HALF_HP,
        .range = 1,
        .power = 19,
    },
    // Dead Weight, Old Gold.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_AGILITY_DOWN,
        .range = 7,
        .power = 9,
    },
    // Salt Shower, Saltpaw.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 5,
        .power = 8,
    },
    // Rake, Saltpaw.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 14,
    },
    // Dig Under, Saltpaw: nothing reaches it down there (battle/hunts.c).
    {
        .targetMode = ABILITY_TARGET_SELF,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_NONE,
        .range = 1,
    },
    // Come Up, Saltpaw: beneath whoever stood still.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .range = 3,
        .power = 14,
    },
    // Beckon, False Lamp.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_SLEEP,
        .range = 3,
        .power = 6,
    },
    // Harbor Light, False Lamp.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MARS,
        .range = 7,
        .power = 8,
    },
    // Deep Bite, False Lamp.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 16,
    },
    // Swoop, Old Thatch.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 15,
    },
    // Roof Drop, Old Thatch: it lets go of somebody's house.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_STUN,
        .range = 5,
        .power = 9,
    },
    // Loose Straw, Old Thatch.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 7,
        .power = 7,
    },
    // Flour Cloud, the Baker: and then no fire (battle/hunts.c).
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 7,
        .power = 5,
    },
    // Oven Spit, the Baker.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MARS,
        .range = 3,
        .power = 8,
    },
    // Knead, the Baker.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN,
        .range = 1,
        .power = 15,
    },
    // On Guard, Kaelen: a weapon is mostly turned aside, and answered; a spell breaks it (battle/hunts.c).
    {
        .targetMode = ABILITY_TARGET_SELF,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_NONE,
        .range = 1,
    },
    // Long Thrust, Kaelen.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 17,
    },
    // Coat Sweep, Kaelen.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 3,
        .power = 11,
    },
    // Falling Blade, Kaelen: whoever is nearest to falling.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 16,
    },
    // Pommel, Kaelen.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_STUN,
        .range = 1,
        .power = 12,
    },
    // Last Order, Kaelen, at half her HP (boss_halfway.c).
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 7,
        .power = 15,
    },
    // Feeding Time, Persephone.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DRAIN_HP,
        .range = 1,
        .power = 300,
    },
    // Tear, Persephone.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN,
        .range = 1,
        .power = 18,
    },
    // Wingbeat, Persephone, in the air.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 7,
        .power = 9,
    },
    // Dead Drop, Persephone, in the air.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 16,
    },
    // Red Stare, Persephone.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_STUN,
        .range = 3,
        .power = 6,
    },
    // Call the Pack, Persephone: her monsters go over everybody.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .range = 7,
        .power = 11,
    },
    // Swallow, Persephone: she holds on to whoever it is (battle/pressure.c).
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DRAIN_HALF_HP,
        .range = 1,
        .power = 13,
    },
    // Nightfall, Persephone: the hardest single blow there is ("she doesnt have a hard hitting move like rangarok", the author, 30 December 2026).
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 46,
    },
    // Let Them Out, Persephone, at half her HP (boss_halfway.c).
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_VENUS,
        .range = 7,
        .power = 18,
    },
    // Long Kick (Ashfall), the Plume Rapier's.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_JUPITER,
        .effect = ABILITY_EFFECT_STUN,
        .range = 1,
        .power = 62,
    },
    // Full Bloom (Ashfall), the Briar Staff's.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_SLEEP,
        .range = 3,
        .power = 48,
    },
    // Grumm's Club (Ashfall), the Tusk Mace's.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN,
        .range = 1,
        .power = 78,
    },
    // Wrapped Up (Ashfall), the Linen Ankh's.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_SEAL,
        .range = 1,
        .power = 70,
    },
    // Three Lights (Ashfall), the Marrow Sword's.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_HAUNT,
        .range = 1,
        .power = 82,
    },
    // Red Rush (Ashfall), the Red Horn Axe's.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MARS,
        .range = 3,
        .power = 66,
    },
    // Green Rot (Ashfall), the Clasp Knife's.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_VENOM,
        .range = 1,
        .power = 80,
    },
    // King's Roar (Ashfall), the Kingsmane Sword's.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_ATTACK_DOWN,
        .range = 5,
        .power = 62,
    },
    // Hook and Hammer (Ashfall), the Hob Hammer's.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_DEFENSE_DOWN_2,
        .range = 1,
        .power = 96,
    },
    // Low Tide (Ashfall), the Deep Rod's.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MERCURY,
        .effect = ABILITY_EFFECT_DELUSION,
        .range = 5,
        .power = 72,
    },
    // Burr Swing (Ashfall), the Thorn Axe's.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_VENUS,
        .effect = ABILITY_EFFECT_VENOM,
        .range = 3,
        .power = 88,
    },
    // Old Gold (Ashfall), the Goldscale Sword's.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK,
        .element = ELEMENT_MARS,
        .effect = ABILITY_EFFECT_RESISTANCE_DOWN,
        .range = 3,
        .power = 100,
    },
    // Slam, Cinderback.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 1,
        .power = 17,
    },
    // Burning Hands: it holds on (battle/pressure.c) and burns, Cinderback.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MARS,
        .range = 1,
        .power = 12,
    },
    // Molten Spit, Cinderback.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MARS,
        .range = 3,
        .power = 11,
    },
    // Crust Over, Cinderback: its shell goes hard (battle/hunts.c).
    {
        .targetMode = ABILITY_TARGET_SELF,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_EFFECT,
        .element = ELEMENT_NONE,
        .effect = ABILITY_EFFECT_DEFENSE_UP,
        .range = 1,
    },
    // Eruption, at half its HP (boss_halfway.c), Cinderback.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_MARS,
        .range = 7,
        .power = 17,
    },
    // Glass Tail: it goes round once and hits two, Glassback.
    {
        .targetMode = ABILITY_TARGET_FOES,
        .flags = ABILITY_USABLE_IN_BATTLE | ABILITY_FORMULA_ATTACK_MULTIPLIED,
        .element = ELEMENT_NONE,
        .range = 3,
        .power = 11,
    },
};
// clang-format on


