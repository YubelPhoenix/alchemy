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

/* Tunnel Ruins: the first room. The rows are the crack, ???, three that stand empty and the old driver, then Garet, Ivan and Mia, from ACTOR_NERETH_CRACK. */
enum { ACTOR_NERETH_CRACK = 23, ACTOR_NERETH_EMPYROR, ACTOR_NERETH_EMPTY, ACTOR_SEAL_DRIVER = ACTOR_NERETH_EMPTY + 3,
       MB_NERETH_CRACK = 19, MB_NERETH_APPROACH = 20 };
void NerethDoor_Arrange(struct ActorTemplate *crack);
void NerethDoor_Enter(void);
void NerethDoor_OnArrival(void);
void NerethDoor_Approach(void);
void NerethDoor_Listen(void);
void NerethDoor_GoDown(void);
s32 RiftTower_Approach(void); /* 1: the black tower is open, go in */
void Seal_TalkToDriver(void);
void Seal_ReadDriver(void);

/* The Sepulcher of Kings, below: the threshold, and Orrin, who opened it. The room lends the companions. */
enum { ACTOR_ORRIN_CRACK = 13, ACTOR_ORRIN };
void Orrin_Enter(void);
void Orrin_Speaks(void);
void Orrin_Talk(void);
enum { ACTOR_CAER_SELLER = 19, ACTOR_CAER_NELL, ACTOR_CAER_VEYRA, ACTOR_CAER_GUARD, ACTOR_CAER_CART, CAER_FROM_VEYRA = 11, CAER_FROM_FORGE };
void Veyra_Enter(void);
/* The hunts: the notice, Odda and the carter in Caer Vareth, and the cart by the road at Eldermere (story_hunts.inc). */
enum { ACTOR_CAER_NOTICE = ACTOR_CAER_CART + 1, ACTOR_CAER_ODDA, ACTOR_CAER_CARTER, ACTOR_CAER_RUNA, ACTOR_ELDERMERE_CART = 14, ELDERMERE_FROM_HUNT = 8, HUNT_CART_X = 212, HUNT_CART_Z = 504 };
void Hunt_Notice(void);
void Hunt_Odda(void);
void Hunt_Carter(void);
void Hunt_CartOnTheRoad(void);
void Hunt_EnterEldermere(void);
/* The later four: what is said to whoever asks (1 when it was about the hunt), the creature that lies in its place, and the fight. */
enum { HUNT_SALTPAW, HUNT_FALSE_LAMP, HUNT_OLD_THATCH, HUNT_BAKER };
s32 Hunt_Talk(s32 hunt, s32 who);
void Hunt_Arrive(s32 hunt, s32 creature);
void Hunt_Find(s32 hunt, s32 creature);
#define HUNT_CREATURE(sprite) {sprite, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(-64), 0, PIXELS(-64), FACING_SOUTH, TALK_FACING_KEEP, 0}
#define HUNT_SCENE(name, hunt, creature) \
  static void name##Find(void) { STORY_CALL(Hunt_Find, (s32, s32))(hunt, creature) STORY_CALL_END; } \
  static void name##Arrive(void) { STORY_CALL(Hunt_Arrive, (s32, s32))(hunt, creature) STORY_CALL_END; } \
  static s32 name##Talk(s32 who) { static s32 (*const talk)(s32, s32) = Hunt_Talk; return talk(hunt, who); }
/* Leaves FLAG_VEYRA_PENDING set when her fight comes next; the room asks for it. */
void Veyra_Talk(void);
void Brenna_Talk(void);
void Runa_Talk(void);
/* The steward's office behind the hearing house. */
void Office_Registrar(void);
void Office_Hook(void);
void Office_Cup(void);
void Office_Ledger(void);
void Office_Letter(void);
void Nell_Talk(void);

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

/* Goma Cave: the three drivers of Bilibin's cart, and the loaf Isaac's mother set on the step. */
enum { ACTOR_GOMA_OLD_DRIVER = 9, ACTOR_GOMA_DRIVER, ACTOR_GOMA_YOUNG_DRIVER, ACTOR_BILIBIN_WELCOME = 10 };
void Goma_BreadOnTheStep(void);
s32 Goma_MeetDrivers(void);     /* whether it comes to blows */
void Goma_AfterTheFight(void);
void Goma_TalkInBilibin(void);

/* Sarah: the man in Vault who saw a girl led by at night, and what she makes of it in Kalay. */
enum { ACTOR_VAULT_WITNESS = 8, ACTOR_SARAH_IN_VAULT = 25, ACTOR_SARAH_IN_KALAY = 27 };
void Sarah_WitnessRead(void);
void Sarah_AskInVault(void);
void Sarah_ReportsInKalay(void);

/* Lama Temple, Hama's room, once Hsu is safe. */
void Ivan_TellHama(void);

/* The lost boat: the nameless man at Harbour Mercy, and the woman with the lamp in Port Veylan. */
enum { ACTOR_MERCY_WIL = 12, ACTOR_MERCY_MOTHER, ACTOR_QUAY_MOTHER = 8, ACTOR_QUAY_WIL };
void Lamp_TalkToWil(void);
void Lamp_WilRead(void);
s32 Lamp_AtTheQuay(void); /* whether she had something to say of him */

/* Jenna's stones: Mogall Forest's way out (four), Alpine Crossing (two, and false), past Suhalla Gate (five). The rooms lend the companions. */
enum { ACTOR_MOGALL_STONES = 26, ACTOR_ALPINE_STONES = 16, ACTOR_ALPINE_CRACK = 18, ACTOR_ALPINE_ASH, ACTOR_ALPINE_MAN, ACTOR_GATE_STONES = 14,
       MB_STONES_MAN = 41, ALPINE_AFTER_WOLVES = 96 };
void Stones_Enter(void);
void Stones_ManTells(void);
void Stones_ArrangeFalse(struct ActorTemplate *stones);
void Stones_ArrangeFive(struct ActorTemplate *stones);
void Stones_Settle(s32 first, s32 count, s32 x, s32 z);
void Stones_First(void);
void Stones_Examine(void);
void Stones_Five(void);

/* Kalay: Petra, from Altin's mine. The man whose medicine Kegare took lives if they brought him a Vial. */
enum { ACTOR_KALAY_PETRA = 28 };
void Petra_Talk(void);

/* Lamakan Desert: the night at its edge, the first oasis, then two Mias come out of the haze. */
enum { ACTOR_CAMP_FIRE = 10 };
void Camp_OnArrival(void);
void Camp_AtOasis(void);
enum { ACTOR_TWIN_KEGARE = 14 };
void Twin_Arrange(void); /* before the room's actors are made */
void Twin_OnArrival(void);
void Twin_Recall(s32 kegare, s32 mia); /* what is thrown up between them at Lalivero */

/* Forsaken Parish: the officers come once, when the hall has opened. And two sisters, one of them in Veilrest. */
enum { ACTOR_PARISH_WITNESS = 8, ACTOR_PARISH_ORCHARD, ACTOR_PARISH_COURT, ACTOR_PARISH_PORTER,
       ACTOR_PARISH_OFFICER, ACTOR_PARISH_OFFICER2, ACTOR_PARISH_OFFICER3, ACTOR_PARISH_KEEPER, ACTOR_PARISH_WIDOW,
       ACTOR_SHELTER_SISTER = 8, ACTOR_SHELTER_DARA, ACTOR_LODGING_DARA = 9 };
void Parish_OnArrival(void);
void Parish_Witness(void);
void Parish_Orchard(void);
void Parish_Court(void);
void Parish_Porter(void);
void Parish_Widow(void);
void Parish_Keeper(void);
void Parish_KeeperMind(void);
void Parish_Reader(void);
void Parish_ReaderMind(void);
void Parish_Mender(void);
void Parish_Pantry(void);
void Parish_SisterMind(void);
void Parish_Cellar(void);
void Parish_TalkToDara(void);
void Parish_TalkToSister(void);

/* Xian: Tomas, who left the Northern Waystation with a pack or without. Lalivero: the letters. The room lends the companions. */
enum { ACTOR_XIAN_TOMAS = 36, ACTOR_LALIVERO_RUNNER = 29 };
s32 Way_TomasIsHere(void);
void Way_TalkToTomas(void);
void Way_ReadTomas(void);
s32 Letters_Waiting(void);
void Letters_Arrive(void);

/* Mournhollow, after the Rift: the Wraith at the stone. The room lends the companions. */
#define ACTOR_MOURN_WRAITH ACTOR_FIRST_PLACED
void Mourn_Enter(void);
void Mourn_TalkToWraith(void);

/* The Last Quays, Cassian's house. The room lends the companions. */
#define ACTOR_QUAY_CASSIAN ACTOR_FIRST_PLACED
void Reach_TalkToCassian(void);
#define ACTOR_LOWER_TAMSIN ACTOR_FIRST_PLACED /* on the boardwalk */
#define ACTOR_LOWER_BOY ACTOR_FIRST_PLACED /* in the houses */
void Reach_TalkToTamsin(void);
void Reach_TalkToBoy(void);
/* The Undertow Cisterns, at the great wheel: the room draws the water between the parts. */
#define ACTOR_UNDER_HEART (ACTOR_FIRST_PLACED + 18) /* after the still spots */
#define ACTOR_UNDER_LINNA (ACTOR_UNDER_HEART + 2) /* after the creature */
#define ACTOR_UNDER_ACHLYS (ACTOR_UNDER_HEART + 3)
#define ACTOR_UNDER_FALLEN (ACTOR_UNDER_HEART + 4)
/* High-Roost: Aja and the man who sold his hut; he has a second row in it, with his daughter. The place lends the companions. */
enum { ACTOR_ROOST_AJA = ACTOR_FIRST_PLACED, ACTOR_ROOST_MAN };
void Roost_AjaAndTheMan(void);
void Roost_TalkToAja(void);
/* Reedhaven; the companions come after the five of the camp. */
enum { ACTOR_HAVEN_BRAM = ACTOR_FIRST_PLACED, ACTOR_HAVEN_CHILD, ACTOR_HAVEN_STEWARD = ACTOR_FIRST_PLACED + 5, ACTOR_HAVEN_SOLDIER };
void Haven_TalkToBram(void);
void Haven_StewardAtTheBoat(void);
void Haven_StewardGoes(void);
void Haven_TalkToChild(void);
void Haven_ReadLetter(void);
void Reach_LinnaAtTheDoor(void);
/* The Cascade Grotto: a Djinni stands before the two across the water. At the bridge, Keres and the family. */
enum { ACTOR_GROTTO_EMPYROR = ACTOR_FIRST_PLACED + 1, ACTOR_GROTTO_HEART };
enum { ACTOR_BRIDGE_KERES = ACTOR_FIRST_PLACED, ACTOR_BRIDGE_MOTHER, ACTOR_BRIDGE_GIRL, ACTOR_BRIDGE_MAN };
void Grotto_AcrossTheWater(void);
void Grotto_IvanTooHeavy(void);
void Grotto_AtTheBridge(void);
void Grotto_LeaveItUp(void);
#define ACTOR_QUAY_MELINOE (ACTOR_FIRST_PLACED + 3) /* after the three of the town */
void Reach_Melinoe(void);
void Reach_LinnaDies(void);
void Reach_DrainFound(void);
void Reach_DrainShuts(void);
void Reach_DrainChoice(void);
void Reach_DrainAgain(void);
#define ACTOR_DRY_CASSIAN (ACTOR_FIRST_PLACED + 1) /* on the dry street, beside Tamsin */
void Reach_TownDries(void);
void Reach_TalkToDryBoy(void);
/* The Sealed Infirmary. The room lends the companions; the Wraith has two rows, hooded for those who never beat her in the Rift. */
enum { ACTOR_INFIRM_KEGARE = ACTOR_FIRST_PLACED, ACTOR_INFIRM_OLD_WOMAN, ACTOR_INFIRM_OLD_MAN, ACTOR_INFIRM_WOMAN, ACTOR_INFIRM_MAN, ACTOR_INFIRM_CHILD, ACTOR_INFIRM_WRAITH, ACTOR_INFIRM_HOODED };
void Infirm_Enter(void);
void Infirm_DoorOpened(void);
void Infirm_TalkToKegare(void);
void Infirm_TalkToWraith(void);
/* Duskwatch, in Namaris: the city, and its two houses in one room. */
enum { ACTOR_DUSK_GUARD = ACTOR_FIRST_PLACED, ACTOR_DUSK_MAN, ACTOR_DUSK_PIM, ACTOR_DUSK_MELINOE, ACTOR_DUSK_WOMAN, ACTOR_DUSK_MAKARIA, ACTOR_DUSK_ALECTO, ACTOR_DUSK_HEART, ACTOR_DUSK_VAELEN, ACTOR_DUSK_KAELEN, ACTOR_DUSK_MAELIS, ACTOR_DUSK_VEYRA };
enum { ACTOR_WARM_WOMAN = ACTOR_FIRST_PLACED, ACTOR_WARM_COATS, ACTOR_WARM_PIM, ACTOR_DUSK_INNKEEPER };
void Dusk_TheGate(void);
void Dusk_NotTonight(void);
void Dusk_TheCoat(void);
void Dusk_TalkToMan(void);
void Dusk_AtTheGauge(void);
void Dusk_FourDays(void);
void Dusk_TalkToPim(void);
/* The violet forest. */
enum { ACTOR_VIOLET_LETHE = ACTOR_FIRST_PLACED };
void Violet_ItsMe(void);
void Violet_Found(void);
void Violet_NotRunning(void);
void Violet_Won(void);
/* Solace-Terrace. */
enum { ACTOR_SOLACE_NEMESIS = ACTOR_FIRST_PLACED, ACTOR_SOLACE_PERSEPHONE };
void Solace_NobodyHere(void);
void Solace_Blankets(void);
void Solace_HerQuestion(void);
void Solace_Won(void);
void Solace_TheRoof(void);
/* Ropewalk Canyon. */
enum { ACTOR_CANYON_KERES = ACTOR_FIRST_PLACED, ACTOR_CANYON_MELINOE, ACTOR_CANYON_WICK };
void Canyon_BridgeClosed(void);
void Canyon_Counted(void);
void Dusk_TalkToWoman(void);
/* The Cathedral of the Unsetting Flame, under the false sun. */
enum { ACTOR_SUN_ASH = ACTOR_FIRST_PLACED, ACTOR_SUN_LETHE, ACTOR_SUN_NEMESIS, ACTOR_SUN_SITTING, ACTOR_SUN_JEZERA };
void Sun_OnceMore(void);
void Sun_HisName(void);
/* The Mirror-Foundry, by the works. */
enum { ACTOR_FOUNDRY_MAKARIA = ACTOR_FIRST_PLACED, ACTOR_FOUNDRY_ALECTO, ACTOR_FOUNDRY_HEART };
void Foundry_NotEnough(void);
void Foundry_TheBeds(void);
/* The fire comes back. */
void Sun_StandBack(void);
void Sun_GoodFire(void);
void Dusk_TalkToGuard(void);
void Dusk_TheNames(void);
void Dusk_TalkToAlecto(void);
void Dusk_VaelenComes(void);
void Dusk_TheyGoHome(void);
void Dusk_TalkToPimInside(void);
/* The Obsidian Expanse: Cinderpost. */
enum { ACTOR_CINDER_COOK = ACTOR_FIRST_PLACED, ACTOR_CINDER_FIRE, ACTOR_CINDER_KAELEN, ACTOR_CINDER_EBBA, ACTOR_CINDER_MINER, ACTOR_CINDER_WOMAN_MINER, ACTOR_CINDER_LAD, ACTOR_CINDER_OLD_MINER };
void Cinder_EatFirst(void);
void Cinder_TalkToCook(void);
void Cinder_GetOut(void);
/* The Broken Pillar. */
enum { ACTOR_PILLAR_KAELEN = ACTOR_FIRST_PLACED, ACTOR_PILLAR_EBBA, ACTOR_PILLAR_MINER, ACTOR_PILLAR_MINER_TWO, ACTOR_PILLAR_MINER_THREE, ACTOR_PILLAR_VAELEN, ACTOR_PILLAR_PERSEPHONE, ACTOR_PILLAR_BEAST };
/* Where the gate is, and the gate as it hangs open and shut, in squares of the map (map_factory/broken_pillar.py). */
enum { PILLAR_GATE_LEFT = 9, PILLAR_GATE_TOP = 6, PILLAR_GATE_KEPT_X = 0, PILLAR_GATE_KEPT_Z = 59, PILLAR_WIDE = 40 };
void Pillar_CrustTold(void);
void Pillar_LastWarning(void);
void Pillar_GateFalls(void);
s32 Pillar_LiftIt(void);     /* 1: it is up */
s32 Pillar_LeaveThem(void);  /* 1: they go after Vaelen */
void Pillar_BeastComes(void);
void Pillar_AfterBeast(void);
/* The Lava Altar. */
enum { ACTOR_ALTAR_KAELEN = ACTOR_FIRST_PLACED, ACTOR_ALTAR_EBBA, ACTOR_ALTAR_MINER, ACTOR_ALTAR_MINER_TWO, ACTOR_ALTAR_MINER_THREE, ACTOR_ALTAR_PERSEPHONE, ACTOR_ALTAR_BEAST, ACTOR_ALTAR_ATROPOS };
void Altar_BeastComes(void);
void Altar_InAMinute(void);
void Altar_TalkToEbba(void);
void Altar_SheCounts(void);
void Altar_AFireToKeep(void);
/* The Warning Galleries. */
enum { ACTOR_GALLERY_WRAITH = ACTOR_FIRST_PLACED, ACTOR_GALLERY_ACHLYS, ACTOR_GALLERY_NEMESIS };
void Gallery_Picture(s32 picture);
void Gallery_AWorldEnd(void);
void Gallery_TheTwo(void);
void Gallery_GetUp(void);
/* The seal. */
enum { ACTOR_SEAL_VAELEN = ACTOR_FIRST_PLACED, ACTOR_SEAL_ACHLYS, ACTOR_SEAL_KAELEN, ACTOR_SEAL_VEYRA, ACTOR_SEAL_WRAITH, ACTOR_SEAL_MYSTERY, ACTOR_SEAL_HEART };
void Seal_SixPlaces(void);
void Seal_TheSunIsThere(void);
void Seal_Through(void);
enum { SEAL_DOOR_KEPT_X = 32, SEAL_DOOR_KEPT_Z = 35, SEAL_DOOR_LEFT = 13, SEAL_DOOR_TOP = 4, SEAL_DOOR_WIDE = 9 }; /* map_factory/the_seal.py */
/* The side with the sun. */
enum { ACTOR_SUN_SIDE_WREN = ACTOR_FIRST_PLACED, ACTOR_SUN_SIDE_CALE, ACTOR_SUN_SIDE_TILLY, ACTOR_SUN_SIDE_BERIT, ACTOR_SUN_SIDE_ELIN, ACTOR_SUN_SIDE_CASSIAN, ACTOR_SUN_SIDE_BRAM, ACTOR_SUN_SIDE_PIM, ACTOR_SUN_SIDE_COOK, ACTOR_SUN_SIDE_KAELEN, ACTOR_SUN_SIDE_EBBA };
void SunSide_Stand(void);
void SunSide_WrenFirst(void);
/* The court, that same day; the party is not there. */
enum { ACTOR_COURT_REGISTRAR = ACTOR_FIRST_PLACED, ACTOR_COURT_MAELIS, ACTOR_COURT_VEYRA };
void Court_SheStays(void);
/* Before they sail (approved, 25 December 2026): the gate, Sarah, Kalay. */
enum { ACTOR_SHORE_SARAH = ACTOR_FIRST_PLACED };
enum { ACTOR_KALAY_WRAITH = ACTOR_FIRST_PLACED };
void After_OneMoreLook(void);
void After_TheGateIsShut(void);
void After_SarahGoesToLook(void);
void After_ItLooksTheSame(void);
/* The last of all, after Jenna's island (the author's yes, 31 December 2026). */
enum { ACTOR_CLIFF_VAELEN = ACTOR_FIRST_PLACED, ACTOR_CLIFF_ACHLYS, ACTOR_CLIFF_LETHE, ACTOR_CLIFF_NEMESIS };
void Cliff_WhoLitIt(void);
/* What a townsperson says by now, for the line he always had (field/story_later.inc). */
s32 Story_WhatTheySay(s32 message);
enum { COATS_BOTH_WET = 0, COATS_DRY = 3, COATS_ONE = 4 };
#endif
