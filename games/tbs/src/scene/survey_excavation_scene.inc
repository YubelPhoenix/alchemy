/* Detached Pass169 scene candidate. IDs for persistent state and compiled
 * dialogue must be assigned through the reconciled source registry. */
#include "sprite_ids.h"
#include "text/msg_ids.h"
#include "item_ids.h"
#ifndef SURVEY_WINCH_RELEASED_FLAG
#error Supply allocator-verified winch release flag.
#endif
#ifndef SURVEY_WINCH_OPEN_FLAG
#error Supply allocator-verified winch open flag.
#endif
#if SURVEY_WINCH_RELEASED_FLAG == SURVEY_WINCH_OPEN_FLAG || SURVEY_WINCH_RELEASED_FLAG < 0xa0d || SURVEY_WINCH_OPEN_FLAG < 0xa0d || SURVEY_WINCH_RELEASED_FLAG > 0xee1 || SURVEY_WINCH_OPEN_FLAG > 0xee1
#error Invalid winch flag inputs.
#endif
#include "survey_winch_event.inc"
enum { SURVEY_ACTOR_CART=ACTOR_FIRST_PLACED, SURVEY_ACTOR_CRATES, SURVEY_ACTOR_SUPPLY, SURVEY_ACTOR_NOTICE, SURVEY_ACTOR_RETURNED_WORKER };
enum { SURVEY_EXAMINE_RELEASE=50, SURVEY_EXAMINE_WINCH=51, SURVEY_EXCAVATION_CACHE=101 };
static const struct SurveyWinchConfig sSurveyWinch={
 (s32)&SceneId_SurveyCavernExcavation, SURVEY_WINCH_RELEASED_FLAG, SURVEY_WINCH_OPEN_FLAG,
 MsgSurveyWinchInstructions, MsgSurveyWinchRelease, MsgSurveyWinchReleased,
 MsgSurveyWinchBlocked, MsgSurveyWinchOpened, MsgSurveyWinchAlreadyOpen,
 {{80,0,19,17,4},{84,0,57,17,4},{88,0,19,53,1}}
};
static void SurveyExcavation_Release(void){SurveyWinch_Release(&sSurveyWinch);}
static void SurveyExcavation_Operate(void){SurveyWinch_Operate(&sSurveyWinch);}
/* The dated survey sheets can be compared in either order. The fragment
 * itself is in the commander's possession, never in the party's inventory. */
static void SurveyExcavation_CompareRecords(void) {
 if (GameFlag_Get(FLAG_WEYARD_SURVEY_INTAKE_READ) &&
     GameFlag_Get(FLAG_WEYARD_SURVEY_RECORD_READ) &&
     GameFlag_Get(FLAG_WEYARD_FRAGMENT_WITNESSED) &&
     !GameFlag_Get(FLAG_WEYARD_SURVEY_CHANNEL_COMPARED)) {
   FieldMessage_Show(MsgWeyardSurveyChannelComparison,1);
   GameFlag_Set(FLAG_WEYARD_SURVEY_CHANNEL_COMPARED);
 }
}
static void SurveyExcavation_Supplies(void){
 if (!SurveyWinch_ConfigValid(&sSurveyWinch)) return;
 Event_Start();
 FieldMessage_Show(sSurveyWinch.instructionsMsg,1);
 if (!GameFlag_Get(FLAG_SURVEY_WINCH_CACHE_TAKEN))
   FieldMessage_Show(MsgWeyardSurveyCacheNote,1);
 if (GameFlag_Get(FLAG_WEYARD_FRAGMENT_WITNESSED) &&
     !GameFlag_Get(FLAG_WEYARD_SURVEY_INTAKE_READ)) {
   FieldMessage_Show(MsgWeyardSurveyIntakeRecord,1);
   GameFlag_Set(FLAG_WEYARD_SURVEY_INTAKE_READ);
 }
 SurveyExcavation_CompareRecords();
 Event_End();
}
/* The notice is a neutral survey record, not proof of Heart's visit.
 * Only an Isaac who witnessed the tunnel search can connect the evidence.
 * Reading records the discovery, independently of Heart and the boss. */
static s32 SurveyExcavation_ConnectsSearch(void){
 return GameFlag_Get(FLAG_WEYARD_HEART_RETURN) && GameFlag_Get(FLAG_WEYARD_TUNNEL_SURVEY);
}
static void SurveyExcavation_Notice(void){
 if(!SurveyWinch_ConfigValid(&sSurveyWinch) || !GameFlag_Get(sSurveyWinch.openedFlag)) return;
 Event_Start();
 FieldMessage_Show(MsgSurveyDownstreamRecord,1);
 GameFlag_Set(FLAG_WEYARD_SURVEY_RECORD_READ);
 if(SurveyExcavation_ConnectsSearch()) FieldMessage_Show(MsgSurveyDownstreamInference,1);
 SurveyExcavation_CompareRecords();
 Event_End();
}
/* The worker only returns after the guard's report, but the abandoned
 * tools already exist. Recover them during the first exploration or later;
 * neither route pays the reward until the owner receives them. */
static void SurveyExcavation_SearchTools(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_SURVEY_CREW_TOOLS_RETURNED)) {
   FieldMessage_Show(MsgSurveyCrewCrateEmpty, 1);
 } else if (GameFlag_Get(FLAG_SURVEY_CREW_TOOLS_FOUND)) {
   FieldMessage_Show(MsgSurveyCrewCrateTaken, 1);
 } else {
   FieldMessage_Show(MsgSurveyCrewCrateFind, 1);
   GameFlag_Set(FLAG_SURVEY_CREW_TOOLS_FOUND);
 }
 Event_End();
}
static void SurveyExcavation_TalkWorker(void) {
 s32 before, received;
 if (!GameFlag_Get(FLAG_SURVEY_GUARDIAN_REPORTED)) return;
 Event_Start();
 if (GameFlag_Get(FLAG_SURVEY_CREW_TOOLS_RETURNED)) {
   Event_SetMessageId(MsgSurveyCrewAfter);
   Event_ShowMessageAndWait(SURVEY_ACTOR_RETURNED_WORKER, 0);
 } else if (GameFlag_Get(FLAG_SURVEY_CREW_TOOLS_FOUND)) {
   Event_SetMessageId(MsgSurveyCrewReturn);
   Event_ShowMessageAndWait(SURVEY_ACTOR_RETURNED_WORKER, 0);
   before = gSaveBlock.coins;
   GameFlag_Set(FLAG_SURVEY_CREW_TOOLS_RETURNED);
   received = Party_AdjustCoins(40) - before;
   if (received > 0) {
     MessageArgument_Push(received, MESSAGE_ARGUMENT_NUMBER);
     FieldMessage_Show(MsgGotCoins, FIELD_MESSAGE_ZOOM);
   }
 } else {
   Event_SetMessageId(MsgSurveyCrewRequest);
   Event_ShowMessageAndWait(SURVEY_ACTOR_RETURNED_WORKER, 0);
 }
 Event_End();
}
static const struct ActorTemplate sSurveyExcavationActors[]={
 {SPRITE_MINE_CART, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,PIXELS(200),0,PIXELS(392),FACING_EAST,TALK_FACING_KEEP,0},
 {SPRITE_CRATES, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,PIXELS(440),0,PIXELS(376),FACING_SOUTH,TALK_FACING_KEEP,0},
 {SPRITE_CRATE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,PIXELS(456),0,PIXELS(376),FACING_SOUTH,TALK_FACING_KEEP,0},
 {SPRITE_SIGNPOST, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,PIXELS(264),0,PIXELS(152),FACING_SOUTH,TALK_FACING_KEEP,0},
 {SPRITE_MAN_WITH_PICKAXE, IF_FLAG_SET(FLAG_SURVEY_GUARDIAN_REPORTED), MOVEMENT_TYPE_STAND,PIXELS(408),0,PIXELS(360),FACING_SOUTH,TALK_FACING_PARTY,0},
 {SCENE_TABLE_END}
};
static const struct Trigger sSurveyExcavationTriggers[]={
 {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
 {TRIGGER_EXIT,2,CONDITION_ALWAYS,2},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),SURVEY_EXAMINE_RELEASE,CONDITION_ALWAYS,EVENT(SurveyExcavation_Release)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),SURVEY_EXAMINE_WINCH,CONDITION_ALWAYS,EVENT(SurveyExcavation_Operate)},
 {TRIGGER_TALK,SURVEY_ACTOR_SUPPLY,CONDITION_ALWAYS,EVENT(SurveyExcavation_Supplies)},
 {EXAMINE_TRIGGER(EXAMINE_CHEST),SURVEY_EXCAVATION_CACHE,FLAG_SURVEY_WINCH_CACHE_TAKEN,FIND_ITEM(ITEM_PSY_CRYSTAL)},
 {TRIGGER_TALK,SURVEY_ACTOR_NOTICE,IF_FLAG_SET(SURVEY_WINCH_OPEN_FLAG),EVENT(SurveyExcavation_Notice)},
 {TRIGGER_TALK,SURVEY_ACTOR_CRATES,CONDITION_ALWAYS,EVENT(SurveyExcavation_SearchTools)},
 {TRIGGER_TALK,SURVEY_ACTOR_RETURNED_WORKER,IF_FLAG_SET(FLAG_SURVEY_GUARDIAN_REPORTED),EVENT(SurveyExcavation_TalkWorker)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),SURVEY_ACTOR_RETURNED_WORKER,IF_FLAG_SET(FLAG_SURVEY_CREW_TOOLS_RETURNED),MSGNO(MsgSurveyCrewMindAfter)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),SURVEY_ACTOR_RETURNED_WORKER,IF_FLAG_SET(FLAG_SURVEY_GUARDIAN_REPORTED),MSGNO(MsgSurveyCrewMindBefore)},
 {TRIGGERS_END}
};
const struct ActorTemplate *SurveyExcavation_GetActors(s32 scene){
 return scene==(s32)&SceneId_SurveyCavernExcavation?sSurveyExcavationActors:NULL;
}
const struct Trigger *SurveyExcavation_GetTriggers(s32 scene){
 return scene==(s32)&SceneId_SurveyCavernExcavation?sSurveyExcavationTriggers:NULL;
}
void SurveyExcavation_Init(void){SurveyWinch_Initialize(&sSurveyWinch);}
