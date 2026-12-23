#ifndef PUSHED_STONE_H
#define PUSHED_STONE_H
// Stones Isaac can push by walking into them, as the original's pillars, besides moving them with Move from a distance (src/field/pushed_stone.c).
// Call both from a scene through a function pointer: the main ROM is out of a plain call's reach.
// A stone goes a square at a time and only where Move would take it: the overhead layer is wall everywhere off its track.

/// While the scene is up (call it each frame from a task): asks for raised trigger `trigger` once the leader has pushed against one of the
/// `count` stones from actor `first` long enough, unless its flag in `done` (or done == NULL) is set.
void PushedStone_Watch(s32 first, s32 count, const s16 *done, s32 trigger);
/// Slides the stone the leader is pushing one square, the leader behind it. Returns its actor id, or -1 when it does not budge.
s32 PushedStone_Push(s32 first, s32 count, const s16 *done);
#endif
