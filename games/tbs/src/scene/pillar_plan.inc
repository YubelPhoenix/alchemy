/* Made by tools/ashfall_devkit/map_factory/broken_pillar.py: the two streams under Cinderpost. A row of a field is a bit for each square of crust, the leftmost lowest. */
enum { PILLAR_SPARE_X = 0, PILLAR_SPARE_Z = 56, PILLAR_GATE_X = 9, PILLAR_GATE_Z = 8 };
static const struct PillarField { u8 left, top, wide, high, onX, offX, count, rows[5]; } sFields[2] = {
    {18, 48, 4, 4, 19, 20, 13, {15, 11, 15, 3}},
    {17, 28, 6, 5, 19, 18, 24, {15, 13, 63, 47, 63}},
};
