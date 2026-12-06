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
#define NAVAL_PILOT_LAND_X 5352
#define NAVAL_PILOT_LAND_Z 2222
#define NAVAL_PILOT_WATER_X 5376
#define NAVAL_PILOT_WATER_Z 2222
#define NAVAL_PILOT_MIN_X 5300
#define NAVAL_PILOT_MAX_X 5416
#define NAVAL_PILOT_MIN_Z 2212
#define NAVAL_PILOT_MAX_Z 2304

#endif
