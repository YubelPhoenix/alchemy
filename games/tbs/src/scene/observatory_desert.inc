/* Buried Observatory candidate: persistent lens activation, reciprocal stairs,
 * and native one-time summit treasure. The north threshold opens physically
 * once the three mechanisms have been aligned. */
static void Observatory_DesertEnter(void) {
  s32 answer;
  if (gSaveBlock.sceneId != (s32)&SceneId_SuhallaDesertSouth ||
      !GameFlag_Get(FLAG_DARK_HEART_BEATEN)) return;
  Event_Start();
  Event_SetMessageId(MsgObservatoryDesertEntry);
  Event_OpenMessage(ACTOR_PARTY_LEADER,0);
  answer=Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0);
  Event_End();
  if (answer==0) Event_SetDestination((s32)&SceneId_ObservatoryExterior,1);
}
/* The hall's instruments lie on the middle layer, 48 cells east of the floor
 * they are drawn on. What opens (summit arch, archive) is generated with it. */
#include "observatory_hall_gates.inc"
#include "observatory_shaft.inc"
/* Generated via Dunforge statepack: individual, independent optical states. */
static void Observatory_LightLens(s32 flag, s32 animate) {
  if (flag == FLAG_OBSERVATORY_MOVE) {
    MapGrid_CopyCells(96,0,3,1,55,13);
    MapGrid_CopyCells(99,0,3,1,55,14);
    MapGrid_CopyCells(102,0,3,1,55,15);
  }
  if (flag == FLAG_OBSERVATORY_FORCE) {
    MapGrid_CopyCells(105,0,3,1,87,8);
    MapGrid_CopyCells(108,0,3,1,87,9);
    MapGrid_CopyCells(111,0,3,1,87,10);
    if (animate) {
      FieldCamera_MoveWithinMapBounds(PIXELS(648), -1, PIXELS(144), 1);
      FieldCamera_WaitForArrival();
      Observatory_AnimateLightShaft();
      Event_WaitFrames(OBS_SHAFT_STAGE_FRAMES);
      FieldCamera_FollowActor(ACTOR_PARTY_LEADER,1);
      FieldCamera_WaitForArrival();
    } else Observatory_LightShaft();
  }
  if (flag == FLAG_OBSERVATORY_REVEAL) {
    MapGrid_CopyCells(114,0,3,1,87,25);
    MapGrid_CopyCells(117,0,3,1,87,26);
    MapGrid_CopyCells(120,0,3,1,87,27);
  }
}
/* Restore the optical transmission strip on entry; animate only newly earned alignment. */
static void Observatory_TransmitLight(s32 animate) {
  s32 i;
  if (!animate) {
    MapGrid_CopyCells(96,1,16,1,71,17);
    return;
  }
  FieldCamera_MoveWithinMapBounds(PIXELS(552), -1, PIXELS(280), 1);
  FieldCamera_WaitForArrival();
  for (i=15; i>=0; --i) {
    if (i==7) {
      FieldCamera_MoveWithinMapBounds(PIXELS(440), -1, PIXELS(280), 1);
      FieldCamera_WaitForArrival();
    }
    MapGrid_CopyCells(96+i,1,1,1,71+i,17);
    Event_WaitFrames(4);
  }
  Event_WaitFrames(16);
  FieldCamera_FollowActor(ACTOR_PARTY_LEADER,1);
  FieldCamera_WaitForArrival();
}
static void Observatory_SetLens(s32 flag) {
  if (GameFlag_Get(flag)) return;
  GameFlag_Set(flag);
  if (flag == FLAG_OBSERVATORY_FORCE) {
    Event_Start();
    Sound_PlaySong(SE_STONE_GRIND);
    Observatory_LightLens(flag,1);
  } else Observatory_LightLens(flag,0);
  if (GameFlag_Get(FLAG_OBSERVATORY_MOVE) && GameFlag_Get(FLAG_OBSERVATORY_FORCE) &&
      GameFlag_Get(FLAG_OBSERVATORY_REVEAL)) {
    GameFlag_Set(FLAG_OBSERVATORY_ALIGNED);
    Observatory_OpenGate();
  }
  if (flag != FLAG_OBSERVATORY_FORCE) {
    Sound_PlaySong(SE_STONE_GRIND);
    Event_Start();
  }
  if (GameFlag_Get(FLAG_OBSERVATORY_ALIGNED)) Observatory_TransmitLight(1);
  if (flag == FLAG_OBSERVATORY_FORCE) {
    /* Camera following has resumed; let the displayed actor position settle
     * and keep the original message clear of the leader and lens. */
    Event_WaitFrames(12);
    FieldMessage_Show(GameFlag_Get(FLAG_OBSERVATORY_ALIGNED)?MsgObservatoryLensesOpen:MsgObservatoryLensSet,
      FIELD_MESSAGE_ZOOM | FIELD_MESSAGE_LOWEST);
  } else FieldMessage_Show(GameFlag_Get(FLAG_OBSERVATORY_ALIGNED)?MsgObservatoryLensesOpen:MsgObservatoryLensSet,1);
  Event_End();
}
/* Move must put the west lens in the middle of its etched circle. A cast
 * in the wrong direction is not an alignment and resets the loose lens. */
static void Observatory_Move(void) {
  struct Actor *lens=Actor_GetById(ACTOR_FIRST_PLACED);
  if (!lens) return;
  if (GameFlag_Get(FLAG_OBSERVATORY_MOVE)) {
    Actor_SetPosition(ACTOR_FIRST_PLACED,PIXELS(136),PIXELS(232));
    return;
  }
  if (lens->x.fixed==PIXELS(136) && lens->z.fixed==PIXELS(232))
    Observatory_SetLens(FLAG_OBSERVATORY_MOVE);
  else {
    Actor_SetPosition(ACTOR_FIRST_PLACED,PIXELS(120),PIXELS(232));
    Event_Start(); FieldMessage_Show(MsgObservatoryMoveMiss,1); Event_End();
  }
}
/* Force from the south drives the east lens along its guide into the ring. */
static void Observatory_Force(void) {
  struct Actor *leader=Actor_GetById(ACTOR_PARTY_LEADER);
  if (!leader || GameFlag_Get(FLAG_OBSERVATORY_FORCE)) return;
  if (leader->z.part.pixel<=168 || leader->x.part.pixel<640 || leader->x.part.pixel>656) {
    Event_Start(); FieldMessage_Show(MsgObservatoryForceMiss,1); Event_End();
    return;
  }
  Actor_SetPosition(ACTOR_FIRST_PLACED+1,PIXELS(648),PIXELS(152));
  Observatory_SetLens(FLAG_OBSERVATORY_FORCE);
}
/* Independent archive: the summit still requires only the original lenses
 * (Observatory_OpenArchive, observatory_hall_gates.inc). */
static void Observatory_SetRelayCue(s32 enabled);
#include "observatory_relay_event.inc"
static void Observatory_RelayHint(void) {
  if (GameFlag_Get(FLAG_OBSERVATORY_ARCHIVE_OPEN)) Observatory_RelayReady();
  else if (GameFlag_Get(FLAG_OBSERVATORY_ALIGNED)) Observatory_RelayPowered();
  else Observatory_RelayDark();
}
static void Observatory_ArchiveLight(void) {
  Event_Start(); FieldMessage_Show(MsgObservatoryArchiveLight,1); Event_End();
}
static void Observatory_ArchiveGap(void) {
  Event_Start(); FieldMessage_Show(MsgObservatoryArchiveGap,1); Event_End();
}
static void Observatory_Reveal(void) {
  struct Actor *leader=Actor_GetById(ACTOR_PARTY_LEADER);
  if (leader && leader->x.part.pixel>=632 && leader->x.part.pixel<=663 &&
      leader->z.part.pixel>=408 && leader->z.part.pixel<=447)
    Observatory_SetLens(FLAG_OBSERVATORY_REVEAL);
  if (leader && leader->x.part.pixel>=448 && leader->x.part.pixel<480 &&
      leader->z.part.pixel>=288 && leader->z.part.pixel<320 &&
      GameFlag_Get(FLAG_OBSERVATORY_ALIGNED) && !GameFlag_Get(FLAG_OBSERVATORY_ARCHIVE_OPEN)) {
    GameFlag_Set(FLAG_OBSERVATORY_ARCHIVE_OPEN);
    Observatory_OpenArchive(); Sound_PlaySong(SE_STONE_GRIND);
    Event_Start(); FieldMessage_Show(MsgObservatoryRelayOpen,1); Event_End();
  }
}
/* Keep the native chest marker and reward path. The preceding silent
 * examine intercept is selected only until the guardian is defeated. */
static void Observatory_Guardian(void) {
  s16 oldSpecial,oldMusic;
  if (!GameFlag_Get(FLAG_OBSERVATORY_ALIGNED) ||
      GameFlag_Get(FLAG_OBSERVATORY_GUARD_WON) ||
      gFieldWork->encounter || gFieldWork->mode!=ACTOR_SYSTEM_MAP ||
      GameFlag_Get(FLAG_LINK_BATTLE)) return;
  Event_Start();
  Event_SetMessageId(MsgObservatoryGuardianChoice);
  Event_OpenMessage(ACTOR_PARTY_LEADER,0);
  if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0)==0) {
    oldSpecial=gSaveBlock.special; oldMusic=gSaveBlock.battleMusic;
    Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_OBSERVATORY,0);
    if (gFieldWork->encounter==FORMATION_OBSERVATORY_GUARDIAN) {
      gSaveBlock.sequenceResult=0;
      GameFlag_Set(FLAG_OBSERVATORY_GUARD_PENDING);
      Event_SetAfterBattleDestination((s32)&SceneId_ObservatorySummit,2);
      /* A failed attempt returns to the ruin entrance, not a distant Sanctum.
       * The hall has no encounters; the revived leader may safely leave. */
      Event_SetDefeatDestination((s32)&SceneId_ObservatoryHall,1);
      Battle_SetType(BATTLE_TYPE_SCRIPTED);
    } else {
      gFieldWork->encounter=0;gSaveBlock.special=oldSpecial;gSaveBlock.battleMusic=oldMusic;
    }
  }
  Event_End();
}
/* Keep prior summit saves safe after replacing the flat deck. Retain the
 * scene ID, reward flags and any valid new terrace position. */
#include "observatory_summit_floor.inc"
static void Observatory_RestoreSummitPosition(void) {
  struct Actor *leader;
  s32 x,z,height;
  if (gSaveBlock.sceneId!=(s32)&SceneId_ObservatorySummit ||
      !GameFlag_Get(FLAG_KEEP_PARTY_POSITION)) return;
  leader=Actor_GetById(ACTOR_PARTY_LEADER);
  if (!leader) return;
  x=leader->x.part.pixel/16; z=leader->z.part.pixel/16;
  height=leader->y.part.pixel;
  if ((z==12 && x>=14 && x<=16 && height==64) ||
      (z==11 && (x==14 || x==16) && height==64) ||
      (z==13 && x>=13 && x<=17 && height==32) ||
      (z>=0 && z<24 && x>=0 && x<32 && height==0 &&
       (sObservatorySummitTerrace[z]>>x&1))) return;
  Actor_SetPosition(ACTOR_PARTY_LEADER,PIXELS(248),PIXELS(200));
  leader->y.fixed=PIXELS(64);
  leader->groundHeight=PIXELS(64);
}
#include "observatory_footprint_sand.inc"
#include "observatory_dust.inc"
#include "observatory_admission_runtime.inc"
static const s32 sObservatoryDustScript[]={SC_WAIT(OBS_DUST_LIFETIME_FRAMES),SC_RELEASE};
/* One bounded, non-solid native dust actor. Do not consume gameplay RNG,
 * modify shared sprite assets, or allocate while a scene/UI owns the field. */
static void Observatory_SpawnDust(struct Actor *leader) {
  struct Actor *p;
  s32 i,free=0,live=0;
  if ((gFrameCount & (OBS_DUST_CADENCE_FRAMES-1)) ||
      gFieldWork->busy || !gFieldWork->transitionActive ||
      gFieldWork->mode!=ACTOR_SYSTEM_MAP || gLagFramesShown>1 ||
      gFieldWork->messageWindow || gFieldWork->encounter ||
      gFieldWork->pauseMenu || gFieldWork->fieldMenu ||
      gFieldWork->psynergyActing || leader->paused ||
      (!leader->velocityX && !leader->velocityZ) || !gActors) return;
  for (i=0;i<64;i++) {
    if (!gActors[i].script) free++;
    else if (gActors[i].script==sObservatoryDustScript) live++;
  }
  if (free<OBS_DUST_MINIMUM_FREE_ACTORS || live>=OBS_DUST_MAXIMUM_LIVE || !Observatory_CanSpawn(OBS_ADMIT_DUST,free)) return;
  p=Actor_Create(OBS_DUST_SPRITE,
      leader->x.fixed-(leader->velocityX>0?PIXELS(3):leader->velocityX<0?-PIXELS(3):0),
      leader->y.fixed,
      leader->z.fixed-(leader->velocityZ>0?PIXELS(3):leader->velocityZ<0?-PIXELS(3):0));
  if (!p) return;
  if (!p->sprite) { Actor_Release(p); return; }
  p->groundHeight=leader->groundHeight;
  p->motionFlags=0; p->collisionFlags=0; p->frozen=1;
  p->priorityFlags=ACTOR_PRIORITY_UNDERFOOT;
  p->scaleX=OBS_DUST_SCALE_Q16; p->scaleY=OBS_DUST_SCALE_Q16;
  p->velocityX=-(leader->velocityX/8); p->velocityZ=-(leader->velocityZ/8);
  p->sprite->flags=0; p->sprite->image.priority=3;
  Actor_SelectAnimation(p,OBS_DUST_ANIMATION);
  Actor_StartScript(p,sObservatoryDustScript);
}
/* Scene-local FieldFX adapter: use the native bounded footprint actors and
 * expiry script, without changing shared field drawing or collision. */
static void Observatory_UpdateFootprints(void) {
  struct Actor *leader;
  struct MapGridScrollWork *grid;
  s32 x,z;
  if (gSaveBlock.sceneId!=(s32)&SceneId_ObservatoryExterior) return;
  grid=HEAP_SLOT_BLOCK(HEAP_SLOT_MAP_GRID);
  leader=Actor_GetById(ACTOR_PARTY_LEADER);
  if (!grid || !leader) return;
  x=leader->x.part.pixel; z=leader->z.part.pixel;
  grid->footprints=0;
  /* Keep a four-pixel guard at cell boundaries: the native player task
   * can move before this scene task runs on the next frame. */
  if (x<0 || x>=512 || z<0 || z>=576 || leader->y.fixed!=0) return;
  if ((x&15)<4 || (x&15)>11 || (z&15)<4 || (z&15)>11) return;
  grid->footprints=(sObservatoryFootprintSand[z>>4]>>(x>>4))&1;
  if (grid->footprints) Observatory_SpawnDust(leader);
}
#include "observatory_motes.inc"
static const s32 sObservatoryMoteScript[]={SC_WAIT(OBS_MOTE_LIFETIME),SC_RELEASE};
/* Optical motes at the existing powered transmission strip. No RNG, new
 * quest state, collision, shared art or global renderer allocation. */
static void Observatory_UpdateMotes(void) {
  struct Actor *leader,*p;
  s32 i,free=0,x;
  if (gSaveBlock.sceneId!=(s32)&SceneId_ObservatoryHall ||
      !GameFlag_Get(FLAG_OBSERVATORY_ALIGNED) || !gActors ||
      (gFrameCount & (OBS_MOTE_CADENCE-1)) ||
      gFieldWork->busy || !gFieldWork->transitionActive ||
      gFieldWork->mode!=ACTOR_SYSTEM_MAP || gLagFramesShown>1 ||
      gFieldWork->messageWindow || gFieldWork->encounter ||
      gFieldWork->pauseMenu || gFieldWork->fieldMenu || gFieldWork->psynergyActing) return;
  leader=Actor_GetById(ACTOR_PARTY_LEADER);
  if (!leader || leader->paused || leader->x.part.pixel<OBS_MOTE_X-OBS_MOTE_RADIUS-40 ||
      leader->x.part.pixel>OBS_MOTE_X+OBS_MOTE_RADIUS+40 ||
      leader->z.part.pixel<OBS_MOTE_Z-72 || leader->z.part.pixel>OBS_MOTE_Z+72) return;
  for (i=0;i<64;i++) {
    if (!gActors[i].script) free++;
    else if (gActors[i].script==sObservatoryMoteScript) return;
  }
  if (free<OBS_MOTE_MIN_FREE || !Observatory_CanSpawn(OBS_ADMIT_MOTE,free)) return;
  x=OBS_MOTE_X+((s32)((gFrameCount/OBS_MOTE_CADENCE)%3)-1)*16;
  p=Actor_Create(OBS_MOTE_SPRITE,PIXELS(x),PIXELS(12),PIXELS(OBS_MOTE_Z));
  if (!p) return;
  if (!p->sprite) { Actor_Release(p); return; }
  p->motionFlags=0; p->collisionFlags=0; p->frozen=1;
  p->priorityFlags=ACTOR_PRIORITY_UNDERFOOT;
  p->scaleX=OBS_MOTE_SCALE; p->scaleY=OBS_MOTE_SCALE;
  p->velocityX=4096; p->velocityY=4096;
  p->sprite->flags=0; p->sprite->image.priority=2;
  Actor_SelectAnimation(p,OBS_MOTE_ANIMATION);
  Actor_StartScript(p,sObservatoryMoteScript);
}
#include "observatory_pulse.inc"
#include "observatory_relay_cue.inc"
static s32 sObservatoryPulseIndex;
static s32 sObservatoryPulseOffset;
static s32 sObservatoryRelayCue;
static void Observatory_SetPulseIndex(s32 index) {
  if (index==sObservatoryPulseIndex) return;
  if (sObservatoryPulseIndex>=0)
    MapGrid_CopyCells(OBS_PULSE_DONOR_X+sObservatoryPulseIndex,OBS_PULSE_NORMAL_ROW,1,1,
      OBS_PULSE_START+sObservatoryPulseIndex,OBS_PULSE_Z);
  MapGrid_CopyCells(OBS_PULSE_DONOR_X+index,OBS_PULSE_LIT_ROW,1,1,
      OBS_PULSE_START+index,OBS_PULSE_Z);
  sObservatoryPulseIndex=index;
}
/* Event_Start owns the field while this cue runs. Move the existing light
 * toward the relay one cell at a time; no extra actors or palette resources.
 * Release continues the ordinary cycle from its current position. */
static void Observatory_SetRelayCue(s32 enabled) {
  if (gSaveBlock.sceneId!=(s32)&SceneId_ObservatoryHall ||
      !GameFlag_Get(FLAG_OBSERVATORY_ALIGNED)) return;
  if (enabled) {
    sObservatoryRelayCue=1;
    if (sObservatoryPulseIndex<0) Observatory_SetPulseIndex(OBS_RELAY_FOCUS_INDEX);
    while (sObservatoryPulseIndex!=OBS_RELAY_FOCUS_INDEX) {
      Observatory_SetPulseIndex(sObservatoryPulseIndex+(sObservatoryPulseIndex<OBS_RELAY_FOCUS_INDEX?1:-1));
      Event_WaitFrames(OBS_RELAY_STEP_FRAMES);
    }
  } else {
    sObservatoryPulseOffset=((gFrameCount>>OBS_PULSE_SHIFT)+OBS_RELAY_FOCUS_INDEX-(OBS_PULSE_COUNT-1))&(OBS_PULSE_COUNT-1);
    sObservatoryRelayCue=0;
  }
}
/* Only existing powered, flat conduit cells change their picture. No new
 * actors, palette writes, quest flags, collision or global renderer policy. */
static void Observatory_UpdatePulse(void) {
  s32 index;
  if (gSaveBlock.sceneId!=(s32)&SceneId_ObservatoryHall ||
      !GameFlag_Get(FLAG_OBSERVATORY_ALIGNED) || sObservatoryRelayCue ||
      gFieldWork->busy || !gFieldWork->transitionActive ||
      gFieldWork->mode!=ACTOR_SYSTEM_MAP || gLagFramesShown>1 ||
      gFieldWork->messageWindow || gFieldWork->encounter ||
      gFieldWork->pauseMenu || gFieldWork->fieldMenu || gFieldWork->psynergyActing) return;
  index=OBS_PULSE_COUNT-1-(((gFrameCount>>OBS_PULSE_SHIFT)-sObservatoryPulseOffset)&(OBS_PULSE_COUNT-1));
  Observatory_SetPulseIndex(index);
}
#include "observatory_heat.inc"
#include "observatory_regional_profiles.inc"
#include "observatory_maintenance.inc"
#include "observatory_figures.inc"
static void Observatory_Initialize(void) {
  if (gSaveBlock.sceneId==(s32)&SceneId_ObservatoryAscent &&
      GameFlag_Get(FLAG_OBSERVATORY_ARCHIVE_OPEN)) Observatory_OpenMaintenance();
  if (gSaveBlock.sceneId==(s32)&SceneId_ObservatoryAscent &&
      GameFlag_Get(FLAG_KEEP_PARTY_POSITION)) {
    struct Actor *leader=Actor_GetById(ACTOR_PARTY_LEADER);
    /* The raised floor's back rows are drawn on the wall and behind the
     * window light, and are now closed: stand one row before them. */
    if (leader && leader->y.part.pixel==32 && leader->z.part.pixel<128 &&
        /* both rooms, 14 squares apart, are open only between the windows */
        (leader->x.part.pixel/16%14<9 || leader->x.part.pixel/16%14>11 ||
         (leader->z.part.pixel<112 && leader->x.part.pixel>=304)))
      Actor_SetPosition(ACTOR_PARTY_LEADER,leader->x.fixed,PIXELS(136));
  }
  if (gSaveBlock.sceneId==(s32)&SceneId_ObservatorySummit) {
    sObservatoryHeatPhase=sObservatoryHeatCue=0;
    Observatory_PrepareFigures();
    ATMOSPHERE_REGISTER_ObservatorySummit();
  }
  if (gSaveBlock.sceneId==(s32)&SceneId_ObservatoryExterior)
    ATMOSPHERE_REGISTER_ObservatoryExterior();
  if (gSaveBlock.sceneId==(s32)&SceneId_ObservatoryExterior &&
      GameFlag_Get(FLAG_KEEP_PARTY_POSITION)) {
    struct Actor *leader=Actor_GetById(ACTOR_PARTY_LEADER);
    if (leader) {
      s32 x=leader->x.part.pixel/16, z=leader->z.part.pixel/16;
      /* Round187 extended the exterior north by eight metatiles. Preserve
       * valid saved positions, and move obsolete wall/exit positions to the
       * new portal forecourt. The generated floor masks match map behavior 0;
       * a regression test checks every cell against the installed map. */
      static const unsigned long floor[36]={
        0x00000000ul, 0x00000000ul, 0x00000000ul, 0x00000000ul,
        0x00000100ul, 0x000007f0ul, 0x000007f8ul, 0x00000008ul,
        0x00000008ul, 0x3800000cul, 0x7800031eul, 0x7c0007fcul,
        0x7c0007f0ul, 0x1e000fc0ul, 0x1e000fc0ul, 0x1f001fc0ul,
        0x03ffffc0ul, 0x03ffffe0ul, 0x03fffff0ul, 0x07fffff0ul,
        0x0fffc780ul, 0x0f3fc000ul, 0x000e0000ul, 0x000e0000ul,
        0x000e0000ul, 0x000e0000ul, 0x000e0000ul, 0x001fc200ul,
        0x003ff700ul, 0x003fbf80ul, 0x003ffe00ul, 0x003f7f00ul,
        0x003ffd00ul, 0x003fef00ul, 0x007fff00ul, 0x00000000ul,
      };
      if (x<0 || x>=32 || z<0 || z>=36 || !(floor[z]&(1ul<<x)))
        Actor_SetPosition(ACTOR_PARTY_LEADER,PIXELS(296),PIXELS(264));
    }
  }
  if (gSaveBlock.sceneId==(s32)&SceneId_ObservatoryHall) {
    sObservatoryPulseIndex=-1;
    sObservatoryPulseOffset=sObservatoryRelayCue=0;
    ATMOSPHERE_REGISTER_ObservatoryHall();
    if (GameFlag_Get(FLAG_KEEP_PARTY_POSITION)) {
      struct Actor *leader=Actor_GetById(ACTOR_PARTY_LEADER);
      if (leader) {
        s32 x=leader->x.part.pixel/16, z=leader->z.part.pixel/16;
        /* Saved inside today's stone (the hall has been rebuilt since): stand
         * beside the way out, where every part of the hall can be reached. */
        if (x<0 || x>=48 || z<0 || z>=32 || !(sObservatoryHallWalkable[z][x>>3]>>(x&7)&1))
          Actor_SetPosition(ACTOR_PARTY_LEADER,PIXELS(280),PIXELS(440));
      }
    }
    if (GameFlag_Get(FLAG_OBSERVATORY_MOVE))
      Actor_SetPosition(ACTOR_FIRST_PLACED,PIXELS(136),PIXELS(232));
    if (GameFlag_Get(FLAG_OBSERVATORY_FORCE))
      Actor_SetPosition(ACTOR_FIRST_PLACED+1,PIXELS(648),PIXELS(152));
    if (GameFlag_Get(FLAG_OBSERVATORY_MOVE)) Observatory_LightLens(FLAG_OBSERVATORY_MOVE,0);
    if (GameFlag_Get(FLAG_OBSERVATORY_FORCE)) Observatory_LightLens(FLAG_OBSERVATORY_FORCE,0);
    if (GameFlag_Get(FLAG_OBSERVATORY_REVEAL)) Observatory_LightLens(FLAG_OBSERVATORY_REVEAL,0);
    if (GameFlag_Get(FLAG_OBSERVATORY_ARCHIVE_OPEN)) Observatory_OpenArchive();
    if (GameFlag_Get(FLAG_OBSERVATORY_ALIGNED)) {
      Observatory_OpenGate();
      Observatory_TransmitLight(0);
    }
    else if (GameFlag_Get(FLAG_KEEP_PARTY_POSITION)) {
      struct Actor *leader=Actor_GetById(ACTOR_PARTY_LEADER);
      /* A pre-gate save may be standing in the still sealed arch. */
      if (leader && leader->x.part.pixel>=272 && leader->x.part.pixel<288 &&
          leader->z.part.pixel>=48 && leader->z.part.pixel<64)
        Actor_SetPosition(ACTOR_PARTY_LEADER,PIXELS(280),PIXELS(72));
    }
  }
  /* Existing saves may already hold the original chest reward. */
  if (GameFlag_Get(FLAG_OBSERVATORY_REWARD) ||
      (GameFlag_Get(FLAG_OBSERVATORY_GUARD_PENDING) &&
       GameFlag_Get(FLAG_OBSERVATORY_ALIGNED) &&
       !GameFlag_Get(FLAG_KEEP_PARTY_POSITION) &&
       gSaveBlock.sceneId==(s32)&SceneId_ObservatorySummit &&
       gSaveBlock.entrance==2 && gSaveBlock.sequenceResult==1))
    GameFlag_Set(FLAG_OBSERVATORY_GUARD_WON);
  GameFlag_Clear(FLAG_OBSERVATORY_GUARD_PENDING);
}
static const struct SceneEntrance sObservatoryExteriorEntrances[]={
  {1,CONDITION_ALWAYS,328,0,552,FACING_NORTH,0,-1,-1,-1,-1,0},
  {2,CONDITION_ALWAYS,296,0,264,FACING_SOUTH,0,-1,-1,-1,-1,0},
  {SCENE_TABLE_END},
};
static const struct Trigger sObservatoryExteriorTriggers[]={
  {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
  {TRIGGER_EXIT,2,CONDITION_ALWAYS,2},
  {TRIGGERS_END},
};
static const struct SceneEntrance sObservatoryHallEntrances[]={
  {1,CONDITION_ALWAYS,280,0,472,FACING_NORTH,0,-1,-1,-1,-1,0},
  {2,CONDITION_ALWAYS,280,0,72,FACING_SOUTH,0,-1,-1,-1,-1,0},
  {SCENE_TABLE_END},
};
/* New ascent: retain the old hall/summit IDs and battle return. */
static const struct SceneEntrance sObservatoryAscentEntrances[]={
  {1,CONDITION_ALWAYS,168,0,296,FACING_NORTH,0,-1,-1,-1,-1,0},
  {2,CONDITION_ALWAYS,168,32,120,FACING_SOUTH,0,-1,-1,-1,-1,0},
  {SCENE_TABLE_END},
};
static const struct SceneEntrance sObservatorySummitEntrances[]={
  {1,CONDITION_ALWAYS,248,64,200,FACING_SOUTH,0,-1,-1,-1,-1,0},
  {2,CONDITION_ALWAYS,296,0,248,FACING_NORTH,0,-1,-1,-1,-1,0},
  {SCENE_TABLE_END},
};
static const struct ActorTemplate sObservatoryHallActors[]={
  {SPRITE_STONE_PILLAR,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(120),0,PIXELS(232),FACING_SOUTH,TALK_FACING_KEEP,0},
  {SPRITE_STONE_PILLAR,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(648),0,PIXELS(168),FACING_SOUTH,TALK_FACING_KEEP,0},
  {SPRITE_SIGNPOST,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(264),0,PIXELS(456),FACING_SOUTH,TALK_FACING_KEEP,0},
  {SPRITE_SIGNPOST,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(168),0,PIXELS(216),FACING_SOUTH,TALK_FACING_KEEP,0},
  {SPRITE_SIGNPOST,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(616),0,PIXELS(184),FACING_SOUTH,TALK_FACING_KEEP,0},
  {SPRITE_SIGNPOST,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(616),0,PIXELS(456),FACING_SOUTH,TALK_FACING_KEEP,0},
  {SCENE_TABLE_END},
};
static const struct ActorTemplate sObservatorySummitActors[]={
  {SPRITE_TLA_GAROH_VILLAGER,FLAG_OBSERVATORY_FIGURES_SEEN,MOVEMENT_TYPE_STAND,PIXELS(296),0,PIXELS(168),FACING_NORTH,TALK_FACING_KEEP,0},
  {SPRITE_YOUNG_WOMAN_IN_GREEN,FLAG_OBSERVATORY_FIGURES_SEEN,MOVEMENT_TYPE_STAND,PIXELS(-64),0,PIXELS(-64),FACING_SOUTH,TALK_FACING_KEEP,0},
  {SCENE_TABLE_END},
};
static const struct ActorTemplate sObservatoryNoActors[]={{SCENE_TABLE_END}};
static void Observatory_ReadStarChart(void) {
  Event_Start();
  FieldMessage_Show(MsgObservatoryStarChart,1);
  Event_End();
}
static const struct Trigger sObservatoryHallTriggers[]={
  {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
  {TRIGGER_EXIT,2,IF_FLAG_SET(FLAG_OBSERVATORY_ALIGNED),2},
  {TRIGGER_TALK,ACTOR_FIRST_PLACED+2,CONDITION_ALWAYS,MSGNO(MsgObservatoryLensHint)},
  {TRIGGER_TALK,ACTOR_FIRST_PLACED+3,CONDITION_ALWAYS,MSGNO(MsgObservatoryClueWest)},
  {TRIGGER_TALK,ACTOR_FIRST_PLACED+4,CONDITION_ALWAYS,MSGNO(MsgObservatoryClueEast)},
  {TRIGGER_TALK,ACTOR_FIRST_PLACED+5,CONDITION_ALWAYS,MSGNO(MsgObservatoryClueSouth)},
  {EXAMINE_TRIGGER(EXAMINE_SILENT),50,CONDITION_ALWAYS,EVENT(Observatory_ReadStarChart)},
  {EXAMINE_TRIGGER(EXAMINE_SILENT),54,CONDITION_ALWAYS,EVENT(Observatory_RelayHint)},
  {EXAMINE_TRIGGER(EXAMINE_SILENT),52,IF_FLAG_SET(FLAG_OBSERVATORY_ARCHIVE_OPEN),EVENT(Observatory_ArchiveLight)},
  {EXAMINE_TRIGGER(EXAMINE_SILENT),53,IF_FLAG_SET(FLAG_OBSERVATORY_ARCHIVE_OPEN),EVENT(Observatory_ArchiveGap)},
  {PSYNERGY_ON_ACTOR(ABILITY_MOVE),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT(Observatory_Move)},
  {PSYNERGY_ON_ACTOR(ABILITY_FORCE),ACTOR_FIRST_PLACED+1,FLAG_OBSERVATORY_FORCE,EVENT(Observatory_Force)},
  {PSYNERGY_ANYWHERE(ABILITY_REVEAL,PSYNERGY_PHASE_ACTS),0,CONDITION_ALWAYS,EVENT(Observatory_Reveal)},
  {TRIGGERS_END},
};
#include "observatory_maintenance_lens_event.inc"
#include "observatory_wheels.inc"
static const struct Trigger sObservatoryAscentTriggers[]={
  {EXAMINE_TRIGGER(EXAMINE_SILENT),55,IF_FLAG_SET(FLAG_OBSERVATORY_ARCHIVE_OPEN),EVENT(Observatory_ExamineMaintenanceLens)},
  {EXAMINE_TRIGGER(EXAMINE_SILENT),56,IF_FLAG_SET(FLAG_OBSERVATORY_ARCHIVE_OPEN),EVENT(Observatory_Trace)},
  {EXAMINE_TRIGGER(EXAMINE_SILENT),57,IF_FLAG_SET(FLAG_OBSERVATORY_ARCHIVE_OPEN),EVENT(Observatory_Miss)},
  {PSYNERGY_ANYWHERE(ABILITY_REVEAL,PSYNERGY_PHASE_ACTS),0,CONDITION_ALWAYS,EVENT(Observatory_Bearing)},
  {EXAMINE_TRIGGER(EXAMINE_CHEST),102,FLAG_OBSERVATORY_MAINTENANCE_CACHE,FIND_ITEM(ITEM_PSY_CRYSTAL)},
  {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
  {TRIGGER_EXIT,2,IF_FLAG_SET(FLAG_OBSERVATORY_ALIGNED),2},
  {TRIGGERS_END},
};
#include "observatory_record_event.inc"
#include "observatory_telescope.inc"
static const struct Trigger sObservatorySummitTriggers[]={
  {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
  {EXAMINE_TRIGGER(EXAMINE_SILENT),58,CONDITION_ALWAYS,EVENT(Observatory_LookThroughTelescope)},
  {TRIGGER_STEP,OBS_FIGURES_STEP,FLAG_OBSERVATORY_FIGURES_SEEN,EVENT(Observatory_SeeFigures)},
  {EXAMINE_TRIGGER(EXAMINE_SILENT),51,CONDITION_ALWAYS,EVENT(Observatory_ReadSummitRecord)},
  {EXAMINE_TRIGGER(EXAMINE_SILENT),101,FLAG_OBSERVATORY_GUARD_WON,EVENT(Observatory_Guardian)},
  {EXAMINE_TRIGGER(EXAMINE_CHEST),101,FLAG_OBSERVATORY_REWARD,FIND_ITEM(ITEM_ASTRAL_CIRCLET)},
  {TRIGGERS_END},
};
