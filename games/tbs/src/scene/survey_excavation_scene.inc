/* Detached Pass169 scene candidate. IDs for persistent state and compiled
 * dialogue must be assigned through the reconciled source registry. */
#include "sprite_ids.h"
#include "text/msg_ids.h"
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
enum { SURVEY_ACTOR_CART=ACTOR_FIRST_PLACED, SURVEY_ACTOR_CRATES, SURVEY_ACTOR_SUPPLY, SURVEY_ACTOR_NOTICE };
enum { SURVEY_EXAMINE_RELEASE=50, SURVEY_EXAMINE_WINCH=51 };
static const struct SurveyWinchConfig sSurveyWinch={
 (s32)&SceneId_SurveyCavernExcavation, SURVEY_WINCH_RELEASED_FLAG, SURVEY_WINCH_OPEN_FLAG,
 MsgSurveyWinchInstructions, MsgSurveyWinchRelease, MsgSurveyWinchReleased,
 MsgSurveyWinchBlocked, MsgSurveyWinchOpened, MsgSurveyWinchAlreadyOpen,
 {{80,0,19,17,4},{84,0,57,17,4},{88,0,19,53,1}}
};
static void SurveyExcavation_Release(void){SurveyWinch_Release(&sSurveyWinch);}
static void SurveyExcavation_Operate(void){SurveyWinch_Operate(&sSurveyWinch);}
static void SurveyExcavation_Supplies(void){SurveyWinch_ReadSupplies(&sSurveyWinch);}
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
 Event_End();
}
static const struct ActorTemplate sSurveyExcavationActors[]={
 {SPRITE_MINE_CART, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,PIXELS(200),0,PIXELS(392),FACING_EAST,TALK_FACING_KEEP,0},
 {SPRITE_CRATES, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,PIXELS(440),0,PIXELS(376),FACING_SOUTH,TALK_FACING_KEEP,0},
 {SPRITE_CRATE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,PIXELS(456),0,PIXELS(376),FACING_SOUTH,TALK_FACING_KEEP,0},
 {SPRITE_SIGNPOST, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,PIXELS(264),0,PIXELS(152),FACING_SOUTH,TALK_FACING_KEEP,0},
 {SCENE_TABLE_END}
};
static const struct Trigger sSurveyExcavationTriggers[]={
 {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
 {TRIGGER_EXIT,2,CONDITION_ALWAYS,2},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),SURVEY_EXAMINE_RELEASE,CONDITION_ALWAYS,EVENT(SurveyExcavation_Release)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),SURVEY_EXAMINE_WINCH,CONDITION_ALWAYS,EVENT(SurveyExcavation_Operate)},
 {TRIGGER_TALK,SURVEY_ACTOR_SUPPLY,CONDITION_ALWAYS,EVENT(SurveyExcavation_Supplies)},
 {TRIGGER_TALK,SURVEY_ACTOR_NOTICE,IF_FLAG_SET(SURVEY_WINCH_OPEN_FLAG),EVENT(SurveyExcavation_Notice)},
 {TRIGGERS_END}
};
const struct ActorTemplate *SurveyExcavation_GetActors(s32 scene){
 return scene==(s32)&SceneId_SurveyCavernExcavation?sSurveyExcavationActors:NULL;
}
const struct Trigger *SurveyExcavation_GetTriggers(s32 scene){
 return scene==(s32)&SceneId_SurveyCavernExcavation?sSurveyExcavationTriggers:NULL;
}
void SurveyExcavation_Init(void){SurveyWinch_Initialize(&sSurveyWinch);}
