/* Written by tools/ashfall_devkit/map_factory/canyon.py from canyon_plan.py. */
#define CANYON_W 46
#define CANYON_H 54
#define CANYON_ROWS 9
enum { ROPE_SOUTH_WEST, ROPE_SOUTH_EAST, ROPE_WEST_UP, ROPE_EAST_UP, ROPE_HEART_UP, ROPE_COUNT };
enum { STONE_WEST_SOUTH, STONE_FAR_WEST_HEART, STONE_HEART_SOUTH, STONE_MIDDLE_WEST, STONE_MIDDLE_EAST, STONE_COUNT };
/* the left square and top row of each gap's bridge, and where the gap is kept without it */
static const u8 sRopeAt[ROPE_COUNT][4] = {{6, 36, 5, 45}, {36, 36, 9, 45}, {6, 22, 13, 45}, {36, 22, 17, 45}, {22, 8, 21, 45}};
/* where each stone stands, and the way it makes: left, top, wide, high */
static const u8 sStoneAt[STONE_COUNT][6] = {{11, 35, 11, 37, 2, 7}, {12, 19, 14, 19, 4, 2}, {26, 21, 26, 23, 2, 7}, {19, 32, 14, 32, 4, 2}, {28, 32, 29, 32, 4, 2}};
