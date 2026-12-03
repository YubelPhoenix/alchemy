/* Isolated Survey Cavern scene overlay. Reciprocal exterior trial. */
#include "types.h"
#include "event_layer.h"
#include "flags.h"
#include "save_block.h"
#include "game.h"
#include "unit/field/field.h"
#include "unit/overworld/overworld.h"
#include "unit/overworld/event_commands.h"
#include "unit/window/window.h"
#include "scene_tables.h"
#include "scene_ids.h"
#include "scene_exits.h"
#include "songs.h"
#define SURVEY_EXTERNAL_RETURN_ENTRANCE 3 /* KALAY_TUNNEL_ENTRANCE_FROM_SURVEY_CAVERN */
#define SURVEY_WINCH_RELEASED_FLAG FLAG_SURVEY_WINCH_RELEASED
#define SURVEY_WINCH_OPEN_FLAG FLAG_SURVEY_WINCH_OPEN
#include "survey_port_tables.inc"
#include "survey_excavation_scene.inc"
#include "survey_sanctuary_scene.inc"
const struct SceneEntrance *Scene_GetEntrances(void) { return SurveyCavern_GetEntrances(gSaveBlock.sceneId); }
const u32 *Scene_GetExits(void) { return SurveyCavern_GetExits(gSaveBlock.sceneId); }
/* Actor_ResetForLeader always passes this table to Event_SpawnActorTemplates.
 * Empty scenes must provide a terminator, never NULL. */
static const struct ActorTemplate sSurveyNoActors[] = {{SCENE_TABLE_END}};
const struct ActorTemplate *Scene_GetActorTemplates(void) {
  const struct ActorTemplate *actors;
  if (gSaveBlock.sceneId == (s32)&SceneId_SurveyCavernSanctuary) return SurveySanctuary_GetActors();
  actors = SurveyExcavation_GetActors(gSaveBlock.sceneId);
  return actors ? actors : sSurveyNoActors;
}
const struct Trigger *Scene_GetTriggers(void) {
  const struct Trigger *t = SurveyExcavation_GetTriggers(gSaveBlock.sceneId);
  if (gSaveBlock.sceneId == (s32)&SceneId_SurveyCavernSanctuary) return SurveySanctuary_GetTriggers();
  return t ? t : SurveyCavern_GetPortTriggers(gSaveBlock.sceneId);
}
const struct SceneExitRegion *Scene_GetExitRegions(void) { return NULL; }
s32 SurveyCavern_Initialize(void) {
  gSaveBlock.retreatScene = (s32)&SceneId_KalayTunnelEntrance;
  gSaveBlock.retreatEntrance = KALAY_TUNNEL_ENTRANCE_FROM_WORLD_MAP_NORTH;
  if (gSaveBlock.sceneId == (s32)&SceneId_SurveyCavernExcavation) SurveyExcavation_Init();
  if (gSaveBlock.sceneId == (s32)&SceneId_SurveyCavernSanctuary) SurveyGolem_Initialize(&sSurveyGolem);
  return 0;
}
