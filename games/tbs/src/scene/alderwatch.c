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
#include "songs.h"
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

s32 Alderwatch_Initialize(void) {
    /* Area 0x48 music is selected by Scene_ChooseMusic before overlay entry.
     * Scene type TOWN handles encounters and Retreat. Preserve returnMusic. */
    /* Native scene return: no replayed door animation or extra fade. */
    if (gSaveBlock.sceneId==(s32)&SceneId_Alderwatch) Alderwatch_ResolveAjaReturn();
    return 0;
}
