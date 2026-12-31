#ifndef ASHFALL_LOWER_WORLD_H
#define ASHFALL_LOWER_WORLD_H
/* PROTOTYPE: the world beneath Weyard, a second World Map.
 *
 * It is its own scene (SceneId_LowerWorld) with its own quarter table
 * (ResourceId_PerspectiveDataLower) and shares everything else the World Map
 * has: tiles, metatiles, collision, walking, camera and the ship. Field
 * coordinates run on from the surface's, so a place keeps its numbers when it
 * moves down: 18 by 14 quarters of 512 pixels from (5120, 0). */
#include "ashfall_extended_world.h"
#include "save_block.h"
#include "scene_ids.h"

#define LOWER_QUARTER_X 10
#define LOWER_QUARTERS_X 18
#define LOWER_QUARTERS_Z 14
#define LOWER_LAYER_BLOCKS (LOWER_QUARTERS_X * LOWER_QUARTERS_Z)
#define LOWER_SENTINEL (2 * LOWER_LAYER_BLOCKS)
#define LOWER_MIN_X (LOWER_QUARTER_X * 512)
#define LOWER_MAX_X ((LOWER_QUARTER_X + LOWER_QUARTERS_X) * 512)
#define LOWER_MAX_Z (LOWER_QUARTERS_Z * 512)

#define ASHFALL_IN_LOWER_WORLD ((s16)gSaveBlock.sceneId == (s32)&SceneId_LowerWorld)

int AshfallWorlds_InBounds(int x, int z);
int AshfallWorlds_BlockId(int x, int z, int layer, const unsigned short *original);
int AshfallWorlds_ChartX(int x);
int AshfallWorlds_ChartY(int z);
/* A World Map is loading: records which world the party is in. */
void AshfallWorlds_Enter(void);
/* Is the party below: on its World Map or in one of its towns? A scene that
 * joins the lower world is added to the list in field/ashfall_worlds.c. */
int AshfallWorlds_IsBelow(void);
/* Generic defeat/save recovery: preserve the surface sanctum and both ships. */
void AshfallWorlds_Recover(s32 origin);
void AshfallWorlds_ApplyRecoveryEntrance(void);
/* The flag that holds the surface flag `flag`'s meaning where the party is. */
int AshfallWorlds_NavalFlag(int flag);

/* The places of the lower world, in the order of their doors, their map rows
 * and their FLAG_LOWER_WORLD_FOUND_FIRST flags. Each is also the exit kind to
 * it (+1) and, from LOWER_WORLD_FROM_FIRST, the entrance back from it. */
enum LowerWorldPlace {
  LOWER_PASSAGE, LOWER_PORT_VEYLAN, LOWER_ELDERMERE, LOWER_CAER_VARETH,
  LOWER_DUNRATH, LOWER_HOLLOW_CROWN, LOWER_SEPULCHER, LOWER_HARBOUR_MERCY,
  LOWER_BLEAKWATCH, LOWER_MIREHAVEN, LOWER_THRESHOLD,
  LOWER_DEEP_BERTH, LOWER_SHOAL_MARKET, LOWER_LOCKWORKS,
  LOWER_LAST_QUAYS, LOWER_UNDERTOW, LOWER_INFIRMARY, LOWER_HIGH_ROOST, LOWER_REEDHAVEN, LOWER_GROTTO,
  LOWER_DUSKWATCH, LOWER_SOLACE, LOWER_CANYON, LOWER_CATHEDRAL, LOWER_FOUNDRY, LOWER_CINDERPOST, LOWER_PLACE_COUNT
};
/* Eight flags stand together; the four places after them have a second row, eight a third, the rest a fourth. */
#define LOWER_WORLD_FOUND_FLAG(place) ((place) < 8 ? FLAG_LOWER_WORLD_FOUND_FIRST + (place) : \
  (place) < 12 ? FLAG_LOWER_WORLD_FOUND_NINTH + (place) - 8 : (place) < 20 ? FLAG_LOWER_WORLD_FOUND_THIRTEENTH + (place) - 12 : \
  FLAG_LOWER_WORLD_FOUND_TWENTY_FIRST + (place) - 20)
#define LOWER_WORLD_FROM_FIRST 200
/* Deep Berth stands on Zealandia's southern beach, on an overlay of its own. */
#define DEEP_BERTH_X 11072
#define DEEP_BERTH_Z 4688
/* The Shoal-Market stands on the beach at the other end of the same island. */
#define SHOAL_MARKET_X 10984
#define SHOAL_MARKET_Z 3816
/* The Sunken Lockworks, where the river bends between the two. */
#define LOCKWORKS_X 10940
#define LOCKWORKS_Z 4236
/* The Drowned Reach: the Last Quays above the southern beach, where the ship lands, and the drain at the foot of the mountain behind them. */
#define LAST_QUAYS_X 10378
#define LAST_QUAYS_Z 1526
#define UNDERTOW_X 10096
#define UNDERTOW_Z 1332
/* The Sealed Infirmary, on the shore where nobody has to pass it. */
#define INFIRMARY_X 10560
#define INFIRMARY_Z 1268
/* High-Roost, under the mountains east of the bridges. */
#define HIGH_ROOST_X 10716
#define HIGH_ROOST_Z 1352
/* Reedhaven, on the long western beach. */
#define REEDHAVEN_X 9312
#define REEDHAVEN_Z 1248
/* The Cascade Grotto, under the eastern mountains. */
#define GROTTO_X 11660
#define GROTTO_Z 1204
/* Duskwatch, above the north-eastern beach of Namaris. */
#define DUSKWATCH_X 12900
#define DUSKWATCH_Z 1868
/* Solace-Terrace, on the open ground past the forest. */
#define SOLACE_X 12740
#define SOLACE_Z 1616
/* Ropewalk Canyon, east along the same shore. */
#define CANYON_X 12880
#define CANYON_Z 1628
/* The cathedral, at the head of the inlet. */
#define CATHEDRAL_X 12620
#define CATHEDRAL_Z 1712
/* The Mirror-Foundry, on the neck of land above Duskwatch. */
#define FOUNDRY_X 12935
#define FOUNDRY_Z 1786
/* Cinderpost, in the Obsidian Expanse, at the foot of its northern mountains. */
#define CINDERPOST_X 9680
#define CINDERPOST_Z 5944
/* Where Bram puts the party ashore, and their ship beside them (worldforge/nereth_landings.py: ashore is six cells north of the water). */
#define NAMARIS_BERTH_X 13016
#define NAMARIS_BERTH_Z 2028
#define LOWER_WORLD_NAMARIS_BEACH 240
/* Saves already hold 207 for the recovery entrance, so it stays there and the
 * places after the first seven come back one number later. */
#define LOWER_WORLD_RECOVERY_ENTRANCE (LOWER_WORLD_FROM_FIRST + 7)
#define LOWER_WORLD_FROM(place) (LOWER_WORLD_FROM_FIRST + (place) + ((place) >= 7))
#endif
