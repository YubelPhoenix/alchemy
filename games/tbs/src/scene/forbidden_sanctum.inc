/* The Forbidden Sanctum: floors hanging over nothing, Weyard's half on the left
 * and Nereth's on the right. Twin statues stand on them. Pushing one moves the
 * other as a mirror would, unless a hole or the edge is in its way; the holes
 * differ, and that is how the two are brought to their places. Each pair then
 * joins the floors with a bridge that is half of each world. The map is drawn
 * by map_factory/sanctum.py, whose ROOMS are these squares; the statues go back
 * whenever the party comes in, and one can be asked for by speaking to them. */
#include "pushed_stone.h"
enum { TWIN_FIRST = ACTOR_FIRST_PLACED, TWIN_PUSHED = 94, TWIN_AXIS = 14, TWIN_CELLS_X = 15, TWIN_CELLS_Z = 46, TWIN_MIDDLE = 7 };
static const struct TwinRoom {
  u8 top, startX, startZ, placeX, placeZ; /* the left statue's; the right one's are its mirror image */
  u8 bridge, length;
  u16 solved;
} sTwinRooms[2] = {
    {28, 2, 31, 4, 28, 25, 9, FLAG_FORBIDDEN_FROST},
    {16, 3, 20, 2, 16, 13, 9, FLAG_FORBIDDEN_OPEN},
};
#define TWIN_CENTRE(cell) PIXELS((cell) * 16 + 8)
static s32 Twin_Solved(s32 room) { return GameFlag_Get(FLAG_FORBIDDEN_OPEN) || GameFlag_Get(sTwinRooms[room].solved); }
static void Twin_BridgeRow(s32 room, s32 row) {
  s32 z = sTwinRooms[room].bridge + row, from = TWIN_CELLS_X + room * 6;
  MapGrid_CopyMetatileCellsRect(from, TWIN_CELLS_Z + row, 1, 1, TWIN_MIDDLE, z);
  MapGrid_CopyMetatileCellsRect(from + 2, TWIN_CELLS_Z + row, 1, 1, TWIN_CELLS_X + TWIN_MIDDLE, z);
  MapGrid_CopyMetatileCellsRect(from + 4, TWIN_CELLS_Z + row, 1, 1, TWIN_MIDDLE, TWIN_CELLS_Z + z);
}
static void Twin_Place(s32 room, s32 solved) {
  const struct TwinRoom *twin = &sTwinRooms[room];
  s32 x = solved ? twin->placeX : twin->startX, z = solved ? twin->placeZ : twin->startZ;
  Actor_SetPosition(TWIN_FIRST + room * 2, TWIN_CENTRE(x), TWIN_CENTRE(z));
  Actor_SetPosition(TWIN_FIRST + room * 2 + 1, TWIN_CENTRE(TWIN_AXIS - x), TWIN_CENTRE(z));
}
/* May a statue stand on this square of its own half of the room? */
static s32 Twin_Free(s32 room, s32 right, s32 x, s32 z) {
  s32 left = right ? 9 : 0;
  return x >= left && x < left + 6 && z >= sTwinRooms[room].top && z < sTwinRooms[room].top + 6 &&
         MapGrid_GetMetatileBehaviorAt(0, TWIN_CENTRE(x), TWIN_CENTRE(z)) == 0;
}
/* Is this one of the pair on a square it can stand on, as the engine put it back? */
static s32 Twin_Standing(s32 room, s32 right) {
  struct Actor *stone = Actor_GetById(TWIN_FIRST + room * 2 + right);
  return Twin_Free(room, right, stone->x.fixed >> 20, stone->z.fixed >> 20);
}
static s32 Twin_Ahead(s32 *stepX, s32 *stepZ) {
  struct Actor *leader = Actor_GetById(ACTOR_PARTY_LEADER);
  s32 facing = (leader->facing + 0x2000) & 0xc000, i;
  *stepX = facing == FACING_EAST ? 1 : facing == FACING_WEST ? -1 : 0;
  *stepZ = facing == FACING_SOUTH ? 1 : facing == FACING_NORTH ? -1 : 0;
  for (i = 0; i < 4; i++) {
    struct Actor *stone = Actor_GetById(TWIN_FIRST + i);
    s32 x = stone->x.fixed - leader->x.fixed - *stepX * PIXELS(16), z = stone->z.fixed - leader->z.fixed - *stepZ * PIXELS(16);
    if (!Twin_Solved(i >> 1) && x < PIXELS(10) && x > -PIXELS(10) && z < PIXELS(10) && z > -PIXELS(10)) return i;
  }
  return -1;
}
static void Twin_Task(void) {
  s32 x, z;
  if (gFieldWork->raisedTrigger || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || GameFlag_Get(FLAG_MENU_OPEN) || gFieldWork->blockedSteps <= 12) return;
  if (Twin_Ahead(&x, &z) >= 0) gFieldWork->raisedTrigger = TWIN_PUSHED;
}
static void Twin_Push(void) {
  s32 (*const push)(s32, s32, const s16 *) = PushedStone_Push;
  s32 stepX, stepZ, i = Twin_Ahead(&stepX, &stepZ), room = i >> 1, right = i & 1, x, z, row;
  struct Actor *stone, *twin;
  if (i < 0) return;
  stone = Actor_GetById(TWIN_FIRST + i);
  twin = Actor_GetById(TWIN_FIRST + (i ^ 1));
  if (!Twin_Free(room, right, (stone->x.fixed >> 20) + stepX, (stone->z.fixed >> 20) + stepZ)) {
    gFieldWork->blockedSteps = 0;
    return;
  }
  if (push(TWIN_FIRST + room * 2, 2, NULL) < 0) return;
  x = (twin->x.fixed >> 20) - stepX;
  z = (twin->z.fixed >> 20) + stepZ;
  Event_Start();
  if (Twin_Free(room, !right, x, z)) {
    Sound_PlaySong(SE_STONE_GRIND);
    Actor_SetSpeedParameters(TWIN_FIRST + (i ^ 1), PIXELS(1), PIXELS(1));
    Actor_WalkTo(TWIN_FIRST + (i ^ 1), x * 16 + 8, z * 16 + 8);
    Actor_WaitForMoveById(TWIN_FIRST + (i ^ 1));
    Actor_SetPosition(TWIN_FIRST + (i ^ 1), TWIN_CENTRE(x), TWIN_CENTRE(z));
  }
  if (!GameFlag_Get(FLAG_TWIN_SEEN)) {
    GameFlag_Set(FLAG_TWIN_SEEN);
    UmbralRift_Say(MsgTwinGaretToo, ACTOR_GARET);
    UmbralRift_Say(MsgTwinIsaacMirror, ACTOR_PARTY_LEADER);
    UmbralRift_Say(MsgTwinIvanHoles, ACTOR_IVAN);
  }
  stone = Actor_GetById(TWIN_FIRST + room * 2);
  twin = Actor_GetById(TWIN_FIRST + room * 2 + 1);
  x = sTwinRooms[room].placeX;
  z = sTwinRooms[room].placeZ;
  if (stone->x.fixed >> 20 == x && stone->z.fixed >> 20 == z && twin->x.fixed >> 20 == TWIN_AXIS - x && twin->z.fixed >> 20 == z) {
    GameFlag_Set(sTwinRooms[room].solved);
    Sound_PlaySong(SE_FLOOR_SWITCH);
    Event_WaitFrames(30);
    FieldCamera_MoveWithinMapBounds(TWIN_CENTRE(TWIN_MIDDLE), -1, TWIN_CENTRE(sTwinRooms[room].bridge + 5), 1);
    FieldCamera_WaitForArrival();
    for (row = sTwinRooms[room].length - 1; row >= 0; row--) {
      Sound_PlaySong(SE_STONE_GRIND);
      Twin_BridgeRow(room, row);
      Event_WaitFrames(9);
    }
    Event_WaitFrames(30);
    if (room == 0) UmbralRift_Say(MsgTwinMiaBridge, ACTOR_MIA);
  }
  Event_End();
}
static void Twin_Ask(void) {
  struct Actor *leader = Actor_GetById(ACTOR_PARTY_LEADER);
  s32 room = leader->z.fixed < PIXELS(25 * 16);
  Event_Start();
  if (Twin_Solved(room)) FieldMessage_Show(MsgTwinInPlace, 1);
  else {
    Event_SetMessageId(MsgTwinPutBack);
    Event_OpenMessage(ACTOR_PARTY_LEADER, 0);
    if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0) {
      Sound_PlaySong(SE_WARP);
      Actor_SetPosition(ACTOR_PARTY_LEADER, TWIN_CENTRE(TWIN_MIDDLE), TWIN_CENTRE(sTwinRooms[room].top + 7));
      Twin_Place(room, 0);
    }
  }
  Event_End();
}
static void ForbiddenSanctum_Initialize(void) {
  struct Actor *leader = Actor_GetById(ACTOR_PARTY_LEADER);
  s32 room, row, back = 0;
  GameFlag_Set(FLAG_RETREAT_BLOCKED);
  Sound_PlaySong(MUS_UMBRAL_RIFT);
  if (GameFlag_Get(FLAG_FORBIDDEN_OPEN)) GameFlag_Set(FLAG_FORBIDDEN_FROST);
  for (room = 0; room < 2; room++) {
    /* A fight, or a save, leaves the statues where they were pushed to. */
    if (Twin_Solved(room) || !GameFlag_Get(FLAG_KEEP_PARTY_POSITION) || !Twin_Standing(room, 0) || !Twin_Standing(room, 1)) {
      Twin_Place(room, Twin_Solved(room));
      if (!Twin_Solved(room)) back = 1;
    }
    if (Twin_Solved(room))
      for (row = 0; row < sTwinRooms[room].length; row++) Twin_BridgeRow(room, row);
  }
  /* A save made in the old rooms, or before the statues went back. */
  if (GameFlag_Get(FLAG_KEEP_PARTY_POSITION) && leader != NULL &&
      (back || MapGrid_GetMetatileBehaviorAt(0, leader->x.fixed, leader->z.fixed) != 0)) {
    Actor_SetPosition(ACTOR_PARTY_LEADER, TWIN_CENTRE(TWIN_MIDDLE), TWIN_CENTRE(39));
    MapGrid_CenterOnFollowedPoint();
  }
  if (GameFlag_Get(FLAG_FORBIDDEN_PENDING) &&
      GameFlag_Get(FLAG_FORBIDDEN_OPEN) &&
      !GameFlag_Get(FLAG_KEEP_PARTY_POSITION) &&
      gSaveBlock.entrance == 2 && gSaveBlock.sequenceResult == 1)
    GameFlag_Set(FLAG_FORBIDDEN_WON);
  GameFlag_Clear(FLAG_FORBIDDEN_PENDING);
  Task_Add(Twin_Task, TASK_PASS_FRAME - 10);
}
static void ForbiddenSanctum_Archive(void) {
  s16 oldSpecial,oldMusic;
  Event_Start();
  if (!GameFlag_Get(FLAG_FORBIDDEN_OPEN)) {
    Event_End(); return;
  }
  if (GameFlag_Get(FLAG_FORBIDDEN_WON)) {
    FieldMessage_Show(MsgWeyardSanctumRecord,1);
    if (!GameFlag_Get(FLAG_TWIN_SWORD)) {
      FieldMessage_Show(MsgTwinSword,1);
      if (PartyInventory_Add(ITEM_MOON_SWORD)==-1) FieldMessage_Show(MsgTwinSwordFull,1);
      else {
        GameFlag_Set(FLAG_TWIN_SWORD);
        FieldMessage_Show(MsgTwinSwordTaken,1);
      }
    }
    if (GameFlag_Get(FLAG_FORBIDDEN_REWARD))
      FieldMessage_Show(MsgWeyardSanctumEmpty,1);
    else if (PartyInventory_Add(ITEM_PSY_CRYSTAL)==-1)
      FieldMessage_Show(MsgWeyardSanctumFull,1);
    else {
      GameFlag_Set(FLAG_FORBIDDEN_REWARD);
      FieldMessage_Show(MsgWeyardSanctumReward,1);
    }
  } else if (!gFieldWork->encounter && gFieldWork->mode==ACTOR_SYSTEM_MAP && !GameFlag_Get(FLAG_LINK_BATTLE)) {
    FieldMessage_Show(MsgWeyardSanctumWardenWarning,1);
    Event_SetMessageId(MsgWeyardSanctumGuardianChoice);
    Event_OpenMessage(ACTOR_PARTY_LEADER,0);
    if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0)==0) {
      oldSpecial=gSaveBlock.special; oldMusic=gSaveBlock.battleMusic;
      Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_FORBIDDEN_SANCTUM,0);
      if (gFieldWork->encounter==FORMATION_FORBIDDEN_SANCTUM_GUARDIAN) {
        gSaveBlock.sequenceResult=0;
        GameFlag_Set(FLAG_FORBIDDEN_PENDING);
        Event_SetAfterBattleDestination((s32)&SceneId_ForbiddenSanctum,2);
        Event_SetDefeatDestination(-1,-1);
        Battle_SetType(BATTLE_TYPE_SCRIPTED);
      } else {
        gFieldWork->encounter=0;gSaveBlock.special=oldSpecial;gSaveBlock.battleMusic=oldMusic;
      }
    }
  }
  Event_End();
}
static const struct SceneEntrance sForbiddenSanctumEntrances[] = {
  {ENTRANCE_DEFAULT,CONDITION_ALWAYS,120,0,632,FACING_NORTH,0,-1,-1,-1,-1,0},
  {2,CONDITION_ALWAYS,120,0,136,FACING_NORTH,0,-1,-1,-1,-1,0},
  {SCENE_TABLE_END},
};
#define TWIN(x, z) {SPRITE_STONE_STATUE,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS((x) * 16 + 8),0,PIXELS((z) * 16 + 8),FACING_SOUTH,TALK_FACING_KEEP,0}
static const struct ActorTemplate sForbiddenSanctumActors[] = {
  TWIN(2, 31), TWIN(12, 31), TWIN(3, 20), TWIN(11, 20),
  {ACTOR_GARET,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,0,0,0,FACING_NORTH,TALK_FACING_KEEP,0},
  {ACTOR_IVAN,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,0,0,0,FACING_NORTH,TALK_FACING_KEEP,0},
  {ACTOR_MIA,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,0,0,0,FACING_NORTH,TALK_FACING_KEEP,0},
  {SCENE_TABLE_END},
};
// Examine values use FIND_MESSAGE or an event pointer, not a talk MSGNO.
// Linker-assigned message IDs are not constant expressions for FIND_MESSAGE
// in this toolchain, so use the native event wrapper for both inscriptions.
static void ForbiddenSanctum_ReadInscription(void) {
  Event_Start();
  FieldMessage_Show(MsgTwinInscription, 1);
  Event_End();
}
static void ForbiddenSanctum_ReadConvergence(void) {
  Event_Start();
  FieldMessage_Show(MsgWeyardSanctumConvergence, 1);
  Event_End();
}
static void ForbiddenSanctum_ReadSeparation(void) {
  Event_Start();
  FieldMessage_Show(MsgWeyardSanctumSeparation, 1);
  Event_End();
}
static const struct Trigger sForbiddenSanctumTriggers[] = {
  {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
  {TRIGGER_RAISED,TWIN_PUSHED,CONDITION_ALWAYS,EVENT(Twin_Push)},
  {TRIGGER_TALK,TWIN_FIRST,CONDITION_ALWAYS,EVENT(Twin_Ask)}, {TRIGGER_TALK,TWIN_FIRST+1,CONDITION_ALWAYS,EVENT(Twin_Ask)},
  {TRIGGER_TALK,TWIN_FIRST+2,CONDITION_ALWAYS,EVENT(Twin_Ask)}, {TRIGGER_TALK,TWIN_FIRST+3,CONDITION_ALWAYS,EVENT(Twin_Ask)},
  {EXAMINE_TRIGGER(EXAMINE_SILENT),50,CONDITION_ALWAYS,EVENT(ForbiddenSanctum_ReadInscription)},
  {EXAMINE_TRIGGER(EXAMINE_SILENT),51,CONDITION_ALWAYS,EVENT(ForbiddenSanctum_Archive)},
  {EXAMINE_TRIGGER(EXAMINE_SILENT),53,CONDITION_ALWAYS,EVENT(ForbiddenSanctum_ReadConvergence)},
  {EXAMINE_TRIGGER(EXAMINE_SILENT),54,CONDITION_ALWAYS,EVENT(ForbiddenSanctum_ReadSeparation)},
  {TRIGGERS_END},
};
