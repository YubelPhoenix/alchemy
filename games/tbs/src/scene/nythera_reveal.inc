/* The receiver's reveal. The channel shuts, the music stops, and the cloaked
 * woman who attacked Isaac walks in, throws the cloak off and gives her name.
 * Played once, between the containment and its reward (Northroad_ContainReceiver).
 * She leaves by the way she came; the village places her from then on.
 * Plan: tools/ashfall_devkit/scene/plans/nythera-jezera-reveal.json. */
#include "audio_engine_symbols.h"
#include "system/io_reg.h"
#include "eventforge_walk.h"

/* The two slots after the guardian (8) and the receiver (9). The cloak is the
 * cloaked actor itself, emptied: one shadow and one solid body at any time. */
enum { ACTOR_REVEAL_CLOAK = 10, ACTOR_REVEAL_JEZERA = 11, ACTOR_REVEAL_FLAME = 12 };
enum { REVEAL_DOOR_X = 296, REVEAL_X = 312, REVEAL_Z = 200, REVEAL_ISAAC_X = 264, REVEAL_DOOR_Z = 328,
       REVEAL_NEAR_SIDE = 160, REVEAL_CLOAK_X = 344, REVEAL_FLIGHT = 32,
       REVEAL_RECEIVER_X = 264, REVEAL_WEST_LANE = 248, REVEAL_EAST_LANE = 280 };

static struct ActorTemplate sRevealCloaked[] = {
    { SPRITE_MOONLIGHT_BURGUNDY, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
      PIXELS(REVEAL_DOOR_X), 0, PIXELS(REVEAL_DOOR_Z), FACING_NORTH, TALK_FACING_KEEP, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct ActorTemplate sRevealUnveiled[] = {
    { SPRITE_JEZERA_UNVEILED, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
      PIXELS(REVEAL_X), 0, PIXELS(REVEAL_Z), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};
static struct ActorTemplate sRevealFlame[] = {
    { SPRITE_FIRE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND,
      PIXELS(REVEAL_CLOAK_X), 0, PIXELS(REVEAL_Z + 1), FACING_SOUTH, TALK_FACING_KEEP, 0 },
    { SCENE_TABLE_END, 0, 0, 0, 0, 0, 0, 0, 0 },
};

static void Nythera_RevealSay(s32 actor, s32 message) {
    Event_SetMessageId(message);
    Event_ShowMessageThenWait(actor, 0, 8);   /* native placement: the bottom band made the box jump after typing */
}

/* From the receiver's near side he simply walks down, and turns to the way in
 * before anyone comes through it (the author). From its other sides he first
 * rounds it: a straight line would cross its raised masonry. */
static void Nythera_RevealSeatIsaac(void) {
    static s32 (*const walk)(const struct EventforgeWalk *, s32) = Eventforge_WalkRoutes;
    struct EventforgeWalk route[3];
    struct Actor *isaac = Actor_GetById(ACTOR_PARTY_LEADER);
    s32 x = isaac->x.part.pixel, z = isaac->z.part.pixel, count = 0, i;
    if (x < REVEAL_WEST_LANE || x > REVEAL_EAST_LANE || z < REVEAL_NEAR_SIDE) {
        x = x > REVEAL_RECEIVER_X ? REVEAL_EAST_LANE : REVEAL_WEST_LANE;
        route[count].x = x;
        route[count++].z = z;
    }
    route[count].x = x;
    route[count++].z = REVEAL_Z;
    if (x > REVEAL_ISAAC_X + 4) {
        route[count].x = REVEAL_ISAAC_X;
        route[count++].z = REVEAL_Z;
    }
    for (i = 0; i < count; i++) {
        route[i].actor = ACTOR_PARTY_LEADER;
        route[i].speed = 1;
        route[i].then = i < count - 1;
        route[i].unused = 0;
    }
    walk(route, count);
    Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_SOUTH, 30);
}

/* The cloak leaves her shoulders, turns over in the air and lands in a heap. */
static void Nythera_RevealThrowCloak(void) {
    struct Actor *cloak = Actor_GetById(ACTOR_REVEAL_CLOAK);
    s32 t;
    cloak->collisionFlags = 0;
    cloak->motionFlags = 0;
    Actor_SetSpriteFlags(cloak, 0);
    for (t = 1; t <= REVEAL_FLIGHT; t++) {
        cloak->x.fixed = PIXELS(REVEAL_X) + PIXELS(REVEAL_CLOAK_X - REVEAL_X) / REVEAL_FLIGHT * t;
        cloak->z.fixed = PIXELS(REVEAL_Z);
        cloak->y.fixed = cloak->groundHeight + PIXELS(t * (REVEAL_FLIGHT - t)) / 10;
        cloak->scaleX = Q16_ONE + (Q16_ONE / 4) / REVEAL_FLIGHT * t;
        cloak->scaleY = Q16_ONE - (Q16_ONE * 2 / 3) / REVEAL_FLIGHT * t;
        cloak->facing += FACING_STEP;
        Event_WaitFrames(1);
    }
}

/* One flare, and both are gone. A sprite scaled to nearly nothing is drawn as
 * a solid square, so each is hidden while it can still be seen. */
static void Nythera_RevealBurnCloak(void) {
    struct Actor *cloak = Actor_GetById(ACTOR_REVEAL_CLOAK);
    struct Actor *flame;
    s32 t;
    Event_PlaySong(SE_FLAME_FLARE);
    Event_CallWithLastActiveActorId(sRevealFlame);
    flame = Actor_GetById(ACTOR_REVEAL_FLAME);
    flame->collisionFlags = 0;
    Actor_SetSpriteFlags(flame, 0);
    for (t = 1; t <= 48; t++) {
        s32 size = t < 12 ? (t + 3) * (Q16_ONE / 15) : t < 28 ? Q16_ONE : (54 - t) * (Q16_ONE / 26);
        flame->scaleX = size;
        flame->scaleY = size;
        if (t > 12 && t < 28)
            cloak->scaleX = (36 - t) * (Q16_ONE * 5 / 4 / 24);
        if (t == 28)
            cloak->spriteStorageKind = ACTOR_SPRITE_NONE;    /* under the full flame */
        Event_WaitFrames(1);
    }
    Actor_ReleaseById(ACTOR_REVEAL_FLAME);
    Actor_ReleaseById(ACTOR_REVEAL_CLOAK);
}

static void Nythera_RevealJezera(void) {
    static const struct EventforgeWalk enter[] = {{ ACTOR_REVEAL_CLOAK, 1, 0, 0, REVEAL_DOOR_X, 232 }};
    static const struct EventforgeWalk approach[] = {{ ACTOR_REVEAL_CLOAK, 1, 0, 0, REVEAL_X, REVEAL_Z }};
    static const struct EventforgeWalk leave[] = {{ ACTOR_REVEAL_JEZERA, 1, 1, 0, REVEAL_DOOR_X, 232 }, { ACTOR_REVEAL_JEZERA, 1, 0, 0, REVEAL_DOOR_X, REVEAL_DOOR_Z }};
    /* This room may only keep the music it is entered with, so the song itself
     * is remembered: Scene_PlayMusic would leave it silent. */
    s32 music = gCurrentBgm;

    Event_PlaySong(SONG_FADE_OUT_BGM);
    FieldCamera_MoveWithinMapBounds(PIXELS(264), -1, PIXELS(216), 1);
    FieldCamera_WaitForArrival();
    Nythera_RevealSeatIsaac();
    EVENTFORGE_WALK(enter);
    /* He watches her come in and turns to where she stops. */
    Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_REVEAL_CLOAK, 8);
    Nythera_RevealSay(ACTOR_REVEAL_CLOAK, MsgNytheraRevealEnjoying);
    Actor_ShowEmote(ACTOR_PARTY_LEADER, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 24);
    Nythera_RevealSay(ACTOR_PARTY_LEADER, MsgNytheraRevealFollowed);
    EVENTFORGE_WALK(approach);
    Actor_FaceActor(ACTOR_PARTY_LEADER, ACTOR_REVEAL_CLOAK, 0);
    Actor_FaceActor(ACTOR_REVEAL_CLOAK, ACTOR_PARTY_LEADER, 16);
    Nythera_RevealSay(ACTOR_REVEAL_CLOAK, MsgNytheraRevealFail);
    Nythera_RevealSay(ACTOR_REVEAL_CLOAK, MsgNytheraRevealPatience);

    Actor_FaceDirection(ACTOR_REVEAL_CLOAK, FACING_SOUTH, 40);
    Event_PlaySong(SE_LIGHT_APPEAR);
    PaletteFade_SetSource(RGB(31, 31, 31), PALETTES_ALL);
    PaletteFade_StartInterpolation(14);
    Event_CallWithLastActiveActorId(sRevealUnveiled);
    Nythera_RevealThrowCloak();
    Event_WaitFrames(60);
    Actor_ShowEmote(ACTOR_PARTY_LEADER, EMOTE_IN_FRONT | EMOTE_EXCLAMATION, 0);
    Actor_Jump(ACTOR_PARTY_LEADER, 3, 30);
    Nythera_RevealBurnCloak();
    Nythera_RevealSay(ACTOR_PARTY_LEADER, MsgNytheraRevealWings);
    Actor_FaceActor(ACTOR_REVEAL_JEZERA, ACTOR_PARTY_LEADER, 12);
    Nythera_RevealSay(ACTOR_REVEAL_JEZERA, MsgNytheraRevealHorns);
    Nythera_RevealSay(ACTOR_PARTY_LEADER, MsgNytheraRevealWho);
    Event_WaitFrames(20);
    Event_PlaySong(music);
    Nythera_RevealSay(ACTOR_REVEAL_JEZERA, MsgNytheraRevealName);
    Nythera_RevealSay(ACTOR_PARTY_LEADER, MsgNytheraRevealWhy);
    Nythera_RevealSay(ACTOR_REVEAL_JEZERA, MsgNytheraRevealDoors);
    Nythera_RevealSay(ACTOR_PARTY_LEADER, MsgNytheraRevealHelp);
    Nythera_RevealSay(ACTOR_REVEAL_JEZERA, MsgNytheraRevealNearby);
    EVENTFORGE_WALK(leave);
    Actor_ReleaseById(ACTOR_REVEAL_JEZERA);       /* south of the view */
    Actor_ShowEmote(ACTOR_PARTY_LEADER, EMOTE_IN_FRONT | EMOTE_ELLIPSIS, 40);
}
