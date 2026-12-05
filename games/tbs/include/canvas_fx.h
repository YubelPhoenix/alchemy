/// @file
/// Ashfall's data-driven canvas effects: an ability or summon animation
/// described as rows of emitters instead of a hand-written routine. The rows
/// are generated (tools/adk) into battle_anim/canvas_fx_data.inc; one
/// interpreter, CanvasFx_Run, plays them on the battle canvas.

#ifndef ALCHEMY_CANVAS_FX_H
#define ALCHEMY_CANVAS_FX_H

#include "types.h"

struct BattleAnimArgs;

/// The first animation kind a canvas effect takes: effect n is kind
/// CANVAS_FX_KIND_FIRST + n. Clear of every handler kind, with the critical
/// offset added, and inside ANIM_ID_MASK. A summon's row adds ANIM_SUMMON.
#define CANVAS_FX_KIND_FIRST 0x800

/// How an emitter's particles move.
enum CanvasFxPath {
  CANVAS_FX_PATH_SPIRAL,   ///< climb from the anchor in a narrowing spiral
  CANVAS_FX_PATH_CONVERGE, ///< climb, leaning in toward the targets' centre
  CANVAS_FX_PATH_SWEEP,    ///< cross the band from left to right, swaying
  CANVAS_FX_PATH_BURST,    ///< fly outward from the anchor
  CANVAS_FX_PATH_FALL      ///< drop onto the anchor from above
};

/// Where an emitter's particles start.
enum CanvasFxAnchor {
  CANVAS_FX_ANCHOR_EACH_TARGET, ///< a target chosen per particle
  CANVAS_FX_ANCHOR_CENTRE,      ///< the targets' centre
  CANVAS_FX_ANCHOR_LEFT,        ///< offsetX to the centre's left
  CANVAS_FX_ANCHOR_RIGHT        ///< offsetX to the centre's right
};

/// One stream of particles. Distances are canvas texels (two pixels wide);
/// speeds are quarter texels a frame.
struct CanvasFxEmitter {
  u8 path;        ///< enum CanvasFxPath
  u8 anchor;      ///< enum CanvasFxAnchor
  u8 spawnStart;  ///< first frame it throws particles
  u8 spawnEnd;    ///< frame it stops throwing them
  u8 perFrame;    ///< particles thrown a frame
  u8 life;        ///< frames a particle lives
  u8 sizeYoung;   ///< glow width for the first half of its life
  u8 sizeOld;     ///< glow width for the second half
  s8 offsetX;     ///< start offset from the anchor
  s8 offsetY;
  u8 radius;      ///< spiral radius or spread
  u8 speed;       ///< climb, travel or fall speed
  u8 spin;        ///< spiral turn per frame, in 64ths of a turn
  u8 leanStart;   ///< converge: frame the lean begins
  u8 leanEnd;     ///< converge: frame the particles meet
  u8 peak;        ///< brightest level of its glow, at most 63
};

#define CANVAS_FX_EMITTERS 3
#define CANVAS_FX_HITS 3

/// A whole effect: its colour ramp, emitters and timing.
struct CanvasFxDefinition {
  u8 low[3];      ///< ramp start, RGB 0-31 (level 1)
  u8 high[3];     ///< ramp body end, RGB 0-31; brighter levels go to white
  u8 frames;      ///< frames the emitters run
  u8 fadeFrames;  ///< frames the canvas fades afterward
  /// Frames a hit lands (flash and jolt); the last nonzero one shows the
  /// damage. 0 for none.
  u8 hitFrames[CANVAS_FX_HITS];
  u8 soundFrames[2]; ///< frames SE_WHOOSH plays; 0 and 0 plays it at 0
  u8 emitterCount;
  struct CanvasFxEmitter emitters[CANVAS_FX_EMITTERS];
  u32 seed;       ///< private random sequence; battle randomness untouched
};

extern const struct CanvasFxDefinition gCanvasFx_Definitions[];
extern const u16 gCanvasFx_Count;

void CanvasFx_Run(struct BattleAnimArgs *args);

#endif
