/* The hunts (docs/battle-rules.md; the author's yes, 29 December 2026). Odda pays for them. Her husband used to do the work, and did not come back from the last.
 * Wheelback: a crab that took a grain cart off the Eldermere road and wears it. The notice and the carter are in Caer Vareth; it lies by the road at Eldermere. */
#define O ACTOR_CAER_ODDA
#define C ACTOR_CAER_CARTER
void Hunt_Notice(void) {
  Event_StartFar();
  if (GameFlag_GetFar(FLAG_HUNT_WHEELBACK_WON)) FieldMessage_ShowFar(MsgHuntNoticeDone, 1);
  else {
    FieldMessage_ShowFar(MsgHuntNotice, 1);
    GameFlag_SetFar(FLAG_HUNT_WHEELBACK_TAKEN);
  }
  Event_EndFar();
}
void Hunt_Odda(void) {
  Event_StartFar();
  Story_Turn(I, O);
  if (!GameFlag_GetFar(FLAG_HUNT_ODDA_MET)) {
    Story_Speak(O, MsgHuntOddaFight, 0);
    Story_Speak(I, MsgHuntIsaacYes, 0);
    Story_Speak(O, MsgHuntOddaPay, 0);
    Story_Speak(G, MsgHuntGaretWhy, 0);
    Event_WaitFramesFar(30);
    Story_Speak(O, MsgHuntOddaHusband, 0);
    Event_WaitFramesFar(30);
    Story_Speak(G, MsgHuntGaretSorry, 0);
    GameFlag_SetFar(FLAG_HUNT_ODDA_MET);
  }
  if (!GameFlag_GetFar(FLAG_HUNT_WHEELBACK_WON))
    Story_Speak(O, GameFlag_GetFar(FLAG_HUNT_WHEELBACK_TAKEN) ? MsgHuntOddaCarter : MsgHuntOddaBoard, 0);
  else if (!GameFlag_GetFar(FLAG_HUNT_WHEELBACK_PAID)) {
    Story_Speak(O, MsgHuntOddaDead, 0);
    Story_Speak(G, MsgHuntGaretDead, 0);
    Story_Speak(O, MsgHuntOddaAll, 0);
    Story_Speak(M, MsgHuntMiaAll, 0);
    Event_WaitFramesFar(30);
    Story_Speak(O, MsgHuntOddaGood, 0);
    if (PartyInventory_GiveItemFar(ITEM_CRABSHELL_SHIELD, 0) == -1) Story_Speak(O, MsgVeyraFull, 0);
    else {
      Party_AdjustCoinsFar(3000);
      Story_Speak(O, MsgHuntOddaShield, 0);
      GameFlag_SetFar(FLAG_HUNT_WHEELBACK_PAID);
    }
  } else Story_Speak(O, MsgHuntOddaAfter, 0);
  Event_EndFar();
}
void Hunt_Carter(void) {
  Event_StartFar();
  Story_Turn(I, C);
  if (GameFlag_GetFar(FLAG_HUNT_WHEELBACK_WON)) Story_Speak(C, MsgHuntCarterAfter, 0);
  else {
    if (!GameFlag_GetFar(FLAG_HUNT_WHEELBACK_CARTER)) {
      Story_Speak(C, MsgHuntCarterCart, 0);
      Story_Speak(G, MsgHuntGaretWearing, 0);
      Event_WaitFramesFar(40);
      Story_Speak(C, MsgHuntCarterBack, 0);
      GameFlag_SetFar(FLAG_HUNT_WHEELBACK_CARTER);
      GameFlag_SetFar(FLAG_HUNT_WHEELBACK_TAKEN);
    }
    Story_Speak(C, MsgHuntCarterWhere, 0);
  }
  Event_EndFar();
}
#undef C
#undef O
/* The room begins and ends the event, and asks for the fight. */
void Hunt_CartOnTheRoad(void) {
  s32 i;
  Actor_SetAngleTowardFar(I, ACTOR_ELDERMERE_CART, 0);
  Story_Speak(V, MsgHuntIvanCart, 0);
  Event_WaitFramesFar(30);
  for (i = 0; i < 3; i++) { /* it is not empty */
    Sound_PlaySongFar(SE_IMPACT);
    Story_Place(ACTOR_ELDERMERE_CART, HUNT_CART_X + 2, HUNT_CART_Z);
    Event_WaitFramesFar(4);
    Story_Place(ACTOR_ELDERMERE_CART, HUNT_CART_X - 2, HUNT_CART_Z);
    Event_WaitFramesFar(4);
    Story_Place(ACTOR_ELDERMERE_CART, HUNT_CART_X, HUNT_CART_Z);
    Event_WaitFramesFar(24);
  }
  Story_Speak(G, MsgHuntGaretMoved, 0);
}
/* On arrival: whether it still lies there, and what is said once it is dead. */
void Hunt_EnterEldermere(void) {
  s32 back = GameFlag_GetFar(FLAG_HUNT_WHEELBACK_PENDING) && !GameFlag_GetFar(FLAG_KEEP_PARTY_POSITION) &&
             gSaveBlock.entrance == ELDERMERE_FROM_HUNT && gSaveBlock.sequenceResult == 1;
  GameFlag_ClearFar(FLAG_HUNT_WHEELBACK_PENDING);
  if (back) {
    GameFlag_SetFar(FLAG_HUNT_WHEELBACK_WON);
    Event_StartFar();
    Event_StartScreenTransitionFar();
    Event_WaitTransitionFramesFar();
    Event_WaitFramesFar(20);
    Story_Speak(G, MsgHuntGaretCart, 0);
    Story_Speak(M, MsgHuntMiaWheel, 0);
    Event_EndFar();
  } else if (GameFlag_GetFar(FLAG_HUNT_WHEELBACK_TAKEN) && !GameFlag_GetFar(FLAG_HUNT_WHEELBACK_WON))
    Story_Place(ACTOR_ELDERMERE_CART, HUNT_CART_X, HUNT_CART_Z);
}

/* The later four (lines approved 30 December 2026). Each belongs to a town and to the person there who asks; the notice board has nothing to do with them. */
#define ASKS (-2)
struct HuntLine { s16 who, message; };
struct HuntPlace { s32 backdrop, scene; s16 formation, entrance, x, z, coins, item, item2; const struct HuntLine *asks, *found, *thanks; };
static const struct HuntLine sHuntMaud[] = {{ASKS, (s16)(s32)MSGNO(MsgHuntMaudWall)}, {I, (s16)(s32)MSGNO(MsgHuntMaudIsaac)}, {ASKS, (s16)(s32)MSGNO(MsgHuntMaudUnder)}, {0, 0}};
static const struct HuntLine sHuntMaudFound[] = {{V, (s16)(s32)MSGNO(MsgHuntMoleIvan)}, {I, (s16)(s32)MSGNO(MsgHuntMoleIsaac)}, {0, 0}};
static const struct HuntLine sHuntMaudThanks[] = {{ASKS, (s16)(s32)MSGNO(MsgHuntMaudSlept)}, {G, (s16)(s32)MSGNO(MsgHuntMaudGood)}, {ASKS, (s16)(s32)MSGNO(MsgHuntMaudTake)}, {0, 0}};
static const struct HuntLine sHuntBerit[] = {{ASKS, (s16)(s32)MSGNO(MsgHuntBeritLamps)}, {M, (s16)(s32)MSGNO(MsgHuntBeritMia)}, {ASKS, (s16)(s32)MSGNO(MsgHuntBeritThree)}, {0, 0}};
static const struct HuntLine sHuntBeritFound[] = {{M, (s16)(s32)MSGNO(MsgHuntLampMia)}, {G, (s16)(s32)MSGNO(MsgHuntLampGaret)}, {0, 0}};
static const struct HuntLine sHuntBeritThanks[] = {{ASKS, (s16)(s32)MSGNO(MsgHuntBeritBoats)}, {I, (s16)(s32)MSGNO(MsgHuntBeritNames)}, {ASKS, (s16)(s32)MSGNO(MsgHuntBeritThank)}, {0, 0}};
static const struct HuntLine sHuntAja[] = {{ASKS, (s16)(s32)MSGNO(MsgHuntAjaRoof)}, {G, (s16)(s32)MSGNO(MsgHuntAjaSword)}, {ASKS, (s16)(s32)MSGNO(MsgHuntAjaFour)}, {0, 0}};
static const struct HuntLine sHuntAjaFound[] = {{V, (s16)(s32)MSGNO(MsgHuntNestIvan)}, {0, 0}};
static const struct HuntLine sHuntAjaThanks[] = {{ASKS, (s16)(s32)MSGNO(MsgHuntAjaHave)}, {G, (s16)(s32)MSGNO(MsgHuntAjaSome)}, {0, 0}};
static const struct HuntLine sHuntShop[] = {{ASKS, (s16)(s32)MSGNO(MsgHuntShopWater)}, {V, (s16)(s32)MSGNO(MsgHuntShopIvan)}, {I, (s16)(s32)MSGNO(MsgHuntShopIsaac)}, {0, 0}};
static const struct HuntLine sHuntShopFound[] = {{G, (s16)(s32)MSGNO(MsgHuntBakerGaret)}, {M, (s16)(s32)MSGNO(MsgHuntBakerMia)}, {0, 0}};
static const struct HuntLine sHuntShopThanks[] = {{ASKS, (s16)(s32)MSGNO(MsgHuntShopWhere)}, {I, (s16)(s32)MSGNO(MsgHuntShopSea)}, {ASKS, (s16)(s32)MSGNO(MsgHuntShopFree)}, {0, 0}};
static const struct HuntPlace sHuntPlaces[] = {
    {(s32)&ResourceId_NerethSaltBackdrop, (s32)&SceneId_Bleakwatch, FORMATION_SALTPAW, 8, 352, 124, 1500, ITEM_UNICORN_RING, 0, sHuntMaud, sHuntMaudFound, sHuntMaudThanks},
    {(s32)&ResourceId_NerethShoreBackdrop, (s32)&SceneId_ShoalMarket, FORMATION_FALSE_LAMP, 6, 200, 588, 1500, ITEM_PSY_CRYSTAL, 0, sHuntBerit, sHuntBeritFound, sHuntBeritThanks},
    {(s32)&ResourceId_NerethGroundBackdrop, (s32)&SceneId_HighRoost, FORMATION_OLD_THATCH, 9, 368, 84, 4000, 0, 0, sHuntAja, sHuntAjaFound, sHuntAjaThanks},
    {(s32)&ResourceId_NerethHouseBackdrop, (s32)&SceneId_LowerRooms, FORMATION_BAKER, 7, 816, 132, 1500, ITEM_POWER_BREAD, ITEM_COOKIE, sHuntShop, sHuntShopFound, sHuntShopThanks},
};
static void Hunt_Lines(const struct HuntLine *line, s32 who) {
  for (; line->message; line++) Story_Speak(line->who == ASKS ? who : line->who, line->message, 0);
}
static s32 Hunt_Open(s32 hunt) {
  switch (hunt) {
  case HUNT_SALTPAW: return GameFlag_GetFar(FLAG_BLEAK_TOLD);
  case HUNT_FALSE_LAMP: return GameFlag_GetFar(FLAG_LOCK_DROWNED);
  case HUNT_OLD_THATCH: return GameFlag_GetFar(FLAG_ROOST_PAID) || GameFlag_GetFar(FLAG_REACH_DRAINED);
  }
  return 1;
}
/* Within the event of whoever was spoken to. */
s32 Hunt_Talk(s32 hunt, s32 who) {
  const struct HuntPlace *place = &sHuntPlaces[hunt];
  if (GameFlag_GetFar(FLAG_HUNT_WON(hunt)) && !GameFlag_GetFar(FLAG_HUNT_PAID(hunt))) {
    Hunt_Lines(place->thanks, who);
    if (place->item && PartyInventory_GiveItemFar(place->item, 0) == -1) {
      Story_Speak(who, MsgVeyraFull, 0);
      return 1;
    }
    if (place->item2) PartyInventory_GiveItemFar(place->item2, 0);
    Party_AdjustCoinsFar(place->coins);
    GameFlag_SetFar(FLAG_HUNT_PAID(hunt));
    return 1;
  }
  if (GameFlag_GetFar(FLAG_HUNT_ASKED(hunt)) || !Hunt_Open(hunt)) return 0;
  Hunt_Lines(place->asks, who);
  GameFlag_SetFar(FLAG_HUNT_ASKED(hunt));
  return 1;
}
void Hunt_Arrive(s32 hunt, s32 creature) {
  const struct HuntPlace *place = &sHuntPlaces[hunt];
  if (GameFlag_GetFar(FLAG_HUNT_ON(hunt)) && !GameFlag_GetFar(FLAG_KEEP_PARTY_POSITION) && gSaveBlock.entrance == place->entrance && gSaveBlock.sequenceResult == 1)
    GameFlag_SetFar(FLAG_HUNT_WON(hunt));
  GameFlag_ClearFar(FLAG_HUNT_ON(hunt));
  if (GameFlag_GetFar(FLAG_HUNT_ASKED(hunt)) && !GameFlag_GetFar(FLAG_HUNT_WON(hunt))) Story_Place(creature, place->x, place->z);
}
void Hunt_Find(s32 hunt, s32 creature) {
  const struct HuntPlace *place = &sHuntPlaces[hunt];
  s16 oldSpecial = gSaveBlock.special, oldMusic = gSaveBlock.battleMusic;
  s32 i;
  Event_StartFar();
  Actor_SetAngleTowardFar(I, creature, 0);
  for (i = 0; i < 3; i++) { /* it is not asleep */
    if (hunt != HUNT_FALSE_LAMP) Sound_PlaySongFar(SE_IMPACT);
    Story_Place(creature, place->x + 2, place->z);
    Event_WaitFramesFar(4);
    Story_Place(creature, place->x - 2, place->z);
    Event_WaitFramesFar(4);
    Story_Place(creature, place->x, place->z);
    Event_WaitFramesFar(i == 2 ? 30 : 20);
  }
  Hunt_Lines(place->found, creature);
  Field_RequestBattleFromEncounterTableFar(ENCOUNTER_ZONE_SEPULCHER_GUARDIAN, 0);
  if (gFieldWork->encounter) {
    gFieldWork->encounter = place->formation; /* a hunt's own fight: the table only opens the way */
    gSaveBlock.special = (u16)place->backdrop;
    gSaveBlock.battleMusic = MUS_NERETH_BOSS;
    gSaveBlock.sequenceResult = 0;
    GameFlag_SetFar(FLAG_HUNT_ON(hunt));
    Event_SetAfterBattleDestinationFar(place->scene, place->entrance);
    Event_SetDefeatDestinationFar(-1, -1);
    gSaveBlock.battleType = BATTLE_TYPE_SCRIPTED;
  } else {
    gSaveBlock.special = oldSpecial;
    gSaveBlock.battleMusic = oldMusic;
  }
  Event_EndFar();
}
/* ASKS stays for Runa, below */

/* Runa, who used to hunt: she counts what they have killed, the five hunts and the twelve rare monsters (lines approved 30 December 2026). */
#define RUNA ACTOR_CAER_RUNA
static s32 Runa_Count(void) {
  s32 i, count = GameFlag_GetFar(FLAG_HUNT_WHEELBACK_WON) != 0;
  for (i = 0; i < 4; i++) count += GameFlag_GetFar(FLAG_HUNT_WON(i)) != 0;
  for (i = ENEMY_ROW_LONGLEGS; i <= ENEMY_ROW_OLD_GOLD; i++) count += GameFlag_GetFar(i + ENEMY_ID_FIRST - 256 + FLAG_ENEMY_WIDE_BEATEN) != 0;
  return count;
}
static void Runa_Say(s32 message) {
  Story_Speak(RUNA, message, 0);
}
void Runa_Talk(void) {
  static const u8 needs[] = {2, 6, 11, 17};
  static const struct HuntLine lines[4][4] = {
      {{ASKS, (s16)(s32)MSGNO(MsgRunaTwo)}, {V, (s16)(s32)MSGNO(MsgRunaIvan)}, {ASKS, (s16)(s32)MSGNO(MsgRunaFixIt)}, {0, 0}},
      {{ASKS, (s16)(s32)MSGNO(MsgRunaSix)}, {M, (s16)(s32)MSGNO(MsgRunaMia)}, {ASKS, (s16)(s32)MSGNO(MsgRunaLeg)}, {0, 0}},
      {{ASKS, (s16)(s32)MSGNO(MsgRunaPassed)}, {G, (s16)(s32)MSGNO(MsgRunaGaret)}, {ASKS, (s16)(s32)MSGNO(MsgRunaNo)}, {0, 0}},
      {{ASKS, (s16)(s32)MSGNO(MsgRunaAll)}, {I, (s16)(s32)MSGNO(MsgRunaIsaac)}, {ASKS, (s16)(s32)MSGNO(MsgRunaRing)}, {0, 0}}};
  s32 rank, count = Runa_Count();

  Event_StartFar();
  Actor_SetAngleTowardFar(RUNA, I, 0);
  if (!GameFlag_GetFar(FLAG_RUNA_MET)) {
    Runa_Say(MsgRunaNames);
    Story_Speak(G, MsgRunaOnThere, 0);
    Runa_Say(MsgRunaKilled);
    GameFlag_SetFar(FLAG_RUNA_MET);
  }
  for (rank = 0; rank < 4 && GameFlag_GetFar(FLAG_RUNA_GAVE(rank)); rank++) {}
  if (rank == 4) Runa_Say(MsgRunaSits);
  else if (count < needs[rank]) Runa_Say(count == 0 ? MsgRunaComeBack : MsgRunaMore);
  else {
    Hunt_Lines(lines[rank], RUNA);
    if (rank >= 2 && PartyInventory_GiveItemFar(rank == 2 ? ITEM_RUNAS_COAT : ITEM_RUNAS_RING, 0) == -1) Runa_Say(MsgVeyraFull);
    else {
      if (rank == 0) {
        Party_AdjustCoinsFar(2000);
        FieldMessage_ShowFar(MsgRunaCoins, 1);
      } else if (rank == 1) {
        Sound_PlaySongFar(MUS_TREASURE_FOUND);
        FieldMessage_ShowFar(MsgRunaWhistle, 1);
      }
      GameFlag_SetFar(FLAG_RUNA_GAVE(rank));
    }
  }
  Event_EndFar();
}
#undef RUNA
#undef ASKS
