#ifndef ASHFALL_NAVAL_PILOT_H
#define ASHFALL_NAVAL_PILOT_H

/* Experimental fixture only. Never enable in a public/campaign build.
 * Stable sailing permits experimental pause/save; one fixed dock, no acquisition flag. */
#ifndef ASHFALL_NAVAL_PILOT
#define ASHFALL_NAVAL_PILOT 0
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
#if ASHFALL_NAVAL_TOLBI && ASHFALL_NAVAL_OPEN_OCEAN
#error Select only one naval fixture
#endif
#if ASHFALL_NAVAL_TOLBI
#define NAVAL_PILOT_ENTRANCE WORLD_MAP_FROM_TOLBI_DOCKS
#define NAVAL_PILOT_LAND_X 4632
#define NAVAL_PILOT_LAND_Z 2008
#define NAVAL_PILOT_WATER_X 4632
#define NAVAL_PILOT_WATER_Z 1984
#define NAVAL_PILOT_MIN_X 4560
#define NAVAL_PILOT_MAX_X 4704
#define NAVAL_PILOT_MIN_Z 1824
#define NAVAL_PILOT_MAX_Z 2008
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

/* Cardinal 24px dock lanes, validated at compile time. */
#define NAVAL_PILOT_DX (NAVAL_PILOT_WATER_X - NAVAL_PILOT_LAND_X)
#define NAVAL_PILOT_DZ (NAVAL_PILOT_WATER_Z - NAVAL_PILOT_LAND_Z)
#if !((NAVAL_PILOT_DX == 0 && (NAVAL_PILOT_DZ == 24 || NAVAL_PILOT_DZ == -24)) || (NAVAL_PILOT_DZ == 0 && (NAVAL_PILOT_DX == 24 || NAVAL_PILOT_DX == -24)))
#error Naval dock must have a cardinal 24px lane
#endif
#define NAVAL_PILOT_DOCK_HEADING (NAVAL_PILOT_DX > 0 ? FACING_EAST : NAVAL_PILOT_DX < 0 ? FACING_WEST : NAVAL_PILOT_DZ > 0 ? FACING_SOUTH : FACING_NORTH)
#endif
