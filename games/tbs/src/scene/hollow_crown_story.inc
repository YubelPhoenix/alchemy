/* Hollow Crown's own story. The stonecarver refused to cut the king's name a
 * second time, so the second tomb's letters are another's; the coffin in it was
 * buried before the king died and never held him. Who ordered it is not said
 * here: that belongs to the Sepulcher and to the lands after Varethia. */
enum { CROWN_CARVER = 9, CROWN_KEEPER = 8, CROWN_THRONE_X = 304, CROWN_THRONE_Z = 480 /* no higher, or his own words lie over Isaac */ };
static void HollowCrown_ExamineSecondTomb(void) {
    Event_Start();
    if (GameFlag_Get(FLAG_HOLLOW_CROWN_COFFIN_OPENED)) {
        FieldMessage_Show(MsgCrownCoffinAfter, 1);
        Event_End();
        return;
    }
    FieldMessage_Show(MsgCrownTombSecond, 1);
    /* Nobody disturbs a grave before the keeper has spoken of two coffins. */
    if (!GameFlag_Get(FLAG_HOLLOW_CROWN_LEARNED)) {
        Event_End();
        return;
    }
    Event_SetMessageId(MsgCrownTombLoose);
    Event_OpenMessage(ACTOR_PARTY_LEADER, 0);
    if (Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) != 0) {
        Event_End();
        return;
    }
    Sound_PlaySong(SE_STONE_RUMBLE);
    Event_WaitFrames(50);
    GameFlag_Set(FLAG_HOLLOW_CROWN_COFFIN_OPENED);
    QuestHollowCrown_Say(ACTOR_GARET, MsgCrownCoffinGaret);
    QuestHollowCrown_Say(ACTOR_MIA, MsgCrownCoffinMia);
    QuestHollowCrown_Say(ACTOR_IVAN, MsgCrownCoffinIvan);
    QuestHollowCrown_Say(ACTOR_PARTY_LEADER, MsgCrownCoffinIsaac);
    Actor_FaceActor(CROWN_CARVER, ACTOR_PARTY_LEADER, 8);
    QuestHollowCrown_Say(CROWN_CARVER, MsgCrownCoffinCarver);
    Event_End();
}
/* What his sons carried. Returns 1 when the keeper has answered here. */
static s32 HollowCrown_TellKeeper(s32 actor) {
    if (!GameFlag_Get(FLAG_HOLLOW_CROWN_COFFIN_OPENED)) return 0;
    Event_Start();
    if (!GameFlag_Get(FLAG_HOLLOW_CROWN_KEEPER_TOLD)) {
        QuestHollowCrown_Say(ACTOR_PARTY_LEADER, MsgCrownKeeperIsaac);
        QuestHollowCrown_Say(actor, MsgCrownKeeperSon);
        /* Whoever heard the crystal in a graveyard above has heard his son. */
        if (GameFlag_Get(FLAG_CRYSTAL_IMIL) || GameFlag_Get(FLAG_CRYSTAL_ALTIN) || GameFlag_Get(FLAG_CRYSTAL_TOLBI)) {
            QuestHollowCrown_Say(ACTOR_IVAN, MsgNerethCrownIvanVoice);
            QuestHollowCrown_Say(actor, MsgNerethCrownKeeperDoor);
        }
        GameFlag_Set(FLAG_HOLLOW_CROWN_KEEPER_TOLD);
    }
    if (GameFlag_Get(FLAG_HOLLOW_CROWN_KEEPER_GIFT)) {
        QuestHollowCrown_Say(actor, MsgCrownKeeperAfter);
    } else {
        QuestHollowCrown_Say(actor, MsgCrownKeeperThanks);
        if (PartyInventory_Add(ITEM_LUCKY_PEPPER) == -1) {
            QuestHollowCrown_Say(actor, MsgCrownKeeperFull);
        } else {
            GameFlag_Set(FLAG_HOLLOW_CROWN_KEEPER_GIFT);
            FieldMessage_Show(MsgCrownKeeperReceived, 1);
        }
    }
    Event_End();
    return 1;
}
/* The first walk up the carpet of the lower hall. */
static void HollowCrown_SeeThrone(void) {
    if (GameFlag_Get(FLAG_HOLLOW_CROWN_THRONE_SEEN)) return;
    Event_Start();
    GameFlag_Set(FLAG_HOLLOW_CROWN_THRONE_SEEN);
    Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_NORTH, 0);
    FieldCamera_MoveTo(PIXELS(CROWN_THRONE_X), -1, PIXELS(CROWN_THRONE_Z), 1);
    Event_WaitFrames(50);
    QuestHollowCrown_Say(ACTOR_GARET, MsgCrownThroneGaret);
    QuestHollowCrown_Say(ACTOR_IVAN, MsgCrownThroneIvan);
    QuestHollowCrown_Say(ACTOR_MIA, MsgCrownThroneMia);
    QuestHollowCrown_Say(ACTOR_PARTY_LEADER, MsgCrownThroneIsaac);
    FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);
    FieldCamera_WaitForArrival();
    Event_End();
}
