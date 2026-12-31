/// @file
/// The enemies' battle sprites, by enemy id 0 to 172.

#include "battle_summon.h"
#include "ashfall_aja_hd.h"
#include "heart_campaign.h"

// clang-format off
const struct BattleSpriteDefinition gBattleSprites[] = {
    {
        .animation = 453,
        .attackAnim = 1,
        .attackHop = 5,
    },
    {
        .animation = 453,
        .attackAnim = 1,
        .attackHop = 4,
    },
    {
        .animation = 453,
        .attackAnim = 4,
        .attackHop = 2,
    },
    {
        .animation = 453,
        .attackAnim = 4,
        .attackHop = 2,
    },
    {
        .animation = 0,
    },
    {
        .animation = 453,
        .attackAnim = 1,
        .attackHop = 5,
    },
    {
        .animation = 0,
    },
    {
        .animation = 0,
    },
    {
        // Ash Jenna at Suhalla Gate: the same art as the super boss.
        .animation = 477,
        .attackAnim = 1,
        .defeatSound = 4, // a woman's fall
        .effectHeight = 42,
    },
    {
        .animation = 453,
        .isSmall = 1,
        .attackAnim = 3,
        .attackHop = 2,
    },
    {
        .animation = 453,
        .isSmall = 1,
        .attackAnim = 3,
        .attackHop = 2,
    },
    {
        .animation = 453,
        .isSmall = 1,
        .attackAnim = 3,
        .attackHop = 2,
        .palette = 5,
    },
    {
        .animation = 457,
        .isSmall = 1,
        .attackAnim = 4,
        .attackHop = 6,
    },
    {
        .animation = 457,
        .isSmall = 1,
        .attackAnim = 4,
        .attackHop = 6,
    },
    {
        .animation = 457,
        .isSmall = 1,
        .attackAnim = 4,
        .attackHop = 6,
        .palette = 4,
    },
    {
        .animation = 454,
        .isSmall = 1,
        .attackAnim = 4,
    },
    {
        .animation = 454,
        .isSmall = 1,
        .attackAnim = 4,
    },
    {
        .animation = 454,
        .isSmall = 1,
        .attackAnim = 4,
        .palette = 1,
    },
    {
        .animation = 455,
        .isSmall = 1,
        .attackAnim = 1,
        .palette = 1,
    },
    {
        .animation = 455,
        .isSmall = 1,
        .attackAnim = 1,
        .palette = 1,
    },
    {
        .animation = 455,
        .isSmall = 1,
        .attackAnim = 1,
        .palette = 3,
    },
    {
        .animation = 455,
        .isSmall = 1,
        .attackAnim = 1,
    },
    {
        .animation = 404,
        .attackHop = 4,
    },
    {
        .animation = 404,
        .attackHop = 4,
        .palette = 3,
    },
    {
        .animation = 404,
        .attackHop = 4,
        .palette = 4,
    },
    {
        .animation = 404,
        .palette = 2,
    },
    {
        .animation = 401,
        .attackAnim = 1,
        .defeatSound = 1,
    },
    {
        .animation = 401,
        .attackAnim = 1,
        .palette = 1,
        .defeatSound = 1,
    },
    {
        .animation = 401,
        .attackAnim = 1,
        .palette = 4,
        .defeatSound = 1,
    },
    {
        .animation = 486,
        .attackAnim = 1,
        .attackHop = 4,
        .defeatSound = 1,
    },
    {
        .animation = 486,
        .attackAnim = 1,
        .palette = 4,
        .defeatSound = 1,
    },
    {
        .animation = 486,
        .attackAnim = 1,
        .defeatSound = 1,
    },
    {
        .animation = 469,
        .attackAnim = 1,
        .defeatSound = 1,
    },
    {
        .animation = 469,
        .attackAnim = 1,
        .attackHop = 4,
        .palette = 3,
        .defeatSound = 1,
    },
    {
        .animation = 469,
        .attackAnim = 1,
        .attackHop = 7,
        .palette = 2,
        .defeatSound = 1,
    },
    {
        .animation = 470,
        .isSmall = 1,
        .palette = 1,
    },
    {
        .animation = 470,
        .isSmall = 1,
        .palette = 2,
    },
    {
        .animation = 470,
        .isSmall = 1,
        .attackHop = 1,
    },
    {
        .animation = 458,
        .isSmall = 1,
        .attackAnim = 5,
        .attackHop = 5,
        .effectHeight = 8,
    },
    {
        .animation = 458,
        .isSmall = 1,
        .attackAnim = 5,
        .attackHop = 5,
        .palette = 1,
        .effectHeight = 8,
    },
    {
        .animation = 458,
        .isSmall = 1,
        .attackAnim = 5,
        .attackHop = 5,
        .palette = 4,
        .effectHeight = 8,
    },
    {
        .animation = 409,
        .attackAnim = 3,
        .attackHop = 4,
    },
    {
        .animation = 409,
        .attackAnim = 3,
        .attackHop = 4,
        .palette = 4,
    },
    {
        .animation = 409,
        .attackAnim = 3,
        .attackHop = 4,
        .palette = 2,
    },
    {
        .animation = 460,
        .isSmall = 1,
        .attackAnim = 3,
        .attackHop = 6,
    },
    {
        .animation = 460,
        .isSmall = 1,
        .attackAnim = 3,
        .attackHop = 6,
        .palette = 1,
    },
    {
        .animation = 460,
        .isSmall = 1,
        .attackAnim = 3,
        .attackHop = 6,
        .palette = 3,
    },
    {
        .animation = 400,
        .defeatSound = 1,
    },
    {
        .animation = 400,
        .palette = 5,
        .defeatSound = 1,
    },
    {
        .animation = 400,
        .palette = 2,
        .defeatSound = 1,
    },
    {
        .animation = 461,
        .isSmall = 1,
        .effectHeight = 16,
    },
    {
        .animation = 461,
        .isSmall = 1,
        .palette = 1,
        .effectHeight = 16,
    },
    {
        .animation = 461,
        .isSmall = 1,
        .palette = 4,
        .effectHeight = 16,
    },
    {
        .animation = 468,
        .isSmall = 1,
        .attackHop = 5,
    },
    {
        .animation = 468,
        .isSmall = 1,
        .attackHop = 5,
        .palette = 4,
    },
    {
        .animation = 468,
        .isSmall = 1,
        .attackHop = 5,
        .palette = 3,
    },
    {
        .animation = 410,
        .defeatSound = 1,
    },
    {
        .animation = 410,
        .palette = 2,
        .defeatSound = 1,
    },
    {
        .animation = 410,
        .palette = 4,
        .defeatSound = 1,
    },
    {
        .animation = 450,
        .attackAnim = 2,
        .attackHop = 5,
        .defeatSound = 1,
    },
    {
        .animation = 450,
        .attackAnim = 2,
        .attackHop = 5,
        .palette = 1,
        .defeatSound = 1,
    },
    {
        .animation = 450,
        .attackAnim = 2,
        .attackHop = 5,
        .palette = 3,
        .defeatSound = 1,
    },
    {
        .animation = 456,
        .isSmall = 1,
        .attackAnim = 3,
    },
    {
        .animation = 456,
        .isSmall = 1,
        .attackAnim = 3,
        .palette = 5,
    },
    {
        .animation = 456,
        .isSmall = 1,
        .attackAnim = 3,
        .palette = 3,
    },
    {
        .animation = 402,
        .attackAnim = 2,
        .attackHop = 5,
        .defeatSound = 1,
    },
    {
        .animation = 402,
        .attackAnim = 2,
        .attackHop = 5,
        .palette = 2,
        .defeatSound = 1,
    },
    {
        .animation = 402,
        .attackAnim = 2,
        .attackHop = 5,
        .palette = 3,
        .defeatSound = 1,
    },
    {
        .animation = 451,
        .attackHop = 6,
    },
    {
        .animation = 451,
        .attackHop = 6,
        .palette = 3,
    },
    {
        .animation = 451,
        .attackHop = 6,
        .palette = 2,
    },
    {
        .animation = 462,
        .isSmall = 1,
        .attackAnim = 2,
        .effectHeight = 16,
    },
    {
        .animation = 462,
        .isSmall = 1,
        .attackAnim = 2,
        .palette = 1,
        .effectHeight = 16,
    },
    {
        .animation = 462,
        .isSmall = 1,
        .attackAnim = 2,
        .palette = 2,
        .effectHeight = 16,
    },
    {
        .animation = 463,
        .isSmall = 1,
        .attackAnim = 2,
        .attackHop = 6,
    },
    {
        .animation = 463,
        .isSmall = 1,
        .attackAnim = 2,
        .attackHop = 6,
        .palette = 4,
    },
    {
        .animation = 463,
        .isSmall = 1,
        .attackAnim = 2,
        .attackHop = 6,
        .palette = 3,
    },
    {
        .animation = 465,
        .attackHop = 5,
        .defeatSound = 1,
    },
    {
        .animation = 465,
        .attackHop = 5,
        .palette = 3,
        .defeatSound = 1,
    },
    {
        .animation = 465,
        .attackHop = 5,
        .palette = 2,
        .defeatSound = 1,
    },
    {
        .animation = 464,
        .isSmall = 1,
        .attackAnim = 3,
    },
    {
        .animation = 464,
        .isSmall = 1,
        .attackAnim = 3,
        .palette = 3,
    },
    {
        .animation = 464,
        .isSmall = 1,
        .attackAnim = 3,
        .palette = 1,
    },
    {
        .animation = 430,
        .attackHop = 3,
        .defeatSound = 1,
    },
    {
        .animation = 430,
        .attackHop = 3,
        .palette = 2,
        .defeatSound = 1,
    },
    {
        .animation = 430,
        .attackHop = 3,
        .palette = 3,
        .defeatSound = 1,
    },
    {
        .animation = 466,
        .defeatSound = 1,
        .effectHeight = 32,
    },
    {
        .animation = 466,
        .palette = 5,
        .defeatSound = 1,
        .effectHeight = 32,
    },
    {
        .animation = 466,
        .palette = 3,
        .defeatSound = 1,
        .effectHeight = 32,
    },
    {
        .animation = 417,
        .attackAnim = 2,
        .attackHop = 7,
        .defeatSound = 1,
    },
    {
        .animation = 417,
        .attackAnim = 2,
        .attackHop = 7,
        .palette = 1,
        .defeatSound = 1,
    },
    {
        .animation = 417,
        .attackAnim = 2,
        .attackHop = 7,
        .palette = 4,
        .defeatSound = 1,
    },
    {
        .animation = 421,
        .defeatSound = 1,
    },
    {
        .animation = 421,
        .palette = 1,
        .defeatSound = 1,
    },
    {
        .animation = 421,
        .palette = 2,
        .defeatSound = 1,
    },
    {
        .animation = 424,
        .attackHop = 5,
        .defeatSound = 1,
        .effectHeight = 64,
    },
    {
        .animation = 424,
        .attackHop = 5,
        .palette = 3,
        .defeatSound = 1,
        .effectHeight = 64,
    },
    {
        .animation = 424,
        .attackHop = 5,
        .palette = 1,
        .defeatSound = 1,
        .effectHeight = 64,
    },
    {
        .animation = 408,
        .attackAnim = 5,
        .defeatSound = 1,
        .effectHeight = 64,
    },
    {
        .animation = 408,
        .attackAnim = 5,
        .palette = 1,
        .defeatSound = 1,
        .effectHeight = 64,
    },
    {
        // Ash Jenna, drawn in the Slime's unused sprite slot (her own art in
        // games/tbs/src/graphics/monster/slime.png), standing in the unused
        // Wise Gryphon's class.
        .animation = 477,
        .attackAnim = 1,
        .defeatSound = 4, // a woman's fall
        .effectHeight = 42,
    },
    {
        .animation = 403,
        .defeatSound = 1,
    },
    {
        .animation = 403,
        .palette = 1,
        .defeatSound = 1,
    },
    {
        .animation = 403,
        .palette = 2,
        .defeatSound = 1,
    },
    {
        .animation = 448,
        .attackHop = 6,
        .palette = 1,
        .defeatSound = 1,
    },
    {
        .animation = 448,
        .attackHop = 6,
        .defeatSound = 1,
    },
    {
        .animation = 448,
        .attackHop = 6,
        .palette = 5,
        .defeatSound = 1,
    },
    {
        .animation = 459,
        .isSmall = 1,
        .attackHop = 7,
        .effectHeight = 32,
    },
    {
        .animation = 459,
        .isSmall = 1,
        .attackHop = 7,
        .palette = 1,
        .effectHeight = 32,
    },
    {
        // Heart, drawn in the Purple Beast's unused sprite slot (her own art
        // in games/tbs/src/graphics/monster/purple_beast.png).
        .animation = 484,
        .attackAnim = 1,
        .defeatSound = 4, // a woman's fall
        .effectHeight = 42,
    },
    {
        .animation = 411,
        .attackAnim = 2,
        .attackHop = 5,
        .defeatSound = 1,
    },
    {
        .animation = 411,
        .attackAnim = 2,
        .attackHop = 5,
        .palette = 2,
        .defeatSound = 1,
    },
    {
        // Ondra, who has Mia's own battle sprite (BATTLE_CHARACTER(MIA)).
        .animation = 487,
        .attackAnim = 1,
        .defeatSound = 4, // a woman's fall
        .effectHeight = 42,
    },
    {
        .animation = 475,
    },
    {
        .animation = 475,
    },
    {
        .animation = 475,
        .palette = 1,
    },
    {
        .animation = 475,
        .palette = 3,
    },
    {
        .animation = 401,
        .attackAnim = 1,
        .defeatSound = 1,
    },
    {
        .animation = 486,
        .attackAnim = 1,
        .palette = 4,
        .defeatSound = 1,
    },
    {
        .animation = 486,
        .attackAnim = 1,
        .attackHop = 4,
        .defeatSound = 1,
    },
    {
        .animation = 486,
        .attackAnim = 1,
        .palette = 2,
        .defeatSound = 1,
    },
    {
        .animation = 476,
        .defeatSound = 2,
    },
    {
        .animation = 478,
        .attackHop = 5,
    },
    {
        .animation = 478,
        .attackHop = 5,
    },
    {
        .animation = 478,
        .attackHop = 5,
        .heavyImpact = 1,
    },
    {
        .animation = 479,
        .attackAnim = 5,
    },
    {
        .animation = 479,
        .attackAnim = 5,
        .heavyImpact = 1,
    },
    {
        .animation = 429,
        .attackHop = 5,
        .defeatSound = 1,
    },
    {
        .animation = 429,
        .attackHop = 5,
        .palette = 5,
        .defeatSound = 1,
    },
    {
        .animation = 429,
        .attackHop = 5,
        .palette = 1,
        .defeatSound = 1,
    },
    {
        .animation = 467,
        .attackAnim = 5,
        .palette = 2,
        .defeatSound = 1,
        .effectHeight = 48,
    },
    {
        .animation = 467,
        .attackAnim = 5,
        .defeatSound = 1,
        .effectHeight = 48,
    },
    {
        .animation = 485,
        .attackHop = 5,
        .defeatSound = 1,
    },
    {
        .animation = 485,
        .attackHop = 5,
        .defeatSound = 1,
    },
    {
        .animation = 485,
        .attackHop = 5,
        .palette = 1,
        .defeatSound = 1,
    },
    {
        .animation = 485,
        .attackHop = 5,
        .palette = 1,
        .defeatSound = 1,
    },
    {
        .animation = 485,
        .attackHop = 5,
        .palette = 2,
        .defeatSound = 1,
    },
    {
        .animation = 485,
        .attackHop = 5,
        .palette = 2,
        .defeatSound = 1,
    },
    {
        .animation = 472,
        .attackAnim = 5,
        .defeatSound = 1,
        .effectHeight = 32,
    },
    {
        .animation = 472,
        .attackAnim = 5,
        .palette = 3,
        .defeatSound = 1,
        .effectHeight = 32,
    },
    {
        .animation = 479,
        .attackAnim = 5,
        .heavyImpact = 1,
    },
    {
        .animation = 474,
        .attackHop = 5,
        .defeatSound = 1,
        .effectHeight = 42,
    },
    {
        .animation = 474,
        .attackHop = 5,
        .palette = 3,
        .defeatSound = 1,
        .effectHeight = 42,
    },
    {
        // Sarah, the optional super boss of Kalay (her own art in
        // games/tbs/src/graphics/monster/sarah.png), in the place of Mia
        // fighting Isaac.
        .animation = 488,
        .attackAnim = 1,
        // She leaps up and comes down on her target (the hop is 27 pixels at
        // its top, landing as her 18-frame POSE_LEAP ends).
        .attackHop = 6,
        .defeatSound = 4, // a woman's fall
        .effectHeight = 42,
    },
    {
        .animation = 471,
        .attackAnim = 2,
        .attackHop = 5,
        .defeatSound = 1,
    },
    {
        .animation = 471,
        .attackAnim = 2,
        .attackHop = 5,
        .palette = 1,
        .defeatSound = 1,
    },
    {
        .animation = 471,
        .attackAnim = 2,
        .attackHop = 5,
        .palette = 4,
        .defeatSound = 1,
    },
    {
        .animation = 481,
        .attackAnim = 5,
        .defeatSound = 1,
    },
    {
        .animation = 483,
        .attackHop = 6,
        .heavyImpact = 1,
        .defeatSound = 3,
    },
    {
        .animation = 415,
        .attackHop = 5,
        .defeatSound = 1,
    },
    {
        .animation = 473,
        .attackHop = 6,
        .effectHeight = 32,
    },
    {
        .animation = 473,
        .attackHop = 6,
        .effectHeight = 32,
    },
    {
        .animation = 473,
        .attackHop = 6,
        .effectHeight = 32,
    },
    {
        .animation = 473,
        .attackHop = 6,
        .effectHeight = 32,
    },
    {
        .animation = 473,
        .attackHop = 6,
        .effectHeight = 32,
    },
    {
        .animation = 473,
        .attackHop = 6,
        .effectHeight = 32,
    },
    {
        .animation = 473,
        .attackHop = 6,
        .effectHeight = 32,
    },
    {
        .animation = 473,
        .attackHop = 6,
        .effectHeight = 32,
    },
    {
        .animation = 433,
        .attackAnim = 4,
        .attackHop = 2,
        .effectHeight = 32,
    },
    {
        .animation = 433,
        .attackAnim = 4,
        .attackHop = 2,
        .effectHeight = 32,
    },
    {
        // Enemy id 160: Umbral Rift "???" (row 152), her own art.
        .animation = 489,
        .attackAnim = 1,
        .defeatSound = 4, // a woman's fall
        .effectHeight = 42,
    },
    {
        .animation = 436,
        .attackAnim = 4,
        .attackHop = 5,
    },
    {
        .animation = 436,
        .attackAnim = 4,
        .attackHop = 5,
    },
    {
        .animation = 436,
        .attackAnim = 4,
        .attackHop = 5,
    },
    {
        .animation = 436,
        .attackAnim = 4,
        .attackHop = 5,
    },
    {
        .animation = 435,
        .attackAnim = 4,
        .attackHop = 2,
    },
    {
        .animation = 435,
        .attackAnim = 4,
        .attackHop = 2,
    },
    {
        .animation = 435,
        .attackAnim = 4,
        .attackHop = 2,
    },
    {
        .animation = 434,
        .attackAnim = 4,
        .attackHop = 5,
    },
    {
        .animation = 434,
        .attackAnim = 4,
        .attackHop = 5,
    },
    {
        .animation = 434,
        .attackAnim = 4,
        .attackHop = 5,
    },
    {
        .animation = 434,
        .attackAnim = 4,
        .attackHop = 5,
    },
    // Enemy id 172, the "???" commander (row 164 of enemies.c): her own art
    // (games/tbs/src/graphics/monster/mystery.png, built by tools/dark_story/
    // build_mystery_art.py).  She dashes at her target in a swirl of dark.
    {
        .animation = 489,
        .attackAnim = 1,
        .defeatSound = 4, // a woman's fall
        .effectHeight = 42,
    },
    // Enemy id 173: Umbral Rift Heart (row 165), her own art.
    {
        .animation = 484,
        .attackAnim = 1,
        .defeatSound = 4, // a woman's fall
        .effectHeight = 42,
    },
    // Enemy id 174: the Vengeful Wraith (row 166), Dark Dawn's Karis in the
    // Umbral Rift, in the author's own art (assets/wraith, SPR_491).
    {
        .animation = 491,
        .attackAnim = 1,
        .defeatSound = 4, // a woman's fall
        .effectHeight = 42,
    },
    // Enemy id 175 (row 167): independent Menardi Atropos battle art.
    {
        .animation = 492,
        .attackAnim = 1,
        .defeatSound = 4, // a woman's fall
        .heavyImpact = 1,
        .effectHeight = 58,
    },
    // Enemy id 176: Aja (row 168), approved Pass 18 cache bank.
    {
        .animation = AJA_BATTLE_SPRITE,
        .attackAnim = 1,
        .defeatSound = 4, // a woman's fall
        .effectHeight = 42,
    },
    // Enemy id 177: campaign Heart, exact existing row 109 visual settings.
    {
        .animation = 484,
        .attackAnim = 1,
        .defeatSound = 4, // a woman's fall
        .effectHeight = 42,
    },
    // Enemy id 178: exact original Kegare sprite settings (row 112).
    {
        .animation = 487,
        .attackAnim = 1,
        .defeatSound = 4, // a woman's fall
        .effectHeight = 42,
    },
    // Enemy id 179: original solo-test sprite settings (id 172).
    {
        .animation = 489,
        .attackAnim = 1,
        .defeatSound = 4, // a woman's fall
        .effectHeight = 42,
    },
    // Pass 53: temporary Earth Golem native art, not approved final artwork.
    {
        .animation = 403,
        .palette = 1,
        .defeatSound = 1,
    },
    // Dune Sentinel: native golem art for this trial.
    {
        .animation = 403,
        .palette = 0,
        .defeatSound = 1,
    },
    // Enemy id 182: a driver of Bilibin's cart, as id 29.
    {
        .animation = 486,
        .attackAnim = 1,
        .attackHop = 4,
        .defeatSound = 1,
    },
    // Enemy id 183: the old driver, as id 31.
    {
        .animation = 486,
        .attackAnim = 1,
        .defeatSound = 1,
    },
    // Enemy id 184: Root Warden, TLA Treant artwork (native test pending).
    {
        .animation = 505,
        .attackAnim = 2,
        .attackHop = 5,
        .defeatSound = 1,
    },
    // Enemy id 185: Lens Sentinel, provisional native donor row 95.
    {
        .animation = 403,
        .palette = 2,
        .defeatSound = 1,
    },
    // Enemy id 186: Rite Warden, provisional native donor row 17.
    {
        .animation = 404,
        .palette = 2,
    },
    // Enemy id 187: Altin hired thief, native hired-thief art.
    {
        .animation = 486,
        .attackAnim = 1,
        .palette = 4,
        .defeatSound = 1,
    },
    // Enemy id 188: Altin thief chief, native chief art.
    {
        .animation = 486,
        .attackAnim = 1,
        .attackHop = 4,
        .defeatSound = 1,
    },
    // Enemy id 189: Grave Keeper, TLA Mummy artwork.
    {
        .animation = 507,
        .attackAnim = 2,
    },
    // Enemy id 190: Bone Scribe, TLA Skull Mage artwork.
    {
        .animation = 508,
        .attackAnim = 2,
    },
    // Enemy id 191: Xian Aja, same approved character sprite.
    {
        .animation = AJA_BATTLE_SPRITE,
        .attackAnim = 1,
        .defeatSound = 4, // a woman's fall
        .effectHeight = 42,
    },
    // Enemy id 192: Mogall Kegare, existing independent battle sprite.
    {
        .animation = 487,
        .attackAnim = 1,
        .defeatSound = 4, // a woman's fall
        .effectHeight = 42,
    },
    // Enemy id 193: early Ash Jenna, unchanged approved sword art.
    {
        .animation = 477,
        .attackAnim = 1,
        .defeatSound = 4, // a woman's fall
        .effectHeight = 42,
    },
    // Enemy id 194: Kalay Aja, the approved existing sword art.
    {
        .animation = AJA_BATTLE_SPRITE,
        .attackAnim = 1,
        .defeatSound = 4, // a woman's fall
        .effectHeight = 42,
    },
    // Enemy id 195: Altin Kegare, same approved battle artwork.
    {
        .animation = 487,
        .attackAnim = 1,
        .defeatSound = 4, // a woman's fall
        .effectHeight = 42,
    },
    // Enemy id 196: Gondowan Heart, existing approved artwork.
    {
        .animation = 484,
        .attackAnim = 1,
        .defeatSound = 4, // a woman's fall
        .effectHeight = 42,
    },
    // Enemy id 197: the Cistern Beast, Toadonpa's artwork with its broken chains.
    {
        .animation = 474,
        .attackHop = 5,
        .defeatSound = 1,
        .effectHeight = 42,
    },
    // Enemy id 198: the prologue's Wise One, his own field sprite enlarged.
    {
        .animation = SPRITE_WISE_ONE_BATTLE,
        .attackAnim = 1,
        .effectHeight = 42,
    },
    // Enemy id 199: Royal Sentinel, Lost Age's own Sentinel, TLA art and presentation.
    {
        .animation = 524,
        .attackAnim = 1,
        .attackHop = 7,
        .heavyImpact = 1,
        .defeatSound = 2,
    },
    // Enemy id 200: Jezera unveiled, the author-approved R594 battle art.
    {
        .animation = SPRITE_JEZERA_BATTLE,
        .defeatSound = 4, // a woman's fall: SE_WOMAN_FALLS, not the men's
        .attackHop = 4, // up and down in the 13 frames she travels
        .effectHeight = 42,
    },
    // Enemy id 201: early Nythera receiver guardian, existing statue presentation.
    {
        .animation = 467,
        .attackAnim = 5,
        .palette = 2,
        .defeatSound = 1,
        .effectHeight = 48,
    },    // Enemy id 202: Captain Rusk, the Colosso warrior in plain steel (the three finalists keep the coloured mails).
    {
        .animation = 485,
        .palette = 6, // SPRITE_COLOR_GREY
        .attackHop = 5,
        .defeatSound = 1,
    },
    // Enemy id 203: Dusk Wolf, a Lost Age monster reworked for Nereth (creatures/five.py).
    {
        .animation = 519,
        .attackAnim = 1,
        .attackHop = 4,
        .defeatSound = 1,
        .effectHeight = 42,
    },
    // Enemy id 204: Wyvern, a Lost Age monster reworked for Nereth (creatures/five.py).
    {
        .animation = 520,
        .attackAnim = 1,
        .attackHop = 6,
        .defeatSound = 2,
    },
    // Enemy id 205: Little Death, a Lost Age monster reworked for Nereth (creatures/five.py).
    {
        .animation = 521,
        .attackAnim = 1,
        .attackHop = 5,
        .defeatSound = 1,
    },
    // Enemy id 206: Soul Army, a Lost Age monster reworked for Nereth (creatures/five.py).
    {
        .animation = 522,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 207: Crown Armor, a Lost Age monster reworked for Nereth (creatures/five.py).
    {
        .animation = 523,
        .attackAnim = 1,
        .attackHop = 5,
        .heavyImpact = 1,
        .defeatSound = 2,
    },
    // Enemy id 208: Veyra. Karst's own animation, repainted and given a sword (battleforge/creatures/swordswoman.py).
    {
        .animation = 525,
        .attackAnim = 5,
        .defeatSound = 4, // a woman's fall
    },
    // Enemy id 209: Headsman. The Lost Age beastman's animation, repainted and given an axe (creatures/beasts.py).
    {
        .animation = 526,
        .attackAnim = 2,
        .attackHop = 4,
        .defeatSound = 1,
    },
    // Enemy id 210: Horn Raptor. The Lost Age raptor's animation, repainted and given horns (creatures/beasts.py).
    {
        .animation = 527,
        .attackAnim = 1,
        .attackHop = 7,
        .defeatSound = 1,
    },
    // Enemy ids 211 to 213: Nereth's sea, Lost Age creatures reworked (creatures/sea.py).
    {
        .animation = 528,
        .attackAnim = 3,
        .defeatSound = 1,
    },
    {
        .animation = 529,
        .attackAnim = 8,
        .attackHop = 7,
        .defeatSound = 2,
        .effectHeight = 60,
    },
    {
        .animation = 530,
        .isSmall = 1,
        .attackAnim = 3,
    },
    // Enemy id 214: Corvus. The Lost Age dark wizard's animation, with a real face and a lamp (creatures/salt.py).
    {
        .animation = 586,
        .attackAnim = 4,
        .defeatSound = 1,
    },
    // Enemy id 215: Salt-Warden. The Lost Age gladiator's animation, repainted and given a rake-spear (creatures/salt.py).
    {
        .animation = 587,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 216: Maelis (creatures/steward.py).
    {
        .animation = 588,
        .attackAnim = 5,
        .defeatSound = 4, // a woman's fall
    },
    // Enemy id 217: Vaelen, who leaps (creatures/vaelen.py).
    {
        .animation = 589,
        .attackHop = 6,
        .attackAnim = 5,
        .defeatSound = 4, // a woman's fall
    },
    // Enemy id 218: Saltmaw. The Lost Age's sea beast, blind and under a crust of salt (creatures/brine.py).
    {
        .animation = 603,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 2,
        .effectHeight = 60,
    },
    // Enemy id 219: Salt Louse. The Lost Age's crawler, the same way.
    {
        .animation = 604,
        .attackAnim = 3,
        .defeatSound = 1,
    },
    // Enemy id 220: Dresk. The Lost Age's brawler, repainted (creatures/lockmen.py).
    {
        .animation = 636,
        .attackAnim = 5,
        .defeatSound = 1,
    },
    // Enemy id 221: Drill-Keeper. The Lost Age's axe warrior, the same way.
    {
        .animation = 637,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 222: the Dusk Wolf of id 203, met early.
    {
        .animation = 519,
        .attackAnim = 1,
        .attackHop = 4,
        .defeatSound = 1,
        .effectHeight = 42,
    },
    // Enemy id 223: the Lamp Moth. The Lost Age's harpy made over (creatures/lampmoth.py).
    {
        .animation = 647,
        .attackAnim = 4,
        .attackHop = 4,
        .heavyImpact = 1,
        .defeatSound = 1,
        .effectHeight = 52,
    },
    // Enemy id 224: Soot Moth. The Lost Age's small moth (creatures/sootmoth.py).
    {
        .animation = 648,
        .attackAnim = 1,
        .attackHop = 4,
        .defeatSound = 1,
        .effectHeight = 30,
    },
    // Enemy id 225: Achlys, of Vaelen's guard (creatures/achlys.py).
    {
        .animation = 649,
        .attackAnim = 5,
        .defeatSound = 4, // a woman's fall
    },
    // Enemy id 226: Lethe, of Vaelen's guard (creatures/lethe.py, who leaps).
    {
        .animation = 650,
        .attackAnim = 5,
        .attackHop = 6,
        .defeatSound = 4, // a woman's fall
    },
    // Enemy id 227: Nemesis, of Vaelen's guard (creatures/nemesis.py).
    {
        .animation = 651,
        .attackAnim = 5,
        .heavyImpact = 1,
        .defeatSound = 4, // a woman's fall
    },
    // Enemy id 228: one of the king's soldiers (creatures/kings_soldier.py).
    {
        .animation = 653,
        .attackAnim = 5,
        .defeatSound = 4,
    },
    // Enemy id 229: Makaria, of Namaris (creatures/namaris_four.py).
    {
        .animation = 669,
        .attackAnim = 5,
        .attackHop = 0,
        .heavyImpact = 1,
        .defeatSound = 4, // a woman's fall
    },
    // Enemy id 230: Keres, of Namaris (creatures/namaris_four.py).
    {
        .animation = 670,
        .attackAnim = 5,
        .attackHop = 6,
        .defeatSound = 4, // a woman's fall
    },
    // Enemy id 231: Melinoe, of Namaris (creatures/namaris_four.py).
    {
        .animation = 671,
        .attackAnim = 5,
        .attackHop = 0,
        .defeatSound = 4, // a woman's fall
    },
    // Enemy id 232: Alecto, of Namaris (creatures/namaris_four.py).
    {
        .animation = 672,
        .attackAnim = 5,
        .attackHop = 4,
        .heavyImpact = 1,
        .defeatSound = 4, // a woman's fall
    },
    // Enemy id 233: Undertow (creatures/drains.py).
    {
        .animation = 677,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 2,
        .effectHeight = 60,
    },
    // Enemy id 234: Drain Urchin, the same way.
    {
        .animation = 678,
        .attackAnim = 3,
        .defeatSound = 1,
    },
    // Enemy id 235: Sluice Crab, the same way.
    {
        .animation = 679,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 236: Pipe Snail, the same way.
    {
        .animation = 680,
        .attackAnim = 3,
        .defeatSound = 1,
    },
    // Enemy id 237: a gaol guard: the soldier's drawing in plain grey.
    {
        .animation = 653,
        .palette = 6, // SPRITE_COLOR_GREY
        .attackAnim = 5,
        .defeatSound = 4,
    },
    // Enemy id 238: Falls Heron (creatures/falls.py).
    {
        .animation = 721,
        .attackAnim = 3,
        .defeatSound = 1,
    },
    // Enemy id 239: Grotto Maw, the same way.
    {
        .animation = 722,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 240: Wheelback (creatures/hunts.py); frames 12 to 23 are without the cart.
    {
        .animation = 723,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 241: Cliff Ape (creatures/canyon.py).
    {
        .animation = 734,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 242: Frost Trunk, the same way.
    {
        .animation = 735,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 243: Snow Jackal (creatures/namaris_beasts.py).
    {
        .animation = 740,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 244: Rime Vulture (creatures/namaris_beasts.py).
    {
        .animation = 741,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 245: Thicket Imp (creatures/namaris_beasts.py).
    {
        .animation = 742,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 246: Choir Knight (creatures/namaris_beasts.py).
    {
        .animation = 743,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 247: Slag Scorpion (creatures/namaris_beasts.py).
    {
        .animation = 744,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 248: Stoker (creatures/namaris_beasts.py).
    {
        .animation = 745,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 249: Night Orb (creatures/weyard_beasts.py).
    {
        .animation = 746,
        .isSmall = 1,
        .attackAnim = 3,
        .defeatSound = 1,
    },
    // Enemy id 250: Grave Sprite (creatures/weyard_beasts.py).
    {
        .animation = 747,
        .isSmall = 1,
        .attackAnim = 3,
        .defeatSound = 1,
    },
    // Enemy id 251: Rust Beetle (creatures/weyard_beasts.py).
    {
        .animation = 748,
        .isSmall = 1,
        .attackAnim = 3,
        .defeatSound = 1,
    },
    // Enemy id 252: Cistern Drake (creatures/weyard_beasts.py).
    {
        .animation = 749,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 253: Lantern Mole (creatures/weyard_beasts.py).
    {
        .animation = 750,
        .isSmall = 1,
        .attackAnim = 3,
        .defeatSound = 1,
    },
    // Enemy id 254: Dust Scorpion (creatures/weyard_beasts.py).
    {
        .animation = 751,
        .isSmall = 1,
        .attackAnim = 3,
        .defeatSound = 1,
    },
    // Enemy id 255: Sundial Hawk (creatures/weyard_beasts.py).
    {
        .animation = 752,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 256: Rite Keeper (creatures/weyard_beasts.py).
    {
        .animation = 753,
        .isSmall = 1,
        .attackAnim = 3,
        .defeatSound = 1,
    },
    // Enemy id 257: Sanctum Fiend (creatures/weyard_beasts.py).
    {
        .animation = 754,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 258: Longlegs (creatures/rares.py).
    {
        .animation = 755,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 259: Old Briar (creatures/rares.py).
    {
        .animation = 756,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 260: Grumm (creatures/rares.py).
    {
        .animation = 757,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 261: Linen Jack (creatures/rares.py).
    {
        .animation = 758,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 262: Marrow (creatures/rares.py).
    {
        .animation = 759,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 263: Brand (creatures/rares.py).
    {
        .animation = 760,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 264: Verdigris (creatures/rares.py).
    {
        .animation = 761,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 265: Kingsmane (creatures/rares.py).
    {
        .animation = 762,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 266: Hobnail (creatures/rares.py).
    {
        .animation = 763,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 267: Deepwing (creatures/rares.py).
    {
        .animation = 764,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 268: Burrtail (creatures/rares.py).
    {
        .animation = 765,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 269: Old Gold (creatures/rares.py).
    {
        .animation = 766,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 270: Saltpaw (creatures/hunts.py).
    {
        .animation = 767,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 271: False Lamp (creatures/hunts.py).
    {
        .animation = 768,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 272: Old Thatch (creatures/hunts.py).
    {
        .animation = 769,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 273: The Baker (creatures/hunts.py).
    {
        .animation = 770,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 274: Kaelen (creatures/kaelen_persephone.py).
    {
        .animation = 775,
        .attackAnim = 5,
        .attackHop = 0,
        .heavyImpact = 1,
        .defeatSound = 4, // a woman's fall
    },
    // Enemy id 275: Persephone (creatures/kaelen_persephone.py).
    {
        .animation = 776,
        .attackAnim = 5,
        .attackHop = 6,
        .heavyImpact = 1,
        .defeatSound = 4, // a woman's fall
    },
    // Enemy id 276: Cinderback (creatures/lava_creature.py).
    {
        .animation = 793,
        .attackAnim = 8,
        .heavyImpact = 1,
        .defeatSound = 1,
    },
    // Enemy id 277: Glassback (creatures/glassback.py).
    {
        .animation = 802,
        .attackAnim = 8,
        .defeatSound = 1,
    },
};
// clang-format on
