/* Experimental lighting lives in a separate ROM object: shared by field
 * and battle, avoiding pressure on their fixed far-call banks. */
#include "ashfall_day_night.h"
#include "types.h"
#include "save_block.h"
#include "io_reg.h"

/* Permanent story-local darkness, even in the default clock-disabled ROM. */
unsigned AshfallMoonlight_Update(int x, int z, unsigned previous) {
  unsigned level = AshfallMoonlight_Darkness(x,z);
#if ASHFALL_DAY_NIGHT
  (void)previous;
  if (level > AshfallClock_Darkness(gSaveBlock.ashfallDayClock)) REG_BLDY = level;
#else
  if (level || previous) {
    REG_BLDCNT = BLDCNT_TGT1_BG1 | BLDCNT_TGT1_BG2 | BLDCNT_TGT1_BG3 |
                 BLDCNT_EFFECT_DARKEN | BLDCNT_TGT2_ALL;
    REG_BLDY = level;
  }
#endif
  return level;
}
#if ASHFALL_DAY_NIGHT
#include "scene_ids.h"
#include "resource_ids.h"
#include "speaker.h"
#include "battle_work.h"
#include "battle_display.h"
#include "farcall/runtime.h"
#include "../battle/battle/night_backdrop_palettes.inc"

#define COLOR_HALF 224
/* Experimental exterior policy: settlement exteriors and exposed dungeon maps.
 * Enclosed chambers and protected story arenas retain their own lighting.
 * The permanently dark moonlit village is not registered yet. */
static unsigned AshfallTown_Policy(void) {
  /* SceneId symbols are linker absolute values, not C case constants. */
  if ((s16)gSaveBlock.sceneId == (s32)&SceneId_Blackmere) return 2;
  if (ASHFALL_OUTDOOR_TOWN(gSaveBlock.sceneId)) return 1;
  if (ASHFALL_OUTDOOR_DUNGEON(gSaveBlock.sceneId)) return 3;
  return 0;
}

static unsigned AshfallTown_PaletteEntry(struct PaletteFade *work,
                                         unsigned i, unsigned level,
                                         unsigned policy) {
  /* Blackmere's slot 95 is the seven existing lamp cores, confirmed
   * by a visible-pixel audit. No other map gets this slot by default. */
  unsigned day = work->palette[i], sunset, night;
  unsigned emissive = policy == 2 && i == 95;
  if (!level) return day;
  sunset = policy == 3 ? AshfallOutdoor_Color(day, 3) : AshfallTown_Color(day, 3, emissive);
  if (level <= 128u)
    return AshfallBattle_Mix(day, sunset, AshfallBattle_Ease(level));
  night = policy == 3 ? AshfallOutdoor_Color(day, 6) : AshfallTown_Color(day, 6, emissive);
  return AshfallBattle_Mix(sunset, night, AshfallBattle_Ease(level-128u));
}

static void AshfallTown_BuildAmbient(struct PaletteFade *work, u16 *dst,
                                     unsigned level, unsigned policy) {
  unsigned i, c;
  if (!policy) return;
  for (i = 0; i < COLOR_HALF; ++i) {
    c = AshfallTown_PaletteEntry(work, i, level, policy);
    dst[3*i] = c & 0x7c00;
    dst[3*i+1] = (c & 0x3e0) << 5;
    dst[3*i+2] = (c & 31) << 10;
  }
}

/* A clock change may replace only a settled, previously ambient target.
 * Explicit script tints keep ownership until the engine requests NONE again.
 * Source palette, OBJ targets, hardware blend and animation scripts are
 * untouched. The usual palette task queues the updated palette at VBlank. */
static void AshfallTown_RefreshPalette(unsigned *lastLevel) {
  struct PaletteFade *work = gPaletteFadeWork;
  unsigned policy = AshfallTown_Policy();
  unsigned level = AshfallBattle_Grade(gSaveBlock.ashfallDayClock);
  unsigned i, c;
  if (!policy || !work || *lastLevel == level || work->duration) return;
  for (i = 1; i < COLOR_HALF; ++i) {
    c = AshfallTown_PaletteEntry(work, i, *lastLevel, policy);
    if (work->target[3*i] != (c & 0x7c00) ||
        work->target[3*i+1] != ((c & 0x3e0) << 5) ||
        work->target[3*i+2] != ((c & 31) << 10)) {
      *lastLevel = level;
      return;
    }
  }
  AshfallTown_BuildAmbient(work, work->target, level, policy);
  PaletteFade_StartInterpolation(16);
  *lastLevel = level;
}

void AshfallTown_ApplyAmbient(struct PaletteFade *work, u16 *dst) {
  AshfallTown_BuildAmbient(work, dst, AshfallBattle_Grade(gSaveBlock.ashfallDayClock),
                           AshfallTown_Policy());
}

unsigned AshfallLighting_Level(void) {
  return AshfallBattle_Grade(gSaveBlock.ashfallDayClock);
}

void AshfallLighting_Tick(int world, unsigned *lastLevel) {
  gSaveBlock.ashfallDayClock = AshfallClock_Advance(gSaveBlock.ashfallDayClock);
  if (world) {
    /* TLA Kibombo: BG1-3 only; neither sprites nor UI. The hardware
     * world-map pilot remains brightness-only, unlike outdoor maps. */
    REG_BLDCNT = BLDCNT_TGT1_BG1 | BLDCNT_TGT1_BG2 | BLDCNT_TGT1_BG3 |
                 BLDCNT_EFFECT_DARKEN | BLDCNT_TGT2_ALL;
    REG_BLDY = AshfallClock_Darkness(gSaveBlock.ashfallDayClock);
  } else {
    AshfallTown_RefreshPalette(lastLevel);
  }
}

/* Only ordinary random environmental encounters inherit ambient lighting.
 * Scripted and no-escape battles keep their authored palette and clock frozen:
 * this protects every superboss and both Venus Lighthouse finale battles,
 * even if their backdrop is also used by ordinary outdoor encounters. */
void AshfallBattle_ApplyNightPalette(s32 resourceId, u16 *palette) {
  const u16 *night = NULL, *sunset = NULL;
  unsigned amount, i;
  if (gSaveBlock.battleType != BATTLE_TYPE_NORMAL ||
      (gSaveBlock.returnScene != (s16)(s32)&SceneId_WorldMap &&
       !ASHFALL_OUTDOOR_DUNGEON(gSaveBlock.returnScene) &&
       !ASHFALL_OUTDOOR_TOWN(gSaveBlock.returnScene))) return;
  amount = AshfallClock_Darkness(gSaveBlock.ashfallDayClock);
  if (!amount) return;
  if ((u16)resourceId == (u16)(s32)&ResourceId_GrasslandBackdrop)
    { night = NightPalette_grassland; sunset = SunsetPalette_grassland; }
  else if ((u16)resourceId == (u16)(s32)&ResourceId_ForestBackdrop)
    { night = NightPalette_forest; sunset = SunsetPalette_forest; }
  else if ((u16)resourceId == (u16)(s32)&ResourceId_DesertBackdrop)
    { night = NightPalette_desert; sunset = SunsetPalette_desert; }
  else if ((u16)resourceId == (u16)(s32)&ResourceId_BeachBackdrop)
    { night = NightPalette_beach; sunset = SunsetPalette_beach; }
  else if ((u16)resourceId == (u16)(s32)&ResourceId_SnowfieldBackdrop)
    { night = NightPalette_snowfield; sunset = SunsetPalette_snowfield; }
  else if ((u16)resourceId == (u16)(s32)&ResourceId_KolimaForestBackdrop)
    { night = NightPalette_kolima_forest; sunset = SunsetPalette_kolima_forest; }
  else if ((u16)resourceId == (u16)(s32)&ResourceId_MogallForestBackdrop)
    { night = NightPalette_mogall_forest; sunset = SunsetPalette_mogall_forest; }
  else if ((u16)resourceId == (u16)(s32)&ResourceId_LamakanDesertBackdrop)
    { night = NightPalette_lamakan_desert; sunset = SunsetPalette_lamakan_desert; }
  else if ((u16)resourceId == (u16)(s32)&ResourceId_SuhallaDesertBackdrop)
    { night = NightPalette_suhalla_desert; sunset = SunsetPalette_suhalla_desert; }
  else if ((u16)resourceId == (u16)(s32)&ResourceId_SuhallaGateBackdrop)
    { night = NightPalette_suhalla_gate; sunset = SunsetPalette_suhalla_gate; }
  else if ((u16)resourceId == (u16)(s32)&ResourceId_TretTreeBranchBackdrop)
    { night = NightPalette_tret_tree_branch; sunset = SunsetPalette_tret_tree_branch; }
  else if ((u16)resourceId == (u16)(s32)&ResourceId_PirateShipBackdrop)
    { night = NightPalette_pirate_ship; sunset = SunsetPalette_pirate_ship; }
  else if ((u16)resourceId == (u16)(s32)&ResourceId_ColossoBackdrop)
    { night = NightPalette_colosso; sunset = SunsetPalette_colosso; }
  else if ((u16)resourceId == (u16)(s32)&ResourceId_BabiLighthouseBackdrop)
    { night = NightPalette_babi_lighthouse; sunset = SunsetPalette_babi_lighthouse; }
  else if ((u16)resourceId == (u16)(s32)&ResourceId_TolbiShipDeckBackdrop)
    { night = NightPalette_tolbi_ship_deck; sunset = SunsetPalette_tolbi_ship_deck; }
  if (!night) return;
  for (i = 0; i < 128; i++)
    palette[i] = AshfallClock_SunsetColor(palette[i], sunset[i], night[i], amount);
}
/* One environment only until live spell and performance controls pass. */
int AshfallBattle_GrasslandEligible(s32 resourceId) {
  return (u16)resourceId == (u16)(s32)&ResourceId_GrasslandBackdrop &&
    gSaveBlock.battleType == BATTLE_TYPE_NORMAL &&
    gSaveBlock.returnScene == (s16)(s32)&SceneId_WorldMap;
}
static unsigned AshfallBattle_GrasslandColor(unsigned day, unsigned i,
    unsigned grade, unsigned weight, unsigned stars) {
  unsigned base;
  if (grade <= 128u) return AshfallBattle_Mix(day, SunsetPalette_grassland[i], weight);
  /* Native indexed sky: keep the moon/stars at sky luminance until dusk. */
  switch (i) {
    case 60: case 127: case 126: base = 96; break;
    case 99: base = 95; break;
    case 91: base = 97; break;
    case 92: base = 94; break;
    default: return AshfallBattle_Mix(SunsetPalette_grassland[i], NightPalette_grassland[i], weight);
  }
  return AshfallBattle_SkyMix(SunsetPalette_grassland[i], NightPalette_grassland[base],
      NightPalette_grassland[i], weight, stars);
}
void AshfallBattle_GrasslandPalette(const u16 *day, u16 *dest, unsigned grade) {
  unsigned i, phase = grade > 128u ? grade-128u : grade;
  unsigned weight = AshfallBattle_Ease(phase);
  unsigned stars = grade > 128u ? AshfallBattle_StarEase(phase) : 0;
  for (i = 0; i < 128; ++i)
    dest[i] = AshfallBattle_GrasslandColor(day[i], i, grade, weight, stars);
}
/* Never seize palette ownership from an animation. Both the engine's source
 * palette and visible palette must still match our last ambient grade. */
int AshfallBattle_GrasslandRefresh(const u16 *day, u16 *palette,
                                  volatile u16 *hardware, unsigned before, unsigned after) {
  unsigned i, phase = before > 128u ? before-128u : before;
  unsigned weight = AshfallBattle_Ease(phase);
  unsigned stars = before > 128u ? AshfallBattle_StarEase(phase) : 0;
  for (i = 0; i < 128; ++i) {
    if (hardware[i] != palette[i] ||
        palette[i] != AshfallBattle_GrasslandColor(day[i], i, before, weight, stars)) return 0;
  }
  AshfallBattle_GrasslandPalette(day, palette, after);
  for (i = 0; i < 128; ++i) hardware[i] = palette[i];
  return 1;
}
void AshfallBattle_LoadAmbient(s32 resourceId, const u16 *day, u16 *palette,
                               struct BattleBackgroundWork *view) {
  view->ambientResource = 0;
  if (AshfallBattle_GrasslandEligible(resourceId)) {
    view->ambientResource = resourceId;
    view->ambientGrade = AshfallBattle_Grade(gSaveBlock.ashfallDayClock);
    AshfallBattle_GrasslandPalette(day, palette, view->ambientGrade);
  } else {
    AshfallBattle_ApplyNightPalette(resourceId, palette);
  }
}
/* Reuse the existing VBlank task; advance the saved clock even while an
 * alternate summon background owns the palette. Resume gradually. */
void AshfallBattle_StepAmbient(struct BattleWork *battle, struct BattleBackgroundWork *view,
                               volatile u16 *hardware) {
  unsigned target, next;
  /* The clock is independent of the backdrop. Even an ordinary indoor
   * encounter consumes time; only its visuals are exempt. Scripted battles
   * pause the clock and keep authored lighting. */
  if (gSaveBlock.battleType != BATTLE_TYPE_NORMAL) return;
  gSaveBlock.ashfallDayClock = AshfallClock_Advance(gSaveBlock.ashfallDayClock);
  if (!AshfallBattle_GrasslandEligible(battle->background)) return;
  if (!view->ambientResource || view->busy || battle->brightness != (1 << 16)) return;
  target = AshfallBattle_Grade(gSaveBlock.ashfallDayClock);
  if (target == (unsigned)view->ambientGrade || (gSaveBlock.ashfallDayClock & 7u)) return;
  next = target > (unsigned)view->ambientGrade ? view->ambientGrade + 1 : view->ambientGrade - 1;
  if (AshfallBattle_GrasslandRefresh(Resource_GetTableEntryFar(view->ambientResource),
      battle->palette, hardware, view->ambientGrade, next)) view->ambientGrade = next;
}
#endif
