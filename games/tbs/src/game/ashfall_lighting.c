/* Experimental lighting lives in a separate ROM object: shared by field
 * and battle, avoiding pressure on their fixed far-call banks. */
#include "ashfall_day_night.h"
#include "types.h"
#include "save_block.h"
#include "io_reg.h"
#include "flags.h"
#include "scene_ids.h"
#include "actor.h"
#include "event_layer.h"
#include "scene_tables.h"
#include "speaker.h"
#include "heap_slots.h"
#include "palbuf.h"
#include "farcall/game.h"
#include "farcall/overworld.h"
#include "farcall/runtime.h"

/* The evening before the camp at the edge of the Lamakan Desert (Camp_OnArrival, field/story_scenes.c): night comes down over the world map between Lama
 * Temple and the desert, in eight steps, to the camp's own night. The next morning it is day again. */
static unsigned AshfallDusk_Level(int x, int z) {
  unsigned dx = x > 6888 ? x - 6888 : 6888 - x, dz = z > 1828 ? z - 1828 : 1828 - z, d = dx > dz ? dx + dz / 2u : dz + dx / 2u;
  if (gSaveBlock.sceneId != (s16)(s32)&SceneId_WorldMap || d >= 96u || GameFlag_GetFar(FLAG_LAMAKAN_CAMP) || GameFlag_GetFar(FLAG_KEGARE_TWIN_SEEN) ||
      GameFlag_GetFar(FLAG_DARK_KEGARE_MET) || GameFlag_GetFar(FLAG_LAMAKAN_MANTICORE_BEATEN) || GameFlag_GetFar(FLAG_KALAY_REACHED) ||
      !GameFlag_GetFar(FLAG_IN_PARTY(ACTOR_MIA)) || !GameFlag_GetFar(FLAG_IN_PARTY(ACTOR_IVAN))) return 0;
  return d <= 16u ? 8u : (96u - d) / 10u;
}
static void AshfallDusk_Show(unsigned dusk, unsigned before, unsigned frames) {
  struct PaletteFade *work = gPaletteFadeWork;
  u16 *to;
  unsigned i, day;
  if (!work) return;
  if (!before) PaletteFade_SetSourceFar(PALETTE_TINT_NONE, PALETTES_ALL); /* from the day's own colours: the map holds none until now */
  PaletteFade_SetTargetFar(PALETTE_TINT_CUSTOM | RGB(3, 4, 9), PALETTES_ALL);
  for (i = 0, to = work->target, day = 16u - 2u * dusk; i < 448u; i++, to += 3) {
    unsigned c = work->palette[i];
    if (i == 224u) day = 16u - dusk; /* people and the marks of the towns: half as dark, to be seen */
    to[0] = ((c & 0x7c00) * day + to[0] * (16u - day)) >> 4;
    to[1] = (((c & 0x3e0) << 5) * day + to[1] * (16u - day)) >> 4;
    to[2] = (((c & 31) << 10) * day + to[2] * (16u - day)) >> 4;
  }
  PaletteFade_StartInterpolationFar(frames);
}

/* Permanent story-local darkness, even in the default clock-disabled ROM.
 * What it returns comes back as `previous`: the darkness, the dusk above it, and a mark that the map has been lit once. */
enum { DUSK_SHIFT = 4, LIT_ONCE = 0x100 };
unsigned AshfallMoonlight_Update(int x, int z, unsigned before) {
  unsigned level = AshfallMoonlight_Darkness(x,z), dusk = AshfallDusk_Level(x, z), previous = before & 15u;
  if (dusk != (before >> DUSK_SHIFT & 15u)) AshfallDusk_Show(dusk, before >> DUSK_SHIFT & 15u, before & LIT_ONCE ? 30 : 1);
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
  return level | dusk << DUSK_SHIFT | LIT_ONCE;
}
#if ASHFALL_DAY_NIGHT
#include "scene_ids.h"
#include "ashfall_lower_world.h"
#include "resource_ids.h"
#include "speaker.h"
#include "battle_work.h"
#include "battle_display.h"
#include "farcall/runtime.h"
#include "../battle/battle/night_backdrop_palettes.inc"
#include "ashfall_atmosphere_palette_fast.h"
#include "iwram_call.h"

extern volatile u32 gFrameCount;
#define COLOR_HALF 224
/* The towns of the lower world have no sun, at any hour. In the open, the
 * crystal roof's thin blue-green light; in a room, lamp and hearth alone, with
 * nothing brighter than they are behind a window; in deep stone, less again. */
enum { BELOW_OPEN = 8, BELOW_ROOM, BELOW_STONE };
static unsigned AshfallBelow_Color(unsigned c, unsigned policy, unsigned i, unsigned lamp) {
  static const u8 light[3][5] = {
    /* keeps its colour, red, green, blue (of 64), brightest allowed */
    {42, 28, 39, 46, 21}, {52, 47, 37, 29, 22}, {44, 38, 44, 50, 22}};
  const u8 *l = light[policy - BELOW_OPEN];
  s32 ch[3], lum, k, top = 0;
  ch[0] = c & 31; ch[1] = (c >> 5) & 31; ch[2] = (c >> 10) & 31;
  if (lamp) return 30u | (23u << 5) | (11u << 10);
  lum = (2 * ch[0] + 5 * ch[1] + ch[2]) >> 3;
  for (k = 0; k < 3; k++) {
    ch[k] = ((lum * (64 - l[0]) + ch[k] * l[0]) * l[k + 1] + 2048) >> 12;
    if (ch[k] > top) top = ch[k];
  }
  /* Daylight is what stands out: draw the brightest colours down together. */
  if (i && top > l[4] - 4)
    for (k = 0; k < 3; k++) ch[k] = ch[k] * ((l[4] - 4) * 2 + top) / (3 * top);
  return ch[0] | (ch[1] << 5) | (ch[2] << 10);
}
/* Experimental exterior policy: settlement exteriors and exposed dungeon maps.
 * Enclosed chambers and protected story arenas retain their own lighting.
 * The permanently dark moonlit village is not registered yet. */
/* The barricade's movable section uses the shared 8-bit field sprite
 * palette. Match it to the fixed timbers, keeping both UI banks intact. */
static unsigned AshfallTown_ColorCount(void) {
  return gSaveBlock.sceneId == (s32)&SceneId_BilibinBarricade ? 2 * COLOR_HALF : COLOR_HALF;
}
static unsigned AshfallTown_Policy(void) {
  /* Bleakwatch's maps are painted without a sun already. */
  if (gSaveBlock.sceneId >= (s32)&SceneId_Bleakwatch && gSaveBlock.sceneId <= (s32)&SceneId_FoundryHeart) return 0;
  if (gSaveBlock.sceneId >= (s32)&SceneId_Cinderpost && gSaveBlock.sceneId <= (s32)&SceneId_SunSide) return 0; /* nor the Obsidian Expanse's */
  if (gSaveBlock.sceneId >= (s32)&SceneId_NorthroadDunrathCitadelF1 && gSaveBlock.sceneId <= (s32)&SceneId_NorthroadSepulcherF2) return 0; /* painted by their own lamps */
  if (gSaveBlock.sceneId == (s32)&SceneId_NorthroadCaerVarethForge) return 0; /* painted by its own fire */
  if (AshfallWorlds_IsBelow() && !ASHFALL_IN_LOWER_WORLD) {
    if (ASHFALL_OUTDOOR_TOWN(gSaveBlock.sceneId)) return BELOW_OPEN;
    return gSaveBlock.sceneId >= (s32)&SceneId_NorthroadDunrathCitadelF1 &&
                   gSaveBlock.sceneId != (s32)&SceneId_NorthroadCaerVarethIn10 ? BELOW_STONE : BELOW_ROOM;
  }
  /* SceneId symbols are linker absolute values, not C case constants. */
  if ((s16)gSaveBlock.sceneId == (s32)&SceneId_Blackmere) return 2;
  if ((s16)gSaveBlock.sceneId == (s32)&SceneId_NorthroadCaerVareth) return 4;
  if (ASHFALL_OUTDOOR_TOWN(gSaveBlock.sceneId)) return 1;
  if (ASHFALL_OUTDOOR_DUNGEON(gSaveBlock.sceneId)) return 3;
  return 0;
}

static unsigned AshfallTown_PaletteEntry(struct PaletteFade *work,
                                         unsigned i, unsigned level,
                                         unsigned policy, unsigned weight) {
  unsigned emissive = (policy == 2 && i == 95) || (policy == 4 && i == 191);
  /* The palace stone's torches (Dunrath, Hollow Crown): row 5 holds nothing
   * else, and entries 9-14 of it are the flame. Fire keeps its own light. */
  if (policy == BELOW_STONE && i >= 89 && i <= 94 && (work->palette[i] & 31) == 31) return work->palette[i];
  if (policy >= BELOW_OPEN) return AshfallBelow_Color(work->palette[i], policy, i, emissive);
  if (policy == 4 && i >= 205 && i <= 207)
    return AfLocalLightEntry(work->palette[i], level, weight);
  return AfPaletteEntry(work->palette[i], level, weight, policy == 3, emissive);
}

static void AshfallTown_BuildAmbient(struct PaletteFade *work, u16 *dst,
                                     unsigned level, unsigned policy, unsigned count) {
  unsigned i, c, weight = AfPaletteWeight(level);
  if (!policy) return;
  for (i = 0; i < count; ++i) {
    c = AshfallTown_PaletteEntry(work, i, level, policy, weight);
    dst[3*i] = c & 0x7c00;
    dst[3*i+1] = (c & 0x3e0) << 5;
    dst[3*i+2] = (c & 31) << 10;
  }
}

/* Detached trial: 32 colours of palette preparation per field tick.
 * Separate scene-local scratch, allocated only for eligible outdoor maps.
 * Do not change any live target/current/delta until all entries validate.
 * Revalidate both source and previous target at commit so script/weather
 * changes while a batch was prepared cannot be overwritten. */
struct AshfallPalettePrep {
  unsigned grade, cursor, policy;
  u16 colors[1]; /* source, before, after, each AshfallTown_ColorCount() entries */
};
unsigned AshfallTown_PrepBytes(void) {
  return AshfallTown_Policy() ? sizeof(struct AshfallPalettePrep) +
      3 * AshfallTown_ColorCount() * sizeof(u16) : 0;
}
static void AshfallTown_RefreshPalette(unsigned *lastLevel) {
  struct PaletteFade *work = gPaletteFadeWork;
  struct AshfallPalettePrep *prep;
  unsigned policy = AshfallTown_Policy();
  unsigned level = AshfallBattle_Grade(gSaveBlock.ashfallDayClock);
  unsigned i, j, c, weight, oldWeight, end;
  u16 *target, *current, *delta, *source, *before, *after;
  unsigned count = AshfallTown_ColorCount();
  if (!policy || policy >= BELOW_OPEN || !work) return;
  prep = (struct AshfallPalettePrep *)(work+1);
  source=prep->colors; before=source+count; after=before+count;
  if (*lastLevel == level || work->duration) { prep->cursor=0; return; }
  if (prep->cursor && (prep->grade != level || prep->policy != policy)) prep->cursor=0;
  if (!prep->cursor) { prep->grade=level; prep->policy=policy; }
  i=prep->cursor;
  /* Give the final preparation batch its own tick too. The next tick
   * rechecks grade, policy, duration and ownership before atomic commit. */
  if(i<count) {
    end=i+32; if(end>count) end=count;
    weight=AfPaletteWeight(level); oldWeight=AfPaletteWeight(*lastLevel);
    for (;i<end;++i) {
      source[i]=work->palette[i];
      before[i]=AshfallTown_PaletteEntry(work,i,*lastLevel,policy,oldWeight);
      after[i]=AshfallTown_PaletteEntry(work,i,level,policy,weight);
    }
    prep->cursor=i;
    return;
  }
  prep->cursor=0;
  /* Source changes restart preparation; target changes yield to script tint
   * exactly as the previous ambient ownership test did. */
  for(i=0;i<count;++i) if(source[i]!=work->palette[i]) return;
  for(i=1;i<count;++i) {
    c=before[i]; j=i*3;
    if(work->target[j]!=(c&0x7c00) || work->target[j+1]!=((c&0x3e0)<<5) ||
       work->target[j+2]!=((c&31)<<10)) { *lastLevel=level; return; }
  }
  /* All source and target checks passed. Commit atomically within one tick,
   * preserving the original 16-frame fade and full BG + OBJ delta semantics. */
  target=work->target; current=work->current; delta=work->delta;
  for(i=0;i<count;++i) {
    c=after[i];
    /* Fuse target writes with exact channel steps. No second BG pass. */
    j=c&0x7c00; *target++=j; *delta++=AfPaletteStep16((s16)j-(s16)*current++);
    j=(c&0x3e0)<<5; *target++=j; *delta++=AfPaletteStep16((s16)j-(s16)*current++);
    j=(c&31)<<10; *target++=j; *delta++=AfPaletteStep16((s16)j-(s16)*current++);
  }
  if (count == COLOR_HALF) {
    /* OBJ is ordinarily settled. Compare all channels before taking the
     * zero-step shortcut; otherwise preserve the complete original steps. */
    for(i=0;i<COLOR_HALF*3;++i) if(target[i]!=current[i]) break;
    if(i==COLOR_HALF*3) Iwram_ClearWords(delta,COLOR_HALF*3*sizeof(u16));
    else for(i=0;i<COLOR_HALF*3;++i)
      delta[i]=AfPaletteStep16((s16)target[i]-(s16)current[i]);
  }
  work->duration=16; work->step=0;
  *lastLevel=level;
}

void AshfallTown_ApplyAmbient(struct PaletteFade *work, u16 *dst, int includeObjects) {
  AshfallTown_BuildAmbient(work, dst, AshfallBattle_Grade(gSaveBlock.ashfallDayClock),
                           AshfallTown_Policy(), includeObjects ? AshfallTown_ColorCount() : COLOR_HALF);
}

unsigned AshfallLighting_Level(void) {
  return AshfallBattle_Grade(gSaveBlock.ashfallDayClock);
}

void AshfallLighting_Tick(int world, unsigned *lastLevel) {
  gSaveBlock.ashfallDayClock = AshfallClock_Advance(gSaveBlock.ashfallDayClock);
  if (world && ASHFALL_IN_LOWER_WORLD) {
    /* No sun: the crystal sky breathes, eight steps of four seconds. The
     * overlay (scene/lower_world.c) colours it. */
    static const u8 breath[8] = {0, 0, 1, 2, 2, 2, 1, 0};
    REG_BLDCNT = BLDCNT_TGT1_BG1 | BLDCNT_TGT1_BG2 | BLDCNT_TGT1_BG3 |
                 BLDCNT_EFFECT_DARKEN | BLDCNT_TGT2_ALL;
    REG_BLDY = breath[(gFrameCount >> 8) & 7];
  } else if (world) {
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
       gSaveBlock.returnScene != (s16)(s32)&SceneId_LowerWorld &&
       !ASHFALL_OUTDOOR_DUNGEON(gSaveBlock.returnScene) &&
       !ASHFALL_OUTDOOR_TOWN(gSaveBlock.returnScene))) return;
  amount = AshfallClock_Darkness(gSaveBlock.ashfallDayClock);
  /* Below there is no day: every field is fought over in the night palette. */
  if (gSaveBlock.returnScene == (s16)(s32)&SceneId_LowerWorld)
    amount = ASHFALL_NIGHT_LEVEL;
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
  /* The grassland bitmap reserves these indices exclusively for its surface
   * moon and stars. Restore each underlying sky colour below Weyard: the
   * crystal roof is not a night sky. Keep terrain, effects and surface art. */
  if (gSaveBlock.returnScene == (s16)(s32)&SceneId_LowerWorld &&
      (u16)resourceId == (u16)(s32)&ResourceId_GrasslandBackdrop) {
    palette[60] = palette[96];
    palette[127] = palette[96];
    palette[99] = palette[95];
    palette[126] = palette[96];
    palette[91] = palette[97];
    palette[92] = palette[94];
  }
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
#define BATTLE_AMBIENT_COLORS 128u
#define BATTLE_AMBIENT_BATCH 32u

static void AshfallBattle_GrasslandBatch(const u16 *day, u16 *dest,
                                         unsigned grade, unsigned start,
                                         unsigned end) {
  unsigned i;
  unsigned phase = grade > 128u ? grade - 128u : grade;
  unsigned weight = AshfallBattle_Ease(phase);
  unsigned stars = grade > 128u ? AshfallBattle_StarEase(phase) : 0;
  for (i = start; i < end; ++i)
    dest[i] = AshfallBattle_GrasslandColor(day[i], i, grade, weight, stars);
}

void AshfallBattle_GrasslandPalette(const u16 *day, u16 *dest, unsigned grade) {
  AshfallBattle_GrasslandBatch(day, dest, grade, 0, BATTLE_AMBIENT_COLORS);
}

/* Compare against the cached applied colors, not an expensive reconstruction.
 * Return a reason before writing anything when an effect owns either palette. */
enum AshfallAmbientResult {
  AMBIENT_COMMITTED,
  AMBIENT_SOURCE_OWNED,
  AMBIENT_HARDWARE_OWNED,
  AMBIENT_NOT_READY,
  AMBIENT_BUSY,
  AMBIENT_STALE
};

static unsigned AshfallBattle_CommitPrepared(const u16 *expected,
    const u16 *pending, u16 *palette, volatile u16 *hardware) {
  unsigned i;
  for (i = 0; i < BATTLE_AMBIENT_COLORS; ++i) {
    if (palette[i] != expected[i]) return AMBIENT_SOURCE_OWNED;
    if (hardware[i] != expected[i]) return AMBIENT_HARDWARE_OWNED;
  }
  for (i = 0; i < BATTLE_AMBIENT_COLORS; ++i) {
    palette[i] = pending[i];
    hardware[i] = pending[i];
  }
  return AMBIENT_COMMITTED;
}

/* Appended to the battle-local EWRAM allocation, preserving the original
 * background work layout. The frame task publishes a completed batch through
 * cursor; VBlank owns the applied slot and only consumes a complete palette. */
struct AshfallBattlePalettePrep {
  u16 colors[2][BATTLE_AMBIENT_COLORS];
  unsigned appliedSlot;
  volatile unsigned cursor;
  unsigned pendingGrade;
  unsigned lastResult;
};

unsigned AshfallBattle_AmbientBytes(void) {
  return sizeof(struct BattleBackgroundWork) + sizeof(struct AshfallBattlePalettePrep);
}

void AshfallBattle_LoadAmbient(s32 resourceId, const u16 *day, u16 *palette,
                               struct BattleBackgroundWork *view) {
  struct AshfallBattlePalettePrep *prep = (struct AshfallBattlePalettePrep *)(view + 1);
  unsigned i;
  view->ambientResource = 0;
  if (AshfallBattle_GrasslandEligible(resourceId)) {
    view->ambientGrade = AshfallBattle_Grade(gSaveBlock.ashfallDayClock);
    AshfallBattle_GrasslandPalette(day, palette, view->ambientGrade);
    for (i = 0; i < BATTLE_AMBIENT_COLORS; ++i)
      prep->colors[0][i] = palette[i];
    prep->appliedSlot = 0;
    prep->cursor = 0;
    prep->pendingGrade = view->ambientGrade;
    prep->lastResult = AMBIENT_NOT_READY;
    view->ambientResource = resourceId;
  } else {
    AshfallBattle_ApplyNightPalette(resourceId, palette);
  }
}

/* The main-loop camera task prepares at most 32 colors per engine frame.
 * A ready palette remains untouched until VBlank consumes or discards it.
 * This also lets preparation finish while a spell temporarily owns hardware. */
void AshfallBattle_PrepareAmbient(struct BattleWork *battle,
                                  struct BattleBackgroundWork *view) {
  struct AshfallBattlePalettePrep *prep = (struct AshfallBattlePalettePrep *)(view + 1);
  unsigned target, next, start, end;
  if (!view->ambientResource || !AshfallBattle_GrasslandEligible(battle->background)) return;
  start = prep->cursor;
  if (start == BATTLE_AMBIENT_COLORS) return;
  target = AshfallBattle_Grade(gSaveBlock.ashfallDayClock);
  if (target == (unsigned)view->ambientGrade) return;
  next = target > (unsigned)view->ambientGrade ? view->ambientGrade + 1 : view->ambientGrade - 1;
  if (start && prep->pendingGrade != next) start = 0;
  prep->pendingGrade = next;
  end = start + BATTLE_AMBIENT_BATCH;
  AshfallBattle_GrasslandBatch(Resource_GetTableEntryFar(view->ambientResource),
      prep->colors[prep->appliedSlot ^ 1u], next, start, end);
  prep->cursor = end;
}

/* The saved clock is independent of palette ownership. VBlank only compares
 * and copies cached colors; it never blends colors or seizes an effect palette. */
void AshfallBattle_StepAmbient(struct BattleWork *battle, struct BattleBackgroundWork *view,
                               volatile u16 *hardware) {
  struct AshfallBattlePalettePrep *prep = (struct AshfallBattlePalettePrep *)(view + 1);
  unsigned target, next, result;
  if (gSaveBlock.battleType != BATTLE_TYPE_NORMAL) return;
  gSaveBlock.ashfallDayClock = AshfallClock_Advance(gSaveBlock.ashfallDayClock);
  if (!AshfallBattle_GrasslandEligible(battle->background) || !view->ambientResource) return;
  if (view->busy || battle->brightness != (1 << 16)) {
    prep->lastResult = AMBIENT_BUSY;
    return;
  }
  if (prep->cursor != BATTLE_AMBIENT_COLORS) {
    prep->lastResult = AMBIENT_NOT_READY;
    return;
  }
  target = AshfallBattle_Grade(gSaveBlock.ashfallDayClock);
  next = target > (unsigned)view->ambientGrade ? view->ambientGrade + 1 : view->ambientGrade - 1;
  if (target == (unsigned)view->ambientGrade || prep->pendingGrade != next) {
    prep->lastResult = AMBIENT_STALE;
    prep->cursor = 0;
    return;
  }
  /* Keep the ordinary eight-tick cadence, but repay effect-induced debt
   * one prepared grade at a time as soon as the effect releases ownership. */
  if (target == next && (gSaveBlock.ashfallDayClock & 7u)) return;
  result = AshfallBattle_CommitPrepared(prep->colors[prep->appliedSlot],
      prep->colors[prep->appliedSlot ^ 1u], battle->palette, hardware);
  prep->lastResult = result;
  if (result == AMBIENT_COMMITTED) {
    view->ambientGrade = next;
    prep->appliedSlot ^= 1u;
    prep->cursor = 0;
  }
}
#endif
