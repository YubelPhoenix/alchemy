#ifndef ALCHEMY_WORLD_STATE_H
#define ALCHEMY_WORLD_STATE_H

/// @file
/// Golden Sun: Ashfall's slowly worsening world. Each lit lighthouse lets more
/// Alchemy back in. Opt-in scenes use rain after Mercury Lighthouse is lit.

#include "event_layer.h"
#include "flags.h"
#include "speaker.h"
#include "scene_ids.h"
#include "save_block.h"
#include "graphics/palbuf.h"
#include "unit/overworld/event_commands.h"

/// How far Alchemy has returned: 0 until the Sol Sanctum erupts and the Stars
/// are taken, 1 from then on, 2 once Mercury Lighthouse is lit.
static inline s32 WorldState_GetStage(void) {
  if (GameFlag_Get(FLAG_MERCURY_LIGHTHOUSE_LIT) != 0) {
    return 2;
  }
  return GameFlag_Get(FLAG_SOL_SANCTUM_ERUPTED) != 0;
}

/// Starts the current weather effect: rain in scenes that opt in once the
/// Mercury Lighthouse has been lit. No global grey tint is enabled.
static inline void WorldState_Apply(void) {
  if (WorldState_GetStage() >= 2) {
    Weather_StartRain();
  }
}

#endif
