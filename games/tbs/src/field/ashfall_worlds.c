/* Which world a World Map question is about. A separate ROM object: the field
 * and menu banks have no room to spare. See include/ashfall_lower_world.h. */
#include "types.h"
#include "ashfall_lower_world.h"
#include "ashfall_naval_pilot.h"
#include "actor.h"
#include "fixed_math.h"
#include "scene_tables.h"
#include "flags.h"
#include "scene_ids.h"
#include "songs.h"
#include "heart_campaign.h"
#include "unit/overworld/overworld.h"
#include "save_block.h"
#include "farcall/game.h"
#include "lower_world_abyss.inc"

int AshfallWorlds_InBounds(int x, int z) {
  if (ASHFALL_IN_LOWER_WORLD)
    return x >= (LOWER_MIN_X << 16) && x < (LOWER_MAX_X << 16) && z >= 0 &&
           (z >> 16) < sAbyss[((x >> 16) - LOWER_MIN_X) >> 5] * 32 - 24;
  return Ashfall_ExtendedPositionInBounds(x, z);
}

/* The quarter at (x, z). The story's swaps (tileIds) are the surface's alone. */
int AshfallWorlds_BlockId(int x, int z, int layer, const unsigned short *original) {
  if (!ASHFALL_IN_LOWER_WORLD)
    return Ashfall_ExtendedBlockId(x, z, layer, original);
  x -= LOWER_QUARTER_X;
  if (x < 0 || z < 0 || x >= LOWER_QUARTERS_X || z >= LOWER_QUARTERS_Z)
    return LOWER_SENTINEL + layer;
  return z * LOWER_QUARTERS_X + x + layer * LOWER_LAYER_BLOCKS;
}

/* The R map's picture: one transform for the picture, the markers and the hand. */
static int Axis(int q16, int first, int size, int start, int span) {
  int pixel = (q16 >> 16) - first;
  if (pixel <= 0) return start;
  if (pixel >= size) return start + span - 1;
  return start + pixel * span / size;
}
int AshfallWorlds_ChartX(int x) {
  if (ASHFALL_IN_LOWER_WORLD)
    return Axis(x, LOWER_MIN_X, LOWER_MAX_X - LOWER_MIN_X, 20, 200);
  return Axis(x, 0, ASHFALL_WORLD_PIXELS, 18, 216);
}
int AshfallWorlds_ChartY(int z) {
  if (ASHFALL_IN_LOWER_WORLD)
    return Axis(z, 0, LOWER_MAX_Z, 2, 156);
  return Axis(z, 0, 8704, 3, 153);
}

/* The ship belongs to the world below alone. An older save may still hold the
 * coastal boat that once sailed the surface: whoever is at sea, or across it,
 * is set down at Lalivero's east road, and the boat is gone. */
static void RetireSurfaceShip(void) {
  if (NAVAL_PILOT_ACTIVE(gSaveBlock.movementMode) ||
      GameFlag_GetFar(FLAG_ASHFALL_NAVAL_EAST_DOCK) ||
      GameFlag_GetFar(FLAG_ASHFALL_NAVAL_BEACH)) {
    gSaveBlock.movementMode = 0; /* walking */
    gSaveBlock.leaderActorId = 0;
    gSaveBlock.entrance = WORLD_MAP_FROM_LALIVERO_EAST;
    GameFlag_ClearFar(FLAG_KEEP_PARTY_POSITION);
  }
  GameFlag_ClearFar(FLAG_ASHFALL_NAVAL_TRIAL);
  GameFlag_ClearFar(FLAG_ASHFALL_NAVAL_OWNED);
  GameFlag_ClearFar(FLAG_ASHFALL_NAVAL_EAST_DOCK);
  GameFlag_ClearFar(FLAG_ASHFALL_NAVAL_BEACH);
}

void AshfallWorlds_Enter(void) {
  if (ASHFALL_IN_LOWER_WORLD) {
    GameFlag_SetFar(FLAG_LOWER_WORLD_PARTY_BELOW);
    /* A ship lies waiting at the shore beneath Lalivero. */
    GameFlag_SetFar(FLAG_LOWER_WORLD_SHIP_OWNED);
  } else {
    GameFlag_ClearFar(FLAG_LOWER_WORLD_PARTY_BELOW);
    if (GameFlag_GetFar(FLAG_ASHFALL_NAVAL_TRIAL))
      RetireSurfaceShip();
  }
}

#define SCENES(first, last) \
  (scene >= (s32)&SceneId_##first && scene <= (s32)&SceneId_##last)
static int IsBelowScene(s32 scene) {
  if (scene == (s32)&SceneId_MournhollowEastHome) return 0; /* it stands in Weyard, though its number lies among Port Veylan's houses */
  if (scene == (s32)&SceneId_LowerWorld || scene == (s32)&SceneId_HarbourMercy || SCENES(Bleakwatch, FoundryHeart) || SCENES(Cinderpost, CourtDay)) return 1;
  /* Older saves may stand in these towns by way of the surface, from before
   * the ship was kept below: the flag says so, and they leave to Lalivero. */
  return (SCENES(NorthroadPortVeylan, NorthroadVeylanPilotHome) ||
          SCENES(NorthroadEldermere, NorthroadSepulcherF2) ||
          scene == (s32)&SceneId_NorthroadCaerVarethIn10 || scene == (s32)&SceneId_NorthroadCaerVarethForge) &&
         GameFlag_GetFar(FLAG_LOWER_WORLD_PARTY_BELOW);
}
enum { FORMATION_MYSTERY_RIFT = 362, FORMATION_MYSTERY_ROAD = 388, FORMATION_KEGARE_TOLBI = 384, FORMATION_ASH_JENNA_VALE = 386, FORMATION_ASH_JENNA_SUHALLA = 387, FORMATION_VENGEFUL_WRAITH = 390 };
int AshfallWorlds_VillainMusic(int formation, int music) {
  switch (formation) {
  case FORMATION_ASH_JENNA_VALE: case FORMATION_ASH_JENNA_SUHALLA: case FORMATION_ASH_JENNA_BILIBIN: return MUS_ASH_JENNA_BATTLE;
  case FORMATION_KEGARE_TOLBI: case FORMATION_KEGARE_CAMPAIGN: case FORMATION_KEGARE_MOGALL: case FORMATION_KEGARE_ALTIN: return MUS_KEGARE_BATTLE;
  case FORMATION_JEZERA: return MUS_JEZERA_BATTLE;
  case FORMATION_VENGEFUL_WRAITH: return MUS_WRAITH_BATTLE;
  case 391: case FORMATION_ATROPOS_ALTAR: return MUS_ATROPOS_BATTLE; /* Menardi Atropos (approved by the author, 29 December 2026, with the next three) */
  case FORMATION_LETHE: case FORMATION_LETHE_NEMESIS: return MUS_LETHE_BATTLE;
  case FORMATION_NEMESIS_ACHLYS: return MUS_ACHLYS_BATTLE;
  case FORMATION_VAELEN_ACHLYS: return MUS_NERETH_VAELEN_BATTLE;
  case FORMATION_MAELIS_SOLDIERS: return MUS_NERETH_MAELIS_BATTLE;
  case 465: case 466: case 467: case 468: case 469: case 470: return MUS_NAMARIS_FOUR_BATTLE; /* Makaria, Keres, Melinoe, Alecto */
  /* Alone. With Heart beside her (389) the fight keeps its own music. */
  case FORMATION_MYSTERY_RIFT: case FORMATION_MYSTERY_ROAD: case FORMATION_MYSTERY_CAMPAIGN: return MUS_ASHFALL_MYSTERY;
  }
  return music;
}

/* The music of Nereth's places, by what is happening in them; 0 for every other scene. */
int AshfallWorlds_Music(int scene) {
  if (scene == (s32)&SceneId_LowerWorld) return MUS_NERETH_LAMP; /* the author, 24 December 2026 */
  if (scene == (s32)&SceneId_MournhollowEastHome) return 0; /* its number lies among Port Veylan's houses */
  if (SCENES(NorthroadNytheraAccess, NorthroadNytheraReceiver)) return MUS_DUNGEON; /* the author, 25 December 2026: what Babi Lighthouse has */
  if (SCENES(NorthroadPortVeylan, NorthroadVeylanPilotHome) || scene == (s32)&SceneId_HarbourMercy ||
      SCENES(Mirehaven, MirehavenRooms) || SCENES(DeepBerth, ShoalMarketRooms) || SCENES(LastQuays, LowerRooms) || SCENES(SealedInfirmary, ReedhavenHut) || SCENES(Duskwatch, DuskwatchRooms)) return MUS_NERETH_LAMP;
  if (SCENES(NorthroadEldermere, NorthroadEldermereIn06)) return GameFlag_GetFar(FLAG_ELDERMERE_LEVY_RESOLVED) ? MUS_NERETH_BREAD : MUS_NERETH_LEVY;
  if (SCENES(Bleakwatch, BleakwatchRooms) && GameFlag_GetFar(FLAG_BLEAK_TOLD)) return MUS_NERETH_BREAD;
  if (SCENES(SilentThreshold, ThresholdStones)) return MUS_NERETH_SEALS;
  if (scene == (s32)&SceneId_SaltVein || scene == (s32)&SceneId_UndertowCisterns || SCENES(NorthroadDunrathCitadelF1, NorthroadSepulcherF2) || SCENES(Lockworks, RiftScarTrench) || SCENES(CascadeGrotto, RopeBridge) || SCENES(VioletForest, FoundryHeart)) return MUS_NERETH_SEALS; /* its dungeons */
  if (scene == (s32)&SceneId_Cinderpost) return MUS_NERETH_LEVY;
  if (SCENES(BrokenPillar, WarningGalleries)) return MUS_NERETH_SEALS;
  if (scene == (s32)&SceneId_SunSide || scene == (s32)&SceneId_CourtDay) return MUS_NERETH_BREAD;
  if (scene == (s32)&SceneId_TheSeal) return MUS_NERETH_VAELEN;
  if (scene == (s32)&SceneId_LaidTable || scene == (s32)&SceneId_CliffDawn) return MUS_NERETH_VAELEN;
  if (SCENES(Bleakwatch, Weighhouse)) return GameFlag_GetFar(FLAG_BLEAK_SAME_HAND) ? MUS_NERETH_LEVY : MUS_NERETH_LAMP;
  if (SCENES(NorthroadCaerVareth, NorthroadCaerVarethIn09) || scene == (s32)&SceneId_NorthroadCaerVarethIn10 || scene == (s32)&SceneId_NorthroadCaerVarethForge) return MUS_NERETH_SEALS;
  return 0;
}
#undef SCENES

int AshfallWorlds_IsBelow(void) {
  return IsBelowScene(gSaveBlock.sceneId);
}

/* Nereth's battles have their own music too: the guardian of the kings and whatever asks for boss music get the boss's. */
int AshfallWorlds_BattleMusic(int music, int zone) {
  if (!AshfallWorlds_IsBelow()) return music;
  if (music == MUS_BOSS_BATTLE || zone == ENCOUNTER_ZONE_SEPULCHER_GUARDIAN) return MUS_NERETH_BOSS;
  return music == MUS_BATTLE ? MUS_NERETH_BATTLE : music;
}

/* Choose a recovery entrance using the origin, not the current battle or
 * file-screen sequence. Do not overwrite the saved surface restart point. */
void AshfallWorlds_Recover(s32 origin) {
  if (IsBelowScene(origin)) {
    gSaveBlock.sceneId = (s32)&SceneId_LowerWorld;
    gSaveBlock.entrance = LOWER_WORLD_RECOVERY_ENTRANCE;
    GameFlag_ClearFar(FLAG_KEEP_PARTY_POSITION);
  } else {
    gSaveBlock.sceneId = gSaveBlock.restartScene;
    gSaveBlock.entrance = gSaveBlock.restartEntrance;
  }
}

/* The initial shore and each successfully recorded berth already have a
 * walkable endpoint. Reuse it instead of teleporting the ship, or restoring
 * a snapshot of a dead party at the loss location. No new discovery flags. */
void AshfallWorlds_ApplyRecoveryEntrance(void) {
  if (ASHFALL_IN_LOWER_WORLD &&
      gSaveBlock.entrance == LOWER_WORLD_RECOVERY_ENTRANCE) {
    gSaveBlock.x = NAVAL_PILOT_LAND_X * Q16_ONE;
    gSaveBlock.z = NAVAL_PILOT_LAND_Z * Q16_ONE;
    gSaveBlock.y = 0;
    gSaveBlock.heading = NAVAL_PILOT_DOCK_HEADING;
    gSaveBlock.layer = 0;
  }
}

int AshfallWorlds_NavalFlag(int flag) {
  if (!AshfallWorlds_IsBelow())
    return flag;
  switch (flag) {
  case FLAG_ASHFALL_NAVAL_TRIAL: return FLAG_LOWER_WORLD_PARTY_BELOW;
  case FLAG_ASHFALL_NAVAL_OWNED: return FLAG_LOWER_WORLD_SHIP_OWNED;
  case FLAG_ASHFALL_NAVAL_EAST_DOCK: return FLAG_LOWER_WORLD_SHIP_EAST_DOCK;
  case FLAG_ASHFALL_NAVAL_BEACH: return FLAG_LOWER_WORLD_SHIP_BEACH;
  case FLAG_ASHFALL_NAVAL_BEACH_DATA0: return FLAG_LOWER_WORLD_SHIP_BEACH_DATA0;
  case FLAG_ASHFALL_NAVAL_BEACH_DATA1: return FLAG_LOWER_WORLD_SHIP_BEACH_DATA1;
  case FLAG_ASHFALL_NAVAL_BEACH_DATA2: return FLAG_LOWER_WORLD_SHIP_BEACH_DATA2;
  }
  return flag;
}

#if ASHFALL_NAVAL_EASTERN
int NavalBeach_Component(int data, int component) {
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
#endif
