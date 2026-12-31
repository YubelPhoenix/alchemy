/// @file
/// The 380 enemy formations, by formation id, and the enemies whose level
/// follows the party's.

#include "heart_campaign.h"
#include "battle_formation.h"
#include "enemy_ids.h"
#include "battle.h"

// clang-format off
const struct Formation gFormations[] = {
    {0},
    {
        .memberIds = {1},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {4},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {7},
        .minimumCounts = {2},
        .maximumCounts = {2},
    },
    {
        .memberIds = {1, 4},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 1},
    },
    {
        .layout = 2,
        .memberIds = {117, 114},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 1},
    },
    {
        .memberIds = {118},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {1, 4},
        .minimumCounts = {1, 1},
        .maximumCounts = {2, 1},
    },
    {
        .memberIds = {4, 7},
        .minimumCounts = {1, 1},
        .maximumCounts = {2, 1},
    },
    {
        .memberIds = {7, 1},
        .minimumCounts = {1, 1},
        .maximumCounts = {2, 1},
    },
    {
        .memberIds = {1, 7, 4},
        .minimumCounts = {0, 0, 1},
        .maximumCounts = {1, 1, 2},
    },
    {
        .memberIds = {10},
        .minimumCounts = {1},
        .maximumCounts = {3},
    },
    {
        .memberIds = {10, 4},
        .minimumCounts = {1},
        .maximumCounts = {2, 3},
    },
    {
        .memberIds = {10, 7},
        .minimumCounts = {1},
        .maximumCounts = {2, 3},
    },
    {
        .memberIds = {10, 1, 7, 4},
        .minimumCounts = {1},
        .maximumCounts = {2, 1, 1, 1},
    },
    {
        .memberIds = {105},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {105, 10, 1},
        .minimumCounts = {1},
        .maximumCounts = {1, 2, 2},
    },
    {
        .memberIds = {105, 4, 7},
        .minimumCounts = {1},
        .maximumCounts = {1, 2, 2},
    },
    {
        .memberIds = {105},
        .minimumCounts = {1},
        .maximumCounts = {2},
    },
    {0},
    {
        .memberIds = {2},
        .minimumCounts = {1},
        .maximumCounts = {3},
    },
    {
        .memberIds = {5, 18},
        .minimumCounts = {1, 1},
        .maximumCounts = {2, 1},
    },
    {
        .memberIds = {8, 11},
        .minimumCounts = {1, 1},
        .maximumCounts = {2, 1},
    },
    {
        .memberIds = {11, 5},
        .minimumCounts = {1, 1},
        .maximumCounts = {2, 1},
    },
    {
        .memberIds = {106},
        .minimumCounts = {1},
        .maximumCounts = {2},
    },
    {
        .memberIds = {18},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {2, 5, 8},
        .minimumCounts = {1},
        .maximumCounts = {2, 1, 1},
    },
    {
        .memberIds = {11, 106, 5},
        .minimumCounts = {0, 1},
        .maximumCounts = {1, 2, 1},
    },
    {
        .memberIds = {109},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .layout = 2,
        .memberIds = {21, 22, 22},
        .minimumCounts = {1, 1, 1},
        .maximumCounts = {1, 1, 1},
    },
    {0},
    {
        .memberIds = {14, 2, 8},
        .minimumCounts = {1},
        .maximumCounts = {1, 2, 2},
    },
    {
        .memberIds = {18, 5, 11},
        .minimumCounts = {1},
        .maximumCounts = {2, 2, 2},
    },
    {
        .memberIds = {18},
        .minimumCounts = {2},
        .maximumCounts = {3},
    },
    {
        .memberIds = {18, 14},
        .minimumCounts = {0, 1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {24},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {27},
        .minimumCounts = {1},
        .maximumCounts = {2},
    },
    {
        .memberIds = {24, 14},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 2},
    },
    {0},
    {0},
    {0},
    {0},
    {0},
    {0},
    {0},
    {0},
    {
        .memberIds = {12},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {37},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {73, 1, 4},
        .minimumCounts = {1},
        .maximumCounts = {1, 1, 1},
    },
    {0},
    {
        .memberIds = {30},
        .minimumCounts = {1},
        .maximumCounts = {2},
    },
    {
        .memberIds = {18, 24},
        .minimumCounts = {1},
        .maximumCounts = {2, 1},
    },
    {
        .memberIds = {14, 5, 18},
        .minimumCounts = {1},
        .maximumCounts = {1, 2, 1},
    },
    {
        .memberIds = {24, 5, 33},
        .minimumCounts = {0, 0, 1},
        .maximumCounts = {1, 3, 2},
    },
    {
        .memberIds = {30, 33},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {33, 30, 5},
        .minimumCounts = {1},
        .maximumCounts = {2, 2, 1},
    },
    {
        .memberIds = {18, 14},
        .minimumCounts = {1},
        .maximumCounts = {3, 2},
    },
    {
        .memberIds = {24, 14, 27},
        .minimumCounts = {1},
        .maximumCounts = {3, 2, 1},
    },
    {0},
    {
        .memberIds = {36},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {30, 33},
        .minimumCounts = {1, 1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {27, 33},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {24},
        .minimumCounts = {2},
        .maximumCounts = {3},
    },
    {
        .memberIds = {36},
        .minimumCounts = {2},
        .maximumCounts = {2},
    },
    {
        .memberIds = {24, 27},
        .minimumCounts = {1},
        .maximumCounts = {3, 3},
    },
    {
        .memberIds = {36, 33, 30},
        .minimumCounts = {1},
        .maximumCounts = {2, 2, 2},
    },
    {
        .memberIds = {39},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {0},
    {
        .memberIds = {42},
        .minimumCounts = {1},
        .maximumCounts = {2},
    },
    {
        .memberIds = {33, 30, 36},
        .minimumCounts = {0, 0, 1},
        .maximumCounts = {2, 2, 2},
    },
    {
        .memberIds = {42, 36},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {39, 30, 33},
        .minimumCounts = {1, 1, 1},
        .maximumCounts = {1, 1, 1},
    },
    {
        .memberIds = {107, 42},
        .minimumCounts = {1, 1},
        .maximumCounts = {2, 1},
    },
    {
        .memberIds = {42, 39},
        .minimumCounts = {1},
        .maximumCounts = {3, 1},
    },
    {
        .layout = 2,
        .memberIds = {45, 107, 107},
        .minimumCounts = {1},
        .maximumCounts = {2, 1, 1},
    },
    {
        .layout = 2,
        .memberIds = {45, 39, 39},
        .minimumCounts = {1},
        .maximumCounts = {1, 1, 1},
    },
    {0},
    {
        .memberIds = {12, 45},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 1},
    },
    {
        .memberIds = {48},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {39, 36, 33},
        .minimumCounts = {1, 1, 1},
        .maximumCounts = {1, 1, 1},
    },
    {
        .memberIds = {48, 12},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {45, 39},
        .minimumCounts = {1, 1},
        .maximumCounts = {2, 1},
    },
    {
        .memberIds = {45, 12},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {48, 45},
        .minimumCounts = {1},
        .maximumCounts = {3, 2},
    },
    {
        .memberIds = {48},
        .minimumCounts = {2},
        .maximumCounts = {3},
    },
    {0},
    {
        .memberIds = {45, 51},
        .minimumCounts = {1, 1},
        .maximumCounts = {2, 1},
    },
    {
        .memberIds = {12, 48},
        .minimumCounts = {2, 1},
        .maximumCounts = {3, 1},
    },
    {
        .memberIds = {51, 12},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 3},
    },
    {
        .memberIds = {51, 45},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 3},
    },
    {
        .memberIds = {51},
        .minimumCounts = {1},
        .maximumCounts = {2},
    },
    {0},
    {
        .memberIds = {12},
        .minimumCounts = {3},
        .maximumCounts = {5},
    },
    {
        .memberIds = {54, 12},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {45, 12},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {119},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {51},
        .minimumCounts = {2},
        .maximumCounts = {3},
    },
    {
        .memberIds = {119, 54},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {48},
        .minimumCounts = {2},
        .maximumCounts = {3},
    },
    {
        .memberIds = {60},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {119, 57},
        .minimumCounts = {1, 1},
        .maximumCounts = {2, 1},
    },
    {
        .memberIds = {54},
        .minimumCounts = {2},
        .maximumCounts = {3},
    },
    {
        .memberIds = {57},
        .minimumCounts = {2},
        .maximumCounts = {3},
    },
    {
        .memberIds = {60, 57},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {60},
        .minimumCounts = {2},
        .maximumCounts = {3},
    },
    {0},
    {
        .memberIds = {139},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {119},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {115},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {0},
    {0},
    {0},
    {0},
    {0},
    {0},
    {0},
    {0},
    {0},
    {0},
    {0},
    {
        .memberIds = {12},
        .minimumCounts = {3},
        .maximumCounts = {4},
    },
    {
        .memberIds = {51},
        .minimumCounts = {2},
        .maximumCounts = {3},
    },
    {
        .memberIds = {119},
        .minimumCounts = {2},
        .maximumCounts = {3},
    },
    {
        .memberIds = {63, 12},
        .minimumCounts = {1, 1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {108},
        .minimumCounts = {1},
        .maximumCounts = {2},
    },
    {
        .memberIds = {66, 63},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {24},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {25, 108},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {0},
    {
        .memberIds = {63},
        .minimumCounts = {2},
        .maximumCounts = {3},
    },
    {
        .memberIds = {63, 66},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {66, 108},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {25, 108},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {25},
        .minimumCounts = {2},
        .maximumCounts = {3},
    },
    {
        .memberIds = {28},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {28, 108},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {28, 25},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {0},
    {
        .memberIds = {69},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {70},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {0},
    {
        .memberIds = {63, 66},
        .minimumCounts = {1, 1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {69, 63},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {25, 108},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {69, 66},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {28, 108},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {28, 25},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {0},
    {
        .memberIds = {66, 25},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {13, 69},
        .minimumCounts = {1},
        .maximumCounts = {2, 1},
    },
    {
        .memberIds = {43, 25},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {13, 55},
        .minimumCounts = {1},
        .maximumCounts = {2, 1},
    },
    {
        .memberIds = {43, 13},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {55},
        .minimumCounts = {2},
        .maximumCounts = {3},
    },
    {
        .memberIds = {34},
        .minimumCounts = {2},
        .maximumCounts = {2},
    },
    {
        .memberIds = {34, 69},
        .minimumCounts = {1},
        .maximumCounts = {3, 2},
    },
    {0},
    {
        .memberIds = {122},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {123},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {0},
    {
        .memberIds = {75},
        .minimumCounts = {1},
        .maximumCounts = {2},
    },
    {
        .memberIds = {72, 34},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {75, 34},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {37, 75},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {37, 72},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {78, 72},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {78, 37},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {78},
        .minimumCounts = {2},
        .maximumCounts = {2},
    },
    {0},
    {
        .memberIds = {130},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {81},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {0},
    {0},
    {0},
    {0},
    {0},
    {0},
    {0},
    {0},
    {0},
    {
        .memberIds = {3},
        .minimumCounts = {1},
        .maximumCounts = {2},
    },
    {
        .memberIds = {37},
        .minimumCounts = {1},
        .maximumCounts = {2},
    },
    {
        .memberIds = {9},
        .minimumCounts = {1},
        .maximumCounts = {2},
    },
    {
        .memberIds = {3, 37},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {3, 9},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {19},
        .minimumCounts = {1},
        .maximumCounts = {2},
    },
    {
        .memberIds = {19, 37},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {19, 9},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {0},
    {
        .memberIds = {3, 9},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {3, 37},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {37, 9},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {52},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {19, 9},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {52, 37},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {15},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {15, 19},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {0},
    {0},
    {0},
    {0},
    {
        .memberIds = {37, 9},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {52, 9},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {52, 37},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {15, 19},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {15},
        .minimumCounts = {2},
        .maximumCounts = {2},
    },
    {
        .memberIds = {87},
        .minimumCounts = {2},
        .maximumCounts = {2},
    },
    {
        .memberIds = {40, 87},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 1},
    },
    {
        .memberIds = {40},
        .minimumCounts = {2},
        .maximumCounts = {2},
    },
    {0},
    {
        .memberIds = {56},
        .minimumCounts = {3},
        .maximumCounts = {3},
    },
    {
        .layout = 2,
        .memberIds = {120, 6},
        .minimumCounts = {1, 2},
        .maximumCounts = {1, 2},
    },
    {
        .layout = 2,
        .memberIds = {58, 56},
        .minimumCounts = {1, 2},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {113},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {0},
    {0},
    {0},
    {0},
    {0},
    {0},
    {
        .memberIds = {64},
        .minimumCounts = {1},
        .maximumCounts = {2},
    },
    {
        .memberIds = {31, 6},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {64, 6},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {31, 67},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {64, 67},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {46},
        .minimumCounts = {1},
        .maximumCounts = {2},
    },
    {
        .memberIds = {46, 64},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {46, 67},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {0},
    {
        .memberIds = {31, 67},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {64, 73},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {46, 20},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {93, 20},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {88, 64},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {93, 88},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {96},
        .minimumCounts = {1},
        .maximumCounts = {2},
    },
    {
        .memberIds = {96, 93},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {0},
    {
        .memberIds = {124},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {125},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {126},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {127},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {128},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {129},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {0},
    {0},
    {0},
    {0},
    {0},
    {0},
    {
        .memberIds = {35},
        .minimumCounts = {1},
        .maximumCounts = {2},
    },
    {
        .memberIds = {35, 38},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {71},
        .minimumCounts = {1},
        .maximumCounts = {2},
    },
    {
        .memberIds = {84},
        .minimumCounts = {1},
        .maximumCounts = {2},
    },
    {
        .memberIds = {71, 35},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {84, 35},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {71, 38},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {84},
        .minimumCounts = {2},
        .maximumCounts = {3},
    },
    {0},
    {
        .memberIds = {35, 68},
        .minimumCounts = {1},
        .maximumCounts = {2, 1},
    },
    {
        .memberIds = {84, 68},
        .minimumCounts = {1},
        .maximumCounts = {2, 1},
    },
    {
        .memberIds = {68, 35},
        .minimumCounts = {1},
        .maximumCounts = {2, 1},
    },
    {
        .memberIds = {84, 35},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {0},
    {
        .memberIds = {23},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {23},
        .minimumCounts = {3},
        .maximumCounts = {3},
    },
    {
        .memberIds = {133},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {0},
    {
        .memberIds = {76, 35},
        .minimumCounts = {1},
        .maximumCounts = {1, 1},
    },
    {
        .memberIds = {38, 84},
        .minimumCounts = {1},
        .maximumCounts = {1, 1},
    },
    {
        .memberIds = {71, 35},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {71, 38},
        .minimumCounts = {1},
        .maximumCounts = {2, 1},
    },
    {
        .memberIds = {84, 68},
        .minimumCounts = {1},
        .maximumCounts = {2, 1},
    },
    {
        .memberIds = {76, 68},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {76},
        .minimumCounts = {1},
        .maximumCounts = {3},
    },
    {
        .memberIds = {41},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {0},
    {
        .memberIds = {74, 84},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {131, 68},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {41},
        .minimumCounts = {2},
        .maximumCounts = {2},
    },
    {
        .memberIds = {82},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {59, 76},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {99},
        .minimumCounts = {1},
        .maximumCounts = {3},
    },
    {
        .memberIds = {99, 74},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {59, 131},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {82, 68},
        .minimumCounts = {1},
        .maximumCounts = {2, 1},
    },
    {0},
    {
        .memberIds = {136},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {137},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {138},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {0},
    {
        .layout = 2,
        .memberIds = {86, 58},
        .minimumCounts = {1, 2},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {53, 61},
        .minimumCounts = {2, 1},
        .maximumCounts = {2, 1},
    },
    {
        .layout = 2,
        .memberIds = {17, 49},
        .minimumCounts = {1, 2},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {90},
        .minimumCounts = {2},
        .maximumCounts = {2},
    },
    {0},
    {
        .layout = 2,
        .memberIds = {121, 59, 99},
        .minimumCounts = {1, 1, 2},
        .maximumCounts = {1, 1, 2},
    },
    {
        .memberIds = {102},
        .minimumCounts = {2},
        .maximumCounts = {2},
    },
    {
        .memberIds = {79},
        .minimumCounts = {2},
        .maximumCounts = {2},
    },
    {0},
    {
        .layout = 2,
        .memberIds = {134, 80},
        .minimumCounts = {1, 2},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {97},
        .minimumCounts = {2},
        .maximumCounts = {2},
    },
    {
        .memberIds = {141},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {0},
    {0},
    {0},
    {0},
    {0},
    {0},
    {0},
    {
        .memberIds = {50, 16},
        .minimumCounts = {1},
        .maximumCounts = {1, 1},
    },
    {
        .memberIds = {16, 47},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {94, 85},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {65, 94},
        .minimumCounts = {1},
        .maximumCounts = {2, 1},
    },
    {
        .memberIds = {62, 16},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {47, 50},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {85, 65},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {62, 94},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {0},
    {
        .memberIds = {16, 62},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {94, 16},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {47, 94},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {62, 85},
        .minimumCounts = {2},
        .maximumCounts = {2, 1},
    },
    {
        .memberIds = {62, 94, 16},
        .minimumCounts = {1, 1, 1},
        .maximumCounts = {1, 1, 1},
    },
    {0},
    {0},
    {0},
    {0},
    {
        .memberIds = {47, 32},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {26, 29},
        .minimumCounts = {1},
        .maximumCounts = {2, 2},
    },
    {
        .memberIds = {77, 91},
        .minimumCounts = {1},
        .maximumCounts = {2, 1},
    },
    {
        .memberIds = {89, 62},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {91, 83},
        .minimumCounts = {1},
        .maximumCounts = {1, 1},
    },
    {
        .memberIds = {83, 29},
        .minimumCounts = {1},
        .maximumCounts = {1, 3},
    },
    {
        .memberIds = {103, 89},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {103, 83},
        .minimumCounts = {1},
        .maximumCounts = {1, 1},
    },
    {0},
    {
        .memberIds = {91, 95},
        .minimumCounts = {1},
        .maximumCounts = {2, 1},
    },
    {
        .memberIds = {83, 26},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {103, 98},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {44, 29},
        .minimumCounts = {1},
        .maximumCounts = {2, 3},
    },
    {
        .memberIds = {100, 80},
        .minimumCounts = {1},
        .maximumCounts = {2, 1},
    },
    {
        .memberIds = {95, 100},
        .minimumCounts = {1},
        .maximumCounts = {1, 4},
    },
    {
        .memberIds = {98, 89},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {
        .memberIds = {80, 103},
        .minimumCounts = {1},
        .maximumCounts = {1, 2},
    },
    {0},
    {
        .layout = 2,
        .memberIds = {118, 116},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 1},
    },
    {
        .memberIds = {140},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {0},
    {0},
    {
        .memberIds = {142},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {143},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {144},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {145},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {146},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {147},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {148},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {149},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {0},
    {0},
    {
        .memberIds = {150},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {151},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {152},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {0},
    {0},
    {
        .memberIds = {153},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {154},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {155},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {156},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {0},
    {0},
    {
        .memberIds = {157},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {158},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {159},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {0},
    {0},
    {
        .memberIds = {160},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {161},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {162},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    {
        .memberIds = {163},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // Mia's first interlude near Imil: three hired thieves.
    {
        .memberIds = {110, 112},
        .minimumCounts = {2, 1},
        .maximumCounts = {2, 1},
    },
    // Mia's first interlude near Imil: the Thief Chief and a hired thief.
    {
        .memberIds = {111, 110},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 1},
    },
    // Mia alone against Menardi on the Mercury Lighthouse.
    {
        .memberIds = {132},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // Isaac alone against Mia on the Mercury Lighthouse.
    {
        .memberIds = {135},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // Kegare, the Mia-mimicking Water Adept, in Tolbi.
    {
        .memberIds = {104},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // Heart (Chalice), in Kolima.
    {
        .memberIds = {101},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // Ash Jenna, the optional super boss in Vale.
    {
        .memberIds = {92},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // Ash Jenna, at Suhalla Gate.
    {
        .memberIds = {0},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // "???", the Jupiter commander in Vale.
    {
        .memberIds = {164},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // Umbral Rift: "???" at full strength with Heart at her side.
    {
        .memberIds = {152, 165},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 1},
    },
    // 390, Umbral Rift: the Vengeful Wraith (Dark Dawn's Karis), alone.
    {
        .memberIds = {166},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // 391: Menardi Atropos alone, independent of all existing encounters.
    {
        .memberIds = {167},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // 392: Aja alone, diagnostic only; not assigned to a scene or zone.
    {
        .memberIds = {ENEMY_ROW_AJA},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // 393: Suhalla campaign Heart; keep original formation 385 unchanged.
    {
        .memberIds = {ENEMY_ROW_HEART_CAMPAIGN},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // 394: Lalivero campaign Kegare, original formation 384 preserved.
    {
        .memberIds = {ENEMY_ROW_KEGARE_CAMPAIGN},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // 395: road to Babi campaign solo test; original formation 388 retained.
    {
        .memberIds = {ENEMY_ROW_MYSTERY_CAMPAIGN},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // 396: Rift Golem, the Survey Cavern sanctuary guardian.
    {
        .memberIds = {ENEMY_ROW_SURVEY_GOLEM},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // 397: Ash Jenna's barricade hirelings. Existing early-game records.
    {
        .memberIds = {111, 112},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 1},
    },
    // 398: a Living Statue and a Calamar, guarding the Lifting Gem.
    {
        .memberIds = {122, 55},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 1},
    },
    // 399: desert scavengers guarding the exposed trail (scripted only).
    {
        .memberIds = {130, 37},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 1},
    },
    // 400: the three drivers of Bilibin's robbed cart, in Goma Cave.
    {
        .memberIds = {ENEMY_ROW_CART_DRIVER, ENEMY_ROW_OLD_DRIVER},
        .minimumCounts = {2, 1},
        .maximumCounts = {2, 1},
    },
    // 401: a Cave Troll and two Calamar in the Survey Cavern alcove.
    {
        .memberIds = {40, 55},
        .minimumCounts = {1, 2},
        .maximumCounts = {1, 2},
    },
    // 402: fixed Gnome pair and Mauler for Tret's weakened roots.
    {
        .memberIds = {45, 51},
        .minimumCounts = {2, 1},
        .maximumCounts = {2, 1},
    },
    // 403: third water beast with a Calamar in the flooded gallery.
    {
        .memberIds = {122, 55},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 1},
    },
    // 404: Dune Sentinel, preview-only solo encounter.
    {
        .memberIds = {ENEMY_ROW_DUNE_SENTINEL},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // 405: Ossuary guardian, Lich with independent defensive/disruptive escorts.
    {
        .memberIds = {17, ENEMY_ROW_OSSUARY_GHOST_GUARD, ENEMY_ROW_OSSUARY_GHOST_MAGE},
        .minimumCounts = {1, 1, 1},
        .maximumCounts = {1, 1, 1},
    },
    // 406: SPARE_406, explicit encounter only.
    {
        .memberIds = {ENEMY_ROW_CART_DRIVER, ENEMY_ROW_OLD_DRIVER},
        .minimumCounts = {2, 1},
        .maximumCounts = {2, 1},
    },
    // 407: SPARE_407, explicit encounter only.
    {
        .memberIds = {ENEMY_ROW_CART_DRIVER, ENEMY_ROW_OLD_DRIVER},
        .minimumCounts = {1, 2},
        .maximumCounts = {1, 2},
    },
    // 408: SPARE_WARDEN, explicit encounter only.
    {
        .memberIds = {ENEMY_ROW_ROOT_WARDEN},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // 409: OBSERVATORY_GUARDIAN, explicit encounter only.
    {
        .memberIds = {ENEMY_ROW_LENS_SENTINEL},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // 410: FORBIDDEN_SANCTUM_GUARDIAN, explicit encounter only.
    {
        .memberIds = {ENEMY_ROW_RITE_WARDEN},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // 411: Aja's hired relief-route thieves; employer unconfirmed to Isaac.
    {
        .memberIds = {ENEMY_ROW_ALTIN_HIRED_THIEF, ENEMY_ROW_ALTIN_THIEF_CHIEF},
        .minimumCounts = {2, 1},
        .maximumCounts = {2, 1},
    },
    // 412: Mercury: Cuttle and two Oozes; fixed low-floor group
    {
        .memberIds = {54, 12},
        .minimumCounts = {1, 2},
        .maximumCounts = {1, 2},
    },
    // 413: Mercury: Siren, Spirit, Lizard Man; mixed upper-floor group
    {
        .memberIds = {60, 108, 119},
        .minimumCounts = {1, 1, 1},
        .maximumCounts = {1, 1, 1},
    },
    // 414: Venus: Skull Warrior, Ice Gargoyle, Willowisp; mixed ward group
    {
        .memberIds = {26, 89, 29},
        .minimumCounts = {1, 1, 1},
        .maximumCounts = {1, 1, 1},
    },
    // 415: Venus: Grand Golem, Recluse, Boulder Beast; upper-floor group
    {
        .memberIds = {95, 44, 100},
        .minimumCounts = {1, 1, 1},
        .maximumCounts = {1, 1, 1},
    },
    // 416: Tret's branches: a Gnome and two Wild Mushrooms.
    {
        .memberIds = {45, 8},
        .minimumCounts = {1, 2},
        .maximumCounts = {1, 2},
    },
    // 417: Fuchin's cave: Death Head and two Spirits.
    {
        .memberIds = {28, 108},
        .minimumCounts = {1, 2},
        .maximumCounts = {1, 2},
    },
    // 418: Nythera receiver sentinel. Early-game optional guardian.
    {
        .memberIds = {ENEMY_ROW_NYTHERA_SENTINEL},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // 419: Forgotten Gaol: Fiendish Ghoul and Ghost Mage, central lock defense.
    {
        .memberIds = {49, 15},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 1},
    },
    // 420: Xian Aja rematch (scripted only).
    {
        .memberIds = {ENEMY_ROW_AJA_XIAN},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // 421 is empty and free (the watched duel of Ash Jenna and Heart was retired before it was ever in the game).
    // 422: mandatory Mogall Kegare (scripted only).
    [FORMATION_KEGARE_MOGALL] = {
        .memberIds = {ENEMY_ROW_KEGARE_MOGALL},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    [FORMATION_ASH_JENNA_BILIBIN] = {
        .memberIds = {ENEMY_ROW_ASH_JENNA_BILIBIN},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // 424: mandatory pre-Karagol Aja.
    [FORMATION_AJA_KALAY] = {
        .memberIds = {ENEMY_ROW_AJA_KALAY},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    [FORMATION_KEGARE_ALTIN] = {
        .memberIds = {ENEMY_ROW_KEGARE_ALTIN},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    [FORMATION_HEART_GONDOWAN] = {
        .memberIds = {ENEMY_ROW_HEART_GONDOWAN},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // 427: the Sunken Aqueduct's guardian (scripted only, once).
    [FORMATION_CISTERN_BEAST] = {
        .layout = 2, // as written, not shuffled: the first stands in the middle
        .memberIds = {ENEMY_ROW_CISTERN_BEAST, 56},
        .minimumCounts = {1, 2},
        .maximumCounts = {1, 2},
    },
    // 428: the playable prologue (scripted only).
    [FORMATION_ANOTHER_VALE] = {
        .memberIds = {ENEMY_ROW_WISE_ONE},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // 429: Royal Sentinel, scripted Sepulcher trial only.
    [FORMATION_ROYAL_SENTINEL] = {
        .layout = 2, // as written, not shuffled: the first stands in the middle
        .memberIds = {ENEMY_ROW_ROYAL_SENTINEL, ENEMY_ROW_NERETH_CROWN_ARMOR},
        .minimumCounts = {1, 2},
        .maximumCounts = {1, 2},
    },
    // 430: Jezera, scripted Nythera duel only.
    [FORMATION_JEZERA] = {
        .memberIds = {ENEMY_ROW_JEZERA},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // 431: Captain Rusk, scripted in the Forgotten Gaol only.
    [FORMATION_GAOL_CAPTAIN] = {
        .layout = 2, // as written, not shuffled: the first stands in the middle
        .memberIds = {ENEMY_ROW_GAOL_CAPTAIN, ENEMY_ROW_GAOL_GUARD},
        .minimumCounts = {1, 2},
        .maximumCounts = {1, 2},
    },
    // 432 to 437: Nereth
    [FORMATION_NERETH_WOLVES] = {
        .memberIds = {ENEMY_ROW_NERETH_WOLF},
        .minimumCounts = {3},
        .maximumCounts = {4},
    },
    [FORMATION_NERETH_WYVERN] = {
        .memberIds = {ENEMY_ROW_NERETH_WYVERN},
        .minimumCounts = {2},
        .maximumCounts = {2},
    },
    [FORMATION_NERETH_LITTLE_DEATHS] = {
        .memberIds = {ENEMY_ROW_NERETH_LITTLE_DEATH},
        .minimumCounts = {3},
        .maximumCounts = {3},
    },
    [FORMATION_NERETH_SOUL_ARMY] = {
        .memberIds = {ENEMY_ROW_NERETH_SOUL_ARMY},
        .minimumCounts = {3},
        .maximumCounts = {3},
    },
    [FORMATION_NERETH_ARMOR_ESCORT] = {
        .memberIds = {ENEMY_ROW_NERETH_CROWN_ARMOR, ENEMY_ROW_NERETH_SOUL_ARMY},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 2},
    },
    [FORMATION_NERETH_ARMOR_HAUNTED] = {
        .memberIds = {ENEMY_ROW_NERETH_CROWN_ARMOR, ENEMY_ROW_NERETH_LITTLE_DEATH},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 2},
    },
    // 438: Veyra, not started by any scene yet.
    [FORMATION_SWORDSWOMAN] = {
        .memberIds = {ENEMY_ROW_SWORDSWOMAN},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    // 439 to 441: Nereth again
    [FORMATION_NERETH_RAPTORS] = {
        .memberIds = {ENEMY_ROW_NERETH_RAPTOR},
        .minimumCounts = {2},
        .maximumCounts = {3},
    },
    [FORMATION_NERETH_HEADSMAN] = {
        .memberIds = {ENEMY_ROW_NERETH_HEADSMAN, ENEMY_ROW_NERETH_SOUL_ARMY},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 2},
    },
    [FORMATION_NERETH_HEADSMAN_PACK] = {
        .memberIds = {ENEMY_ROW_NERETH_HEADSMAN, ENEMY_ROW_NERETH_WOLF},
        .minimumCounts = {1, 2},
        .maximumCounts = {1, 2},
    },
    // 442 to 445: Nereth's sea
    [FORMATION_NERETH_WRECKERS] = {
        .memberIds = {ENEMY_ROW_NERETH_WRECKER},
        .minimumCounts = {2},
        .maximumCounts = {3},
    },
    [FORMATION_NERETH_REEFBACK] = {
        .layout = 2, // as written, not shuffled: the first stands in the middle
        .memberIds = {ENEMY_ROW_NERETH_REEFBACK, ENEMY_ROW_NERETH_LAMP_JELLY},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 2},
    },
    [FORMATION_NERETH_LAMP_JELLIES] = {
        .memberIds = {ENEMY_ROW_NERETH_LAMP_JELLY},
        .minimumCounts = {3},
        .maximumCounts = {4},
    },
    [FORMATION_NERETH_WRECKER_LIGHTS] = {
        .memberIds = {ENEMY_ROW_NERETH_WRECKER, ENEMY_ROW_NERETH_LAMP_JELLY},
        .minimumCounts = {1, 2},
        .maximumCounts = {1, 2},
    },
    [FORMATION_CORVUS] = {
        .layout = 2, // as written, not shuffled: the first stands in the middle
        .memberIds = {ENEMY_ROW_CORVUS, ENEMY_ROW_SALT_WARDEN},
        .minimumCounts = {1, 2},
        .maximumCounts = {1, 2},
    },
    [FORMATION_SALTMAW] = {
        .layout = 2, // as written, not shuffled: the first stands in the middle
        .memberIds = {ENEMY_ROW_SALTMAW, ENEMY_ROW_SALT_LOUSE},
        .minimumCounts = {1, 2},
        .maximumCounts = {1, 2},
    },
    [FORMATION_NERETH_SALT_LICE] = {
        .memberIds = {ENEMY_ROW_SALT_LOUSE},
        .minimumCounts = {2},
        .maximumCounts = {4},
    },
    [FORMATION_NERETH_SALT_LOUSE_LIGHTS] = {
        .memberIds = {ENEMY_ROW_SALT_LOUSE, ENEMY_ROW_NERETH_LAMP_JELLY},
        .minimumCounts = {1, 2},
        .maximumCounts = {2, 2},
    },
    [FORMATION_OSSUARY_WAKED] = {
        .memberIds = {ENEMY_ROW_OSSUARY_GHOST_GUARD, ENEMY_ROW_OSSUARY_GHOST_MAGE},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 1},
    },
    [FORMATION_DRESK] = {
        .layout = 2, // as written, not shuffled: the first stands in the middle
        .memberIds = {ENEMY_ROW_DRESK, ENEMY_ROW_DRILL_KEEPER},
        .minimumCounts = {1, 2},
        .maximumCounts = {1, 2},
    },
    [FORMATION_STRAY_WOLVES] = {
        .memberIds = {ENEMY_ROW_STRAY_WOLF},
        .minimumCounts = {3},
        .maximumCounts = {3},
    },
    [FORMATION_LAMP_MOTH] = {
        .layout = 2, // as written, not shuffled: the first stands in the middle
        .memberIds = {ENEMY_ROW_LAMP_MOTH, ENEMY_ROW_SOOT_MOTH},
        .minimumCounts = {1, 2},
        .maximumCounts = {1, 2},
    },
    [FORMATION_NERETH_SOOT_MOTHS] = {
        .memberIds = {ENEMY_ROW_SOOT_MOTH},
        .minimumCounts = {2},
        .maximumCounts = {4},
    },
    [FORMATION_NERETH_SOOT_MOTH_DEATHS] = {
        .memberIds = {ENEMY_ROW_SOOT_MOTH, ENEMY_ROW_NERETH_LITTLE_DEATH},
        .minimumCounts = {2, 1},
        .maximumCounts = {2, 2},
    },
    [FORMATION_LETHE] = {
        .memberIds = {ENEMY_ROW_LETHE},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    [FORMATION_NEMESIS] = {
        .memberIds = {ENEMY_ROW_NEMESIS},
        .minimumCounts = {1},
        .maximumCounts = {1},
    },
    [FORMATION_LETHE_NEMESIS] = {
        .layout = 2, // as written, not shuffled: the first stands in the middle
        .memberIds = {ENEMY_ROW_NEMESIS, ENEMY_ROW_LETHE},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 1},
    },
    [FORMATION_NEMESIS_ACHLYS] = {
        .layout = 2, // as written, not shuffled: the first stands in the middle
        .memberIds = {ENEMY_ROW_NEMESIS, ENEMY_ROW_ACHLYS},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 1},
    },
    [FORMATION_VAELEN_ACHLYS] = {
        .layout = 2, // as written, not shuffled: the first stands in the middle
        .memberIds = {ENEMY_ROW_VAELEN, ENEMY_ROW_ACHLYS},
        .minimumCounts = {1, 1},
        .maximumCounts = {1, 1},
    },
    [FORMATION_KINGS_SOLDIERS] = {
        .memberIds = {ENEMY_ROW_KINGS_SOLDIER},
        .minimumCounts = {3},
        .maximumCounts = {3},
    },
    [FORMATION_MAKARIA] = {.layout = 2, .memberIds = {ENEMY_ROW_MAKARIA}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_KERES] = {.layout = 2, .memberIds = {ENEMY_ROW_KERES}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_MELINOE] = {.layout = 2, .memberIds = {ENEMY_ROW_MELINOE}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_ALECTO] = {.layout = 2, .memberIds = {ENEMY_ROW_ALECTO}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_KERES_MELINOE] = {.layout = 2, .memberIds = {ENEMY_ROW_KERES, ENEMY_ROW_MELINOE}, .minimumCounts = {1, 1}, .maximumCounts = {1, 1}},
    [FORMATION_MAKARIA_ALECTO] = {.layout = 2, .memberIds = {ENEMY_ROW_MAKARIA, ENEMY_ROW_ALECTO}, .minimumCounts = {1, 1}, .maximumCounts = {1, 1}},
    /* The Crucible's own: Maelis, Vaelen and Achlys, each alone. */
    [462] = {.layout = 2, .memberIds = {208}, .minimumCounts = {1}, .maximumCounts = {1}},
    [463] = {.layout = 2, .memberIds = {209}, .minimumCounts = {1}, .maximumCounts = {1}},
    [464] = {.layout = 2, .memberIds = {217}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_UNDERTOW] = {.memberIds = {ENEMY_ROW_UNDERTOW, ENEMY_ROW_DRAIN_URCHIN}, .minimumCounts = {1, 2}, .maximumCounts = {1, 2}},
    [FORMATION_DRAIN_URCHINS] = {.memberIds = {ENEMY_ROW_DRAIN_URCHIN}, .minimumCounts = {3}, .maximumCounts = {4}},
    [FORMATION_SLUICE_CRAB_SNAILS] = {.memberIds = {ENEMY_ROW_SLUICE_CRAB, ENEMY_ROW_PIPE_SNAIL}, .minimumCounts = {1, 2}, .maximumCounts = {1, 2}},
    [FORMATION_DRAIN_SNAIL_URCHINS] = {.memberIds = {ENEMY_ROW_PIPE_SNAIL, ENEMY_ROW_DRAIN_URCHIN}, .minimumCounts = {1, 2}, .maximumCounts = {1, 3}},
    [FORMATION_SLUICE_CRABS] = {.memberIds = {ENEMY_ROW_SLUICE_CRAB, ENEMY_ROW_PIPE_SNAIL}, .minimumCounts = {2, 1}, .maximumCounts = {2, 1}},
    [FORMATION_WHEELBACK] = {.memberIds = {ENEMY_ROW_WHEELBACK}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_CLIFF_APES] = {.memberIds = {ENEMY_ROW_CLIFF_APE}, .minimumCounts = {2}, .maximumCounts = {3}},
    [FORMATION_TRUNK_APE] = {.memberIds = {ENEMY_ROW_FROST_TRUNK, ENEMY_ROW_CLIFF_APE}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_FROST_TRUNKS] = {.memberIds = {ENEMY_ROW_FROST_TRUNK}, .minimumCounts = {2}, .maximumCounts = {2}},
    [FORMATION_APE_HERONS] = {.memberIds = {ENEMY_ROW_CLIFF_APE, ENEMY_ROW_NERETH_RAPTOR}, .minimumCounts = {1, 2}, .maximumCounts = {1, 2}},
    [FORMATION_SNOW_JACKALS] = {.memberIds = {ENEMY_ROW_SNOW_JACKAL}, .minimumCounts = {3}, .maximumCounts = {3}},
    [FORMATION_VULTURE_JACKALS] = {.memberIds = {ENEMY_ROW_RIME_VULTURE, ENEMY_ROW_SNOW_JACKAL}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_RIME_VULTURES] = {.memberIds = {ENEMY_ROW_RIME_VULTURE}, .minimumCounts = {2}, .maximumCounts = {2}},
    [FORMATION_THICKET_IMPS] = {.memberIds = {ENEMY_ROW_THICKET_IMP}, .minimumCounts = {3}, .maximumCounts = {3}},
    [FORMATION_TRUNK_IMPS] = {.memberIds = {ENEMY_ROW_FROST_TRUNK, ENEMY_ROW_THICKET_IMP}, .minimumCounts = {1, 2}, .maximumCounts = {1, 2}},
    [FORMATION_CHOIR_KNIGHTS] = {.memberIds = {ENEMY_ROW_CHOIR_KNIGHT}, .minimumCounts = {2}, .maximumCounts = {2}},
    [FORMATION_KNIGHT_DEATHS] = {.memberIds = {ENEMY_ROW_CHOIR_KNIGHT, ENEMY_ROW_NERETH_LITTLE_DEATH}, .minimumCounts = {1, 2}, .maximumCounts = {1, 2}},
    [FORMATION_SLAG_SCORPIONS] = {.memberIds = {ENEMY_ROW_SLAG_SCORPION}, .minimumCounts = {2}, .maximumCounts = {3}},
    [FORMATION_STOKER_SCORPION] = {.memberIds = {ENEMY_ROW_STOKER, ENEMY_ROW_SLAG_SCORPION}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_STOKERS] = {.memberIds = {ENEMY_ROW_STOKER}, .minimumCounts = {2}, .maximumCounts = {2}},
    [FORMATION_NERETH_WOLF_RAPTORS] = {.memberIds = {ENEMY_ROW_NERETH_WOLF, ENEMY_ROW_NERETH_RAPTOR}, .minimumCounts = {1, 1}, .maximumCounts = {2, 1}},
    [FORMATION_NERETH_WYVERN_WOLVES] = {.memberIds = {ENEMY_ROW_NERETH_WYVERN, ENEMY_ROW_NERETH_WOLF}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_NERETH_HEADSMAN_WOLVES] = {.memberIds = {ENEMY_ROW_NERETH_HEADSMAN, ENEMY_ROW_NERETH_WOLF}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_NERETH_SOUL_DEATHS] = {.memberIds = {ENEMY_ROW_NERETH_SOUL_ARMY, ENEMY_ROW_NERETH_LITTLE_DEATH}, .minimumCounts = {1, 1}, .maximumCounts = {2, 1}},
    [FORMATION_NERETH_HEADSMAN_SOULS] = {.memberIds = {ENEMY_ROW_NERETH_HEADSMAN, ENEMY_ROW_NERETH_SOUL_ARMY}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_NERETH_ARMOR_SOUL_DEATH] = {.memberIds = {ENEMY_ROW_NERETH_CROWN_ARMOR, ENEMY_ROW_NERETH_SOUL_ARMY, ENEMY_ROW_NERETH_LITTLE_DEATH}, .minimumCounts = {1, 1, 1}, .maximumCounts = {1, 1, 1}},
    [FORMATION_NERETH_REEFBACK_LIGHTS] = {.memberIds = {ENEMY_ROW_NERETH_REEFBACK, ENEMY_ROW_NERETH_LAMP_JELLY}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_NERETH_WYVERN_WRECKER] = {.memberIds = {ENEMY_ROW_NERETH_WYVERN, ENEMY_ROW_NERETH_WRECKER}, .minimumCounts = {1, 1}, .maximumCounts = {1, 1}},
    [FORMATION_NERETH_DEATH_LIGHTS] = {.memberIds = {ENEMY_ROW_NERETH_LITTLE_DEATH, ENEMY_ROW_NERETH_LAMP_JELLY}, .minimumCounts = {1, 1}, .maximumCounts = {2, 1}},
    [FORMATION_NERETH_WRECKER_DEATH] = {.memberIds = {ENEMY_ROW_NERETH_WRECKER, ENEMY_ROW_NERETH_LITTLE_DEATH}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_NERETH_LICE_DEATH] = {.memberIds = {ENEMY_ROW_SALT_LOUSE, ENEMY_ROW_NERETH_LITTLE_DEATH}, .minimumCounts = {1, 1}, .maximumCounts = {2, 1}},
    [FORMATION_NERETH_LICE_SOUL] = {.memberIds = {ENEMY_ROW_SALT_LOUSE, ENEMY_ROW_NERETH_SOUL_ARMY}, .minimumCounts = {1, 1}, .maximumCounts = {2, 1}},
    [FORMATION_NERETH_LOUSE_SOUL_LIGHT] = {.memberIds = {ENEMY_ROW_SALT_LOUSE, ENEMY_ROW_NERETH_SOUL_ARMY, ENEMY_ROW_NERETH_LAMP_JELLY}, .minimumCounts = {1, 1, 1}, .maximumCounts = {1, 1, 1}},
    [FORMATION_NERETH_MOTH_RAPTORS] = {.memberIds = {ENEMY_ROW_SOOT_MOTH, ENEMY_ROW_NERETH_RAPTOR}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_NERETH_WYVERN_MOTH] = {.memberIds = {ENEMY_ROW_NERETH_WYVERN, ENEMY_ROW_SOOT_MOTH}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_NERETH_MOTH_SOUL_DEATH] = {.memberIds = {ENEMY_ROW_SOOT_MOTH, ENEMY_ROW_NERETH_SOUL_ARMY, ENEMY_ROW_NERETH_LITTLE_DEATH}, .minimumCounts = {1, 1, 1}, .maximumCounts = {1, 1, 1}},
    [FORMATION_NERETH_HEADSMAN_MOTHS] = {.memberIds = {ENEMY_ROW_NERETH_HEADSMAN, ENEMY_ROW_SOOT_MOTH}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_CRAB_URCHINS] = {.memberIds = {ENEMY_ROW_SLUICE_CRAB, ENEMY_ROW_DRAIN_URCHIN}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_CRAB_SNAIL_URCHIN] = {.memberIds = {ENEMY_ROW_SLUICE_CRAB, ENEMY_ROW_PIPE_SNAIL, ENEMY_ROW_DRAIN_URCHIN}, .minimumCounts = {1, 1, 1}, .maximumCounts = {1, 1, 1}},
    [FORMATION_URCHIN_LIGHTS] = {.memberIds = {ENEMY_ROW_DRAIN_URCHIN, ENEMY_ROW_NERETH_LAMP_JELLY}, .minimumCounts = {2, 1}, .maximumCounts = {2, 1}},
    [FORMATION_SNAIL_LIGHTS] = {.memberIds = {ENEMY_ROW_PIPE_SNAIL, ENEMY_ROW_NERETH_LAMP_JELLY}, .minimumCounts = {1, 1}, .maximumCounts = {2, 1}},
    [FORMATION_HERON_LIGHTS] = {.memberIds = {ENEMY_ROW_FALLS_HERON, ENEMY_ROW_NERETH_LAMP_JELLY}, .minimumCounts = {1, 1}, .maximumCounts = {2, 1}},
    [FORMATION_MAW_HERON_LIGHT] = {.memberIds = {ENEMY_ROW_GROTTO_MAW, ENEMY_ROW_FALLS_HERON, ENEMY_ROW_NERETH_LAMP_JELLY}, .minimumCounts = {1, 1, 1}, .maximumCounts = {1, 1, 1}},
    [FORMATION_WRECKER_HERONS] = {.memberIds = {ENEMY_ROW_NERETH_WRECKER, ENEMY_ROW_FALLS_HERON}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_MAW_URCHINS] = {.memberIds = {ENEMY_ROW_GROTTO_MAW, ENEMY_ROW_DRAIN_URCHIN}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_TRUNK_RAPTORS] = {.memberIds = {ENEMY_ROW_FROST_TRUNK, ENEMY_ROW_NERETH_RAPTOR}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_WYVERN_APE] = {.memberIds = {ENEMY_ROW_NERETH_WYVERN, ENEMY_ROW_CLIFF_APE}, .minimumCounts = {1, 1}, .maximumCounts = {1, 1}},
    [FORMATION_APE_JACKALS] = {.memberIds = {ENEMY_ROW_CLIFF_APE, ENEMY_ROW_SNOW_JACKAL}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_APE_TRUNK_RAPTOR] = {.memberIds = {ENEMY_ROW_CLIFF_APE, ENEMY_ROW_FROST_TRUNK, ENEMY_ROW_NERETH_RAPTOR}, .minimumCounts = {1, 1, 1}, .maximumCounts = {1, 1, 1}},
    [FORMATION_JACKAL_WOLVES] = {.memberIds = {ENEMY_ROW_SNOW_JACKAL, ENEMY_ROW_NERETH_WOLF}, .minimumCounts = {1, 1}, .maximumCounts = {2, 1}},
    [FORMATION_VULTURE_RAPTORS] = {.memberIds = {ENEMY_ROW_RIME_VULTURE, ENEMY_ROW_NERETH_RAPTOR}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_HEADSMAN_JACKALS] = {.memberIds = {ENEMY_ROW_NERETH_HEADSMAN, ENEMY_ROW_SNOW_JACKAL}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_IMP_JACKALS] = {.memberIds = {ENEMY_ROW_THICKET_IMP, ENEMY_ROW_SNOW_JACKAL}, .minimumCounts = {1, 1}, .maximumCounts = {2, 1}},
    [FORMATION_VULTURE_IMPS] = {.memberIds = {ENEMY_ROW_RIME_VULTURE, ENEMY_ROW_THICKET_IMP}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_APE_IMPS] = {.memberIds = {ENEMY_ROW_CLIFF_APE, ENEMY_ROW_THICKET_IMP}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_TRUNK_DEATHS] = {.memberIds = {ENEMY_ROW_FROST_TRUNK, ENEMY_ROW_NERETH_LITTLE_DEATH}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_TRUNK_IMP_JACKAL] = {.memberIds = {ENEMY_ROW_FROST_TRUNK, ENEMY_ROW_THICKET_IMP, ENEMY_ROW_SNOW_JACKAL}, .minimumCounts = {1, 1, 1}, .maximumCounts = {1, 1, 1}},
    [FORMATION_KNIGHT_SOULS] = {.memberIds = {ENEMY_ROW_CHOIR_KNIGHT, ENEMY_ROW_NERETH_SOUL_ARMY}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_KNIGHT_ARMOR] = {.memberIds = {ENEMY_ROW_CHOIR_KNIGHT, ENEMY_ROW_NERETH_CROWN_ARMOR}, .minimumCounts = {1, 1}, .maximumCounts = {1, 1}},
    [FORMATION_KNIGHT_MOTHS] = {.memberIds = {ENEMY_ROW_CHOIR_KNIGHT, ENEMY_ROW_SOOT_MOTH}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_KNIGHT_SOUL_DEATH] = {.memberIds = {ENEMY_ROW_CHOIR_KNIGHT, ENEMY_ROW_NERETH_SOUL_ARMY, ENEMY_ROW_NERETH_LITTLE_DEATH}, .minimumCounts = {1, 1, 1}, .maximumCounts = {1, 1, 1}},
    [FORMATION_SCORPION_MOTHS] = {.memberIds = {ENEMY_ROW_SLAG_SCORPION, ENEMY_ROW_SOOT_MOTH}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_STOKER_MOTHS] = {.memberIds = {ENEMY_ROW_STOKER, ENEMY_ROW_SOOT_MOTH}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_KNIGHT_SCORPIONS] = {.memberIds = {ENEMY_ROW_CHOIR_KNIGHT, ENEMY_ROW_SLAG_SCORPION}, .minimumCounts = {1, 1}, .maximumCounts = {1, 1}},
    [FORMATION_STOKER_SCORPION_MOTH] = {.memberIds = {ENEMY_ROW_STOKER, ENEMY_ROW_SLAG_SCORPION, ENEMY_ROW_SOOT_MOTH}, .minimumCounts = {1, 1, 1}, .maximumCounts = {1, 1, 1}},
    [FORMATION_SANCTUM_FIEND_KEEPERS] = {.memberIds = {ENEMY_ROW_SANCTUM_FIEND, ENEMY_ROW_RITE_KEEPER}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_RITE_KEEPERS] = {.memberIds = {ENEMY_ROW_RITE_KEEPER}, .minimumCounts = {3}, .maximumCounts = {5}},
    [FORMATION_SANCTUM_FIENDS] = {.memberIds = {ENEMY_ROW_SANCTUM_FIEND}, .minimumCounts = {2}, .maximumCounts = {2}},
    [FORMATION_DUST_SCORPIONS] = {.memberIds = {ENEMY_ROW_DUST_SCORPION}, .minimumCounts = {3}, .maximumCounts = {5}},
    [FORMATION_HAWK_SCORPIONS] = {.memberIds = {ENEMY_ROW_SUNDIAL_HAWK, ENEMY_ROW_DUST_SCORPION}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_SUNDIAL_HAWKS] = {.memberIds = {ENEMY_ROW_SUNDIAL_HAWK}, .minimumCounts = {2}, .maximumCounts = {2}},
    [FORMATION_LONGLEGS] = {.memberIds = {ENEMY_ROW_LONGLEGS}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_OLD_BRIAR] = {.memberIds = {ENEMY_ROW_OLD_BRIAR}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_GRUMM] = {.memberIds = {ENEMY_ROW_GRUMM}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_LINEN_JACK] = {.memberIds = {ENEMY_ROW_LINEN_JACK}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_MARROW] = {.memberIds = {ENEMY_ROW_MARROW}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_BRAND] = {.memberIds = {ENEMY_ROW_BRAND}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_VERDIGRIS] = {.memberIds = {ENEMY_ROW_VERDIGRIS}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_KINGSMANE] = {.memberIds = {ENEMY_ROW_KINGSMANE}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_HOBNAIL] = {.memberIds = {ENEMY_ROW_HOBNAIL}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_DEEPWING] = {.memberIds = {ENEMY_ROW_DEEPWING}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_BURRTAIL] = {.memberIds = {ENEMY_ROW_BURRTAIL}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_OLD_GOLD] = {.memberIds = {ENEMY_ROW_OLD_GOLD}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_SALTPAW] = {.memberIds = {ENEMY_ROW_SALTPAW}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_FALSE_LAMP] = {.memberIds = {ENEMY_ROW_FALSE_LAMP}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_OLD_THATCH] = {.memberIds = {ENEMY_ROW_OLD_THATCH}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_BAKER] = {.memberIds = {ENEMY_ROW_BAKER}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_KAELEN] = {.memberIds = {ENEMY_ROW_KAELEN}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_PERSEPHONE] = {.memberIds = {ENEMY_ROW_PERSEPHONE}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_CINDERBACK] = {.memberIds = {ENEMY_ROW_CINDERBACK}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_ATROPOS_ALTAR] = {.memberIds = {ENEMY_ROW_MENARDI_ATROPOS}, .minimumCounts = {1}, .maximumCounts = {1}},
    [FORMATION_GLASSBACKS] = {.memberIds = {ENEMY_ROW_GLASSBACK}, .minimumCounts = {1}, .maximumCounts = {3}},
    [FORMATION_GLASSBACK_SCORPION] = {.memberIds = {ENEMY_ROW_GLASSBACK, ENEMY_ROW_SLAG_SCORPION}, .minimumCounts = {1, 1}, .maximumCounts = {2, 1}},
    [FORMATION_GLASSBACK_MOTHS] = {.memberIds = {ENEMY_ROW_GLASSBACK, ENEMY_ROW_SOOT_MOTH}, .minimumCounts = {1, 2}, .maximumCounts = {1, 3}},
    [FORMATION_GLASSBACK_STOKER] = {.memberIds = {ENEMY_ROW_STOKER, ENEMY_ROW_GLASSBACK}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_LANTERN_MOLES] = {.memberIds = {ENEMY_ROW_LANTERN_MOLE}, .minimumCounts = {2}, .maximumCounts = {4}},
    [FORMATION_CISTERN_DRAKES] = {.memberIds = {ENEMY_ROW_CISTERN_DRAKE}, .minimumCounts = {1}, .maximumCounts = {2}},
    [FORMATION_DRAKE_MANOWARS] = {.memberIds = {ENEMY_ROW_CISTERN_DRAKE, 56}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_RUST_BEETLES] = {.memberIds = {ENEMY_ROW_RUST_BEETLE}, .minimumCounts = {3}, .maximumCounts = {5}},
    [FORMATION_GUARD_BEETLES] = {.memberIds = {ENEMY_ROW_GAOL_GUARD, ENEMY_ROW_RUST_BEETLE}, .minimumCounts = {1, 1}, .maximumCounts = {1, 3}},
    [FORMATION_GAOL_GUARDS] = {.memberIds = {ENEMY_ROW_GAOL_GUARD}, .minimumCounts = {2}, .maximumCounts = {2}},
    [FORMATION_GRAVE_SPRITES] = {.memberIds = {ENEMY_ROW_GRAVE_SPRITE}, .minimumCounts = {2}, .maximumCounts = {4}},
    [FORMATION_GHOST_SPRITES] = {.memberIds = {ENEMY_ROW_OSSUARY_GHOST_GUARD, ENEMY_ROW_GRAVE_SPRITE}, .minimumCounts = {1, 1}, .maximumCounts = {1, 3}},
    [FORMATION_GHOSTS] = {.memberIds = {ENEMY_ROW_OSSUARY_GHOST_GUARD, ENEMY_ROW_OSSUARY_GHOST_MAGE}, .minimumCounts = {1, 1}, .maximumCounts = {1, 1}},
    [FORMATION_NIGHT_ORB_PAIR] = {.memberIds = {ENEMY_ROW_NIGHT_ORB}, .minimumCounts = {2}, .maximumCounts = {2}},
    [FORMATION_NIGHT_ORBS] = {.memberIds = {ENEMY_ROW_NIGHT_ORB}, .minimumCounts = {2}, .maximumCounts = {3}},
    [FORMATION_LOCK_CRAB_MOTHS] = {.memberIds = {ENEMY_ROW_SLUICE_CRAB, ENEMY_ROW_SOOT_MOTH}, .minimumCounts = {1, 1}, .maximumCounts = {1, 2}},
    [FORMATION_LOCK_SNAIL_MOTHS] = {.memberIds = {ENEMY_ROW_PIPE_SNAIL, ENEMY_ROW_SOOT_MOTH}, .minimumCounts = {1, 1}, .maximumCounts = {2, 1}},
    [FORMATION_FALLS_HERONS] = {.memberIds = {ENEMY_ROW_FALLS_HERON}, .minimumCounts = {3}, .maximumCounts = {4}},
    [FORMATION_GROTTO_MAW_HERONS] = {.memberIds = {ENEMY_ROW_GROTTO_MAW, ENEMY_ROW_FALLS_HERON}, .minimumCounts = {1, 2}, .maximumCounts = {1, 2}},
    [FORMATION_GROTTO_MAWS] = {.memberIds = {ENEMY_ROW_GROTTO_MAW}, .minimumCounts = {2}, .maximumCounts = {2}},
    [FORMATION_GROTTO_LAMPS] = {.memberIds = {ENEMY_ROW_GROTTO_MAW, ENEMY_ROW_NERETH_LAMP_JELLY}, .minimumCounts = {1, 2}, .maximumCounts = {1, 2}},
    [FORMATION_MAELIS_VEYRA] = {.layout = 2, .memberIds = {ENEMY_ROW_MAELIS, 200}, .minimumCounts = {1, 1}, .maximumCounts = {1, 1}},
    [FORMATION_MAELIS_SOLDIERS] = {.layout = 2, .memberIds = {ENEMY_ROW_MAELIS, ENEMY_ROW_KINGS_SOLDIER}, .minimumCounts = {1, 2}, .maximumCounts = {1, 2}},
};

/// The 20 enemies whose defeated flags a monster battle clears before it
/// picks a formation (BattleFormation_SelectLevelMatchedCandidate).
const u16 gBattleFormation_LevelMatchedEnemies[] = {
    0x75, 0x7a, 0x7d, 0x85, 0x87, 0x89, 0x9e, 0x9f, 0xa0, 0xa1,
    0xa2, 0xa3, 0xa4, 0xa5, 0xa6, 0xa7, 0xa8, 0xa9, 0xaa, 0xab,
};
// clang-format on
