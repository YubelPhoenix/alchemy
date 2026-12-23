/* Shared legacy pilot / separate eastern fixture implementation. */
/* Fixed diagnostic dock, not a campaign route. Sample all 4-pixel hull
 * cells in the candidate's 8-pixel radius, including the center. */
static s32 NavalPilot_Clear(s32 x, s32 z, s32 sailing, s32 radius) {
  struct WorldPosition p;
  s32 dx, dz, value;
#if ASHFALL_NAVAL_EASTERN
  if (sailing && !NavalPilot_InsideOcean(x, z)) return 0;
#else
  if (sailing && (x < NAVAL_PILOT_MIN_X * Q16_ONE ||
                  x > NAVAL_PILOT_MAX_X * Q16_ONE ||
                  z < NAVAL_PILOT_MIN_Z * Q16_ONE ||
                  z > NAVAL_PILOT_MAX_Z * Q16_ONE))
    return 0;
#endif
  p.height = 0;
  for (dz = -radius; dz <= radius; dz += 4) {
    for (dx = -radius; dx <= radius; dx += 4) {
      p.x = x + dx * Q16_ONE;
      p.y = z + dz * Q16_ONE;
      value = WorldMap_GetCollision(&p);
      if (sailing ? !((value >= 1 && value <= 4) || value == 6)
                  : !(value >= 5 && value <= 12))
        return 0;
    }
  }
  return 1;
}

static s32 NavalPilot_Near(struct Actor *actor, s32 x, s32 z, s32 tolerance) {
  s32 dx = actor->x.fixed - x * Q16_ONE;
  s32 dz = actor->z.fixed - z * Q16_ONE;
  return dx >= -tolerance * Q16_ONE && dx <= tolerance * Q16_ONE &&
         dz >= -tolerance * Q16_ONE && dz <= tolerance * Q16_ONE;
}

#if ASHFALL_NAVAL_EASTERN && ASHFALL_NAVAL_CAMPAIGN_DRAFT
/* A walking player can reboard from a small clear area instead of having
 * to hit the exact two-pixel land anchor. Check the entire approach,
 * including diagonal corners, before snapping to the existing jump lane.
 * Acquisition and old diagnostic fixtures retain their original policy. */
#define NAVAL_PILOT_BOARD_RADIUS 8
static s32 NavalPilot_CanBoardFromLand(struct Actor *actor, s32 x, s32 z) {
  s32 ax, az, bx, bz, col, row;
  if (!NavalPilot_Near(actor, x, z, NAVAL_PILOT_BOARD_RADIUS)) return 0;
  if (!NavalPilot_Clear(actor->x.fixed, actor->z.fixed, 0, 4) ||
      !NavalPilot_Clear(x * Q16_ONE, z * Q16_ONE, 0, 4)) return 0;
  ax = actor->x.fixed >> 18;
  az = actor->z.fixed >> 18;
  bx = x >> 2;
  bz = z >> 2;
  for (row = az < bz ? az : bz; row <= (az > bz ? az : bz); row++) {
    for (col = ax < bx ? ax : bx; col <= (ax > bx ? ax : bx); col++) {
      if (!NavalPilot_Clear(col * 4 * Q16_ONE, row * 4 * Q16_ONE, 0, 4))
        return 0;
    }
  }
  return 1;
}
#endif

#if ASHFALL_NAVAL_EASTERN
/* A registered berth may capture a hull within twelve pixels, but never
 * across an obstruction or the canonical ocean boundary. The movement
 * engine and ocean mask use four-pixel cells; conservatively check EVERY
 * cell in the rectangle between the current hull and the berth. This
 * includes both orthogonal approaches at a diagonal corner. */
#define NAVAL_PILOT_APPROACH_RADIUS 12
static s32 NavalPilot_CanApproachBerth(struct Actor *actor, s32 x, s32 z) {
  s32 ax, az, bx, bz, minX, maxX, minZ, maxZ, col, row;
  if (!NavalPilot_Near(actor, x, z, NAVAL_PILOT_APPROACH_RADIUS)) return 0;
  if (!NavalPilot_Clear(actor->x.fixed, actor->z.fixed, 1, 8) ||
      !NavalPilot_Clear(x * Q16_ONE, z * Q16_ONE, 1, 8)) return 0;
  ax = actor->x.fixed >> 18;
  az = actor->z.fixed >> 18;
  bx = x >> 2;
  bz = z >> 2;
  minX = ax < bx ? ax : bx;
  maxX = ax > bx ? ax : bx;
  minZ = az < bz ? az : bz;
  maxZ = az > bz ? az : bz;
  for (row = minZ; row <= maxZ; row++) {
    for (col = minX; col <= maxX; col++) {
      if (!NavalPilot_Clear(col * 4 * Q16_ONE, row * 4 * Q16_ONE, 1, 8))
        return 0;
    }
  }
  return 1;
}

/* A beach lane must consist of one continuous water-to-sand transition.
 * Both the party's landing pad and the next inland step are clear; no
 * jumping over reefs, cliffs, holes, or a narrow islet back into water. */
static s32 NavalPilot_BeachLane(s32 x, s32 z, s32 dir) {
  s32 dx = NAVAL_BEACH_DX(dir) / 24, dz = NAVAL_BEACH_DZ(dir) / 24;
  s32 i, side, value, sand;
  struct WorldPosition p;
  if (ASHFALL_IN_LOWER_WORLD) {
    if (x < LOWER_MIN_X + 40 || x >= LOWER_MAX_X - 40 ||
        z < 40 || z >= LOWER_MAX_Z - 40 || !AshfallWorlds_InBounds(x * Q16_ONE, z * Q16_ONE)) return 0;
  } else if (x < NAVAL_BEACH_X0 + 40 || x >= NAVAL_BEACH_X0 + NAVAL_BEACH_SIZE - 40 ||
      z < NAVAL_BEACH_Z0 + 40 || z >= NAVAL_BEACH_Z0 + NAVAL_BEACH_SIZE - 40)
    return 0;
  /* Keep the established port's approach and departure rules authoritative. */
  if (x >= 7792 && x <= 8016 && z >= 3816 && z <= 4040) return 0;
  if (!NavalPilot_Clear(x * Q16_ONE, z * Q16_ONE, 1, 8) ||
      !NavalPilot_Clear((x + 24 * dx) * Q16_ONE, (z + 24 * dz) * Q16_ONE, 0, 4) ||
      !NavalPilot_Clear((x + 32 * dx) * Q16_ONE, (z + 32 * dz) * Q16_ONE, 0, 4)) return 0;
  p.height = 0;
  for (side = -4; side <= 4; side += 4) {
    sand = 0;
    for (i = 0; i <= 24; i += 4) {
      p.x = (x + i * dx - side * dz) * Q16_ONE;
      p.y = (z + i * dz + side * dx) * Q16_ONE;
      value = WorldMap_GetCollision(&p);
      if (value == 5) sand = 1;
      else if (sand || !((value >= 1 && value <= 4) || value == 6)) return 0;
    }
    if (!sand || value != 5) return 0;
  }
  return 1;
}

static s32 NavalPilot_FindBeach(struct Actor *actor) {
  s32 x = (actor->x.fixed >> 18) * 4;
  s32 z = (actor->z.fixed >> 18) * 4;
  s32 dir, first, n;
  if (!NavalPilot_CanApproachBerth(actor, x, z)) return -1;
  first = ((actor->facing + 0x1000) >> 14) & 3;
  for (n = 0; n < 4; n++) {
    dir = (first + n) & 3;
    if (NavalPilot_BeachLane(x, z, dir))
      return ASHFALL_IN_LOWER_WORLD ? NerethBeach_Encode(x, z, dir) :
          ((x - NAVAL_BEACH_X0) >> 2) | (((z - NAVAL_BEACH_Z0) >> 2) << 9) | (dir << 18);
  }
  return -1;
}

#endif

/* Scene-local dock prop, not a placed actor or serialized pointer. Scan the
 * live pool for our marker so reset/reload cannot leave a stale handle. */
#define NAVAL_PILOT_HULL_TAG 0x4e41564c
static struct Actor *NavalPilot_ParkedHull(void) {
  struct Actor *hull = gActors;
  s32 i;
  for (i = 0; i < ACTOR_COUNT; i++, hull++) {
    if (hull->script && hull->riseBaseY == NAVAL_PILOT_HULL_TAG &&
        hull->x.fixed == NAVAL_PILOT_WATER_X * Q16_ONE &&
        hull->z.fixed == NAVAL_PILOT_WATER_Z * Q16_ONE)
      return hull;
  }
  return NULL;
}

static struct Actor *NavalPilot_EnsureHull(void) {
  struct Actor *hull = NavalPilot_ParkedHull();
  if (hull != NULL) return hull;
  hull = Actor_Create(SPRITE_SHIP, NAVAL_PILOT_WATER_X * Q16_ONE, 0,
                      NAVAL_PILOT_WATER_Z * Q16_ONE);
  if (hull == NULL) return NULL;
  if (hull->spriteStorageKind != ACTOR_SPRITE_ONE ||
      hull->sprite->entries[0] == NULL) {
    Actor_Release(hull);
    return NULL;
  }
  hull->riseBaseY = NAVAL_PILOT_HULL_TAG;
  hull->motionFlags = 0;
  hull->steeringFlags = 0;
  hull->collisionFlags = 0;
  hull->facing = NAVAL_PILOT_DOCK_HEADING;
  hull->sprite->flags = 0;
  Actor_SelectAnimation(hull, 1);
  return hull;
}

/* Allocate and fully initialize the replacement before releasing the old
 * sprite. Never persist transient sprite addresses or change the party ID. */
static s32 NavalPilot_ReplaceSprite(struct Actor *actor, s32 id) {
  struct Sprite *next = Sprite_Create(id);
  struct Sprite *old;
  if (next == NULL)
    return 0;
  if (next->entries[0] == NULL) {
    Sprite_Destroy(next);
    return 0;
  }
  if (id == 0) {
    if (Sprite_AddAnim(next, 23) <= 0) {
      Sprite_Destroy(next);
      return 0;
    }
    next->entries[1]->colorMode = SPRITE_COLOR_HIDDEN;
    next->entries[1]->priority = 9;
  } else {
    next->flags = 0;
  }
  old = actor->sprite;
  actor->sprite = next;
  actor->radius = Resource_GetMetadataRecordFar(id)->boxY >> 1;
  Sprite_Destroy(old);
  Actor_SelectAnimation(actor, 1);
  return 1;
}

/* Fixed diagnostic dock lane; lock inputs until the transition ends.
 * Allocation failure returns the leader to the stable land endpoint. */
static s32 NavalPilot_Transit(struct Actor *actor, s32 boarding) {
  s32 x = actor->x.fixed, z = actor->z.fixed;
  s32 dx = NAVAL_PILOT_DX / 24, dz = NAVAL_PILOT_DZ / 24;
  s32 distance = ((x - NAVAL_PILOT_LAND_X * Q16_ONE) * dx +
                  (z - NAVAL_PILOT_LAND_Z * Q16_ONE) * dz) / Q16_ONE;
  s32 height;
  distance += boarding ? 1 : -1;
  if (distance < 0) distance = 0;
  if (distance > 24) distance = 24;
  x = (NAVAL_PILOT_LAND_X + dx * distance) * Q16_ONE;
  z = (NAVAL_PILOT_LAND_Z + dz * distance) * Q16_ONE;
  height = distance < 12 ? distance : 24 - distance;
  actor->facing = (u16)(NAVAL_PILOT_DOCK_HEADING + (boarding ? 0 : 0x8000));
  actor->motionFlags = 0;
  Actor_SetPositionAndResetMotion(actor, x, height * Q16_ONE / 2, z);
  /* Native Isaac spring/leap poses, not a walk cycle across the water.
   * Keep the existing 24-pixel lane and all ownership/collision gates. */
  Actor_SelectAnimation(actor, (distance <= 4 || distance >= 20)
                                 ? ANIM_LEADER_SPRING : ANIM_LEADER_LEAP);
  if (distance == (boarding ? 24 : 0)) {
    if (boarding && !NavalPilot_ReplaceSprite(actor, SPRITE_SHIP)) {
      x = NAVAL_PILOT_LAND_X * Q16_ONE;
      z = NAVAL_PILOT_LAND_Z * Q16_ONE;
      gSaveBlock.movementMode = 0;
    } else {
      gSaveBlock.movementMode = boarding ? NAVAL_PILOT_MODE : 0;
      if (boarding) Actor_Release(NavalPilot_ParkedHull());
    }
    Actor_SetPositionAndResetMotion(actor, x, 0, z);
    actor->motionFlags = ACTOR_FOLLOWS_TERRAIN | ACTOR_FALLS;
    Actor_SelectAnimation(actor, 1);
  }
  return 1;
}

/* Interior-ocean pilot; no acceleration or alternate headings. */
NAVAL_PILOT_LINKAGE s32 NavalPilot_Control(struct Actor *actor) {
  /* Opposite directions must cancel exactly. Native trig rounds negative
   * diagonals down by one fixed-point unit; that can put the hull on the
   * wrong side of a 4-pixel collision boundary on the return to this dock. */
  static const s32 step[8][2] = {
      {81920, 0}, {57926, 57926}, {0, 81920}, {-57926, 57926},
      {-81920, 0}, {-57926, -57926}, {0, -81920}, {57926, -57926}
  };
  struct FieldPosition target;
  u16 heading;
  s32 move = 0;
  struct Actor *hull;
#if ASHFALL_NAVAL_EASTERN
  s32 priorDock, landingDock, priorBeach, beachData, priorBeachData;
  /* A separate test authorization bit prevents implicit acquisition in the
   * real campaign, even on an enabled diagnostic ROM. */
  if (!GameFlag_GetFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_TRIAL)) ||
      gSaveBlock.leaderActorId != 0)
    return 0;
  if (!GameFlag_GetFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_OWNED))) {
    if (!NAVAL_PILOT_VALID_ENTRANCE(gSaveBlock.entrance)) return 0;
    GameFlag_ClearFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_EAST_DOCK));
    GameFlag_ClearFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_BEACH));
#if ASHFALL_NAVAL_CAMPAIGN_DRAFT
    /* The authorized relief boat is visibly moored before acquisition.
     * Release it when the player leaves the local dock, as with an owned hull. */
    if (gSaveBlock.movementMode == 0) {
      if (NavalPilot_Near(actor, NAVAL_MAIN_LAND_X, NAVAL_MAIN_LAND_Z, 128)) {
        if (NavalPilot_Clear(NAVAL_MAIN_WATER_X * Q16_ONE, NAVAL_MAIN_WATER_Z * Q16_ONE, 1, 8))
          NavalPilot_EnsureHull();
      } else {
        Actor_Release(NavalPilot_ParkedHull());
      }
    }
#endif
    if (gSaveBlock.movementMode == 0 && (gKeysPressed & KEY_A) &&
        NavalPilot_Near(actor, NAVAL_MAIN_LAND_X, NAVAL_MAIN_LAND_Z, 2) &&
        NavalPilot_Clear(NAVAL_MAIN_WATER_X * Q16_ONE, NAVAL_MAIN_WATER_Z * Q16_ONE, 1, 8) &&
        NavalPilot_Clear(NAVAL_MAIN_LAND_X * Q16_ONE, NAVAL_MAIN_LAND_Z * Q16_ONE, 0, 4) &&
        NavalPilot_EnsureHull() != NULL) {
      GameFlag_SetFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_OWNED));
      return 1;
    }
    return 0;
  }
  if (!NAVAL_PILOT_OWNED_ENTRANCE(gSaveBlock.entrance)) return 0;
#endif
  if (gSaveBlock.movementMode == NAVAL_PILOT_BOARDING)
    return NavalPilot_Transit(actor, 1);
  if (gSaveBlock.movementMode == NAVAL_PILOT_LANDING)
    return NavalPilot_Transit(actor, 0);
  if (gSaveBlock.movementMode != NAVAL_PILOT_MODE) {
    if (!NAVAL_PILOT_OWNED_ENTRANCE(gSaveBlock.entrance) ||
        gSaveBlock.leaderActorId != 0 || gSaveBlock.movementMode != 0 ||
        actor->spriteStorageKind != ACTOR_SPRITE_ONE ||
        actor->sprite->entries[0] == NULL ||
        actor->sprite->entries[0]->animationId != 0)
      return 0;
    if (NavalPilot_Near(actor, NAVAL_PILOT_LAND_X, NAVAL_PILOT_LAND_Z, 128))
      hull = NavalPilot_EnsureHull();
    else {
      Actor_Release(NavalPilot_ParkedHull());
      return 0;
    }
    if (hull == NULL || !(gKeysPressed & KEY_A)) return 0;
#if ASHFALL_NAVAL_EASTERN && ASHFALL_NAVAL_CAMPAIGN_DRAFT
    if (!NavalPilot_CanBoardFromLand(actor, NAVAL_PILOT_LAND_X, NAVAL_PILOT_LAND_Z))
      return 0;
#else
    if (!NavalPilot_Near(actor, NAVAL_PILOT_LAND_X, NAVAL_PILOT_LAND_Z, 2))
      return 0;
#endif
    if (NavalPilot_Clear(NAVAL_PILOT_WATER_X * Q16_ONE,
                         NAVAL_PILOT_WATER_Z * Q16_ONE, 1, 8) &&
        NavalPilot_Clear(NAVAL_PILOT_LAND_X * Q16_ONE,
                         NAVAL_PILOT_LAND_Z * Q16_ONE, 0, 4)) {
      Actor_SetPositionAndResetMotion(actor, NAVAL_PILOT_LAND_X * Q16_ONE,
                                     0, NAVAL_PILOT_LAND_Z * Q16_ONE);
      gSaveBlock.movementMode = NAVAL_PILOT_BOARDING;
    }
    return 1;
  }
  /* First control frame after Continue: validate the loaded terrain and
   * reconstruct the hull without serialized sprite pointers. */
  if (actor->sprite->entries[0]->animationId != SPRITE_SHIP) {
    if (!NavalPilot_Clear(actor->x.fixed, actor->z.fixed, 1, 8) ||
        !NavalPilot_ReplaceSprite(actor, SPRITE_SHIP)) {
      Actor_SetPositionAndResetMotion(actor, NAVAL_PILOT_LAND_X * Q16_ONE,
                                    0, NAVAL_PILOT_LAND_Z * Q16_ONE);
      gSaveBlock.movementMode = 0;
    }
    return 1;
  }
#if ASHFALL_NAVAL_EASTERN
  /* Only stable sailing may enter the native chart. No movement or dock
   * transition is processed on the frame that raises the chart request. */
  if (gKeysPressed & KEY_R) {
    gFieldWork->raisedTrigger = FIELD_RAISED_TRIGGER_WORLD_PICTURE;
    return 1;
  }
#endif
  /* Stable sailing permits the native pause/save menu. */
  if ((gKeysPressed & gSaveBlock.startKeys) &&
      !(gKeysHeld & (KEY_B | KEY_L))) {
    gFieldWork->pauseMenu = 1;
    return 1;
  }
#if ASHFALL_NAVAL_EASTERN
  /* Select a destination only on an explicit landing attempt. Roll back the
   * persisted dock if allocation or dry-land validation fails. */
  priorDock = NAVAL_EAST_DOCK != 0;
  priorBeach = NAVAL_BEACH_ACTIVE;
  priorBeachData = priorBeach ? NAVAL_BEACH_DATA : 0;
  landingDock = -1;
  beachData = -1;
  if (gKeysPressed & KEY_A) {
    if (NavalPilot_CanApproachBerth(actor, NAVAL_MAIN_WATER_X, NAVAL_MAIN_WATER_Z)) landingDock = 0;
    else if (NavalPilot_CanApproachBerth(actor, 7888, 3928)) landingDock = 1;
    else if ((beachData = NavalPilot_FindBeach(actor)) >= 0) landingDock = 2;
  }
  if (landingDock >= 0) {
    GameFlag_ClearFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_BEACH));
    if (landingDock == 1) GameFlag_SetFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_EAST_DOCK));
    else GameFlag_ClearFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_EAST_DOCK));
    if (landingDock == 2) {
      GameFlag_SetByteFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_BEACH_DATA0), beachData & 255);
      GameFlag_SetByteFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_BEACH_DATA1), (beachData >> 8) & 255);
      GameFlag_SetByteFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_BEACH_DATA2), (beachData >> 16) & 255);
      GameFlag_SetFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_BEACH));
    }
  }
#endif
  if ((gKeysPressed & KEY_A) &&
#if ASHFALL_NAVAL_EASTERN
      landingDock >= 0 &&
#else
      NavalPilot_Near(actor, NAVAL_PILOT_WATER_X, NAVAL_PILOT_WATER_Z, 4) &&
#endif
      NavalPilot_Clear(NAVAL_PILOT_LAND_X * Q16_ONE,
                       NAVAL_PILOT_LAND_Z * Q16_ONE, 0, 4) &&
      (hull = NavalPilot_EnsureHull()) != NULL) {
    if (!NavalPilot_ReplaceSprite(actor, 0)) {
      Actor_Release(hull);
#if ASHFALL_NAVAL_EASTERN
      if (priorDock) GameFlag_SetFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_EAST_DOCK));
      else GameFlag_ClearFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_EAST_DOCK));
      if (priorBeach) {
        GameFlag_SetByteFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_BEACH_DATA0), priorBeachData & 255);
        GameFlag_SetByteFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_BEACH_DATA1), (priorBeachData >> 8) & 255);
        GameFlag_SetByteFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_BEACH_DATA2), (priorBeachData >> 16) & 255);
        GameFlag_SetFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_BEACH));
      } else GameFlag_ClearFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_BEACH));
#endif
      return 1;
    }
    Actor_SetPositionAndResetMotion(actor, NAVAL_PILOT_WATER_X * Q16_ONE,
                                   0, NAVAL_PILOT_WATER_Z * Q16_ONE);
    gSaveBlock.movementMode = NAVAL_PILOT_LANDING;
    return 1;
  }
#if ASHFALL_NAVAL_EASTERN
  if (landingDock >= 0) {
    if (priorDock) GameFlag_SetFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_EAST_DOCK));
    else GameFlag_ClearFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_EAST_DOCK));
    if (priorBeach) {
      GameFlag_SetByteFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_BEACH_DATA0), priorBeachData & 255);
      GameFlag_SetByteFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_BEACH_DATA1), (priorBeachData >> 8) & 255);
      GameFlag_SetByteFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_BEACH_DATA2), (priorBeachData >> 16) & 255);
      GameFlag_SetFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_BEACH));
    } else GameFlag_ClearFar(AshfallWorlds_NavalFlag(FLAG_ASHFALL_NAVAL_BEACH));
  }
#endif
  heading = gWorldMap_KeyHeadings[(gKeysHeld >> 4) & 15];
  if (heading != 0xffff) {
    target.x = actor->x.fixed;
    target.y = 0;
    target.z = actor->z.fixed;
    target.x += step[heading >> 13][0];
    target.z += step[heading >> 13][1];
    actor->facing = heading;
    if (NavalPilot_Clear(target.x, target.z, 1, 8)) {
      Actor_SetPositionAndResetMotion(actor, target.x, 0, target.z);
      move = 1;
    }
  }
  Actor_SelectAnimation(actor, move ? 2 : 1);
  actor->speedLimit = move ? step[0][0] : 0; /* what Field_UpdateWalking counts towards a battle */
  return 1;
}
