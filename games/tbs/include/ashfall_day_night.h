#ifndef ASHFALL_DAY_NIGHT_H
#define ASHFALL_DAY_NIGHT_H

/* Ashfall standard runtime: always on in ordinary builds. The explicit
 * compile-time override is retained for isolated diagnostic controls only. */
#ifndef ASHFALL_DAY_NIGHT
#define ASHFALL_DAY_NIGHT 1
#endif

/* Exposed dungeon pilot, shared by field and normal battle lighting.
 * SceneId_* are linker symbols; expand only after their declarations.
 * Enclosed caves, lighthouse story arenas and the Observatory's rooms are excluded;
 * its summit has a night sky of its own at every hour.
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
    (scene) == (s16)(s32)&SceneId_ObservatoryExterior || \
    (scene) == (s16)(s32)&SceneId_GomaCaveBridge || \
    (scene) == (s16)(s32)&SceneId_BilibinBarricade || \
    (scene) == (s16)(s32)&SceneId_KolimaBridge || \
    (scene) == (s16)(s32)&SceneId_TretTreeBranch || \
    (scene) == (s16)(s32)&SceneId_MercuryLighthouseExterior || \
    (scene) == (s16)(s32)&SceneId_FuchinTempleGrounds || \
    (scene) == (s16)(s32)&SceneId_ValeCaveMouth || \
    (scene) == (s16)(s32)&SceneId_TolbiShipDeck || \
    (scene) == (s16)(s32)&SceneId_TolbiShipMast || \
    (scene) == (s16)(s32)&SceneId_CrossboneIsle || \
    (scene) == (s16)(s32)&SceneId_CrossboneIslePier || \
    (scene) == (s16)(s32)&SceneId_PirateShip || \
    (scene) == (s16)(s32)&SceneId_LunpaFortressGates || \
    (scene) == (s16)(s32)&SceneId_RoadToBabiLighthouse || \
    (scene) == (s16)(s32)&SceneId_VenusLighthouseEntry || \
    (scene) == (s16)(s32)&SceneId_ColosseumAzartMatch || \
    (scene) == (s16)(s32)&SceneId_ColosseumSatrageMatch || \
    (scene) == (s16)(s32)&SceneId_ColosseumNavampaMatch)

#define ASHFALL_OUTDOOR_TOWN(scene) (\
    (scene) == (s16)(s32)&SceneId_Vale || \
    (scene) == (s16)(s32)&SceneId_ValePlaza || \
    (scene) == (s16)(s32)&SceneId_ValeKradensCottage || \
    (scene) == (s16)(s32)&SceneId_Vault || \
    (scene) == (s16)(s32)&SceneId_VaultRevisit || \
    (scene) == (s16)(s32)&SceneId_Bilibin || \
    (scene) == (s16)(s32)&SceneId_McCoyPalaceGrounds || \
    (scene) == (s16)(s32)&SceneId_Kolima || \
    (scene) == (s16)(s32)&SceneId_Imil || \
    (scene) == (s16)(s32)&SceneId_Xian || \
    (scene) == (s16)(s32)&SceneId_Altin || \
    (scene) == (s16)(s32)&SceneId_LamaTemple || \
    (scene) == (s16)(s32)&SceneId_Kalay || \
    (scene) == (s16)(s32)&SceneId_HammetPalaceGrounds || \
    (scene) == (s16)(s32)&SceneId_Lunpa || \
    (scene) == (s16)(s32)&SceneId_KalayDocks || \
    (scene) == (s16)(s32)&SceneId_TolbiDocks || \
    (scene) == (s16)(s32)&SceneId_Tolbi || \
    (scene) == (s16)(s32)&SceneId_BabiPalaceEntrance || \
    (scene) == (s16)(s32)&SceneId_Suhalla || \
    (scene) == (s16)(s32)&SceneId_Lalivero || \
    (scene) == (s16)(s32)&SceneId_TolbiSpring || \
    (scene) == (s16)(s32)&SceneId_Alderwatch || \
    (scene) == (s16)(s32)&SceneId_NorthroadWaystation || \
    (scene) == (s16)(s32)&SceneId_NorthroadPortVeylan || \
    (scene) == (s16)(s32)&SceneId_NorthroadEldermere || \
    (scene) == (s16)(s32)&SceneId_NorthroadCaerVareth || \
    (scene) == (s16)(s32)&SceneId_Mournhollow || \
    (scene) == (s16)(s32)&SceneId_Veilrest || \
    (scene) == (s16)(s32)&SceneId_ForsakenParish || \
    (scene) == (s16)(s32)&SceneId_Blackmere)


/* 30 minutes at the engine's nominal 60 ticks/second. No wall clock. The
 * original unused save word at 0x08 holds a tagged counter, not a new field.
 * Dawn 3m, daylight 15m, sunset 3m, night 9m. Start at dawn end.
 * Unknown/old saves start in daylight rather than interpreting garbage. */
#define ASHFALL_DAY_CYCLE 108000u
#define ASHFALL_DAWN_END 10800u
#define ASHFALL_DUSK_START 64800u
#define ASHFALL_NIGHT_START 75600u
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

/* Local Eclipse precursor: a bounded valley, independent of global clock.
 * Distances are live world-map pixels, never local map/save entrance positions.
 * Candidate zone: 64px core, 128px transition, narrow enough to avoid nearby
 * established routes. Hardware brightness is limited to 16 discrete levels. */
static __inline__ unsigned AshfallMoonlight_Darkness(int x, int z) {
  unsigned dx = x > 6208 ? x - 6208 : 6208 - x;
  unsigned dz = z > 1392 ? z - 1392 : 1392 - z;
  unsigned d = dx > dz ? dx + dz/2u : dz + dx/2u;
  if (d <= 64u) return 9u;
  if (d >= 192u) return 0u;
  return ((192u-d)*9u + 64u)/128u;
}

unsigned AshfallMoonlight_Update(int x, int z, unsigned previous);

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
/* A real sunset is a third endpoint, not half of the blue night grade.
 * The midpoint is reached halfway through the existing 180-second dusk.
 * The dawn transition uses the same endpoints in reverse until a distinct
 * sunrise palette is authored. No change to the save or clock ABI. */
#define ASHFALL_SUNSET_LEVEL (ASHFALL_NIGHT_LEVEL / 2u)
static __inline__ unsigned AshfallClock_SunsetColor(unsigned day,
                                                     unsigned sunset,
                                                     unsigned night,
                                                     unsigned amount) {
  if (amount <= ASHFALL_SUNSET_LEVEL)
    return AshfallClock_PaletteColor(day, sunset, amount * 2u);
  return AshfallClock_PaletteColor(sunset, night,
                                 (amount - ASHFALL_SUNSET_LEVEL) * 2u);
}

/* Warm residual sunlight on land, with dark shadows remaining dark. */
static __inline__ unsigned AshfallSunset_Terrain(unsigned day) {
  unsigned r = day & 31, g = (day >> 5) & 31, b = (day >> 10) & 31;
  unsigned lum = (2*r + 4*g + b + 3) / 7;
  unsigned sr = (13*r + 4*lum + 8) >> 4;
  unsigned sg = (11*g + lum + 8) >> 4;
  unsigned sb = (9*b + 2*lum + 8) >> 4;
  if (sr > 31) sr = 31;
  return sr | (sg << 5) | (sb << 10);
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
  return AshfallClock_SunsetColor(day, emissive ? (30u | (21u << 5) | (9u << 10)) :
                                 AshfallSunset_Terrain(day), night, amount);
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
  return AshfallClock_SunsetColor(day, AshfallSunset_Terrain(day),
                                 nr | (ng << 5) | (nb << 10), amount);
}

/* Finer field and battle grade: 128 steps per authored segment. The field clock
 * duration and persistent save representation remain unchanged. */
#define ASHFALL_BATTLE_GRADE_MAX 256u
static __inline__ unsigned AshfallBattle_Grade(unsigned clock) {
  unsigned p = AshfallClock_Phase(clock);
  if (p < ASHFALL_DAWN_END)
    return ASHFALL_BATTLE_GRADE_MAX - p * ASHFALL_BATTLE_GRADE_MAX / ASHFALL_DAWN_END;
  if (p < ASHFALL_DUSK_START) return 0;
  if (p >= ASHFALL_NIGHT_START) return ASHFALL_BATTLE_GRADE_MAX;
  return (p - ASHFALL_DUSK_START) * ASHFALL_BATTLE_GRADE_MAX /
         (ASHFALL_NIGHT_START - ASHFALL_DUSK_START);
}
static __inline__ unsigned AshfallBattle_Mix(unsigned a, unsigned b, unsigned n) {
  unsigned d = 256u - n;
  unsigned r = ((a & 31u)*d + (b & 31u)*n + 128u) >> 8;
  unsigned g = (((a >> 5)&31u)*d + ((b >> 5)&31u)*n + 128u) >> 8;
  unsigned bl = (((a >> 10)&31u)*d + ((b >> 10)&31u)*n + 128u) >> 8;
  return r | (g << 5) | (bl << 10);
}
/* Smoothstep in fixed point: 0..128 phase -> 0..256 weight.
 * Separate delayed celestial contrast allows the sky to darken first. */
static __inline__ unsigned AshfallBattle_Ease(unsigned n) {
  return (n*n*(384u-2u*n)+4096u) >> 13;
}
static __inline__ unsigned AshfallBattle_StarEase(unsigned n) {
  if (n <= 32u) return 0;
  return AshfallBattle_Ease(((n-32u)*4u+1u)/3u);
}
/* Three-way mixture with positive weights. Celestial slots blend from
 * the underlying sky first, then acquire their own night contrast. */
static __inline__ unsigned AshfallBattle_SkyMix(unsigned a, unsigned b,
    unsigned c, unsigned w, unsigned v) {
  unsigned d = 256u-w, e = w-v;
  unsigned r = ((a&31u)*d+(b&31u)*e+(c&31u)*v+128u)>>8;
  unsigned g = (((a>>5)&31u)*d+((b>>5)&31u)*e+((c>>5)&31u)*v+128u)>>8;
  unsigned bl = (((a>>10)&31u)*d+((b>>10)&31u)*e+((c>>10)&31u)*v+128u)>>8;
  return r|(g<<5)|(bl<<10);
}
#if ASHFALL_DAY_NIGHT
struct PaletteFade;
unsigned AshfallLighting_Level(void);
unsigned AshfallTown_PrepBytes(void);
void AshfallLighting_Tick(int world, unsigned *lastLevel);
void AshfallTown_ApplyAmbient(struct PaletteFade *work, unsigned short *dst);
void AshfallBattle_ApplyNightPalette(int resourceId, unsigned short *palette);
struct BattleWork;
struct BattleBackgroundWork;
void AshfallBattle_LoadAmbient(int resourceId, const unsigned short *day,
                               unsigned short *palette, struct BattleBackgroundWork *view);
void AshfallBattle_StepAmbient(struct BattleWork *battle, struct BattleBackgroundWork *view,
                               volatile unsigned short *hardware);
int AshfallBattle_GrasslandEligible(int resourceId);
void AshfallBattle_GrasslandPalette(const unsigned short *day, unsigned short *dest, unsigned grade);
unsigned AshfallBattle_AmbientBytes(void);
void AshfallBattle_PrepareAmbient(struct BattleWork *battle, struct BattleBackgroundWork *view);
#endif

#endif
