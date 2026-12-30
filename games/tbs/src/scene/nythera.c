/* Nythera scene overlay: separate resource; existing scene IDs and saved entrances. */
#include "graphics/palbuf.h"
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
#include "sprite_ids.h"
#include "ability_ids.h"
#include "game.h"
#include "item_ids.h"
#include "text/msg_ids.h"
#include "unit/shop/shop.h"
#include "songs.h"
#include "heart_campaign.h"
#include "resource_ids.h"
#include "frame.h"
#include "engine_call.h"
#include "field.h"
#include "graphics.h"
#include "script_operands.h"
#include "pushed_stone.h"

static s32 Nythera_Ask(s32 actor, s32 message) {
    Event_SetMessageId(message);
    Event_OpenMessage(actor, 0);
    return Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0;
}

/* Local inn uses the normal rest flow; no change to the permanent night. */
static void Northroad_TalkMoonlightInn(void) {
    Event_Start();
    Event_SetMessageId(MsgMoonlightLocalInside3);
    Event_ShowMessageAndWait(ACTOR_FIRST_PLACED, 0);
    Inn_CheckIn(INN_MOONLIGHT_VILLAGE, ACTOR_FIRST_PLACED);
    Event_End();
}
#include "nythera_gates.inc"
/* Three leaks run across the gallery, each barring the way to the next stone.
 * A stone slides only along its own dotted track (the map's overhead layer is
 * wall everywhere else), so none can be lost; one left short of its socket is
 * back at its start on the next visit. The last leak also opens the arch. */
struct NytheraLeak { s16 flag, x, z; };
static const struct NytheraLeak sNytheraLeaks[3] = {
    { FLAG_NYTHERA_LEAK_1, 104, 280 }, { FLAG_NYTHERA_LEAK_2, 264, 328 }, { FLAG_NYTHERA_REFLECTOR_ALIGNED, 344, 72 },
};
static void Northroad_SealLeak(s32 i) {
    if (i == 0) Northroad_SealLeak1();
    else if (i == 1) Northroad_SealLeak2();
    else { Northroad_SealLeak3(); Northroad_OpenReflectionGate(); }
}
static void Northroad_MoveReflectionStone(void) {
    s32 i;
    for (i = 0; i < 3; i++) {
        const struct NytheraLeak *leak = &sNytheraLeaks[i];
        struct Actor *stone = Actor_Get(ACTOR_FIRST_PLACED + i);
        if (!stone || GameFlag_Get(leak->flag) || stone->x.part.pixel != leak->x || stone->z.part.pixel != leak->z) continue;
        GameFlag_Set(leak->flag);
        Event_PlaySong(SE_STONE_GRIND);
        Northroad_SealLeak(i);
    }
}
/* The stones also go by hand, a square for each push. */
enum { TRIGGER_NYTHERA_PUSH = 1 };
static const s16 sNytheraStoneDone[3] = { FLAG_NYTHERA_LEAK_1, FLAG_NYTHERA_LEAK_2, FLAG_NYTHERA_REFLECTOR_ALIGNED };
static void Nythera_WatchStones(void) {
    void (*const watch)(s32, s32, const s16 *, s32) = PushedStone_Watch;
    watch(ACTOR_FIRST_PLACED, 3, sNytheraStoneDone, TRIGGER_NYTHERA_PUSH);
}
static void Nythera_PushStone(void) {
    s32 (*const push)(s32, s32, const s16 *) = PushedStone_Push;
    if (push(ACTOR_FIRST_PLACED, 3, sNytheraStoneDone) >= 0) Northroad_MoveReflectionStone();
}
static void Northroad_InitializeLeaks(void) {
    s32 i, done = GameFlag_Get(FLAG_NYTHERA_REFLECTOR_ALIGNED);   /* saves from before the leaks have the last flag alone */
    for (i = 0; i < 3; i++) {
        const struct NytheraLeak *leak = &sNytheraLeaks[i];
        if (done) GameFlag_Set(leak->flag);
        if (!GameFlag_Get(leak->flag)) continue;
        Actor_SetPosition(ACTOR_FIRST_PLACED + i, PIXELS(leak->x), PIXELS(leak->z));
        Northroad_SealLeak(i);
    }
}
/* The coolant control is an ordinary interaction, available before Mia
 * joins. Keep the historical FROZEN flag for compatibility with old saves. */
static void Northroad_OperateSpillway(void) {
    Event_Start();
    if (!GameFlag_Get(FLAG_NYTHERA_REFLECTOR_ALIGNED)) {
        FieldMessage_Show(MsgNytheraCoolantHint, FIELD_MESSAGE_ZOOM);
    } else if (GameFlag_Get(FLAG_NYTHERA_COOLANT_FROZEN)) {
        FieldMessage_Show(MsgNytheraCoolantDone, FIELD_MESSAGE_ZOOM);
    } else {
        GameFlag_Set(FLAG_NYTHERA_COOLANT_FROZEN);
        Event_PlaySong(SE_STONE_GRIND);
        Northroad_OpenSpillwayGate();
        FieldMessage_Show(MsgNytheraCoolantOpened, FIELD_MESSAGE_ZOOM);
    }
    Event_End();
}
/* The receiver's defenses react to the party examining the statue. A
 * distinct return entrance and a pending flag reject stale victory results.
 * Do not activate the final containment system here: that is a later action. */
static void Nythera_AfterJezeraDuel(void);
static void Northroad_ChallengeReceiver(void) {
    s16 oldSpecial, oldMusic;
    if (!GameFlag_Get(FLAG_NYTHERA_REFLECTOR_ALIGNED) ||
        !GameFlag_Get(FLAG_NYTHERA_COOLANT_FROZEN) ||
        GameFlag_Get(FLAG_NYTHERA_GUARD_WON) ||
        GameFlag_Get(FLAG_NYTHERA_GUARD_PENDING) ||
        gFieldWork->encounter || gFieldWork->mode != ACTOR_SYSTEM_MAP ||
        GameFlag_Get(FLAG_LINK_BATTLE)) return;
    Event_Start();
    oldSpecial = gSaveBlock.special;
    oldMusic = gSaveBlock.battleMusic;
    Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_NYTHERA_RECEIVER, 0);
    if (gFieldWork->encounter == FORMATION_NYTHERA_RECEIVER_GUARD) {
        gSaveBlock.sequenceResult = 0;
        GameFlag_Set(FLAG_NYTHERA_GUARD_PENDING);
        Battle_SetType(BATTLE_TYPE_SCRIPTED);
        Event_SetAfterBattleDestination((s32)&SceneId_NorthroadNytheraReceiver, 2);
        Event_SetDefeatDestination(-1, -1);
    } else {
        gFieldWork->encounter = 0;
        gSaveBlock.special = oldSpecial;
        gSaveBlock.battleMusic = oldMusic;
    }
    Event_End();
}
#include "nythera_reveal.inc"
/* The final receiver is a separate action, never an automatic reward for
 * victory. Keep containment even if the party cannot carry the crystal. */
static void Northroad_ContainReceiver(void) {
    Event_Start();
    if (!GameFlag_Get(FLAG_NYTHERA_GUARD_WON) ||
        !GameFlag_Get(FLAG_NYTHERA_REFLECTOR_ALIGNED) ||
        !GameFlag_Get(FLAG_NYTHERA_COOLANT_FROZEN)) {
        FieldMessage_Show(MsgNytheraReceiverBlocked, FIELD_MESSAGE_ZOOM);
    } else {
        if (!GameFlag_Get(FLAG_NYTHERA_CONTAINED)) {
            if (!Nythera_Ask(ACTOR_FIRST_PLACED + 1, MsgNytheraReceiverOffer)) {
                Event_End();
                return;
            }
            /* Below the view, and before the flag: from then on every
             * template of hers is unveiled. */
            Event_CallWithLastActiveActorId(sRevealCloaked);
            GameFlag_Set(FLAG_NYTHERA_CONTAINED);
            Event_PlaySong(SE_STONE_GRIND);
            FieldMessage_Show(MsgNytheraReceiverClosed, FIELD_MESSAGE_ZOOM);
            Nythera_RevealJezera();
        }
        if (GameFlag_Get(FLAG_NYTHERA_REWARD)) {
            FieldMessage_Show(MsgNytheraReceiverDone, FIELD_MESSAGE_ZOOM);
        } else if (PartyInventory_Add(ITEM_PSY_CRYSTAL) != -1) {
            GameFlag_Set(FLAG_NYTHERA_REWARD);
            FieldMessage_Show(MsgNytheraReceiverReward, FIELD_MESSAGE_ZOOM);
        } else {
            FieldMessage_Show(MsgNytheraReceiverFull, FIELD_MESSAGE_ZOOM);
        }
    }
    Event_End();
}
static void Northroad_InitializeReceiver(void) {
    if (GameFlag_Get(FLAG_NYTHERA_GUARD_PENDING) &&
        GameFlag_Get(FLAG_NYTHERA_REFLECTOR_ALIGNED) &&
        GameFlag_Get(FLAG_NYTHERA_COOLANT_FROZEN) &&
        !GameFlag_Get(FLAG_KEEP_PARTY_POSITION) &&
        gSaveBlock.entrance == 2 && gSaveBlock.sequenceResult == 1) {
        GameFlag_Set(FLAG_NYTHERA_GUARD_WON);
        Import_ActorSetPosition(ACTOR_FIRST_PLACED, -64, -64);
    }
    GameFlag_Clear(FLAG_NYTHERA_GUARD_PENDING);
}

/* First visit: an unnamed resident attacks, recovers and flees. Her identity,
 * nature and reason for attacking remain deliberately undisclosed. */
#include "nythera_exterior_walkable.inc"
#include "frame.h"
#include "map_grid_scroll.h"
#include "menu_list.h"
#include "engine_call.h"
#include "graphics/vram_cache.h"
#include "system/io_reg.h"
#include "system/mem.h"
#include "nythera_fog.inc"

/* Nythera's exterior was rebuilt (December 15, 2026). A save made under an earlier layout restores the party where
 * it stood then, which may now be rock, water or a terrace face. If the leader's kept position is not walkable
 * ground of this layout, place the party at the world-map arrival instead of stranding it. Positions recorded in this
 * layout are always walkable, so ordinary returns keep their place. */
static void Northroad_NytheraSettleKeptPosition(void) {
    struct Actor *leader;
    s32 cx, cz;
    if (!GameFlag_Get(FLAG_KEEP_PARTY_POSITION))
        return;
    leader = Actor_Get(ACTOR_PARTY_LEADER);
    if (leader == NULL)
        return;
    cx = leader->x.part.pixel >> 4;
    cz = leader->z.part.pixel >> 4;
    if (cx >= 0 && cx < NYTHERA_EXTERIOR_W && cz >= 0 && cz < NYTHERA_EXTERIOR_H &&
        (sNytheraExteriorWalkable[cz][cx >> 3] & (1 << (cx & 7))))
        return;
    Actor_SetPosition(ACTOR_PARTY_LEADER, PIXELS(176), PIXELS(840));
    Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTH, 0);
    MapGrid_CenterOnFollowedPoint();
}

#include "nythera_facility_walkable.inc"

/* A Continue made in the old facility may restore the leader inside a new
 * wall. Preserve valid coordinates; otherwise return to this floor's safe
 * south entrance without changing progress, inventory or battle flags. */
static void Northroad_NytheraSettleFacilityPosition(const u8 *walkable,
    s32 width, s32 height, s32 stride, s32 safeX, s32 safeZ) {
    struct Actor *leader;
    s32 cx, cz;
    if (!GameFlag_Get(FLAG_KEEP_PARTY_POSITION)) return;
    leader = Actor_Get(ACTOR_PARTY_LEADER);
    if (!leader) return;
    cx = leader->x.part.pixel >> 4;
    cz = leader->z.part.pixel >> 4;
    if (cx >= 0 && cx < width && cz >= 0 && cz < height) {
        if (walkable[cz * stride + (cx >> 3)] & (1 << (cx & 7))) return;
    }
    Actor_SetPosition(ACTOR_PARTY_LEADER, PIXELS(safeX), PIXELS(safeZ));
    Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTH, 0);
    MapGrid_CenterOnFollowedPoint();
}

#define ACTOR_MOONLIGHT_BURGUNDY (ACTOR_FIRST_PLACED + 8)
/* Her blow, all on one frame: the sound, a red flash (poison's own, in red), a jolt of the screen and real damage, a fifth of
 * Isaac's full HP, which always leaves him at least 1. He is thrown back a cell, still facing her,
 * lies where he lands, then pushes himself up. */
static void Northroad_MoonlightHitIsaac(void) {
    struct Unit *isaac = Unit_Get(ISAAC);
    struct Actor *leader = Actor_Get(ACTOR_PARTY_LEADER);
    s32 damage = isaac->hpMax / 5;
    if (damage > isaac->hp - 1)
        damage = isaac->hp - 1;
    Event_PlaySong(SE_IMPACT);
    PaletteFade_SetSource(RGB(31, 0, 0), PALETTES_ALL);
    PaletteFade_StartInterpolation(12);                              /* short, so the recoil shows through */
    MapGrid_SetShake(PIXELS(3), PIXELS(3), 17 * Q16_ONE / 20);      /* dies away in about a third of a second */
    if (damage > 0)
        Unit_AddHp(ISAAC, -damage);
    if (leader != NULL)
        leader->steeringFlags &= ~ACTOR_FACES_MOTION;
    Import_ActorSetAnimation(ACTOR_PARTY_LEADER, ANIM_LEADER_LEAN_BACK);
    Actor_SetSpeed(ACTOR_PARTY_LEADER, PIXELS(3), PIXELS(3));
    Actor_Jump(ACTOR_PARTY_LEADER, 4, 0);
    Actor_MoveToAndWait(ACTOR_PARTY_LEADER, 176, 800);
    MapGrid_SetShake(0, 0, 0);
    Import_ActorSetAnimation(ACTOR_PARTY_LEADER, ANIM_COLLAPSE);
    Event_WaitFrames(45);
    Import_ActorSetAnimation(ACTOR_PARTY_LEADER, ANIM_LEADER_CROUCH);
    Event_WaitFrames(18);
    if (leader != NULL)
        leader->steeringFlags |= ACTOR_FACES_MOTION;
    Actor_SetAnimationAndWait(ACTOR_PARTY_LEADER, ANIM_STAND);
    Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_MOONLIGHT_BURGUNDY, 0);
}

static void Northroad_MoonlightFirstArrival(void) {
    if (GameFlag_Get(FLAG_MOONLIGHT_ATTACK_SEEN) ||
        GameFlag_Get(FLAG_KEEP_PARTY_POSITION) || gSaveBlock.entrance != 1)
        return;
    Event_Start();
    Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_MOONLIGHT_BURGUNDY, 0);
    Event_StartScreenTransition();
    Event_WaitTransitionFrames();
    /* Staged on the forecourt, one clear screen under the only stair into the village (December 15 layout; the plan is
     * tools/ashfall_devkit/scene/plans/nythera-first-meeting.json). A staged attack: there is no battle. */
    Actor_WalkToAndWait(ACTOR_PARTY_LEADER, 176, 776);
    Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_MOONLIGHT_BURGUNDY, 0);
    Actor_WalkToAndWait(ACTOR_MOONLIGHT_BURGUNDY, 176, 744);
    Actor_FaceActor(ACTOR_MOONLIGHT_BURGUNDY, ACTOR_PARTY_LEADER, 0);
    Event_WaitFrames(12);
    Actor_SetSpeed(ACTOR_MOONLIGHT_BURGUNDY, PIXELS(3), PIXELS(1));
    Actor_WalkToAndWait(ACTOR_MOONLIGHT_BURGUNDY, 176, 766);
    Northroad_MoonlightHitIsaac();
    Actor_WalkToAndWait(ACTOR_MOONLIGHT_BURGUNDY, 176, 752);
    Actor_FaceActor(ACTOR_MOONLIGHT_BURGUNDY, ACTOR_PARTY_LEADER, 0);
    Actor_SetAnimationAndWait(ACTOR_MOONLIGHT_BURGUNDY, ANIM_STAND);
    Event_WaitFrames(10);
    /* Both stand in the upper half of the screen, where a window opens above its speaker and, three lines tall, would
     * be pushed down over her hood. Along the bottom edge it clears them both. */
    Event_SetMessageId(MsgMoonlightFirstAttackApology);
    Event_ShowMessageThenWait(ACTOR_MOONLIGHT_BURGUNDY, 0, 15);
    Event_SetMessageId(MsgMoonlightFirstAttackIsaac);
    Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 2);
    Event_SetMessageId(MsgMoonlightFirstAttackFascination);
    Event_ShowMessageThenWait(ACTOR_MOONLIGHT_BURGUNDY, 0, 15);
    Actor_SetSpeed(ACTOR_MOONLIGHT_BURGUNDY, PIXELS(3), PIXELS(1));
    /* She flees up the stair and across the square, round the well; the camera goes up with her, then comes back. */
    Actor_WalkToAndWait(ACTOR_MOONLIGHT_BURGUNDY, 176, 736);
    FieldCamera_MoveWithinMapBounds(PIXELS(176), -1, PIXELS(672), 1);
    Actor_WalkToAndWait(ACTOR_MOONLIGHT_BURGUNDY, 176, 648);
    FieldCamera_WaitForArrival();
    Actor_WalkToAndWait(ACTOR_MOONLIGHT_BURGUNDY, 264, 648);
    Actor_WalkToAndWait(ACTOR_MOONLIGHT_BURGUNDY, 264, 520);
    /* Release sprite, shadow and collision together after the visible retreat. */
    Actor_ReleaseById(ACTOR_MOONLIGHT_BURGUNDY);
    Event_WaitFrames(24);
    /* Glide back to Isaac; Event_End makes the camera follow him again. Waiting on a following camera could stall. */
    FieldCamera_MoveWithinMapBounds(PIXELS(176), -1, PIXELS(800), 1);
    FieldCamera_WaitForArrival();
    Event_SetMessageId(MsgMoonlightFirstAttackAftermath);
    Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 2);
    /* The completion flag suppresses her template on subsequent visits. */
    GameFlag_Set(FLAG_MOONLIGHT_ATTACK_SEEN);
    Event_End();
}


#include "nythera_story.inc"
#include "nythera_scene_tables.inc"
#include "nythera_dispatch.inc"

s32 Nythera_Initialize(void) {
    /* The village is quiet; its works are not. */
    if (Nythera_FindScene() && !NYTHERA_SCENE_IS(NorthroadNytheraAccess) && !NYTHERA_SCENE_IS(NorthroadNytheraReflection) &&
        !NYTHERA_SCENE_IS(NorthroadNytheraSpillway) && !NYTHERA_SCENE_IS(NorthroadNytheraReceiver))
        GameFlag_Set(FLAG_NO_ENCOUNTERS_IN_AREA);
    if (NYTHERA_SCENE_IS(NorthroadMoonlightVillage)) {
        /* a finished facility stays open to a save that never heard her */
        if (GameFlag_Get(FLAG_NYTHERA_CONTAINED)) GameFlag_Set(FLAG_NYTHERA_JEZERA_TALKED);
        Northroad_NytheraSettleKeptPosition();
        Nythera_StartFog();
        Northroad_MoonlightFirstArrival();
        Nythera_AfterJezeraDuel();
    }
    if (NYTHERA_SCENE_IS(NorthroadNytheraAccess)) {
        Northroad_NytheraSettleFacilityPosition(&sNytheraAccessWalkable[0][0], 29, 27, 4, 232, 376);
    }
    if (NYTHERA_SCENE_IS(NorthroadNytheraReflection)) {
        Northroad_InitializeLeaks();
        Task_AddFrame(Nythera_WatchStones, TASK_PASS_FRAME - 10);
        Northroad_NytheraSettleFacilityPosition(&sNytheraReflectionWalkable[0][0], 32, 27, 4, 152, 392);
    }
    if (NYTHERA_SCENE_IS(NorthroadNytheraSpillway)) {
        if (GameFlag_Get(FLAG_NYTHERA_COOLANT_FROZEN)) Northroad_OpenSpillwayGate();
        Northroad_NytheraSettleFacilityPosition(&sNytheraSpillwayWalkable[0][0], 29, 24, 4, 232, 312);
    }
    if (NYTHERA_SCENE_IS(NorthroadNytheraReceiver)) {
        Northroad_InitializeReceiver();
        Northroad_NytheraSettleFacilityPosition(&sNytheraReceiverWalkable[0][0], 33, 24, 5, 264, 344);
    }
    return 0;
}
