#ifndef ASHFALL_DAY_NIGHT_H
#define ASHFALL_DAY_NIGHT_H

/* Experimental opt-in until native transitions, save/load and battles pass. */
#ifndef ASHFALL_DAY_NIGHT
#define ASHFALL_DAY_NIGHT 0
#endif

/* Exposed dungeon pilot, shared by field and normal battle lighting.
 * SceneId_* are linker symbols; expand only after their declarations.
 * Enclosed caves, lighthouse story arenas and the Observatory hall are excluded.
 * Weather/Reveal/scripted palette targets retain ownership in the field. */
#define ASHFALL_OUTDOOR_DUNGEON(scene) (\
    (scene) == (s16)(s32)&SceneId_KolimaForestEntrance || \
    (scene) == (s16)(s32)&SceneId_KolimaForestGlade || \
    (scene) == (s16)(s32)&SceneId_KolimaForestCliff || \
    (scene) == (s16)(s32)&SceneId_KolimaForestFloodgate || \
    (scene) == (s16)(s32)&SceneId_KolimaForestTree || \
    (scene) == (s16)(s32)&SceneId_MogallForestSign || \
    (scene) == (s16)(s32)&SceneId_MogallForestQuartz || \
    (scene) == (s16)(s32)&SceneId_MogallForestKillerApe || \
    (scene) == (s16)(s32)&SceneId_MogallForestSidePaths || \
    (scene) == (s16)(s32)&SceneId_LamakanDesertEast || \
    (scene) == (s16)(s32)&SceneId_LamakanDesertSmog || \
    (scene) == (s16)(s32)&SceneId_LamakanDesertManticore || \
    (scene) == (s16)(s32)&SceneId_SuhallaDesertNorth || \
    (scene) == (s16)(s32)&SceneId_SuhallaDesertSouth || \
    (scene) == (s16)(s32)&SceneId_SuhallaGateCheckpoint || \
    (scene) == (s16)(s32)&SceneId_SuhallaGateDew || \
    (scene) == (s16)(s32)&SceneId_AlpineCrossing || \
    (scene) == (s16)(s32)&SceneId_ObservatorySummit)

/* 30 minutes at the engine's nominal 60 ticks/second. No wall clock. The
 * original unused save word at 0x08 holds a tagged counter, not a new field.
 * Unknown/old saves start in daylight rather than interpreting garbage. */
#define ASHFALL_DAY_CYCLE 108000u
#define ASHFALL_DAWN_END 9000u
#define ASHFALL_DUSK_START 54000u
#define ASHFALL_NIGHT_START 63000u
#define ASHFALL_NIGHT_LEVEL 6u
#define ASHFALL_CLOCK_TAG 0xad4c0000u
#define ASHFALL_CLOCK_MASK 0x1ffffu
#define ASHFALL_CLOCK_INITIAL (ASHFALL_CLOCK_TAG | ASHFALL_DAWN_END)

static __inline__ unsigned AshfallClock_Phase(unsigned clock) {
  unsigned phase = clock & ASHFALL_CLOCK_MASK;
  if ((clock & ~ASHFALL_CLOCK_MASK) != ASHFALL_CLOCK_TAG ||
      phase >= ASHFALL_DAY_CYCLE)
    return ASHFALL_DAWN_END;
  return phase;
}
static __inline__ unsigned AshfallClock_Advance(unsigned clock) {
  unsigned phase = AshfallClock_Phase(clock) + 1;
  return ASHFALL_CLOCK_TAG | (phase == ASHFALL_DAY_CYCLE ? 0u : phase);
}
static __inline__ unsigned AshfallClock_Darkness(unsigned clock) {
  unsigned p = AshfallClock_Phase(clock);
  if (p < ASHFALL_DAWN_END)
    return ASHFALL_NIGHT_LEVEL - (p * ASHFALL_NIGHT_LEVEL / ASHFALL_DAWN_END);
  if (p < ASHFALL_DUSK_START) return 0;
  if (p < ASHFALL_NIGHT_START)
    return (p - ASHFALL_DUSK_START) * ASHFALL_NIGHT_LEVEL /
           (ASHFALL_NIGHT_START - ASHFALL_DUSK_START);
  return ASHFALL_NIGHT_LEVEL;
}

/* Interpolate two authored RGB555 palettes without crossing channel bits. */
static __inline__ unsigned AshfallClock_PaletteColor(unsigned day,
                                                      unsigned night,
                                                      unsigned amount) {
  unsigned r, g, b, d;
  if (amount > ASHFALL_NIGHT_LEVEL) amount = ASHFALL_NIGHT_LEVEL;
  d = ASHFALL_NIGHT_LEVEL - amount;
  r = ((day & 31)*d + (night & 31)*amount + 3) / ASHFALL_NIGHT_LEVEL;
  g = (((day >> 5)&31)*d + ((night >> 5)&31)*amount + 3) / ASHFALL_NIGHT_LEVEL;
  b = (((day >> 10)&31)*d + ((night >> 10)&31)*amount + 3) / ASHFALL_NIGHT_LEVEL;
  return r | (g << 5) | (b << 10);
}
/* Garoh-inspired local lighting: cool authored RGB555 endpoint, with
 * emissive slots opted in by the map author (never guessed from brightness).
 * Unlike the world-map BLDY this leaves local layer blending available. */
static __inline__ unsigned AshfallTown_Color(unsigned day, unsigned amount,
                                              unsigned emissive) {
  unsigned r = day & 31, g = (day >> 5) & 31, b = (day >> 10) & 31;
  unsigned night;
  if (emissive)
    night = 31u | (25u << 5) | (11u << 10);
  else {
    r = (r * 9 + 8) >> 4;
    g = (g * 11 + 8) >> 4;
    b = (b * 12 + 8) >> 4;
    night = r | (g << 5) | (b << 10);
  }
  return AshfallClock_PaletteColor(day, night, amount);
}
/* Moonlit outdoor ruins and terrain: desaturate the daylight hue instead of
 * simply reducing its brightness. Luminance contributes a blue component
 * even to sand and yellow rock. Keep the brightest paths readable. */
static __inline__ unsigned AshfallOutdoor_Color(unsigned day, unsigned amount) {
  unsigned r = day & 31, g = (day >> 5) & 31, b = (day >> 10) & 31;
  unsigned lum = (2*r + 4*g + b + 3) / 7;
  unsigned nr = (3*r + 3*lum + 8) >> 4;
  unsigned ng = (4*g + 4*lum + 8) >> 4;
  unsigned nb = (6*b + 8*lum + 8) >> 4;
  return AshfallClock_PaletteColor(day, nr | (ng << 5) | (nb << 10), amount);
}

#endif
