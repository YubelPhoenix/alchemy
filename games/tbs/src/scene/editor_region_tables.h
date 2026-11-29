/* Generated experimental region, isolated from existing story maps. */
#ifndef ASHFALL_EDITOR_REGION_TABLES_H
#define ASHFALL_EDITOR_REGION_TABLES_H
#include "scene.h"
#include "scene_tables.h"
static const struct SceneEntrance sEditorRegion_RegionTrialOutpostEntrances[] = {
    {2, CONDITION_ALWAYS, 88, 0, 40, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {0, CONDITION_ALWAYS, 40, 0, 40, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {1, CONDITION_ALWAYS, 152, 0, 40, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};
static void EditorQuestMsgEditorSettlementRoom0Actor8TalkClear(void) {
    Event_Start();
    Event_SetMessageId(MSGNO(MsgEditorSettlementRoom0Actor8TalkClear));
    Event_ShowMessageThenWait(8, 0, 20);
    GameFlag_Set(FLAG_EDITOR_REGION_TRIAL_QUEST);
    Event_End();
}
static void EditorRewardMsgEditorSettlementRoom0Actor9TalkSet(void) {
    Event_Start();
    if (GameFlag_Get(FLAG_EDITOR_REGION_TRIAL_REWARD)) {
        Event_SetMessageId(MSGNO(MsgEditorSettlementRoom0Actor9TalkSetClaimed));
        Event_ShowMessageThenWait(9, 0, 20);
    } else {
        Event_SetMessageId(MSGNO(MsgEditorSettlementRoom0Actor9TalkSet));
        Event_ShowMessageThenWait(9, 0, 20);
        if (PartyInventory_GiveItem(ITEM_NUT, 0) != -1) {
            GameFlag_Set(FLAG_EDITOR_REGION_TRIAL_REWARD);
        } else {
            Event_SetMessageId(MSGNO(MsgEditorSettlementRoom0Actor9TalkSetRetry));
            Event_ShowMessageThenWait(9, 0, 20);
        }
    }
    Event_End();
}
static void EditorServiceMsgEditorSettlementRoom0Actor10Talk(void) {
    u32 facing = Actor_GetById(ACTOR_PARTY_LEADER)->facing;
    Event_Start();
    if (FACING_IS_NORTH(facing)) {
        Shop_Run(4, 10);
    } else {
        Event_SetMessageId(MSGNO(MsgEditorSettlementRoom0Actor10Talk));
        Event_ShowMessageAndWait(10, 0);
    }
    Event_End();
}
static void EditorServiceMsgEditorSettlementRoom0Actor11Talk(void) {
    u32 facing = Actor_GetById(ACTOR_PARTY_LEADER)->facing;
    Event_Start();
    if (FACING_IS_NORTH(facing)) {
        Shop_Run(5, 11);
    } else {
        Event_SetMessageId(MSGNO(MsgEditorSettlementRoom0Actor11Talk));
        Event_ShowMessageAndWait(11, 0);
    }
    Event_End();
}
static void EditorServiceMsgEditorSettlementRoom0Actor12Talk(void) {
    u32 facing = Actor_GetById(ACTOR_PARTY_LEADER)->facing;
    Event_Start();
    if (FACING_IS_NORTH(facing)) {
        Shop_Run(6, 12);
    } else {
        Event_SetMessageId(MSGNO(MsgEditorSettlementRoom0Actor12Talk));
        Event_ShowMessageAndWait(12, 0);
    }
    Event_End();
}
static const struct Trigger sEditorRegion_RegionTrialOutpostTriggers[] = {
    {TRIGGER_TALK, 8, IF_FLAG_SET(FLAG_EDITOR_REGION_TRIAL_QUEST), MSGNO(MsgEditorSettlementRoom0Actor8TalkSet)}, /* MsgEditorSettlementRoom0Actor8TalkSet */
    {TRIGGER_TALK, 8, FLAG_EDITOR_REGION_TRIAL_QUEST, EVENT(EditorQuestMsgEditorSettlementRoom0Actor8TalkClear)}, /* MsgEditorSettlementRoom0Actor8TalkClear */
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, CONDITION_ALWAYS, MSGNO(MsgEditorSettlementRoom0Actor8MindRead)}, /* MsgEditorSettlementRoom0Actor8MindRead */
    {TRIGGER_TALK, 9, IF_FLAG_SET(FLAG_EDITOR_REGION_TRIAL_QUEST), EVENT(EditorRewardMsgEditorSettlementRoom0Actor9TalkSet)}, /* MsgEditorSettlementRoom0Actor9TalkSet */
    {TRIGGER_TALK, 9, FLAG_EDITOR_REGION_TRIAL_QUEST, MSGNO(MsgEditorSettlementRoom0Actor9TalkClear)}, /* MsgEditorSettlementRoom0Actor9TalkClear */
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 9, CONDITION_ALWAYS, MSGNO(MsgEditorSettlementRoom0Actor9MindRead)}, /* MsgEditorSettlementRoom0Actor9MindRead */
    {TRIGGER_TALK, 10, CONDITION_ALWAYS, EVENT(EditorServiceMsgEditorSettlementRoom0Actor10Talk)}, /* MsgEditorSettlementRoom0Actor10Talk */
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 10, CONDITION_ALWAYS, MSGNO(MsgEditorSettlementRoom0Actor10MindRead)}, /* MsgEditorSettlementRoom0Actor10MindRead */
    {TRIGGER_TALK, 11, CONDITION_ALWAYS, EVENT(EditorServiceMsgEditorSettlementRoom0Actor11Talk)}, /* MsgEditorSettlementRoom0Actor11Talk */
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 11, CONDITION_ALWAYS, MSGNO(MsgEditorSettlementRoom0Actor11MindRead)}, /* MsgEditorSettlementRoom0Actor11MindRead */
    {TRIGGER_TALK, 12, CONDITION_ALWAYS, EVENT(EditorServiceMsgEditorSettlementRoom0Actor12Talk)}, /* MsgEditorSettlementRoom0Actor12Talk */
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 12, CONDITION_ALWAYS, MSGNO(MsgEditorSettlementRoom0Actor12MindRead)}, /* MsgEditorSettlementRoom0Actor12MindRead */
    {TRIGGER_EXIT, 3, CONDITION_ALWAYS, 3},
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1},
    {TRIGGER_EXIT, 2, CONDITION_ALWAYS, 2},
    {TRIGGERS_END},
};
static const struct SceneEntrance sEditorRegion_RegionTrialHouseEntrances[] = {
    {0, CONDITION_ALWAYS, 40, 0, 40, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};
static void EditorServiceMsgEditorSettlementRoom1Actor9Talk(void) {
    u32 facing = Actor_GetById(ACTOR_PARTY_LEADER)->facing;
    Event_Start();
    if (FACING_IS_NORTH(facing)) {
        Inn_CheckIn(1, 9);
    } else {
        Event_SetMessageId(MSGNO(MsgEditorSettlementRoom1Actor9Talk));
        Event_ShowMessageAndWait(9, 0);
    }
    Event_End();
}
static void EditorServiceMsgEditorSettlementRoom1Actor10Talk(void) {
    if (FACING_IS_NORTH(Actor_GetById(ACTOR_PARTY_LEADER)->facing)) {
        Sanctum_Run(10);
    } else {
        Event_Start();
        Event_SetMessageId(MSGNO(MsgEditorSettlementRoom1Actor10Talk));
        Event_ShowMessageAndWait(10, 0);
        Event_End();
    }
}
static const struct Trigger sEditorRegion_RegionTrialHouseTriggers[] = {
    {TRIGGER_TALK, 8, CONDITION_ALWAYS, MSGNO(MsgEditorSettlementRoom1Actor8Talk)}, /* MsgEditorSettlementRoom1Actor8Talk */
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, IF_FLAG_SET(FLAG_SATUROS_BEATEN_AT_MERCURY), MSGNO(MsgEditorSettlementRoom1Actor8MindReadSet)}, /* MsgEditorSettlementRoom1Actor8MindReadSet */
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 8, FLAG_SATUROS_BEATEN_AT_MERCURY, MSGNO(MsgEditorSettlementRoom1Actor8MindReadClear)}, /* MsgEditorSettlementRoom1Actor8MindReadClear */
    {TRIGGER_TALK, 9, CONDITION_ALWAYS, EVENT(EditorServiceMsgEditorSettlementRoom1Actor9Talk)}, /* MsgEditorSettlementRoom1Actor9Talk */
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 9, CONDITION_ALWAYS, MSGNO(MsgEditorSettlementRoom1Actor9MindRead)}, /* MsgEditorSettlementRoom1Actor9MindRead */
    {TRIGGER_TALK, 10, CONDITION_ALWAYS, EVENT(EditorServiceMsgEditorSettlementRoom1Actor10Talk)}, /* MsgEditorSettlementRoom1Actor10Talk */
    {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), 10, CONDITION_ALWAYS, MSGNO(MsgEditorSettlementRoom1Actor10MindRead)}, /* MsgEditorSettlementRoom1Actor10MindRead */
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1},
    {TRIGGERS_END},
};
static const struct SceneEntrance sEditorRegion_RegionTrialTrailEntrances[] = {
    {0, CONDITION_ALWAYS, 40, 0, 40, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};
static const struct Trigger sEditorRegion_RegionTrialTrailTriggers[] = {
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1},
    {TRIGGERS_END},
};
static const struct ActorTemplate sEditorRegionEmptyActors[] = {{SCENE_TABLE_END}};
#endif
