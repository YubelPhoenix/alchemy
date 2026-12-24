/* Alderwatch services and quests. Blanket and accounts use quest flags,
 * not inventory items. The event dispatcher owns actor pausing and locking. */
enum { ALDERWATCH_ITEM_STOCK = 35, ALDERWATCH_WEAPON_STOCK = 36,
       ALDERWATCH_ARMOR_STOCK = 37, ALDERWATCH_INN_ID = 12 };
static void Alderwatch_Say(s32 actor, s32 message) {
    Event_SetMessageId(message);
    Event_ShowMessageAndWait(actor, 0);
}
static s32 Alderwatch_Offer(s32 actor, s32 message) {
    Event_SetMessageId(message);
    Event_OpenMessage(actor, 0);
    return Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0;
}
static s32 Alderwatch_FrontOfCounter(void) {
    struct Actor *leader = Actor_GetById(ACTOR_PARTY_LEADER);
    return leader && leader->facing > FACING_NORTHWEST && leader->facing < FACING_NORTHEAST;
}
static void Alderwatch_Reward(s32 flag, s32 coins) {
    /* No yielding calls between flag and wallet writes. Native save is separate.
     * Coin cap follows Party_AdjustCoins; no additional claim at the cap. */
    if (!GameFlag_Get(flag)) {
        s32 before = gSaveBlock.coins;
        s32 received;
        GameFlag_Set(flag);
        received = Party_AdjustCoins(coins) - before;
        /* Native coin receipt, using the actual amount received at the wallet cap. */
        if (received > 0) {
            MessageArgument_PushFar(received, MESSAGE_ARGUMENT_NUMBER);
            FieldMessage_ShowFar(MsgGotCoins, FIELD_MESSAGE_ZOOM);
        }
    }
}
static s32 Alderwatch_BlanketActive(void) {
    return GameFlag_Get(FLAG_ALDERWATCH_BLANKET_ACCEPTED) && !GameFlag_Get(FLAG_ALDERWATCH_BLANKET_DONE);
}
static s32 Alderwatch_RoadsActive(void) {
    return GameFlag_Get(FLAG_ALDERWATCH_ROADS_ACCEPTED) && !GameFlag_Get(FLAG_ALDERWATCH_ROADS_DONE);
}
static s32 Alderwatch_AllAccounts(void) {
    return GameFlag_Get(FLAG_ALDERWATCH_ROADS_RIDGE) && GameFlag_Get(FLAG_ALDERWATCH_ROADS_RIVER) && GameFlag_Get(FLAG_ALDERWATCH_ROADS_PATH);
}
static void Alderwatch_TalkMender(s32 actor) {
    Event_Start();
    Alderwatch_Say(actor, MsgAlderwatchMenderTalk);
    if (!GameFlag_Get(FLAG_ALDERWATCH_BLANKET_DONE)) {
        if (!GameFlag_Get(FLAG_ALDERWATCH_BLANKET_ACCEPTED)) {
            if (Alderwatch_Offer(actor, MsgAlderwatchBlanketOffer))
                GameFlag_Set(FLAG_ALDERWATCH_BLANKET_ACCEPTED);
        } else if (GameFlag_Get(FLAG_ALDERWATCH_BLANKET_DELIVERED)) {
            Alderwatch_Say(actor, MsgAlderwatchBlanketReturn);
            Alderwatch_Reward(FLAG_ALDERWATCH_BLANKET_DONE, 30);
        }
    }
    Event_End();
}
static void Alderwatch_TalkInnkeeper(s32 actor) {
    Event_Start();
    Alderwatch_Say(actor, MsgAlderwatchInnkeeperTalk);
    /* A delivery uses the first conversation; next talk opens the inn normally. */
    if (Alderwatch_BlanketActive() && !GameFlag_Get(FLAG_ALDERWATCH_BLANKET_DELIVERED)) {
        Alderwatch_Say(actor, MsgAlderwatchBlanketDeliver);
        GameFlag_Set(FLAG_ALDERWATCH_BLANKET_DELIVERED);
    } else if (Alderwatch_FrontOfCounter()) {
        Inn_CheckIn(ALDERWATCH_INN_ID, actor);
    }
    Event_End();
}
static void Alderwatch_TalkRecordKeeper(s32 actor) {
    Event_Start();
    Alderwatch_Say(actor, MsgAlderwatchRecordKeeperTalk);
    if (!GameFlag_Get(FLAG_ALDERWATCH_ROADS_DONE)) {
        if (!GameFlag_Get(FLAG_ALDERWATCH_ROADS_ACCEPTED)) {
            if (Alderwatch_Offer(actor, MsgAlderwatchRoadsOffer))
                GameFlag_Set(FLAG_ALDERWATCH_ROADS_ACCEPTED);
        } else if (Alderwatch_AllAccounts()) {
            Alderwatch_Say(actor, MsgAlderwatchRoadsReturn);
            Alderwatch_Reward(FLAG_ALDERWATCH_ROADS_DONE, 40);
        }
    }
    // Only an eyewitness who knows Aja from this village can give the report.
    // Keep the existing road quest and its reward independent of this event.
    if (GameFlag_Get(FLAG_ALDERWATCH_AJA_INTRO_DONE) &&
        GameFlag_Get(FLAG_WEYARD_AJA_EXECUTION_WITNESSED) &&
        !GameFlag_Get(FLAG_WEYARD_ALDERWATCH_AJA_REPORT)) {
        Alderwatch_Say(ACTOR_PARTY_LEADER, MsgWeyardAlderwatchAjaReport);
        Alderwatch_Say(actor, MsgWeyardAlderwatchAjaResponse);
        Alderwatch_Say(ACTOR_PARTY_LEADER, MsgWeyardAlderwatchAjaAdvice);
        Alderwatch_Say(actor, MsgWeyardAlderwatchAjaDecision);
        GameFlag_Set(FLAG_WEYARD_ALDERWATCH_AJA_REPORT);
    }
    Event_End();
}
static void Alderwatch_Account(s32 actor, s32 base, s32 message, s32 flag) {
    Event_Start();
    Alderwatch_Say(actor, base);
    if (Alderwatch_RoadsActive() && !GameFlag_Get(flag)) {
        Alderwatch_Say(actor, message);
        GameFlag_Set(flag);
    }
    Event_End();
}
/* Aja's defeat changes the watch's assessment of the danger. The spare
 * gloves are optional and remain available on refusal or a full bag. */
static void Alderwatch_TalkGateWatch(s32 actor) {
    Event_Start();
    if (GameFlag_Get(FLAG_WEYARD_ALDERWATCH_AJA_REPORT))
        Alderwatch_Say(actor, MsgWeyardAlderwatchGateAfterReport);
    else
        Alderwatch_Say(actor, MsgAlderwatchAjaGateAfter);
    if (!GameFlag_Get(FLAG_ALDERWATCH_AJA_GIFT)) {
        Alderwatch_Say(actor, MsgAlderwatchAjaGiftOffer);
        if (Alderwatch_Offer(actor, MsgAlderwatchAjaGiftChoice)) {
            if (PartyInventory_Add(ITEM_LEATHER_GLOVES) == -1)
                Alderwatch_Say(actor, MsgAlderwatchAjaGiftFull);
            else {
                GameFlag_Set(FLAG_ALDERWATCH_AJA_GIFT);
                ItemDisplay_ShowItem(ITEM_LEATHER_GLOVES, 3);
            }
        } else
            Alderwatch_Say(actor, MsgAlderwatchAjaGiftDecline);
    }
    Event_End();
}
#define ALDERWATCH_SIGN_X 216
#define ALDERWATCH_SIGN_Z 600
static void Alderwatch_ThankForSign(s32 actor) {
    Alderwatch_Say(actor, MsgAlderSignWatchThanks);
    if (PartyInventory_Add(ITEM_HARD_NUT) == -1) Alderwatch_Say(actor, MsgAlderSignFull);
    else {
        GameFlag_Set(FLAG_ALDERWATCH_SIGN_GIFT);
        ItemDisplay_ShowItem(ITEM_HARD_NUT, 3);
    }
}
/* The gate sign the old man of the Shoal-Market kept for them. */
static void Alderwatch_BringSign(s32 actor) {
    Event_Start();
    Alderwatch_Say(ACTOR_PARTY_LEADER, MsgAlderSignIsaac);
    Event_WaitFrames(20);
    Alderwatch_Say(actor, MsgAlderSignWatch);
    Alderwatch_Say(ACTOR_PARTY_LEADER, MsgAlderSignIsaacWhere);
    Alderwatch_Say(actor, MsgAlderSignWatchPeople);
    Alderwatch_Say(ACTOR_PARTY_LEADER, GameFlag_Get(FLAG_BERTH_BERIT_MET) ? MsgAlderSignIsaacLamps : MsgAlderSignIsaacDead);
    Event_WaitFrames(40);
    Alderwatch_Say(actor, MsgAlderSignWatchHang);
    Actor_SetPosition(ACTOR_FIRST_PLACED + 11, PIXELS(ALDERWATCH_SIGN_X), PIXELS(ALDERWATCH_SIGN_Z));
    Event_WaitFrames(40);
    GameFlag_Clear(FLAG_SHOAL_SIGN_CARRIED);
    GameFlag_Set(FLAG_ALDERWATCH_SIGN_HUNG);
    Alderwatch_ThankForSign(actor);
    Event_End();
}
static void Alderwatch_TalkSignWatch(s32 actor) {
    if (GameFlag_Get(FLAG_ALDERWATCH_SIGN_GIFT) && GameFlag_Get(FLAG_ALDERWATCH_AJA_INTRO_DONE) && !GameFlag_Get(FLAG_ALDERWATCH_AJA_GIFT)) {
        Alderwatch_TalkGateWatch(actor); /* his own gift, still to come */
        return;
    }
    Event_Start();
    if (GameFlag_Get(FLAG_ALDERWATCH_SIGN_GIFT)) Alderwatch_Say(actor, MsgAlderSignAfter);
    else Alderwatch_ThankForSign(actor);
    Event_End();
}
static void Alderwatch_TalkScout(s32 actor) {
    Event_Start();
    Alderwatch_Say(actor, MsgAlderwatchScoutTalk);
    if (GameFlag_Get(FLAG_ALDERWATCH_AJA_INTRO_DONE))
        Alderwatch_Say(actor, MsgAlderwatchAjaScoutAfter);
    if (Alderwatch_RoadsActive() && !GameFlag_Get(FLAG_ALDERWATCH_ROADS_RIDGE)) {
        Alderwatch_Say(actor, MsgAlderwatchRoadsRidge);
        GameFlag_Set(FLAG_ALDERWATCH_ROADS_RIDGE);
    }
    Alderwatch_Say(actor, MsgWeyardAlderwatchForgottenHero);
    Event_End();
}
static void Alderwatch_TalkPatrol(s32 actor) {
    Event_Start();
    Alderwatch_Say(actor, MsgAlderwatchPatrolTalk);
    Alderwatch_Say(actor, MsgWeyardAlderwatchEternalHero);
    Event_End();
}
static void Alderwatch_TalkGuest(s32 actor) {
    Alderwatch_Account(actor, MsgAlderwatchGuestTalk, MsgAlderwatchRoadsRiver, FLAG_ALDERWATCH_ROADS_RIVER);
}
static void Alderwatch_TalkOutsideResident(s32 actor) {
    Alderwatch_Account(actor, MsgAlderwatchOutsideResidentTalk, MsgAlderwatchRoadsPath, FLAG_ALDERWATCH_ROADS_PATH);
}
static void Alderwatch_Merchant(s32 actor, s32 base, s32 stock) {
    Event_Start();
    Alderwatch_Say(actor, base);
    if (Alderwatch_FrontOfCounter()) Shop_Run(stock, actor);
    Event_End();
}
static void Alderwatch_TalkSupplyKeeper(s32 actor) {
    Alderwatch_Merchant(actor, MsgAlderwatchSupplyKeeperTalk, ALDERWATCH_ITEM_STOCK);
}
static void Alderwatch_TalkSmith(s32 actor) {
    Alderwatch_Merchant(actor, MsgAlderwatchSmithTalk, ALDERWATCH_WEAPON_STOCK);
}
static void Alderwatch_TalkArmor(s32 actor) {
    Alderwatch_Merchant(actor, MsgAlderwatchArmorTalk, ALDERWATCH_ARMOR_STOCK);
}

/* Berit's letter comes up in the well, by day, with none of the party there (scene/trench.inc sends them here and takes them back). */
#define ALDERWATCH_AT_WELL 90
#define ALDERWATCH_TO_TRENCH 9
#define ALDERWATCH_TO_TRENCH_STEP 71
#define ALDERWATCH_BOTTLE 90
enum { ALDERWATCH_WELL_KEEPER = ACTOR_FIRST_PLACED + 1, ALDERWATCH_BERITS_SISTER = ACTOR_FIRST_PLACED + 9 };
static void Alderwatch_BottleComes(void) {
    Event_Start();
    GameFlag_Set(FLAG_TRENCH_WELL_SEEN);
    Event_WaitFrames(70);
    Sound_PlaySong(SE_SPLASH_SMALL);
    Event_WaitFrames(40);
    Alderwatch_Say(ALDERWATCH_WELL_KEEPER, MsgWellBottle);
    Actor_SetSpeed(ALDERWATCH_BERITS_SISTER, PIXELS(1), PIXELS(1) / 2);
    Actor_WalkToAndWait(ALDERWATCH_BERITS_SISTER, 232, 456);
    Actor_FaceDirection(ALDERWATCH_BERITS_SISTER, FACING_EAST, 10);
    Actor_FaceActor(ALDERWATCH_WELL_KEEPER, ALDERWATCH_BERITS_SISTER, 30);
    Event_WaitFrames(50);
    Alderwatch_Say(ALDERWATCH_BERITS_SISTER, MsgWellSister);
    Event_WaitFrames(60);
    Event_End();
    gFieldWork->stepTrigger = ALDERWATCH_TO_TRENCH_STEP;
}
static void Alderwatch_WellTask(void) {
    struct Actor *leader = Actor_Get(ACTOR_PARTY_LEADER);
    if (leader != NULL) leader->spriteStorageKind = 0; /* nobody of the party is here */
    if (GameFlag_Get(FLAG_TRENCH_WELL_SEEN) || GameFlag_Get(FLAG_FIELD_HANDLING_REQUESTS) || gFieldWork->raisedTrigger) return;
    gFieldWork->raisedTrigger = ALDERWATCH_BOTTLE;
}
