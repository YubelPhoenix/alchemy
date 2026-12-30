/* Written by tools/ashfall_devkit/map_factory/cathedral.py from cathedral_plan.py: the nave by cells of three squares. */
#define NAVE_W 13
#define NAVE_H 11
#define NAVE_MIRRORS 7
#define NAVE_BEAM_Z 5
/* wall, grille, floor, ice, lamp, mirror, the great door */
enum { CELL_WALL, CELL_GRILLE, CELL_FLOOR, CELL_ICE, CELL_LAMP, CELL_MIRROR, CELL_DOOR };
static const u8 sNave[NAVE_H][NAVE_W] = {
    {0, 0, 0, 0, 0, 0, 6, 0, 0, 0, 0, 0, 0},
    {0, 2, 5, 2, 0, 2, 2, 2, 0, 2, 5, 4, 0},
    {0, 4, 2, 5, 3, 2, 2, 2, 3, 2, 2, 2, 0},
    {0, 5, 2, 2, 0, 2, 2, 2, 0, 2, 2, 2, 0},
    {0, 0, 0, 1, 0, 0, 2, 0, 0, 0, 1, 0, 0},
    {2, 2, 2, 5, 2, 2, 2, 2, 2, 2, 2, 2, 0},
    {0, 0, 0, 1, 0, 0, 2, 0, 0, 0, 1, 0, 0},
    {0, 2, 2, 2, 0, 2, 2, 2, 0, 2, 2, 2, 0},
    {0, 4, 2, 5, 3, 2, 2, 2, 3, 2, 5, 2, 0},
    {0, 2, 2, 2, 0, 2, 2, 2, 0, 2, 2, 2, 0},
    {0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0},
};
/* the mirrors' cells, and which way each stands at first: 1 is the back slash */
static const u8 sMirrors[NAVE_MIRRORS][3] = {{2, 1, 0}, {10, 1, 1}, {3, 2, 0}, {1, 3, 1}, {3, 5, 1}, {3, 8, 1}, {10, 8, 1}};
/* where on the map each picture of the nave is kept */
static const u8 sPictures[4][2] = {{0, 66}, {39, 0}, {0, 33}, {39, 33}};
static const u8 sIce[4][2] = {{4, 2}, {8, 2}, {4, 8}, {8, 8}};
static const u8 sLamps[3][2] = {{1, 2}, {1, 8}, {11, 1}};
