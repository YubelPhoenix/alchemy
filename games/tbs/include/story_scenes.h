#ifndef STORY_SCENES_H
#define STORY_SCENES_H
#include "scene_tables.h"

// Ashfall's longer story scenes live in the main ROM (src/field/story_scenes.c), not in a room's overlay: several rooms have no space left.
// A room places the actors and names these as its events; it calls the rest through STORY_CALL, since the main ROM is out of a plain call's reach.

#define STORY_CALL(fn, args) do { static void(*const call) args = fn; call
#define STORY_CALL_END ; } while (0)

/* Venus Lighthouse: ground floor Sarah, fourth floor Ash Jenna. */
void Tower_Arrange(struct ActorTemplate *sarah, struct ActorTemplate *ash);
void Tower_OnArrival(void);
void Tower_TalkToSarah(void);

/* Tunnel Ruins: the first room. The five rows are the crack, ???, Aldo, his lamp and Tobin, from ACTOR_NERETH_CRACK. */
enum { ACTOR_NERETH_CRACK = 23, ACTOR_NERETH_EMPYROR, ACTOR_NERETH_ALDO, ACTOR_NERETH_LAMP, ACTOR_NERETH_TOBIN,
       MB_NERETH_CRACK = 19, MB_NERETH_APPROACH = 20 };
void NerethDoor_Arrange(struct ActorTemplate *crack);
void NerethDoor_Enter(void);
void NerethDoor_OnArrival(void);
void NerethDoor_Approach(void);
void NerethDoor_Listen(void);
void NerethDoor_GoDown(void);
void NerethDoor_TalkAldo(void);
void NerethDoor_TalkTobin(void);
void NerethDoor_TalkTobinBelow(void);

/* The violet crystal in three graveyards. */
void Crystal_ListenImil(void);
void Crystal_ListenAltin(void);
void Crystal_ListenTolbi(void);

/* Garet's own story: the wooden knight from the chest he went back for. */
enum { ACTOR_VALE_GARETS_BROTHER = 19, ACTOR_LUNPA_BOY = 15, ACTOR_VEYLAN_WREN = 14 };
void Garet_TalkToAaron(void);
void Garet_TalkToLunpaBoy(void);
void Garet_TellOfTheStorm(void);
void Garet_TalkToWren(void);
void Garet_WriteToAaron(void);
#endif
