#ifndef ASHFALL_NAVAL_PILOT_H
#define ASHFALL_NAVAL_PILOT_H

/* Experimental fixture only. Never enable in a public/campaign build.
 * Stable sailing permits experimental pause/save; one fixed dock, no acquisition flag. */
#ifndef ASHFALL_NAVAL_PILOT
#define ASHFALL_NAVAL_PILOT 1
#endif

#define NAVAL_PILOT_MODE 3
#define NAVAL_PILOT_BOARDING 4
#define NAVAL_PILOT_LANDING 5
#define NAVAL_PILOT_ACTIVE(mode) ((mode) >= NAVAL_PILOT_MODE && (mode) <= NAVAL_PILOT_LANDING)
/* Select only one fixture per diagnostic build. Never migrate pilot saves
 * between fixture builds; the default production build excludes both. */
#ifndef ASHFALL_NAVAL_OPEN_OCEAN
#define ASHFALL_NAVAL_OPEN_OCEAN 0
#endif
#ifndef ASHFALL_NAVAL_TOLBI
#define ASHFALL_NAVAL_TOLBI 0
#endif
#ifndef ASHFALL_NAVAL_EASTERN
#define ASHFALL_NAVAL_EASTERN 1
#endif
/* Optional campaign authorization/relocated dock prototype. Keep old
 * diagnostic fixtures intact and never enable without matching eastern terrain. */
#ifndef ASHFALL_NAVAL_CAMPAIGN_DRAFT
#define ASHFALL_NAVAL_CAMPAIGN_DRAFT 1
#endif
#if ASHFALL_NAVAL_CAMPAIGN_DRAFT && !ASHFALL_NAVAL_EASTERN
#error Campaign naval draft requires the eastern fixture
#endif
#if ASHFALL_NAVAL_EASTERN
#include "ashfall_extended_world.h"
#include "ashfall_lower_world.h"
#include "nereth_beach_codec.h"
#if !ASHFALL_NAVAL_PILOT || !ASHFALL_EXTENDED_WORLD || ASHFALL_NAVAL_TOLBI || ASHFALL_NAVAL_OPEN_OCEAN
#error Eastern fixture requires only pilot and matching extended terrain
#endif
#endif
#if ASHFALL_NAVAL_TOLBI && ASHFALL_NAVAL_OPEN_OCEAN
#error Select only one naval fixture
#endif
#if ASHFALL_NAVAL_EASTERN
/* Both exact dock lanes from Pass412/425. While at sea the bit denotes
 * the last safe port, not a second hull. Sailing uses the registered connected interior-ocean mask. */
#if ASHFALL_NAVAL_CAMPAIGN_DRAFT
/* From the normal Lalivero eastern exit: native walking route verified.
 * Do not change Babi Lighthouse's existing contact trigger. */
#define NAVAL_PILOT_ENTRANCE WORLD_MAP_FROM_LALIVERO_EAST
#define NAVAL_MAIN_LAND_X 6192
#define NAVAL_MAIN_LAND_Z 3000
#define NAVAL_MAIN_WATER_X 6216
#define NAVAL_MAIN_WATER_Z 3000
/* Adjacent visual pier, deliberately off the 24px boarding lane. */
#define NAVAL_MAIN_PIER_X 6216
#define NAVAL_MAIN_PIER_Z 3020
#else
#define NAVAL_PILOT_ENTRANCE WORLD_MAP_FROM_LALIVERO_WEST
#define NAVAL_MAIN_LAND_X 6008
#define NAVAL_MAIN_LAND_Z 2792
#define NAVAL_MAIN_WATER_X 6008
#define NAVAL_MAIN_WATER_Z 2768
#endif
#define NAVAL_EAST_DOCK GameFlag_GetFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_EAST_DOCK))
/* First production-shaped beach candidate is restricted to the registered
 * Varethia envelope; do not unlock mainland story shortcuts. Three flag
 * bytes are reserved, so the existing SaveBlock format is unchanged.
 * Direction is water -> land: east, south, west, north. */
#define NAVAL_BEACH_X0 7648
#define NAVAL_BEACH_Z0 3296
#define NAVAL_BEACH_SIZE 2048
#define NAVAL_BEACH_ACTIVE GameFlag_GetFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_BEACH))
#define NAVAL_BEACH_DATA (GameFlag_GetByteFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_BEACH_DATA0)) | (GameFlag_GetByteFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_BEACH_DATA1)) << 8) | (GameFlag_GetByteFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_BEACH_DATA2)) << 16))
static inline int NavalBeach_Component(int data, int component) {
  int x = NAVAL_BEACH_X0, z = NAVAL_BEACH_Z0, dir = 0;
  if (AshfallWorlds_IsBelow() && data >= NB_LEGACY) {
    NerethBeach_Decode(data, &x, &z, &dir);
  } else {
    x += (data & 511) << 2;
    z += ((data >> 9) & 511) << 2;
    dir = (data >> 18) & 3;
  }
  return component == 0 ? x : component == 1 ? z : dir;
}
#define NAVAL_BEACH_WX(data) NavalBeach_Component((data), 0)
#define NAVAL_BEACH_WZ(data) NavalBeach_Component((data), 1)
#define NAVAL_BEACH_DIR(data) NavalBeach_Component((data), 2)
#define NAVAL_BEACH_DX(dir) ((dir) == 0 ? 24 : (dir) == 2 ? -24 : 0)
#define NAVAL_BEACH_DZ(dir) ((dir) == 1 ? 24 : (dir) == 3 ? -24 : 0)
#define NAVAL_PILOT_LAND_X (NAVAL_BEACH_ACTIVE ? NAVAL_BEACH_WX(NAVAL_BEACH_DATA) + NAVAL_BEACH_DX(NAVAL_BEACH_DIR(NAVAL_BEACH_DATA)) : (NAVAL_EAST_DOCK ? 7912 : NAVAL_MAIN_LAND_X))
#define NAVAL_PILOT_LAND_Z (NAVAL_BEACH_ACTIVE ? NAVAL_BEACH_WZ(NAVAL_BEACH_DATA) + NAVAL_BEACH_DZ(NAVAL_BEACH_DIR(NAVAL_BEACH_DATA)) : (NAVAL_EAST_DOCK ? 3928 : NAVAL_MAIN_LAND_Z))
#define NAVAL_PILOT_WATER_X (NAVAL_BEACH_ACTIVE ? NAVAL_BEACH_WX(NAVAL_BEACH_DATA) : (NAVAL_EAST_DOCK ? 7888 : NAVAL_MAIN_WATER_X))
#define NAVAL_PILOT_WATER_Z (NAVAL_BEACH_ACTIVE ? NAVAL_BEACH_WZ(NAVAL_BEACH_DATA) : (NAVAL_EAST_DOCK ? 3928 : NAVAL_MAIN_WATER_Z))
int NavalPilot_InsideOcean(int x, int z);
#elif ASHFALL_NAVAL_TOLBI
#define NAVAL_PILOT_ENTRANCE WORLD_MAP_FROM_TOLBI_DOCKS
#define NAVAL_PILOT_LAND_X 4632
#define NAVAL_PILOT_LAND_Z 2008
#define NAVAL_PILOT_WATER_X 4632
#define NAVAL_PILOT_WATER_Z 1984
#define NAVAL_PILOT_MIN_X 3132
#define NAVAL_PILOT_MAX_X 5240
#define NAVAL_PILOT_MIN_Z 734
#define NAVAL_PILOT_MAX_Z 3234
#elif ASHFALL_NAVAL_OPEN_OCEAN
#define NAVAL_PILOT_ENTRANCE WORLD_MAP_FROM_KALAY_DOCKS_EAST
#define NAVAL_PILOT_LAND_X 5792
#define NAVAL_PILOT_LAND_Z 2568
#define NAVAL_PILOT_WATER_X 5816
#define NAVAL_PILOT_WATER_Z 2568
#define NAVAL_PILOT_MIN_X 5792
#define NAVAL_PILOT_MAX_X 6680
#define NAVAL_PILOT_MIN_Z 2520
#define NAVAL_PILOT_MAX_Z 2700
#else
#define NAVAL_PILOT_ENTRANCE WORLD_MAP_FROM_KALAY_DOCKS_EAST
#define NAVAL_PILOT_LAND_X 5352
#define NAVAL_PILOT_LAND_Z 2222
#define NAVAL_PILOT_WATER_X 5376
#define NAVAL_PILOT_WATER_Z 2222
#define NAVAL_PILOT_MIN_X 5300
#define NAVAL_PILOT_MAX_X 5416
#define NAVAL_PILOT_MIN_Z 2212
#define NAVAL_PILOT_MAX_Z 2304
#endif

/* Only the two diagnostic entrances can activate this pilot. The Veylan
 * return entrance remains valid after sailing back to the mainland. */
#if ASHFALL_NAVAL_EASTERN
#define NAVAL_PILOT_VALID_ENTRANCE(e) ((e) == NAVAL_PILOT_ENTRANCE || (e) == WORLD_MAP_FROM_PORT_VEYLAN)
#if ASHFALL_NAVAL_CAMPAIGN_DRAFT
/* Kalay Docks convention: pier graphic at the water edge, land arrival separate. */
#define NAVAL_VEYLAN_ICON_X 7896
#define NAVAL_VEYLAN_ICON_Z 3948
#else
#define NAVAL_VEYLAN_ICON_X 7952
#define NAVAL_VEYLAN_ICON_Z 3940
#endif
#else
#define NAVAL_PILOT_VALID_ENTRANCE(e) ((e) == NAVAL_PILOT_ENTRANCE)
#endif

/* Ownership is permanent across ordinary campaign exits, not just the
 * two acquisition/port entrances. Explicitly exclude scripted arrivals
 * (including Gateway Cave, Lunpa's wagon, storm, lighthouse and ending).
 * Legacy fixtures retain their original entrance restriction. */
#if ASHFALL_NAVAL_EASTERN && ASHFALL_NAVAL_CAMPAIGN_DRAFT
#define NAVAL_PILOT_OWNED_ENTRANCE(e) (ASHFALL_IN_LOWER_WORLD || \
    NAVAL_PILOT_VALID_ENTRANCE(e) || \
    (e) == WORLD_MAP_FROM_VALE_PLAZA || \
    ((e) >= WORLD_MAP_FROM_VAULT_SOUTH && (e) <= WORLD_MAP_FROM_VENUS_LIGHTHOUSE_ENTRY_EAST) || \
    ((e) >= WORLD_MAP_FROM_LUNPA && (e) <= WORLD_MAP_FROM_BILIBIN_CAVE_ENTRANCE) || \
    ((e) >= WORLD_MAP_FROM_KOLIMA_EAST && (e) <= WORLD_MAP_FROM_VAULT_NORTH) || \
    ((e) >= WORLD_MAP_FROM_KOLIMA_BRIDGE_WEST && (e) <= WORLD_MAP_FROM_BILIBIN_CAVE_ICE) || \
    ((e) >= WORLD_MAP_FROM_ALPINE_CROSSING_NORTH && (e) <= WORLD_MAP_FROM_VENUS_LIGHTHOUSE_ENTRY_WEST) || \
    (e) == WORLD_MAP_FROM_UMBRAL_RIFT || \
    ((e) >= WORLD_MAP_FROM_ALDERWATCH && (e) <= WORLD_MAP_FROM_AQUEDUCT) || \
    (e) == WORLD_MAP_FROM_MOONLIGHT_VILLAGE || \
    (e) == WORLD_MAP_FROM_OBSERVATORY)
#else
#define NAVAL_PILOT_OWNED_ENTRANCE(e) NAVAL_PILOT_VALID_ENTRANCE(e)
#endif

/* Cardinal 24px dock lanes, validated at compile time. */
#define NAVAL_PILOT_DX (NAVAL_PILOT_WATER_X - NAVAL_PILOT_LAND_X)
#define NAVAL_PILOT_DZ (NAVAL_PILOT_WATER_Z - NAVAL_PILOT_LAND_Z)
#if !ASHFALL_NAVAL_EASTERN
#if !((NAVAL_PILOT_DX == 0 && (NAVAL_PILOT_DZ == 24 || NAVAL_PILOT_DZ == -24)) || (NAVAL_PILOT_DZ == 0 && (NAVAL_PILOT_DX == 24 || NAVAL_PILOT_DX == -24)))
#error Naval dock must have a cardinal 24px lane
#endif
#endif
#define NAVAL_PILOT_DOCK_HEADING (NAVAL_PILOT_DX > 0 ? FACING_EAST : NAVAL_PILOT_DX < 0 ? FACING_WEST : NAVAL_PILOT_DZ > 0 ? FACING_SOUTH : FACING_NORTH)
#endif
