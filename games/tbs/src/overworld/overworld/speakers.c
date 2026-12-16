/// @file
/// Speaker definitions: voices and idle lines by sprite.
// Part of overworld.c.

#include "../overworld_internal.h"

/// Returns the definition matching the sprite or the final fallback row.
/// The sentinel avoids a stale hard-coded count when custom sprites are added.
struct SpeakerDefinition *Speaker_FindDefinition(u32 id) {
  struct SpeakerDefinition *entry = gSpeakerDefinitions;

  while (entry->id != id && entry->id != 0xffff) {
    entry++;
  }
  return entry;
}

/// Returns the sprite id stored by a live actor's animated sprite, or 0
/// when that actor has no animated sprite or its sprite-id pointer is
/// absent. The actor must exist: a NULL from Actor_Lookup is
/// read through. Called by Speaker_GetIdleFlags.
s32 FieldEffect_GetAnimationValue(s32 id) {
  struct Actor *actor = Actor_Lookup(id);
  struct SpeakerSprite *sprite;

  if (actor->spriteStorageKind != ACTOR_SPRITE_ONE ||
      (sprite = (struct SpeakerSprite *)actor->sprite) == NULL ||
      sprite->firstEntry == NULL) {
    return 0;
  }
  return *sprite->firstEntry;
}

/// Returns the voice of sprite id's messages: the first of its four blip
/// sounds, 0x100 plus its definition's value, or 0 for none (value 0xff) or
/// with the Speech option off (gSaveBlock.speech). Message_OpenWindowFar
/// takes it in the high half of its last argument and
/// Message_SetVoiceFromActor as the window's voiceSound
/// (event_commands/messages.c); the shops ask it for their keepers.
s32 Speaker_GetVoice(u32 id) {
  u8 portraitId;

  if (gSaveBlock.speech == 0 ||
      (portraitId = Speaker_FindDefinition(id)->value) == 0xFF) {
    return 0;
  }
  return portraitId + 0x100;
}

/// Returns the definition flags of actor id's sprite, which choose its
/// line when it has nothing to say: Scene_TalkToActor picks a Halted
/// actor's pair of lines with them, and Halt cast with no trigger
/// (FieldPsynergy_Run) stops nothing when the nearest actor's flags are
/// 0xff (FieldEffect_FilterActorIdByFlags).
s32 Speaker_GetIdleFlags(s32 id) {
  return Speaker_FindDefinition(FieldEffect_GetAnimationValue(id))->flags;
}
