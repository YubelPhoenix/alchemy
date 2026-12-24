/* Alderwatch native scene overlay. */
#include "event_layer.h"
#include "actor_script.h"
#include "actor.h"
#include "scene_tables.h"
#include "scene_ids.h"
#include "scene_exits.h"
#include "sprite_ids.h"
#include "flags.h"
#include "save_block.h"
#include "ability_ids.h"
#include "item_ids.h"
#include "unit/game/game.h"
#include "unit/field/field.h"
#include "songs.h"
#include "task.h"
#include "text/msg_ids.h"
#include "unit/overworld/overworld.h"
#include "unit/overworld/event_commands.h"
/* Local overlay import names verified in overlay.inc. */
#define MessageArgument_PushFar MessageArgument_Push
#define FieldMessage_ShowFar FieldMessage_Show
#include "alderwatch_events.inc"
#include "alderwatch_services.inc"
#undef FieldMessage_ShowFar
#undef MessageArgument_PushFar
#include "alderwatch_actor_tables.inc"
#include "alderwatch_scene_tables.inc"
#include "scene-dispatch.inc"

/* The Townforge village (R658) has other ground: a save from the older one may stand in a wall. */
static void Alderwatch_SettleKeptPosition(void) {
    struct Actor *leader;
    if (!GameFlag_Get(FLAG_KEEP_PARTY_POSITION))
        return;
    leader = Actor_Get(ACTOR_PARTY_LEADER);
    if (leader == NULL || MapGrid_GetMetatileBehaviorAt(0, leader->x.fixed, leader->z.fixed) != 255)
        return;
    Actor_SetPosition(ACTOR_PARTY_LEADER, PIXELS(184), PIXELS(648));
    Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTH, 0);
    MapGrid_CenterOnFollowedPoint();
}

s32 Alderwatch_Initialize(void) {
    /* Area 0x48 music is selected by Scene_ChooseMusic before overlay entry.
     * Scene type TOWN handles encounters and Retreat. Preserve returnMusic. */
    /* Native scene return: no replayed door animation or extra fade. */
    if (gSaveBlock.sceneId == (s32)&SceneId_Alderwatch) {
        Alderwatch_SettleKeptPosition();
        Alderwatch_ResolveAjaReturn();
        if (gSaveBlock.entrance == ALDERWATCH_AT_WELL && GameFlag_Get(FLAG_TRENCH_LETTER_SENT) && !GameFlag_Get(FLAG_TRENCH_WELL_SEEN)) {
            Actor_SetPosition(ALDERWATCH_BERITS_SISTER, PIXELS(232), PIXELS(424));
            Task_Add(Alderwatch_WellTask, TASK_PASS_FRAME - 10);
        }
        if (!GameFlag_Get(FLAG_ALDERWATCH_SIGN_HUNG)) Actor_SetPosition(ACTOR_FIRST_PLACED + 11, PIXELS(-64), PIXELS(-64));
    }
    return 0;
}
