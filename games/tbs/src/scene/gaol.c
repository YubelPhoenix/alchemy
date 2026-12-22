/* Blackmere and the Forgotten Gaol, with a reciprocal optional investigation route. */
#include "event_layer.h"
#include "actor_script.h"
#include "actor.h"
#include "scene_tables.h"
#include "scene_ids.h"
#include "scene_exits.h"
#include "flags.h"
#include "save_block.h"
#include "unit/overworld/overworld.h"
#include "unit/overworld/event_commands.h"
#include "unit/field/field.h"
#include "unit/window/window.h"
#include "sprite_ids.h"
#include "ability_ids.h"
#include "text/msg_ids.h"
#include "songs.h"
#include "unit/game/game.h"
#include "unit/shop/shop.h"
#include "item_ids.h"
#include "heart_campaign.h"
#include "resource_ids.h"
#include "game/character_ids.h"
#include "blackmere_theft.h"
#include "eventforge_walk.h"
#define GAOL_IS(n) (gSaveBlock.sceneId == (s32)&SceneId_##n)
struct GaolStrip { s16 x,y,width,dx,dy; }; /* cells; this overlay holds 176 of them */
#include "gaol_strips.inc"
#include "blackmere_ration_strips.inc"
#include "blackmere_light_strips.inc"
static void Apply(const struct GaolStrip *s) { for (; s->x >= 0; ++s) MapGrid_CopyMetatileCellsRect(s->x,s->y,s->width,1,s->dx,s->dy); }
static void Read(s32 flag,s32 msg) { Event_Start(); FieldMessage_Show(msg,1); GameFlag_Set(flag); Event_End(); }
static void Witness(s32 flag,s32 msg) { Event_Start(); Event_SetMessageId(msg); Event_ShowMessageAndWait(ACTOR_FIRST_PLACED,0); GameFlag_Set(flag); Event_End(); }
static void IntakeLedger(void) { Read(FLAG_GAOL_INTAKE_LEDGER,MsgWeyardGaolIntakeLedger); }
static void IntakeWitness(void) { Witness(FLAG_GAOL_INTAKE_WITNESS,MsgWeyardGaolIntakeWitness); }
/* Mind Read obtains the same independent testimony without requiring the
 * prisoner to speak. The physical ledger is still independently required. */
static void IntakeThought(void) { Witness(FLAG_GAOL_INTAKE_WITNESS,MsgWeyardGaolIntakeThought); }
static void WardLedger(void) { Read(FLAG_GAOL_WARD_LEDGER,MsgWeyardGaolWardLedger); }
static void WardWitness(void) {
 if (!Actor_GetById(ACTOR_FIRST_PLACED) && GameFlag_Get(FLAG_MOURNHOLLOW_TAM_ACCOUNT)) {
   Event_Start();
   FieldMessage_Show(MsgMournhollowReunionEmptyCell,1);
   Event_End();
   return;
 }
 Witness(FLAG_GAOL_WARD_WITNESS,MsgWeyardGaolWardWitness);
}
static void WardThought(void) { Witness(FLAG_GAOL_WARD_WITNESS,MsgWeyardGaolWardThought); }
/* Tam is the existing ward witness, not the separate detention rescue.
 * Account is earned only after the actual permanent gate release; old saves
 * with that gate open can still hear it. The drawing is optional evidence. */
static void BlackmereSay(s32 actor,s32 msg);
static void WardTamAccount(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_MOURNHOLLOW_TAM_ACCOUNT)) {
   BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardGaolWardFreed);
   Event_End();
   return;
 }
 BlackmereSay(ACTOR_FIRST_PLACED,MsgMournhollowTamMorning);
 if (GameFlag_Get(FLAG_IN_PARTY(MIA)))
   BlackmereSay(ACTOR_MIA | SPEAKER_WINDOW_ABOVE,MsgMournhollowTamMia);
 else
   BlackmereSay(ACTOR_PARTY_LEADER,MsgMournhollowTamIsaac);
 BlackmereSay(ACTOR_FIRST_PLACED,MsgMournhollowTamFlour);
 if (GameFlag_Get(FLAG_MOURNHOLLOW_COTTAGE_READ)) {
   BlackmereSay(ACTOR_PARTY_LEADER,MsgMournhollowTamShowDrawing);
   BlackmereSay(ACTOR_FIRST_PLACED,MsgMournhollowTamDrawing);
 } else {
   BlackmereSay(ACTOR_FIRST_PLACED,MsgMournhollowTamNoDrawing);
 }
 BlackmereSay(ACTOR_FIRST_PLACED,MsgMournhollowTamEscape);
 if (GameFlag_Get(FLAG_IN_PARTY(GARET)))
   BlackmereSay(ACTOR_GARET | SPEAKER_WINDOW_ABOVE,MsgMournhollowTamGaret);
 else
   BlackmereSay(ACTOR_PARTY_LEADER,MsgMournhollowTamGaret);
 BlackmereSay(ACTOR_FIRST_PLACED,MsgMournhollowTamFather);
 BlackmereSay(ACTOR_FIRST_PLACED,MsgMournhollowTamTrail);
 GameFlag_Set(FLAG_MOURNHOLLOW_TAM_ACCOUNT);
 Event_End();
}
/* Written accounts let the party investigate without pressing detainees to
 * speak. Keep physical records and verbal testimony independently tracked. */
static void IntakeScraps(void) { Read(FLAG_GAOL_INTAKE_SCRAPS,MsgWeyardGaolScraps); }
static void WardMarks(void) { Read(FLAG_GAOL_WARD_MARKS,MsgWeyardGaolWardMarks); }
static void IntakeLever(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_GAOL_INTAKE_OPEN)) FieldMessage_Show(MsgWeyardGaolAlreadyOpen,1);
 else if (!GameFlag_Get(FLAG_GAOL_INTAKE_LEDGER)) {
   FieldMessage_Show((GameFlag_Get(FLAG_GAOL_INTAKE_WITNESS) || GameFlag_Get(FLAG_GAOL_INTAKE_SCRAPS)) ? MsgWeyardGaolNeedLedger : MsgWeyardGaolNeedEvidence,1);
 } else if (!GameFlag_Get(FLAG_GAOL_INTAKE_WITNESS) && !GameFlag_Get(FLAG_GAOL_INTAKE_SCRAPS)) FieldMessage_Show(MsgWeyardGaolNeedAccount,1);
 else { Apply(sIntakeOpen); GameFlag_Set(FLAG_GAOL_INTAKE_OPEN); Event_PlaySong(SE_SWITCH); FieldMessage_Show(MsgWeyardGaolOpened,1); }
 Event_End();
}
static void WardSelector(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_GAOL_WARD_RELEASED)) {
  FieldMessage_Show(MsgWeyardGaolWardBothOpen,1); Event_End(); return;
 }
 if (GameFlag_Get(FLAG_GAOL_WARD_EAST)) { Apply(sWardWest); GameFlag_Clear(FLAG_GAOL_WARD_EAST); FieldMessage_Show(MsgWeyardGaolWest,1); }
 else { Apply(sWardEast); GameFlag_Set(FLAG_GAOL_WARD_EAST); FieldMessage_Show(MsgWeyardGaolEast,1); }
 Event_PlaySong(SE_SWITCH); Event_End();
}
static void WardRelease(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_GAOL_WARD_RELEASED)) FieldMessage_Show(MsgWeyardGaolAlreadyOpen,1);
 else if (!GameFlag_Get(FLAG_GAOL_WARD_LEDGER)) {
   FieldMessage_Show((GameFlag_Get(FLAG_GAOL_WARD_WITNESS) || GameFlag_Get(FLAG_GAOL_WARD_MARKS)) ? MsgWeyardGaolNeedLedger : MsgWeyardGaolNeedEvidence,1);
 } else if (!GameFlag_Get(FLAG_GAOL_WARD_WITNESS) && !GameFlag_Get(FLAG_GAOL_WARD_MARKS)) FieldMessage_Show(MsgWeyardGaolNeedAccount,1);
 else { Apply(sWardRelease); Apply(sWardBoth); GameFlag_Set(FLAG_GAOL_WARD_RELEASED); Event_PlaySong(SE_SWITCH); FieldMessage_Show(MsgWeyardGaolWardBothOpen,1); }
 Event_End();
}
/* The former release control is a broken linkage; the working control
 * is in the service room reached through the eastern ward. */
static void WardReleaseGuide(void) { Event_Start(); FieldMessage_Show(GameFlag_Get(FLAG_GAOL_WARD_RELEASED)?MsgWeyardGaolAlreadyOpen:MsgGaolWardReleaseMoved,1); Event_End(); }
static void WardMarksGuide(void) { Event_Start(); FieldMessage_Show(MsgGaolWardMarksMoved,1); Event_End(); }
static void WardEnd(void) { Event_Start(); FieldMessage_Show(MsgWeyardGaolEnd,1); Event_End(); }
static const struct SceneEntrance intakeEntrances[]={{1,CONDITION_ALWAYS,248,0,440,FACING_NORTH,0,-1,-1,-1,-1,0},{2,CONDITION_ALWAYS,248,0,120,FACING_SOUTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const struct SceneEntrance wardEntrances[]={{1,CONDITION_ALWAYS,248,0,584,FACING_NORTH,0,-1,-1,-1,-1,0},{2,CONDITION_ALWAYS,248,0,184,FACING_SOUTH,0,-1,-1,-1,-1,0},{3,CONDITION_ALWAYS,616,0,552,FACING_NORTH,0,-1,-1,-1,-1,0},{4,CONDITION_ALWAYS,256,0,232,FACING_NORTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const u32 intakeExits[]={SCENE_EXITS(GaolIntake),SCENE_EXIT(1,Blackmere,7),SCENE_EXIT(2,GaolWard,1),SCENE_EXITS_END};
static const u32 wardExits[]={SCENE_EXITS(GaolWard),SCENE_EXIT(1,GaolIntake,2),SCENE_EXIT(2,GaolArchive,1),SCENE_EXIT(3,GaolServiceLower,1),SCENE_EXITS_END};
static const struct ActorTemplate intakeActors[]={{SPRITE_MAN_WITH_DARK_HAIR,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(392),0,PIXELS(200),FACING_SOUTH,TALK_FACING_KEEP,0},{SCENE_TABLE_END}};
static const struct ActorTemplate wardActors[]={{SPRITE_BOY_WITH_FAIR_HAIR,FLAG_MOURNHOLLOW_TAM_ACCOUNT,MOVEMENT_TYPE_STAND,PIXELS(408),0,PIXELS(264),FACING_SOUTH,TALK_FACING_KEEP,0},
 {SPRITE_WARRIOR_IN_GOLDEN_HELMET,FLAG_GAOL_CAPTAIN_BEATEN,MOVEMENT_TYPE_STAND,PIXELS(256),0,PIXELS(196),FACING_SOUTH,TALK_FACING_KEEP,0},{SCENE_TABLE_END}};
static const struct Trigger intakeTriggers[]={
 {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{TRIGGER_EXIT,2,IF_FLAG_SET(FLAG_GAOL_INTAKE_OPEN),2},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),50,CONDITION_ALWAYS,EVENT(IntakeLedger)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT(IntakeWitness)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),51,CONDITION_ALWAYS,EVENT(IntakeWitness)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),52,CONDITION_ALWAYS,EVENT(IntakeLever)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),55,CONDITION_ALWAYS,EVENT(IntakeScraps)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT(IntakeThought)},{TRIGGERS_END}};
#include "gaol_captain.inc"
static const struct Trigger wardTriggers[]={
 {TRIGGER_STEP,GAOL_CAPTAIN_STEP,FLAG_GAOL_CAPTAIN_BEATEN,EVENT(GaolCaptain_Meet)},
 {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{TRIGGER_EXIT,2,IF_FLAG_SET(FLAG_GAOL_WARD_RELEASED),2},
 {TRIGGER_EXIT,3,IF_FLAG_SET(FLAG_GAOL_WARD_RELEASED),3},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),50,CONDITION_ALWAYS,EVENT(WardLedger)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED,IF_FLAG_SET(FLAG_GAOL_WARD_RELEASED),EVENT(WardTamAccount)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT(WardWitness)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),51,CONDITION_ALWAYS,EVENT(WardWitness)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),52,CONDITION_ALWAYS,EVENT(WardSelector)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),53,CONDITION_ALWAYS,EVENT(WardRelease)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),54,CONDITION_ALWAYS,EVENT(WardEnd)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),55,CONDITION_ALWAYS,EVENT(WardMarks)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),56,CONDITION_ALWAYS,EVENT(WardReleaseGuide)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),57,CONDITION_ALWAYS,EVENT(WardMarksGuide)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,IF_FLAG_SET(FLAG_GAOL_WARD_RELEASED),MSGNO(MsgWeyardGaolWardFreedMind)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT(WardThought)},{TRIGGERS_END}};
#include "gaol_service_lower.inc"
#include "gaol_detention.inc"
/* Blackmere: civic space with native depot and residential access. */
static void BlackmereSay(s32 actor,s32 msg) {
 Event_SetMessageId(msg); Event_ShowMessageAndWait(actor,0);
}
/* First world entrance only. All movement uses the native actor event API.
 * The amount is stored in its own save-backed flag byte, never inferred
 * from the purse after the party has bought or sold anything. */
#define BLACKMERE_THIEF (ACTOR_FIRST_PLACED+5)
#define BLACKMERE_HOME_THIEF (ACTOR_FIRST_PLACED+1)
static s32 BlackmereTheftResolved(void) {
 return GameFlag_Get(FLAG_BLACKMERE_THEFT_RECLAIMED) || GameFlag_Get(FLAG_BLACKMERE_THEFT_MERCY);
}
static void BlackmereTheftArrival(void) {
 s32 amount;
 if (GameFlag_Get(FLAG_BLACKMERE_THEFT_SEEN) ||
     gSaveBlock.entrance!=1 || GameFlag_Get(FLAG_KEEP_PARTY_POSITION)) {
   if (Actor_GetById(BLACKMERE_THIEF)) Actor_ReleaseById(BLACKMERE_THIEF);
   return;
 }
 if (!Actor_GetById(BLACKMERE_THIEF) || !Actor_GetById(gSaveBlock.leaderActorId)) return;
 Event_Start();
 MapGrid_CenterOnFollowedPoint(); WaitFrames(1);
 Event_StartScreenTransition(); Event_WaitTransitionFrames();
 Actor_SetSpeed(BLACKMERE_THIEF,0x20000,0x10000);
 Actor_WalkToAndWait(BLACKMERE_THIEF,232,352);
 Actor_ShowEmote(gSaveBlock.leaderActorId,EMOTE_IN_FRONT|EMOTE_WINCE,12);
 amount=BlackmereTheftAmount(gSaveBlock.coins);
 Party_AdjustCoins(-amount);
 GameFlag_SetByte(FLAG_BLACKMERE_THEFT_AMOUNT,amount);
 GameFlag_Set(FLAG_BLACKMERE_THEFT_SEEN);
 Actor_WalkToAndWait(BLACKMERE_THIEF,216,352);
 BlackmereSay(BLACKMERE_THIEF,MsgWeyardBlackmereTheftBump);
 Actor_WalkToAndWait(BLACKMERE_THIEF,216,360);
 Actor_WalkToAndWait(BLACKMERE_THIEF,88,360);
 Actor_WalkToAndWait(BLACKMERE_THIEF,88,344);
 Actor_ReleaseById(BLACKMERE_THIEF);
 if (GameFlag_Get(FLAG_IN_PARTY(GARET))) BlackmereSay(ACTOR_GARET|SPEAKER_WINDOW_ABOVE,MsgWeyardBlackmereTheftGaret);
 else FieldMessage_Show(MsgWeyardBlackmereTheftNotice,1);
 FieldMessage_Show(amount==50?MsgWeyardBlackmereTheftFifty:amount?MsgWeyardBlackmereTheftShort:MsgWeyardBlackmereTheftEmpty,1);
 Event_End();
}
/* Both independent accounts are needed. Never promise food or reveal the
 * family's identity. Declining leaves the choice available; no reward yet. */
static void BlackmereWitness(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_BLACKMERE_ACCOUNT_RECORDED)) {
   if (GameFlag_Get(FLAG_OSSUARY_WEST_READ) && GameFlag_Get(FLAG_OSSUARY_EAST_READ) &&
       !GameFlag_Get(FLAG_OSSUARY_ACCOUNT_SHARED)) {
     BlackmereSay(ACTOR_PARTY_LEADER,MsgWeyardOssuaryAccountIsaac);
     BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardOssuaryAccountReply);
     GameFlag_Set(FLAG_OSSUARY_ACCOUNT_SHARED);
   } else if (GameFlag_Get(FLAG_OSSUARY_ACCOUNT_SHARED)) {
     if (GameFlag_Get(FLAG_OSSUARY_IMPRESSIONS_COMPARED) &&
         !GameFlag_Get(FLAG_OSSUARY_IMPRESSIONS_SHARED)) {
       BlackmereSay(ACTOR_PARTY_LEADER,MsgWeyardOssuaryImpressionsReport);
       BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardOssuaryImpressionsReply);
       GameFlag_Set(FLAG_OSSUARY_IMPRESSIONS_SHARED);
     } else BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardOssuaryAccountRepeat);
   } else BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardBlackmereAccountRepeat);
 } else if (GameFlag_Get(FLAG_BLACKMERE_WITNESS) && GameFlag_Get(FLAG_BLACKMERE_NOTICE_READ)) {
   BlackmereSay(ACTOR_PARTY_LEADER,MsgWeyardBlackmereAccountCompare);
   Event_SetMessageId(MsgWeyardBlackmereAccountChoice);
   Event_OpenMessage(ACTOR_FIRST_PLACED,0);
   if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0)==0) {
     BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardBlackmereAccountAccept);
     GameFlag_Set(FLAG_BLACKMERE_ACCOUNT_RECORDED);
   } else {
     BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardBlackmereAccountDecline);
   }
 } else {
   BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardBlackmereWitness);
   GameFlag_Set(FLAG_BLACKMERE_WITNESS);
 }
 Event_End();
}
static void BlackmereNotice(void) {
 Event_Start();
 BlackmereSay(ACTOR_FIRST_PLACED+1,GameFlag_Get(FLAG_BLACKMERE_ACCOUNT_RECORDED)
   ? MsgWeyardBlackmereAccountFamily : MsgWeyardBlackmereNotice);
 GameFlag_Set(FLAG_BLACKMERE_NOTICE_READ);
 if (GameFlag_Get(FLAG_BLACKMERE_THEFT_SEEN) && !BlackmereTheftResolved()) {
   BlackmereSay(ACTOR_FIRST_PLACED+1,MsgWeyardBlackmereTheftWitness);
   GameFlag_Set(FLAG_BLACKMERE_THEFT_WITNESS);
 }
 Event_End();
}
static const struct SceneEntrance blackmereEntrances[]={{1,CONDITION_ALWAYS,232,0,360,FACING_NORTH,0,-1,-1,-1,-1,0},{2,CONDITION_ALWAYS,184,0,344,FACING_SOUTH,0,-1,-1,-1,-1,0},{3,CONDITION_ALWAYS,88,0,152,FACING_SOUTH,0,-1,-1,-1,-1,0},{4,CONDITION_ALWAYS,392,0,120,FACING_SOUTH,0,-1,-1,-1,-1,0},{5,CONDITION_ALWAYS,88,0,344,FACING_SOUTH,0,-1,-1,-1,-1,0},{6,CONDITION_ALWAYS,392,0,344,FACING_SOUTH,0,-1,-1,-1,-1,0},{7,CONDITION_ALWAYS,576,0,344,FACING_NORTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const struct SceneEntrance depotEntrances[]={{1,CONDITION_ALWAYS,96,0,232,FACING_NORTH,0,-1,-1,-1,-1,0},{2,CONDITION_ALWAYS,136,0,200,FACING_NORTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const u32 blackmereExits[]={SCENE_EXITS(Blackmere),SCENE_EXIT(1,WorldMap,WORLD_MAP_FROM_BLACKMERE),SCENE_EXIT(2,BlackmereDepot,1),SCENE_EXIT(3,BlackmereHome,1),SCENE_EXIT(4,BlackmereClerkHome,1),SCENE_EXIT(5,BlackmereFamilyHome,1),SCENE_EXIT(6,BlackmereWorkshop,1),SCENE_EXIT(7,GaolIntake,1),SCENE_EXITS_END};
static const u32 depotExits[]={SCENE_EXITS(BlackmereDepot),SCENE_EXIT(1,Blackmere,2),SCENE_EXIT(2,GaolIntake,1),SCENE_EXITS_END};
static const struct ActorTemplate blackmereActors[]={
 {SPRITE_MAN_WITH_DARK_HAIR,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(200),0,PIXELS(200),FACING_EAST,TALK_FACING_KEEP,0},
 {SPRITE_WOMAN_IN_BLUE_DRESS,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(296),0,PIXELS(264),FACING_WEST,TALK_FACING_KEEP,0},
 {SPRITE_MAN_IN_GREEN_SHIRT,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(216),0,PIXELS(72),FACING_EAST,TALK_FACING_PARTY,0},
 {SPRITE_OLD_WOMAN,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(264),0,PIXELS(88),FACING_WEST,TALK_FACING_PARTY,0},
 {SPRITE_WOMAN_WITH_PONYTAIL,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(376),0,PIXELS(168),FACING_SOUTH,TALK_FACING_PARTY,0},
 {SPRITE_BOY_WITH_FAIR_HAIR,FLAG_BLACKMERE_THEFT_SEEN,MOVEMENT_TYPE_STAND,PIXELS(232),0,PIXELS(312),FACING_SOUTH,TALK_FACING_KEEP,0},
 /* The lake road. Two guards bar the gaol gate until the depot sends word, then stand beside it. */
 {SPRITE_SOLDIER_IN_SPIKED_HELMET,FLAG_BLACKMERE_DEPOT_COMPARED,MOVEMENT_TYPE_STAND,PIXELS(568),0,PIXELS(360),FACING_NORTH,TALK_FACING_KEEP,0},
 {SPRITE_SOLDIER_IN_SPIKED_HELMET,FLAG_BLACKMERE_DEPOT_COMPARED,MOVEMENT_TYPE_STAND,PIXELS(584),0,PIXELS(360),FACING_NORTH,TALK_FACING_KEEP,0},
 {SPRITE_SOLDIER_IN_SPIKED_HELMET,IF_FLAG_SET(FLAG_BLACKMERE_DEPOT_COMPARED),MOVEMENT_TYPE_STAND,PIXELS(552),0,PIXELS(360),FACING_EAST,TALK_FACING_KEEP,0},
 {SPRITE_SOLDIER_IN_SPIKED_HELMET,IF_FLAG_SET(FLAG_BLACKMERE_DEPOT_COMPARED),MOVEMENT_TYPE_STAND,PIXELS(600),0,PIXELS(360),FACING_WEST,TALK_FACING_KEEP,0},
 {SPRITE_WOMAN_IN_GREEN_APRON,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(552),0,PIXELS(120),FACING_SOUTH,TALK_FACING_PARTY,0},
 {SPRITE_MAN_CARRYING_A_PACK,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(616),0,PIXELS(232),FACING_WEST,TALK_FACING_PARTY,0},
 {SPRITE_GIRL_IN_PINK,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(616),0,PIXELS(168),FACING_EAST,TALK_FACING_PARTY,0},
 {SPRITE_YOUNG_MAN_WITH_BROWN_HAIR,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(504),0,PIXELS(328),FACING_EAST,TALK_FACING_PARTY,0},
 {SPRITE_YOUNG_WOMAN_IN_GREEN,FLAG_BLACKMERE_WRAITH_SEEN,MOVEMENT_TYPE_STAND,PIXELS(736),0,PIXELS(132),FACING_WEST,TALK_FACING_KEEP,0},
 {SCENE_TABLE_END}};
/* Receipts are volunteered only after the anonymous archive report. Mind Read
 * remains private and cannot substitute for either physical tally. */
static void BlackmereYardTally(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_BLACKMERE_YARD_TALLY)) {
   BlackmereSay(ACTOR_FIRST_PLACED+2,MsgWeyardBlackmereYardRepeat);
 } else {
   BlackmereSay(ACTOR_FIRST_PLACED+2,MsgWeyardBlackmereRationReportPorter);
   BlackmereSay(ACTOR_FIRST_PLACED+2,MsgWeyardBlackmereYardTally);
   GameFlag_Set(FLAG_BLACKMERE_YARD_TALLY);
 }
 Event_End();
}
static void BlackmereDispatchTally(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_BLACKMERE_DISPATCH_TALLY)) {
   BlackmereSay(ACTOR_FIRST_PLACED+4,MsgWeyardBlackmereDispatchRepeat);
 } else {
   BlackmereSay(ACTOR_FIRST_PLACED+4,MsgWeyardBlackmereDispatchAfter);
   BlackmereSay(ACTOR_FIRST_PLACED+4,MsgWeyardBlackmereDispatchTally);
   GameFlag_Set(FLAG_BLACKMERE_DISPATCH_TALLY);
 }
 Event_End();
}
/* The town beside the lake. Everyone here tells the depot's version aloud and
 * keeps the truth to themselves until the gaol archive has been read. */
enum { BLACKMERE_GUARD_SHUT=ACTOR_FIRST_PLACED+6, BLACKMERE_GUARD_SHUT_EAST, BLACKMERE_GUARD_ASIDE, BLACKMERE_GUARD_ASIDE_EAST,
       BLACKMERE_INNKEEPER, BLACKMERE_TRADER, BLACKMERE_GIRL, BLACKMERE_BROTHER, BLACKMERE_WRAITH };
enum { BLACKMERE_TRADER_STOCK=24, BLACKMERE_DOCK_STEP=0x20 };
static void BlackmereInnkeeper(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_GAOL_ARCHIVE_READ)) {
   BlackmereSay(BLACKMERE_INNKEEPER,MsgBlackmereInnOpen);
   Inn_CheckIn(INN_BLACKMERE,BLACKMERE_INNKEEPER);
 } else BlackmereSay(BLACKMERE_INNKEEPER,MsgBlackmereInnShut);
 Event_End();
}
static void BlackmereTrader(void) {
 Event_Start();
 BlackmereSay(BLACKMERE_TRADER,GameFlag_Get(FLAG_GAOL_ARCHIVE_READ)?MsgBlackmereTraderAfter:MsgBlackmereTrader);
 Shop_Run(BLACKMERE_TRADER_STOCK,BLACKMERE_TRADER);
 Event_End();
}
/* The first step onto the dock: a black figure is standing on the water, and
 * is gone. Only Ivan is sure of it. No name, no battle, and no gate. */
static void BlackmereWraith(void) {
 s32 i;
 if (GameFlag_Get(FLAG_BLACKMERE_WRAITH_SEEN) || !Actor_GetById(BLACKMERE_WRAITH)) return;
 Event_Start();
 Actor_FaceDirection(ACTOR_PARTY_LEADER,FACING_EAST,0);
 Event_WaitFrames(60);
 for (i=0;i<6;i++) {
   Actor_ConfigureSpriteColor(BLACKMERE_WRAITH,SPRITE_COLOR_HIDDEN);
   Event_WaitFrames(3+i);
   Actor_ConfigureSpriteColor(BLACKMERE_WRAITH,SPRITE_COLOR_BLACK);
   Event_WaitFrames(6-i);
 }
 Actor_ReleaseById(BLACKMERE_WRAITH);
 GameFlag_Set(FLAG_BLACKMERE_WRAITH_SEEN);
 Event_WaitFrames(30);
 if (GameFlag_Get(FLAG_IN_PARTY(IVAN))) {
   BlackmereSay(ACTOR_IVAN|SPEAKER_WINDOW_ABOVE,MsgBlackmereWraithIvan);
   if (GameFlag_Get(FLAG_IN_PARTY(GARET))) {
     BlackmereSay(ACTOR_GARET|SPEAKER_WINDOW_ABOVE,MsgBlackmereWraithGaret);
     BlackmereSay(ACTOR_IVAN|SPEAKER_WINDOW_ABOVE,MsgBlackmereWraithIvanSure);
   }
 } else FieldMessage_Show(MsgBlackmereWraithStill,1);
 Event_End();
}
/* The archive names what the depot did, so its guards leave the gate and the
 * town lights its windows. */
static void BlackmereLakeside(void) {
 if (GameFlag_Get(FLAG_GAOL_ARCHIVE_READ)) {
   Apply(sBlackmereLights);
   if (Actor_GetById(BLACKMERE_GUARD_ASIDE)) Actor_ReleaseById(BLACKMERE_GUARD_ASIDE);
   if (Actor_GetById(BLACKMERE_GUARD_ASIDE_EAST)) Actor_ReleaseById(BLACKMERE_GUARD_ASIDE_EAST);
 }
 if (!Actor_GetById(BLACKMERE_WRAITH)) return;
 if (GameFlag_Get(FLAG_DARK_RIFT_KARIS_BEATEN)) Actor_ReleaseById(BLACKMERE_WRAITH);
 else Actor_ConfigureSpriteColor(BLACKMERE_WRAITH,SPRITE_COLOR_BLACK);
}
static const struct Trigger blackmereTriggers[]={
 {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{TRIGGER_EXIT,2,CONDITION_ALWAYS,2},{TRIGGER_EXIT,3,CONDITION_ALWAYS,3},{TRIGGER_EXIT,4,CONDITION_ALWAYS,4},{TRIGGER_EXIT,5,CONDITION_ALWAYS,5},{TRIGGER_EXIT,6,CONDITION_ALWAYS,6},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT(BlackmereWitness)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED+1,CONDITION_ALWAYS,EVENT(BlackmereNotice)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,IF_FLAG_SET(FLAG_OSSUARY_IMPRESSIONS_SHARED),MSGNO(MsgWeyardBlackmereImpressionsThought)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,MSGNO(MsgWeyardBlackmereWitnessThought)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED+1,CONDITION_ALWAYS,MSGNO(MsgWeyardBlackmereNoticeThought)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED+2,IF_FLAG_SET(FLAG_GAOL_REPORT_SHARED),EVENT(BlackmereYardTally)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED+2,CONDITION_ALWAYS,MSGNO(MsgWeyardBlackmereRationPorter)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED+3,IF_FLAG_SET(FLAG_BLACKMERE_RATIONS_RECONCILED),MSGNO(MsgWeyardBlackmereElderRationReceived)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED+3,IF_FLAG_SET(FLAG_GAOL_ARCHIVE_READ),MSGNO(MsgBlackmereElderAfter)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED+3,CONDITION_ALWAYS,MSGNO(MsgWeyardBlackmereRationElder)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED+2,IF_FLAG_SET(FLAG_GAOL_REPORT_SHARED),MSGNO(MsgWeyardBlackmereRationReportThought)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED+2,CONDITION_ALWAYS,MSGNO(MsgWeyardBlackmereRationPorterThought)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED+3,IF_FLAG_SET(FLAG_BLACKMERE_RATIONS_RECONCILED),MSGNO(MsgWeyardBlackmereElderRationThought)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED+3,CONDITION_ALWAYS,MSGNO(MsgWeyardBlackmereRationElderThought)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED+4,IF_FLAG_SET(FLAG_GAOL_REPORT_SHARED),EVENT(BlackmereDispatchTally)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED+4,CONDITION_ALWAYS,MSGNO(MsgWeyardBlackmereDispatchBefore)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED+4,IF_FLAG_SET(FLAG_GAOL_REPORT_SHARED),MSGNO(MsgWeyardBlackmereDispatchAfterMind)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED+4,CONDITION_ALWAYS,MSGNO(MsgWeyardBlackmereDispatchBeforeMind)},
 {TRIGGER_EXIT,7,IF_FLAG_SET(FLAG_BLACKMERE_DEPOT_COMPARED),7},
 {TRIGGER_STEP,BLACKMERE_DOCK_STEP,FLAG_BLACKMERE_WRAITH_SEEN,EVENT(BlackmereWraith)},
 {TRIGGER_TALK,BLACKMERE_INNKEEPER,CONDITION_ALWAYS,EVENT(BlackmereInnkeeper)},
 {TRIGGER_TALK,BLACKMERE_TRADER,CONDITION_ALWAYS,EVENT(BlackmereTrader)},
 {TRIGGER_TALK,BLACKMERE_GUARD_SHUT,CONDITION_ALWAYS,MSGNO(MsgBlackmereGuardShut)},
 {TRIGGER_TALK,BLACKMERE_GUARD_SHUT_EAST,CONDITION_ALWAYS,MSGNO(MsgBlackmereGuardShutEast)},
 {TRIGGER_TALK,BLACKMERE_GUARD_ASIDE,CONDITION_ALWAYS,MSGNO(MsgBlackmereGuardOpen)},
 {TRIGGER_TALK,BLACKMERE_GUARD_ASIDE_EAST,CONDITION_ALWAYS,MSGNO(MsgBlackmereGuardOpen)},
 {TRIGGER_TALK,BLACKMERE_GIRL,IF_FLAG_SET(FLAG_GAOL_ARCHIVE_READ),MSGNO(MsgBlackmereGirlAfter)},
 {TRIGGER_TALK,BLACKMERE_GIRL,CONDITION_ALWAYS,MSGNO(MsgBlackmereGirl)},
 {TRIGGER_TALK,BLACKMERE_BROTHER,IF_FLAG_SET(FLAG_GAOL_ARCHIVE_READ),MSGNO(MsgBlackmereBrotherAfter)},
 {TRIGGER_TALK,BLACKMERE_BROTHER,CONDITION_ALWAYS,MSGNO(MsgBlackmereBrother)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),BLACKMERE_GUARD_SHUT,CONDITION_ALWAYS,MSGNO(MsgBlackmereGuardMind)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),BLACKMERE_GUARD_ASIDE,CONDITION_ALWAYS,MSGNO(MsgBlackmereGuardMind)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),BLACKMERE_GUARD_SHUT_EAST,CONDITION_ALWAYS,MSGNO(MsgBlackmereGuardEastMind)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),BLACKMERE_GUARD_ASIDE_EAST,CONDITION_ALWAYS,MSGNO(MsgBlackmereGuardEastMind)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),BLACKMERE_INNKEEPER,IF_FLAG_SET(FLAG_GAOL_ARCHIVE_READ),MSGNO(MsgBlackmereInnMindAfter)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),BLACKMERE_INNKEEPER,CONDITION_ALWAYS,MSGNO(MsgBlackmereInnMind)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),BLACKMERE_TRADER,CONDITION_ALWAYS,MSGNO(MsgBlackmereTraderMind)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),BLACKMERE_GIRL,IF_FLAG_SET(FLAG_GAOL_ARCHIVE_READ),MSGNO(MsgBlackmereGirlMindAfter)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),BLACKMERE_GIRL,CONDITION_ALWAYS,MSGNO(MsgBlackmereGirlMind)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),BLACKMERE_BROTHER,IF_FLAG_SET(FLAG_GAOL_ARCHIVE_READ),MSGNO(MsgBlackmereBrotherMindAfter)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),BLACKMERE_BROTHER,CONDITION_ALWAYS,MSGNO(MsgBlackmereBrotherMind)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),54,IF_FLAG_SET(FLAG_GAOL_ARCHIVE_READ),MSGNO(MsgBlackmereInnDoorOpen)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),54,CONDITION_ALWAYS,MSGNO(MsgBlackmereInnDoor)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),55,CONDITION_ALWAYS,MSGNO(MsgBlackmereEmptyHouse)},
 {TRIGGERS_END}};
/* The clerk will not demand names; the ledger and anonymous account
 * establish only a discrepancy, not its author or a resolved town crisis. */
static void DepotLedger(void) { Read(FLAG_BLACKMERE_DEPOT_LEDGER,MsgWeyardBlackmereDepotLedger); }
static void DepotClerk(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_BLACKMERE_DEPOT_COMPARED)) {
   BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardBlackmereDepotRepeat);
 } else if (GameFlag_Get(FLAG_BLACKMERE_DEPOT_LEDGER) && GameFlag_Get(FLAG_BLACKMERE_ACCOUNT_RECORDED)) {
   BlackmereSay(ACTOR_PARTY_LEADER,MsgWeyardBlackmereDepotCompare);
   BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardBlackmereDepotReply);
   GameFlag_Set(FLAG_BLACKMERE_DEPOT_COMPARED);
 } else {
   BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardBlackmereDepotClerk);
 }
 Event_End();
}
static const struct ActorTemplate depotActors[]={
 {SPRITE_MAN_WITH_DARK_HAIR,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(136),0,PIXELS(168),FACING_SOUTH,TALK_FACING_KEEP,0},{SCENE_TABLE_END}};
/* The clerk can guide the party to the nearby detention facility only
 * after their independent records agree. The intake exit returns here. */
/* A completed archive investigation has a civic consequence. Share only
 * the location and discrepancy, never the detainees' names. Declining
 * leaves the report available and does not prevent returning to the gaol. */
static void DepotGaolEscort(void);
static void DepotArchiveReport(void) {
 if (!GameFlag_Get(FLAG_BLACKMERE_DEPOT_COMPARED)) { DepotClerk(); return; }
 if (!GameFlag_Get(FLAG_GAOL_ARCHIVE_READ) || GameFlag_Get(FLAG_GAOL_REPORT_SHARED)) {
   DepotGaolEscort(); return;
 }
 Event_Start();
 BlackmereSay(ACTOR_PARTY_LEADER,MsgWeyardGaolReportIsaac);
 Event_SetMessageId(MsgWeyardGaolReportChoice);
 Event_OpenMessage(ACTOR_FIRST_PLACED,0);
 if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0)==0) {
   BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardGaolReportAccept);
   GameFlag_Set(FLAG_GAOL_REPORT_SHARED);
   Event_End();
 } else {
   BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardGaolReportDecline);
   Event_End();
   DepotGaolEscort();
 }
}
static void DepotGaolEscort(void) {
 if (!GameFlag_Get(FLAG_BLACKMERE_DEPOT_COMPARED)) return;
 Event_Start();
 Event_SetMessageId(MsgWeyardBlackmereGaolChoice);
 Event_OpenMessage(ACTOR_FIRST_PLACED,0);
 if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0)==0) {
   Event_PlaySong(SE_MAP_EXIT);
   Import_EventSetExitRequest(2);
 }
 Event_End();
}
/* No one is promised a restored name or a complete solution to the shortage.
 * The independent counts justify releasing held stock as emergency rations.
 * Preserve escort access on incomplete or previously completed follow-ups. */
static void DepotRationFollowup(void) {
 if (!GameFlag_Get(FLAG_BLACKMERE_DEPOT_COMPARED) ||
     !GameFlag_Get(FLAG_GAOL_ARCHIVE_READ) ||
     !GameFlag_Get(FLAG_GAOL_REPORT_SHARED) ||
     GameFlag_Get(FLAG_BLACKMERE_RATIONS_RECONCILED)) {
   DepotArchiveReport(); return;
 }
 Event_Start();
 if (GameFlag_Get(FLAG_BLACKMERE_YARD_TALLY) &&
     GameFlag_Get(FLAG_BLACKMERE_DISPATCH_TALLY)) {
   BlackmereSay(ACTOR_PARTY_LEADER,MsgWeyardBlackmereRationCompare);
   BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardBlackmereRationReleased);
   GameFlag_Set(FLAG_BLACKMERE_RATIONS_RECONCILED);
   Event_End();
 } else {
   BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardBlackmereRationNeedTallies);
   Event_End();
   DepotGaolEscort();
 }
}
static const struct Trigger depotTriggers[]={
 {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),50,CONDITION_ALWAYS,EVENT(DepotLedger)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED,IF_FLAG_SET(FLAG_GAOL_REPORT_SHARED),EVENT(DepotRationFollowup)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED,IF_FLAG_SET(FLAG_GAOL_ARCHIVE_READ),EVENT(DepotArchiveReport)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED,IF_FLAG_SET(FLAG_BLACKMERE_DEPOT_COMPARED),EVENT(DepotGaolEscort)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT(DepotClerk)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,IF_FLAG_SET(FLAG_GAOL_REPORT_SHARED),MSGNO(MsgWeyardGaolReportMind)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,MSGNO(MsgWeyardBlackmereDepotMind)},
 {TRIGGERS_END}};
/* Resident supplies: optional, no testimony or proof is purchased. */
static void HomeResident(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_BLACKMERE_HOME_HELPED)) {
   BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardBlackmereHomeThanksAgain);
 } else {
   BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardBlackmereHomeNeed);
   if (PartyInventory_FindMember(ITEM_HERB)==-1) {
     BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardBlackmereHomeNoHerb);
   } else {
     Event_SetMessageId(MsgWeyardBlackmereHomeChoice);
     Event_OpenMessage(ACTOR_FIRST_PLACED,0);
     if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0)==0 &&
         PartyInventory_FindMember(ITEM_HERB)!=-1) {
       PartyInventory_Remove(ITEM_HERB);
       GameFlag_Set(FLAG_BLACKMERE_HOME_HELPED);
       BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardBlackmereHomeThanks);
     } else BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardBlackmereHomeDecline);
   }
 }
 Event_End();
}
static void HomeTable(void) {
 Event_Start(); FieldMessage_Show(MsgWeyardBlackmereHomeTable,1); Event_End();
}
static const struct SceneEntrance homeEntrances[]={{1,CONDITION_ALWAYS,176,0,280,FACING_NORTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const u32 homeExits[]={SCENE_EXITS(BlackmereHome),SCENE_EXIT(1,Blackmere,3),SCENE_EXITS_END};
static const struct ActorTemplate homeActors[]={
 {SPRITE_OLD_WOMAN,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(136),0,PIXELS(232),FACING_SOUTH,TALK_FACING_PARTY,0},{SCENE_TABLE_END}};
static const struct Trigger homeTriggers[]={
 {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT(HomeResident)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),50,CONDITION_ALWAYS,EVENT(HomeTable)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,IF_FLAG_SET(FLAG_BLACKMERE_HOME_HELPED),MSGNO(MsgWeyardBlackmereHomeMindAfter)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,MSGNO(MsgWeyardBlackmereHomeMind)},
 {TRIGGERS_END}};
/* Evidence archive: two independent physical records unlock the vault.
 * Do not fabricate the identity of the authority behind the orders. */
static void ArchiveLedger(void) { Read(FLAG_GAOL_ARCHIVE_LEDGER,MsgWeyardGaolArchiveLedger); }
static void ArchiveSlip(void) { Read(FLAG_GAOL_ARCHIVE_SLIP,MsgWeyardGaolArchiveSlip); }
static void ArchiveLever(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_GAOL_ARCHIVE_OPEN)) FieldMessage_Show(MsgWeyardGaolAlreadyOpen,1);
 else if (!GameFlag_Get(FLAG_GAOL_ARCHIVE_LEDGER) || !GameFlag_Get(FLAG_GAOL_ARCHIVE_SLIP))
   FieldMessage_Show(MsgWeyardGaolArchiveNeed,1);
 else { Apply(sArchiveOpen); GameFlag_Set(FLAG_GAOL_ARCHIVE_OPEN); Event_PlaySong(SE_SWITCH); FieldMessage_Show(MsgWeyardGaolArchiveOpened,1); }
 Event_End();
}
/* The marginal inventory notes on the two physical records identify a
 * confiscated vest. This is optional and never replaces the Vial or gates
 * the archive investigation. A full bag leaves the reward recoverable. */
static void ArchiveVest(void) {
 if (!GameFlag_Get(FLAG_GAOL_ARCHIVE_READ) ||
     GameFlag_Get(FLAG_GAOL_ARCHIVE_VEST)) return;
 if (!GameFlag_Get(FLAG_GAOL_INTAKE_SCRAPS)) {
   FieldMessage_Show(GameFlag_Get(FLAG_GAOL_WARD_MARKS) ? MsgWeyardGaolLockerNumber : MsgWeyardGaolLockerBoth,0x41);
   return;
 }
 if (!GameFlag_Get(FLAG_GAOL_WARD_MARKS)) {
   FieldMessage_Show(MsgWeyardGaolLockerCode,0x41);
   return;
 }
 if (PartyInventory_Add(ITEM_WARDED_VEST)==-1) {
   FieldMessage_Show(MsgWeyardGaolVestFull,0x41);
 } else {
   GameFlag_Set(FLAG_GAOL_ARCHIVE_VEST);
   FieldMessage_Show(MsgWeyardGaolVestFound,0x41);
 }
}
static void ArchiveRegister(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_GAOL_ARCHIVE_OPEN)) {
   if (!GameFlag_Get(FLAG_GAOL_ARCHIVE_READ)) {
     FieldMessage_Show(MsgWeyardGaolArchiveRegister,0x41);
     GameFlag_Set(FLAG_GAOL_ARCHIVE_READ);
   } else if (GameFlag_Get(FLAG_GAOL_ARCHIVE_REWARD)) {
     FieldMessage_Show(MsgWeyardGaolArchiveRepeat,0x41);
   }
   // Prioritize the evidence-earned equipment over the ordinary consumable
   // when only one inventory slot remains. Both remain independently retryable.
   ArchiveVest();
   if (!GameFlag_Get(FLAG_GAOL_ARCHIVE_REWARD)) {
     if (PartyInventory_Add(ITEM_VIAL)==-1) FieldMessage_Show(MsgWeyardGaolArchiveFull,0x41);
     else { GameFlag_Set(FLAG_GAOL_ARCHIVE_REWARD); FieldMessage_Show(MsgWeyardGaolArchiveReward,0x41); }
   }
 }
 Event_End();
}
static const struct SceneEntrance archiveEntrances[]={{1,CONDITION_ALWAYS,248,0,408,FACING_NORTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const u32 archiveExits[]={SCENE_EXITS(GaolArchive),SCENE_EXIT(1,GaolWard,2),SCENE_EXITS_END};
static const struct Trigger archiveTriggers[]={
 {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),50,CONDITION_ALWAYS,EVENT(ArchiveLedger)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),51,CONDITION_ALWAYS,EVENT(ArchiveSlip)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),52,CONDITION_ALWAYS,EVENT(ArchiveLever)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),53,IF_FLAG_SET(FLAG_GAOL_ARCHIVE_OPEN),EVENT(ArchiveRegister)},
 {TRIGGERS_END}};
/* Ossuary: the archive identifies the burial site; return routes stay open. */
static const struct SceneEntrance ossuaryGalleryEntrances[]={
 {1,CONDITION_ALWAYS,232,0,344,FACING_NORTH,0,-1,-1,-1,-1,0},
 {2,CONDITION_ALWAYS,232,0,88,FACING_SOUTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const struct SceneEntrance ossuaryVaultEntrances[]={
 {1,CONDITION_ALWAYS,104,0,296,FACING_NORTH,0,-1,-1,-1,-1,0},
 {2,CONDITION_ALWAYS,312,0,184,FACING_WEST,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const u32 ossuaryGalleryExits[]={SCENE_EXITS(OssuaryGallery),SCENE_EXIT(1,OssuaryVault,1),SCENE_EXIT(2,WorldMap,WORLD_MAP_FROM_OSSUARY),SCENE_EXITS_END};
static const u32 ossuaryVaultExits[]={SCENE_EXITS(OssuaryVault),SCENE_EXIT(1,OssuaryGallery,2),SCENE_EXITS_END};
static void OssuaryWest(void) {
 Event_Start();
 FieldMessage_Show(MsgWeyardOssuaryWest,1);
 GameFlag_Set(FLAG_OSSUARY_WEST_READ);
 if (GameFlag_Get(FLAG_OSSUARY_GUARDIAN_CLEARED) &&
     GameFlag_Get(FLAG_MOURNHOLLOW_COTTAGE_READ) &&
     !GameFlag_Get(FLAG_OSSUARY_FATHER_REMEMBERED)) {
   if (GameFlag_Get(FLAG_IN_PARTY(IVAN))) {
     Event_SetMessageId(MsgWeyardOssuaryFatherIvan);
     Event_ShowMessageAndWait(ACTOR_IVAN, 0);
   }
   if (GameFlag_Get(FLAG_IN_PARTY(GARET))) {
     Event_SetMessageId(MsgWeyardOssuaryFatherGaret);
     Event_ShowMessageAndWait(ACTOR_GARET, 0);
   }
   if (GameFlag_Get(FLAG_IN_PARTY(MIA))) {
     Event_SetMessageId(MsgWeyardOssuaryFatherMia);
     Event_ShowMessageAndWait(ACTOR_MIA, 0);
   }
   if (GameFlag_Get(FLAG_IN_PARTY(IVAN))) {
     Event_SetMessageId(MsgWeyardOssuaryFatherNames);
     Event_ShowMessageAndWait(ACTOR_IVAN, 0);
   }
   if (GameFlag_Get(FLAG_IN_PARTY(MIA))) {
     Event_SetMessageId(MsgWeyardOssuaryFatherLook);
     Event_ShowMessageAndWait(ACTOR_MIA, 0);
   }
   GameFlag_Set(FLAG_OSSUARY_FATHER_REMEMBERED);
 }
 Event_End();
}
static void OssuaryEast(void) { Read(FLAG_OSSUARY_EAST_READ,MsgWeyardOssuaryEast); }
static void OssuaryMemorial(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_OSSUARY_OFFERING_TAKEN)) {
   FieldMessage_Show(MsgWeyardOssuaryRepeat,1);
 } else if (!GameFlag_Get(FLAG_OSSUARY_WEST_READ) || !GameFlag_Get(FLAG_OSSUARY_EAST_READ)) {
   FieldMessage_Show(MsgWeyardOssuaryNeed,1);
 } else {
   FieldMessage_Show(MsgWeyardOssuaryMemory,1);
   Event_SetMessageId(MsgWeyardOssuaryChoice);
   Event_OpenMessage(ACTOR_PARTY_LEADER,0);
   if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0)!=0) {
     FieldMessage_Show(MsgWeyardOssuaryLeave,1);
   } else if (PartyInventory_Add(ITEM_WATER_OF_LIFE)==-1) FieldMessage_Show(MsgWeyardOssuaryFull,1);
   else {
     GameFlag_Set(FLAG_OSSUARY_OFFERING_TAKEN);
     FieldMessage_Show(MsgWeyardOssuaryReward,1);
   }
 }
 Event_End();
}
/* The lower tombs retain two different family marks. Reveal recovers an
 * impression only from beside the corresponding tomb; no names or identities
 * are invented. The record comparison is optional, independent of the fight. */
static void OssuaryRevealImpressions(void) {
 struct Actor *leader=Actor_GetById(ACTOR_PARTY_LEADER);
 s32 x,z;
 if (!leader) return;
 x=leader->x.part.pixel; z=leader->z.part.pixel;
 if (z<216 || z>304) return;
 if (x>=64 && x<=144) GameFlag_Set(FLAG_OSSUARY_WEST_IMPRESSION);
 else if (x>=304 && x<=384) GameFlag_Set(FLAG_OSSUARY_EAST_IMPRESSION);
}
static void OssuaryWestImpression(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_OSSUARY_WEST_COPIED)) {
   FieldMessage_Show(MsgWeyardOssuaryCopiedMark,1);
 } else if (GameFlag_Get(FLAG_OSSUARY_WEST_IMPRESSION)) {
   FieldMessage_Show(MsgWeyardOssuaryWestImpression,1);
   GameFlag_Set(FLAG_OSSUARY_WEST_COPIED);
 } else FieldMessage_Show(MsgWeyardOssuaryImpressionHint,1);
 Event_End();
}
static void OssuaryEastImpression(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_OSSUARY_EAST_COPIED)) {
   FieldMessage_Show(MsgWeyardOssuaryCopiedMark,1);
 } else if (GameFlag_Get(FLAG_OSSUARY_EAST_IMPRESSION)) {
   FieldMessage_Show(MsgWeyardOssuaryEastImpression,1);
   GameFlag_Set(FLAG_OSSUARY_EAST_COPIED);
 } else FieldMessage_Show(MsgWeyardOssuaryImpressionHint,1);
 Event_End();
}
static const struct Trigger ossuaryGalleryTriggers[]={
 {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
 {TRIGGER_EXIT,2,CONDITION_ALWAYS,2},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),50,CONDITION_ALWAYS,EVENT(OssuaryWest)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),51,CONDITION_ALWAYS,EVENT(OssuaryEast)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),55,CONDITION_ALWAYS,EVENT(OssuaryWestImpression)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),56,CONDITION_ALWAYS,EVENT(OssuaryEastImpression)},
 {PSYNERGY_ANYWHERE(ABILITY_REVEAL,PSYNERGY_PHASE_ACTS),0,CONDITION_ALWAYS,EVENT(OssuaryRevealImpressions)},
 {TRIGGERS_END}};
/* The old register and the disturbed eastern grave are independent of
 * the memorial offering. Only the exact three-enemy victory on the scripted
 * return entrance clears the guardian, never a partial retreat or stale result. */
static void OssuaryGuardianReturn(void) {
 if (GameFlag_Get(FLAG_OSSUARY_GUARDIAN_PENDING) &&
     !GameFlag_Get(FLAG_KEEP_PARTY_POSITION) &&
     gSaveBlock.entrance == 2 && gSaveBlock.sequenceResult == 3)
   GameFlag_Set(FLAG_OSSUARY_GUARDIAN_CLEARED);
 GameFlag_Clear(FLAG_OSSUARY_GUARDIAN_PENDING);
}
static void OssuaryRegister(void) {
 Event_Start();
 if (!GameFlag_Get(FLAG_OSSUARY_REGISTER_READ)) {
   FieldMessage_Show(MsgWeyardOssuaryRegister,1);
   FieldMessage_Show(MsgWeyardOssuaryRegisterIsaac,1);
   FieldMessage_Show(MsgWeyardOssuaryCounting, 1);
   if (GameFlag_Get(FLAG_IN_PARTY(GARET))) {
     Event_SetMessageId(MsgWeyardOssuaryGaretCounting);
     Event_ShowMessageAndWait(ACTOR_GARET, 0);
   }
   if (GameFlag_Get(FLAG_IN_PARTY(IVAN))) {
     Event_SetMessageId(MsgWeyardOssuaryIvanCounting);
     Event_ShowMessageAndWait(ACTOR_IVAN, 0);
   }
   GameFlag_Set(FLAG_OSSUARY_REGISTER_READ);
 } else if (GameFlag_Get(FLAG_OSSUARY_IMPRESSIONS_COMPARED))
   FieldMessage_Show(MsgWeyardOssuaryRegisterCompared,1);
 else FieldMessage_Show(MsgWeyardOssuaryRegisterRepeat,1);
 Event_End();
}
static void OssuaryGuardian(void) {
 s16 oldSpecial,oldMusic;
 Event_Start();
 if (GameFlag_Get(FLAG_OSSUARY_GUARDIAN_CLEARED)) {
   if (GameFlag_Get(FLAG_OSSUARY_GUARDIAN_REWARD))
     FieldMessage_Show(MsgWeyardOssuaryGuardianQuiet,1);
   else {
     if (GameFlag_Get(FLAG_IN_PARTY(MIA))) {
       Event_SetMessageId(MsgWeyardOssuaryMiaQuiet);
       Event_ShowMessageAndWait(ACTOR_MIA, 0);
     }
     FieldMessage_Show(MsgWeyardOssuaryNumbersFade, 1);
     FieldMessage_Show(MsgWeyardOssuaryGuardianAfter,1);
     if (PartyInventory_Add(ITEM_SPIRIT_ARMLET)==-1)
       FieldMessage_Show(MsgWeyardOssuaryGuardianFull,1);
     else {
       GameFlag_Set(FLAG_OSSUARY_GUARDIAN_REWARD);
       FieldMessage_Show(MsgWeyardOssuaryGuardianReward,1);
     }
   }
 } else if (!GameFlag_Get(FLAG_OSSUARY_REGISTER_READ) ||
            !GameFlag_Get(FLAG_OSSUARY_WEST_READ) || !GameFlag_Get(FLAG_OSSUARY_EAST_READ)) {
   FieldMessage_Show(MsgWeyardOssuaryGuardianNeed,1);
 } else if (!gFieldWork->encounter && gFieldWork->mode == ACTOR_SYSTEM_MAP && !GameFlag_Get(FLAG_LINK_BATTLE)) {
   Event_SetMessageId(MsgWeyardOssuaryGuardianChoice);
   Event_OpenMessage(ACTOR_PARTY_LEADER,0);
   if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0)==0) {
     oldSpecial=gSaveBlock.special; oldMusic=gSaveBlock.battleMusic;
     Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_OSSUARY_GUARDIAN,0);
     if (gFieldWork->encounter == FORMATION_OSSUARY_GUARDIAN) {
       gSaveBlock.special=(u16)(s32)&ResourceId_SolSanctumBackdrop;
       gSaveBlock.sequenceResult=0;
       GameFlag_Set(FLAG_OSSUARY_GUARDIAN_PENDING);
       Event_SetAfterBattleDestination((s32)&SceneId_OssuaryVault,2);
       Event_SetDefeatDestination(-1,-1);
       Battle_SetType(BATTLE_TYPE_SCRIPTED);
     } else {
       gFieldWork->encounter=0; gSaveBlock.special=oldSpecial; gSaveBlock.battleMusic=oldMusic;
     }
   }
 }
 Event_End();
}
/* The two revealed marks are sufficient. Retain compared saves. */
static s32 OssuaryVigilMarksReady(void) {
 return GameFlag_Get(FLAG_OSSUARY_IMPRESSIONS_COMPARED) ||
        (GameFlag_Get(FLAG_OSSUARY_WEST_IMPRESSION) &&
         GameFlag_Get(FLAG_OSSUARY_EAST_IMPRESSION));
}
static void OssuaryVigilReward(void) {
 if (!OssuaryVigilMarksReady() ||
     !GameFlag_Get(FLAG_OSSUARY_GUARDIAN_CLEARED) ||
     GameFlag_Get(FLAG_OSSUARY_VIGIL_CLAIMED)) return;
 Event_Start();
 if (PartyInventory_Add(ITEM_VIGIL_RING)==-1)
   FieldMessage_Show(MsgWeyardOssuaryVigilFull,1);
 else {
   GameFlag_Set(FLAG_OSSUARY_VIGIL_CLAIMED);
   FieldMessage_Show(MsgWeyardOssuaryVigilRing,1);
 }
 Event_End();
}
/* Keep the earned flag and existing reward; direct the party to the actual crypt. */
static void OssuaryVigilHint(void) {
 if (!OssuaryVigilMarksReady() ||
     !GameFlag_Get(FLAG_OSSUARY_GUARDIAN_CLEARED) ||
     GameFlag_Get(FLAG_OSSUARY_VIGIL_CLAIMED)) return;
 Event_Start(); FieldMessage_Show(MsgWeyardOssuaryCryptHint,1); Event_End();
}
static void OssuaryRegisterWithImpressions(void) {
 OssuaryRegister();
 /* Preserve the existing downstream clerk reward while the merged family
  * story is being integrated. Revealing both marks replaces copying. */
 if (OssuaryVigilMarksReady() &&
     GameFlag_Get(FLAG_OSSUARY_WEST_READ) &&
     GameFlag_Get(FLAG_OSSUARY_EAST_READ))
   GameFlag_Set(FLAG_OSSUARY_IMPRESSIONS_COMPARED);
 OssuaryVigilHint();
}
static void OssuaryNamelessCrypt(void) {
 if (OssuaryVigilMarksReady() &&
     GameFlag_Get(FLAG_OSSUARY_GUARDIAN_CLEARED) &&
     !GameFlag_Get(FLAG_OSSUARY_VIGIL_CLAIMED)) {
   OssuaryVigilReward();
   return;
 }
 Event_Start();
 if (GameFlag_Get(FLAG_OSSUARY_VIGIL_CLAIMED))
   FieldMessage_Show(MsgWeyardOssuaryCryptEmpty,1);
 else if (OssuaryVigilMarksReady())
   FieldMessage_Show(MsgWeyardOssuaryCryptGuarded,1);
 else FieldMessage_Show(MsgWeyardOssuaryNamelessCrypt,1);
 Event_End();
}
static void OssuarySealedGrave(void) {
 Event_Start();
 FieldMessage_Show(MsgWeyardOssuarySealedGrave,1);
 Event_End();
}
static const struct Trigger ossuaryVaultTriggers[]={
 {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),52,CONDITION_ALWAYS,EVENT(OssuaryMemorial)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),53,CONDITION_ALWAYS,EVENT(OssuaryGuardian)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),54,CONDITION_ALWAYS,EVENT(OssuaryRegisterWithImpressions)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),55,CONDITION_ALWAYS,EVENT(OssuaryNamelessCrypt)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),57,CONDITION_ALWAYS,EVENT(OssuarySealedGrave)},
 {TRIGGERS_END}};
static const struct ActorTemplate noActors[]={{SCENE_TABLE_END}};

/* BlackmereClerkHome: independent residential scene; exit returns to its own doorstep. */
static void ClerkHomeTalk(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_MOURNHOLLOW_CLERK_COMPARED)) {
   if (GameFlag_Get(FLAG_OSSUARY_IMPRESSIONS_SHARED) &&
       !GameFlag_Get(FLAG_MOURNHOLLOW_JOINT_REVIEW)) {
     BlackmereSay(ACTOR_PARTY_LEADER,MsgWeyardMournhollowJointIsaac);
     BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardMournhollowJointClerk);
     GameFlag_Set(FLAG_MOURNHOLLOW_JOINT_REVIEW);
   } else if (GameFlag_Get(FLAG_MOURNHOLLOW_JOINT_REVIEW))
     BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardMournhollowJointRepeat);
   else BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardMournhollowClerkRepeat);
 } else if (GameFlag_Get(FLAG_MOURNHOLLOW_RECONSTRUCTED)) {
   BlackmereSay(ACTOR_PARTY_LEADER,MsgWeyardMournhollowClerkIsaac);
   BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardMournhollowClerkOffer);
   Event_SetMessageId(MsgWeyardMournhollowClerkChoice);
   Event_OpenMessage(ACTOR_FIRST_PLACED,0);
   if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0)==0) {
     /* Eventforge R585: the existing consent gate still controls the testimony. */
     BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardMournhollowClerkCompare);
     if (GameFlag_Get(FLAG_IN_PARTY(IVAN)))
       BlackmereSay(ACTOR_IVAN | SPEAKER_WINDOW_ABOVE,MsgMournhollowClerkIvan);
     BlackmereSay(ACTOR_FIRST_PLACED,MsgMournhollowClerkOfficers);
     if (GameFlag_Get(FLAG_IN_PARTY(GARET)))
       BlackmereSay(ACTOR_GARET | SPEAKER_WINDOW_ABOVE,MsgMournhollowClerkGaret);
     BlackmereSay(ACTOR_FIRST_PLACED,MsgMournhollowClerkGaol);
     BlackmereSay(ACTOR_PARTY_LEADER,MsgWeyardMournhollowClerkReply);
     GameFlag_Set(FLAG_MOURNHOLLOW_CLERK_COMPARED);
   } else BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardMournhollowClerkDecline);
 } else BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardBlackmereClerkHomeTalk);
 Event_End();
}
static const struct SceneEntrance clerkhomeEntrances[]={{1,CONDITION_ALWAYS,104,0,200,FACING_NORTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const u32 clerkhomeExits[]={SCENE_EXITS(BlackmereClerkHome),SCENE_EXIT(1,Blackmere,4),SCENE_EXITS_END};
static const struct ActorTemplate clerkhomeActors[]={{SPRITE_MAN_WITH_GLASSES,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(120),0,PIXELS(136),FACING_SOUTH,TALK_FACING_PARTY,0},{SCENE_TABLE_END}};
static const struct Trigger clerkhomeTriggers[]={{TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{TRIGGER_TALK,ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT(ClerkHomeTalk)},{PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,IF_FLAG_SET(FLAG_MOURNHOLLOW_CLERK_COMPARED),MSGNO(MsgWeyardMournhollowClerkComparedMind)},{PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,MSGNO(MsgWeyardBlackmereClerkHomeMind)},{TRIGGERS_END}};

/* BlackmereFamilyHome: independent residential scene; exit returns to its own doorstep. */
static const struct SceneEntrance familyhomeEntrances[]={{1,CONDITION_ALWAYS,208,0,248,FACING_NORTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const u32 familyhomeExits[]={SCENE_EXITS(BlackmereFamilyHome),SCENE_EXIT(1,Blackmere,5),SCENE_EXITS_END};
static const struct ActorTemplate familyhomeActors[]={
 {SPRITE_WOMAN_IN_GREEN_DRESS,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(136),0,PIXELS(200),FACING_SOUTH,TALK_FACING_PARTY,0},
 {SPRITE_BOY_WITH_FAIR_HAIR,IF_FLAG_SET(FLAG_BLACKMERE_THEFT_SEEN),MOVEMENT_TYPE_STAND,PIXELS(216),0,PIXELS(200),FACING_SOUTH,TALK_FACING_PARTY,0},
 {SPRITE_BOY_IN_GREEN,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(120),0,PIXELS(184),FACING_EAST,TALK_FACING_PARTY,0},
 {SPRITE_GIRL_WITH_PIGTAILS,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(232),0,PIXELS(136),FACING_WEST,TALK_FACING_PARTY,0},
 {SCENE_TABLE_END}};
#define BLACKMERE_FAMILY_BROTHER (ACTOR_FIRST_PLACED+2)
#define BLACKMERE_FAMILY_SISTER (ACTOR_FIRST_PLACED+3)
/* Children do not know the party's private investigation. A zero-coin
 * attempt provides no material aid; the independent ration tally still
 * takes precedence over either theft outcome. */
static void BlackmereFamilyChildTalk(s32 actor,s32 hungry,s32 mercy,s32 audit) {
 Event_Start();
 if (GameFlag_Get(FLAG_BLACKMERE_RATIONS_RECONCILED)) BlackmereSay(actor,audit);
 else if (GameFlag_Get(FLAG_BLACKMERE_THEFT_MERCY) && GameFlag_GetByte(FLAG_BLACKMERE_THEFT_AMOUNT)>0) BlackmereSay(actor,mercy);
 else BlackmereSay(actor,hungry);
 Event_End();
}
static void BlackmereBrotherTalk(void) {
 BlackmereFamilyChildTalk(BLACKMERE_FAMILY_BROTHER,MsgWeyardBlackmereFamilyBrotherHungry,MsgWeyardBlackmereFamilyBrotherMercy,MsgWeyardBlackmereFamilyBrotherAudit);
}
static void BlackmereSisterTalk(void) {
 BlackmereFamilyChildTalk(BLACKMERE_FAMILY_SISTER,MsgWeyardBlackmereFamilySisterHungry,MsgWeyardBlackmereFamilySisterMercy,MsgWeyardBlackmereFamilySisterAudit);
}
static void BlackmereTheftSlip(void) {
 Event_Start();
 FieldMessage_Show(GameFlag_Get(FLAG_BLACKMERE_RATIONS_RECONCILED)?MsgWeyardBlackmereTheftSlipAfter:MsgWeyardBlackmereTheftSlip,1);
 GameFlag_Set(FLAG_BLACKMERE_THEFT_SLIP);
 Event_End();
}
/* The aunt's normal anonymous-report reactions remain in their original
 * precedence. Her testimony provides a non-Psynergy route if Ivan is absent
 * or cannot cast; Mind Read still gives the boy's private motive. */
static void BlackmereFamilyTalk(void) {
 s32 msg=MsgWeyardBlackmereFamilyHomeTalk;
 Event_Start();
 if (GameFlag_Get(FLAG_MOURNHOLLOW_JOINT_REVIEW)) msg=MsgWeyardMournhollowJointFamily;
 else if (GameFlag_Get(FLAG_OSSUARY_IMPRESSIONS_SHARED)) msg=MsgWeyardBlackmereFamilyMarksTalk;
 else if (GameFlag_Get(FLAG_GAOL_REPORT_SHARED)) msg=MsgWeyardBlackmereFamilyReportTalk;
 BlackmereSay(ACTOR_FIRST_PLACED,msg);
 if (GameFlag_Get(FLAG_BLACKMERE_THEFT_SEEN)) {
   s32 amount=GameFlag_GetByte(FLAG_BLACKMERE_THEFT_AMOUNT);
   if (GameFlag_Get(FLAG_BLACKMERE_THEFT_RECLAIMED))
     BlackmereSay(ACTOR_FIRST_PLACED,GameFlag_Get(FLAG_BLACKMERE_RATIONS_RECONCILED)?MsgWeyardBlackmereTheftAuntReclaimAfter:MsgWeyardBlackmereTheftAuntReclaim);
   else if (GameFlag_Get(FLAG_BLACKMERE_THEFT_MERCY))
     BlackmereSay(ACTOR_FIRST_PLACED,!amount?MsgWeyardBlackmereTheftAuntZero:GameFlag_Get(FLAG_BLACKMERE_RATIONS_RECONCILED)?MsgWeyardBlackmereTheftAuntMercyAfter:MsgWeyardBlackmereTheftAuntMercy);
   else if (GameFlag_Get(FLAG_BLACKMERE_THEFT_SLIP)) {
     BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardBlackmereTheftAuntEvidence);
     GameFlag_Set(FLAG_BLACKMERE_THEFT_CORROBORATED);
   } else BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardBlackmereFamilySlipHint);
 }
 Event_End();
}
static void BlackmereTheftThought(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_BLACKMERE_THEFT_RECLAIMED)) BlackmereSay(BLACKMERE_HOME_THIEF,MsgWeyardBlackmereTheftMindReclaim);
 else if (GameFlag_Get(FLAG_BLACKMERE_THEFT_MERCY)) BlackmereSay(BLACKMERE_HOME_THIEF,MsgWeyardBlackmereTheftMindMercy);
 else {
   BlackmereSay(BLACKMERE_HOME_THIEF,MsgWeyardBlackmereTheftMind);
   GameFlag_Set(FLAG_BLACKMERE_THEFT_CORROBORATED);
 }
 Event_End();
}
static void BlackmereTheftTalk(void) {
 s32 amount=GameFlag_GetByte(FLAG_BLACKMERE_THEFT_AMOUNT);
 Event_Start();
 if (GameFlag_Get(FLAG_BLACKMERE_THEFT_RECLAIMED))
   BlackmereSay(BLACKMERE_HOME_THIEF,GameFlag_Get(FLAG_BLACKMERE_RATIONS_RECONCILED)?MsgWeyardBlackmereTheftReclaimAfter:MsgWeyardBlackmereTheftReclaimRepeat);
 else if (GameFlag_Get(FLAG_BLACKMERE_THEFT_MERCY))
   BlackmereSay(BLACKMERE_HOME_THIEF,!amount?MsgWeyardBlackmereTheftZeroRepeat:GameFlag_Get(FLAG_BLACKMERE_RATIONS_RECONCILED)?MsgWeyardBlackmereTheftMercyAfter:MsgWeyardBlackmereTheftMercyRepeat);
 else if (!GameFlag_Get(FLAG_BLACKMERE_THEFT_WITNESS) || !GameFlag_Get(FLAG_BLACKMERE_THEFT_SLIP) || !GameFlag_Get(FLAG_BLACKMERE_THEFT_CORROBORATED))
   BlackmereSay(BLACKMERE_HOME_THIEF,MsgWeyardBlackmereTheftDeny);
 else {
   BlackmereSay(BLACKMERE_HOME_THIEF,MsgWeyardBlackmereTheftConfess);
   BlackmereSay(BLACKMERE_HOME_THIEF,amount?MsgWeyardBlackmereTheftPurse:MsgWeyardBlackmereTheftNoPurse);
   Event_SetMessageId(amount?MsgWeyardBlackmereTheftChoice:MsgWeyardBlackmereTheftZeroChoice);
   Event_OpenMessage(BLACKMERE_HOME_THIEF,0);
   if (Event_AskYesNoWithActorAnimation(gSaveBlock.leaderActorId,0)==0) {
     if (!BlackmereTheftCanRefund(gSaveBlock.coins,amount)) BlackmereSay(BLACKMERE_HOME_THIEF,MsgWeyardBlackmereTheftCap);
     else {
       Party_AdjustCoins(amount);
       GameFlag_Set(FLAG_BLACKMERE_THEFT_RECLAIMED);
       BlackmereSay(BLACKMERE_HOME_THIEF,amount?MsgWeyardBlackmereTheftReclaim:MsgWeyardBlackmereTheftZeroReclaim);
     }
   } else {
     GameFlag_Set(FLAG_BLACKMERE_THEFT_MERCY);
     BlackmereSay(BLACKMERE_HOME_THIEF,amount?MsgWeyardBlackmereTheftMercy:MsgWeyardBlackmereTheftZeroMercy);
   }
 }
 Event_End();
}
/* The family hears only the anonymous findings actually shared with Blackmere.
 * Their own relatives are not identified as any of the unclaimed burials. */
static const struct Trigger familyhomeTriggers[]={
 {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT(BlackmereFamilyTalk)},
 {TRIGGER_TALK,BLACKMERE_FAMILY_BROTHER,CONDITION_ALWAYS,EVENT(BlackmereBrotherTalk)},
 {TRIGGER_TALK,BLACKMERE_FAMILY_SISTER,CONDITION_ALWAYS,EVENT(BlackmereSisterTalk)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),BLACKMERE_FAMILY_BROTHER,IF_FLAG_SET(FLAG_BLACKMERE_RATIONS_RECONCILED),MSGNO(MsgWeyardBlackmereFamilyBrotherMindAudit)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),BLACKMERE_FAMILY_BROTHER,CONDITION_ALWAYS,MSGNO(MsgWeyardBlackmereFamilyBrotherMind)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),BLACKMERE_FAMILY_SISTER,IF_FLAG_SET(FLAG_BLACKMERE_RATIONS_RECONCILED),MSGNO(MsgWeyardBlackmereFamilySisterMindAudit)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),BLACKMERE_FAMILY_SISTER,CONDITION_ALWAYS,MSGNO(MsgWeyardBlackmereFamilySisterMind)},
 {TRIGGER_TALK,BLACKMERE_HOME_THIEF,IF_FLAG_SET(FLAG_BLACKMERE_THEFT_SEEN),EVENT(BlackmereTheftTalk)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),BLACKMERE_HOME_THIEF,IF_FLAG_SET(FLAG_BLACKMERE_THEFT_SEEN),EVENT(BlackmereTheftThought)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),50,IF_FLAG_SET(FLAG_BLACKMERE_THEFT_SEEN),EVENT(BlackmereTheftSlip)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,IF_FLAG_SET(FLAG_MOURNHOLLOW_JOINT_REVIEW),MSGNO(MsgWeyardMournhollowJointFamilyMind)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,IF_FLAG_SET(FLAG_OSSUARY_IMPRESSIONS_SHARED),MSGNO(MsgWeyardBlackmereFamilyMarksMind)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,IF_FLAG_SET(FLAG_GAOL_REPORT_SHARED),MSGNO(MsgWeyardBlackmereFamilyReportMind)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,MSGNO(MsgWeyardBlackmereFamilyHomeMind)},
 {TRIGGERS_END}};

/* BlackmereWorkshop: independent residential scene; exit returns to its own doorstep. */
/* A spare smoke bomb comes from the workshop, not the abandoned homes.
 * Do not consume the evidence or mark a full-bag attempt as rewarded. */
static void WorkshopTalk(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_MOURNHOLLOW_CLERK_COMPARED)) {
   if (GameFlag_Get(FLAG_MOURNHOLLOW_WORKSHOP_REWARD)) {
     if (GameFlag_Get(FLAG_MOURNHOLLOW_JOINT_REVIEW) &&
         !GameFlag_Get(FLAG_MOURNHOLLOW_JOINT_REWARD)) {
       BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardMournhollowJointRewardOffer);
       if (PartyInventory_Add(ITEM_HARD_NUT)==-1)
         BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardMournhollowJointRewardFull);
       else {
         GameFlag_Set(FLAG_MOURNHOLLOW_JOINT_REWARD);
         FieldMessage_Show(MsgWeyardMournhollowJointReward,1);
       }
     } else if (GameFlag_Get(FLAG_MOURNHOLLOW_JOINT_REWARD))
       BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardWorkshopJointAfter);
     else BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardMournhollowWorkshopRepeat);
   } else {
     BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardMournhollowWorkshopOffer);
     if (PartyInventory_Add(ITEM_SMOKE_BOMB)==-1) {
       BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardMournhollowWorkshopFull);
     } else {
       GameFlag_Set(FLAG_MOURNHOLLOW_WORKSHOP_REWARD);
       FieldMessage_Show(MsgWeyardMournhollowWorkshopReward,1);
     }
   }
 } else BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardBlackmereWorkshopTalk);
 Event_End();
}
static const struct SceneEntrance workshopEntrances[]={{1,CONDITION_ALWAYS,192,0,200,FACING_NORTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const u32 workshopExits[]={SCENE_EXITS(BlackmereWorkshop),SCENE_EXIT(1,Blackmere,6),SCENE_EXITS_END};
static const struct ActorTemplate workshopActors[]={{SPRITE_STOUT_MAN,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(152),0,PIXELS(168),FACING_SOUTH,TALK_FACING_PARTY,0},{SCENE_TABLE_END}};
static const struct Trigger workshopTriggers[]={{TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{TRIGGER_TALK,ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT(WorkshopTalk)},{PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,IF_FLAG_SET(FLAG_MOURNHOLLOW_JOINT_REWARD),MSGNO(MsgWeyardWorkshopJointMind)},{PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,IF_FLAG_SET(FLAG_MOURNHOLLOW_WORKSHOP_REWARD),MSGNO(MsgWeyardMournhollowWorkshopRewardMind)},{PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,MSGNO(MsgWeyardBlackmereWorkshopMind)},{TRIGGERS_END}};


/* Mournhollow: abandoned settlement, no living resident actors. */
/* Reconstruction is optional, records observations rather than assuming deaths,
 * and can be completed in any clue order. The memorial is never a loot chest. */
static void MournhollowMemorial(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_MOURNHOLLOW_RECONSTRUCTED)) {
   FieldMessage_Show(MsgWeyardMournhollowMemorialRepeat,1);
 } else {
   FieldMessage_Show(MsgWeyardMournhollowMemorial,1);
   if (GameFlag_Get(FLAG_MOURNHOLLOW_RECORDS_READ) &&
       GameFlag_Get(FLAG_MOURNHOLLOW_COTTAGE_READ) &&
       GameFlag_Get(FLAG_MOURNHOLLOW_HOME_READ) &&
       GameFlag_Get(FLAG_MOURNHOLLOW_PROVISIONER_READ)) {
     /* The observations are collected in any order. Reconstruct only what
      * those observations support; an incorrect inference is retryable. */
     Event_SetMessageId(MsgWeyardMournhollowCompareCargo);
     Event_OpenMessage(ACTOR_PARTY_LEADER,0);
     if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0)!=0) {
       FieldMessage_Show(MsgWeyardMournhollowCargoReview,1);
       Event_End(); return;
     }
     Event_SetMessageId(MsgWeyardMournhollowCompareFate);
     Event_OpenMessage(ACTOR_PARTY_LEADER,0);
     if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0)==0) {
       FieldMessage_Show(MsgWeyardMournhollowFateReview,1);
       Event_End(); return;
     }
     BlackmereSay(ACTOR_PARTY_LEADER,MsgWeyardMournhollowReconstructIsaac);
     FieldMessage_Show(MsgWeyardMournhollowReconstruct,1);
     GameFlag_Set(FLAG_MOURNHOLLOW_RECONSTRUCTED);
   } else {
     /* Report missing sources, not a single generic hint. */
     if (!GameFlag_Get(FLAG_MOURNHOLLOW_RECORDS_READ))
       FieldMessage_Show(MsgWeyardMournhollowMissingRecords,1);
     if (!GameFlag_Get(FLAG_MOURNHOLLOW_COTTAGE_READ))
       FieldMessage_Show(MsgWeyardMournhollowMissingCottage,1);
     if (!GameFlag_Get(FLAG_MOURNHOLLOW_HOME_READ))
       FieldMessage_Show(MsgWeyardMournhollowMissingHome,1);
     if (!GameFlag_Get(FLAG_MOURNHOLLOW_PROVISIONER_READ))
       FieldMessage_Show(MsgWeyardMournhollowMissingProvisioner,1);
   }
 }
 Event_End();
}
static void ReadMournhollowRecords(void) { Read(FLAG_MOURNHOLLOW_RECORDS_READ,MsgWeyardMournhollowRecords); }
static const struct SceneEntrance MournhollowRecordsEntrances[]={{1,CONDITION_ALWAYS,88,0,184,FACING_NORTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const u32 MournhollowRecordsExits[]={SCENE_EXITS(MournhollowRecords),SCENE_EXIT(1,Mournhollow,2),SCENE_EXITS_END};
/* An independent inspection; never counts as a required reconstruction clue. */
static void MournhollowCopyDesk(void) {
 Event_Start();
 FieldMessage_Show(GameFlag_Get(FLAG_MOURNHOLLOW_RECONSTRUCTED) ?
   MsgWeyardMournhollowCopyDeskAfter : MsgWeyardMournhollowCopyDesk, 1);
 Event_End();
}
static const struct Trigger MournhollowRecordsTriggers[]={{TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{EXAMINE_TRIGGER(EXAMINE_SILENT),50,CONDITION_ALWAYS,EVENT(ReadMournhollowRecords)},{EXAMINE_TRIGGER(EXAMINE_SILENT),51,CONDITION_ALWAYS,EVENT(MournhollowCopyDesk)},{TRIGGERS_END}};
/* Eventforge R585: the existing clue flag also records possession of the
 * drawing, including old saves. No inventory slot or additional reward. */
static void ReadMournhollowCottage(void) {
 Event_Start();
 FieldMessage_Show(MsgWeyardMournhollowCottage,1);
 if (!GameFlag_Get(FLAG_MOURNHOLLOW_COTTAGE_READ)) {
   if (GameFlag_Get(FLAG_IN_PARTY(GARET)))
     BlackmereSay(ACTOR_GARET | SPEAKER_WINDOW_ABOVE,MsgMournhollowDrawingGaret);
   BlackmereSay(ACTOR_PARTY_LEADER,MsgMournhollowDrawingIsaac);
   GameFlag_Set(FLAG_MOURNHOLLOW_COTTAGE_READ);
 }
 Event_End();
}
static const struct SceneEntrance MournhollowCottageEntrances[]={{1,CONDITION_ALWAYS,104,0,200,FACING_NORTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const u32 MournhollowCottageExits[]={SCENE_EXITS(MournhollowCottage),SCENE_EXIT(1,Mournhollow,3),SCENE_EXITS_END};
static const struct Trigger MournhollowCottageTriggers[]={{TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{EXAMINE_TRIGGER(EXAMINE_SILENT),50,CONDITION_ALWAYS,EVENT(ReadMournhollowCottage)},{TRIGGERS_END}};
static void ReadMournhollowHome(void) {
 Event_Start();
 FieldMessage_Show(MsgWeyardMournhollowHome,1);
 if (!GameFlag_Get(FLAG_MOURNHOLLOW_HOME_READ)) {
   if (GameFlag_Get(FLAG_IN_PARTY(MIA)))
     BlackmereSay(ACTOR_MIA | SPEAKER_WINDOW_ABOVE,MsgMournhollowCupsMia);
   GameFlag_Set(FLAG_MOURNHOLLOW_HOME_READ);
 }
 Event_End();
}
static const struct SceneEntrance MournhollowHomeEntrances[]={{1,CONDITION_ALWAYS,152,0,216,FACING_NORTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const u32 MournhollowHomeExits[]={SCENE_EXITS(MournhollowHome),SCENE_EXIT(1,Mournhollow,4),SCENE_EXITS_END};
static const struct Trigger MournhollowHomeTriggers[]={{TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{EXAMINE_TRIGGER(EXAMINE_SILENT),50,CONDITION_ALWAYS,EVENT(ReadMournhollowHome)},{TRIGGERS_END}};
static void ReadMournhollowProvisioner(void) { Read(FLAG_MOURNHOLLOW_PROVISIONER_READ,MsgWeyardMournhollowProvisioner); }
/* Environmental inspection only; the manifest still supplies the sole provisioner clue. */
static void MournhollowStockPile(void) { Event_Start(); FieldMessage_Show(MsgWeyardMournhollowStockPile,1); Event_End(); }
static const struct SceneEntrance MournhollowProvisionerEntrances[]={{1,CONDITION_ALWAYS,152,0,248,FACING_NORTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const u32 MournhollowProvisionerExits[]={SCENE_EXITS(MournhollowProvisioner),SCENE_EXIT(1,Mournhollow,5),SCENE_EXITS_END};
static const struct Trigger MournhollowProvisionerTriggers[]={{TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{EXAMINE_TRIGGER(EXAMINE_SILENT),50,CONDITION_ALWAYS,EVENT(ReadMournhollowProvisioner)},{EXAMINE_TRIGGER(EXAMINE_SILENT),51,CONDITION_ALWAYS,EVENT(MournhollowStockPile)},{TRIGGERS_END}};
/* A furnished abandoned residence, not a fifth investigation clue. */
static void MournhollowEastHomeTable(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_MOURNHOLLOW_RECONSTRUCTED))
   FieldMessage_Show(MsgWeyardMournhollowEastHomeAfter,1);
 else if (GameFlag_Get(FLAG_MOURNHOLLOW_RECORDS_READ) &&
          GameFlag_Get(FLAG_MOURNHOLLOW_COTTAGE_READ) &&
          GameFlag_Get(FLAG_MOURNHOLLOW_HOME_READ) &&
          GameFlag_Get(FLAG_MOURNHOLLOW_PROVISIONER_READ))
   FieldMessage_Show(MsgWeyardMournhollowEastHomeMemorial,1);
 else if (GameFlag_Get(FLAG_MOURNHOLLOW_PROVISIONER_READ))
   FieldMessage_Show(MsgWeyardMournhollowEastHomeCargo,1);
 else
   FieldMessage_Show(MsgWeyardMournhollowEastHomeTable,1);
 Event_End();
}
static const struct SceneEntrance MournhollowEastHomeEntrances[]={{1,CONDITION_ALWAYS,152,0,216,FACING_NORTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const u32 MournhollowEastHomeExits[]={SCENE_EXITS(MournhollowEastHome),SCENE_EXIT(1,Mournhollow,6),SCENE_EXITS_END};
static const struct Trigger MournhollowEastHomeTriggers[]={{TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{EXAMINE_TRIGGER(EXAMINE_SILENT),50,CONDITION_ALWAYS,EVENT(MournhollowEastHomeTable)},{TRIGGERS_END}};
static const struct SceneEntrance MournhollowEntrances[]={{1,CONDITION_ALWAYS,232,0,344,FACING_NORTH,0,-1,-1,-1,-1,0},{2,CONDITION_ALWAYS,88,32,168,FACING_SOUTH,0,-1,-1,-1,-1,0},{3,CONDITION_ALWAYS,248,32,152,FACING_SOUTH,0,-1,-1,-1,-1,0},{4,CONDITION_ALWAYS,408,0,296,FACING_SOUTH,0,-1,-1,-1,-1,0},{5,CONDITION_ALWAYS,408,32,152,FACING_SOUTH,0,-1,-1,-1,-1,0},{6,CONDITION_ALWAYS,552,32,184,FACING_SOUTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const u32 MournhollowExits[]={SCENE_EXITS(Mournhollow),SCENE_EXIT(1,WorldMap,WORLD_MAP_FROM_MOURNHOLLOW),SCENE_EXIT(2,MournhollowRecords,1),SCENE_EXIT(3,MournhollowCottage,1),SCENE_EXIT(4,MournhollowHome,1),SCENE_EXIT(5,MournhollowProvisioner,1),SCENE_EXIT(6,MournhollowEastHome,1),SCENE_EXITS_END};
/* The abandoned loading point hints at the provisioner's actual record. */
static void MournhollowLoadingPoint(void) {
 Event_Start();
 FieldMessage_Show(GameFlag_Get(FLAG_MOURNHOLLOW_PROVISIONER_READ) ?
   MsgWeyardMournhollowLoadingRead : MsgWeyardMournhollowLoadingHint,1);
 Event_End();
}
static const struct Trigger MournhollowTriggers[]={{TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{EXAMINE_TRIGGER(EXAMINE_SILENT),50,CONDITION_ALWAYS,EVENT(MournhollowMemorial)},{EXAMINE_TRIGGER(EXAMINE_SILENT),51,CONDITION_ALWAYS,EVENT(MournhollowLoadingPoint)},{TRIGGER_EXIT,2,CONDITION_ALWAYS,2},{TRIGGER_EXIT,3,CONDITION_ALWAYS,3},{TRIGGER_EXIT,4,CONDITION_ALWAYS,4},{TRIGGER_EXIT,5,CONDITION_ALWAYS,5},{TRIGGER_EXIT,6,CONDITION_ALWAYS,6},{TRIGGERS_END}};

/* Diagnostic settlement pairs: no public world-map route until all other
 * residences have reciprocal doors and collision acceptance. */
static void ParishWitness(void) {
 if (GameFlag_Get(FLAG_PARISH_HEARING)) {
   Event_Start(); BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardParishWitnessAfter); Event_End();
 } else Witness(FLAG_PARISH_WITNESS,MsgWeyardParishWitness);
}
static void ParishOrchardKeeper(void) {
 Event_Start();
 BlackmereSay(ACTOR_FIRST_PLACED+1,GameFlag_Get(FLAG_PARISH_HEARING)?MsgWeyardParishOrchardAfter:MsgWeyardParishOrchardKeeper);
 Event_End();
}
static void ParishPetitioner(void) {
 Event_Start(); BlackmereSay(ACTOR_FIRST_PLACED+1,MsgWeyardParishPetitioner);
 GameFlag_Set(FLAG_PARISH_PETITION); Event_End();
}
static void ParishKeeper(void) {
 Event_Start();
 if (!GameFlag_Get(FLAG_PARISH_HEARING)) {
   if (!GameFlag_Get(FLAG_PARISH_WITNESS) || !GameFlag_Get(FLAG_PARISH_PETITION)) {
     BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardParishNeedBoth); Event_End(); return;
   }
   BlackmereSay(ACTOR_PARTY_LEADER,MsgWeyardParishIsaac);
   BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardParishKeeperChoiceIntro);
   Event_SetMessageId(MsgWeyardParishChoice); Event_OpenMessage(ACTOR_FIRST_PLACED,0);
   if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0)!=0) {
     BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardParishDecline); Event_End(); return;
   }
   BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardParishDecision);
   GameFlag_Set(FLAG_PARISH_HEARING);
 }
 if (GameFlag_Get(FLAG_PARISH_REWARD)) BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardParishRepeat);
 else if (PartyInventory_Add(ITEM_VIAL)==-1) BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardParishFull);
 else { GameFlag_Set(FLAG_PARISH_REWARD); FieldMessage_Show(MsgWeyardParishReward,1); }
 Event_End();
}
static void VeilrestCaregiver(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_VEILREST_HERB_GIVEN)) BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardVeilrestRepeat);
 else {
   BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardVeilrestNeed);
   if (PartyInventory_FindMember(ITEM_HERB)==-1) BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardVeilrestNoHerb);
   else {
     Event_SetMessageId(MsgWeyardVeilrestChoice); Event_OpenMessage(ACTOR_FIRST_PLACED,0);
     if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0)==0 && PartyInventory_FindMember(ITEM_HERB)!=-1) {
       PartyInventory_Remove(ITEM_HERB); GameFlag_Set(FLAG_VEILREST_HERB_GIVEN);
       BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardVeilrestThanks);
     } else BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardVeilrestDecline);
   }
 }
 Event_End();
}
static void parishMenderHomeTalk(void) {
 Event_Start();
 BlackmereSay(ACTOR_FIRST_PLACED,GameFlag_Get(FLAG_PARISH_HEARING)?MsgWeyardParishMenderHomeAfter:MsgWeyardParishMenderHomeBefore);
 Event_End();
}
static const struct SceneEntrance parishMenderHomeEntrances[]={{1,CONDITION_ALWAYS,152,0,168,FACING_NORTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const u32 parishMenderHomeExits[]={SCENE_EXITS(ParishMenderHome),SCENE_EXIT(1,ForsakenParish,5),SCENE_EXITS_END};
static const struct ActorTemplate parishMenderHomeActors[]={{SPRITE_WOMAN_IN_BLUE_DRESS,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(104),0,PIXELS(104),FACING_SOUTH,TALK_FACING_PARTY,0},{SCENE_TABLE_END}};
static const struct Trigger parishMenderHomeTriggers[]={{TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{TRIGGER_TALK,ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT(parishMenderHomeTalk)},{PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,MSGNO(MsgWeyardParishMenderHomeMind)},{TRIGGERS_END}};
static void parishPantryTalk(void) {
 Event_Start();
 BlackmereSay(ACTOR_FIRST_PLACED,GameFlag_Get(FLAG_PARISH_HEARING)?MsgWeyardParishPantryAfter:MsgWeyardParishPantryBefore);
 Event_End();
}
static const struct SceneEntrance parishPantryEntrances[]={{1,CONDITION_ALWAYS,120,0,184,FACING_NORTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const u32 parishPantryExits[]={SCENE_EXITS(ParishPantry),SCENE_EXIT(1,ForsakenParish,6),SCENE_EXITS_END};
static const struct ActorTemplate parishPantryActors[]={{SPRITE_MAN_IN_GREEN_SHIRT,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(136),0,PIXELS(120),FACING_SOUTH,TALK_FACING_PARTY,0},{SCENE_TABLE_END}};
static const struct Trigger parishPantryTriggers[]={{TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{TRIGGER_TALK,ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT(parishPantryTalk)},{PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,MSGNO(MsgWeyardParishPantryMind)},{TRIGGERS_END}};
static const struct SceneEntrance parishEntrances[]={{1,CONDITION_ALWAYS,280,0,472,FACING_NORTH,0,-1,-1,-1,-1,0},{2,CONDITION_ALWAYS,280,32,168,FACING_SOUTH,0,-1,-1,-1,-1,0},{3,CONDITION_ALWAYS,120,32,184,FACING_SOUTH,0,-1,-1,-1,-1,0},{4,CONDITION_ALWAYS,440,32,200,FACING_SOUTH,0,-1,-1,-1,-1,0},{5,CONDITION_ALWAYS,104,0,408,FACING_SOUTH,0,-1,-1,-1,-1,0},{6,CONDITION_ALWAYS,456,0,408,FACING_SOUTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const struct SceneEntrance parishHallEntrances[]={{1,CONDITION_ALWAYS,248,0,280,FACING_NORTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
/* Tam uses the existing account as the migration checkpoint. The aid quest
 * still controls Nessa's placement; no medicine or reward is granted here. */
#define ACTOR_VEILREST_MOTHER ACTOR_FIRST_PLACED
#define ACTOR_VEILREST_NESSA (ACTOR_FIRST_PLACED+1)
#define ACTOR_VEILREST_TAM (ACTOR_FIRST_PLACED+2)
static void VeilrestFamilyReunion(void) {
 static const struct EventforgeWalk approach[] = {
   {ACTOR_VEILREST_TAM,1,1,0,88,168},
   {ACTOR_VEILREST_TAM,1,1,0,88,136},
   {ACTOR_VEILREST_TAM,1,0,0,136,136}
 };
 static const struct EventforgeWalk motherStep[] = {{ACTOR_VEILREST_MOTHER,1,0,0,216,104}};
 static const struct EventforgeWalk motherReturn[] = {{ACTOR_VEILREST_MOTHER,1,0,0,200,120}};
 static const struct EventforgeWalk embrace[] = {{ACTOR_VEILREST_NESSA,1,0,0,160,136}};
 static const struct EventforgeWalk returnNessa[] = {{ACTOR_VEILREST_NESSA,1,0,0,168,120}};
 static s32 (*const walk)(const struct EventforgeWalk *,s32)=Eventforge_WalkRoutes;
 Event_Start();
 FieldCamera_MoveWithinMapBounds(PIXELS(152),-1,PIXELS(132),1);
 FieldCamera_WaitForArrival();
 if (!walk(approach,3) || !walk(motherStep,1)) { Event_End(); return; }
 Actor_FaceActor(ACTOR_VEILREST_MOTHER,ACTOR_VEILREST_TAM,0);
 Actor_FaceActor(ACTOR_VEILREST_NESSA,ACTOR_VEILREST_TAM,0);
 Actor_FaceActor(ACTOR_VEILREST_TAM,ACTOR_VEILREST_NESSA,0);
 Actor_ShowEmote(ACTOR_VEILREST_MOTHER,EMOTE_IN_FRONT|EMOTE_EXCLAMATION,12);
 Event_WaitFrames(20);
 BlackmereSay(ACTOR_VEILREST_NESSA,MsgMournhollowReunionNessa);
 BlackmereSay(ACTOR_VEILREST_TAM,MsgMournhollowReunionTam);
 if (!walk(embrace,1)) { Event_End(); return; }
 Actor_FaceActor(ACTOR_VEILREST_NESSA,ACTOR_VEILREST_TAM,0);
 Actor_FaceActor(ACTOR_VEILREST_TAM,ACTOR_VEILREST_NESSA,0);
 Event_WaitFrames(24);
 if (GameFlag_Get(FLAG_MOURNHOLLOW_COTTAGE_READ)) {
   BlackmereSay(ACTOR_PARTY_LEADER,MsgMournhollowReunionDrawing);
   BlackmereSay(GameFlag_Get(FLAG_IN_PARTY(GARET)) ? ACTOR_GARET|SPEAKER_WINDOW_ABOVE : ACTOR_PARTY_LEADER,MsgMournhollowReunionDoorQuestion);
   BlackmereSay(ACTOR_VEILREST_NESSA,MsgMournhollowReunionDoorAnswer);
 }
 Event_WaitFrames(24);
 BlackmereSay(ACTOR_VEILREST_MOTHER,MsgMournhollowReunionHusband);
 Actor_FaceActor(ACTOR_VEILREST_TAM,ACTOR_VEILREST_MOTHER,0);
 Actor_SetAnimationAndWait(ACTOR_VEILREST_TAM,ANIM_SHAKE_HEAD);
 if (GameFlag_Get(FLAG_OSSUARY_FATHER_REMEMBERED))
   BlackmereSay(ACTOR_PARTY_LEADER,MsgMournhollowReunionFatherKnown);
 else
   BlackmereSay(ACTOR_VEILREST_TAM,MsgMournhollowReunionFatherUnknown);
 Actor_SetAnimationAndWait(ACTOR_VEILREST_MOTHER,ANIM_NOD);
 BlackmereSay(ACTOR_VEILREST_MOTHER,MsgMournhollowReunionMotherDoor);
 BlackmereSay(ACTOR_VEILREST_MOTHER,MsgMournhollowReunionMotherEat);
 if (!walk(returnNessa,1) || !walk(motherReturn,1)) { Event_End(); return; }
 Actor_FaceActor(ACTOR_VEILREST_NESSA,ACTOR_VEILREST_MOTHER,0);
 GameFlag_Set(FLAG_MOURNHOLLOW_REUNITED);
 Event_End();
}
static void VeilrestFamilyTalk(void) {
 if (!GameFlag_Get(FLAG_MOURNHOLLOW_REUNITED) &&
     GameFlag_Get(FLAG_MOURNHOLLOW_TAM_ACCOUNT) &&
     GameFlag_Get(FLAG_VEILREST_HERB_GIVEN) &&
     Actor_GetById(ACTOR_VEILREST_TAM) && Actor_GetById(ACTOR_VEILREST_NESSA)) {
   VeilrestFamilyReunion();
   return;
 }
 Event_Start();
 BlackmereSay(ACTOR_VEILREST_MOTHER,GameFlag_Get(FLAG_MOURNHOLLOW_REUNITED)?MsgMournhollowReunionMotherAfter:GameFlag_Get(FLAG_VEILREST_HERB_GIVEN)?MsgWeyardVeilrestFamilyAfter:MsgWeyardVeilrestFamilyBefore);
 Event_End();
}
static void VeilrestTamTalk(void) {
 Event_Start();
 BlackmereSay(ACTOR_VEILREST_TAM,GameFlag_Get(FLAG_MOURNHOLLOW_REUNITED)?MsgMournhollowReunionTamAfter:GameFlag_Get(FLAG_VEILREST_HERB_GIVEN)?MsgMournhollowReunionTamReady:MsgMournhollowReunionTamWaiting);
 Event_End();
}
static void VeilrestProvisionerTalk(void) {
 Event_Start();
 if (!GameFlag_Get(FLAG_VEILREST_HERB_GIVEN)) BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardVeilrestProvisionNeed);
 else if (GameFlag_Get(FLAG_VEILREST_ROAD_SUPPLIES)) BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardVeilrestProvisionRepeat);
 else {
   BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardVeilrestProvisionOffer);
   if (PartyInventory_Add(ITEM_NUT)==-1) BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardVeilrestProvisionFull);
   else { GameFlag_Set(FLAG_VEILREST_ROAD_SUPPLIES); FieldMessage_Show(MsgWeyardVeilrestProvisionReward,1); }
 }
 Event_End();
}
static const struct SceneEntrance veilrestFamilyHomeEntrances[]={{1,CONDITION_ALWAYS,72,0,200,FACING_NORTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const u32 veilrestFamilyHomeExits[]={SCENE_EXITS(VeilrestFamilyHome),SCENE_EXIT(1,Veilrest,3),SCENE_EXITS_END};
/* The daughter rests in the infirmary until the medicine is delivered.
 * Reloading either room after donation moves her home; no new save flags. */
static const struct ActorTemplate veilrestFamilyHomeActors[]={
 {SPRITE_WOMAN_IN_BLUE_DRESS,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(200),0,PIXELS(120),FACING_WEST,TALK_FACING_PARTY,0},
 {SPRITE_GIRL_IN_PINK,IF_FLAG_SET(FLAG_VEILREST_HERB_GIVEN),MOVEMENT_TYPE_STAND,PIXELS(168),0,PIXELS(120),FACING_SOUTH,TALK_FACING_PARTY,0},
 {SPRITE_BOY_WITH_FAIR_HAIR,IF_FLAG_SET(FLAG_MOURNHOLLOW_TAM_ACCOUNT),MOVEMENT_TYPE_STAND,PIXELS(104),0,PIXELS(168),FACING_NORTH,TALK_FACING_PARTY,0},{SCENE_TABLE_END}};
static const struct Trigger veilrestFamilyHomeTriggers[]={{TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{TRIGGER_TALK,ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT(VeilrestFamilyTalk)},{PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,IF_FLAG_SET(FLAG_VEILREST_HERB_GIVEN),MSGNO(MsgWeyardVeilrestFamilyHomeMind)},{PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,MSGNO(MsgWeyardVeilrestFamilyMind)},
 {TRIGGER_TALK,ACTOR_VEILREST_NESSA,IF_FLAG_SET(FLAG_MOURNHOLLOW_REUNITED),MSGNO(MsgMournhollowReunionNessaAfter)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED+1,CONDITION_ALWAYS,MSGNO(MsgWeyardVeilrestDaughterHome)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED+1,CONDITION_ALWAYS,MSGNO(MsgWeyardVeilrestDaughterHomeMind)},
 {TRIGGER_TALK,ACTOR_VEILREST_TAM,CONDITION_ALWAYS,EVENT(VeilrestTamTalk)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_VEILREST_TAM,IF_FLAG_SET(FLAG_MOURNHOLLOW_REUNITED),MSGNO(MsgMournhollowReunionTamAfter)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_VEILREST_TAM,CONDITION_ALWAYS,MSGNO(MsgMournhollowReunionTamMind)},{TRIGGERS_END}};
static const struct SceneEntrance veilrestProvisionerEntrances[]={{1,CONDITION_ALWAYS,152,0,216,FACING_NORTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const u32 veilrestProvisionerExits[]={SCENE_EXITS(VeilrestProvisioner),SCENE_EXIT(1,Veilrest,4),SCENE_EXITS_END};
static const struct ActorTemplate veilrestProvisionerActors[]={{SPRITE_MAN_IN_GREEN_SHIRT,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(136),0,PIXELS(152),FACING_SOUTH,TALK_FACING_PARTY,0},{SCENE_TABLE_END}};
static const struct Trigger veilrestProvisionerTriggers[]={{TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{TRIGGER_TALK,ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT(VeilrestProvisionerTalk)},{PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,MSGNO(MsgWeyardVeilrestProvisionMind)},{TRIGGERS_END}};
/* A communal task, independent of the infirmary herb donation.
 * Loan and water are story state, not inventory slots; the lodging service
 * is repeatable and uses the existing native inn payment transaction. */
static void VeilrestKitchenTalk(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_VEILREST_WATER_DELIVERED))
   BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardVeilrestKitchenAfter);
 else if (GameFlag_Get(FLAG_VEILREST_WATER_DRAWN) && GameFlag_Get(FLAG_VEILREST_BUCKET_BORROWED) && GameFlag_Get(FLAG_VEILREST_WATER_REQUEST)) {
   GameFlag_Set(FLAG_VEILREST_WATER_DELIVERED);
   BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardVeilrestWaterThanks);
 } else if (GameFlag_Get(FLAG_VEILREST_WATER_REQUEST))
   BlackmereSay(ACTOR_FIRST_PLACED,GameFlag_Get(FLAG_VEILREST_BUCKET_BORROWED)?MsgWeyardVeilrestWellHint:MsgWeyardVeilrestBucketHint);
 else {
   BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardVeilrestKitchenNeed);
   Event_SetMessageId(MsgWeyardVeilrestWaterChoice); Event_OpenMessage(ACTOR_FIRST_PLACED,0);
   if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0)==0) {
     GameFlag_Set(FLAG_VEILREST_WATER_REQUEST);
     BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardVeilrestBucketHint);
   } else BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardVeilrestWaterDecline);
 }
 Event_End();
}
static void VeilrestLodgingTalk(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_VEILREST_WATER_DELIVERED)) {
   BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardVeilrestLodgingReady);
   Inn_CheckIn(INN_VEILREST_REFUGE,ACTOR_FIRST_PLACED);
 } else if (!GameFlag_Get(FLAG_VEILREST_WATER_REQUEST))
   BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardVeilrestLodgingNeed);
 else if (!GameFlag_Get(FLAG_VEILREST_BUCKET_BORROWED)) {
   GameFlag_Set(FLAG_VEILREST_BUCKET_BORROWED);
   BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardVeilrestBorrowBucket);
 } else BlackmereSay(ACTOR_FIRST_PLACED,GameFlag_Get(FLAG_VEILREST_WATER_DRAWN)?MsgWeyardVeilrestBringWater:MsgWeyardVeilrestWellHint);
 Event_End();
}
static void VeilrestWell(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_VEILREST_WATER_DELIVERED)) FieldMessage_Show(MsgWeyardVeilrestWellAfter,1);
 else if (GameFlag_Get(FLAG_VEILREST_WATER_DRAWN)) FieldMessage_Show(MsgWeyardVeilrestBringWater,1);
 else if (GameFlag_Get(FLAG_VEILREST_WATER_REQUEST) && GameFlag_Get(FLAG_VEILREST_BUCKET_BORROWED)) {
   GameFlag_Set(FLAG_VEILREST_WATER_DRAWN);
   FieldMessage_Show(MsgWeyardVeilrestWaterDrawn,1);
 } else FieldMessage_Show(MsgWeyardVeilrestWellEmpty,1);
 Event_End();
}
static const struct SceneEntrance veilrestKitchenEntrances[]={{1,CONDITION_ALWAYS,72,0,232,FACING_NORTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const u32 veilrestKitchenExits[]={SCENE_EXITS(VeilrestKitchen),SCENE_EXIT(1,Veilrest,5),SCENE_EXITS_END};
static const struct ActorTemplate veilrestKitchenActors[]={{SPRITE_WOMAN_IN_GREEN_APRON,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(72),0,PIXELS(168),FACING_SOUTH,TALK_FACING_PARTY,0},{SCENE_TABLE_END}};
static const struct Trigger veilrestKitchenTriggers[]={{TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{TRIGGER_TALK,ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT(VeilrestKitchenTalk)},{PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,MSGNO(MsgWeyardVeilrestKitchenMind)},{TRIGGERS_END}};
static const struct SceneEntrance veilrestLodgingEntrances[]={{1,CONDITION_ALWAYS,136,0,248,FACING_NORTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const u32 veilrestLodgingExits[]={SCENE_EXITS(VeilrestLodging),SCENE_EXIT(1,Veilrest,6),SCENE_EXITS_END};
static const struct ActorTemplate veilrestLodgingActors[]={{SPRITE_OLD_MAN_IN_BLUE_CAP,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(152),0,PIXELS(200),FACING_SOUTH,TALK_FACING_PARTY,0},{SCENE_TABLE_END}};
static const struct Trigger veilrestLodgingTriggers[]={{TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{TRIGGER_TALK,ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT(VeilrestLodgingTalk)},{PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,MSGNO(MsgWeyardVeilrestLodgingMind)},{TRIGGERS_END}};
static const struct SceneEntrance veilrestEntrances[]={{1,CONDITION_ALWAYS,264,0,456,FACING_NORTH,0,-1,-1,-1,-1,0},{2,CONDITION_ALWAYS,280,32,200,FACING_SOUTH,0,-1,-1,-1,-1,0},{3,CONDITION_ALWAYS,120,32,232,FACING_SOUTH,0,-1,-1,-1,-1,0},{4,CONDITION_ALWAYS,104,0,360,FACING_SOUTH,0,-1,-1,-1,-1,0},{5,CONDITION_ALWAYS,392,32,200,FACING_SOUTH,0,-1,-1,-1,-1,0},{6,CONDITION_ALWAYS,408,0,360,FACING_SOUTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const struct SceneEntrance veilrestInfirmaryEntrances[]={{1,CONDITION_ALWAYS,168,0,264,FACING_NORTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const u32 parishExits[]={SCENE_EXITS(ForsakenParish),SCENE_EXIT(1,WorldMap,WORLD_MAP_FROM_FORSAKEN_PARISH),SCENE_EXIT(2,ForsakenParishHall,1),SCENE_EXIT(3,ParishReaderHome,1),SCENE_EXIT(4,ParishShelter,1),SCENE_EXIT(5,ParishMenderHome,1),SCENE_EXIT(6,ParishPantry,1),SCENE_EXITS_END};
static const u32 parishHallExits[]={SCENE_EXITS(ForsakenParishHall),SCENE_EXIT(1,ForsakenParish,2),SCENE_EXITS_END};
static const u32 veilrestExits[]={SCENE_EXITS(Veilrest),SCENE_EXIT(1,WorldMap,WORLD_MAP_FROM_VEILREST),SCENE_EXIT(2,VeilrestInfirmary,1),SCENE_EXIT(3,VeilrestFamilyHome,1),SCENE_EXIT(4,VeilrestProvisioner,1),SCENE_EXIT(5,VeilrestKitchen,1),SCENE_EXIT(6,VeilrestLodging,1),SCENE_EXITS_END};
static const u32 veilrestInfirmaryExits[]={SCENE_EXITS(VeilrestInfirmary),SCENE_EXIT(1,Veilrest,2),SCENE_EXITS_END};
/* The public court responds to the existing hearing decision; no extra quest flag. */
static void ParishCourtResident(void) {
 Event_Start();
 BlackmereSay(ACTOR_FIRST_PLACED+2,GameFlag_Get(FLAG_PARISH_HEARING)?MsgWeyardParishCourtAfter:MsgWeyardParishCourtBefore);
 Event_End();
}
static void ParishAssemblyResident(void) {
 Event_Start();
 BlackmereSay(ACTOR_FIRST_PLACED+3,GameFlag_Get(FLAG_PARISH_HEARING)?MsgWeyardParishAssemblyAfter:MsgWeyardParishAssemblyBefore);
 Event_End();
}
static const struct ActorTemplate parishActors[]={
 {SPRITE_MAN_WITH_DARK_HAIR,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(200),0,PIXELS(264),FACING_SOUTH,TALK_FACING_PARTY,0},
 {SPRITE_OLD_WOMAN,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(344),0,PIXELS(280),FACING_SOUTH,TALK_FACING_PARTY,0},
 {SPRITE_WOMAN_IN_GREEN_DRESS,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(136),0,PIXELS(264),FACING_SOUTH,TALK_FACING_PARTY,0},
 {SPRITE_MAN_CARRYING_A_PACK,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(184),0,PIXELS(376),FACING_SOUTH,TALK_FACING_PARTY,0},{SCENE_TABLE_END}};
static const struct ActorTemplate parishHallActors[]={
 {SPRITE_OLD_MAN_IN_BLUE_CAP,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(200),0,PIXELS(136),FACING_SOUTH,TALK_FACING_PARTY,0},
 {SPRITE_WOMAN_IN_GREEN_DRESS,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(232),0,PIXELS(184),FACING_SOUTH,TALK_FACING_PARTY,0},{SCENE_TABLE_END}};
/* The garden caretaker explains the existing aid and harvest sequence without advancing it. */
static void VeilrestGardenCaretaker(void) {
 Event_Start();
 if (!GameFlag_Get(FLAG_VEILREST_HERB_GIVEN) || !GameFlag_Get(FLAG_VEILREST_WATER_DELIVERED))
   BlackmereSay(ACTOR_FIRST_PLACED+2,MsgVeilrestCaretakerAid);
 else if (GameFlag_Get(FLAG_VEILREST_GARDEN_CLAIMED))
   BlackmereSay(ACTOR_FIRST_PLACED+2,MsgVeilrestCaretakerAfter);
 else if (GameFlag_Get(FLAG_VEILREST_GARDEN_WEST) && GameFlag_Get(FLAG_VEILREST_GARDEN_EAST))
   BlackmereSay(ACTOR_FIRST_PLACED+2,MsgVeilrestCaretakerPack);
 else BlackmereSay(ACTOR_FIRST_PLACED+2,MsgVeilrestCaretakerTend);
 Event_End();
}
/* Two separate beds and a communal packing basket. The prior water and
 * medicine tasks must actually be complete. No item or flag is consumed. */
static void VeilrestGardenBed(s32 flag) {
 Event_Start();
 if (!GameFlag_Get(FLAG_VEILREST_HERB_GIVEN) || !GameFlag_Get(FLAG_VEILREST_WATER_DELIVERED))
   FieldMessage_Show(MsgVeilrestGardenNeed,1);
 else if (GameFlag_Get(flag)) FieldMessage_Show(MsgVeilrestGardenTended,1);
 else {
   GameFlag_Set(flag);
   FieldMessage_Show(flag==FLAG_VEILREST_GARDEN_WEST?MsgVeilrestGardenWest:MsgVeilrestGardenEast,1);
 }
 Event_End();
}
static void VeilrestGardenWest(void) { VeilrestGardenBed(FLAG_VEILREST_GARDEN_WEST); }
static void VeilrestGardenEast(void) { VeilrestGardenBed(FLAG_VEILREST_GARDEN_EAST); }
static void VeilrestGardenBasket(void) {
 Event_Start();
 if (!GameFlag_Get(FLAG_VEILREST_HERB_GIVEN) || !GameFlag_Get(FLAG_VEILREST_WATER_DELIVERED))
   FieldMessage_Show(MsgVeilrestGardenNeed,1);
 else if (GameFlag_Get(FLAG_VEILREST_GARDEN_CLAIMED)) FieldMessage_Show(MsgVeilrestGardenRepeat,1);
 else if (!GameFlag_Get(FLAG_VEILREST_GARDEN_WEST) || !GameFlag_Get(FLAG_VEILREST_GARDEN_EAST))
   FieldMessage_Show(MsgVeilrestGardenHint,1);
 else if (PartyInventory_Add(ITEM_VIAL)==-1) FieldMessage_Show(MsgVeilrestGardenFull,1);
 else {
   GameFlag_Set(FLAG_VEILREST_GARDEN_CLAIMED);
   FieldMessage_Show(MsgVeilrestGardenReward,1);
   ItemDisplay_ShowItem(ITEM_VIAL,3);
 }
 Event_End();
}
static void VeilrestReliefAttendant(void) {
 Event_Start();
 /* The relief attendant carries supplies to the kitchen. An actual drawn
  * bucket is required; declining preserves it for the original route. */
 if (!GameFlag_Get(FLAG_VEILREST_WATER_DELIVERED) &&
     GameFlag_Get(FLAG_VEILREST_WATER_REQUEST) &&
     GameFlag_Get(FLAG_VEILREST_BUCKET_BORROWED) &&
     GameFlag_Get(FLAG_VEILREST_WATER_DRAWN)) {
   Event_SetMessageId(MsgVeilrestWaterHandoverChoice);
   Event_OpenMessage(ACTOR_FIRST_PLACED+1,0);
   if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0)==0) {
     GameFlag_Set(FLAG_VEILREST_WATER_DELIVERED);
     BlackmereSay(ACTOR_FIRST_PLACED+1,MsgVeilrestWaterHandoverThanks);
   } else BlackmereSay(ACTOR_FIRST_PLACED+1,MsgVeilrestWaterHandoverDecline);
 } else if (GameFlag_Get(FLAG_VEILREST_HERB_GIVEN) && GameFlag_Get(FLAG_VEILREST_WATER_DELIVERED))
   BlackmereSay(ACTOR_FIRST_PLACED+1,MsgWeyardVeilrestReliefBoth);
 else if (GameFlag_Get(FLAG_VEILREST_HERB_GIVEN))
   BlackmereSay(ACTOR_FIRST_PLACED+1,MsgWeyardVeilrestReliefMedicine);
 else if (GameFlag_Get(FLAG_VEILREST_WATER_DELIVERED))
   BlackmereSay(ACTOR_FIRST_PLACED+1,MsgWeyardVeilrestReliefWater);
 else BlackmereSay(ACTOR_FIRST_PLACED+1,MsgWeyardVeilrestReliefBefore);
 Event_End();
}
static const struct ActorTemplate veilrestActors[]={
 {SPRITE_MAN_CARRYING_A_PACK,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(200),0,PIXELS(216),FACING_SOUTH,TALK_FACING_PARTY,0},
 {SPRITE_WOMAN_IN_BLUE_DRESS,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(376),0,PIXELS(200),FACING_SOUTH,TALK_FACING_PARTY,0},
 {SPRITE_OLD_WOMAN,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(360),0,PIXELS(296),FACING_WEST,TALK_FACING_PARTY,0},
 {SPRITE_MAN_WITH_DARK_HAIR,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(216),0,PIXELS(392),FACING_SOUTH,TALK_FACING_PARTY,0},{SCENE_TABLE_END}};
static const struct ActorTemplate veilrestInfirmaryActors[]={
 {SPRITE_WOMAN_IN_GREEN_APRON,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(184),0,PIXELS(184),FACING_SOUTH,TALK_FACING_PARTY,0},
 {SPRITE_MAN_CARRYING_A_PACK,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(104),0,PIXELS(200),FACING_EAST,TALK_FACING_PARTY,0},
 {SPRITE_GIRL_IN_PINK,FLAG_VEILREST_HERB_GIVEN,MOVEMENT_TYPE_STAND,PIXELS(120),0,PIXELS(88),FACING_SOUTH,TALK_FACING_PARTY,0},{SCENE_TABLE_END}};
static const struct Trigger parishTriggers[]={
 {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
 {TRIGGER_EXIT,6,CONDITION_ALWAYS,6},
 {TRIGGER_EXIT,5,CONDITION_ALWAYS,5},
 {TRIGGER_EXIT,3,CONDITION_ALWAYS,3},{TRIGGER_EXIT,4,CONDITION_ALWAYS,4},
 {TRIGGER_EXIT,2,CONDITION_ALWAYS,2},{TRIGGER_TALK,ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT(ParishWitness)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,MSGNO(MsgWeyardParishWitnessMind)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED+1,CONDITION_ALWAYS,EVENT(ParishOrchardKeeper)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED+1,CONDITION_ALWAYS,MSGNO(MsgWeyardParishOrchardKeeperMind)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED+2,CONDITION_ALWAYS,EVENT(ParishCourtResident)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED+2,CONDITION_ALWAYS,MSGNO(MsgWeyardParishCourtMind)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED+3,CONDITION_ALWAYS,EVENT(ParishAssemblyResident)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED+3,CONDITION_ALWAYS,MSGNO(MsgWeyardParishAssemblyMind)},{TRIGGERS_END}};
static const struct Trigger parishHallTriggers[]={
 {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{TRIGGER_TALK,ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT(ParishKeeper)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED+1,CONDITION_ALWAYS,EVENT(ParishPetitioner)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,MSGNO(MsgWeyardParishKeeperMind)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED+1,CONDITION_ALWAYS,MSGNO(MsgWeyardParishPetitionerMind)},{TRIGGERS_END}};
static const struct Trigger veilrestTriggers[]={
 {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
 {TRIGGER_EXIT,5,CONDITION_ALWAYS,5},{TRIGGER_EXIT,6,CONDITION_ALWAYS,6},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),50,CONDITION_ALWAYS,EVENT(VeilrestWell)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),51,CONDITION_ALWAYS,EVENT(VeilrestGardenWest)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),52,CONDITION_ALWAYS,EVENT(VeilrestGardenEast)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),53,CONDITION_ALWAYS,EVENT(VeilrestGardenBasket)},
 {TRIGGER_EXIT,3,CONDITION_ALWAYS,3},{TRIGGER_EXIT,4,CONDITION_ALWAYS,4},
 {TRIGGER_EXIT,2,CONDITION_ALWAYS,2},{TRIGGER_TALK,ACTOR_FIRST_PLACED,CONDITION_ALWAYS,MSGNO(MsgWeyardVeilrestRefugee)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,MSGNO(MsgWeyardVeilrestRefugeeMind)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED+1,CONDITION_ALWAYS,EVENT(VeilrestReliefAttendant)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED+1,CONDITION_ALWAYS,MSGNO(MsgWeyardVeilrestReliefMind)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED+2,CONDITION_ALWAYS,EVENT(VeilrestGardenCaretaker)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED+2,CONDITION_ALWAYS,MSGNO(MsgVeilrestCaretakerMind)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED+3,IF_FLAG_SET(FLAG_VEILREST_GARDEN_CLAIMED),MSGNO(MsgWeyardVeilrestLookoutAfter)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED+3,CONDITION_ALWAYS,MSGNO(MsgWeyardVeilrestLookout)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED+3,CONDITION_ALWAYS,MSGNO(MsgWeyardVeilrestLookoutMind)},{TRIGGERS_END}};
static const struct Trigger veilrestInfirmaryTriggers[]={
 {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{TRIGGER_TALK,ACTOR_FIRST_PLACED,CONDITION_ALWAYS,EVENT(VeilrestCaregiver)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,MSGNO(MsgWeyardVeilrestCaregiverMind)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED+1,IF_FLAG_SET(FLAG_VEILREST_HERB_GIVEN),MSGNO(MsgWeyardVeilrestPatientAfter)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED+1,CONDITION_ALWAYS,MSGNO(MsgWeyardVeilrestPatient)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED+1,IF_FLAG_SET(FLAG_VEILREST_WATER_DELIVERED),MSGNO(MsgWeyardVeilrestPatientAfterMind)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED+1,CONDITION_ALWAYS,MSGNO(MsgWeyardVeilrestPatientMind)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED+2,IF_FLAG_SET(FLAG_VEILREST_HERB_GIVEN),MSGNO(MsgWeyardVeilrestDaughterReady)},
 {TRIGGER_TALK,ACTOR_FIRST_PLACED+2,CONDITION_ALWAYS,MSGNO(MsgWeyardVeilrestDaughterSick)},
 {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED+2,CONDITION_ALWAYS,MSGNO(MsgWeyardVeilrestDaughterSickMind)},{TRIGGERS_END}};

static const struct SceneEntrance parishReaderHomeEntrances[]={{1,CONDITION_ALWAYS,152,0,200,FACING_NORTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const u32 parishReaderHomeExits[]={SCENE_EXITS(ParishReaderHome),SCENE_EXIT(1,ForsakenParish,3),SCENE_EXITS_END};
static const struct ActorTemplate parishReaderHomeActors[]={{SPRITE_MAN_WITH_GLASSES,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(136),0,PIXELS(136),FACING_SOUTH,TALK_FACING_PARTY,0},{SCENE_TABLE_END}};
static const struct Trigger parishReaderHomeTriggers[]={{TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{TRIGGER_TALK,ACTOR_FIRST_PLACED,CONDITION_ALWAYS,MSGNO(MsgWeyardParishReaderHomeTalk)},{PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,MSGNO(MsgWeyardParishReaderHomeMind)},{TRIGGERS_END}};

static const struct SceneEntrance parishShelterEntrances[]={{1,CONDITION_ALWAYS,152,0,200,FACING_NORTH,0,-1,-1,-1,-1,0},{SCENE_TABLE_END}};
static const u32 parishShelterExits[]={SCENE_EXITS(ParishShelter),SCENE_EXIT(1,ForsakenParish,4),SCENE_EXITS_END};
static const struct ActorTemplate parishShelterActors[]={{SPRITE_WOMAN_IN_GREEN_DRESS,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(120),0,PIXELS(104),FACING_SOUTH,TALK_FACING_PARTY,0},{SCENE_TABLE_END}};
static const struct Trigger parishShelterTriggers[]={{TRIGGER_EXIT,1,CONDITION_ALWAYS,1},{TRIGGER_TALK,ACTOR_FIRST_PLACED,CONDITION_ALWAYS,MSGNO(MsgWeyardParishShelterTalk)},{PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,CONDITION_ALWAYS,MSGNO(MsgWeyardParishShelterMind)},{TRIGGERS_END}};

static const struct Trigger noTriggers[]={{TRIGGERS_END}};
static const u32 noExits[]={SCENE_EXITS_END};
/* Sunken Aqueduct: optional side route; exact-world acceptance remains pending.
 * Drain-only transitions replay the visual and collision strips on scene entry. */
#include "aqueduct_strips.inc"
/* R463 save cells that remain walkable but are cut off from the town.
 * Match only the old footprint, not the surrounding occupied buildings. */
static s32 Gaol_IsStrandedTownCell(s32 column, s32 row) {
    if (GAOL_IS(Mournhollow))
        return column == 1 && row == 13;
    if (!GAOL_IS(Veilrest))
        return 0;
    switch (column) {
    case 4:  return row == 12;
    case 14: return row == 5;
    case 27: return row >= 15 && row <= 21;
    case 28: return row >= 15 && row <= 19;
    case 29: return row == 15 || row == 18;
    case 30: return row == 18;
    case 32: return row == 6;
    default: return 0;
    }
}

static void Gaol_SettleKeptPosition(s32 x,s32 z) {
 struct Actor *leader;
 if (!GameFlag_Get(FLAG_KEEP_PARTY_POSITION)) return;
 leader=Actor_Get(ACTOR_PARTY_LEADER);
 if (leader==NULL) return;
 if (MapGrid_GetMetatileBehaviorAt(0,leader->x.fixed,leader->z.fixed)!=255 &&
     !Gaol_IsStrandedTownCell(leader->x.part.pixel >> 4, leader->z.part.pixel >> 4))
     return;
 Actor_SetPosition(ACTOR_PARTY_LEADER,x,z);
 Actor_FaceDirection(ACTOR_PARTY_LEADER,FACING_NORTH,0);
 MapGrid_CenterOnFollowedPoint();
}
static void AqueductNotice(void) {
 Event_Start();
 if (!GameFlag_Get(FLAG_AQUEDUCT_WEST)) FieldMessage_Show(MsgWeyardAqueductNeedWest,1);
 else if (!GameFlag_Get(FLAG_AQUEDUCT_OUTLET)) FieldMessage_Show(MsgWeyardAqueductNeedOutlet,1);
 else if (!GameFlag_Get(FLAG_AQUEDUCT_EAST)) FieldMessage_Show(MsgWeyardAqueductNeedEast,1);
 else if (!GameFlag_Get(FLAG_AQUEDUCT_INSPECTED)) FieldMessage_Show(MsgWeyardAqueductNeedInspection,1);
 else if (!GameFlag_Get(FLAG_AQUEDUCT_DRAINED)) FieldMessage_Show(MsgWeyardAqueductInspect,1);
 else FieldMessage_Show(MsgWeyardAqueductRestoredNotice,1);
 Event_End();
}
static void AqueductWest(void) {
 Event_Start();
 if (!GameFlag_Get(FLAG_AQUEDUCT_WEST)) {
   Apply(sAqueductWest); GameFlag_Set(FLAG_AQUEDUCT_WEST); Event_PlaySong(SE_SWITCH);
   FieldMessage_Show(MsgWeyardAqueductWest,1);
 } else FieldMessage_Show(MsgWeyardAqueductWest,1);
 Event_End();
}
static void AqueductOutlet(void) {
 Event_Start();
 if (!GameFlag_Get(FLAG_AQUEDUCT_WEST)) FieldMessage_Show(MsgWeyardAqueductNeedWest,1);
 else if (GameFlag_Get(FLAG_AQUEDUCT_OUTLET)) {
  if (GameFlag_Get(FLAG_AQUEDUCT_EAST)) FieldMessage_Show(MsgWeyardAqueductEast,1);
  else FieldMessage_Show(MsgWeyardAqueductOutlet,1);
 }
 else { Apply(sAqueductOutlet); GameFlag_Set(FLAG_AQUEDUCT_OUTLET); Event_PlaySong(SE_SWITCH); FieldMessage_Show(MsgWeyardAqueductOutlet,1); }
 Event_End();
}
static void AqueductEast(void) {
 Event_Start();
 if (!GameFlag_Get(FLAG_AQUEDUCT_WEST)) FieldMessage_Show(MsgWeyardAqueductNeedWest,1);
 else if (!GameFlag_Get(FLAG_AQUEDUCT_OUTLET)) FieldMessage_Show(MsgWeyardAqueductNeedOutlet,1);
 else if (GameFlag_Get(FLAG_AQUEDUCT_EAST)) FieldMessage_Show(GameFlag_Get(FLAG_AQUEDUCT_INSPECTED) ? MsgWeyardAqueductInspect : MsgWeyardAqueductEast,1);
 else { Apply(sAqueductEast); GameFlag_Set(FLAG_AQUEDUCT_EAST); Event_PlaySong(SE_SWITCH); FieldMessage_Show(MsgWeyardAqueductEast,1); }
 Event_End();
}
static void AqueductInspect(void) {
 Event_Start();
 if (GameFlag_Get(FLAG_AQUEDUCT_EAST)) { GameFlag_Set(FLAG_AQUEDUCT_INSPECTED); FieldMessage_Show(MsgWeyardAqueductInspect,1); }
 else if (!GameFlag_Get(FLAG_AQUEDUCT_WEST)) FieldMessage_Show(MsgWeyardAqueductNeedWest,1);
 else if (!GameFlag_Get(FLAG_AQUEDUCT_OUTLET)) FieldMessage_Show(MsgWeyardAqueductNeedOutlet,1);
 else FieldMessage_Show(MsgWeyardAqueductNeedEast,1);
 Event_End();
}
static void AqueductGauge(void) {
 Event_Start();
 GameFlag_Set(FLAG_AQUEDUCT_GAUGE);
 if (GameFlag_Get(FLAG_AQUEDUCT_DRAINED)) FieldMessage_Show(MsgWeyardAqueductPressureSafe,1);
 else FieldMessage_Show(MsgWeyardAqueductGauge,1);
 Event_End();
}
static void AqueductDrain(void) {
 Event_Start();
 if (!GameFlag_Get(FLAG_AQUEDUCT_GAUGE)) FieldMessage_Show(MsgWeyardAqueductNeedGauge,1);
 else if (GameFlag_Get(FLAG_AQUEDUCT_DRAINED)) FieldMessage_Show(MsgWeyardAqueductPressureSafe,1);
 else { Apply(sAqueductRegulator); GameFlag_Set(FLAG_AQUEDUCT_DRAINED); Event_PlaySong(SE_SWITCH); FieldMessage_Show(MsgWeyardAqueductDrain,1); }
 Event_End();
}
/* The Cistern Beast: chained behind the door to guard the water, and let out to the river, not killed (approved December 16).
 * Once for everyone, also where both rewards were taken before it existed. */
static void AqueductSay(s32 character,s32 actor,s32 msg) {
 if (GameFlag_Get(FLAG_IN_PARTY(character))) BlackmereSay(actor|SPEAKER_WINDOW_ABOVE,msg);
}
static void AqueductGuardianBattle(void) {
 s16 oldSpecial=gSaveBlock.special, oldMusic=gSaveBlock.battleMusic;
 if (gFieldWork->encounter || gFieldWork->mode != ACTOR_SYSTEM_MAP || GameFlag_Get(FLAG_LINK_BATTLE)) return;
 Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_AQUEDUCT_GUARDIAN,0);
 if (gFieldWork->encounter == FORMATION_CISTERN_BEAST) {
   gSaveBlock.special=(u16)(s32)&ResourceId_MercuryLighthouseBackdrop;
   gSaveBlock.sequenceResult=0;
   GameFlag_Set(FLAG_AQUEDUCT_GUARDIAN_PENDING);
   Event_SetAfterBattleDestination((s32)&SceneId_AqueductRegulator,2);
   Event_SetDefeatDestination(-1,-1);
   Battle_SetType(BATTLE_TYPE_SCRIPTED);
 } else {
   gFieldWork->encounter=0; gSaveBlock.special=oldSpecial; gSaveBlock.battleMusic=oldMusic;
 }
}
static void AqueductGuardian(void) {
 FieldMessage_Show(MsgAqueductGuardianChains,1);
 AqueductSay(GARET,ACTOR_GARET,MsgAqueductGuardianGaret);
 AqueductSay(IVAN,ACTOR_IVAN,MsgAqueductGuardianIvan);
 Event_SetMessageId(MsgAqueductGuardianChoice);
 Event_OpenMessage(ACTOR_PARTY_LEADER,0);
 if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER,0)==0) AqueductGuardianBattle();
}
/* Only the one-enemy victory on the scripted return entrance clears it. An escape puts the party back at the way in. */
static void AqueductGuardianReturn(void) {
 s32 pending=GameFlag_Get(FLAG_AQUEDUCT_GUARDIAN_PENDING);
 GameFlag_Clear(FLAG_AQUEDUCT_GUARDIAN_PENDING);
 if (!pending || GameFlag_Get(FLAG_KEEP_PARTY_POSITION) || gSaveBlock.entrance!=2) return;
 if (gSaveBlock.sequenceResult!=1) {
   Actor_SetPosition(ACTOR_PARTY_LEADER,PIXELS(176),PIXELS(344));
   Actor_FaceDirection(ACTOR_PARTY_LEADER,FACING_NORTH,0);
   MapGrid_CenterOnFollowedPoint();
   return;
 }
 GameFlag_Set(FLAG_AQUEDUCT_GUARDIAN_CLEARED);
 Event_Start();
 MapGrid_CenterOnFollowedPoint(); WaitFrames(1);
 Event_StartScreenTransition(); Event_WaitTransitionFrames();
 FieldMessage_Show(MsgAqueductGuardianGone,1);
 AqueductSay(MIA,ACTOR_MIA,MsgAqueductGuardianMia);
 AqueductSay(GARET,ACTOR_GARET,MsgAqueductGuardianGaretAfter);
 FieldMessage_Show(MsgAqueductSecondRecord,1);
 Event_End();
}
static void AqueductReward(void) {
 Event_Start();
 if (!GameFlag_Get(FLAG_AQUEDUCT_DRAINED)) FieldMessage_Show(MsgWeyardAqueductNeedDrain,1);
 else if (!GameFlag_Get(FLAG_AQUEDUCT_GUARDIAN_CLEARED)) AqueductGuardian();
 else if (!GameFlag_Get(FLAG_AQUEDUCT_RING_CLAIMED)) {
   FieldMessage_Show(MsgWeyardAqueductMaintenanceRecord,1);
   if (PartyInventory_Add(ITEM_REGULATOR_RING)==-1) FieldMessage_Show(MsgWeyardAqueductRingFull,1);
   else { GameFlag_Set(FLAG_AQUEDUCT_RING_CLAIMED); FieldMessage_Show(MsgWeyardAqueductRingClaimed,1); }
 }
 else if (GameFlag_Get(FLAG_AQUEDUCT_REWARD)) FieldMessage_Show(MsgWeyardAqueductEmpty,1);
 else if (PartyInventory_Add(ITEM_VIAL)==-1) FieldMessage_Show(MsgWeyardAqueductFull,1);
 else { GameFlag_Set(FLAG_AQUEDUCT_REWARD); FieldMessage_Show(MsgWeyardAqueductReward,1); }
 Event_End();
}
static const struct SceneEntrance aqueductGalleryEntrances[] = {
 {1,CONDITION_ALWAYS,288,0,472,FACING_NORTH,0,-1,-1,-1,-1,0},
 {2,CONDITION_ALWAYS,280,0,104,FACING_SOUTH,0,-1,-1,-1,-1,0},
 /* The tunnel under the basins is a second room of the same map: west end, west basin, east end, east basin. */
 {3,CONDITION_ALWAYS,104,0,648,FACING_SOUTH,0,-1,-1,-1,-1,0},
 {4,CONDITION_ALWAYS,104,-32,184,FACING_SOUTH,0,-1,-1,-1,-1,0},
 {5,CONDITION_ALWAYS,472,0,648,FACING_SOUTH,0,-1,-1,-1,-1,0},
 {6,CONDITION_ALWAYS,472,-32,184,FACING_SOUTH,0,-1,-1,-1,-1,0},
 {SCENE_TABLE_END}
};
static const struct SceneEntrance aqueductRegulatorEntrances[] = {
 {1,CONDITION_ALWAYS,176,0,344,FACING_NORTH,0,-1,-1,-1,-1,0},
 /* Before the door in the drained bed: back from the Cistern Beast. */
 {2,CONDITION_ALWAYS,168,-32,232,FACING_NORTH,0,-1,-1,-1,-1,0},
 {SCENE_TABLE_END}
};
/* The stone that stops the tunnel's outlet, and the socket Move slides it into (specs/aqueduct/three_rooms.py). */
enum { AQUEDUCT_STONE=ACTOR_FIRST_PLACED, AQUEDUCT_SOCKET_X=5, AQUEDUCT_SOCKET_Z=48 };
static void AqueductStoneMoved(void) {
 struct Actor *stone=Actor_GetById(AQUEDUCT_STONE);
 if (!stone || GameFlag_Get(FLAG_AQUEDUCT_OUTLET)) return;
 if (stone->x.part.pixel/16!=AQUEDUCT_SOCKET_X || stone->z.part.pixel/16!=AQUEDUCT_SOCKET_Z) return;
 Sound_PlaySong(SE_FLOOR_SWITCH);
 stone->y.fixed-=PIXELS(2);
 stone->targetY=stone->y.fixed;
 AqueductOutlet();
}
static void AqueductStoneExamined(void) {
 Event_Start();
 if (!GameFlag_Get(FLAG_AQUEDUCT_OUTLET)) FieldMessage_Show(MsgWeyardAqueductNeedOutlet,1);
 else FieldMessage_Show(GameFlag_Get(FLAG_AQUEDUCT_EAST) ? MsgWeyardAqueductEast : MsgWeyardAqueductOutlet,1);
 Event_End();
}
static const struct ActorTemplate aqueductGalleryActors[]={
 {SPRITE_STONE_STATUE,FLAG_AQUEDUCT_OUTLET,MOVEMENT_TYPE_STAND,PIXELS(88),0,PIXELS(760),FACING_SOUTH,TALK_FACING_KEEP,0},
 {SPRITE_STONE_STATUE,IF_FLAG_SET(FLAG_AQUEDUCT_OUTLET),MOVEMENT_TYPE_STAND,PIXELS(88),0,PIXELS(776),FACING_SOUTH,TALK_FACING_KEEP,0},
 {SCENE_TABLE_END}};
static const u32 aqueductGalleryExits[]={SCENE_EXITS(AqueductGallery),SCENE_EXIT(1,WorldMap,WORLD_MAP_FROM_AQUEDUCT),SCENE_EXIT(2,AqueductRegulator,1),
 SCENE_EXIT(3,AqueductGallery,3),SCENE_EXIT(4,AqueductGallery,4),SCENE_EXIT(5,AqueductGallery,5),SCENE_EXIT(6,AqueductGallery,6),SCENE_EXITS_END};
static const u32 aqueductRegulatorExits[]={SCENE_EXITS(AqueductRegulator),SCENE_EXIT(1,AqueductGallery,2),SCENE_EXITS_END};
static const struct Trigger aqueductGalleryTriggers[]={
 {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
 {TRIGGER_EXIT,2,IF_FLAG_SET(FLAG_AQUEDUCT_INSPECTED),2},
 {TRIGGER_EXIT,3,IF_FLAG_SET(FLAG_AQUEDUCT_WEST),3},{TRIGGER_EXIT,4,IF_FLAG_SET(FLAG_AQUEDUCT_WEST),4},
 {TRIGGER_EXIT,5,IF_FLAG_SET(FLAG_AQUEDUCT_EAST),5},{TRIGGER_EXIT,6,IF_FLAG_SET(FLAG_AQUEDUCT_EAST),6},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),50,CONDITION_ALWAYS,EVENT(AqueductWest)},
 {PSYNERGY_ON_ACTOR(ABILITY_MOVE),AQUEDUCT_STONE,FLAG_AQUEDUCT_OUTLET,EVENT(AqueductStoneMoved)},
 {TRIGGER_TALK,AQUEDUCT_STONE,CONDITION_ALWAYS,EVENT(AqueductStoneExamined)},
 {TRIGGER_TALK,AQUEDUCT_STONE+1,CONDITION_ALWAYS,EVENT(AqueductStoneExamined)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),52,CONDITION_ALWAYS,EVENT(AqueductEast)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),53,CONDITION_ALWAYS,EVENT(AqueductInspect)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),54,CONDITION_ALWAYS,EVENT(AqueductNotice)}, {TRIGGERS_END}};
static const struct Trigger aqueductRegulatorTriggers[]={
 {TRIGGER_EXIT,1,CONDITION_ALWAYS,1},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),50,CONDITION_ALWAYS,EVENT(AqueductGauge)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),51,CONDITION_ALWAYS,EVENT(AqueductDrain)},
 {EXAMINE_TRIGGER(EXAMINE_SILENT),52,CONDITION_ALWAYS,EVENT(AqueductReward)}, {TRIGGERS_END}};
const struct SceneEntrance *Scene_GetEntrances(void){if(GAOL_IS(GaolDetention))return detentionEntrances;if(GAOL_IS(GaolServiceLower))return serviceLowerEntrances;if(GAOL_IS(ParishPantry))return parishPantryEntrances;if(GAOL_IS(ParishMenderHome))return parishMenderHomeEntrances;if(GAOL_IS(AqueductGallery))return aqueductGalleryEntrances;if(GAOL_IS(AqueductRegulator))return aqueductRegulatorEntrances;if(GAOL_IS(ParishShelter))return parishShelterEntrances;if(GAOL_IS(ParishReaderHome))return parishReaderHomeEntrances;if(GAOL_IS(ForsakenParish))return parishEntrances;if(GAOL_IS(ForsakenParishHall))return parishHallEntrances;if(GAOL_IS(VeilrestKitchen))return veilrestKitchenEntrances;if(GAOL_IS(VeilrestLodging))return veilrestLodgingEntrances;if(GAOL_IS(VeilrestFamilyHome))return veilrestFamilyHomeEntrances;if(GAOL_IS(VeilrestProvisioner))return veilrestProvisionerEntrances;if(GAOL_IS(Veilrest))return veilrestEntrances;if(GAOL_IS(VeilrestInfirmary))return veilrestInfirmaryEntrances;if(GAOL_IS(MournhollowEastHome))return MournhollowEastHomeEntrances;return GAOL_IS(Mournhollow)?MournhollowEntrances:GAOL_IS(MournhollowRecords)?MournhollowRecordsEntrances:GAOL_IS(MournhollowCottage)?MournhollowCottageEntrances:GAOL_IS(MournhollowHome)?MournhollowHomeEntrances:GAOL_IS(MournhollowProvisioner)?MournhollowProvisionerEntrances:GAOL_IS(BlackmereWorkshop)?workshopEntrances:GAOL_IS(BlackmereFamilyHome)?familyhomeEntrances:GAOL_IS(BlackmereClerkHome)?clerkhomeEntrances:GAOL_IS(OssuaryGallery)?ossuaryGalleryEntrances:GAOL_IS(OssuaryVault)?ossuaryVaultEntrances:GAOL_IS(GaolArchive)?archiveEntrances:GAOL_IS(BlackmereHome)?homeEntrances:GAOL_IS(BlackmereDepot)?depotEntrances:GAOL_IS(Blackmere)?blackmereEntrances:GAOL_IS(GaolWard)?wardEntrances:intakeEntrances;}
const u32 *Scene_GetExits(void){if(GAOL_IS(GaolDetention))return detentionExits;if(GAOL_IS(GaolServiceLower))return serviceLowerExits;if(GAOL_IS(ParishPantry))return parishPantryExits;if(GAOL_IS(ParishMenderHome))return parishMenderHomeExits;if(GAOL_IS(AqueductGallery))return aqueductGalleryExits;if(GAOL_IS(AqueductRegulator))return aqueductRegulatorExits;if(GAOL_IS(ParishShelter))return parishShelterExits;if(GAOL_IS(ParishReaderHome))return parishReaderHomeExits;if(GAOL_IS(ForsakenParish))return parishExits;if(GAOL_IS(ForsakenParishHall))return parishHallExits;if(GAOL_IS(VeilrestKitchen))return veilrestKitchenExits;if(GAOL_IS(VeilrestLodging))return veilrestLodgingExits;if(GAOL_IS(VeilrestFamilyHome))return veilrestFamilyHomeExits;if(GAOL_IS(VeilrestProvisioner))return veilrestProvisionerExits;if(GAOL_IS(Veilrest))return veilrestExits;if(GAOL_IS(VeilrestInfirmary))return veilrestInfirmaryExits;if(GAOL_IS(Mournhollow))return MournhollowExits;if(GAOL_IS(MournhollowRecords))return MournhollowRecordsExits;if(GAOL_IS(MournhollowCottage))return MournhollowCottageExits;if(GAOL_IS(MournhollowHome))return MournhollowHomeExits;if(GAOL_IS(MournhollowProvisioner))return MournhollowProvisionerExits;if(GAOL_IS(MournhollowEastHome))return MournhollowEastHomeExits;if(GAOL_IS(BlackmereWorkshop))return workshopExits;if(GAOL_IS(BlackmereFamilyHome))return familyhomeExits;if(GAOL_IS(BlackmereClerkHome))return clerkhomeExits;if(GAOL_IS(OssuaryGallery))return ossuaryGalleryExits;if(GAOL_IS(OssuaryVault))return ossuaryVaultExits;if(GAOL_IS(GaolArchive))return archiveExits;if(GAOL_IS(BlackmereHome))return homeExits;if(GAOL_IS(BlackmereDepot))return depotExits;if(GAOL_IS(Blackmere))return blackmereExits;if(GAOL_IS(GaolWard))return wardExits;if(GAOL_IS(GaolIntake))return intakeExits;return noExits;}
const struct ActorTemplate *Scene_GetActorTemplates(void){if(GAOL_IS(GaolDetention))return detentionActors;if(GAOL_IS(GaolServiceLower))return serviceLowerActors;if(GAOL_IS(ParishPantry))return parishPantryActors;if(GAOL_IS(ParishMenderHome))return parishMenderHomeActors;if(GAOL_IS(AqueductGallery))return aqueductGalleryActors;if(GAOL_IS(AqueductRegulator))return noActors;if(GAOL_IS(ParishShelter))return parishShelterActors;if(GAOL_IS(ParishReaderHome))return parishReaderHomeActors;if(GAOL_IS(ForsakenParish))return parishActors;if(GAOL_IS(ForsakenParishHall))return parishHallActors;if(GAOL_IS(VeilrestKitchen))return veilrestKitchenActors;if(GAOL_IS(VeilrestLodging))return veilrestLodgingActors;if(GAOL_IS(VeilrestFamilyHome))return veilrestFamilyHomeActors;if(GAOL_IS(VeilrestProvisioner))return veilrestProvisionerActors;if(GAOL_IS(Veilrest))return veilrestActors;if(GAOL_IS(VeilrestInfirmary))return veilrestInfirmaryActors;if(GAOL_IS(BlackmereWorkshop))return workshopActors;if(GAOL_IS(BlackmereFamilyHome))return familyhomeActors;if(GAOL_IS(BlackmereClerkHome))return clerkhomeActors;if(GAOL_IS(BlackmereHome))return homeActors;if(GAOL_IS(BlackmereDepot))return depotActors;if(GAOL_IS(Blackmere))return blackmereActors;if(GAOL_IS(GaolWard))return wardActors;if(GAOL_IS(GaolIntake))return intakeActors;return noActors;}
const struct Trigger *Scene_GetTriggers(void){if(GAOL_IS(GaolDetention))return detentionTriggers;if(GAOL_IS(GaolServiceLower))return serviceLowerTriggers;if(GAOL_IS(ParishPantry))return parishPantryTriggers;if(GAOL_IS(ParishMenderHome))return parishMenderHomeTriggers;if(GAOL_IS(AqueductGallery))return aqueductGalleryTriggers;if(GAOL_IS(AqueductRegulator))return aqueductRegulatorTriggers;if(GAOL_IS(ParishShelter))return parishShelterTriggers;if(GAOL_IS(ParishReaderHome))return parishReaderHomeTriggers;if(GAOL_IS(ForsakenParish))return parishTriggers;if(GAOL_IS(ForsakenParishHall))return parishHallTriggers;if(GAOL_IS(VeilrestKitchen))return veilrestKitchenTriggers;if(GAOL_IS(VeilrestLodging))return veilrestLodgingTriggers;if(GAOL_IS(VeilrestFamilyHome))return veilrestFamilyHomeTriggers;if(GAOL_IS(VeilrestProvisioner))return veilrestProvisionerTriggers;if(GAOL_IS(Veilrest))return veilrestTriggers;if(GAOL_IS(VeilrestInfirmary))return veilrestInfirmaryTriggers;if(GAOL_IS(Mournhollow))return MournhollowTriggers;if(GAOL_IS(MournhollowRecords))return MournhollowRecordsTriggers;if(GAOL_IS(MournhollowCottage))return MournhollowCottageTriggers;if(GAOL_IS(MournhollowHome))return MournhollowHomeTriggers;if(GAOL_IS(MournhollowProvisioner))return MournhollowProvisionerTriggers;if(GAOL_IS(MournhollowEastHome))return MournhollowEastHomeTriggers;if(GAOL_IS(BlackmereWorkshop))return workshopTriggers;if(GAOL_IS(BlackmereFamilyHome))return familyhomeTriggers;if(GAOL_IS(BlackmereClerkHome))return clerkhomeTriggers;if(GAOL_IS(OssuaryGallery))return ossuaryGalleryTriggers;if(GAOL_IS(OssuaryVault))return ossuaryVaultTriggers;if(GAOL_IS(GaolArchive))return archiveTriggers;if(GAOL_IS(BlackmereHome))return homeTriggers;if(GAOL_IS(BlackmereDepot))return depotTriggers;if(GAOL_IS(Blackmere))return blackmereTriggers;if(GAOL_IS(GaolWard))return wardTriggers;if(GAOL_IS(GaolIntake))return intakeTriggers;return noTriggers;}
const struct SceneExitRegion *Scene_GetExitRegions(void){return NULL;}
s32 Gaol_Initialize(void){
 if(GAOL_IS(VeilrestFamilyHome)&&GameFlag_Get(FLAG_MOURNHOLLOW_REUNITED)&&Actor_GetById(ACTOR_VEILREST_TAM))
   Actor_SetPosition(ACTOR_VEILREST_TAM,PIXELS(136),PIXELS(136));
 if(GAOL_IS(GaolDetention)) {
  GaolDetention_BattleReturn();
  if(GameFlag_Get(FLAG_GAOL_DETENTION_LATCH)) GaolDetention_OpenGate();
  if(GameFlag_Get(FLAG_GAOL_DETENTION_RESCUE)) {GaolDetention_OpenRescue(); GaolDetention_OpenReturn(); Actor_SetPosition(DETENTION_PRISONER,PIXELS(632),PIXELS(312));}
 }
 if(GAOL_IS(GaolServiceLower)&&GameFlag_Get(FLAG_GAOL_SERVICE_WEIGHT))GaolService_OpenGate();
 if(GAOL_IS(GaolServiceLower)&&GameFlag_Get(FLAG_GAOL_INFIRMARY_OPEN))GaolService_OpenInfirmary();
 if(GAOL_IS(GaolServiceLower)&&GameFlag_Get(FLAG_GAOL_INFIRMARY_ESCORTED))Actor_SetPosition(GAOL_SURVIVOR_ACTOR,PIXELS(72),PIXELS(376));
 if(GAOL_IS(GaolServiceLower)&&GameFlag_Get(FLAG_GAOL_INFIRMARY_ESCORTED))GaolService_OpenSupplyWing();
 if(GAOL_IS(GaolServiceLower)&&GameFlag_Get(FLAG_GAOL_EAST_SHORTCUT))GaolService_OpenEastShortcut();
 if(GAOL_IS(AqueductGallery)){if(GameFlag_Get(FLAG_AQUEDUCT_WEST))Apply(sAqueductWest);if(GameFlag_Get(FLAG_AQUEDUCT_WEST)&&GameFlag_Get(FLAG_AQUEDUCT_OUTLET))Apply(sAqueductOutlet);if(GameFlag_Get(FLAG_AQUEDUCT_WEST)&&GameFlag_Get(FLAG_AQUEDUCT_OUTLET)&&GameFlag_Get(FLAG_AQUEDUCT_EAST))Apply(sAqueductEast);}
 if(GAOL_IS(AqueductRegulator)&&GameFlag_Get(FLAG_AQUEDUCT_DRAINED))Apply(sAqueductRegulator);
 if(GAOL_IS(AqueductGallery))Gaol_SettleKeptPosition(PIXELS(288),PIXELS(472));
 if(GAOL_IS(AqueductRegulator)){Gaol_SettleKeptPosition(PIXELS(176),PIXELS(344));AqueductGuardianReturn();}
 GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
 if(GAOL_IS(Mournhollow)) Gaol_SettleKeptPosition(PIXELS(232),PIXELS(344));
 if(GAOL_IS(ForsakenParish)) Gaol_SettleKeptPosition(PIXELS(280),PIXELS(472));
 if(GAOL_IS(Veilrest)) Gaol_SettleKeptPosition(PIXELS(264),PIXELS(456));
 if(GAOL_IS(Blackmere)){
  /* The depot authorizes release; show the collected stock on every exterior load. */
  if(GameFlag_Get(FLAG_BLACKMERE_RATIONS_RECONCILED))Apply(sBlackmereRationsReleased);
  Gaol_SettleKeptPosition(PIXELS(232),PIXELS(360));
  BlackmereLakeside();
  BlackmereTheftArrival();
 }
 if(GAOL_IS(OssuaryVault))OssuaryGuardianReturn();
 if(GAOL_IS(GaolArchive)) {
  /* Keep the complete actor sprite inside the viewport at the rear register.
   * The archive layout reserves an empty metatile row above each layer. */
  MapGrid_SetCameraBounds(0, -PIXELS(16), PIXELS(512), PIXELS(432));
  if(GameFlag_Get(FLAG_GAOL_ARCHIVE_OPEN))Apply(sArchiveOpen);
 }
 if(GAOL_IS(GaolIntake)&&GameFlag_Get(FLAG_GAOL_INTAKE_OPEN))Apply(sIntakeOpen);
 if(GAOL_IS(GaolWard)){
  if(GameFlag_Get(FLAG_GAOL_WARD_RELEASED)){Apply(sWardRelease);Apply(sWardBoth);}
  else if(GameFlag_Get(FLAG_GAOL_WARD_EAST))Apply(sWardEast);
  GaolCaptain_Arrive();
 }
 return 0;
}
