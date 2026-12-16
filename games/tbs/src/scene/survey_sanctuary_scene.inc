/* Pass175 sanctuary candidate. Native statue and Water of Life are provisional. */
#include "heart_campaign.h"
#include "resource_ids.h"
#include "item_ids.h"
#include "survey_golem_event.inc"
enum { SURVEY_GOLEM_ACTOR = ACTOR_FIRST_PLACED, SURVEY_GOLEM_TREASURE = 100 };
static const struct SurveyGolemConfig sSurveyGolem = {
    (s32)&SceneId_SurveyCavernSanctuary, SURVEY_VICTORY_ENTRANCE,
    FLAG_SURVEY_GOLEM_PENDING, FLAG_SURVEY_GOLEM_BEATEN
};
static void SurveySanctuary_Challenge(void) { SurveyGolem_Start(&sSurveyGolem); }
static const struct ActorTemplate sSurveySanctuaryGuard[] = {
    {SPRITE_STONE_STATUE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
     PIXELS(232), 0, PIXELS(200), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SCENE_TABLE_END},
};
static const struct ActorTemplate sSurveySanctuaryCleared[] = {{SCENE_TABLE_END}};
static const struct Trigger sSurveySanctuaryChallenge[] = {
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1},
    {TRIGGER_TALK, SURVEY_GOLEM_ACTOR, CONDITION_ALWAYS, EVENT(SurveySanctuary_Challenge)},
    {TRIGGERS_END},
};
static const struct Trigger sSurveySanctuaryTreasure[] = {
    {TRIGGER_EXIT, 1, CONDITION_ALWAYS, 1},
    {EXAMINE_TRIGGER(EXAMINE_CHEST), SURVEY_GOLEM_TREASURE,
     FLAG_SURVEY_GOLEM_CHEST, FIND_ITEM(ITEM_WATER_OF_LIFE)},
    {TRIGGERS_END},
};
static const struct ActorTemplate *SurveySanctuary_GetActors(void) {
    return SurveyGolem_RewardAvailable(&sSurveyGolem) ? sSurveySanctuaryCleared : sSurveySanctuaryGuard;
}
static const struct Trigger *SurveySanctuary_GetTriggers(void) {
    return SurveyGolem_RewardAvailable(&sSurveyGolem) ? sSurveySanctuaryTreasure : sSurveySanctuaryChallenge;
}
