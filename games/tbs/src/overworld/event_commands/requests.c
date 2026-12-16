/// @file
/// Battles and destinations an event requests, and the queued sound.
// Part of event_commands.c.

#include "../event_commands_internal.h"
#include "heart_campaign.h"

/// Sets up a battle with the formation in slot of encounter table zone. On
/// the World Map the encounter region and battle environment under the leader
/// pick the battle background. Sets the field work's battle request, which
/// the field loop then handles, and the battle music; ENCOUNTER_ZONE_SCRIPTED's
/// first slot also sets gSaveBlock.special to the Aerie's storm battle
/// background. About 35 scenes reach it through
/// Field_RequestBattleFromEncounterTableFar, and the Battle Arena calls it
/// directly. The battle starts only once the event that asked for it has
/// returned.
void Field_RequestBattleFromEncounterTable(s32 zoneNo, s32 slotNo) {
  s32 zone = zoneNo;
  s32 slot = slotNo;
  struct FieldWork *work = gFieldWork;

  // Aja has three explicit scripted slots. Kalay's new slot is restricted
  // to the ticket-gate scene; preserve the older map and link guards.
  if (zone == ENCOUNTER_ZONE_ALDERWATCH_AJA &&
      ((u32)slot > 2 || (slot == 2 &&
       (gSaveBlock.sceneId != (s32)&SceneId_KalayDocks ||
        GameFlag_GetFar(FLAG_AJA_KALAY_DUEL_WON) ||
        GameFlag_GetFar(FLAG_KALAY_DOCKS_TICKET_HANDED_OVER))) ||
       work->mode != ACTOR_SYSTEM_MAP || GameFlag_GetFar(FLAG_LINK_BATTLE)))
    return;
  work->encounter = Encounter_GetFormationAtSlot(zone, slot);
  if (zone == ENCOUNTER_ZONE_SCRIPTED && slot == 0)
    gSaveBlock.special = (s32)&ResourceId_VenusLighthouseAerieStormBackdrop;
  // Bosses fight on backgrounds from the game that suit them.
  if (zone == ENCOUNTER_ZONE_SCRIPTED_MIA_MENARDI) {
    // Heart: under dusk clouds, on a dark glassy floor.
    if (slot == 3) {
      if (work->encounter == FORMATION_HEART_CAMPAIGN)
        gSaveBlock.special = (u16)(s32)&ResourceId_SuhallaDesertBackdrop;
      else
        gSaveBlock.special = (u16)(s32)&ResourceId_HeartBackdrop;
    }
    // The "???" commander above her: a violet void over a steel deck, its
    // beacons pulsing and its stars twinkling.
    if (slot == 6 || slot == 7) {
      // The new roadside duel is not the fixed otherworld superboss arena.
      if (slot == 6 && work->encounter == FORMATION_MYSTERY_CAMPAIGN)
        gSaveBlock.special = (u16)(s32)&ResourceId_BabiLighthouseBackdrop;
      else
        gSaveBlock.special = (u16)(s32)&ResourceId_MysteryBackdrop;
    }
    // Sarah, in all four of her fights: on the grasslands.
    if (slot == 1)
      gSaveBlock.special = (u16)(s32)&ResourceId_GrasslandBackdrop;
    // Kegare: in the Sol Sanctum.
    if (slot == 2)
      gSaveBlock.special = (u16)(s32)&ResourceId_SolSanctumBackdrop;
    // Ash Jenna's Vale super boss fight: under the Vale storm. Her Suhalla
    // Gate fight (slot 5) keeps the gate's.
    if (slot == 4)
      gSaveBlock.special = (u16)(s32)&ResourceId_ValeStormBackdrop;
  }
  // Karis in the Umbral Rift's pentagram: the Rift's own background.
  if (zone == ENCOUNTER_ZONE_UMBRAL_KARIS ||
      zone == ENCOUNTER_ZONE_HARMEL_ATROPOS)
    gSaveBlock.special = (u16)(s32)&ResourceId_UmbralRiftBackdrop;
  if (work->mode == ACTOR_SYSTEM_WORLD_MAP) {
    struct Actor *leader = Actor_Lookup(gSaveBlock.leaderActorId);

    Encounter_ResolveWorldMapZoneAndBackdrop(&leader->x.fixed);
  }
  // Preserve the original commissioned Alderwatch encounter only.
  // New Aja formations must use their scene-specific backgrounds.
  if (zone == ENCOUNTER_ZONE_ALDERWATCH_AJA && work->encounter == 392)
    gSaveBlock.special = (u16)(s32)&ResourceId_AjaBackdrop;
  Encounter_SelectBattleMusic(zone, slot);
}

/// Sets up the battle with Djinni number `no`. The low 8 bits of flag are the
/// Djinni's actor, which hops first unless DJINN_NO_HOP is set. Djinn
/// are numbered 20 to an element (Djinn_ResolvePending). Sets
/// gSaveBlock.pendingDjinni and the field work's encounter request; when
/// the scene is entered again after the battle, Djinn_ResolvePending
/// reads the pending event to make the Djinni join or hide it. About 20
/// scenes reach it through Field_RequestDjinnBattleFar.
void Field_RequestDjinnBattle(s32 flag, s32 no) {
  struct FieldWork *work;
  struct SaveBlock *state;
  s32 skipHop;

  work = gFieldWork;
  skipHop = flag & DJINN_NO_HOP;
  flag &= 0xff;

  if (skipHop == 0)
    Djinn_RunBattleStartHop(flag);

  state = &gSaveBlock;
  // DJINN_NO_HOP rides along: it tells Actor_PlaceMapActors to put
  // the Djinni back 32 pixels north of the leader, not at its template's
  // position.
  state->pendingDjinni = (no + DJINNI_BATTLE_EVENT_FIRST) | skipHop;
  work->encounter = Encounter_GetDjinnFormation(no);
  if (work->mode == ACTOR_SYSTEM_WORLD_MAP) {
    struct Actor *leader = Actor_Lookup(state->leaderActorId);

    Encounter_ResolveWorldMapZoneAndBackdrop(&leader->x.fixed);
  }
  // Key 0 is no listed encounter, so every Djinni battle takes the music
  // list's last song (battle_cue.c).
  Encounter_SelectBattleMusic(0, 0);
}

/// Sets the after-battle destination (gSaveBlock.afterBattleScene and
/// afterBattleEntrance), where the party goes once the coming battle is won.
/// About 30 scenes and the Battle Arena reach it through
/// Event_SetAfterBattleDestinationFar.
void Event_SetAfterBattleDestination(s32 sceneId, s32 entrance) {
  gSaveBlock.afterBattleScene = sceneId;
  gSaveBlock.afterBattleEntrance = entrance;
}

/// Sets where the party wakes up after losing a battle
/// (gSaveBlock.defeatScene and defeatEntrance). The scenes before event
/// battles (Colosso, the Vault, Vale, the Aerie) and the Battle Arena reach it
/// through Event_SetDefeatDestinationFar.
void Event_SetDefeatDestination(s32 sceneId, s32 entrance) {
  gSaveBlock.defeatScene = sceneId;
  gSaveBlock.defeatEntrance = entrance;
}

/// Makes the event leave for entrance entrance of scene sceneId: sets
/// gSaveBlock.sceneId and entrance and raises the exit request
/// EXIT_KEEP_DESTINATION (999), so the field loop leaves on its next pass. Only
/// Tolbi's spring reaches it, through Event_LeaveForFar.
void Event_LeaveFor(u16 sceneId, u16 entrance) {
  struct FieldWork *work = gFieldWork;
  gSaveBlock.sceneId = sceneId;
  gSaveBlock.entrance = entrance;
  work->exit = EXIT_KEEP_DESTINATION;
}

/// Plays SE_STOP_MUSIC_PLAYER_5, then soundId (SONG_FADE_OUT_ACTION_SE for -1),
/// and remembers soundId for Scene_PlayQueuedMusic in the field work's
/// queuedSound; -1 is remembered as none, so it plays SONG_FADE_OUT_ACTION_SE
/// now and nothing later. About 30 scenes reach it through the far alias, and
/// the ground particles (weather.c) queue SE_AMBIENT_WATER with it.
void Scene_QueueMusic(s32 soundId) {
  gFieldWork->queuedSound = soundId;
  if ((s16)soundId == -1) {
    soundId = SONG_FADE_OUT_ACTION_SE;
  }
  Sound_PlaySongFar(SE_STOP_MUSIC_PLAYER_5);
  Sound_PlaySongFar(soundId);
}

/// Plays the sound Scene_QueueMusic remembered, if any. Called
/// by scenes, by the event runner (overworld/triggers.c), by setup.c and by an
/// actor's landing (actor_commands.c).
void Scene_PlayQueuedMusic(void) {
  s16 soundId = gFieldWork->queuedSound;

  if (soundId != -1)
    Sound_PlaySongFar(soundId);
}
