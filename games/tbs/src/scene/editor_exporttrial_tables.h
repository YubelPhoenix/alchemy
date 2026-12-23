/* Harmel test scene: two visible, independent Twin Maze connections. */
#ifndef ASHFALL_EDITOR_EXPORTTRIAL_TABLES_H
#define ASHFALL_EDITOR_EXPORTTRIAL_TABLES_H
#include "scene.h"
#include "scene_tables.h"
enum { EDITOR_MAZE_TO_HARMEL_WEST = 4, EDITOR_MAZE_TO_HARMEL_EAST = 5,
       EDITOR_MAZE_FROM_HARMEL_WEST = 3, EDITOR_MAZE_FROM_HARMEL_EAST = 4,
       EDITOR_HARMEL_TO_MAZE_WEST = 1, EDITOR_HARMEL_TO_MAZE_EAST = 2,
       EDITOR_HARMEL_FROM_EAST = 1, EDITOR_HARMEL_FROM_CHAPEL = 2,
       EDITOR_HARMEL_TO_CHAPEL = 3, EDITOR_CHAPEL_TO_HARMEL = 1 };
static const struct SceneEntrance sEditorTrialEntrances[] = {
    {ENTRANCE_DEFAULT, CONDITION_ALWAYS, 104, 0, 184, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {EDITOR_HARMEL_FROM_EAST, CONDITION_ALWAYS, 520, 0, 120, FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {EDITOR_HARMEL_FROM_CHAPEL, CONDITION_ALWAYS, 88, 0, 136, FACING_SOUTH, 0, -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};
static const struct ActorTemplate sEditorTrialActors[] = {{SCENE_TABLE_END}};
static const struct Trigger sEditorTrialTriggers[] = {
    {TRIGGER_EXIT, EDITOR_HARMEL_TO_MAZE_WEST, CONDITION_ALWAYS, EDITOR_HARMEL_TO_MAZE_WEST},
    {TRIGGER_EXIT, EDITOR_HARMEL_TO_MAZE_EAST, CONDITION_ALWAYS, EDITOR_HARMEL_TO_MAZE_EAST},
    {TRIGGER_EXIT, EDITOR_HARMEL_TO_CHAPEL, CONDITION_ALWAYS, EDITOR_HARMEL_TO_CHAPEL},
    {TRIGGERS_END},
};
enum { HARMEL_CHAPEL_FROM_ATROPOS = 1, ACTOR_HARMEL_ATROPOS = ACTOR_FIRST_PLACED };
static void UmbralRift_ChallengeAtropos(void);
/* Keep Atropos grounded in the chapel; X=128 is the altar axis and
 * the post-battle entrance uses the same X coordinate. */
static const struct ActorTemplate sHarmelChapelActors[] = {
    {SPRITE_MENARDI_ATROPOS, FLAG_DARK_ATROPOS_BEATEN, MOVEMENT_TYPE_STAND,
     PIXELS(128), 0, PIXELS(120), FACING_SOUTH, TALK_FACING_KEEP, 0},
    {SCENE_TABLE_END},
};
static const struct SceneEntrance sHarmelChapelEntrances[] = {
    {ENTRANCE_DEFAULT, CONDITION_ALWAYS, 120, 0, 376, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {HARMEL_CHAPEL_FROM_ATROPOS, CONDITION_ALWAYS, 128, 0, 152, FACING_NORTH, 0, -1, -1, -1, -1, 0},
    {SCENE_TABLE_END},
};
static const struct Trigger sHarmelChapelTriggers[] = {
    {TRIGGER_EXIT, EDITOR_CHAPEL_TO_HARMEL, CONDITION_ALWAYS, EDITOR_CHAPEL_TO_HARMEL},
    {TRIGGER_TALK, ACTOR_HARMEL_ATROPOS, FLAG_DARK_ATROPOS_BEATEN, EVENT(UmbralRift_ChallengeAtropos)},
    {TRIGGERS_END},
};
#endif
