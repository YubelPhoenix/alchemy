/* Stones pushed by hand: see include/pushed_stone.h. In the main ROM, so any room can use it. */
#include "types.h"
#include "actor.h"
#include "scene_tables.h"
#include "event_layer.h"
#include "save_block.h"
#include "flags.h"
#include "songs.h"
#include "fixed_math.h"
#include "field.h"
#include "farcall/game.h"
#include "farcall/overworld.h"
#include "farcall/field.h"
#include "farcall/sound.h"
#include "farcall/runtime.h"
#include "pushed_stone.h"

#define SQUARE PIXELS(16)
#define NEAR(a, b) ((a) - (b) < PIXELS(10) && (b) - (a) < PIXELS(10))

static struct Actor *Leader(void) { return Actor_GetByIdFar(gSaveBlock.leaderActorId); }
static void Ahead(struct Actor *from, struct Actor *leader, struct FieldPosition *to) {
  to->x = from->x.fixed;
  to->y = from->y.fixed;
  to->z = from->z.fixed;
  Vector_AddPolarOffsetFar(SQUARE, (leader->facing + 0x2000) & 0xc000, to);
}
static s32 Pushed(s32 first, s32 count, const s16 *done) {
  struct Actor *leader = Leader(), *stone;
  struct FieldPosition at;
  s32 i;
  if (leader == NULL) return -1;
  Ahead(leader, leader, &at);
  for (i = 0; i < count; i++) {
    stone = Actor_GetByIdFar(first + i);
    if (stone != NULL && (done == NULL || !GameFlag_GetFar(done[i])) && NEAR(stone->x.fixed, at.x) && NEAR(stone->z.fixed, at.z)) return first + i;
  }
  return -1;
}
void PushedStone_Watch(s32 first, s32 count, const s16 *done, s32 trigger) {
  struct FieldWork *work = gFieldWork;
  if (work != NULL && work->blockedSteps > 12 && !GameFlag_GetFar(FLAG_FIELD_HANDLING_REQUESTS) && Pushed(first, count, done) >= 0)
    work->raisedTrigger = trigger;
}
s32 PushedStone_Push(s32 first, s32 count, const s16 *done) {
  struct Actor *leader = Leader(), *stone;
  struct FieldPosition to, behind;
  s32 id = Pushed(first, count, done), layer, i;
  gFieldWork->blockedSteps = 0;
  if (id < 0) return -1;
  stone = Actor_GetByIdFar(id);
  Ahead(stone, leader, &to);
  Ahead(leader, leader, &behind);
  /* It reads its ground from the overhead layer, as under Move. */
  layer = stone->layer;
  stone->layer = 2;
  if (MapGrid_CheckCollisionFar(stone, &to) > 0) id = -1;
  for (i = first; i < first + count; i++) {
    struct Actor *other = Actor_GetByIdFar(i);
    if (other != NULL && other != stone && NEAR(other->x.fixed, to.x) && NEAR(other->z.fixed, to.z)) id = -1;
  }
  if (id < 0) {
    stone->layer = layer;
    return -1;
  }
  Event_StartFar();
  Sound_PlaySongFar(SE_PUSH);
  stone->speedLimit = leader->speedLimit = 0x8000;
  stone->acceleration = leader->acceleration = 0x8000;
  Actor_SelectAnimationFar(leader, 8);
  Actor_SetMoveTargetFar(stone, to.x, to.y, to.z);
  Actor_SetMoveTargetFar(leader, behind.x, behind.y, behind.z);
  Actor_WaitForMoveFar(stone);
  /* Land exactly on the square, whatever the braking left. */
  stone->x.fixed = to.x;
  stone->z.fixed = to.z;
  stone->velocityX = 0;
  stone->velocityZ = 0;
  stone->layer = layer;
  Actor_WaitForMoveFar(leader);
  Actor_SelectAnimationFar(leader, 1);
  Event_EndFar();
  return id;
}
